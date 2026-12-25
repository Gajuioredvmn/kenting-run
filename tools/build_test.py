"""the world alone, for looking at"""
import pathlib
r = pathlib.Path('/home/claude/kr'); skip = {'60_hud', '61_arcadehud', '63_ignition', '65_avatars', '82_screens', '84_ghost', '86_endings', '88_runmode', '90_online'}
js = (r/'test/stubs.js').read_text()+'\n'+'\n'.join(p.read_text() for p in sorted((r/'src/js').glob('*.js')) if p.stem not in skip)
css = '@font-face{font-family:"KR Sign";src:url(../assets/sign.woff2)}html,body{margin:0;height:100%;background:#000;overflow:hidden}canvas{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}#px{pointer-events:none}#touch{position:absolute;inset:0}#boot{position:absolute;inset:0;background:#123;color:#fff}'
(r/'test/w.html').write_text('<!doctype html><meta charset=utf-8><style>'+css+'</style><body>'+(r/'src/body.html').read_text()+"<script>window.__keepFrame=1;window.__assets='/at/';(function(){'use strict';\n"+js+'\n})();</script>')
