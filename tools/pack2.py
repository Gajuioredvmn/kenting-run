"""Pages from inkpass -> drawings -> 2048 atlases.  python pack2.py [scenery|traffic|cars|ground|brush|all]   (KR_AS: where to)"""
import sys, os, json, glob, numpy as np, cv2, hashlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, '/home/claude/kr/tools/art'); sys.path.insert(0, '/home/claude/kr/tools')
import brush, drawcar; from pack import shelf
cv2.setNumThreads(1)
INK = '/home/claude/kr/art/ink'; OUT = '/home/claude/kr/art/out'; AS = os.environ.get('KR_AS', '/home/claude/kr/assets2'); C = '/home/claude/kr/art/px2'; os.makedirs(AS, exist_ok=True); os.makedirs(C, exist_ok=True); S = 2048; PAD = 8
VER = {'s': '5', 'c': '2', 't': '2'}
u8 = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
def cached(key, src, ver, make):
    f = f'{C}/{key}.npz'; t = f'{os.path.getmtime(src)}|{ver}'
    if os.path.exists(f):
        try:
            z = np.load(f)
            if str(z['t']) == t: return
        except Exception: pass
    im, L = make(); np.savez(f, im=im, L=L, t=t)
def mask(f, h, w):
    L = np.zeros((h, w, 3), np.uint8)
    if f and os.path.exists(f): q = cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); q = q[:h, :w]; L[:q.shape[0], :q.shape[1]] = q[..., :3]*(q[..., 3:] > 90)
    return L
def spr_job(b):
    k = os.path.basename(b)
    def make(): J = json.load(open(b+'.json')); P = np.load(b+'.npz'); im = u8(brush.draw(P, J['ppm']*4, seed=brush.seedof(k), flat=bool(J.get('flat')))); return im, mask(b+'_id.png', *im.shape[:2])
    try: cached('s_'+k, b+'.npz', VER['s'], make)
    except Exception as e: print('FAIL', k, repr(e)); return None
    return b
def photo(f): return cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)/255 if os.path.exists(f) else None
def car_job(j):
    key, npz, idf, ph, ppm, kind = j
    def make():
        P = np.load(npz); H, W = P['id'].shape; I = mask(idf, H//2, W//2) if idf else None; im = u8(drawcar.drawcar(P, photo(ph) if ph else None, I, ppm*4, seed=brush.seedof(key.split('_')[0] if kind != 't' else key.rsplit('_', 1)[0]))); return im, (I if I is not None else np.zeros((H//2, W//2, 3), np.uint8))
    try: cached(key, npz, VER['t' if kind == 't' else 'c'], make)
    except Exception as e: import traceback; print('FAIL', key, repr(e)); traceback.print_exc(limit=-2); return None
    return key
def pool(f, jobs, n=2):
    with ProcessPoolExecutor(n) as ex: return list(ex.map(f, jobs, chunksize=2))
def trim(im, L): ys, xs = np.where(im[..., 3] > 2); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; return im[y0:y1, x0:x1], L[y0:y1, x0:x1], int(x0), int(y0)
def bleed(im):
    """colour runs on a little under the clear part, so nothing pale creeps in when it is scaled"""
    a = im[..., 3].astype(np.float32)/255; k = cv2.GaussianBlur(np.dstack([im[..., :3]*a[..., None], a]).astype(np.float32), (0, 0), 3); c = k[..., :3]/np.maximum(k[..., 3:], 1e-3); m = im[..., 3:] < 8; o = im.copy(); o[..., :3] = np.where(m, np.clip(c, 0, 255), im[..., :3]); return o
def pages(items):
    """items: key -> (im, L, x0, y0, flat)"""
    it = [(k, v[0].shape[1], v[0].shape[0]) for k, v in items.items()]; pos, n = shelf(it, S, S, PAD); A = [np.zeros((S, S, 4), np.uint8) for _ in range(n)]; B = [np.zeros((S, S, 3), np.uint8) for _ in range(n)]; P = {}
    for k, (pi, x, y) in pos.items():
        im, L, x0, y0, flat = items[k]; h, w = im.shape[:2]; p = PAD-1
        if flat: im2 = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REPLICATE); L2 = cv2.copyMakeBorder(L, p, p, p, p, cv2.BORDER_REPLICATE); A[pi][y-p:y+h+p, x-p:x+w+p] = im2; B[pi][y-p:y+h+p, x-p:x+w+p] = L2
        else: A[pi][y:y+h, x:x+w] = im; B[pi][y:y+h, x:x+w] = L
        P[k] = (pi, x, y, w, h, x0, y0)
    return A, B, P
def webp(path, a, q=88, lossless=False):
    if a.shape[2] == 4 and not lossless: a = bleed(a)
    Image.fromarray(a).save(path, 'WEBP', lossless=lossless, quality=q, method=5, exact=not lossless, alpha_quality=90) if a.shape[2] == 4 else Image.fromarray(a).save(path, 'WEBP', lossless=lossless, quality=q, method=5); return os.path.getsize(path)
