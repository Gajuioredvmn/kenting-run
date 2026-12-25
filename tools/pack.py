"""All finished renders -> hard pixels -> 2048 pages.  python pack.py [scenery|traffic|cars|ground|all]"""
import sys, os, json, glob, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, '/home/claude/kr/tools/art'); import pix
OUT = '/home/claude/kr/art/out'; AS = os.environ.get('KR_AS', '/home/claude/kr/assets'); CACHE = os.environ.get('KR_PX', '/home/claude/kr/art/px'); DIRS = os.environ.get('KR_DIRS', ','.join(f'{OUT}/{d}' for d in ('nature', 'street', 'marks', 'rails'))).split(','); TRD = os.environ.get('KR_TR', f'{OUT}/traffic'); os.makedirs(AS, exist_ok=True); os.makedirs(CACHE, exist_ok=True); S = 2048
def hard(im3, line=.60, n=48, sharp=.5, thr=.42, sat=1.12, k=3, c=1.12):
    im = pix.down(im3, k); a = im[..., 3]; s = a > thr; rgb = pix.curve(pix.sharpen(im[..., :3], a, sharp), c=c, sat=sat); rgb = pix.quant(rgb, s, n) if n else rgb
    o = np.zeros(im.shape, np.float32); o[..., :3] = rgb*s[..., None]; o[..., 3] = s
    if line < 1: e = pix.outline(s.astype(np.float32), inside=True); o[e, :3] *= line
    return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
def one(j):
    """(png, id png, cache name, options) -> cached hard picture and light mask"""
    f, fi, key, o = j; c = f'{CACHE}/{key}.npz'; st = os.path.getmtime(f)+hash(json.dumps(o, sort_keys=True)) % 9973*0
    if os.path.exists(c):
        z = np.load(c)
        if float(z['t']) == st and str(z['o']) == json.dumps(o, sort_keys=True): return key
    im = hard(pix.load(f), **o); L = cv2.imread(fi, cv2.IMREAD_UNCHANGED) if fi and os.path.exists(fi) else None
    if L is None: L = np.zeros(im.shape, np.uint8)
    L = cv2.cvtColor(L, cv2.COLOR_BGRA2RGBA) if L.shape[2] == 4 else L; h, w = im.shape[:2]; L = L[:h, :w]; q = np.zeros((h, w, 3), np.uint8); q[:L.shape[0], :L.shape[1]] = L[..., :3]*(L[..., 3:] > 90); q[im[..., 3] == 0] = 0
    np.savez(c, im=im, L=q, t=st, o=json.dumps(o, sort_keys=True)); return key
def shelf(items, W=S, H=S, pad=4):
    """items [(key,w,h)] -> {key:(page,x,y)}: skyline packing, tallest first"""
    pages = []; pos = {}
    for key, w, h in sorted(items, key=lambda t: (-t[2], -t[1])):
        w2, h2 = w+pad*2, h+pad*2; done = False
        for pi, sk in enumerate(pages+[None]):
            if sk is None: sk = [[0, 0, W]]; pages.append(sk)
            best = None
            for i in range(len(sk)):
                x = sk[i][0]
                if x+w2 > W: break
                y, j, r = 0, i, w2
                while r > 0: y = max(y, sk[j][1]); r -= sk[j][2]; j += 1
                if y+h2 <= H and (best is None or y+h2 < best[0]): best = (y+h2, x, y)
            if best:
                t, x, y = best; n = []; 
                for a, b, c in sk:
                    e = a+c
                    if e <= x or a >= x+w2: n.append([a, b, c]); continue
                    if a < x: n.append([a, b, x-a])
                    if e > x+w2: n.append([x+w2, b, e-x-w2])
                n.append([x, t, w2]); n.sort(); m = [n[0]]
                for q in n[1:]:
                    if q[1] == m[-1][1]: m[-1][2] += q[2]
                    else: m.append(q)
                sk[:] = m; pos[key] = (pi, x+pad, y+pad); done = True; break
        assert done, key
    return pos, len(pages)
