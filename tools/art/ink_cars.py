"""python ink_cars.py ids... [--what=race,turn,crew] : the pages of the convertibles -> art/ink/cars/<id>/"""
import sys, os; os.environ['INK'] = '1'
import gen_cars, inkpass, artlib, time, cv2, numpy as np
lim = int(os.environ.get('LIM', '9999')); cnt = [0]
gen_cars.OUT = '/home/claude/kr/art/ink'
def render(path, W, H, ss=3, samples=None):
    if os.path.exists(path[:-4]+'.npz') and '--force' not in sys.argv: return
    f = path.replace('/art/ink/', '/art/out/').replace('/tmp/inkc/', '/home/claude/kr/art/out/'); bb = None
    if os.path.exists(f):
        a = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., 3] > 3; ys, xs = np.where(a); w, h = W*3, H*3; m = 14; bb = (max(0, xs.min()-m)/w, min(w, xs.max()+m)/w, 1-min(h, ys.max()+m)/h, 1-max(0, ys.min()-m)/h)
    crew = 'crew_' in path; inkpass.passes(artlib.sc, path[:-4], W, H, bb, 5 if crew else 0, 2 if crew else 1)
def rid(path, W, H, front=None, ss=1):
    if os.path.exists(path) and '--force' not in sys.argv: return
    artlib.render_id(path, W, H, front, 2)
gen_cars.render = render; gen_cars.render_id = rid
if __name__ == '__main__':
    ids = [a for a in sys.argv[1:] if not a.startswith('--')] or list(gen_cars.CARS); what = next((a[7:].split(',') for a in sys.argv if a.startswith('--what=')), ['race', 'crew', 'turn'])
    if 'LIM' in os.environ: gen_cars.YAWS = gen_cars.YAWS[:lim]; gen_cars.OUT = '/tmp/inkc'
    for i in ids: gen_cars.run(i, what)
