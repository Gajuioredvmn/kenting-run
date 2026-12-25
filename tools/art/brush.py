"""Pencil, ink and gouache: turns the pages of inkpass.py into a drawing.  Works at 4x the game's pixels, hands over 2x."""
import numpy as np, cv2, json, zlib
rs0 = np.random.RandomState(7)
def _noise(n, cells, seed):
    r = np.random.RandomState(seed); g = r.rand(cells, cells).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), mode='wrap'); x = np.linspace(0, cells, n, endpoint=False).astype(np.float32); X, Y = np.meshgrid(x, x); return cv2.remap(cv2.copyMakeBorder(g[:cells, :cells], 2, 3, 2, 3, cv2.BORDER_WRAP), X+2, Y+2, cv2.INTER_CUBIC)
N = 1024
SOFT = {c: _noise(N, c, 10+c) for c in (6, 12, 24, 48, 96, 200)}
def _streaks(ang, seed):
    """dry-brush: long hairs side by side, gathered into strokes"""
    r = np.random.RandomState(seed); n = N; a = np.zeros((n, n), np.float32)
    for (w, l, k) in ((2.2, 120, .5), (5, 190, .35), (14, 260, .45)):
        h = int(n/w); v = r.rand(int(n/l)+1, h).astype(np.float32); v = cv2.resize(np.vstack([v, v[:1]]), (n, n), interpolation=cv2.INTER_CUBIC); off = (r.rand(n)*0).astype(int); a += v*k
    a = (a-a.mean())/a.std(); a = np.tile(a, (2, 2)); M = cv2.getRotationMatrix2D((n, n), ang, 1); a = cv2.warpAffine(a, M, (2*n, 2*n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return a[n//2:n//2+n, n//2:n//2+n].copy()
STK = [_streaks(a, 50+i) for i, a in enumerate((0, 12, -14, 28, -32, 55, -60, 90))]
def _dabs(n, size, asp, seed, ang=None, step=.55):
    """a wall of leaf-shaped touches of the brush, each in its own tone; second page: how near its edge"""
    r = np.random.RandomState(seed); im = np.zeros((n, n), np.float32); cnt = int((n/size)**2/step*3.2)
    for i in range(cnt):
        x, y = r.rand(2)*n; a = r.rand()*180 if ang is None else ang+r.randn()*22; s = size*r.uniform(.7, 1.3); v = float(r.rand()); t = np.linspace(0, 1, 9); wd = np.sin(np.pi*t**.8)*s*asp; X = (t-.5)*2*s; ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a)); P = np.concatenate([np.stack([X, wd], 1), np.stack([X[::-1], -wd[::-1]], 1)]); P = np.stack([P[:, 0]*ca-P[:, 1]*sa+x, P[:, 0]*sa+P[:, 1]*ca+y], 1)
        for ox in (0, -n if x > n/2 else n):
            for oy in (0, -n if y > n/2 else n): cv2.fillPoly(im, [np.round((P+[ox, oy])*16).astype(np.int32)], v, cv2.LINE_8, 4)
    e = np.zeros((n, n), bool); e |= np.roll(im, 1, 0) != im; e |= np.roll(im, 1, 1) != im; return im, e
DAB = {}
def dabs(size, asp=.42):
    k = (size, asp)
    if k not in DAB: DAB[k] = _dabs(N, size, asp, 5+size)
    return DAB[k]
def tile(t, h, w, seed=0):
    oy, ox = (seed*7919) % N, (seed*104729) % N; ys = (np.arange(h)+oy) % N; xs = (np.arange(w)+ox) % N; return t[np.ix_(ys, xs)]
def soft(c, h, w, seed=0): return tile(SOFT[c], h, w, seed)
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def warp(im, amp, h, w, seed, inter=cv2.INTER_LINEAR, cells=(12, 48), border=cv2.BORDER_REPLICATE):
    dx = (soft(cells[0], h, w, seed)-.5)*2*amp+(soft(cells[1], h, w, seed+3)-.5)*.8*amp; dy = (soft(cells[0], h, w, seed+5)-.5)*2*amp+(soft(cells[1], h, w, seed+9)-.5)*.8*amp
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return cv2.remap(im, X+dx.astype(np.float32), Y+dy.astype(np.float32), inter, borderMode=border)
def hsv(rgb): return cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_RGB2HSV)
def rgbf(h): return cv2.cvtColor(h.astype(np.float32), cv2.COLOR_HSV2RGB)
def lum(c): return (c*np.array([.30, .59, .11], np.float32)).sum(-1)
def dist(e): return cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 5) if e.any() else np.full(e.shape, 1e4, np.float32)
def edges(n, ids, z, m, alb, ppm):
    """silhouette, overlap, crease, colour: four kinds of line, strongest first"""
    h, w = m.shape; sil = np.zeros((h, w), bool); ov = sil.copy(); cr = sil.copy(); ci = sil.copy(); nf = n.astype(np.float32)/127; al = cv2.GaussianBlur(alb, (0, 0), 1.0).astype(np.float32)/255
    for dy, dx in ((0, 1), (1, 0)):
        A = (slice(0, h-dy), slice(0, w-dx)); B = (slice(dy, h), slice(dx, w)); ma, mb = m[A], m[B]; both = ma & mb; sil[A] |= ma != mb
        dz = np.abs(z[A]-z[B]); nd = (nf[A]*nf[B]).sum(-1); flat = np.maximum(.25, np.minimum(np.abs(nf[A][..., 1]), np.abs(nf[B][..., 1]))); thr = .10+3.0/ppm/flat*.6
        o = both & (dz > thr); ov[A] |= o; di = ids[A] != ids[B]; cr[A] |= both & ~o & (nd < .62) & di; cr[A] |= both & ~o & (nd < .35)
        cd = np.abs(al[A]-al[B]).sum(-1); ci[A] |= both & ~o & di & ((nd < .9) | (cd > .03)); ci[A] |= both & ~o & (cd > .16)
    return sil, ov, cr, ci
