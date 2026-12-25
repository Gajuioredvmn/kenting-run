"""Small growing things and light stuff in the air, drawn leaf by leaf with brush and pen -> art/ink/hand/.  python plants.py [names]"""
import numpy as np, cv2, os, sys, json, zlib
O = '/home/claude/kr/art/ink/hand'; os.makedirs(O, exist_ok=True); INK = (.13, .10, .18)
def hx(c): return np.array([(c >> 16 & 255), (c >> 8 & 255), c & 255], np.float32)/255 if isinstance(c, (int, np.integer)) else np.asarray(c, np.float32)
class Art:
    """a sheet w x h metres at P dots to a metre; y goes up from the ground, x from the middle"""
    def __init__(s, name, w, h, ppm=40, below=.06, **o): s.name, s.ppm, s.P, s.w, s.h, s.b, s.o = name, ppm, ppm*4, w, h, below, o; s.H, s.W = int((h+below)*s.P)//4*4, int(w*s.P)//4*4; s.c = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.r = np.random.default_rng(zlib.crc32(name.encode()))
    def px(s, P): P = np.asarray(P, float); return np.stack([s.W/2+P[:, 0]*s.P, s.H-(P[:, 1]+s.b)*s.P], 1)
    def _put(s, m, x0, y0, col, al): m = m.astype(np.float32)/255*al; h, w = m.shape; c = s.c[y0:y0+h, x0:x0+w]; a = s.a[y0:y0+h, x0:x0+w]; k = m[..., None]; c[:] = c*(1-k)+hx(col)*k; a[:] = np.maximum(a, m)*1.0 if False else a*(1-m)+m
    def _box(s, Q, pad): x0, y0 = np.floor(Q.min(0)-pad).astype(int); x1, y1 = np.ceil(Q.max(0)+pad).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(s.W, x1), min(s.H, y1); return x0, y0, x1, y1
    def fill(s, P, col, al=1.0, raw=False):
        Q = np.asarray(P, float) if raw else s.px(P); x0, y0, x1, y1 = s._box(Q, 2)
        if x1 <= x0 or y1 <= y0: return
        m = np.zeros((y1-y0, x1-x0), np.uint8); cv2.fillPoly(m, [np.round((Q-[x0, y0])*16).astype(np.int32)], 255, cv2.LINE_AA, 4); s._put(m, x0, y0, col, al)
    def pen(s, P, w=2.6, col=INK, closed=False, al=1.0, taper=True):
        """w in dots of the finished picture at 2x; swells in the middle"""
        Q = s.px(P); w *= 2; x0, y0, x1, y1 = s._box(Q, w+3)
        if x1 <= x0 or y1 <= y0: return
        if closed: Q = np.vstack([Q, Q[:1]])
        m = np.zeros((y1-y0, x1-x0), np.uint8); n = len(Q)-1
        for i in range(n): t = (i+.5)/n; k = w*(.55+.45*np.sin(np.pi*t)) if taper and not closed else w*s.r.uniform(.72, 1.1); cv2.line(m, tuple(np.round((Q[i]-[x0, y0])*16).astype(int).tolist()), tuple(np.round((Q[i+1]-[x0, y0])*16).astype(int).tolist()), 255, max(1, int(round(k))), cv2.LINE_AA, 4)
        s._put(m, x0, y0, col, al)
    def shape(s, P, col, w=2.6, light=None, dark=None, line=INK):
        """a coloured shape: shade at its foot right, light at its upper left, a line round it"""
        P = np.asarray(P, float); s.fill(P, col); c = P.mean(0)
        if dark is not None: lo = P.copy(); d = (P-c)@np.array([.6, -.8]); q = P[d > -.02*np.abs(d).max()] if (d > 0).sum() > 2 else None; s.fill(np.vstack([q, c+(c-q.mean(0))*.05]) if q is not None else P, dark)
        if light is not None: s.fill(c+(P-c)*.55+(P.max(0)-P.min(0))*np.array([-.12, .14]), light)
        if w: s.pen(P, w, line, True)
    def ell(s, x, y, rx, ry, n=16, a0=0., rag=.05): t = np.linspace(0, 2*np.pi, n, endpoint=False)+a0; k = 1+s.r.normal(0, rag, n) if rag else 1; return np.stack([x+np.cos(t)*rx*k, y+np.sin(t)*ry*k], 1)
    def curve(s, x, y, a, l, bend, n=9): t = np.linspace(0, 1, n); an = np.radians(a)+bend*t**1.3; d = l/(n-1); return np.stack([x+np.r_[0, np.cumsum(np.cos(an[:-1])*d)], y+np.r_[0, np.cumsum(np.sin(an[:-1])*d)]], 1)
    def blade(s, x, y, a, l, w, col, bend=0., line=0, prof=None, rib=None, lc=INK, n=11):
        C = s.curve(x, y, a, l, bend, n); d = np.gradient(C, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); N = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, n); wd = (prof(t) if prof else np.sin(np.pi*np.clip(t*.82+.18, 0, 1))**.8)*w/2; wd[-1] = 0; P = np.vstack([C+N*wd[:, None], (C-N*wd[:, None])[::-1]]); s.fill(P, col)
        if rib is not None: s.fill(np.vstack([C, (C-N*wd[:, None]*.92)[::-1]]), rib)
        if line: s.pen(P, line, lc, True)
        return C
    def save(s, **o):
        pm = np.dstack([s.c*s.a[..., None], s.a]); q = cv2.resize(pm.astype(np.float32), (s.W//2, s.H//2), interpolation=cv2.INTER_AREA); a = q[..., 3:]; rgb = np.where(a > 1e-3, q[..., :3]/np.maximum(a, 1e-3), 0); im = (np.dstack([np.clip(rgb, 0, 1), a])*255+.5).astype(np.uint8); f = s.name.replace('#', '~'); cv2.imwrite(f'{O}/{f}.png', cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA)); m = dict(name=s.name, w=s.W//4, h=s.H//4, ppm=s.ppm, ax=s.W/8, ay=s.H/4-s.b*s.ppm, collide=0); m.update(s.o); m.update(o); json.dump(m, open(f'{O}/{f}.json', 'w')); return im
D = {}
def art(name, n=1):
    def d(f): D[name] = (f, n); return f
    return d
GR = [0x24602f, 0x3c8a3a, 0x5cae44, 0x86cc54, 0xb8e66e]; DG = 0x173f26
def tuft(A, x, w, h, cols, n, line=.24, lean=0, ink=DG, seedw=.05):
    r = A.r; B = sorted([(r.random(), x+r.normal(0, w*.30), r.uniform(.45, 1.0)) for _ in range(n)], key=lambda q: -q[2])
    for i, (u, X, k) in enumerate(B): f = i/len(B); c = cols[int(np.clip((.15+.8*f)*len(cols)+r.normal(0, .5), 0, len(cols)-1))]; a = 90-(X-x)/w*62+lean+r.normal(0, 9); A.blade(X, -.03, a, h*k, seedw*r.uniform(.8, 1.4), c, r.normal(0, .5)-(X-x)/w*.8, 1.0 if r.random() < line else 0, lc=ink)
def daisy(A, x, y, s, pet, cen, n=8, lw=1.1):
    a0 = A.r.random()*6
    for k in range(n): A.blade(x, y, np.degrees(a0)+k*360/n, s, s*.52, pet, 0, 0, prof=lambda t: np.sin(np.pi*np.clip(t*.9+.05, 0, 1))**.6)
    t = np.linspace(0, 2*np.pi, n*4, endpoint=False); rr = s*(.80+.20*np.abs(np.cos((t-a0)*n/2)))
    if lw: A.pen(np.stack([x+np.cos(t)*rr, y+np.sin(t)*rr*.95], 1), lw, tuple(hx(pet)*np.array([.52, .46, .62])), True)
    A.shape(A.ell(x, y, s*.30, s*.28, 9), cen, .9, line=tuple(hx(cen)*.45))
@art('grassl', 4)
def _(A_, i): A = A_(3.6, 1.15); [tuft(A, x, .9, A.r.uniform(.45, .85), GR, 46) for x in (-.8, .75, 0., -.35, .4)]; return A
@art('wild', 6)
def _(A_, i):
    """roadside flowers: beggar-ticks, goatweed, wedelia, lantana, cosmos, morning glory"""
    A = A_(3.4, 1.3); r = A.r; [tuft(A, x, .85, r.uniform(.4, .62), GR, 34, .18) for x in (-.8, .8, 0)]; pet, cen, s, n, H = ((0xfffdf2, 0xf6b81e, .10, 6, .95), (0xb49af0, 0xe8dcff, .062, 9, .85), (0xffd21e, 0xf09a14, .085, 9, .62), (0xff7a34, 0xffd23a, .05, 7, .75), (0xff8ac0, 0xffd84a, .125, 8, 1.1), (0x7a6af0, 0xfff6e0, .115, 5, .6))[i]; Q = sorted([(r.uniform(-1.12, 1.12), r.uniform(.25, H)) for _ in range((26, 40, 34, 30, 17, 22)[i])], key=lambda q: -q[1])
    for x, y in Q: A.pen(A.curve(x*.86, 0, 90-(x*.14)/max(y, .1)*40, y, 0, 5), 1.2, tuple(hx(GR[1])))
    for x, y in Q:
        if i in (1, 3): [daisy(A, x+r.normal(0, .05), y+r.normal(0, .04), s*.8, (pet, (0xff4a5a, 0xffb02a, 0xff6ab0)[k % 3])[i == 3], cen, 6, 0) for k in range(5)]
        else: daisy(A, x, y, s*r.uniform(.8, 1.15), pet, cen, n)
    return A
@art('mingrass', 3)
def _(A_, i):
    """芒草: long arching blades and silver plumes"""
    A = A_(4.4, 2.9, 32, sway=1); r = A.r; tuft(A, 0, 1.5, 1.7, [0x5a7a34, 0x7a9a40, 0x9cba52, 0xc4d478], 90, .22, seedw=.05)
    for k in range((11, 14, 9)[i]):
        x = r.normal(0, .42); a = 90-x*34+r.normal(0, 5); l = r.uniform(1.7, 2.35); C = A.curve(x*.6, 0, a, l, -np.sign(x+.01)*.35, 10); A.pen(C, 1.5, tuple(hx(0x8a8a4a))); tip = C[-1]; d = C[-1]-C[-2]; ta = np.degrees(np.arctan2(d[1], d[0])); col = (0xf6ecd6, 0xecd8c8, 0xe0c0b8)[int(r.integers(3))]
        for q in range(15): u = q/15; b = C[-3]+(tip-C[-3])*u*1.6; [A.blade(b[0], b[1], ta+sg*(34-16*u)+r.normal(0, 6), .30*(1-.45*u), .032, hx(col)*r.uniform(.88, 1.04), -sg*.4) for sg in (-1, 1)]
        A.pen(np.array([C[-3]+(tip-C[-3])*u for u in np.linspace(0, 1.9, 7)]), 1.2, (.55, .42, .36))
    return A
@art('taro', 3)
def _(A_, i):
    """姑婆芋: great heart-shaped leaves on thick stalks"""
    A = A_(3.8, 1.95, 36); r = A.r; L = sorted([(r.uniform(-.95, .95), r.uniform(.55, 1.35), r.uniform(.36, .56)) for _ in range(9)], key=lambda q: -q[1]); tuft(A, 0, 1.8, .4, GR, 60, .15)
    for x, y, s in L: A.pen(np.array([(x*.25+r.normal(0, .05), 0), (x*.6, y*.55), (x, y)]), 3.4, tuple(hx(0x4a8a3c)), taper=False)
    for x, y, s in L:
        a = np.radians(-90+x*42+r.normal(0, 14)); ca, sa = np.cos(a), np.sin(a); t = np.linspace(0, 2*np.pi, 26, endpoint=False); R = s*(1-.50*np.sin(t-np.pi/2)**3*0-.30*np.cos(t*1)+.10*np.cos(2*t)); X = np.cos(t+np.pi)*R*1.1-.25*s; Y = np.sin(t+np.pi)*R*.82; X, Y = -X, Y; X = np.where(np.abs(Y) < .12*s, np.where(X < -.2*s, X+.34*s, X), X); P = np.stack([x+X*ca-Y*sa, y+(X*sa+Y*ca)*.80], 1); c = (0x1f6a3c, 0x2c8446, 0x46a04a, 0x6cbc4e)[int(r.integers(0, 4))]; tip = np.array([x+ca*s*1.25, y+sa*s*1.0]); o = np.array([x-ca*s*.2, y-sa*s*.16]); A.fill(P, c); up = P[((P-o)@np.array([-sa, ca*.8])) > 0]
        if len(up) > 3: A.fill(np.vstack([o, up[np.argsort(np.arctan2(*(up-o).T[::-1]))], tip]) if False else cv2.convexHull(np.vstack([up, [o, tip]]).astype(np.float32))[:, 0], hx(c)*np.array([1.16, 1.14, 1.0]))
        for k in range(1, 5): u = k/5; b = o+(tip-o)*u; [A.pen(np.array([b, b+np.array([ca*.5-sg*sa, (sa*.5+sg*ca)*.8])*s*(.62-.35*u)]), 1.0, tuple(np.minimum(1, hx(c)*1.45+.06))) for sg in (-1, 1)]
        A.pen(np.array([o, tip]), 1.6, tuple(np.minimum(1, hx(c)*1.5+.1))); A.pen(P, 2.3, INK, True)
    return A
@art('fern', 2)
def _(A_, i):
    A = A_(2.4, 1.15); r = A.r
    for k in range(13):
        a = 90+(k-6)*13+r.normal(0, 4); l = r.uniform(.75, 1.1); C = A.curve((k-6)*.03, 0, a, l, -np.sign(k-5.9)*1.0, 13); c = GR[int(np.clip(1+k % 3+r.integers(0, 2), 0, 4))]
        for q in range(1, 13): d = C[q]-C[q-1]; ta = np.degrees(np.arctan2(d[1], d[0])); u = q/13; [A.blade(*C[q], ta+sg*62, .20*(1-u)**.7*min(1, u*5)+.02, .055, c if sg > 0 else hx(c)*.84, 0) for sg in (-1, 1)]
        A.pen(C, 1.2, tuple(hx(DG)))
    return A
@art('lily', 2)
def _(A_, i):
    """野百合: white trumpets on tall stems"""
    A = A_(2.8, 1.65); r = A.r; tuft(A, 0, 1.4, .5, GR, 70, .18)
    for k in range(8):
        x = -.75+k*.21+r.normal(0, .04); h = r.uniform(.8, 1.3); C = A.curve(x, 0, 90+r.normal(0, 5), h, r.normal(0, .15), 7); A.pen(C, 1.8, tuple(hx(0x4a9a40))); [A.blade(*C[q], 90+(-1)**q*55, .20, .045, GR[2+q % 2], 0, .7, lc=DG) for q in range(1, 6)]
        for sg in ((-1, 1) if k % 2 else (1,)):
            t = C[-1]; a = sg*28-8; ca, sa = np.cos(np.radians(a if sg > 0 else 180+a)), np.sin(np.radians(a if sg > 0 else 180+a)); f = lambda u, v: t+np.array([ca*u-sa*v, sa*u+ca*v]); P = np.array([f(0, .02), f(.12, .035), f(.22, .10), f(.27, .13), f(.24, .03), f(.29, -.01), f(.24, -.04), f(.26, -.14), f(.21, -.10), f(.12, -.035), f(0, -.02)]); A.shape(P, 0xfffef6, 1.7, None, None, (.42, .42, .52)); A.pen(np.array([f(.20, 0), f(.27, .01)]), 1.6, tuple(hx(0xf2a81e)))
    return A
@art('sunflower', 2)
def _(A_, i):
    A = A_(3.0, 2.2, 36); r = A.r; Q = sorted([(-.95+k*.24+r.normal(0, .04), r.uniform(1.0, 1.75)) for k in range(9)], key=lambda q: -q[1])
    for x, h in Q: A.pen(A.curve(x, 0, 90, h, 0, 5), 2.6, tuple(hx(0x4a8a34)), taper=False); [A.blade(x, h*u, 90+sg*66, .34, .20, GR[int(r.integers(1, 4))], -sg*.7, 1.3) for u, sg in ((.25, 1), (.4, -1), (.55, 1), (.7, -1))]
    for x, h in Q: daisy(A, x, h, .23, 0xffc81e, 0x7a4a22, 15, 1.5)
    return A
@art('banana', 3)
def _(A_, i):
    """香蕉: torn paddles of leaves, a bunch hanging, a purple bud"""
    A = A_(6.6, 5.4, 28, sway=1, collide=.1); r = A.r
    for sx, H in (((0, 2.5), (-.7, 1.9)), ((0, 2.7), (.75, 2.1), (-.6, 1.5)), ((.1, 2.4),))[i]:
        A.shape([(sx-.17, 0), (sx-.12, H*.5), (sx-.09, H), (sx+.09, H), (sx+.13, H*.5), (sx+.18, 0)], 0x9aa84e, 2.4, None, 0x7a8a40); [A.pen(np.array([(sx-.12+q*.06, .05), (sx-.09+q*.045, H*.9)]), 1.1, tuple(hx(0x5a6a30))) for q in range(1, 4)]; n = 9
        for k in sorted(range(n), key=lambda q: -abs(q-n/2+.5)):
            a = 90+(k-(n-1)/2)*21+r.normal(0, 5); l = r.uniform(2.1, 2.7); C = A.curve(sx, H-.05, a, l, -np.sign(k-(n-1)/2+.01)*r.uniform(.9, 1.5)*min(1, abs(k-(n-1)/2)*.5+.25), 22); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, 22); wd = .30*np.sin(np.pi*np.clip(t*1.0, 0, 1))**.55*(t > .08); c = GR[int(np.clip(4-abs(k-4)*.6+r.normal(0, .5), 1, 4))]
            for sg in (-1, 1):
                E = C+sg*N*wd[:, None]; cut = [q for q in range(4, 21) if r.random() < .30]; P = [C[2]]; [P.extend([E[q]] if q not in cut else [E[q], C[q]+(E[q]-C[q])*r.uniform(.25, .6), E[q]+d[q]*.05]) for q in range(2, 22)]; P = np.array(P+[C[-1]]+list(C[::-1][:20])); lit_ = (sg*N[:, 1].mean()) > 0; A.fill(P, hx(c)*(1.10 if lit_ else .80)); A.pen(np.array(P[:len(P)-20]), 1.6, INK); [A.pen(np.array([C[q], C[q]+(E[q]-C[q])*.8+d[q]*.05]), .8, tuple(hx(c)*(.80 if lit_ else .62))) for q in range(4, 21, 2)]
            A.pen(C, 2.0, tuple(hx(0xd8ea8a)), taper=False)
        if i != 2: [[A.shape(A.ell(sx+.24+q*.075, H-.35-j*.15, .042, .10, 8), 0xb8cc40 if j else 0xf2d23a, 1.3) for q in range(4)] for j in range(4)]; A.shape([(sx+.30, H-1.0), (sx+.42, H-1.12), (sx+.36, H-1.36), (sx+.27, H-1.14)], 0x8a2a5a, 1.6)
    return A
@art('reeds', 3)
def _(A_, i):
    A = A_(4.6, 2.6, 32, sway=1); r = A.r; tuft(A, 0, 1.7, 1.6, [0x4a7a3a, 0x6a9a44, 0x92ba54, 0xbcd47a], 110, .22, seedw=.045)
    for k in range(9):
        x = r.uniform(-1.1, 1.1); C = A.curve(x, 0, 90-x*8, r.uniform(1.6, 2.2), 0, 6); A.pen(C, 1.6, tuple(hx(0x7a8a3a))); t = C[-1]
        if i == 1: [A.blade(t[0], t[1]-q*.03, 90+(-1)**q*r.uniform(15, 40), .26, .03, (0xc8a070, 0xe0c090)[q % 2], 0) for q in range(12)]
        else: A.shape(A.ell(t[0], t[1], .05, .20, 12, 0, .02), 0x8a4a26, 1.8, 0xb0683a); A.pen(np.array([t+[0, .2], t+[0, .36]]), 1.2, tuple(hx(0x7a8a3a)))
    return A
# ---------------------------------------------------------------- overhead
@art('bough', 3)
def _(A_, i):
    """a limb of a big tree reaching out over the road, leaves hanging from it; it comes from the left"""
    A = A_(11.6, 4.8, 22, below=0, sway=1, ax=.5*22); r = A.r; base = np.array([(-5.5, 2.6), (-3.4, 2.9), (-1.0, 2.75), (1.6, 2.95), (4.0, 2.6)])+[0, .1*i]; w = np.array([.34, .28, .20, .13, .05]); P = np.vstack([base+np.c_[0*w, w/2], (base-np.c_[0*w, w/2])[::-1]]); T = [(base[1], (-1.9, 3.7)), (base[2], (.5, 3.7)), (base[2], (.2, 1.9)), (base[3], (3.1, 3.5)), (base[1], (-2.3, 2.0))]
    for a, b in T: A.pen(np.array([a, (np.array(a)+b)/2+[0, .06], b]), 5, tuple(hx(0x6a4e3a)), taper=False)
    A.shape(P, 0x7a5a42, 2.6, None, 0x5a4232); Cn = [(x, 3.05+.5*np.sin(x*.9+i), r.uniform(.5, .8)) for x in np.linspace(-4.9, 4.4, 15)]+[(x, 2.0+.25*np.sin(x*2+i), r.uniform(.35, .6)) for x in np.linspace(-4.2, 3.6, 9)]; cols = ([0x1e5a30, 0x2f7f3a, 0x55a548, 0x8fcb58, 0xc9e87a], [0x24522c, 0x3c7a36, 0x6a9e3e, 0xa8c850, 0xe0e070], [0x9a3a1a, 0xd8481e, 0xf4702a, 0xffa03a, 0xffd06a])[i]
    for x, y, R in sorted(Cn, key=lambda q: q[1]*0+r.random()):
        A.fill(A.ell(x, y, R*1.25, R*.72, 14, 0, .08), cols[0])
        L = [(x+np.cos(t)*u*R*1.35, y+np.sin(t)*u*R*.80) for t, u in zip(r.random(62)*6.283, np.sqrt(r.random(62)))]
        for X, Y in sorted(L, key=lambda q: r.random()+.0*q[1]): k = np.clip((Y-y)/(R*.8)*.5+.5-(X-x)/R*.12+r.normal(0, .17), 0, .99); A.blade(X, Y, r.normal(-90, 55), .30, .15, cols[int(k*len(cols))], r.normal(0, .4), 1.0 if r.random() < .30 else 0, lc=(.09, .15, .13) if i < 2 else (.35, .10, .08))
    return A
def wire(A, x0, x1, y, sag, n=33): x = np.linspace(x0, x1, n); t = (x-x0)/(x1-x0); P = np.stack([x, y-sag*4*t*(1-t)], 1); A.pen(P, 1.6, INK, taper=False); return P
def poles(A):
    for sg in (-1, 1): x = sg*10.15; A.shape([(x-.07, 0), (x+.07, 0), (x+.055, 6.9), (x-.055, 6.9)], 0xc8a860, 2.0, None, 0xa08040); [A.pen(np.array([(x-.07, y), (x+.07, y+.02)]), 1.5, tuple(hx(0x7a5a2a))) for y in np.arange(.6, 6.8, .62)]; A.shape([(x-.28, 0), (x+.28, 0), (x+.2, .38), (x-.2, .38)], 0xb0aab4, 2.0, None, 0x8a8494)
@art('xlantern', 2)
def _(A_, i):
    """a string of lanterns from side to side of the street"""
    A = A_(21, 7.0, 18, glow=1); A.lit = []; poles(A); P = wire(A, -10.1, 10.1, 6.5, 1.0, 43)
    for k in range(2, 41, 3 if i == 0 else 4):
        x, y = P[k]; c, c2 = ((0xe8301e, 0xff6a3a), (0xffb82a, 0xffdc6a), (0xe8301e, 0xff6a3a))[(k//3) % 3 if i else 0]; A.pen(np.array([(x, y), (x, y-.12)]), 1.4, INK); Q = A.ell(x, y-.44, .36, .30, 16, 0, .012); A.shape(Q, c, 2.4, c2); [A.pen(np.array([(x+q*.17, y-.18), (x+q*.27, y-.44), (x+q*.17, y-.70)]), 1.0, tuple(hx(c)*.6)) for q in (-1, 0, 1)]; [A.shape([(x-.15, y+dy-.05), (x+.15, y+dy-.05), (x+.15, y+dy+.03), (x-.15, y+dy+.03)], 0xffd84a, 1.4) for dy in (-.15, -.74)]; [A.pen(np.array([(x+q*.05, y-.78), (x+q*.09, y-1.06)]), 1.3, tuple(hx(0xffc02a))) for q in (-1, 0, 1)]; A.lit.append(Q)
    return A
@art('xflags', 3)
def _(A_, i):
    """bunting"""
    A = A_(21, 7.0, 18); poles(A); C = ((0xf04a3a, 0xffd23a, 0x3aa0e8, 0x4ac070, 0xfffaf0), (0x3aa0e8, 0xfffaf0), (0xff7ab0, 0xffd23a, 0x6ad8d0, 0xfffaf0))[i]
    for z, sg in ((6.6, .7), (6.3, .95)):
        P = wire(A, -10.1, 10.1, z, sg, 61)
        for k in range(1, 59, 2): a, b = P[k], P[k+1]; m = (a+b)/2+[A.r.normal(0, .05), -A.r.uniform(.42, .52)]; c = C[(k//2+(z < 1.7)) % len(C)]; A.shape([a, b, m], c, 1.7); A.fill([a, (a+b)/2, m], np.minimum(1, hx(c)*1.12+.03))
    return A
@art('laundry', 2)
def _(A_, i):
    A = A_(6, 2.3, 30); [A.shape([(x-.04, 0), (x+.04, 0), (x+.04, 2.1), (x-.04, 2.1)], 0xb08a5a, 1.8) for x in (-2.8, 2.8)]; P = wire(A, -2.8, 2.8, 2.05, .16, 29); r = A.r
    for k, c in zip(range(2, 26, 5), ((0xfffaf0, 0xf05a4a, 0x5ab0f0, 0xffd23a, 0xf0a0c0), (0x6ad0a0, 0xfffaf0, 0x3a5aa8, 0xf0f0f0, 0xff8a4a))[i]):
        x, y = P[k]; h = r.uniform(.8, 1.15)
        if (k//5) % 2 == i: Q = [(x-.12, y), (x-.42, y-.12), (x-.36, y-.34), (x-.24, y-.28), (x-.25, y-h), (x+.25, y-h-.03), (x+.24, y-.28), (x+.36, y-.34), (x+.42, y-.12), (x+.12, y)]
        else: Q = [(x-.45, y), (x-.43, y-h*.5), (x-.47, y-h), (x+.42, y-h+.04), (x+.45, y-h*.5), (x+.43, y)]
        A.shape(Q, c, 2.0); A.fill(np.array(Q)[-3:]*1.0, hx(c)*.8) if False else None; A.pen(np.array([(x+.1, y-.2), (x+.14, y-h*.8)]), 1.1, tuple(hx(c)*.68))
    return A
# ---------------------------------------------------------------- things in the air: frames of a wing beat
def bird(A, f, body, wing, tip, s=1., beak=0xf2a02a, long=0):
    a = (.62, .15, -.35, .10)[f]; q = lambda P: np.array(P)*s+[0, .5*A.h]
    for sg in (-1, 1): W = [(sg*.05, .05), (sg*.26, .10+a*.30), (sg*.62, .04+a*.62), (sg*.40, -.02+a*.34), (sg*.05, -.06)]; A.shape(q(W), wing, 1.8); A.fill(q([W[1], W[2], W[3]]), tip); A.pen(q(W), 1.6, INK, True)
    A.shape(q([(0, .17+long*.12), (.05, .10), (.065, -.04), (.02, -.22-long*.1), (-.02, -.22-long*.1), (-.065, -.04), (-.05, .10)]), body, 1.8)
@art('gull', 4)
def _(A_, i): A = A_(1.5, 1.1, 40, below=0); bird(A, i, 0xffffff, 0xe6ecf4, 0x5a6478); return A
@art('egretfly', 4)
def _(A_, i): A = A_(1.9, 1.3, 40, below=0); bird(A, i, 0xffffff, 0xffffff, 0xeef2fa, 1.25, long=1); return A
@art('swallow', 4)
def _(A_, i): A = A_(.9, .7, 48, below=0); bird(A, i, 0x2a3a6a, 0x34488a, 0x1e2a50, .62); A.shape(np.array([(-.02, -.12), (-.09, -.26), (0, -.17), (.09, -.26), (.02, -.12)])*.9+[0, .35], 0x2a3a6a, 1.2); return A
@art('butterfly', 6)
def _(A_, i):
    A = A_(.5, .44, 90, below=0); c, d = ((0xffd23a, 0xff9a2a), (0x4ac0f0, 0x2a5ac0), (0xffffff, 0xffb0d0))[i//2]; k = (1.0, .42)[i % 2]
    for sg in (-1, 1): A.shape(np.array([(0, .02), (sg*.17*k, .16), (sg*.20*k, .06), (sg*.03, -.01)])+[0, .22], c, 1.5); A.shape(np.array([(0, 0), (sg*.13*k, -.02), (sg*.11*k, -.14), (sg*.02, -.05)])+[0, .22], d, 1.5)
    A.pen(np.array([(0, .16), (0, .30)]), 2.2, INK); return A
@art('petal', 6)
def _(A_, i): A = A_(.3, .3, 90, below=0); c = (0xffc0d8, 0xff9ac0, 0x8ac850, 0xe88a2a, 0xffd23a, 0xfffaf0)[i]; A.blade(-.10, .12, 30, .22, .13, c, .5, 1.5, lc=tuple(hx(c)*.5)); return A
def go(name, n):
    f, cnt = D[name]
    for i in range(cnt):
        nm = name+(f'#{i}' if cnt > 1 else ''); A = f(lambda w, h, ppm=40, **o: Art(nm, w, h, ppm, **o), i); im = A.save()
        if getattr(A, 'lit', None): L = np.zeros(im.shape[:2]+(4,), np.uint8); [cv2.fillPoly(L, [np.round(A.px(Q)/2).astype(np.int32)], (170, 0, 0, 255)) for Q in A.lit]; cv2.imwrite(f"{O}/{nm.replace('#', '~')}_id.png", L)
        n.append(im)
if __name__ == '__main__':
    S = []
    for k in sys.argv[1:] or list(D): go(k, S)
    S.sort(key=lambda t: -t.shape[0]); W = 1900; T = np.full((6000, W, 3), 0, np.uint8); T[:] = (200, 226, 240); x = y = rh = 0
    for t in S:
        t = t if t.shape[1] <= W else t[:, :W]
        if x+t.shape[1] > W: x = 0; y += rh+6; rh = 0
        a = t[..., 3:]/255; T[y:y+t.shape[0], x:x+t.shape[1]] = (t[..., :3]*a+T[y:y+t.shape[0], x:x+t.shape[1]]*(1-a)).astype(np.uint8); x += t.shape[1]+6; rh = max(rh, t.shape[0])
    cv2.imwrite('/tmp/ink/plants.png', T[:y+rh, :, ::-1]); print(len(S))
