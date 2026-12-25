"""the whole game as on a phone held sideways: g.py out step step ...   a step is js:<code> | shot | tap:<css selector> | wait:<ms> | sim:<sec> | xy:<x,y>
options --w --h --dpr --assets"""
import sys, base64, time, re; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--')); serve()
AS = o.get('assets', '/at/'); s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS.lstrip('/') and AS).replace('<script>', f"<script>window.__assets='{AS}';window.__keepFrame=true;window.__SS=2;</script><script>", 1)
open(ROOT+'/test/g.html', 'w', encoding='utf-8').write(s)
with sync_playwright() as p:
    b, pg, errs = launch(p, int(o.get('w', 844)), int(o.get('h', 390)), float(o.get('dpr', 1)), o.get('touch', '1') == '1'); n = 0; pg.set_default_timeout(90000)
    try:
        t = time.time(); boot(pg, 'http://127.0.0.1:8123/test/g.html'); print('boot', round(time.time()-t, 1), 's'); pg.wait_for_timeout(900)
        for q in a[1:]:
            k, _, v = q.partition(':'); t = time.time()
            if k == 'js': r = pg.evaluate(v); print('js', r if r is None or len(str(r)) < 1500 else str(r)[:1500])
            elif k == 'shot': pg.screenshot(path=f'{a[0]}_{n}.png', timeout=90000); print('shot', n, v, round(time.time()-t, 1)); n += 1
            elif k == 'tap': pg.click(v, timeout=60000)
            elif k == 'xy': x, y = map(float, v.split(',')); pg.touchscreen.tap(x, y)
            elif k == 'wait': pg.wait_for_timeout(int(v))
            elif k == 'sim': print(pg.evaluate(f'JSON.stringify(__kr.sim({v}))'))
    except Exception as e: print('EXC', str(e)[:1500]); pg.screenshot(path=f'{a[0]}_err.png', timeout=60000)
    print('\n'.join(errs[:14])); b.close()