def thin(e):
    return e
def draw(P, ppm=26, ink=(.10, .08, .13), line=1.0, seed=1, sat=1.14, detail=1.0, spec=None, keepalb=None, shadow=(.57, .53, .79), beauty=None, flat=False):
    """P: the npz.  returns rgba float at half size, and the painted albedo"""
    n, ids, z, alb8, a8, sun, sky = P['n'], P['id'], P['z'], P['alb'], P['a'], P['sun'].astype(np.float32)/255, P['sky'].astype(np.float32)/255
    H, W = ids.shape; pad = 12; g = lambda x, v=0: cv2.copyMakeBorder(x, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=v) if x.ndim < 3 or x.shape[2] <= 4 else x
    n, alb8, a8, sun, sky, z = g(n.astype(np.int16)), g(alb8, (0, 0, 0)), g(a8), g(sun), g(sky), g(z); ids = np.pad(ids, pad); h, w = ids.shape; m = ids > 0; glass = (a8 > 60) & ~m; full = m | glass
    if not full.any(): return np.zeros((H//2, W//2, 4), np.float32)
    nf = n.astype(np.float32)/127; alb = alb8.astype(np.float32)/255
    # --- colour laid in: the photograph's own colour, evened out within each thing
    lab = cv2.bilateralFilter(alb8, 9, 38, 7); alb = lab.astype(np.float32)/255; hs = hsv(alb); hs[..., 1] = np.clip(hs[..., 1]*sat, 0, 1); hs[..., 2] = np.clip(hs[..., 2]*1.05+.015, 0, 1); alb = rgbf(hs)
    # --- which way the brush went over each thing
    hid = ((ids.astype(np.int64)*2654435761) >> 7) % 8; st = np.zeros((h, w), np.float32)
    for k in range(8): q = hid == k; st[q] = tile(STK[k], h, w, seed+k)[q]
    st = np.clip(st, -2.2, 2.2); lo = soft(12, h, w, seed+31)-.5; mi = soft(48, h, w, seed+37)-.5
    # --- light in steps, their edges dragged by the brush
    sb = cv2.GaussianBlur(sun, (0, 0), 1.6); sk = cv2.GaussianBlur(sky, (0, 0), 3.0); q = sb+st*.045+mi*.10; half = ss(.10, .17, q); lit = ss(.42, .50, q); hi = ss(.80, .86, q)
    occ = ss(.16, .55, sk+st*.03+lo*.10); up = np.clip(nf[..., 2], 0, 1)
    shd = np.array(shadow, np.float32); sc = alb*shd; av = lum(alb)[..., None]; sc = np.clip(sc+(sc-av*.53)*.22, 0, 1); bounce = np.clip(-nf[..., 2], 0, 1)[..., None]*np.array([.10, .07, .02], np.float32)
    deep = sc*(.62+.38*occ[..., None])+bounce*alb; mid = alb*np.array([.80, .77, .88], np.float32); full_l = alb*np.array([1.05, 1.02, .97], np.float32)
    c = deep+(mid-deep)*half[..., None]*.9; c = c+(full_l-c)*lit[..., None]; c = c+(np.clip(alb*1.10+.05, 0, 1)-c)*hi[..., None]*.55
    # sky light on what faces up in the shade
    c += (up*(1-lit)*occ)[..., None]*np.array([.03, .05, .10], np.float32)
    # --- pigment: streaks, pools, a darker rim where a wash dried
    wash = 1+st*(.022 if flat else .034)+lo*(.07 if flat else .13)+mi*(.04 if flat else .07); c *= wash[..., None]
    rb = np.zeros((h, w), bool); rb[:, 1:] |= ids[:, 1:] != ids[:, :-1]; rb[1:] |= ids[1:] != ids[:-1]; rd = dist(rb); c *= (1-.10*np.exp(-(rd/3.2)**2))[..., None]
    if spec is not None: c = c+spec
    c = np.clip(c, 0, 1)
    # --- leaves: heaps of dabs in a few greens, lit as a heap and not leaf by leaf
    lf = P['leaf'] if 'leaf' in P else None; lf = np.pad(np.unpackbits(lf, axis=1)[:, :W].astype(bool), pad) if lf is not None else np.zeros((h, w), bool)
    if lf.any():
        R = max(5, int(ppm*.075))|1; K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (R, R)); cl = cv2.morphologyEx(lf.astype(np.uint8), cv2.MORPH_CLOSE, K) > 0; gap = cl & ~full
        if gap.any():
            wl = lf.astype(np.float32); hb = cv2.GaussianBlur(alb*wl[..., None], (0, 0), R*.8)/np.maximum(cv2.GaussianBlur(wl, (0, 0), R*.8), 1e-3)[..., None]; zb = cv2.GaussianBlur(z*wl, (0, 0), R*.8)/np.maximum(cv2.GaussianBlur(wl, (0, 0), R*.8), 1e-3); alb = np.where(gap[..., None], hb, alb); z = np.where(gap, zb, z).astype(np.float32); sun = np.where(gap, 0, sun); sky = np.where(gap, .25, sky); lf = lf | gap; m = m | gap; full = full | gap; sun = sun.astype(np.float32); sky = sky.astype(np.float32)
        lm = lf.astype(np.float32); s1 = max(3.0, ppm*.10); EX = lambda q, x: q[..., None] if x.ndim > 2 else q; B = lambda x, s: cv2.GaussianBlur(x*EX(lm, x), (0, 0), s)/EX(np.maximum(cv2.GaussianBlur(lm, (0, 0), s), 1e-3), x)
        ns = B(nf, s1); su = B(sun, s1*.7); sy = B(sky, s1); ab = cv2.cvtColor(alb, cv2.COLOR_RGB2LAB)[lf]; mixd = ab[:, 1].std() > 13; hue = B(alb, 2.6 if mixd else s1*2.2); al_ = B(alb, 2.0); db, de = dabs(int(max(6, round(ppm*.085)))); d1 = tile(db, h, w, seed); t = .52*su+.24*np.clip(ns[..., 2]*.5+.5, 0, 1)+.42*sy+.55*(lum(al_)-lum(hue))*2+.34*(d1-.5)+.10*lo-.10
        dv = lum(hue)[..., None]; base = np.clip(hue+(hue-dv)*.25, 0, 1); T = [base*[.30, .40, .52], base*[.55, .66, .66], base*[.92, .98, .80], base*[1.30, 1.22, .86]+[.03, .03, 0], base*[1.55, 1.42, 1.0]+[.10, .10, .04]]
        lc = np.select([t < .20, t < .40, t < .62, t < .84], [0, 1, 2, 3], 4); cc = np.stack([np.clip(q, 0, 1) for q in T])[lc, np.arange(h)[:, None], np.arange(w)[None]]; cc *= (1+st*.02+lo*.10)[..., None]; c = np.where(lf[..., None], np.clip(cc, 0, 1), c)
        zs = B(z, 2.5); zg = np.abs(cv2.Sobel(zs, cv2.CV_32F, 1, 0))+np.abs(cv2.Sobel(zs, cv2.CV_32F, 0, 1)); heap = lf & (lc <= 1) & (zg > 1.1) & cv2.erode(lm, np.ones((9, 9))).astype(bool); mark = lf & tile(de, h, w, seed) & (soft(48, h, w, seed+77) > .60) & (lc <= 2)
    lnear = cv2.GaussianBlur(lf.astype(np.float32), (0, 0), 6) > .12
    # --- the pen
    sil, ov, cr, ci = edges(n, ids, z, m, alb8, ppm)
    if lf.any(): le = cv2.dilate(lf.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool); inn = cv2.erode(lf.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool); ms = cv2.morphologyEx((full).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)) > 0; sl2 = np.zeros((h, w), bool); sl2[:, 1:] |= ms[:, 1:] != ms[:, :-1]; sl2[1:] |= ms[1:] != ms[:-1]; near = cv2.dilate(le.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool); sil = np.where(near, sl2, sil); ov &= ~inn; cr &= ~le; ci &= ~le; cr |= mark
    line *= .74 if flat else 1.0; k = 4.0*line; r1 = soft(24, h, w, seed+51); r2 = soft(96, h, w, seed+57)
    # too many lines in one place turn to mud: the weaker ones are left out there
    den = lambda e, s: cv2.GaussianBlur(e.astype(np.float32), (0, 0), s); D = den(sil | ov, 9)*.9+den(cr, 9)*.8+den(ci, 9)*.6; crowd = ss(.05, .15, D) if flat else ss(.08, .22, D)
    pres = .55+.9*r1+.25*(r2-.5)
    def pen(e, rad, lose, broken=0.0):
        d = dist(e); r = rad*pres*(1-lose*crowd)*(1-broken*ss(.35, .75, lit*soft(48, h, w, seed+71)+.25*r1)); return np.clip(r-d+.6, 0, 1)*(r > .35)
    L = np.maximum.reduce([pen(sil, np.where(lnear, k*.46, k*.62), .45), pen(ov, k*.50, .62, .15), pen(cr, k*.34, .80, .55), pen(ci, k*.28, 1.0, .60)*.9])
    if lf.any(): L = np.maximum(L, np.clip(1.1-dist(heap), 0, 1)*.75)
    # the drawing and the colouring do not quite meet
    L = warp(L, 1.9, h, w, seed+3); c4 = np.dstack([c*full[..., None], (np.where(m, 1.0, a8/255.0*full)).astype(np.float32)]).astype(np.float32); c4 = warp(c4, 2.6, h, w, seed+17, border=cv2.BORDER_CONSTANT)
    ca = c4[..., 3:]; col = np.where(ca > 1e-3, c4[..., :3]/np.maximum(ca, 1e-3), 0)
    # ink takes a little of the colour beneath it
    fill = cv2.dilate(col, np.ones((5, 5), np.uint8)); ik = np.array(ink, np.float32); tone = ik+(np.clip(fill, 0, 1)*.26)*np.array([1, .8, .9], np.float32); Li = L[..., None]*.93
    out = col*(1-Li)+tone*Li; al = np.maximum(ca[..., 0], L); pm = np.dstack([out*al[..., None], al]); half_ = cv2.resize(pm, (w//2, h//2), interpolation=cv2.INTER_AREA)
    pp = pad//2; half_ = half_[pp:-pp, pp:-pp]; A = half_[..., 3:]; rgb = np.where(A > 1e-3, half_[..., :3]/np.maximum(A, 1e-3), 0); return np.dstack([np.clip(rgb, 0, 1), A])
def seedof(s): return zlib.crc32(s.encode()) % 9973
if __name__ == '__main__':
    import sys, glob, os
    d = sys.argv[1]; fs = sys.argv[3:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(d+'/*.npz'))]; T = []
    for f in fs:
        P = np.load(f'{d}/{f}.npz'); J = json.load(open(f'{d}/{f}.json')); o = draw(P, J['ppm']*4, seed=seedof(f)); bg = np.array([.80, .90, .97]); T.append((np.clip(o[..., :3]*o[..., 3:]+bg*(1-o[..., 3:]), 0, 1)*255).astype(np.uint8))
    T.sort(key=lambda t: -t.shape[0]); W = 1900; x = y = rh = 0; S = np.full((4000, W, 3), 204, np.uint8)
    for t in T:
        t = t[:, :W]
        if x+t.shape[1] > W: x = 0; y += rh+6; rh = 0
        S[y:y+t.shape[0], x:x+t.shape[1]] = t; x += t.shape[1]+6; rh = max(rh, t.shape[0])
    cv2.imwrite(sys.argv[2], S[:y+rh, :, ::-1])
