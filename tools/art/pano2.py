"""The horizon all the way round, painted: hills in heaps of green with an inked ridge, towns drawn house by house, towers of cloud.  python pano2.py [names|clouds]"""
import sys, time, ctypes; sys.argv_ = sys.argv; import numpy as np, cv2
sys.path.insert(0, '/home/claude/kr/tools/art'); from brush import dabs, tile, STK, soft, ss, warp, lum, hsv, rgbf, dist
import gen_pano as gp
from PIL import Image
K = 2; S = 4; W1, H1, HZ = gp.W, gp.H, gp.HZ; W, H = W1*S, H1*S; AS = '/home/claude/kr/assets2'; L = gp.L; FOC = gp.FOC; hexc = gp.hexc
import os; os.makedirs(AS, exist_ok=True)
def march(ms, eye=60, sun=(-138, 40), ws=2):
    out = np.zeros((H1*ws, W1*ws, 4), np.float32); a = np.array(ms, np.float32); L.pano(W1*ws, H1*ws, ctypes.c_float(HZ*ws-1), ctypes.c_float(FOC*ws), ctypes.c_float(eye), a.ctypes.data_as(ctypes.c_void_p), len(ms), ctypes.c_float(sun[0]), ctypes.c_float(sun[1]), out.ctypes.data_as(ctypes.c_void_p)); return out
def wtile(t, seed=0):
    """a page of texture that meets itself after one turn"""
    a = tile(t, H, W+256, seed).astype(np.float32); r = np.linspace(0, 1, 256)[None]; b = a[:, :W].copy(); b[:, :256] = a[:, :256]*r+a[:, W:W+256]*(1-r); return b
GRN = [hexc(c) for c in (0x1d5a3a, 0x2f7f3f, 0x55a548, 0x8fcb58, 0xc9e478)]; ROCKS = [hexc(c) for c in (0x6d6f86, 0x9c9ca6, 0xc9c6c0, 0xe6e2d8, 0xf4f0e6)]; BLUE = [hexc(c) for c in (0x5f86c0, 0x7ea6d4, 0xa2c4e4, 0xc0dcf0, 0xd6eaf6)]; HAZE = hexc(0xcfe6f4)
def hills(o, rock=0., gold=0., tau=11000., seed=1):
    up = lambda q, i=cv2.INTER_LINEAR: cv2.resize(q, (W, H), interpolation=i); s, d, hh, sl = [up(o[..., k]) for k in range(4)]; dn = up(o[..., 1], cv2.INTER_NEAREST); m = cv2.resize((o[..., 1] > 0).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) > .5; d = np.maximum(d, dn)
    near = np.clip(1-d/9000, 0, 1); db, de = dabs(15, .55); db2, de2 = dabs(9, .5); a = wtile(db, seed); b = wtile(db2, seed+4); lo = wtile(soft(12, 1024, 1024, seed)); st = wtile(STK[2], seed); tex = np.where(near > .35, a, b)-.5
    t = np.clip((s-.10)/.85, 0, 1)*.86+tex*(.16+.22*near)+(lo-.5)*.14+st*.015; kk = np.select([t < .20, t < .42, t < .66, t < .88], [0, 1, 2, 3], 4)
    def pal(P): return np.stack(P)[kk]
    c = pal(GRN)
    if gold: c = c*(1-gold)+pal([hexc(q) for q in (0x6a7a34, 0x9a9c3e, 0xc6be52, 0xe6d874, 0xf6ec9c)])*gold
    r_ = ((sl-(.46-rock*.26))*5+tex*.9 > .5)[..., None]; c = np.where(r_ & (near[..., None]*0+rock+.35 > .4), pal(ROCKS), c)
    f = 1-np.exp(-d/tau); f = np.round(f*7+tex*.5)/7; f = np.clip(f, 0, 1)[..., None]; c = c*(1-f)+(pal(BLUE)*(1-f*.45)+HAZE*f*.45)*f
    y = np.arange(H)[:, None]/S; mist = np.clip((y-(HZ-24))/24, 0, 1)**1.5*np.clip(d/9000, .10, .85); mist = np.round(mist*6+(st*.12))/6; c = c*(1-np.clip(mist, 0, 1)[..., None])+HAZE*np.clip(mist, 0, 1)[..., None]
    # the ridges in ink: thick and dark near, thin and blue far away
    ld = np.log(np.where(m, np.maximum(d, 1), 4e5)); e1 = np.zeros((H, W), bool); e1[1:] = np.abs(ld[1:]-ld[:-1]) > .16; e1[:, 1:] |= np.abs(ld[:, 1:]-ld[:, :-1]) > .22; sk = np.zeros_like(e1); sk[1:] = m[1:] != m[:-1]; sk[:, 1:] |= m[:, 1:] != m[:, :-1]
    dd = cv2.erode(np.where(m, d, 9e5).astype(np.float32), np.ones((7, 7))); far = np.clip(dd/16000, 0, 1); pr = .55+.9*wtile(soft(48, 1024, 1024, seed+5)); ln = np.clip((2.9-1.5*far)*pr-dist(e1 | sk)+.6, 0, 1); mk = (wtile(de.astype(np.float32), seed) > .5) & (near > .4) & (wtile(soft(48, 1024, 1024, seed+9)) > .66) & (kk <= 2) & m; ln = np.maximum(ln, mk*.55); ik = hexc(0x1e2438)*(1-far[..., None])+hexc(0x6088bc)*far[..., None]; wa = (.92-.35*far)[..., None]*ln[..., None]
    c = c*(1-wa)+ik*wa; al = np.maximum(m.astype(np.float32), ln); return np.dstack([np.clip(c, 0, 1), al]).astype(np.float32)
