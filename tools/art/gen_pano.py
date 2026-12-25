"""The horizon all the way round for every region, and the clouds.  python gen_pano.py [names]"""
import numpy as np, ctypes, cv2, sys, os, time
from PIL import Image
sys.path.insert(0, '/home/claude/kr/tools/art'); import pix
FOC = 394.7; W = round(2*np.pi*FOC); H = 192; HZ = 188; S = 2; AS = '/home/claude/kr/assets'; L = ctypes.CDLL('/home/claude/kr/tools/art/pano.so')
def march(ms, eye=60, sun=(-138, 40)):
    out = np.zeros((H*S, W*S, 4), np.float32); a = np.array(ms, np.float32); L.pano(W*S, H*S, ctypes.c_float(HZ*S-1), ctypes.c_float(FOC*S), ctypes.c_float(eye), a.ctypes.data_as(ctypes.c_void_p), len(ms), ctypes.c_float(sun[0]), ctypes.c_float(sun[1]), out.ctypes.data_as(ctypes.c_void_p)); return out
hexc = lambda c: np.array([(c >> 16 & 255), (c >> 8 & 255), c & 255], np.float32)/255
G = [hexc(c) for c in (0x1c4a24, 0x2c6a2c, 0x42873a, 0x64a448, 0x92c25c)]; BL = hexc(0x6a94c2); HAZ = hexc(0xbcd8ee); ROCK = [hexc(c) for c in (0x6a6a6c, 0x9a9a98, 0xc8c8c2)]
def grad(t, C): t = np.clip(t, 0, .999)*(len(C)-1); i = t.astype(int); f = (t-i)[..., None]; C = np.array(C); return C[i]*(1-f)+C[i+1]*f
def paint(o, rock=0., gold=0., tau=11000., seed=1):
    r = np.random.default_rng(seed); s, d, h, sl = [o[..., k] for k in range(4)]; m = d > 0; near = np.clip(1-d/9000, 0, 1); n = cv2.GaussianBlur(r.random(s.shape).astype(np.float32), (0, 0), 1.1); n = (n-.5)/n.std()*.5
    t = np.clip((s-.12)/.85, 0, 1)*.92+n*.10*near; c = grad(t, G)
    if gold: c = c*(1-gold)+c*np.array([1.35, 1.18, .72])*gold
    k = np.clip((sl-(.42-rock*.24))*5, 0, 1)*(.25+.75*rock); c = c*(1-k[..., None])+grad(t*1.05, ROCK)*k[..., None]
    f = 1-np.exp(-d/tau); lit = .35+.75*np.clip(s, 0, 1); far = BL*lit[..., None]*1.10; c = c*(1-f[..., None])+(far*(1-f[..., None]*.55)+HAZ*f[..., None]*.55)*f[..., None]
    y = np.arange(s.shape[0])[:, None]; mist = np.clip((y/S-(HZ-26))/26, 0, 1)**1.6*np.clip(d/9000, .12, .8); c = c*(1-mist[..., None])+HAZ*mist[..., None]; return np.concatenate([np.clip(c, 0, 1), m[..., None].astype(np.float32)], -1).astype(np.float32)
