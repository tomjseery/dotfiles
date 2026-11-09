#!/usr/bin/env python3
"""Small KDE-only wallpaper collection; artwork and runtime state stay outside Git."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote, urlparse

HERE = Path(__file__).resolve().parent
SNAPSHOT = '''var r=[];var ds=desktops();for(var i=0;i<ds.length;i++){
var d=ds[i];if(d.screen<0)continue;var p=d.wallpaperPlugin;
d.currentConfigGroup=["Wallpaper",p,"General"];
r.push({id:d.id,plugin:p,image:d.readConfig("Image",""),fillMode:d.readConfig("FillMode",2)});
}print(JSON.stringify(r));'''


def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=20).stdout.strip()


def plasma(script):
    return run(['qdbus6', 'org.kde.plasmashell', '/PlasmaShell',
                'org.kde.PlasmaShell.evaluateScript', script])


def require_kde():
    if 'KDE' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        raise RuntimeError('Wallpaper switching is available only in a KDE Plasma session.')


def atomic_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def image_path(value):
    return Path(unquote(urlparse(value).path) if value.startswith('file:') else value)


class Collection:
    def __init__(self, manifest=HERE / 'collection.json', state=None):
        data = json.loads(Path(manifest).read_text())
        root = Path(data['asset_root']).expanduser().resolve()
        self.items = data['wallpapers']
        if not self.items or len({x['id'] for x in self.items}) != len(self.items):
            raise ValueError('The collection must contain unique wallpaper IDs.')
        for item in self.items:
            path = (root / item['file']).resolve()
            if not path.is_relative_to(root):
                raise ValueError('Wallpaper path leaves the collection directory.')
            item['path'] = path
        self.state = Path(state) if state else Path(os.environ.get(
            'XDG_STATE_HOME', str(Path.home() / '.local/state'))) / 'dotfiles/kde-wallpapers'

    @contextmanager
    def locked(self):
        require_kde()
        self.state.mkdir(parents=True, exist_ok=True)
        with (self.state / 'lock').open('w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def snapshot(self):
        result = json.loads(plasma(SNAPSHOT))
        if not result:
            raise RuntimeError('No active Plasma desktop was found.')
        return result

    def current_index(self, snapshot=None):
        desktops = self.snapshot() if snapshot is None else snapshot
        for i, item in enumerate(self.items):
            if all(d['plugin'] == 'org.kde.image' and image_path(d['image']) == item['path']
                   for d in desktops):
                return i
        return None

    def apply(self, index=None, step=None):
        with self.locked():
            before = self.snapshot()
            if step is not None:
                current = self.current_index(before)
                index = ((current + step) % len(self.items) if current is not None
                         else (0 if step > 0 else len(self.items) - 1))
            item = self.items[index]
            if not item['path'].is_file():
                raise FileNotFoundError(f"Wallpaper is missing: {item['path']}")
            original = self.state / 'original.json'
            if not original.exists():
                atomic_json(original, before)
            run(['plasma-apply-wallpaperimage', '--fill-mode', 'preserveAspectCrop', str(item['path'])])
            if self.current_index() != index:
                raise RuntimeError('Plasma did not confirm the selected wallpaper.')
            atomic_json(self.state / 'current.json', {'id': item['id']})
            return index

    def restore(self):
        with self.locked():
            saved = json.loads((self.state / 'original.json').read_text())
            active = {d['id'] for d in self.snapshot()}
            if {d['id'] for d in saved} != active:
                raise RuntimeError('Desktop layout changed; the original wallpaper backup needs review.')
            script = 'var saved=' + json.dumps(saved) + ''';var ds=desktops();
for(var i=0;i<ds.length;i++){var d=ds[i];for(var j=0;j<saved.length;j++){
var s=saved[j];if(d.id!=s.id)continue;d.wallpaperPlugin=s.plugin;
if(s.plugin=="org.kde.image"){d.currentConfigGroup=["Wallpaper",s.plugin,"General"];
d.writeConfig("Image",s.image);d.writeConfig("FillMode",s.fillMode);}}}'''
            plasma(script)
            actual = {d['id']: d for d in self.snapshot()}
            if any(actual[d['id']] != d for d in saved):
                raise RuntimeError('Plasma did not confirm the restored wallpaper.')
            (self.state / 'current.json').unlink(missing_ok=True)


def picker(collection):
    from PyQt6.QtCore import QSize, Qt
    from PyQt6.QtGui import QIcon, QPixmap
    from PyQt6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QLabel,
                                QListWidget, QListWidgetItem, QMessageBox,
                                QPushButton, QVBoxLayout)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setDesktopFileName('dotfiles-kde-wallpapers')
    app.setApplicationName('KDE Wallpapers')
    dialog = QDialog()
    dialog.setWindowTitle('Wallpapers')
    dialog.resize(1100, 650)
    layout = QVBoxLayout(dialog)
    preview = QLabel()
    preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    preview.setMinimumSize(640, 270)
    layout.addWidget(preview, 1)
    title = QLabel()
    title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title)
    choices = QListWidget()
    choices.setViewMode(QListWidget.ViewMode.IconMode)
    choices.setFlow(QListWidget.Flow.LeftToRight)
    choices.setGridSize(QSize(210, 108))
    choices.setWordWrap(True)
    choices.setMovement(QListWidget.Movement.Static)
    choices.setWrapping(False)
    choices.setIconSize(QSize(180, 76))
    choices.setFixedHeight(130)
    for entry in collection.items:
        item = QListWidgetItem(QIcon(str(entry['path'])), entry['title'])
        item.setToolTip(entry['source'] + '\n' + str(entry['path']))
        choices.addItem(item)
    layout.addWidget(choices)
    buttons = QHBoxLayout()
    layout.addLayout(buttons)
    previous = QPushButton('Previous')
    restore = QPushButton('Restore original')
    apply = QPushButton('Apply wallpaper')
    next_button = QPushButton('Next')
    for button in (previous, restore, apply, next_button):
        buttons.addWidget(button)
    apply.setDefault(True)

    def show_selection():
        entry = collection.items[choices.currentRow()]
        pixmap = QPixmap(str(entry['path']))
        preview.setPixmap(pixmap.scaled(preview.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation))
        title.setText(entry['title'] if not pixmap.isNull() else 'Missing artwork: ' + str(entry['path']))
        apply.setEnabled(not pixmap.isNull())

    def action(callback):
        try:
            callback()
            current = collection.current_index()
            title.setText('Original wallpaper restored' if current is None
                          else 'Applied: ' + collection.items[current]['title'])
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            QMessageBox.warning(dialog, 'Wallpaper could not be changed', str(error))

    choices.currentRowChanged.connect(show_selection)
    previous.clicked.connect(lambda: choices.setCurrentRow((choices.currentRow() - 1) % len(collection.items)))
    next_button.clicked.connect(lambda: choices.setCurrentRow((choices.currentRow() + 1) % len(collection.items)))
    apply.clicked.connect(lambda: action(lambda: collection.apply(choices.currentRow())))
    choices.itemDoubleClicked.connect(lambda _: action(lambda: collection.apply(choices.currentRow())))
    restore.clicked.connect(lambda: action(collection.restore))
    restore.setEnabled((collection.state / 'original.json').exists())
    apply.clicked.connect(lambda: restore.setEnabled((collection.state / 'original.json').exists()))
    choices.setCurrentRow(collection.current_index() or 0)
    old_resize = dialog.resizeEvent
    def resized(event):
        old_resize(event)
        show_selection()
    dialog.resizeEvent = resized
    dialog.show()
    return app.exec()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='pick', choices=['pick', 'next', 'previous', 'restore', 'current'])
    parser.add_argument('--manifest', type=Path, default=HERE / 'collection.json')
    args = parser.parse_args()
    try:
        require_kde()
        collection = Collection(args.manifest)
        if args.action == 'pick':
            return picker(collection)
        if args.action == 'restore':
            collection.restore()
        elif args.action == 'current':
            index = collection.current_index()
            print(collection.items[index]['title'] if index is not None else 'Outside collection')
        else:
            index = collection.apply(step=1 if args.action == 'next' else -1)
            print(collection.items[index]['title'])
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        print(f'kde-wallpaper: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
