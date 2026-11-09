import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('clock_install', ROOT / 'desktops/kde/clock/install.py')
clock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clock)


class ClockTests(unittest.TestCase):
    def test_corrupt_cache_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            cached = Path(directory) / 'clock.zip'
            cached.write_bytes(b'wrong archive')
            with self.assertRaises(RuntimeError):
                clock.download('https://invalid.example', cached, '0' * 64)

    def test_existing_other_version_refuses_before_download_or_install(self):
        with tempfile.TemporaryDirectory() as directory:
            metadata = Path(directory) / 'plasma/plasmoids' / clock.PRESET['plugin'] / 'metadata.json'
            metadata.parent.mkdir(parents=True)
            metadata.write_text(json.dumps({'KPlugin': {'Version': 'other'}}))
            with patch.dict(os.environ, XDG_DATA_HOME=directory), patch.object(clock, 'download') as download, patch.object(clock, 'run') as run:
                with self.assertRaises(RuntimeError):
                    clock.install_package()
                download.assert_not_called()
                run.assert_not_called()

    def engine(self):
        from PyQt6.QtCore import QCoreApplication
        from PyQt6.QtQml import QJSEngine
        self.app = QCoreApplication.instance() or QCoreApplication([])
        engine = QJSEngine()
        engine.evaluate('''var addCount=0;
var desktop={id:236,screen:0,config:{iconSize:3},items:[],readConfig:function(k,d){return k in this.config?this.config[k]:d;},writeConfig:function(k,v){this.config[k]=v;},reloadConfig:function(){},widgets:function(){return this.items.slice();},addWidget:function(name,x,y,width,height){addCount++;var widget={id:263,type:name,config:{},geometry:{x:x,y:y,width:width,height:height},readConfig:this.readConfig,writeConfig:this.writeConfig,reloadConfig:this.reloadConfig,remove:function(){desktop.items=desktop.items.filter(function(w){return w!==widget;});}};this.items.push(widget);return widget;}};
function desktops(){return [desktop];}function screenGeometry(){return {width:2560,height:1080};}function print(){}''')
        return engine

    def test_apply_is_idempotent_and_places_only_one_owned_clock(self):
        engine = self.engine()
        for _ in range(2):
            result = engine.evaluate(clock.apply_script())
            self.assertFalse(result.isError(), result.toString())
        self.assertEqual(engine.evaluate('addCount').toInt(), 1)
        self.assertEqual(engine.evaluate('desktop.config.iconSize').toInt(), 2)
        self.assertGreater(engine.evaluate('desktop.items[0].geometry.x').toNumber(), 1900)
        self.assertEqual(engine.evaluate('desktop.items[0].userBackgroundHints').toString(), 'NoBackground')

    def test_unmanaged_clock_is_not_overwritten(self):
        engine = self.engine()
        engine.evaluate('desktop.addWidget(' + json.dumps(clock.PRESET['plugin']) + ',0,0,100,100);')
        result = engine.evaluate(clock.apply_script())
        self.assertTrue(result.isError())
        self.assertEqual(engine.evaluate('desktop.config.iconSize').toInt(), 3)
        self.assertEqual(engine.evaluate('addCount').toInt(), 1)

    def test_restore_preserves_unrelated_widget(self):
        engine = self.engine()
        engine.evaluate(clock.apply_script())
        engine.evaluate('desktop.addWidget("unrelated",0,0,50,50);')
        result = engine.evaluate(clock.restore_script([{'id': 236, 'iconSize': 3}]))
        self.assertFalse(result.isError(), result.toString())
        self.assertEqual(engine.evaluate('desktop.config.iconSize').toInt(), 3)
        self.assertEqual(engine.evaluate('desktop.items.length').toInt(), 1)
        self.assertEqual(engine.evaluate('desktop.items[0].type').toString(), 'unrelated')


if __name__ == '__main__':
    unittest.main()