def trim(im, L):
    ys, xs = np.where(im[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; return im[y0:y1, x0:x1], L[y0:y1, x0:x1], x0, y0
def webp(path, a, lossless=True, q=100): Image.fromarray(a).save(path, 'WEBP', lossless=lossless, quality=q, method=4, exact=False); return os.path.getsize(path)
def pages(keys, H=S, flat=()):
    """packs the cached pictures; returns the page pictures and the places"""
    P = {}; it = []; pics = {}
    for k in keys:
        z = np.load(f'{CACHE}/{k}.npz'); im, L = z['im'], z['L']
        if k in flat: x0 = y0 = 0
        else: im, L, x0, y0 = trim(im, L)
        pics[k] = (im, L, int(x0), int(y0)); it.append((k, im.shape[1], im.shape[0]))
    pos, n = shelf(it, S, H); A = [np.zeros((H, S, 4), np.uint8) for _ in range(n)]; B = [np.zeros((H, S, 3), np.uint8) for _ in range(n)]
    for k, (pi, x, y) in pos.items():
        im, L, x0, y0 = pics[k]; h, w = im.shape[:2]
        if k in flat: A[pi][y-4:y+h+4, x-4:x+w+4] = cv2.copyMakeBorder(im, 4, 4, 4, 4, cv2.BORDER_REPLICATE); B[pi][y-4:y+h+4, x-4:x+w+4] = cv2.copyMakeBorder(L, 4, 4, 4, 4, cv2.BORDER_REPLICATE)
        else: A[pi][y:y+h, x:x+w] = im; B[pi][y:y+h, x:x+w] = L
        P[k] = (pi, x, y, w, h, x0, y0)
    return A, B, P
def run(jobs):
    with ProcessPoolExecutor(2) as ex: return list(ex.map(one, jobs, chunksize=4))
def scenery():
    jobs = []; meta = {}; flat = set()
    for d in DIRS:
        for f in sorted(glob.glob(f'{d}/*.json')):
            m = json.load(open(f)); b = f[:-5]; k = os.path.basename(b); fl = bool(m.get('flat')); meta[k] = m
            if fl: flat.add(k)
            jobs.append((b+'.png', b+'_id.png', k, dict(line=1.0 if fl else .62, n=56 if fl or max(m['w'], m['h']) > 300 else 40, thr=.5 if fl else .40)))
    run(jobs); A, B, P = pages([j[2] for j in jobs], flat=flat); tot = 0; J = {}
    for i, a in enumerate(A): tot += webp(f'{AS}/p{i}.webp', a); l = cv2.resize(B[i][..., 2], (S//2, S//2), interpolation=cv2.INTER_AREA); tot += webp(f'{AS}/l{i}.webp', np.repeat(l[..., None], 3, 2))
    for k, (pi, x, y, w, h, x0, y0) in P.items():
        m = meta[k]; J[m['name']] = [pi, x, y, w, h, round(m['ppm'], 3), round(m['ax']-x0, 1), round(m['ay']-y0, 1), {q: v for q, v in m.items() if q in ('sway', 'collide', 'wall', 'flat', 'anchor', 'wh', 'glow')}]
    print('scenery', len(J), 'pages', len(A), tot//1024, 'KB'); return dict(n=len(A), spr=J)
def traffic():
    jobs = []; T = {}
    for f in sorted(glob.glob(f'{TRD}/*.json')):
        m = json.load(open(f)); t = os.path.basename(f)[:-5]; T[t] = m
        for i, fr in enumerate(m['fr']): jobs.append((f'{TRD}/{t}_{i}.png', f'{TRD}/{t}_{i}_id.png', f'tr_{t}_{i}', dict(line=.55, n=44, thr=.42)))
    if not jobs: return None
    run(jobs); A, B, P = pages([j[2] for j in jobs]); tot = sum(webp(f'{AS}/t{i}.webp', a)+webp(f'{AS}/tm{i}.webp', B[i]) for i, a in enumerate(A)); J = {}
    for t, m in T.items():
        fr = []
        for i, q in enumerate(m['fr']): pi, x, y, w, h, x0, y0 = P[f'tr_{t}_{i}']; fr.append([q['yaw'], pi, x, y, w, h, round(q['ax']-x0, 1), round(q['ay']-y0, 1)])
        J[t] = dict(ppm=m['ppm'], len=m['len'], wid=m['wid'], h=m['h'], fr=fr)
    print('traffic', len(J), 'pages', len(A), tot//1024, 'KB'); return dict(n=len(A), v=J)
def cars():
    J = {}; tot = 0
    for d in sorted(glob.glob(f'{OUT}/cars/*/meta.json')):
        cid = d.split('/')[-2]; b = os.path.dirname(d); m = json.load(open(d));
        if 'crew' not in m or 'turn' not in m: continue
        r = []; t = []; o = dict(line=.5, n=0, thr=.42)
        for i in range(len(m['race'])): r.append((f'{b}/race_{i}.png', f'{b}/raceid_{i}.png', f'{cid}_r{i}', o))
        for i in range(len(m['crew'])): r.append((f'{b}/crew_{i}.png', None, f'{cid}_c{i}', dict(line=.55, n=40, thr=.42)))
        for i in range(len(m['turn'])): t.append((f'{b}/turn_{i}.png', f'{b}/turnid_{i}.png', f'{cid}_t{i}', o))
        run(r+t); C = dict(m)
        # where the body ends above each back tyre, and how wide it is there: the game lets the tyres show below it
        for i, q in enumerate(C['race']):
            if abs(q['yaw']) > 27: continue
            al = np.load(f'{CACHE}/{cid}_r{i}.npz')['im'][..., 3] > 0; b2 = []
            for j in (0, 1): x = int(q['wheels'][j][0]); ys = np.where(al[:, max(0, x-6):x+7].any(1))[0]; b2.append(int(ys.max()) if len(ys) else int(q['wheels'][j][1]))
            xs = np.where(al[max(0, min(b2)-12)])[0]; q['bot'] = b2; q['ext'] = [int(xs.min()), int(xs.max())]
        for nm, jobs in (('race', r), ('turn', t)):
            A, B, P = pages([j[2] for j in jobs]); C[nm+'N'] = len(A)
            for i, a in enumerate(A): ys = np.where(a[..., 3].any(1))[0].max()+5; h = min(S, (ys+63)//64*64); tot += webp(f'{AS}/car_{cid}_{nm}{i}.webp', a[:h]); tot += webp(f'{AS}/car_{cid}_{nm}{i}m.webp', B[i][:h])
            C[nm+'P'] = {k[len(cid)+1:]: P[k] for k in P}
        J[cid] = C
    print('cars', len(J), tot//1024, 'KB'); return J
def ground():
    fs = sorted(glob.glob(f'{OUT}/ground/*.png')); n = len(fs); im = np.vstack([cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB) for f in fs]); sz = webp(f'{AS}/ground.webp', im, False, 90); print('ground', n, sz//1024, 'KB'); return [os.path.basename(f)[:-4] for f in fs]
if __name__ == '__main__':
    what = sys.argv[1:] or ['all']; f = f'{AS}/atlas.json'; J = json.load(open(f)) if os.path.exists(f) else {}
    for n, g in (('ground', ground), ('scenery', scenery), ('traffic', traffic), ('cars', cars)):
        if n in what or 'all' in what: J[n] = g()
    json.dump(J, open(f, 'w'), ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)); print(os.path.getsize(f)//1024, 'KB json')