X = lambda az: int(((az+180)/360)*W)
def skyline(im, a0, a1, seed, hmax=46, base=7, rows=3, tall=.10, gap=None):
    """blocks of the town along the horizon, three deep, the far ones paler; lit from the left"""
    r = np.random.default_rng(seed); pal = [hexc(c) for c in (0xd8d4cc, 0xc4ccd4, 0x8fb0c8, 0xe6dccb, 0xb8a894, 0x7f9fb8, 0xcfd8dc, 0xdcc8b0)]
    for row in range(rows):
        x = X(a0); hz = .62-.24*row
        while x < X(a1):
            t = (x-X(a0))/(X(a1)-X(a0)); env = np.sin(np.pi*t)**.6; w = int(r.integers(6, 17)); h = int(base+hmax*env*(r.random()**1.8)*(1.0, .85, .6)[row]+(r.random() < tall)*hmax*.55*env); c = pal[r.integers(len(pal))]; q = int(w*r.uniform(.55, .8)); y0 = HZ-h
            for i in range(w):
                lit = 1.0 if i < q else .70; col = c*lit; col = col*(1-hz)+HAZ*hz; im[y0:HZ+1, (x+i) % W, :3] = col; im[y0:HZ+1, (x+i) % W, 3] = 1
                if 0 < i < w-1 and i != q and i % 2: 
                    for y in range(y0+3, HZ-1, 3): im[y, (x+i) % W, :3] = (hexc(0xffe9a8) if r.random() < .05 else c*lit*.62)*(1-hz)+HAZ*hz
            im[y0, [(x+i) % W for i in range(w)], :3] = np.minimum(1, c*1.15)*(1-hz)+HAZ*hz
            if h > 30 and r.random() < .4: a = int(r.integers(3, 8)); im[max(0, y0-a):y0, (x+w//3) % W, :3] = hexc(0x8a98a8)*(1-hz)+HAZ*hz; im[max(0, y0-a):y0, (x+w//3) % W, 3] = 1
            x += w+int(r.random() < .3)*int(r.integers(1, 4))
def houses(im, a0, a1, n, seed, spread=22):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x = X(r.uniform(a0, a1)); w = int(r.integers(3, 7)); hh = int(r.integers(2, 4)); col = im[:, x % W, 3]; ys = np.where(col > 0)[0]
        if not len(ys): continue
        y = min(HZ-1, ys[0]+int(r.integers(6, spread))); roof = hexc([0xc84a34, 0x3a78c0, 0xc84a34, 0x9aa0a8][r.integers(4)]); wall = hexc([0xf6f2e6, 0xeee4d0][r.integers(2)])
        for i in range(w):
            for j in range(hh): im[y-j, (x+i) % W, :3] = (roof if j == hh-1 else wall)*.86+HAZ*.14
def beach(im, a0, a1, h=4):
    for x in range(X(a0), X(a1)): t = (x-X(a0))/(X(a1)-X(a0)); k = max(1, round(h*np.sin(np.pi*t))); im[HZ-k:HZ+1, x % W, :3] = hexc(0xf2e4b8)*.85+HAZ*.15; im[HZ-k:HZ+1, x % W, 3] = 1
# range: direction, half width (deg), nearest and farthest ground (m), height (m), grain (m), sharpness, seed
P = dict(
 kaohsiung=([(-58, 60, 14000, 30000, 2500, 5200, 1.2, 3), (-30, 30, 9000, 15000, 620, 2600, 1.0, 9), (142, 38, 2400, 5200, 420, 1100, 1.0, 5)], {}, lambda i: (skyline(i, -50, 46, 41, 52), skyline(i, 104, 176, 43, 24, 5, 2))),
 coast=([(-62, 58, 16000, 34000, 2700, 5200, 1.2, 13), (-40, 40, 7000, 12000, 420, 2200, 1.0, 19), (56, 8, 11000, 13500, 330, 2400, .7, 15)], {}, lambda i: skyline(i, -30, 6, 45, 14, 3, 2, .05)),
 mountain=([(-52, 66, 5200, 12000, 1900, 3400, 1.5, 21), (-60, 56, 1900, 4400, 420, 1000, 1.1, 23), (30, 26, 7000, 11000, 520, 2200, 1.0, 25)], {}, lambda i: None),
 southcoast=([(-50, 66, 4200, 9000, 1150, 2300, 1.4, 31), (-48, 58, 1500, 3600, 420, 820, 1.1, 33), (25, 15, 5200, 8200, 360, 1500, 1.1, 35)], {}, lambda i: (houses(i, -70, 6, 60, 31, 30), beach(i, 14, 38, 2))),
 hengchun=([(-84, 40, 7000, 14000, 760, 2600, 1.2, 41), (-46, 6, 2500, 3500, 1000, 620, 1.3, 43), (-12, 32, 2600, 5600, 260, 1100, 1.0, 45), (45, 26, 5200, 8600, 330, 1700, 1.0, 47)], {}, lambda i: (beach(i, 16, 72, 5), houses(i, -34, 60, 70, 33, 14))),
 westcape=([(-80, 42, 6000, 12000, 560, 2400, 1.1, 51), (-14, 22, 2600, 5000, 230, 900, .9, 53), (50, 12, 8000, 10000, 170, 2000, .8, 55)], {}, lambda i: houses(i, -40, 6, 30, 35, 10)),
 tainan=([(-72, 54, 26000, 46000, 3600, 7000, 1.4, 61), (-60, 40, 12000, 20000, 520, 3000, 1.0, 63)], dict(tau=15000.), lambda i: (skyline(i, -34, 30, 47, 24, 4), skyline(i, 70, 120, 48, 12, 3, 2))),
 alishan=([(-20, 50, 13000, 22000, 4100, 4200, 1.9, 71), (-66, 60, 4000, 9000, 1500, 2300, 1.5, 73), (66, 56, 3400, 8000, 1200, 2100, 1.4, 75), (-10, 80, 1700, 3600, 300, 900, 1.1, 77)], {}, lambda i: None),
 taichung=([(-66, 58, 18000, 34000, 3300, 5200, 1.5, 81), (-50, 34, 4200, 7600, 330, 1900, .9, 83)], {}, lambda i: skyline(i, -44, 40, 49, 44, 6)),
 nantou=([(-30, 60, 11000, 20000, 3000, 3900, 1.7, 91), (-70, 54, 3000, 7000, 900, 1900, 1.3, 93), (62, 52, 3000, 7400, 820, 1800, 1.3, 95)], {}, lambda i: houses(i, -60, 50, 40, 37, 14)),
 taitung=([(-66, 58, 3600, 9400, 1500, 2400, 1.5, 101), (62, 46, 4200, 8800, 760, 2000, 1.2, 103), (-4, 28, 14000, 24000, 1900, 4200, 1.3, 105)], {}, lambda i: None),
 cingjing=([(-30, 66, 6200, 13000, 2300, 3000, 1.6, 111), (60, 58, 5200, 11000, 1700, 2700, 1.5, 113), (-10, 90, 1800, 3800, 260, 1200, .9, 115)], dict(gold=.55), lambda i: houses(i, -60, 40, 26, 39, 16)),
 hualien=([(-56, 62, 2600, 7600, 1700, 1700, 1.7, 121), (-20, 24, 6000, 11000, 1500, 2300, 1.6, 123), (30, 12, 9000, 13000, 700, 2400, 1.5, 125)], dict(rock=.55), lambda i: None),
 yilan=([(-60, 58, 4600, 10000, 1250, 2300, 1.4, 131), (18, 14, 9000, 13000, 520, 2300, 1.2, 133), (50, 6.5, 9000, 10600, 640, 1500, 1.0, 137), (57, 4, 9000, 10400, 260, 1200, .9, 139)], {}, lambda i: skyline(i, -36, -4, 50, 12, 3, 2)),
 taipei=([(-60, 60, 7000, 14000, 900, 2600, 1.2, 141), (40, 50, 5200, 11000, 1000, 2700, 1.1, 143)], {}, lambda i: skyline(i, -54, 56, 51, 46, 9)),
 northcoast=([(-58, 56, 3000, 7800, 760, 1900, 1.1, 151), (26, 11, 3200, 5200, 220, 900, 1.2, 153), (46, 8, 6000, 7600, 160, 1100, 1.1, 155)], {}, lambda i: houses(i, -60, 4, 40, 41, 14)),
)
def finish(im, n=56):
    a = im[..., 3] > .5; rgb = pix.curve(im[..., :3], c=1.06, sat=1.10); rng = np.random.default_rng(2); B = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])+.5)/16-.5; rgb = np.clip(rgb+np.tile(B, (H//4+1, W//4+1))[:H, :W, None]*.035, 0, 1); q = pix.quant(rgb.astype(np.float32), a, n); o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(q*255+.5, 0, 255); o[..., 3] = a*255; o[~a] = 0; return o
def clouds():
    H2 = 308; r = np.random.default_rng(8); B = np.zeros((H2, W), np.float32); A = np.zeros((H2, W), bool); sys.setrecursionlimit(10000)
    N = [cv2.resize(r.random((n, n)).astype(np.float32), (512, 512), interpolation=cv2.INTER_CUBIC) for n in (16, 34, 70, 140)]; nz = sum(n*w for n, w in zip(N, (.45, .28, .17, .10)))
    def cloud(cx, base, w, h, k):
        """a heap of domes on a flat foot; each pixel lit by its dome's slope, shaded toward the foot"""
        n = int(10+w/7); xs = np.clip(r.normal(0, .21, n), -.40, .40)*w; env = np.exp(-(xs/(w*.30))**2); rs = h*(.20+.18*r.random(n))*(.62+.55*env)*(1.15 if k else 1); ys = base-rs*.55-r.random(n)**1.2*(h-rs*1.4)*env
        x0, x1, y0, y1 = int(cx-w*.8), int(cx+w*.8), max(0, int(base-h*1.15)), min(H2, int(base+3)); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = nz[(yy.astype(int)*3) % 512, (xx.astype(int)*3) % 512]-.5; best = np.full(yy.shape, -9., np.float32); sh = np.zeros_like(best)
        for i in np.argsort(-ys):
            px, py, rr = cx+xs[i], ys[i], rs[i]; q = ((xx-px)/rr)**2+((yy-py)/(rr*.92))**2-d*.9; m = q < 1; z = np.sqrt(np.clip(1-q, 0, 1))*rr+(-ys[i]*.0)+i*.0; b = m & (z+rr*.3 > best); nx, ny = (xx-px)/rr, (yy-py)/rr; l = np.clip(.50-.34*nx-.62*ny+.18*np.sqrt(np.clip(1-q, 0, 1))+d*.5, 0, 1); sh = np.where(b, l, sh); best = np.where(b, z+rr*.3, best)
        m = (best > -9) & (yy < base+d*5); t = np.clip((base-yy)/h, 0, 1); v = np.clip(sh*.78+t*.34-.10, 0, 1); X_ = xx.astype(int) % W; Y_ = yy.astype(int); B[Y_[m], X_[m]] = v[m]; A[Y_[m], X_[m]] = True
    for _ in range(26): w = r.uniform(26, 90); cloud(r.uniform(0, W), r.uniform(20, 130), w, w*r.uniform(.20, .32), 0)          # high small ones
    for _ in range(16): w = r.uniform(110, 230); cloud(r.uniform(0, W), r.uniform(150, 236), w, w*r.uniform(.28, .42), 0)         # fair-weather cumulus
    for _ in range(11): w = r.uniform(170, 340); cloud(r.uniform(0, W), r.uniform(286, 298), w, r.uniform(66, 138), 1)            # towers standing on the horizon
    D = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])+.5)/16-.5; q = np.clip(np.round(B*7+np.tile(D, (H2//4+1, W//4+1))[:H2, :W]*.7)/7, 0, 1); o = np.zeros((H2, W, 4), np.uint8); o[..., 0] = o[..., 1] = o[..., 2] = q*255; o[..., 3] = A*255; Image.fromarray(o).save(AS+'/clouds.webp', 'WEBP', lossless=True, quality=90, method=4); print('clouds', os.path.getsize(AS+'/clouds.webp')//1024, 'KB')
if __name__ == '__main__':
    a = sys.argv[1:] or list(P)+['clouds']
    for n in a:
        if n == 'clouds': clouds(); continue
        t = time.time(); ms, kw, fin = P[n]; o = march(ms); c = paint(o, seed=len(n), **kw); p = c.copy(); p[..., :3] *= p[..., 3:]; q = p.reshape(H, S, W, S, 4).mean((1, 3)); al = q[..., 3:]; q[..., :3] = np.where(al > 0, q[..., :3]/np.maximum(al, 1e-3), 0); q[..., 3] = (al[..., 0] > .5); fin(q); im = finish(q); Image.fromarray(im).save(f'{AS}/bg_{n}.webp', 'WEBP', lossless=True, quality=90, method=4); print(n, round(time.time()-t, 1), 's', os.path.getsize(f'{AS}/bg_{n}.webp')//1024, 'KB', flush=True)
