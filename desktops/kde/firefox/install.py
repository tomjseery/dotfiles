#!/usr/bin/env python3
"""Install Firefox's session-aware launcher and merge owned browser defaults."""
import argparse
import configparser
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MARKER = '# dotfiles Firefox native KDE decorations\n'


def desktop_entry(source, launcher):
    escaped = str(launcher).replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$')
    lines = []
    for line in source.splitlines():
        if line.startswith('Exec='):
            command = line[5:]
            if not command.startswith('/usr/lib/firefox/firefox '):
                raise RuntimeError('Upstream Firefox launch command changed; review before installing.')
            line = f'Exec=/usr/bin/env "{escaped}"' + command[len('/usr/lib/firefox/firefox'):]
        lines.append(line)
    if not any(line.startswith('Exec=') for line in lines):
        raise RuntimeError('Firefox desktop entry has no launch command.')
    return MARKER + '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--restore', action='store_true', help='Restore owned defaults and remove launcher; preserve unrelated settings')
    args = parser.parse_args()
    home = Path.home()
    config = Path(os.environ.get('XDG_CONFIG_HOME', home / '.config'))
    data = Path(os.environ.get('XDG_DATA_HOME', home / '.local/share'))
    launcher = home / '.local/bin/dotfiles-firefox'
    entry = data / 'applications/firefox.desktop'
    if launcher.exists() or launcher.is_symlink():
        if not launcher.is_symlink() or launcher.resolve() != (HERE / 'launch').resolve():
            raise RuntimeError(f'Refusing unrelated launcher: {launcher}')
    if entry.exists() and not entry.read_text().startswith(MARKER):
        raise RuntimeError(f'Refusing unrelated Firefox desktop entry: {entry}')
    spec = importlib.util.spec_from_file_location('settings', REPO / 'scripts/apply-settings.py')
    settings = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(settings)
    defaults = configparser.ConfigParser(interpolation=None)
    defaults.optionxform = str
    defaults.read(REPO / 'core/settings/kconfig/kdeglobals')
    browser = defaults['General']['BrowserApplication']
    if browser != 'firefox.desktop':
        raise RuntimeError('Core browser default must select firefox.desktop.')
    overlays = {
        config / 'kdeglobals': '[General]\nBrowserApplication=' + browser + '\n',
        config / 'mimeapps.list': (REPO / 'core/settings/kconfig/mimeapps.list').read_text(),
    }
    # Preflight all conflicts/merges before touching live files.
    changes = {} if args.restore else {
        entry: desktop_entry(Path('/usr/share/applications/firefox.desktop').read_text(), launcher)
    }
    for target, overlay in overlays.items():
        if target.is_symlink():
            raise RuntimeError(f'Refusing settings symlink: {target}')
        changes[target] = settings.merge_kconfig(target.read_text() if target.exists() else '', overlay)
    state = Path(os.environ.get('XDG_STATE_HOME', home / '.local/state')) / 'dotfiles/kde-firefox'
    backup = state / 'original'
    manifest = backup / 'files.json'
    if args.restore:
        saved = json.loads(manifest.read_text())
        changes = {}
        for target, overlay in overlays.items():
            original = (backup / saved[str(target)]).read_text() if saved[str(target)] else ''
            prior = {(g, k): v for g, k, v in settings.entries(original)}
            text = target.read_text() if target.exists() else ''
            for group, key, value in settings.entries(overlay):
                if (group, key) in prior:
                    text = settings.merge_kconfig(text, group + '\n' + key + '=' + prior[group, key] + '\n')
                else:
                    lines = []
                    current = ''
                    for line in text.splitlines():
                        if line.startswith('[') and line.endswith(']'):
                            current = line
                        if current != group or not line.startswith(key + '='):
                            lines.append(line)
                    text = '\n'.join(lines) + '\n'
            changes[target] = text
    if args.dry_run:
        print('Would restore owned browser defaults.' if args.restore else 'Would install session-aware Firefox launcher and merge browser defaults.')
        return
    backup.mkdir(parents=True, exist_ok=True)
    manifest = backup / 'files.json'
    if not manifest.exists():
        saved = {}
        for index, target in enumerate(changes):
            filename = str(index)
            saved[str(target)] = filename if target.exists() else None
            if target.exists():
                shutil.copy2(target, backup / filename)
        manifest.write_text(json.dumps(saved, indent=2) + '\n')
    launcher.parent.mkdir(parents=True, exist_ok=True)
    if args.restore:
        launcher.unlink(missing_ok=True)
        entry.unlink(missing_ok=True)
    elif not launcher.is_symlink():
        launcher.symlink_to(HERE / 'launch')
    for target, text in changes.items():
        if not target.exists() or target.read_text() != text:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + '.dotfiles-tmp')
            temporary.write_text(text)
            temporary.chmod(target.stat().st_mode & 0o777 if target.exists() else 0o600)
            temporary.replace(target)
    subprocess.run(['kbuildsycoca6'], check=True, capture_output=True)
    subprocess.run(['update-desktop-database', str(entry.parent)], check=True, capture_output=True)
    print('Restored browser defaults and removed launcher.' if args.restore else 'Installed Firefox default browser and native KDE decoration launcher.')
    print('Running Firefox processes keep their existing decorations until restarted.')


if __name__ == '__main__':
    main()
