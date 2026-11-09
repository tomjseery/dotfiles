#!/usr/bin/env python3
"""Enable engine-native autoscroll for installed Gecko runtimes, without app names."""
import os
from pathlib import Path
import subprocess

PREFERENCES = '''// Managed by dotfiles/core/mouse: native Gecko middle-click behaviour.
pref("general.autoScroll", true);
pref("middlemouse.paste", false);
pref("middlemouse.contentLoadURL", false);
'''


def engine_directories(paths):
    for path in sorted(set(paths)):
        if path.endswith('/application.ini'):
            directory = Path(path).parent
            if (directory / 'libxul.so').is_file() and (directory / 'defaults/pref').is_dir():
                yield directory


def install_defaults(directory):
    # Application defaults load after GRE defaults/pref and can overwrite
    # them. Use the application preferences directory, after omni.ja.
    app = directory / 'browser' if (directory / 'browser/omni.ja').is_file() else directory
    target = app / 'defaults/preferences/zz-dotfiles-mouse.js'
    if target.exists() and target.read_text() != PREFERENCES and not target.read_text().startswith('// Managed by dotfiles/core/mouse:'):
        raise RuntimeError(f'Refusing unrelated preference file: {target}')
    if not target.exists() or target.read_text() != PREFERENCES:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(PREFERENCES)
        target.chmod(0o644)
    obsolete = directory / 'defaults/pref/zz-dotfiles-mouse.js'
    if obsolete.is_file() and obsolete.read_text() == PREFERENCES:
        obsolete.unlink()


def main():
    if os.geteuid() != 0:
        raise SystemExit('Native-engine defaults must be installed through pkexec.')
    listing = subprocess.check_output(['pacman', '-Qlq'], text=True).splitlines()
    for directory in engine_directories(listing):
        install_defaults(directory)
        print('Native autoscroll defaults:', directory)



if __name__ == '__main__':
    main()
