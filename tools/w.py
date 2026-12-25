"""look at the world: w.py out piece:s[:x] ... [--car=i] [--w=844] [--js=...]"""
import sys, base64, time; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--')); serve()
with sync_playwright() as p:
    b, pg, errs = launch(p, int(o.get('w', 844)), int(o.get('h', 390)), float(o.get('dpr', 1)))
    try:
        t = time.time(); boot(pg, 'http://127.0.0.1:8123/test/w.html'); print('boot', round(time.time()-t, 1), 's', pg.evaluate('__kr.G.bootMs'))
        pg.evaluate("__kr.halt(true)")
        if 'js' in o: print(pg.evaluate(o['js']))
        for i, q in enumerate(a[1:]):
            f = q.split(':'); pi, s, x, extra = f[0], float(f[1]), f[2] if len(f) > 2 and f[2] else 'null', f[3] if len(f) > 3 else ''
            if extra: pg.evaluate(extra)
            t = time.time(); pg.evaluate(f"__kr.goto({pi!r}, {s}, {x})"); u = pg.evaluate("__kr.snap()"); open(f'{a[0]}_{i}.png', 'wb').write(base64.b64decode(u.split(',')[1])); print(q, round(time.time()-t, 2), 's', pg.evaluate('JSON.stringify(__kr.RV.stats)'))
    except Exception as e: print('EXC', str(e)[:1500])
    print('\n'.join(errs[:12])); print(pg.evaluate('JSON.stringify(window.__missing&&__missing()||{})') if not errs else ''); b.close()
