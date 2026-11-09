import asyncio
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
MOUSE = ROOT / 'core/mouse'
sys.path.insert(0, str(MOUSE))
import daemon
from routing import NativePolicy
from backends.hyprland import target_from_snapshot
from backends import kde

CONFIG = json.loads((MOUSE / 'policy.json').read_text())
spec = importlib.util.spec_from_file_location('gecko_defaults', MOUSE / 'apps/gecko-defaults.py')
gecko = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gecko)


class EngineDefaultsTests(unittest.TestCase):
    def test_discovery_uses_engine_files_not_browser_names(self):
        with tempfile.TemporaryDirectory() as temp:
            app = Path(temp) / 'future-browser'
            (app / 'defaults/pref').mkdir(parents=True)
            (app / 'libxul.so').touch()
            self.assertEqual(list(gecko.engine_directories([str(app / 'application.ini')])), [app])
            (app / 'libxul.so').unlink()
            self.assertEqual(list(gecko.engine_directories([str(app / 'application.ini')])), [])

    def test_application_defaults_override_earlier_engine_defaults(self):
        with tempfile.TemporaryDirectory() as temp:
            app = Path(temp)
            (app / 'browser').mkdir()
            (app / 'browser/omni.ja').touch()
            obsolete = app / 'defaults/pref/zz-dotfiles-mouse.js'
            obsolete.parent.mkdir(parents=True)
            obsolete.write_text(gecko.PREFERENCES)
            gecko.install_defaults(app)
            target = app / 'browser/defaults/preferences/zz-dotfiles-mouse.js'
            self.assertEqual(target.read_text(), gecko.PREFERENCES)
            self.assertFalse(obsolete.exists())
            before = target.stat().st_mtime_ns
            gecko.install_defaults(app)
            self.assertEqual(target.stat().st_mtime_ns, before)
            target.write_text('// unrelated')
            with self.assertRaisesRegex(RuntimeError, 'unrelated'):
                gecko.install_defaults(app)
            self.assertEqual(target.read_text(), '// unrelated')


class RoutingTests(unittest.TestCase):
    def test_native_by_default_and_exact_fallback_only(self):
        clock = [0]
        policy = NativePolicy(CONFIG, lambda: clock[0])
        writer = object()
        self.assertTrue(policy.blocked({writer: 1}))
        for app in ['firefox', 'chrome', 'Future Browser', 'kitty-browser', '', 'org.new.browser']:
            self.assertFalse(policy.grant(writer, app), app)
            self.assertTrue(policy.blocked({writer: 1}))
        self.assertTrue(policy.grant(writer, 'kitty'))
        self.assertFalse(policy.blocked({writer: 1}))
        clock[0] = 2
        self.assertTrue(policy.blocked({writer: 1}))

    def test_disconnection_and_changed_target_fail_native(self):
        policy = NativePolicy(CONFIG)
        writer = object()
        policy.grant(writer, 'kitty')
        self.assertTrue(policy.blocked({}))
        policy.heartbeat(writer, 'arbitrary-new-browser')
        self.assertTrue(policy.blocked({writer: 1}))

    def test_kde_uses_pointer_target(self):
        reply = SimpleNamespace(returncode=0, stdout='x:1 y:1 screen:0 window:{id}\nnewbrowser\n')
        with patch.object(kde.subprocess, 'run', return_value=reply) as run:
            self.assertEqual(kde.pointer_target(), 'newbrowser')
            self.assertEqual(run.call_args.args[0], ['kdotool', 'getmouselocation', 'getwindowclassname'])

    def test_hyprland_hidden_workspace_and_overlap_are_safe(self):
        monitors = [{'activeWorkspace': {'id': 1}, 'specialWorkspace': {'id': 0}}]
        browser = {'address': 'a', 'class': 'future-browser', 'at': [0, 0], 'size': [100, 100], 'workspace': {'id': 1}}
        hidden = dict(browser, address='b', **{'class': 'kitty', 'workspace': {'id': 2}})
        self.assertEqual(target_from_snapshot({'x': 10, 'y': 10}, [browser, hidden], monitors), 'future-browser')
        overlap = dict(hidden, workspace={'id': 1})
        self.assertEqual(target_from_snapshot({'x': 10, 'y': 10}, [browser, overlap], monitors), '')
        self.assertEqual(target_from_snapshot({'x': 200, 'y': 10}, [browser], monitors), '')


