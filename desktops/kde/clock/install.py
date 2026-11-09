#!/usr/bin/env python3
"""Install the pinned Plasma clock and apply only its owned desktop settings."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import urllib.request

HERE = Path(__file__).resolve().parent
PRESET = json.loads((HERE / 'preset.json').read_text())
SOURCE = json.loads((HERE / 'source.json').read_text())
OWNER = 'dotfiles-desktop-clock'


def run(args, **kwargs):
    return subprocess.run([str(x) for x in args], check=True, text=True, **kwargs)


def plasma(script):
    return run(['qdbus6', 'org.kde.plasmashell', '/PlasmaShell',
                'org.kde.PlasmaShell.evaluateScript', script], capture_output=True).stdout.strip()


def download(url, path, digest):
    if not path.exists():
        temporary = path.with_suffix('.download')
        urllib.request.urlretrieve(url, temporary)
        if hashlib.sha256(temporary.read_bytes()).hexdigest() != digest:
            temporary.unlink()
            raise RuntimeError('Downloaded clock archive failed its SHA-256 check.')
        temporary.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise RuntimeError(f'Clock cache checksum mismatch: {path}')


def install_package():
    user_package = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) / 'plasma/plasmoids' / PRESET['plugin']
    metadata = user_package / 'metadata.json'
    if metadata.exists() and json.loads(metadata.read_text())['KPlugin']['Version'] != SOURCE['version']:
        raise RuntimeError('A different Modern reClock version is already installed; review before replacing it.')
    cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'dotfiles/kde-clock' / SOURCE['version']
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / 'source.tar.gz'
    package = cache / 'modernreclock.plasmoid'
    download(SOURCE['source_url'], archive, SOURCE['source_sha256'])
    download(SOURCE['package_url'], package, SOURCE['package_sha256'])
    source = cache / 'source' / ('KDE-Modern-reClock-' + SOURCE['version'])
    if not (source / 'CMakeLists.txt').exists():
        with tarfile.open(archive) as tar:
            tar.extractall(cache / 'source', filter='data')
    build = cache / 'build'
    run(['cmake', '-S', source, '-B', build, '-DCMAKE_BUILD_TYPE=Release'])
    run(['cmake', '--build', build, '--target', 'modernreclock_backend', '--parallel', '2'])
    qml = Path(run(['/usr/lib/qt6/bin/qtpaths', '--query', 'QT_INSTALL_QML'], capture_output=True).stdout.strip())
    target = qml / 'org/kde/plasma/private/modernreclock'
    files = ['libmodernreclock_backend.so', 'qmldir']
    if any(not (target / name).exists() or (target / name).read_bytes() != (build / name).read_bytes() for name in files):
        run(['pkexec', HERE / 'install-backend', build])
    if not metadata.exists():
        run(['kpackagetool6', '--type', 'Plasma/Applet', '--install', package])


def snapshot_script():
    return '''var out=[];var ds=desktops();for(var i=0;i<ds.length;i++){
var d=ds[i];if(d.screen<0)continue;d.currentConfigGroup=["General"];
var row={id:d.id,screen:d.screen,iconSize:d.readConfig("iconSize",3),widgets:[]};
var ws=d.widgets();for(var j=0;j<ws.length;j++){var w=ws[j];
w.currentConfigGroup=["Dotfiles"];row.widgets.push({id:w.id,type:w.type,owner:w.readConfig("Owner","")});}
out.push(row);}print(JSON.stringify(out));'''


def apply_script(preset=PRESET):
    return 'var preset=' + json.dumps(preset) + ';var owner=' + json.dumps(OWNER) + ''';
var ds=desktops();var out=[];
// Refuse to take over an independently installed copy of the same clock.
for(var i=0;i<ds.length;i++){var d=ds[i];if(d.screen<0)continue;var ws=d.widgets();
for(var j=0;j<ws.length;j++){var w=ws[j];if(w.type!==preset.plugin)continue;
w.currentConfigGroup=["Dotfiles"];if(w.readConfig("Owner","")!==owner)throw new Error("An unmanaged clock already exists");}}
for(var i=0;i<ds.length;i++){var d=ds[i];if(d.screen<0)continue;
var ws=d.widgets();var clock=null;for(var j=0;j<ws.length;j++){if(ws[j].type===preset.plugin){clock=ws[j];break;}}
if(!clock){var g=screenGeometry(d.screen);var width=Math.min(preset.width,g.width*0.35);
var height=Math.min(preset.height,g.height*0.3);var x=Math.max(0,g.width-width-g.width*preset.right_margin_fraction);
var y=Math.max(0,g.height*preset.top_fraction);clock=d.addWidget(preset.plugin,x,y,width,height);
if(!clock)throw new Error("Clock could not be created");
clock.currentConfigGroup=["Dotfiles"];clock.writeConfig("Owner",owner);}
clock.currentConfigGroup=["Appearance"];
for(var key in preset.appearance)clock.writeConfig(key,preset.appearance[key]);
clock.userBackgroundHints="NoBackground";clock.reloadConfig();
d.currentConfigGroup=["General"];d.writeConfig("iconSize",preset.desktop_icon_size);d.reloadConfig();
out.push({desktop:d.id,widget:clock.id,background:clock.userBackgroundHints,geometry:clock.geometry});}
print(JSON.stringify(out));'''


def restore_script(saved):
    return 'var saved=' + json.dumps(saved) + ';var owner=' + json.dumps(OWNER) + ''';
var ds=desktops();for(var i=0;i<ds.length;i++){var d=ds[i];if(d.screen<0)continue;
var prior=null;for(var j=0;j<saved.length;j++){if(saved[j].id===d.id)prior=saved[j];}
if(!prior)throw new Error("Desktop layout changed; review the backup before restoring");}
for(var i=0;i<ds.length;i++){var d=ds[i];if(d.screen<0)continue;
var ws=d.widgets();for(var j=0;j<ws.length;j++){var w=ws[j];w.currentConfigGroup=["Dotfiles"];
if(w.readConfig("Owner","")===owner)w.remove();}
for(var j=0;j<saved.length;j++){if(saved[j].id===d.id){d.currentConfigGroup=["General"];d.writeConfig("iconSize",saved[j].iconSize);d.reloadConfig();}}}
print("Restored desktop icon size and removed the owned clock");'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-only', action='store_true', help='Install clock dependencies without changing desktop layout')
    parser.add_argument('--apply-only', action='store_true', help='Apply an already-installed clock')
    parser.add_argument('--restore', action='store_true', help='Remove the owned clock and restore the original desktop icon size')
    args = parser.parse_args()
    if sum([args.install_only, args.apply_only, args.restore]) > 1:
        parser.error('Choose one mode at a time.')
    if not args.install_only and 'KDE' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        raise RuntimeError('Apply this desktop layout from KDE Plasma.')
    if not args.apply_only and not args.restore:
        install_package()
    if args.install_only:
        return
    state = Path(os.environ.get('XDG_STATE_HOME', Path.home() / '.local/state')) / 'dotfiles/kde-clock'
    state.mkdir(parents=True, exist_ok=True)
    original = state / 'original.json'
    if args.restore:
        print(plasma(restore_script(json.loads(original.read_text()))))
        return
    before = json.loads(plasma(snapshot_script()))
    if not before:
        raise RuntimeError('No active Plasma desktop was found.')
    if not original.exists():
        original.write_text(json.dumps(before, indent=2) + '\n')
    result = plasma(apply_script())
    print(result)
    after = json.loads(plasma(snapshot_script()))
    for desktop in after:
        owned = [w for w in desktop['widgets'] if w['owner'] == OWNER]
        if len(owned) != 1 or int(desktop['iconSize']) != PRESET['desktop_icon_size']:
            raise RuntimeError('Plasma did not confirm the clock and icon-size settings.')
    (state / 'current.json').write_text(result + '\n')


if __name__ == '__main__':
    main()