# ---------------------------------------------------------------- towns, drawn with a ruler that slipped
X = lambda az: ((az+180)/360)*W1
class Pen:
    def __init__(s, im): s.im = im; s.r = np.random.default_rng(5)
    def poly(s, P, c, a=1.0):
        P = np.asarray(P, float)*S; x0, x1 = int(P[:, 0].min())-4, int(P[:, 0].max())+5; y0, y1 = max(0, int(P[:, 1].min())-4), min(H, int(P[:, 1].max())+5)
        if y1 <= y0: return
        m = np.zeros((y1-y0, x1-x0), np.uint8); cv2.fillPoly(m, [np.round((P-[x0, y0])*16).astype(np.int32)], 255, cv2.LINE_AA, 4); s.put(m.astype(np.float32)/255*a, x0, y0, c)
    def put(s, m, x0, y0, c): xs = np.arange(x0, x0+m.shape[1]) % W; q = s.im[y0:y0+m.shape[0]][:, xs]; k = m[..., None]; q[..., :3] = q[..., :3]*(1-k)+np.asarray(c)*k; q[..., 3:] = np.maximum(q[..., 3:], k); s.im[y0:y0+m.shape[0], xs] = q
    def line(s, P, w, c, closed=False, a=1.0):
        P = np.asarray(P, float)*S+s.r.normal(0, .5, (len(P), 2)); x0, x1 = int(P[:, 0].min())-6, int(P[:, 0].max())+7; y0, y1 = max(0, int(P[:, 1].min())-6), min(H, int(P[:, 1].max())+7)
        if y1 <= y0: return
        m = np.zeros((y1-y0, x1-x0), np.uint8); cv2.polylines(m, [np.round((P-[x0, y0])*16).astype(np.int32)], closed, 255, max(1, int(round(w))), cv2.LINE_AA, 4); s.put(m.astype(np.float32)/255*a, x0, y0, c)