def shrink(im, L, r):
    h, w = im.shape[:2]; nw, nh = max(2, round(w*r)), max(2, round(h*r)); a = im[..., 3:].astype(np.float32)/255; pm = cv2.resize(np.dstack([im[..., :3]*a, im[..., 3:]]).astype(np.float32), (nw, nh), interpolation=cv2.INTER_AREA); al = pm[..., 3:]/255; return np.dstack([np.where(al > .004, pm[..., :3]/np.maximum(al, .004), 0), pm[..., 3:]]).clip(0, 255).astype(np.uint8), cv2.resize(L, (nw, nh), interpolation=cv2.INTER_NEAREST), nw/w, nh/h
def rm(pat): [os.remove(f) for f in glob.glob(f'{AS}/{pat}')]
def scenery():
    bs = [f[:-5] for d in ('nature', 'street', 'marks', 'rails', 'more', 'hand') for f in sorted(glob.glob(f'{INK}/{d}/*.json')) if os.path.exists(f[:-5]+'.npz')]; hand = [f[:-5] for f in sorted(glob.glob(f'{INK}/hand/*.json'))]; pool(spr_job, [b for b in bs if '/hand/' not in b]); I = {}; M = {}; hn = {os.path.basename(b).split('~')[0] for b in hand}; bs = sorted({b for b in bs if os.path.basename(b).split('~')[0] not in hn} | set(hand))
    for b in bs:
        k = os.path.basename(b); m = json.load(open(b+'.json')); f = f'{C}/s_{k}.npz'
        if b in hand: im = cv2.cvtColor(cv2.imread(b+'.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); L = np.zeros(im.shape[:2]+(3,), np.uint8); gl_ = b+'_id.png'; L = mask(gl_, *im.shape[:2])
        elif os.path.exists(f): z = np.load(f); im, L = z['im'], z['L']
        else: continue
        fl = bool(m.get('flat')); h, w = im.shape[:2]; big = max(h, w); r = 1.0 if big <= 380 else .82 if big <= 700 else .68 if big <= 1000 else .58 if big <= 1500 else .5
        if m.get('keep'): r = 1.0
        r *= m.get('res', 1.0)
        if r != 1: nw, nh = max(2, round(w*r)), max(2, round(h*r)); a = im[..., 3:].astype(np.float32)/255; pm = np.dstack([im[..., :3]*a, im[..., 3:]]).astype(np.float32); pm = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_AREA); al = pm[..., 3:]/255; im = np.dstack([np.where(al > .004, pm[..., :3]/np.maximum(al, .004), 0), pm[..., 3:]]).clip(0, 255).astype(np.uint8); L = cv2.resize(L, (nw, nh), interpolation=cv2.INTER_AREA); r = nw/w
        if fl: x0 = y0 = 0
        else: im, L, x0, y0 = trim(im, L)
        I[k] = (im, L, x0, y0, fl); M[k] = (m, r)
    A, B, P = pages(I); rm('p[0-9]*.webp'); rm('l[0-9]*.webp'); tot = 0; J = {}
    for i, a in enumerate(A): tot += webp(f'{AS}/p{i}.webp', a); l = cv2.resize(B[i][..., 2], (S//2, S//2), interpolation=cv2.INTER_AREA); tot += webp(f'{AS}/l{i}.webp', np.repeat(l[..., None], 3, 2), 80)
    for k, (pi, x, y, w, h, x0, y0) in P.items(): m, r = M[k]; q = 2*r; J[m['name']] = [pi, x, y, w, h, round(m['ppm']*q, 3), round(m['ax']*q-x0, 1), round(m['ay']*q-y0, 1), {a: v for a, v in m.items() if a in ('sway', 'collide', 'wall', 'flat', 'anchor', 'wh', 'glow')}]
    print('scenery', len(J), 'pages', len(A), tot//1024, 'KB'); return dict(n=len(A), spr=J)
def traffic():
    T = {}; jobs = []
    for f in sorted(glob.glob(f'{INK}/traffic/*.json')): m = json.load(open(f)); t = os.path.basename(f)[:-5]; T[t] = m; jobs += [(f't_{t}_{i}', f'{INK}/traffic/{t}_{i}.npz', f'{INK}/traffic/{t}_{i}_id.png', f'{OUT}/traffic/{t}_{i}.png', m['ppm'], 't') for i in range(len(m['fr']))]
    if not jobs: return None
    pool(car_job, jobs); I = {}
    TR = .72; K = {}
    for j in jobs: z = np.load(f'{C}/{j[0]}.npz'); im, L, kx, ky = shrink(z['im'], z['L'], TR); K[j[0]] = (kx, ky); I[j[0]] = (*trim(im, L), False)
    A, B, P = pages(I); rm('t[0-9]*.webp'); rm('tm[0-9]*.webp'); tot = sum(webp(f'{AS}/t{i}.webp', a)+webp(f'{AS}/tm{i}.webp', B[i], 100, True) for i, a in enumerate(A)); J = {}
    for t, m in T.items(): J[t] = dict(ppm=m['ppm']*2*TR, len=m['len'], wid=m['wid'], h=m['h'], fr=[[q['yaw'], *P[f't_{t}_{i}'][:5], round(q['ax']*2*K[f't_{t}_{i}'][0]-P[f't_{t}_{i}'][5], 1), round(q['ay']*2*K[f't_{t}_{i}'][1]-P[f't_{t}_{i}'][6], 1)] for i, q in enumerate(m['fr'])])
    print('traffic', len(J), 'pages', len(A), tot//1024, 'KB'); return dict(n=len(A), v=J)
def cars():
    J = {}; tot = 0; only = [a[7:].split(',') for a in sys.argv if a.startswith('--only=')]
    for d in sorted(glob.glob(f'{INK}/cars/*/meta.json')):
        cid = d.split('/')[-2]; b = os.path.dirname(d); ph = f'{OUT}/cars/{cid}'; m = json.load(open(d)); m0 = json.load(open(f'{ph}/meta.json'))
        if len(m.get('turn', [])) < len(m0['turn']): continue
        if any(not os.path.exists(f'{b}/{k}_{i}.npz') for k in ('race', 'crew', 'turn') for i in range(len(m0[k]))): print('not yet', cid); continue
        for k in ('crew', 'turn'): m[k] = m[k] if len(m.get(k, [])) == len(m0[k]) else m0[k]
        r = [(f'{cid}_r{i}', f'{b}/race_{i}.npz', f'{b}/raceid_{i}.png', f'{ph}/race_{i}.png', 62, 'c') for i in range(len(m['race']))]+[(f'{cid}_c{i}', f'{b}/crew_{i}.npz', None, None, 62, 'c') for i in range(len(m['crew']))]; t = [(f'{cid}_t{i}', f'{b}/turn_{i}.npz', f'{b}/turnid_{i}.png', f'{ph}/turn_{i}.png', 74, 'c') for i in range(len(m['turn']))]; pool(car_job, r+t); D = dict(m)
        for i, q in enumerate(D['race']):
            if abs(q['yaw']) > 27: continue
            al = np.load(f'{C}/{cid}_r{i}.npz')['im'][..., 3] > 90; b2 = []
            for j in (0, 1): x = int(q['wheels'][j][0]*2); ys = np.where(al[:, max(0, x-12):x+13].any(1))[0]; b2.append(int(ys.max()/2) if len(ys) else int(q['wheels'][j][1]))
            xs = np.where(al[max(0, min(b2)*2-24)])[0]; q['bot'] = b2; q['ext'] = [int(xs.min()/2), int(xs.max()/2)]
        for nm, jobs in (('race', r), ('turn', t)):
            I = {}
            for j in jobs: z = np.load(f'{C}/{j[0]}.npz'); I[j[0]] = (*trim(z['im'], z['L']), False)
            A, B, P = pages(I); D[nm+'N'] = len(A); rm(f'car_{cid}_{nm}*.webp')
            for i, a in enumerate(A): ys = np.where(a[..., 3].any(1))[0].max()+9; h = min(S, (ys+63)//64*64); tot += webp(f'{AS}/car_{cid}_{nm}{i}.webp', a[:h], 90); tot += webp(f'{AS}/car_{cid}_{nm}{i}m.webp', B[i][:h], 100, True)
            D[nm+'P'] = {k[len(cid)+1:]: P[k] for k in P}
        J[cid] = D; print(cid, D['raceN'], D['turnN'], tot//1024, 'KB', flush=True)
    return J
def ground():
    fs = sorted(glob.glob(f'{OUT}/ground2/*.png')); im = np.vstack([cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB) for f in fs]); print('ground', len(fs), webp(f'{AS}/ground.webp', im, 88)//1024, 'KB'); return [os.path.basename(f)[:-4] for f in fs]
def brushpage():
    from ground2 import nz; import ground2
    f = lambda a, k: np.clip(.5+a*k, 0, 1); N = ground2.N; r = nz(230, 3.2, 0, 11)*.55+nz(330, 11, 0, 12)*.6+nz(160, 30, 0, 13)*.45; r = r/r.std(); g = brush.dabs(26, .5)[0]*.55+brush.dabs(13, .5)[0]*.30+np.clip(.5+nz(90, 90, 0, 14)*.2, 0, 1)*.3; g = (g-g.mean())/g.std(); p = nz(2.2, 1.6, 20, 15)*.6+nz(5, 3, -30, 16)*.5+nz(14, 14, 0, 17)*.3; p = p/p.std()
    # the paper keeps its fine tooth: G carries slow drift too, for the breathing of the lines
    im = np.dstack([f(r, .24), f(g, .25), f(p, .17)]); im = cv2.resize(im.astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA); print('brush', webp(f'{AS}/brush.webp', u8(im), 100, True)//1024, 'KB'); return 1
if __name__ == '__main__':
    what = [a for a in sys.argv[1:] if not a.startswith('--')] or ['all']; f = f'{AS}/atlas.json'; J = json.load(open(f)) if os.path.exists(f) else {}
    for n, g in (('brush', brushpage), ('ground', ground), ('scenery', scenery), ('traffic', traffic), ('cars', cars)):
        if n in what or 'all' in what: v = g(); J[n] = v
    json.dump(J, open(f, 'w'), ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)); print(os.path.getsize(f)//1024, 'KB json')
