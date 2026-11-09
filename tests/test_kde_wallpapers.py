import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / 'desktops/kde/wallpapers'
spec = importlib.util.spec_from_file_location('wallpapers', COMPONENT / 'wallpapers.py')
wallpapers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wallpapers)


class WallpaperTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.entries = []
        for i in range(3):
            filename = f'wallpaper {i}.png'
            (self.root / filename).touch()
            self.entries.append(dict(id=str(i), title=str(i), file=filename, source='https://example.com'))
        self.manifest = self.root / 'collection.json'
        self.manifest.write_text(json.dumps(dict(asset_root=str(self.root), wallpapers=self.entries)))
        self.collection = wallpapers.Collection(self.manifest, self.root / 'state')
        self.before = [dict(id=236, plugin='video.plugin', image='', fillMode=2)]
        self.desktop = [dict(self.before[0])]
        self.environment = patch.dict(os.environ, XDG_CURRENT_DESKTOP='KDE')
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def fake_run(self, args):
        self.desktop = [dict(id=236, plugin='org.kde.image', image=Path(args[-1]).as_uri(), fillMode=2)]
        return ''

    def test_cycle_wraps_using_actual_desktop_and_preserves_original(self):
        with patch.object(self.collection, 'snapshot', side_effect=lambda: self.desktop), patch.object(wallpapers, 'run', side_effect=self.fake_run) as runner:
            self.assertEqual(self.collection.apply(step=1), 0)
            self.assertEqual(self.collection.apply(step=-1), 2)
            self.assertEqual(self.collection.apply(step=1), 0)
            self.assertEqual(runner.call_args.args[0][-1], str(self.root / 'wallpaper 0.png'))
        self.assertEqual(json.loads((self.collection.state / 'original.json').read_text()), self.before)

    def test_failed_apply_does_not_advance_state(self):
        with patch.object(self.collection, 'snapshot', return_value=self.before), patch.object(wallpapers, 'run', side_effect=subprocess.CalledProcessError(1, 'apply')):
            with self.assertRaises(subprocess.CalledProcessError):
                self.collection.apply(0)
        self.assertFalse((self.collection.state / 'current.json').exists())
        self.assertTrue((self.collection.state / 'original.json').exists())

    def test_missing_art_does_not_create_original_backup(self):
        (self.root / 'wallpaper 0.png').unlink()
        with patch.object(self.collection, 'snapshot', return_value=self.before):
            with self.assertRaises(FileNotFoundError):
                self.collection.apply(0)
        self.assertFalse((self.collection.state / 'original.json').exists())

    def test_non_kde_refuses_before_dbus(self):
        with patch.dict(os.environ, XDG_CURRENT_DESKTOP='Hyprland'), patch.object(self.collection, 'snapshot') as snapshot:
            with self.assertRaises(RuntimeError):
                self.collection.apply(0)
            snapshot.assert_not_called()

    def test_bad_collection(self):
        for entries in ([], [self.entries[0], self.entries[0]], [dict(self.entries[0], file='../escape.png')]):
            self.manifest.write_text(json.dumps(dict(asset_root=str(self.root), wallpapers=entries)))
            with self.assertRaises(ValueError):
                wallpapers.Collection(self.manifest)

    def test_restore_video_changes_plugin_without_overwriting_plugin_config(self):
        self.collection.state.mkdir()
        (self.collection.state / 'original.json').write_text(json.dumps(self.before))
        current = [dict(id=236, plugin='org.kde.image', image='file:///image.png', fillMode=2)]
        with patch.object(self.collection, 'snapshot', side_effect=[current, self.before]), patch.object(wallpapers, 'plasma') as plasma:
            self.collection.restore()
        script = plasma.call_args.args[0]
        self.assertIn('d.wallpaperPlugin=s.plugin', script)
        self.assertIn('if(s.plugin=="org.kde.image")', script)
        self.assertNotIn('writeConfig("Video', script)

    def test_restore_refuses_changed_desktop_layout(self):
        self.collection.state.mkdir()
        (self.collection.state / 'original.json').write_text(json.dumps(self.before))
        with patch.object(self.collection, 'snapshot', return_value=[dict(self.before[0], id=999)]), patch.object(wallpapers, 'plasma') as plasma:
            with self.assertRaises(RuntimeError):
                self.collection.restore()
            plasma.assert_not_called()

    def test_double_click_enables_restore_after_first_backup(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QApplication, QDialog, QListWidget, QPushButton
        app = QApplication.instance() or QApplication([])
        failures = []

        def fake_apply(index):
            self.collection.state.mkdir(exist_ok=True)
            (self.collection.state / 'original.json').write_text(json.dumps(self.before))

        def interact():
            dialog = next(d for d in app.topLevelWidgets() if isinstance(d, QDialog))
            try:
                restore = next(b for b in dialog.findChildren(QPushButton) if b.text() == 'Restore original')
                self.assertFalse(restore.isEnabled())
                choices = dialog.findChild(QListWidget)
                choices.itemDoubleClicked.emit(choices.item(0))
                self.assertTrue(restore.isEnabled())
            except BaseException as error:
                failures.append(error)
            finally:
                dialog.close()

        with patch.object(self.collection, 'current_index', return_value=None), patch.object(self.collection, 'apply', side_effect=fake_apply):
            QTimer.singleShot(50, interact)
            wallpapers.picker(self.collection)
        if failures:
            raise failures[0]

    def test_install_idempotence_and_unrelated_file_refusal(self):
        env = dict(os.environ, HOME=str(self.root), XDG_DATA_HOME=str(self.root / 'data'))
        command = [str(ROOT / 'install/kde-wallpapers.sh'), '--files-only']
        subprocess.run(command, env=env, check=True, capture_output=True)
        files = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        subprocess.run(command, env=env, check=True, capture_output=True)
        self.assertEqual(files, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
        wrapper = self.root / '.local/bin/kde-wallpaper'
        wrapper.write_text('unrelated')
        result = subprocess.run(command, env=env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(wrapper.read_text(), 'unrelated')


if __name__ == '__main__':
    unittest.main()