WALL = [hexc(c) for c in (0xf4ead6, 0xe8d6bc, 0xd8e0e6, 0xf2d8c4, 0xc8d4de, 0xf6f2e8, 0xe4c8b0, 0xb8ccd8)]; ROOF = [hexc(c) for c in (0xd8523a, 0x3a84c8, 0xe07a4a, 0x4aa070, 0xb8bcc4)]
def skyline(im, a0, a1, seed, hmax=46, base=7, rows=3, tall=.10, gap=None):
    r = np.random.default_rng(seed); p = Pen(im); hmax *= 1.25
    for row in range(rows):
        x = X(a0); hz = (.72, .42, .10)[row+3-rows if rows < 3 else row]; mx = lambda c: np.asarray(c)*(1-hz)+hexc(0xb4d4ee)*hz; ink = mx(hexc(0x2a2a40)); lw = 1.4+1.0*(1-hz)
        while x < X(a1):
            t = (x-X(a0))/(X(a1)-X(a0)); env = np.sin(np.pi*np.clip(t, 0, 1))**.6; w = r.uniform(7, 18); h = base+hmax*env*(r.random()**1.7)*(1.0, .8, .55)[row]+(r.random() < tall)*hmax*.6*env; c = WALL[int(r.integers(len(WALL)))]; glass = h > hmax*.55 and r.random() < .6
            if glass: c = [hexc(q) for q in (0x6ab0cc, 0x8ac4d8, 0x5a98c0, 0x9ad0cc)][int(r.integers(4))]
            q = w*r.uniform(.58, .78); y = HZ+1; T = y-h; p.poly([(x, y), (x, T), (x+q, T), (x+q, y)], mx(np.minimum(1, c*1.06))); p.poly([(x+q, y), (x+q, T), (x+w, T+1.2), (x+w, y)], mx(c*np.array([.66, .64, .82])))
            fl = 3.4 if not glass else 2.6
            for yy in np.arange(T+2.6, y-2, fl):
                if glass: p.line([(x+.6, yy), (x+q-.6, yy)], 1.0, mx(c*.72))
                else:
                    for xx in np.arange(x+1.6, x+q-1.6, 2.9): p.poly([(xx, yy), (xx+1.5, yy), (xx+1.5, yy+1.5), (xx, yy+1.5)], mx(hexc(0xffe08a) if r.random() < .08 else hexc(0x5a7a98)))
            p.line([(x, y), (x, T), (x+w, T+(1.2 if False else 0)), (x+w, y)], lw, ink); p.line([(x+q, T), (x+q, y)], lw*.7, ink, a=.7)
            u = r.random()
            if u < .3: p.poly([(x+2, T), (x+2, T-3), (x+5, T-3), (x+5, T)], mx(hexc(0xd8dce4))); p.line([(x+2, T), (x+2, T-3), (x+5, T-3), (x+5, T)], lw*.7, ink)
            elif u < .5 and h < 26: rc = ROOF[int(r.integers(5))]; p.poly([(x-.4, T), (x+1, T-3.2), (x+w-1, T-3.2), (x+w+.4, T)], mx(rc)); p.line([(x-.4, T), (x+1, T-3.2), (x+w-1, T-3.2), (x+w+.4, T)], lw*.7, ink, True)
            elif h > 40: p.line([(x+q*.5, T), (x+q*.5, T-r.uniform(4, 11))], lw, ink)
            x += w*(.86 if row else 1)+(r.random() < .25)*r.uniform(1, 4)
        # trees at the foot
        for _ in range(int((X(a1)-X(a0))/7)):
            tx = r.uniform(X(a0), X(a1)); rr = r.uniform(2, 4.2); g = GRN[int(r.integers(0, 3))]; an = np.linspace(0, 6.28, 9)[:-1]; P = [(tx+np.cos(q)*rr*r.uniform(.8, 1.15), HZ+1-rr*.7+np.sin(q)*rr*.9) for q in an]
            if row == rows-1: p.poly(P, mx(g)); p.line(P, lw*.7, ink, True, .8)
