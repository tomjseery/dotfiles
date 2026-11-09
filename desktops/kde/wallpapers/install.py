#!/usr/bin/env python3
"""Install this component only; no panel, theme or session configuration."""
import argparse
import ast
import os
from pathlib import Path
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ACTIONS = [('dotfiles-kde-wallpapers', 'Wallpapers', 'pick', 'Meta+Alt+W'),
           ('dotfiles-kde-wallpaper-next', 'Next wallpaper', 'next', 'Meta+Alt+PgDown'),
           ('dotfiles-kde-wallpaper-previous', 'Previous wallpaper', 'previous', 'Meta+Alt+PgUp')]


def run(args):
    return subprocess.run(args, check=True, text=True, capture_output=True, timeout=20).stdout.strip()


def dbus(method, *args):
    return run(['gdbus', 'call', '--session', '--dest', 'org.kde.kglobalaccel',
                '--object-path', '/kglobalaccel', '--method', 'org.kde.KGlobalAccel.' + method, *args])


def main():
    from PyQt6.QtGui import QKeySequence
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files-only', action='store_true', help='Install launchers without contacting the session bus')
    parser.add_argument('--remove', action='store_true', help='Remove this component; keep wallpaper and backups')
    args = parser.parse_args()
    if not args.files_only and 'KDE' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        raise RuntimeError('Register shortcuts from the KDE session, or use --files-only.')
    data = Path(os.environ.get('XDG_DATA_HOME', str(Path.home() / '.local/share')))
    command = Path.home() / '.local/bin/kde-wallpaper'
    wrapper = '#!/usr/bin/env bash\nset -euo pipefail\nexec /usr/bin/python3 ' + shlex.quote(str(HERE / 'wallpapers.py')) + ' "$@"\n'
    files = {command: wrapper}
    for component, name, action, shortcut in ACTIONS:
        # Desktop Entry Exec uses double quotes, unlike shell single quotes.
        executable = str(command).replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$')
        files[data / 'applications' / (component + '.desktop')] = (
            '# dotfiles KDE wallpaper switcher\n[Desktop Entry]\nType=Application\n'
            f'Name={name}\nExec="{executable}" {action}\nIcon=preferences-desktop-wallpaper\n'
            'Terminal=false\nOnlyShowIn=KDE;\nCategories=Settings;DesktopSettings;\n'
            'X-KDE-GlobalAccel-CommandShortcut=true\n' + ('NoDisplay=true\n' if action != 'pick' else ''))
    # Refuse unrelated launchers before changing anything. A previous checkout may own ours.
    for path in files:
        if path.exists():
            text = path.read_text()
            owned = ('/wallpapers/wallpapers.py' in text if path == command
                     else text.startswith('# dotfiles KDE wallpaper switcher\n'))
            if not owned:
                raise RuntimeError(f'Refusing to replace unrelated file: {path}')
    if not args.files_only and not args.remove:
        for component, name, action, shortcut in ACTIONS:
            key = QKeySequence(shortcut)[0].toCombined()
            available = dbus('isGlobalShortcutAvailable', str(key), component + '.desktop') == '(true,)'
            owner = ast.literal_eval(dbus('action', str(key)))[0] if not available else []
            if not available and owner[:2] != [component + '.desktop', '_launch']:
                raise RuntimeError(f'{shortcut} is already assigned; no shortcut was replaced.')
    if args.remove:
        if not args.files_only:
            for component, *_ in ACTIONS:
                dbus('unregister', component + '.desktop', '_launch')
                run(['kwriteconfig6', '--file', 'kglobalshortcutsrc', '--group', 'services',
                     '--group', component + '.desktop', '--key', '_launch', '--delete'])
        for path in files:
            path.unlink(missing_ok=True)
    else:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        command.chmod(0o755)
        if not args.files_only:
            run(['kbuildsycoca6'])
            for component, name, action, shortcut in ACTIONS:
                identity = repr([component + '.desktop', '_launch', name, name])
                key = QKeySequence(shortcut)[0].toCombined()
                dbus('doRegister', identity)
                result = dbus('setShortcut', identity, f'[{key}]', '6')
                if str(key) not in result:
                    raise RuntimeError(f'Could not register {shortcut}: {result}')
                run(['kwriteconfig6', '--file', 'kglobalshortcutsrc', '--group', 'services',
                     '--group', component + '.desktop', '--key', '_launch', shortcut])
    print('Removed wallpaper switcher launchers.' if args.remove else 'Installed wallpaper switcher launchers.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
