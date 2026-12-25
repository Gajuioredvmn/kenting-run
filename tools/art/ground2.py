"""The ground, painted: 512-pixel squares that repeat without a seam.  Drawn at 1024.  python ground2.py [names]"""
import numpy as np, cv2, os, sys
N = 1024; O = '/home/claude/kr/art/out/ground2'; os.makedirs(O, exist_ok=True)
def hx(c): return np.array([(c >> 16 & 255), (c >> 8 & 255), c & 255], np.float32)/255
fu = np.fft.fftfreq(N)[None]; fv = np.fft.fftfreq(N)[:, None]
def nz(l, w, ang, seed):
    """periodic noise with strokes l long and w wide, lying at ang degrees; about -2..2"""
    r = np.random.default_rng(seed).standard_normal((N, N)); a = np.radians(ang); p = fu*np.cos(a)+fv*np.sin(a); q = -fu*np.sin(a)+fv*np.cos(a); F = np.exp(-(p*l)**2*2-(q*w)**2*2); x = np.real(np.fft.ifft2(np.fft.fft2(r)*F)); return ((x-x.mean())/x.std()).astype(np.float32)
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def flat(c): return np.ones((N, N, 3), np.float32)*hx(c)
def wash(im, ang=90, k=.035, seed=1, l=150, w=3): return im*(1+k*nz(l, w, ang, seed)+k*.8*nz(l*1.6, w*4, ang, seed+1)+k*.7*nz(120, 120, 0, seed+2))[..., None]
def lay(im, col, m, a=1.0): m = (m*a)[..., None]; return im*(1-m)+(hx(col) if isinstance(col, int) else col)*m
def off(P):
    P = np.asarray(P, float); mn, mx = P.min(0)-12, P.max(0)+12; return [(ox, oy) for ox in (-N, 0, N) for oy in (-N, 0, N) if mx[0]+ox > 0 and mn[0]+ox < N and mx[1]+oy > 0 and mn[1]+oy < N]
def fill(im, P, col):
    for ox, oy in off(P): cv2.fillPoly(im, [np.round((np.asarray(P)+[ox, oy])*16).astype(np.int32)], tuple(float(v) for v in (hx(col) if isinstance(col, int) else col)), cv2.LINE_AA, 4)
INK = hx(0x2a2433)
def pen(im, P, w=2.2, col=None, closed=False, r=None):
    """a line that swells and thins"""
    P = np.asarray(P, float); col = tuple(float(v) for v in (INK if col is None else hx(col) if isinstance(col, int) else col)); r = r or np.random.default_rng(int(abs(P).sum()) % 99991); n = len(P); ws = w*(.65+.7*r.random(n))
    Q = np.vstack([P, P[:1]]) if closed else P
    for ox, oy in off(P):
        for i in range(len(Q)-1): cv2.line(im, tuple(int(v) for v in np.round((Q[i]+[ox, oy])*16)), tuple(int(v) for v in np.round((Q[i+1]+[ox, oy])*16)), col, max(1, int(round(ws[i % n]))), cv2.LINE_AA, 4)
def curve(x, y, a, l, bend, n=6): t = np.linspace(0, 1, n); an = np.radians(a)+bend*t; s = l/(n-1); return np.stack([x+np.cumsum(np.r_[0, np.cos(an[:-1])*s]), y+np.cumsum(np.r_[0, np.sin(an[:-1])*s])], 1)
def leaf(im, x, y, a, l, w, col, bend=0., line=0, lc=None):
    C = curve(x, y, a, l, bend, 7); d = np.gradient(C, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); nrm = np.stack([-d[:, 1], d[:, 0]], 1); wd = (np.sin(np.pi*np.linspace(0, 1, 7)**.75)*w)[:, None]; P = np.vstack([C+nrm*wd, (C-nrm*wd)[::-1]]); fill(im, P, col)
    if line: pen(im, P, line, lc, True)
def tuftmark(im, x, y, s, col, r, n=5, w=2.4):
    for k in range(n): a = -90+(k-(n-1)/2)*17+r.normal(0, 6); C = curve(x+(k-(n-1)/2)*s*.12, y, a, s*r.uniform(.7, 1.15), r.normal(0, .35), 5); pen(im, C, w, col, r=r)