def houses(im, a0, a1, n, seed, spread=22):
    r = np.random.default_rng(seed); p = Pen(im); J = []
    for _ in range(int(n*1.3)):
        x = X(r.uniform(a0, a1)); ys = np.where(im[:, int(x*S) % W, 3] > .5)[0]
        if len(ys): J.append((min(HZ-1, ys[0]/S+r.uniform(5, spread)), x))
    for y, x in sorted(J):
        w = r.uniform(4, 8.5); h = r.uniform(2.4, 4.4); k = r.uniform(1.6, 2.6); hz = .12; mx = lambda c: np.asarray(c)*(1-hz)+HAZE*hz; c = WALL[int(r.integers(len(WALL)))]; rc = ROOF[int(r.integers(5))]; ink = hexc(0x2a2a40); p.poly([(x, y), (x, y-h), (x+w, y-h), (x+w, y)], mx(c)); p.poly([(x+w*.7, y), (x+w*.7, y-h), (x+w, y-h), (x+w, y)], mx(c*np.array([.7, .68, .85]))); R_ = [(x-.6, y-h), (x+.9, y-h-k), (x+w-.9, y-h-k), (x+w+.6, y-h)]; p.poly(R_, mx(rc)); p.line(R_, 1.8, ink, True, .85); p.line([(x, y-h), (x, y), (x+w, y), (x+w, y-h)], 1.6, ink, a=.75); p.poly([(x+w*.2, y-h*.7), (x+w*.42, y-h*.7), (x+w*.42, y-h*.3), (x+w*.2, y-h*.3)], mx(hexc(0x3a5a78)))
def beach(im, a0, a1, h=4):
    p = Pen(im); n = 40; t = np.linspace(0, 1, n); x = X(a0)+(X(a1)-X(a0))*t; y = HZ-h*1.3*np.sin(np.pi*t)**.7; p.poly(list(zip(x, y))+[(x[-1], HZ+2), (x[0], HZ+2)], hexc(0xf8e6b8)); p.line(list(zip(x, y)), 1.6, hexc(0xb89a62)); r = np.random.default_rng(int(a0*7+a1))
    for _ in range(int((x[-1]-x[0])/9)): q = r.uniform(.08, .92); xx = x[0]+(x[-1]-x[0])*q; yy = HZ-h*.6*np.sin(np.pi*q); c = [hexc(v) for v in (0xe8483a, 0xf6c22a, 0x3a94d8, 0xf6f2e8)][int(r.integers(4))]; p.poly([(xx-1.6, yy), (xx, yy-1.7), (xx+1.6, yy)], c)
def out(im, name):
    c = im[..., :3]*im[..., 3:]; pm = np.dstack([c, im[..., 3]]).astype(np.float32); q = cv2.resize(pm, (W1*K, H1*K), interpolation=cv2.INTER_AREA); a = q[..., 3:]; rgb = np.where(a > 1e-3, q[..., :3]/np.maximum(a, 1e-3), 0); Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a])*255+.5).astype(np.uint8)).save(f'{AS}/{name}.webp', 'WEBP', quality=86, method=5); return rgb, a
