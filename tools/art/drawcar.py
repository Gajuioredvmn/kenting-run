"""The cars drawn by hand: shapes of light with hard, dragged edges, ink round every panel.  Paint stays grey; the game puts the colour on."""
from brush import *
def post(L, lv, th, soft_=.012):
    """L into the levels lv at the thresholds th"""
    o = np.full(L.shape, lv[0], np.float32)
    for v, t in zip(lv[1:], th): o += (v-lv[lv.index(v)-1])*ss(t-soft_, t+soft_, L)
    return o
def drawcar(P, B, I, ppm, seed=1, line=1.0, crew=False):
    """P pages, B the photograph (RGBA 0..1 at 3x), I the mask at 2x (R paint, G, B lamps) -> rgba at 2x"""
    n, ids, z, alb8, a8 = P['n'], P['id'], P['z'], P['alb'], P['a']; H, W = ids.shape; B = cv2.resize(B, (W, H), interpolation=cv2.INTER_CUBIC) if B is not None else None
    ys, xs = np.where((a8 > 20) | (ids > 0)); y0, y1, x0, x1 = max(0, ys.min()-14)//2*2, min(H, ys.max()+16)//2*2, max(0, xs.min()-14)//2*2, min(W, xs.max()+16)//2*2; S = (slice(y0, y1), slice(x0, x1))
    n, ids, z, alb8, a8, sun, sky = n[S].astype(np.int16), ids[S], z[S], alb8[S], a8[S], P['sun'][S].astype(np.float32)/255, P['sky'][S].astype(np.float32)/255; h, w = ids.shape; m = ids > 0
    st = tile(STK[1], h, w, seed); st2 = tile(STK[5], h, w, seed); lo = soft(12, h, w, seed+31)-.5; mi = soft(48, h, w, seed+37)-.5
    if I is not None: I2 = cv2.resize(I, (W, H), interpolation=cv2.INTER_NEAREST)[S]; paint = I2[..., 0] > 76; lamp = I2[..., 2] > 30
    else: paint = lamp = np.zeros((h, w), bool)
    if B is not None:
        b = np.clip(B[S], 0, 1); ba = b[..., 3]; rgb = b[..., :3]; rgb = cv2.bilateralFilter((np.clip(rgb, 0, 1)*255).astype(np.uint8), 11, 34, 6).astype(np.float32)/255; Lb = lum(rgb); full = (ba > .4) | m
        q = Lb+st*.011+lo*.05+mi*.03
        g = post(q, [.10, .24, .37, .50, .60, .70, .86, 1.0], [.13, .26, .39, .50, .635, .77, .90]); g *= 1+st*.022+lo*.05
        # everything that is not paint keeps its own colour, in a few tones
        qs = post(q, [.05, .16, .30, .46, .64, .82, 1.0], [.08, .21, .36, .54, .73, .91]); ch = np.clip(rgb/np.maximum(Lb, .04)[..., None], 0, 3.2); k = np.clip(.88+.0*qs, 0, 1); col = np.clip(qs[..., None]*(1+(ch-1)*1.18), 0, 1)*(1+st*.02+lo*.06)[..., None]
        col += np.array([.02, .01, .05], np.float32)*(1-qs[..., None]); a_ = np.clip(alb8.astype(np.float32)/255, 0, 1); col = np.where(lamp[..., None], np.clip(a_*(.62+.5*np.clip(qs, .2, 1))[..., None]+(qs > .75)[..., None]*.3, 0, 1), col)
        c = np.where(paint[..., None], g[..., None]*np.ones(3, np.float32), col)
    else:
        full = m | (a8 > 60); a_ = cv2.bilateralFilter(alb8, 7, 40, 5).astype(np.float32)/255; hs = hsv(a_); hs[..., 1] = np.clip(hs[..., 1]*1.12, 0, 1); a_ = rgbf(hs); q = cv2.GaussianBlur(sun, (0, 0), 1.2)+st*.03+mi*.06; lit = ss(.30, .36, q); occ = ss(.12, .55, sky+st*.02)
        c = a_*np.array([.54, .50, .76], np.float32)*(.60+.40*occ[..., None]); c = c+(a_*np.array([1.05, 1.02, .97], np.float32)-c)*lit[..., None]; c *= (1+st*.02+lo*.06)[..., None]
    c = np.clip(c, 0, 1).astype(np.float32); g3 = lambda x: x
    sil, ov, cr, ci = edges(n, ids, z, m, alb8, ppm); sil = np.zeros((h, w), bool); f = full; sil[:, 1:] |= f[:, 1:] != f[:, :-1]; sil[1:] |= f[1:] != f[:-1]
    r1 = soft(24, h, w, seed+51); pres = .62+.76*r1; den = lambda e, s: cv2.GaussianBlur(e.astype(np.float32), (0, 0), s); crowd = ss(.10, .26, den(sil | ov, 7)*.8+den(cr, 7)*.8+den(ci, 7)*.6); k = 4.0*line
    def pen(e, rad, lose): d = dist(e); r = rad*pres*(1-lose*crowd); return np.clip(r-d+.6, 0, 1)*(r > .35)
    L = np.maximum.reduce([pen(sil, k*.70, .2), pen(ov, k*.46, .6), pen(cr, k*.32, .85), pen(ci, k*.34, .75)]); L = warp(L, 1.1, h, w, seed+3)*.95
    alpha = np.where(m, 1.0, np.where(full, np.maximum(b[..., 3] if B is not None else 0, a8/255.0), 0)).astype(np.float32); c4 = np.dstack([c*alpha[..., None], alpha]).astype(np.float32); ca = c4[..., 3:]; col = np.where(ca > 1e-3, c4[..., :3]/np.maximum(ca, 1e-3), 0)
    pk = cv2.dilate(paint.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool); ik = np.array([.10, .07, .13], np.float32)+cv2.dilate(col, np.ones((5, 5), np.uint8))*.16; ik = np.where(pk[..., None], .055, ik)
    out = col*(1-L[..., None])+ik*L[..., None]; al = np.maximum(ca[..., 0], L); pm = np.dstack([out*al[..., None], al]); hf = cv2.resize(pm, (w//2, h//2), interpolation=cv2.INTER_AREA); A = hf[..., 3:]; rgb = np.where(A > 1e-3, hf[..., :3]/np.maximum(A, 1e-3), 0)
    O = np.zeros((H//2, W//2, 4), np.float32); O[y0//2:y0//2+h//2, x0//2:x0//2+w//2] = np.dstack([np.clip(rgb, 0, 1), A]); return O
def loadp(p, bgr=False): a = cv2.imread(p, cv2.IMREAD_UNCHANGED); a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA); return a
def ramp(L, col):
    c = np.array([(col >> 16) & 255, (col >> 8) & 255, col & 255], np.float32)/255; keys = [(0, c*.10+np.array([.02, .01, .05])), (.22, c*.30+np.array([.03, .01, .07])), (.42, c*.62+np.array([.02, .0, .04])), (.60, c*.96), (.76, c*.92+.13), (.90, c*.45+np.array([.50, .52, .56])), (1, np.array([1, 1, 1]))]; out = np.zeros(L.shape+(3,), np.float32)
    for (a, ca), (b, cb) in zip(keys, keys[1:]): q = (L >= a) & (L <= b); t = ((L-a)/(b-a))[..., None]; out = np.where(q[..., None], ca+(cb-ca)*t, out)
    return np.clip(out, 0, 1)
if __name__ == '__main__':
    d = '/tmp/inkc/cars/rosso'; o0 = '/home/claude/kr/art/out/cars/rosso'; T = []; bg = np.array([.52, .52, .56])
    for i in (0, 1):
        P = np.load(f'{d}/race_{i}.npz'); I = loadp(f'{d}/raceid_{i}.png'); o = drawcar(P, loadp(f'{o0}/race_{i}.png').astype(np.float32)/255, I[..., :3]*(I[..., 3:] > 90), 65*4, seed=11); c = np.where((I[..., :1] > 76), ramp(lum(o[..., :3]), 0xe0141c), o[..., :3])
        K = drawcar(np.load(f'{d}/crew_{i*13}.npz'), None, None, 65*4, seed=5, crew=True); a = o[..., 3:]; v = c*a+bg*(1-a); a = K[..., 3:]; v2 = v*(1-a)+K[..., :3]*a; fr = ((I[..., 1:2] > 140) & (I[..., 3:] > 90)); v2 = np.where(fr, v, v2); T.append(v2)
    s = np.vstack(T); s = np.clip(s, 0, 1); cv2.imwrite('/tmp/ink/car.png', cv2.resize((s*255).astype(np.uint8)[..., ::-1], None, fx=1.3, fy=1.3, interpolation=cv2.INTER_LINEAR))