def sc(im): return im
def save(n, im): im = np.clip(im, 0, 1); im = cv2.resize(im.astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{O}/{n}.png', (im*255+.5).astype(np.uint8)[..., ::-1])
def poisson(n, d, seed, sq=1.0):
    r = np.random.default_rng(seed); P = []
    for _ in range(n*30):
        q = r.random(2)*N
        if all((min(abs(q[0]-p[0]), N-abs(q[0]-p[0])))**2+((min(abs(q[1]-p[1]), N-abs(q[1]-p[1])))*sq)**2 > d*d for p in P): P.append(q)
        if len(P) >= n: break
    return np.array(P)
T = {}
def tl(f): T[f.__name__] = f; return f
# ---------------------------------------------------------------- roads
def tar(base, lo, hi, seed, cracks, pale):
    im = flat(base); a = nz(240, 7, 90, seed); b = nz(300, 26, 90, seed+1); im = lay(im, lo, ss(.75, 1.05, a*.7+b*.6), .55); im = lay(im, hi, ss(.85, 1.15, -a*.7+nz(200, 12, 90, seed+4)*.7), .50); im = wash(im, 90, .018, seed+7, 200, 2.2); r = np.random.default_rng(seed)
    for _ in range(150): x, y = r.random(2)*N; pen(im, [(x, y), (x+r.uniform(-3, 3), y+r.uniform(3, 14))], r.uniform(1, 2.4), hx(pale)*r.uniform(.9, 1.05), r=r)
    for _ in range(90): x, y = r.random(2)*N; pen(im, [(x, y), (x+r.uniform(-2, 2), y+r.uniform(2, 5))], r.uniform(1.5, 3), hx(lo)*.72, r=r)
    for _ in range(cracks):
        x, y = r.random(2)*N; a = r.choice([80, 100, 10, 60]); P = [(x, y)]
        for _ in range(int(r.integers(7, 16))): a += r.normal(0, 26); x += np.cos(np.radians(a))*r.uniform(10, 26); y += np.sin(np.radians(a))*r.uniform(10, 26); P.append((x, y))
        pen(im, P, 2.2, hx(lo)*.52, r=r)
        if len(P) > 9: q = P[len(P)//2]; pen(im, [q]+[(q[0]+k*r.uniform(8, 16)*np.cos(a), q[1]+k*r.uniform(8, 16)) for k in range(1, 5)], 1.6, hx(lo)*.55, r=r)
    return im
@tl
def asphalt(): return tar(0x565767, 0x484858, 0x666878, 1, 2, 0x8a8c9c)
@tl
def asphalt_old(): return tar(0x6e6e7a, 0x5e5e6c, 0x82828c, 21, 5, 0xa6a6ae)
@tl
def concrete():
    im = wash(flat(0xc4bca8), 0, .03, 3); r = np.random.default_rng(3); im = lay(im, 0xb0a794, ss(.6, .9, nz(180, 30, 60, 5)), .5); im = lay(im, 0xd6cfbe, ss(.8, 1.1, nz(140, 20, 20, 6)), .6)
    for k in (0, 512): pen(im, [(k, y+r.normal(0, 1)) for y in range(0, N+1, 64)], 3, 0x7a7264); pen(im, [(x, k+r.normal(0, 1)) for x in range(0, N+1, 64)], 3, 0x7a7264)
    for _ in range(60): x, y = r.random(2)*N; pen(im, [(x, y), (x+r.uniform(-4, 4), y+r.uniform(2, 6))], 2, 0x948b7a, r=r)
    return im
# ---------------------------------------------------------------- growing ground
def turf(cols, seed, ink, marks=70, dabn=2600, flowers=(), L=(26, 58), W=(5, 10), ang=-90, mk=34):
    r = np.random.default_rng(seed); im = flat(cols[1]); m = nz(170, 120, 0, seed); im = lay(im, cols[0], ss(.2, .5, m)); im = lay(im, cols[2], ss(.3, .6, -m+nz(60, 40, 0, seed+3)*.4), .8); fm = m
    for i in range(dabn): x, y = r.random(2)*N; v = -fm[int(y), int(x)]*.55+r.normal(0, .75); k = int(np.clip(1.6+v, 0, len(cols)-1)); leaf(im, x, y, ang+r.normal(0, 24), r.uniform(*L), r.uniform(*W)*.5, hx(cols[k])*r.uniform(.95, 1.05), r.normal(0, .5))
    for p in poisson(marks, 62, seed+9): tuftmark(im, p[0], p[1], mk*r.uniform(.7, 1.2), ink, r, int(r.integers(3, 6)), 2.6)
    for c, n, s in flowers:
        for p in poisson(n, 46, seed+int(s*10)): 
            for k in range(5): a = k*72+r.uniform(0, 30); leaf(im, p[0], p[1], a, s, s*.32, c, 0)
            fill(im, [(p[0]+np.cos(t)*s*.24, p[1]+np.sin(t)*s*.24) for t in np.linspace(0, 6.28, 8)], 0xf2b21a if c != 0xf6d23a else 0xc87a1a)
    return im
@tl
def grass(): return turf([0x3f8f3a, 0x57a844, 0x74bf4e, 0x9ad662], 3, 0x23602c, 80, 2600, ((0xfffdf4, 13, 11.), (0xf6d23a, 9, 9.)))
@tl
def meadow(): return turf([0x9aa844, 0xb8c052, 0xd2d468, 0xeae48c], 4, 0x6f7a2c, 80, 2600, ((0xfffdf4, 12, 11.), (0xe86a9a, 10, 11.)), (34, 74))
@tl
def scrub(): return turf([0x24602f, 0x347a38, 0x4a9444, 0x6cb250], 5, 0x143f22, 60, 2600, (), (18, 36), (12, 20), -90, 30)
@tl
def verge():
    im = wash(flat(0xccba92), 0, .035, 6); r = np.random.default_rng(6); im = lay(im, 0xb6a47c, ss(.4, .8, nz(150, 34, 4, 61)), .7); im = lay(im, 0xe0d2ac, ss(.6, 1., nz(120, 24, -6, 62)), .7)
    for p in poisson(46, 70, 63):
        s = r.uniform(6, 15); P = [(p[0]+np.cos(t)*s*r.uniform(.85, 1.15), p[1]+np.sin(t)*s*.7) for t in np.linspace(0, 5.6, 7)]; fill(im, np.array(P)+[3, 5], 0xa2906c); fill(im, P, 0xb9b0a0); pen(im, P, 2.0, 0x6a5c4c, True, r=r)
    for p in poisson(20, 120, 64): [leaf(im, p[0]+r.normal(0, 14), p[1]+r.normal(0, 5), -90+r.normal(0, 28), r.uniform(18, 40), 4, [0x57a844, 0x74bf4e, 0x3f8f3a][int(r.integers(3))], r.normal(0, .5)) for _ in range(12)]; tuftmark(im, p[0], p[1], 30, 0x23602c, r, 4, 2.2)
    return im
@tl
def grassdirt():
    a, b = verge(), grass(); m = ss(-.05, .12, nz(130, 90, 0, 77)+.5*nz(24, 16, 0, 78)*.5); return a*(1-m[..., None])+b*m[..., None]
@tl
def dirt():
    im = wash(flat(0x9c7a52), 90, .04, 46); r = np.random.default_rng(46); im = lay(im, 0x85643f, ss(.4, .8, nz(170, 24, 84, 47)), .7); im = lay(im, 0xb6946a, ss(.6, 1., nz(140, 18, 96, 48)), .7)
    for p in poisson(52, 60, 49): s = r.uniform(5, 13); P = [(p[0]+np.cos(t)*s*r.uniform(.8, 1.15), p[1]+np.sin(t)*s*.75) for t in np.linspace(0, 5.6, 7)]; fill(im, P, 0xb8a88c); pen(im, P, 2.0, 0x54402a, True, r=r)
    return im
@tl
def mud(): im = wash(flat(0x8e8670), 0, .05, 55); im = lay(im, 0x767060, ss(.3, .7, nz(200, 22, 0, 56)), .8); return lay(im, 0xaab4ae, ss(.9, 1.1, nz(220, 16, 0, 57)), .8)
@tl
def leaflitter():
    r = np.random.default_rng(85); im = turf([0x4e4a28, 0x6a6234, 0x857a40, 0x6e8a3c], 85, 0x332e1a, 30, 1500, (), (18, 40), (12, 20))
    for _ in range(420): x, y = r.random(2)*N; leaf(im, x, y, r.random()*360, r.uniform(20, 38), r.uniform(6, 9), [0xc87a34, 0xa85a2a, 0xd8a03a, 0x8a6a34, 0x7a9a40][int(r.integers(5))], r.normal(0, .5), 1.4, 0x3e2e1c)
    return im
# ---------------------------------------------------------------- shore
@tl
def sand():
    im = flat(0xf3dfae); im = lay(im, 0xe6cd95, ss(.35, .75, nz(260, 26, 3, 31)), .75); im = lay(im, 0xfcefcb, ss(.5, .9, nz(240, 20, -4, 32)), .8); im = wash(im, 0, .02, 33); r = np.random.default_rng(31)
    for _ in range(38): x, y = r.random(2)*N; l = r.uniform(60, 170); pen(im, [(x+t*l, y+7*np.sin(t*6.28*1.5+x)+r.normal(0, 1)) for t in np.linspace(0, 1, 9)], 2.0, 0xcfb27a, r=r)
    for p in poisson(16, 150, 34): fill(im, [(p[0]+np.cos(t)*8, p[1]+np.sin(t)*6) for t in np.linspace(0, 6.28, 8)], [0xffffff, 0xf2b6a0, 0xd8c8b0][int(r.integers(3))]); pen(im, [(p[0]+np.cos(t)*8, p[1]+np.sin(t)*6) for t in np.linspace(0, 6.28, 8)], 1.6, 0x9a7e52, r=r)
    return im
@tl
def wetsand(): im = wash(flat(0xbda57c), 0, .03, 35); im = lay(im, 0xa58c64, ss(.4, .8, nz(280, 18, 2, 36)), .7); return lay(im, 0xd2c6ae, ss(.8, 1.1, nz(260, 12, -2, 37)), .8)
@tl
def salt(): im = wash(flat(0xf4f6fa), 0, .012, 81); m = ss(.45, .65, nz(150, 60, 0, 83)); im = lay(im, 0xe8b8c8, m); im = lay(im, 0xf4d4dc, ss(.9, 1.2, nz(160, 12, 0, 84))*m); e = ss(.40, .45, nz(150, 60, 0, 83))*(1-ss(.45, .5, nz(150, 60, 0, 83))); return lay(im, 0xb8c0d4, e, .8)
# ---------------------------------------------------------------- stones and paving
def stones(n, d, cols, bed, seed, ink=0x2e2a30, sq=1.15, lw=2.4, gap=.90):
    r = np.random.default_rng(seed); P = poisson(n, d, seed, sq); im = wash(flat(bed), 20, .03, seed); Q = np.vstack([P+[ox, oy] for ox in (-N, 0, N) for oy in (-N, 0, N)]); k = len(P)
    for i in range(k):
        p = Q[4*k+i]; D = np.linalg.norm(Q-p, axis=1); nb = np.argsort(D)[1:14]; poly = []; n_ = 14
        for t in np.linspace(0, 2*np.pi, n_, endpoint=False):
            u = np.array([np.cos(t), np.sin(t)]); s = min([d*1.3]+[D[j]**2/2/max(1e-3, (Q[j]-p)@u) for j in nb if (Q[j]-p)@u > 0]); poly.append(p+u*s*gap*r.uniform(.94, 1.0))
        poly = np.array(poly); poly = (poly+np.roll(poly, 1, 0)*.5+np.roll(poly, -1, 0)*.5)/2; c = hx(cols[int(r.integers(len(cols)))])*r.uniform(.94, 1.06); fill(im, poly, c*np.array([.68, .66, .80])); cen = poly.mean(0); fill(im, cen+(poly-cen)*.86+[-d*.045, -d*.06], c); hi = cen+(poly-cen)*.5+[-d*.10, -d*.14]; fill(im, hi, np.minimum(1, c*1.13+.02)); pen(im, poly, lw, ink, True, r=r)
    return im
@tl
def gravel(): return stones(420, 38, [0xb8b0a0, 0xa89f90, 0xc8c0b0, 0x9c948a], 0x7c7466, 51, 0x4a443e, lw=2)
@tl
def pebble(): return stones(420, 38, [0xa2a8ae, 0x8c949c, 0xbcc0c4, 0x7c848c, 0xd8d6d0], 0x5e646c, 52, 0x34383e, lw=2)
@tl
def ballast(): return stones(620, 31, [0x9a8e84, 0x887c74, 0xaca096, 0x786e68], 0x5a5048, 84, 0x3a322e, lw=1.8)
@tl
def rockshelf(): return stones(60, 104, [0x9a8a70, 0x8a7a62, 0xaa9a80, 0x7e7060], 0x544838, 53, 0x33291f, 1.5, 3.4, .96)
@tl
def marblescree(): return stones(90, 84, [0xd8dade, 0xc4c8d0, 0xe8e8ea, 0xb4bac4], 0x8a909c, 54, 0x4a4e5a, 1.3, 3.0, .95)
def pave(cw, ch, cols, joint, seed, bond=False, jw=2.6):
    r = np.random.default_rng(seed); im = flat(joint)
    for a in range(N//ch):
        for b in range(N//cw):
            x = b*cw+(cw//2 if bond and a % 2 else 0); y = a*ch; g = 2.0; q = lambda: r.normal(0, 1.1); P = [(x+g+q(), y+g+q()), (x+cw-g+q(), y+g+q()), (x+cw-g+q(), y+ch-g+q()), (x+g+q(), y+ch-g+q())]; c = hx(cols[int(r.integers(len(cols)))])*r.uniform(.95, 1.05); fill(im, P, c)
            if r.random() < .5: w = r.uniform(.2, .6); fill(im, [P[0], (x+cw*w, y+g), (x+g, y+ch*w)], np.minimum(1, c*1.08))
    im = wash(im, 60, .025, seed+3)
    for a in range(N//ch): pen(im, [(x, a*ch+r.normal(0, 1.2)) for x in range(0, N+1, 32)], jw, hx(joint)*.75, r=r)
    for a in range(N//ch):
        for b in range(N//cw): x = b*cw+(cw//2 if bond and a % 2 else 0); pen(im, [(x+r.normal(0, 1), a*ch), (x+r.normal(0, 1), a*ch+ch*.5), (x+r.normal(0, 1), a*ch+ch)], jw, hx(joint)*.75, r=r)
    return im
@tl
def paving(): return pave(64, 64, [0xe0d2b4, 0xd6c6a4, 0xeadfc6, 0xccb994], 0xa2906e, 41)
@tl
def redpave(): return pave(128, 64, [0xd07a5c, 0xc46a4e, 0xdc8c6c, 0xb85e46], 0x8a4c3a, 42, True)
@tl
def slab(): return pave(256, 256, [0xdcd2bc, 0xd0c6b0, 0xe6dec8], 0x9a8f7a, 43, False, 3.4)
# ---------------------------------------------------------------- fields, rows along the road
def rows(per, soil, plant, seed):
    r = np.random.default_rng(seed); im = wash(flat(soil), 90, .04, seed); xx = np.arange(N) % per; im *= (.80+.24*np.abs(xx/per-.5)*2)[None, :, None]; L = []
    for a in range(N//per): L += plant(a*per+per/2, r)
    for y, f in sorted(L, key=lambda t: t[0]): f(im)
    return im
def bushrow(cols, w, st, l, lw, ink, n=9):
    def pl(x, r):
        o = []
        for y in np.arange(0, N, st):
            Y = y+r.normal(0, st*.1); D = [(x+r.normal(0, w*.5), Y+r.normal(0, st*.45), r.random()*360, r.uniform(.7, 1.2)*l, int(np.clip(r.normal(1.4, .9), 0, len(cols)-1)), r.normal(0, .4)) for _ in range(n)]; D.sort(key=lambda q: q[4]); tx = x+r.normal(0, w*.3)
            o.append((Y, lambda im, D=D, tx=tx, Y=Y: ([leaf(im, a, b, c, d, lw, cols[e], g) for a, b, c, d, e, g in D], tuftmark(im, tx, Y, l*.8, ink, r, 3, 2.2))))
        return o
    return pl
@tl
def crop(): return rows(128, 0x96704a, bushrow([0x3a8038, 0x54a042, 0x78bc52, 0xa4d86c], 40, 30, 38, 9, 0x1f5428, 12), 61)
@tl
def tea(): return rows(256, 0x8a6c48, bushrow([0x2e6e36, 0x428a3e, 0x62a84a, 0x90c860], 150, 13, 26, 9, 0x1a4a26, 22), 62)
@tl
def cane(): return rows(128, 0x84683e, bushrow([0x5a8a34, 0x7aa83e, 0x9cc250, 0xc4dc78], 80, 16, 80, 6, 0x3a5c22, 12), 65)
@tl
def daylily(): return rows(128, 0x6a7a3a, bushrow([0x3a7a34, 0x58983e, 0xf28a1e, 0xffb83a], 90, 17, 34, 8, 0x24501f, 16), 66)
@tl
def cabbage():
    def pl(x, r):
        def one(im, X, Y):
            for k, (s, c) in enumerate(((42, 0x4e9a5a), (33, 0x74b86a), (23, 0x9ed486), (13, 0xc8eaa8))): P = [(X+np.cos(t)*s*r.uniform(.88, 1.1), Y+np.sin(t)*s*r.uniform(.88, 1.1)) for t in np.linspace(0, 6.28, 13)[:-1]]; fill(im, P, c); pen(im, P, 2.0, 0x2a6038, True, r=r)
        return [(y, lambda im, Y=y+r.normal(0, 4), X=x+r.normal(0, 4): one(im, X, Y)) for y in np.arange(42, N, 1024/11)]
    return rows(1024//10 if False else 128, 0x7a5638, pl, 67)
@tl
def pineapple():
    def pl(x, r):
        def one(im, X, Y):
            for k in range(13): leaf(im, X, Y, k*27.7, r.uniform(40, 58), 5, [0x4a7e48, 0x6a9a56, 0x92ba70][k % 3], r.normal(0, .3), 1.4, 0x27492c)
            if r.random() < .5: fill(im, [(X+np.cos(t)*13, Y+np.sin(t)*15) for t in np.linspace(0, 6.28, 9)], 0xe8a83a); pen(im, [(X+np.cos(t)*13, Y+np.sin(t)*15) for t in np.linspace(0, 6.28, 9)], 2, 0x7a4a1a, r=r)
        return [(y, lambda im, Y=y+r.normal(0, 4), X=x+r.normal(0, 4): one(im, X, Y)) for y in np.arange(46, N, 1024/11)]
    return rows(128, 0xa07650, pl, 63)
@tl
def paddy():
    r = np.random.default_rng(71); im = wash(flat(0x7ec0cc), 0, .03, 71); im = lay(im, 0xb8e2e8, ss(.7, 1.0, nz(200, 14, 0, 72)), .8); im = lay(im, 0x5aa0b0, ss(.8, 1.1, nz(160, 20, 0, 73)), .6)
    for a in range(12):
        for b in range(14):
            x = (b+.5)*N/14+r.normal(0, 5); y = (a+.7)*N/12+r.normal(0, 5)
            for k in range(8): leaf(im, x+r.normal(0, 4), y, -90+r.normal(0, 20), r.uniform(28, 56), 3.6, [0x3e9238, 0x5eb044, 0x86cc58, 0xb0e27c][int(r.integers(4))], r.normal(0, .5))
            tuftmark(im, x, y, 34, 0x1f6030, r, 3, 2.0)
    return im
@tl
def ripe(): return turf([0xc09a34, 0xdab648, 0xeece64, 0xfae694], 72, 0x86621e, 90, 3000, (), (36, 76), (5, 8), -90, 40)
if __name__ == '__main__':
    a = sys.argv[1:] or list(T)
    for n in a: save(n, T[n]())
    fs = sorted(os.listdir(O)); im = [cv2.imread(f'{O}/{f}') for f in fs]; C = 7; R = -(-len(im)//C); S = np.zeros((R*262, C*262, 3), np.uint8)
    for i, q in enumerate(im): S[i//C*262:i//C*262+256, i % C*262:i % C*262+256] = q[:256, :256] if False else cv2.resize(q, (256, 256), interpolation=cv2.INTER_AREA)
    cv2.imwrite('/tmp/ink/ground.png', S); print(len(fs), [f[:-4] for f in fs])