class EventTests(unittest.IsolatedAsyncioTestCase):
    def setup_engine(self):
        engine = daemon.load_engine()
        engine.TOGGLE_MODE = True
        config = dict(CONFIG, query_timeout_seconds=.01)
        policy = daemon.configure(engine, config)
        focus = engine.FocusFilter()
        router = engine.Notifier(focus)
        engine._uid_is_active = lambda uid: True
        return engine, policy, focus, router

    def writer(self, router, target=None, token_override=None):
        class Writer:
            transport = SimpleNamespace(get_write_buffer_size=lambda: 0)
            def write(self, message):
                if target is not None:
                    token = message.decode().strip().split()[1]
                    asyncio.get_running_loop().call_soon(router.response, self, token_override or token, target)
        writer = Writer()
        router.writers[writer] = 1000
        router.routing_writers.add(writer)
        return writer

    async def test_missing_slow_and_stale_helpers_never_grant_fallback(self):
        _, policy, _, router = self.setup_engine()
        await router.query()
        self.assertTrue(policy.blocked(router.writers))
        self.writer(router, 'kitty', token_override='obsolete-query')
        await router.query()
        self.assertTrue(policy.blocked(router.writers))

    async def test_helpers_must_agree(self):
        _, policy, _, router = self.setup_engine()
        self.writer(router, 'kitty')
        self.writer(router, 'future-browser')
        await router.query()
        self.assertTrue(policy.blocked(router.writers))

    async def test_passive_cursor_viewer_is_not_a_routing_helper(self):
        _, policy, _, router = self.setup_engine()
        viewer = self.writer(router)
        router.routing_writers.remove(viewer)
        self.writer(router, 'kitty')
        await router.query()
        self.assertFalse(policy.blocked(router.writers))

    async def test_query_pauses_ticks_without_losing_active_toggle(self):
        engine, policy, focus, router = self.setup_engine()
        state = engine.State(SimpleNamespace())
        state.begin_toggle()
        self.writer(router, 'kitty')
        pending = asyncio.create_task(router.query())
        await asyncio.sleep(0)
        self.assertIsNotNone(router.pending)
        engine.tick(state, .01, focus)
        self.assertTrue(state.toggled)
        await pending
        self.assertFalse(policy.blocked(router.writers))

    async def pump_click(self, target, prior_fallback=False, start_scrolling=False):
        engine, policy, focus, router = self.setup_engine()
        writer = self.writer(router, target)
        if prior_fallback:
            policy.grant(writer, 'kitty')
        output = []
        ui = SimpleNamespace(device=SimpleNamespace(path='/fake/mirror'),
                             write=lambda *event: output.append(event), syn=lambda: None, close=lambda: None)
        states, tasks, paths = {}, {}, set()
        middle = engine.e.BTN_MIDDLE
        class Device:
            name, phys = 'test mouse', 'physical test device'
            scrolling = None
            def grab(self): pass
            def close(self): pass
            async def async_read_loop(self):
                if start_scrolling:
                    states['test'].begin_toggle()
                for value in [1, 0]:
                    yield SimpleNamespace(type=engine.e.EV_KEY, code=middle, value=value)
                self.scrolling = states['test'].scrolling
        device = Device()
        with patch.object(engine, 'make_uinput', return_value=ui):
            await engine.pump('test', device, states, tasks, focus, paths)
        return output, device.scrolling, engine.e

    async def test_real_packaged_pump_passes_balanced_clicks_for_every_browser(self):
        for app in ['firefox', 'chrome', 'NewUnlistedBrowser', 'org.any.browser']:
            events, scrolling, e = await self.pump_click(app, prior_fallback=True)
            self.assertEqual(events, [(e.EV_KEY, e.BTN_MIDDLE, 1), (e.EV_KEY, e.BTN_MIDDLE, 0)], app)
            self.assertFalse(scrolling)

    async def test_explicit_fallback_still_toggles_autoscroll(self):
        events, scrolling, _ = await self.pump_click('kitty')
        self.assertEqual(events, [])
        self.assertTrue(scrolling)

    async def test_no_response_passes_clicks_instead_of_stealing_them(self):
        events, scrolling, e = await self.pump_click(None)
        self.assertEqual(events, [(e.EV_KEY, e.BTN_MIDDLE, 1), (e.EV_KEY, e.BTN_MIDDLE, 0)])
        self.assertFalse(scrolling)

    async def test_browser_click_after_active_fallback_is_not_a_swallowed_stop(self):
        events, scrolling, e = await self.pump_click('future-browser', prior_fallback=True, start_scrolling=True)
        self.assertEqual(events, [(e.EV_KEY, e.BTN_MIDDLE, 1), (e.EV_KEY, e.BTN_MIDDLE, 0)])
        self.assertFalse(scrolling)

    async def test_second_click_in_fallback_app_still_stops_scrolling(self):
        events, scrolling, _ = await self.pump_click('kitty', start_scrolling=True)
        self.assertEqual(events, [])
        self.assertFalse(scrolling)


if __name__ == '__main__':
    unittest.main()
