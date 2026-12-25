"""stills of places: pl.py out.png 's1:300,s2s:900,...' [--cols --scale --when=day|night|dusk --hud=1]"""
import sys, base64, io; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *; from PIL import Image
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--')); serve(); AS = o.get('assets', '/assets2/'); sc = float(o.get('scale', .5)); cols = int(o.get('cols', 3)); FS = float(o.get('ss', 2))
s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS).replace('<script>', f"<script>window.__assets='{AS}';window.__keepFrame=true;window.__SS={FS};</script><script>", 1); open(ROOT+'/test/d.html', 'w', encoding='utf-8').write(s)
with sync_playwright() as p:
    b, pg, errs = launch(p, 844, 390, 2, True); pg.set_default_timeout(400000)
    try: boot(pg, 'http://127.0.0.1:8123/test/d.html')
    except Exception: print(errs[:6]); raise SystemExit
    pg.evaluate("__kr.halt(true);__kr.exec(%r)" % ("show(null);UI.when=%r;" % o.get('when', 'day')+o.get('js', '')+";startPlay();IGN.on=false;RACE.state='run';RACE.countdown=0;BOT.on=true;BOT.forks=[];1")); I = []
    for q in a[1].split(','):
        id, d = q.split(':'); pg.evaluate("([i,d])=>{__kr.run();__kr.goto(i,+d);__kr.exec('PC.v=42;HUD.show=%s;for(let i=0;i<40;i++){tick(1/60);updateCamera(1/60)}updateBackdrop();render();1')}" % ('true' if o.get('hud') else 'false'), [id, d]); pg.wait_for_timeout(260)
        u = pg.evaluate("__kr.exec(`(()=>{updateBackdrop();render();const c=canvas(view.width,view.height),g=c.getContext('2d');g.drawImage(view,0,0);g.drawImage(hudView,0,0,c.width,c.height);return c.toDataURL('image/jpeg',.95)})()`)"); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); I.append(im.resize((int(im.width*sc), int(im.height*sc)), Image.LANCZOS) if sc != 1 else im)
    w, h = I[0].size; r = -(-len(I)//cols); S = Image.new('RGB', (w*cols+4*(cols-1), h*r+4*(r-1)), (255, 0, 255))
    for k, i in enumerate(I): S.paste(i, ((k % cols)*(w+4), (k//cols)*(h+4)))
    S.save(a[0]); print('\n'.join(errs[:8])); b.close()
