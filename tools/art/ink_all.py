"""python ink_all.py part/parts [--force] : the pages of every roadside picture -> art/ink/<sub>/"""
import sys, os; os.environ['INK'] = '1'
part, parts = map(int, sys.argv[1].split('/')); force = '--force' in sys.argv; only = [a[7:].split(',') for a in sys.argv if a.startswith('--only=')]; sys.argv = sys.argv[:1]
import spr, inkpass, artlib, time, traceback
OUT = '/home/claude/kr/art/ink'; subs = {}
import gen_nature; subs.update({k: 'nature' for k in spr.SP if k not in subs})
import gen_street; subs.update({k: 'street' for k in spr.SP if k not in subs})
import gen_marks; subs.update({k: 'marks' for k in spr.SP if k not in subs})
import gen_rails; subs.update({k: 'rails' for k in spr.SP if k not in subs})
import gen_more; subs.update({k: 'more' for k in spr.SP if k not in subs})
def render(path, W, H, ss=3, samples=None): inkpass.passes(artlib.sc, path[:-4], W, H)
spr.render = render; spr.render_id = lambda path, W, H, front=None, ss=1: artlib.render_id(path, W, H, front, 2)
N = sorted(spr.SP); N = [n for n in N if not only or n.split('#')[0] in only[0]]
for j, n in enumerate(N):
    if j % parts != part: continue
    d = f'{OUT}/{subs[n]}'; os.makedirs(d, exist_ok=True)
    if not force and os.path.exists(f'{d}/{spr.fn(n)}.json'): continue
    try: t = time.time(); spr.shoot(n, d); print(j, n, round(time.time()-t, 1), flush=True)
    except Exception as e: print('FAIL', n, e); traceback.print_exc(limit=-3)
print('ALLDONE')
