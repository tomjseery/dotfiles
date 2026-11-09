#!/usr/bin/env python3
"""Use packaged midscroll, permitting interception only after a fresh target query."""
import asyncio
import importlib.machinery
import importlib.util
import json
import secrets
from pathlib import Path
from routing import NativePolicy


def load_engine():
    loader = importlib.machinery.SourceFileLoader('dotfiles_midscroll', '/usr/bin/midscroll')
    spec = importlib.util.spec_from_loader(loader.name, loader)
    engine = importlib.util.module_from_spec(spec)
    loader.exec_module(engine)
    return engine


def configure(engine, config):
    policy = NativePolicy(config)
    original_filter, original_notifier, original_pump = engine.FocusFilter, engine.Notifier, engine.pump
    original_tick = engine.tick

    class FocusFilter(original_filter):
        router = None

        @property
        def blocked(self):
            return self.router is None or policy.blocked(self.router.writers)

    class Reader:
        def __init__(self, reader, router, writer):
            self.reader, self.router, self.writer = reader, router, writer

        async def readline(self):
            while True:
                line = await self.reader.readline()
                if line == b'router 1\n':
                    self.router.routing_writers.add(self.writer)
                    continue
                if line.startswith(b'route '):
                    parts = line.decode('utf-8', 'replace').strip().split(' ', 2)
                    if len(parts) == 3:
                        self.router.response(self.writer, parts[1], parts[2])
                    continue
                if line.startswith(b'focus '):
                    policy.heartbeat(self.writer, line[6:].decode('utf-8', 'replace').strip())
                return line

    class Notifier(original_notifier):
        def __init__(self, focus):
            super().__init__(focus)
            focus.router = self
            self.pending = None
            self.routing_writers = set()
            self.lock = asyncio.Lock()

        async def _client(self, reader, writer):
            # The upstream method retains peer-UID, seat, client and line limits.
            try:
                return await super()._client(Reader(reader, self, writer), writer)
            finally:
                self.routing_writers.discard(writer)

        def response(self, writer, token, target):
            pending = self.pending
            if pending and token == pending['token'] and writer in pending['writers']:
                pending['answers'][writer] = target[:engine.MAX_FOCUS_LEN]
                if pending['writers'] == pending['answers'].keys():
                    pending['done'].set()

        async def query(self):
            async with self.lock:
                policy.reset()
                peers = {w for w, uid in self.writers.items()
                         if w in self.routing_writers and engine._uid_is_active(uid)}
                if not peers:
                    return
                pending = {'token': secrets.token_hex(8), 'writers': peers,
                           'answers': {}, 'done': asyncio.Event()}
                self.pending = pending
                message = ('query ' + pending['token'] + '\n').encode()
                try:
                    for writer in peers:
                        if writer.transport.get_write_buffer_size() > engine.WRITE_SKIP_BYTES:
                            return
                        writer.write(message)
                    await asyncio.wait_for(pending['done'].wait(), timeout=policy.timeout)
                    targets = {x.strip().casefold() for x in pending['answers'].values()}
                    # Multiple helpers must agree; ambiguous/missing targets stay native.
                    if len(targets) == 1:
                        target = next(iter(targets))
                        writer = next(iter(peers))
                        if writer in self.writers and engine._uid_is_active(self.writers[writer]):
                            policy.grant(writer, target)
                except (TimeoutError, OSError, ConnectionError):
                    policy.reset()
                finally:
                    self.pending = None

    class RoutedDevice:
        def __init__(self, device, path, states, focus):
            self.device, self.path, self.states, self.focus = device, path, states, focus

        def __getattr__(self, key):
            return getattr(self.device, key)

        async def async_read_loop(self):
            async for event in self.device.async_read_loop():
                state = self.states.get(self.path)
                if (event.type == engine.e.EV_KEY and event.code == engine.e.BTN_MIDDLE
                        and event.value == 1 and state):
                    if self.focus.router:
                        await self.focus.router.query()
                    if state.scrolling and self.focus.blocked:
                        state.reset()
                yield event

    async def pump(path, device, states, tasks, focus, paths):
        return await original_pump(path, RoutedDevice(device, path, states, focus),
                                   states, tasks, focus, paths)

    def tick(state, dt, focus):
        # Pause emission while the decision is pending, retaining the toggle
        # so a stopping click cannot accidentally become a starting click.
        if focus.router and focus.router.pending is not None:
            return
        original_tick(state, dt, focus)

    engine.FocusFilter, engine.Notifier, engine.pump = FocusFilter, Notifier, pump
    engine.tick = tick
    return policy


def main():
    config = json.loads(Path('/etc/dotfiles-mouse/policy.json').read_text())
    engine = load_engine()
    configure(engine, config)
    engine.cli()


if __name__ == '__main__':
    main()
