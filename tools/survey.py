"""stills of places: survey.py out 'path:s[:js]' ... [--assets=/at/] [--cols=3] [--scale=.7]"""
import sys, base64, io; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *; from PIL import Image
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--')); serve(); AS = o.get('assets', '/at/'); cols = int(o.get('cols', 3)); sc = float(o.get('scale', .7))
s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS).replace('<script>', f"<script>window.__assets='{AS}';window.__keepFrame=true;</script><script>", 1); open(ROOT+'/test/s.html', 'w', encoding='utf-8').write(s)
with sync_playwright() as p:
    b, pg, errs = launch(p, 844, 390, 1, True); pg.set_default_timeout(120000); boot(pg, 'http://127.0.0.1:8123/test/s.html'); pg.wait_for_timeout(500)
    pg.evaluate("__kr.halt(true);__kr.exec('show(null);HUD.show=false;TRAFFIC.density=1;PC.v=0;'+(%r||''))" % o.get('js', '')); I = []
    for q in a[1:]:
        f = q.split(':'); path, S = f[0], float(f[1]); js = f[2] if len(f) > 2 else ''
        pg.evaluate(f"__kr.goto({path!r}, {S})"); pg.wait_for_timeout(250)
        if js: pg.evaluate(f"__kr.exec({js!r})")
        pg.evaluate("PCv=__kr.exec('BOT.on=true;RIVALS.list.length=0;PC.v=45;PC.crash=null;PC.yaw=0;for(let i=0;i<40;i++)tick(1/60);PC.crash=null;for(let i=0;i<20;i++)updateCamera(0.05);HUD.msgs.length=0;HUD.pops.length=0;HUD.stamp=null;FX.puffs.length=0;1')")
        u = pg.evaluate("__kr.snap(0.02)"); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); w, h = im.size; I.append(im.resize((int(w*sc), int(h*sc)), Image.LANCZOS if sc < 1 else 0))
    w, h = I[0].size; r = -(-len(I)//cols); S = Image.new('RGB', (w*cols+4*(cols-1), h*r+4*(r-1)), (255, 0, 255))
    for k, i in enumerate(I): S.paste(i, ((k % cols)*(w+4), (k//cols)*(h+4)))
    S.save(a[0]); print('\n'.join(errs[:6])); print(pg.evaluate('JSON.stringify(window.__missing&&__missing()||{})')); b.close()