def clouds():
    """R: how lit, G: ink, A: cloud"""
    H2 = 308; k = 4; Hh, Ww = H2*k, W1*k; r = np.random.default_rng(8); B = np.zeros((Hh, Ww), np.float32); A = np.zeros((Hh, Ww), np.float32); I = np.zeros((Hh, Ww), np.float32)
    from brush import SOFT; nz = SOFT[12]*.42+SOFT[24]*.36+SOFT[48]*.16+SOFT[96]*.06; nz = (nz-nz.min())/(nz.max()-nz.min())
    def cloud(cx, base, w, h, big):
        cx, base, w, h = cx*k, base*k, w*k, h*k; n = int(12+w/k/6); xs = np.clip(r.normal(0, .22, n), -.44, .44)*w; env = np.exp(-(xs/(w*.30))**2); rs = h*(.17+.17*r.random(n))*(.60+.60*env)*(1.12 if big else 1); ys = base-rs*.5-r.random(n)**1.1*(h-rs*1.3)*env
        x0, x1, y0, y1 = int(cx-w*.8), int(cx+w*.8), max(0, int(base-h*1.2)), min(Hh, int(base+10)); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = nz[(yy.astype(int)) % 1024, (xx.astype(int)) % 1024]-.5; best = np.full(yy.shape, -9., np.float32); sh = np.zeros_like(best); own = np.full(yy.shape, -1, np.int16)
        for i in np.argsort(-ys):
            px, py, rr = cx+xs[i], ys[i], rs[i]; q = ((xx-px)/rr)**2+((yy-py)/(rr*.92))**2-d*1.1; zz = np.sqrt(np.clip(1-q, 0, 1))*rr; b = (q < 1) & (zz+rr*.3 > best); nx, ny = (xx-px)/rr, (yy-py)/rr; l = np.clip(.50-.36*nx-.64*ny+.16*np.sqrt(np.clip(1-q, 0, 1))+d*.5, 0, 1); sh = np.where(b, l, sh); best = np.where(b, zz+rr*.3, best); own = np.where(b, i, own)
        m = (best > -9) & (yy < base+d*26); t = np.clip((base-yy)/h, 0, 1); sd = soft(48, yy.shape[0], yy.shape[1], int(cx) % 997)-.5; stk = tile(STK[3], yy.shape[0], yy.shape[1], int(cx) % 991); v = np.clip(sh*.80+t*.40-.10+sd*.14+stk*.018, 0, 1); v = cv2.GaussianBlur(v.astype(np.float32), (0, 0), 1.6); v = np.select([v < .22, v < .40, v < .58, v < .76], [.08, .32, .58, .82], 1.0).astype(np.float32)
        e = np.zeros_like(m); e[1:] |= m[1:] != m[:-1]; e[:, 1:] |= m[:, 1:] != m[:, :-1]; f = np.zeros_like(m); f[1:] |= (own[1:] != own[:-1]) & m[1:] & m[:-1]; f[:, 1:] |= (own[:, 1:] != own[:, :-1]) & m[:, 1:] & m[:, :-1]; pr = .5+.9*soft(24, yy.shape[0], yy.shape[1], 9); ln = np.maximum(np.clip(2.6*pr-dist(e)+.5, 0, 1), np.clip(1.7*pr-dist(f)+.4, 0, 1)*np.clip((np.abs(cv2.blur(np.where(m, sh, 0).astype(np.float32), (9, 9))-np.where(m, sh, 0)) > .10).astype(np.float32), 0, 1)*.55*(soft(24, yy.shape[0], yy.shape[1], 77) > .4))
        X_ = xx.astype(int) % Ww; Y_ = yy.astype(int); u = m | (ln > .02); B[Y_[m], X_[m]] = v[m]; I[Y_[u], X_[u]] = ln[u]; A[Y_[u], X_[u]] = np.maximum(A[Y_[u], X_[u]]*(~m[u]), np.maximum(m[u].astype(np.float32), ln[u]*.8))
    for _ in range(18): w = r.uniform(26, 90); cloud(r.uniform(0, W1), r.uniform(24, 120), w, w*r.uniform(.20, .32), 0)
    for _ in range(13): w = r.uniform(120, 240); cloud(r.uniform(0, W1), r.uniform(140, 226), w, w*r.uniform(.30, .44), 0)
    for _ in range(13): w = r.uniform(200, 400); cloud(r.uniform(0, W1), r.uniform(286, 298), w, r.uniform(90, 190), 1)
    q = cv2.resize(np.dstack([B*A, I*A, B*A, A]).astype(np.float32), (W1*K, H2*K), interpolation=cv2.INTER_AREA); a = q[..., 3:]; c = np.where(a > 1e-3, q[..., :3]/np.maximum(a, 1e-3), 0); Image.fromarray((np.dstack([np.clip(c, 0, 1), a])*255+.5).astype(np.uint8)).save(AS+'/clouds.webp', 'WEBP', quality=90, method=5); return c, a
if __name__ == '__main__':
    gp.skyline, gp.houses, gp.beach = skyline, houses, beach; a = sys.argv[1:] or list(gp.P)+['clouds']; T = []
    for n in a:
        t = time.time()
        if n == 'clouds': c, al = clouds(); v = c[..., :1]*np.array([1, 1, 1])+(1-c[..., :1])*np.array([.60, .70, .90]); v = v*(1-c[..., 1:2]*.6)+np.array([.35, .5, .75])*c[..., 1:2]*.6; v = v*al+np.array([.25, .55, .92])*(1-al)
        else: ms, kw, fin = gp.P[n]; im = hills(march(ms), seed=len(n), **kw); fin(im); c, al = out(im, 'bg_'+n); v = c*al+np.array([.72, .88, .97])*(1-al)
        T.append(v[:, 1500:3400]); print(n, round(time.time()-t, 1), flush=True)
    cv2.imwrite('/tmp/ink/pano.png', (np.vstack(T)*255).astype(np.uint8)[..., ::-1])
