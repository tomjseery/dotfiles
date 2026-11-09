import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / 'desktops/kde/firefox'
spec = importlib.util.spec_from_file_location('firefox_install', COMPONENT / 'install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class FirefoxTests(unittest.TestCase):
    def test_launcher_scopes_environment_and_preserves_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            fake = directory / 'firefox'
            fake.write_text('#!/bin/bash\nprintf "%s\\n" "${MOZ_GTK_TITLEBAR_DECORATION-unset}" "$@"\n')
            fake.chmod(0o755)
            launch = directory / 'launch'
            launch.write_text((COMPONENT / 'launch').read_text().replace('/usr/lib/firefox/firefox', str(fake)))
            for desktop, expected in [('KDE', 'none'), ('KDE:Plasma', 'none'), ('Hyprland', 'unset')]:
                env = dict(os.environ, XDG_CURRENT_DESKTOP=desktop)
                env.pop('MOZ_GTK_TITLEBAR_DECORATION', None)
                output = subprocess.check_output(['bash', str(launch), '--new-window', 'file:///with a space'], env=env, text=True)
                self.assertEqual(output.splitlines(), [expected, '--new-window', 'file:///with a space'])

    def test_install_reapply_and_restore_preserve_unrelated_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config = home / '.config'
            config.mkdir()
            (config / 'kdeglobals').write_text('[General]\nBrowserApplication=google-chrome.desktop\nKeep=yes\n')
            mime = config / 'mimeapps.list'
            mime.write_text('[Default Applications]\nx-scheme-handler/http=google-chrome.desktop\nimage/png=viewer.desktop\n')
            env = dict(HOME=str(home), XDG_CONFIG_HOME=str(config), XDG_DATA_HOME=str(home / 'data'), XDG_STATE_HOME=str(home / 'state'))
            with patch.dict(os.environ, env), patch.object(installer.subprocess, 'run'):
                with patch('sys.argv', ['install.py']):
                    installer.main()
                    first = mime.read_text()
                    installer.main()
                    self.assertEqual(first, mime.read_text())
                self.assertIn('x-scheme-handler/http=firefox.desktop', first)
                mime.write_text(mime.read_text() + 'audio/flac=player.desktop\n')
                with patch('sys.argv', ['install.py', '--restore']):
                    installer.main()
                self.assertIn('x-scheme-handler/http=google-chrome.desktop', mime.read_text())
                self.assertIn('image/png=viewer.desktop', mime.read_text())
                self.assertIn('audio/flac=player.desktop', mime.read_text())
                self.assertNotIn('application/xhtml+xml=', mime.read_text())
                self.assertIn('Keep=yes', (config / 'kdeglobals').read_text())
                self.assertFalse((home / 'data/applications/firefox.desktop').exists())

    def test_entry_keeps_actions_and_refuses_unknown_exec(self):
        source = '[Desktop Entry]\nExec=/usr/lib/firefox/firefox %u\n[Desktop Action private]\nExec=/usr/lib/firefox/firefox --private-window %u\n'
        entry = installer.desktop_entry(source, Path('/home/test user/launcher'))
        self.assertIn('Exec=/usr/bin/env "/home/test user/launcher" --private-window %u', entry)
        with self.assertRaises(RuntimeError):
            installer.desktop_entry('Exec=unexpected %u\n', Path('/tmp/launcher'))


if __name__ == '__main__':
    unittest.main()
