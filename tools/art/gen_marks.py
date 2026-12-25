"""The places of the island, one picture each: Kaohsiung and Pingtung first, then the rest of the way round."""
from spr import *
from gen_street import P, LIT, CL, human, stain
import gen_street as gs
import gen_nature as gn
def TX(s, c, size, m, rot=(math.pi/2, 0, 0), **k): return text('t', s, c, size, m, rot=rot, extrude=k.pop('extrude', .01), **k)
def tile(c=0xe08a1e): return mat(f'tile{c:06x}', c, rough=.4, coat=.4, stripes=dict(axis=0, per=.32, d=1.0), noise=(.08, 1))
def swallow(W, D, zr, drop, c=0xe08a1e, y=0, lift=.10, ridge=0x2a7a5a, orn=True, x=0, k=1.0):
    """a Hokkien roof: the ridge sweeps up at both ends into swallow tails, glazed tiles down each side"""
    n, m = 24, 8; V = []; L = lift*W
    for i in range(n+1):
        u = -1+2*i/n
        for j in range(-m, m+1): v = abs(j)/m; V.append((x+u*W/2*(1+.05*v), y+(j/m)*D/2, zr-drop*v**.75+L*abs(u)**3*(.55+.45*(1-v))))
    F = [(i*(2*m+1)+j, (i+1)*(2*m+1)+j, (i+1)*(2*m+1)+j+1, i*(2*m+1)+j+1) for i in range(n) for j in range(2*m)]; o = mesh_obj('roof', V, F, tile(c), smooth=True); mod(o, 'SOLIDIFY', thickness=.10*k, offset=-1)
    r = [(x+u*W/2*1.10, y, zr+.16*k+L*1.25*abs(u)**3.2+(.10*W*max(0, abs(u)-.92)/.08*.5)) for u in [-1+2*i/28 for i in range(29)]]; tube('rg', r, .17*k, P(0xd8482a, .5), seg=8, taper=[.35+.65*min(1, (1-abs(-1+2*i/28))*9) for i in range(29)]); tube('rg2', [(a, b-.10*k, c0+.02) for a, b, c0 in r[2:-2]], .07*k, P(ridge, .4), seg=6)
    e = [(x+u*W/2*1.05, y-D/2, zr-drop+L*abs(u)**3*.55+.02) for u in [-1+2*i/28 for i in range(29)]]; tube('ev', e, .07*k, P(0x2a6a4a, .5), seg=6)
    if orn:
        q = random.Random(int(W*10)); g = [0x2a9a5a, 0xe8b02a, 0xd8382a, 0x2a7ac8, 0xf2e8d0]
        for s in (-1, 1): pts = [(x+s*(W*.10+W*.24*t), y-.05, zr+.42*k+L*.9*(.2+.48*t)**3+math.sin(t*9)*.20*k) for t in [i/12 for i in range(13)]]; tube('dr', pts, .13*k, P(0x2a9a5a, .4, coat=.4), seg=8, taper=[.6+.5*math.sin(t*3.1) for t in [i/12 for i in range(13)]]); [sphere('df', (px, y-.05, pz+.13*k), .07*k, P(q.choice(g), .5), seg=6, rings=5) for px, _, pz in pts[::2]]
        sphere('pl', (x, y, zr+.62*k), .20*k, P(0xffc83a, .3, coat=1), seg=14, rings=10); lathe('fl', [(.26*k, 0), (.30*k, .1*k), (.12*k, .3*k)], P(0xe8482a, .5), seg=12, c=(x, y, zr+.2*k))
def lantern(x, y, z, r=.26): lathe('ln', [(0, 0), (r*.5, .02), (r, r*.55), (r*1.05, r*.9), (r, r*1.25), (r*.5, r*1.75), (0, r*1.8)], LIT(0xe8281e, .7, 1), seg=18, c=(x, y, z)); lathe('lc', [(r*.45, 0), (r*.45, .06)], P(0xffc83a), seg=12, c=(x, y, z+r*1.78)); tube('tl', [(x, y, z), (x, y, z-r*.9)], .03, P(0xffc83a), seg=5)
def temple(name='', W=14, D=9, H=5.0, tiers=2, c=0xe08a1e, wall=0xb84a34, wings=True, lan=6):
    red = P(0xb8281e, .5); gold = P(0xe8b03a, .35, metal=.5); st = P(0xb8b0a4, .8, noise=(.1, 2)); box('base', (0, 0, .45), (W+1.2, D, .9), st); [box('stp', (0, -D/2-.3-.35*k, .75-.22*k), (W*.36, .4, .22), st) for k in range(4)]
    n = 6; box('wl', (0, .8, .9+H/2), (W*.96, D*.5, H), mat(f'tw{wall:06x}', wall, rough=.7, brick=dict(c2=shade(wall, .86), m=0x8a5a48, w=.4, h=.14, ms=.012)))
    for i in range(n): x = -W/2+.5+(W-1)*i/(n-1); lathe('col', [(.30, 0), (.30, .2), (.22, .3), (.22, H-.4), (.30, H-.2), (.30, H)], red if i % 2 == 0 else P(0x9aa29a, .7, noise=(.2, 5), bump=(1, 12, .06)), seg=16, c=(x, -D*.34, .9))
    for i in range(3): x = (i-1)*W*.26; box('dr', (x, -D*.03+.02, .9+H*.36), (W*.15, .14, H*.72), P(0x7a1a14, .5)); [box('dg', (x+s*W*.036, -D*.03-.06, .9+H*.36), (W*.062, .04, H*.60), P((0x2a6a9a, 0x2a8a5a)[s > 0], .5)) for s in (-1, 1)]; [sphere('face', (x+s*W*.036, -D*.03-.09, .9+H*.54), (W*.014, .02, W*.017), P(0xf0c8a0), seg=10, rings=8) for s in (-1, 1)]
    box('bm', (0, -D*.34, .9+H-.35), (W, .30, .5), P(0x2a5a8a, .5)); [box('bd', (-W/2+.8+k*(W-1.6)/11, -D*.34-.17, .9+H-.35), (W*.05, .03, .34), gold if k % 2 else P(0xd8382a)) for k in range(12)]
    z = .9+H; swallow(W*1.14, D*1.15, z+1.9, 1.9, c)
    for t in range(1, tiers): z2 = z+1.5+(t-1)*2.6; w2 = W*(.60-.12*(t-1)); box('u', (0, 0, z2+.7), (w2, D*.4, 1.6), red); [box('uw', (-w2/2+.6+k*(w2-1.2)/5, -D*.2-.02, z2+.8), (w2*.10, .05, .9), P(0xe8c86a, .5, emit=0xffc85a, estr=.3, idc=(0, 0, .7))) for k in range(6)]; swallow(w2*1.25, D*.75, z2+2.9, 1.4, c)
    if name: box('nb', (0, -D*.34-.30, .9+H+.35+(1.2 if tiers > 1 else 0)), (len(name)*1.05+.7, .16, 1.35), P(0x1c2a5a, .5), bevel=.04); TX(name, (0, -D*.34-.40, .9+H+.35+(1.2 if tiers > 1 else 0)), 1.0, LIT(0xffd04a, .4, .8))
    for i in range(lan): lantern(-W/2+1.0+(W-2)*i/max(1, lan-1), -D*.42, .9+H-1.3)
    if wings:
        for s in (-1, 1): box('wg', (s*W*.66, .6, 2.2), (W*.30, D*.45, 4.2), mat(f'tw{wall:06x}', wall)); lathe('wn', [(.0, 0), (W*.055, 0)], P(0x2a8a6a), seg=8, axis='Y', c=(s*W*.66, .6-D*.225-.02, 2.6)); swallow(W*.36, D*.6, 5.5, 1.2, c, x=s*W*.66, orn=False)
    for s in (-1, 1): lathe('li', [(0, 0), (.42, 0), (.40, .5), (.30, .7), (.36, 1.1), (.30, 1.4), (0, 1.55)], P(0xa8a498, .9, noise=(.15, 6)), seg=14, c=(s*W*.24, -D/2-.4, .0))
def shade(c, k): return (int(min(255, (c >> 16 & 255)*k)) << 16) | (int(min(255, (c >> 8 & 255)*k)) << 8) | int(min(255, (c & 255)*k))
def paifang(name, W=16, H=9, c=0xe08a1e, bays=3, pil=0xb8281e, over=False):
    """a gate of roofs on tall posts"""
    xs = [-W/2, -W/2+W*.24, W/2-W*.24, W/2] if bays == 3 else [-W/2, W/2]; pm = P(pil, .5)
    for x in xs: box('p', (x, 0, H*.42), (.7, .7, H*.84), pm, bevel=.05); box('pb', (x, 0, .5), (1.1, 1.1, 1.0), P(0xb0aa9e, .8), bevel=.06)
    box('b1', (0, 0, H*.80), (W+.4, .5, .9), P(0x2a5a8a, .5)); box('b2', (0, 0, H*.62), (W+.2, .4, .5), P(0xc8a03a, .5)); [box('bd', (-W/2+.6+k*(W-1.2)/16, -.27, H*.80), (W/16*.6, .04, .6), P(((0xe8b03a, 0xd8382a, 0x2a9a5a)[k % 3]), .5)) for k in range(17)]
    if bays == 3: [swallow(W*.32, 2.6, H*.80+1.8, 1.0, c, x=s*W*.38, orn=False, k=.8) for s in (-1, 1)]
    w = W*.58 if bays == 3 else W*1.02; box('up', (0, 0, H*.80+1.3), (w*.8, .6, 1.9), P(0xb8281e, .5)); swallow(w*1.05, 3.2, H*.80+3.9, 1.5, c); box('nb', (0, -.40, H*.80+1.3), (len(name)*1.25+.5, .14, 1.55), P(0x1c2a5a, .5), bevel=.04); TX(name, (0, -.50, H*.80+1.3), 1.2, LIT(0xffd04a, .4, .8))
FARLIGHT = dict(light=dict(az=-42, el=46))
# ================================================================ 高雄
@sprite('sky85', 1.35, el=0, anchor=.5, wh=380, **FARLIGHT)
def sky85(i):
    """高雄 85 大樓: two legs, the bridge between them, the stepped tower and its spire"""
    g = mat('g85', 0x3a7a90, rough=.18, coat=1, noise=(.05, .05)); d = P(0x5a98ac, .3); r = P(0x7ab4c4, .3)
    def blk(x, z0, z1, w, dd):
        box('b', (x, 0, (z0+z1)/2), (w, dd, z1-z0), g); [box('f', (x, -dd/2-.3, z), (w+.6, .8, 1.1), d) for z in np.arange(z0+5, z1, 7.5)]; [box('v', (x-w/2+w*k/6, -dd/2-.5, (z0+z1)/2), (1.2, 1.2, z1-z0), r) for k in range(7)]
    for s in (-1, 1): blk(s*36, 0, 148, 36, 44); box('c', (s*36, 0, 151), (40, 48, 5), r)
    blk(0, 120, 300, 46, 46); box('ar', (0, 0, 126), (40, 40, 12), r); [box('st', (0, 0, z), (w, w, 5), r) for z, w in ((205, 52), (262, 50), (302, 48))]; blk(0, 300, 322, 32, 32); lathe('tp', [(15, 0), (12, 8), (5, 18), (1.2, 26), (.6, 56), (0, 58)], P(0xc8dce4, .3, metal=.5), seg=8, c=(0, 0, 322)); box('sg', (0, -24, 250), (14, 1, 9), LIT(0xffe08a, .4, .9))
    [sphere('w', (q.uniform(-20, 20), -23.6, q.uniform(125, 298)), .0001, g) for q in ()]; 
@sprite('kpmc', 5.5, el=2, anchor=0, **FARLIGHT)
def kpmc(i):
    """高雄流行音樂中心: the hexagon towers, the waves and the whales along the water"""
    m = mat('hx', 0xe8ecf0, rough=.35, coat=.4); d = mat('hxd', 0x3a4a62, rough=.2, coat=1, idc=(0, 0, .5))
    for x, w, h, t in ((10, 22, 62, .06), (38, 17, 44, -.05)):
        b = box('t', (x, 6, h/2), (w, 14, h), d, rot=(0, t, 0))
        for r in range(int(h/3.6)):
            for c in range(int(w/3.6)): cx = x-w/2+1.9+c*3.6+(1.8 if r & 1 else 0); cz = 2+r*3.2; 
            for c in range(int(w/3.6)):
                cx = x-w/2+1.9+c*3.6+(1.8 if r & 1 else 0)-t*(0)+math.tan(t)*(2+r*3.2-h/2); cz = 2+r*3.2; tube('h', [(cx+math.cos(a)*1.9, -1.2, cz+math.sin(a)*1.9) for a in [math.pi/6+k*math.pi/3 for k in range(6)]], .30, m, closed=True, seg=5)
    for k in range(5): x = 56+k*11; lathe('sp', [(0, 6.5-k*.4), (2.2, 4.6), (4.6, 1.6), (5.2, 0)], mat('whale', 0xf2f4f6, rough=.3, coat=.6), seg=6, c=(x, 2+(k % 2)*3, 0)); [tube('hl', [(x+math.cos(a)*5.2, 2+(k % 2)*3+math.sin(a)*5.2, .1), (x, 2+(k % 2)*3, 6.5-k*.4)], .22, d, seg=5) for a in [j*math.pi/3 for j in range(6)]]
    V = []; n = 40
    for a in range(n+1): x = 46+66*a/n; V += [(x, 12, 5+3.6*math.sin(a*.42)+1.5), (x, -2, 3.4+3.2*math.sin(a*.42+.6)), (x, -2, 0)]
    mesh_obj('wv', V, [(3*a, 3*a+1, 3*a+4, 3*a+3) for a in range(n)]+[(3*a+1, 3*a+2, 3*a+5, 3*a+4) for a in range(n)], m, smooth=True); box('qy', (56, -3, .6), (116, 6, 1.2), P(0xc8c0b0, .8)); [box('gw', (50+k*6, -2.2, 1.9), (4.4, .3, 1.5), d) for k in range(10)]
@sprite('harborbridge', 7, el=2, anchor=0, **FARLIGHT)
def harborbridge(i):
    """大港橋: the white swing bridge on its leaning mast"""
    w = P(0xf4f6f8, .3, coat=.6); n = 40; deck = [(x, 0, 6+3.2*math.sin(math.pi*x/62)) for x in [62*k/n for k in range(n+1)]]; tube('d', deck, .7, w, seg=8); tube('r', [(x, -1.6, z+1.4) for x, _, z in deck], .10, w, seg=5); [tube('b', [(x, -1.6, z+.2), (x, -1.6, z+1.4)], .06, w, seg=4) for x, _, z in deck[::1]]; tube('m', [(22, 0, 4), (28, 0, 20), (37, 0, 36)], 1.0, w, seg=10, taper=[1.2, .9, .35])
    for k in range(1, n, 2):
        if abs(k-n*.40) > 3: x, _, z = deck[k]; t = min(1, abs(k-n*.40)/n*1.55); tube('c', [(x, 0, z+.6), (24+13*(.35+.6*t), 0, 6+30*(.35+.62*t))], .07, P(0xd8e0e8, .3), seg=4)
    [box('p', (x, 0, 2.6), (2.6, 3, 5.4), P(0xc8ccd0, .7), bevel=.4) for x in (1.5, 24, 60.5)]
def warehouse(W, H, seed, art):
    q = random.Random(seed); wl = mat(f'wh{seed}', (0xb8b0a2, 0xb0644a)[seed % 2], rough=.9, noise=(.16, .5), bump=(.3, 5, .03)) if seed % 2 == 0 else mat(f'wh{seed}', 0xb0644a, rough=.9, brick=dict(c2=0x9a5038, m=0x8a7a6a, w=.4, h=.12, ms=.012), noise=(.12, .6)); box('w', (0, 5, H*.40), (W, 10, H*.8), wl); mesh_obj('g', [(-W/2, 0, H*.8), (W/2, 0, H*.8), (0, 0, H), (-W/2, 10, H*.8), (W/2, 10, H*.8), (0, 10, H)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], wl); [mesh_obj('rf', [(s*W*.53, -.4, H*.77), (0, -.4, H+.1), (0, 10.4, H+.1), (s*W*.53, 10.4, H*.77)], [(0, 1, 2, 3)], mat('rfw', 0x6a7078, rough=.6, stripes=dict(axis=1, per=.4, d=.8))) for s in (-1, 1)]
    if art == 0:   # a giant face in blocks of colour
        cols = [0xf2c21a, 0xe8482a, 0x2a9ad8, 0x2ab08a, 0xe85a9a, 0xf2f2ee, 0x6a4ac0]
        for k in range(26): box('c', (q.uniform(-W*.46, W*.46), -.03-.004*k, q.uniform(.6, H*.72)), (q.uniform(1, 4), .03, q.uniform(.8, 2.6)), P(q.choice(cols), .8))
        lathe('fc', [(0, .02), (2.3, .02)], P(0xffd84a, .7), seg=40, axis='Y', c=(-W*.18, -.20, H*.42)); [lathe('ey', [(0, .02), (.36, .02)], P(0x1a1a1e), seg=20, axis='Y', c=(-W*.18+s*.8, -.24, H*.42+.6)) for s in (-1, 1)]; tube('sm', [(-W*.18+1.2*math.cos(a), -.26, H*.42-.2+1.1*math.sin(a)) for a in [math.pi*(1.1+.08*k) for k in range(11)]], .16, P(0x1a1a1e), seg=6)
    else:           # a whale swimming across the wall
        box('s', (0, -.02, H*.38), (W*.94, .03, H*.68), P(0x2a7ab8, .8)); pts = [(-W*.36+W*.66*t, -.1, H*.40+math.sin(t*3.1)*1.0) for t in [k/14 for k in range(15)]]; o = tube('wh', pts, 1.25, P(0x1a3a6a, .8), seg=14, taper=[.5, .9, 1.15, 1.25, 1.25, 1.2, 1.1, .98, .84, .7, .55, .42, .3, .2, .12]); o.scale = (1, .05, 1); tube('bl', [(x, -.2, z-.65) for x, _, z in pts[1:9]], .38, P(0xe8f0f6, .8), seg=8).scale = (1, .2, 1); [mesh_obj('tf', [(W*.30, -.2, H*.40), (W*.41, -.2, H*.40+s*1.5), (W*.35, -.2, H*.40+.1)], [(0, 1, 2)], P(0x1a3a6a, .8)) for s in (-1, 1)]; [sphere('bb', (q.uniform(-W*.44, W*.44), -.1, q.uniform(.8, H*.70)), (.2, .02, .2), P(0xbfe4f8), seg=10, rings=6) for _ in range(22)]
    box('dr', (W*.36, -.12, 1.7), (3.0, .1, 3.4), P(0x3a4a5a, .5)); box('nm', (-W*.38, -.16, H*.72), (3.6, .12, .9), P(0x16161c, .5)); TX('駁二', (-W*.38-.55, -.24, H*.72), .66, P(0xffffff)); TX('P2', (-W*.38+1.05, -.24, H*.72), .6, P(0xf2c21a))
@sprite('pier2', 13, n=2, el=1.5)
def pier2(i): warehouse(24, 9, i, i)
@sprite('pier2giant', 26, n=2, el=3)
def pier2giant(i):
    """the two big harbour workers of 駁二"""
    sk = P(0xf0c090, .6); b = P((0x2a68b8, 0xe85a8a)[i], .6); h = P((0xf2c21a, 0xe8c88a)[i], .6)
    for s in (-1, 1): box('l', (s*.42, 0, .95), (.66, .7, 1.9), P((0x24407a, 0x5a3a7a)[i], .6), bevel=.12, seg=3); box('f', (s*.42, -.15, .16), (.72, 1.1, .32), P(0x2a2420), bevel=.1, seg=3); tube('a', [(s*.95, 0, 3.5), (s*1.35, -.05, 2.75), (s*1.30, -.2, 1.95)], .26, b if i else sk, seg=12); sphere('hd', (s*1.30, -.24, 1.75), .28, sk)
    box('t', (0, 0, 2.8), (1.7, 1.0, 2.0), b, bevel=.3, seg=4); sphere('hd', (0, 0, 4.7), (.95, .88, .98), sk); [sphere('e', (s*.32, -.82, 4.75), (.09, .05, .15), P(0x1a1410), seg=10, rings=8) for s in (-1, 1)]; tube('m', [(-.26, -.86, 4.36), (0, -.90, 4.28), (.26, -.86, 4.36)], .045, P(0x8a2a1a), seg=6); [sphere('ck', (s*.55, -.70, 4.45), (.16, .06, .11), P(0xe8806a), seg=10, rings=6) for s in (-1, 1)]
    if i == 0: lathe('ht', [(1.02, 0), (1.04, .12), (.92, .5), (.5, .86), (0, .95)], h, seg=28, c=(0, 0, 5.0)); lathe('br', [(1.25, 0), (1.02, .06)], h, seg=28, c=(0, -.1, 5.0))
    else: lathe('ht', [(1.75, -.15), (1.0, .22), (.86, .55), (.4, .82), (0, .86)], h, seg=32, c=(0, 0, 5.1)); lathe('sc', [(.98, -.35), (1.02, .0), (.95, .2)], P(0x3ab0a0), seg=28, c=(0, .05, 4.6))
@sprite('dome', 14, el=3)
def dome(i):
    """美麗島站: the glass shells over the way down"""
    g = mat('dg', 0x8ac8e0, rough=.05, coat=1, alpha=.62, idc=(0, 0, .5)); w = P(0xf4f6f8, .3); n = 15
    for k in range(n):
        a0, a1 = math.pi*k/n, math.pi*(k+1)/n; q = lambda a, r, y, s=0: (math.cos(a)*r, y, math.sin(a)*r*.86+s); mesh_obj('g', [q(a0, 10.5, -3, .4), q(a1, 10.5, -3, .4), q(a1, 9, 5), q(a0, 9, 5)], [(0, 1, 2, 3)], g); mesh_obj('g', [q(a0, 10.5, -3, .4), q(a1, 10.5, -3, .4), (0, -3.2, .4)], [(0, 1, 2)], g); tube('r', [(0, -3.25, .4), q(a0, 10.6, -3.1, .4), q(a0, 9, 5)], .14, w, seg=6)
    tube('o', [(math.cos(a)*10.7, -3.15, math.sin(a)*10.7*.86+.4) for a in [math.pi*k/40 for k in range(41)]], .26, w, seg=8); box('b', (0, 0, .3), (22.5, 10, .6), P(0xc8c0b4, .8)); box('n', (0, -4.9, 1.9), (8.6, .3, 1.9), P(0x1a2a5a, .4), bevel=.08); TX('美麗島站', (0, -5.1, 1.9), 1.5, LIT(0xffffff, .5, .9)); [human(random.Random(k), -8+k*2.3, -4.4, 3.1 if k % 2 else 0, 'walk', k) for k in (0, 1, 6, 7)]
def car_tram(L, H, base, band, name, front=False): pass
@sprite('t_tram', 16, el=0, wall=1, flat=1)
def t_tram(i):
    """the light rail from the side: 34 m, five sections, white and green with big windows"""
    L = 34; box('b', (0, .2, 1.9), (L, .4, 3.0), P(0xf2f4f4, .3, coat=.6), bevel=.18, seg=3); box('g', (0, -.02, .95), (L-.3, .05, .7), P(0x2aa86a, .3, coat=.6)); [box('w', (-L/2+1.9+k*3.35, -.02, 2.35), (2.6, .06, 1.25), mat('trw', 0x1c2c3c, rough=.05, coat=1, idc=(0, 0, .6)), bevel=.08) for k in range(10)]; [box('d', (x, -.04, 1.9), (1.3, .05, 2.5), mat('trd', 0x3a4c5c, rough=.05, coat=1, idc=(0, 0, .5)), bevel=.05) for x in (-10, -3.4, 3.4, 10)]; [box('j', (x, -.05, 1.9), (.4, .08, 2.9), P(0x2a2c32, .8)) for x in (-6.8, 0, 6.8)]; [box('bg', (x, 0, .28), (2.6, .2, .5), P(0x2a2c32, .8), bevel=.05) for x in (-13, -5, 5, 13)]; TX('高雄輕軌', (-13.6, -.06, .95), .55, P(0xffffff))
@sprite('lrtstop', 17, el=2)
def lrtstop(i):
    box('p', (0, 0, .3), (26, 3.4, .6), P(0xc8c0b2, .8, noise=(.06, 1))); box('ye', (0, -1.6, .61), (26, .3, .03), P(0xf2c21a)); w = P(0xf4f6f8, .3); [tube('c', [(x, .6, .6), (x+.7, .4, 3.4), (x+1.2, -.6, 4.2)], .11, w, seg=8) for x in (-11, -5.5, 0, 5.5, 10.5)]; V = []; n = 24
    for k in range(n+1): x = -13+26*k/n; V += [(x, 1.6, 4.3+.55*math.sin(k*.5)), (x, -1.9, 4.7+.55*math.sin(k*.5+.5))]
    r = mesh_obj('r', V, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(n)], w, smooth=True); mod(r, 'SOLIDIFY', thickness=.16); box('nb', (0, -.3, 3.0), (5.6, .14, .95), P(0x1a7a5a, .4)); TX('哈瑪星 C14', (0, -.40, 3.0), .70, LIT(0xffffff, .5, .9)); [box('bn', (x, .3, .95), (2.4, .5, .1), P(0xb07a44, .6)) for x in (-8, 8)]; [human(random.Random(k+9), -9+k*2.7, -.6, 3.1 if k % 3 else 1.2, 'stand') for k in (0, 1, 3, 5, 6)]
@sprite('crane', 5.2, n=3, el=0, wh=78, **FARLIGHT)
def crane(i):
    """a gantry crane on the container quay"""
    c = P((0xd8302a, 0x2a68b0, 0xe8e8e4)[i], .5); w = P(0xf0f0ec, .5); T = lambda a, b, r=.55, m=c: tube('t', [a, b], r, m, seg=6)
    for y in (-5, 5): [T((x, y, 0), (x, y, 42), 1.0) for x in (6, 26)]; T((6, y, 16), (26, y, 16), .8); T((6, y, 42), (26, y, 42), .9); T((6, y, 16), (26, y, 42), .5); T((6, y, 42), (16, y, 70), .7); T((26, y, 42), (16, y, 70), .7)
    [T((x, -5, z), (x, 5, z), .6) for x in (6, 26) for z in (16, 42)]
    for y in (-1.6, 1.6): T((-44, y, 45), (40, y, 45), .7, w); T((-44, y, 48), (40, y, 48), .4, w); [T((-44+k*4, y, 45 if k % 2 else 48), (-40+k*4, y, 48 if k % 2 else 45), .25, w) for k in range(21)]
    [T((16, 0, 70), (x, 0, 48), .28, P(0x3a3a42)) for x in (-40, -22, 38)]; box('cb', (-12, 0, 42.6), (4, 3, 3), P(0xf2c21a, .5), bevel=.3); box('mh', (31, 0, 50.5), (13, 6, 5), w, bevel=.3); [T((-20, y, 44), (-20, y, 24), .14, P(0x2a2a30)) for y in (-1, 1)]; box('sp', (-20, 0, 23), (12, 2.4, 1.2), P(0xf2c21a)); box('ct', (-20, 0, 20.4), (12, 2.5, 2.7), P((0x2a8a5a, 0xe8842a, 0xc8382a)[i], .6)); TX('KHH', (31, -3.2, 50.6), 3.4, P(0x1a3a6a))
@sprite('t_ship', 4.6, n=3, el=0, wall=1, flat=1)
def t_ship(i):
    """a box ship's whole side, 130 x 34 m"""
    hc = (0x1a3a5a, 0x1e5a42, 0x5a1e22)[i]; V = [(-64, 0, 9), (62, 0, 9), (65, 0, 15), (65, 0, 12), (58, 0, 0), (-62, 0, 0)]; mesh_obj('h', [(-64, 0, 0), (56, 0, 0), (65, 0, 14), (-64, 0, 11)], [(0, 1, 2, 3)], P(hc, .6, noise=(.12, .08))); mesh_obj('wl', [(-64, -.1, 0), (56, -.1, 0), (57.6, -.1, 2.6), (-64, -.1, 2.6)], [(0, 1, 2, 3)], P(0xb8342a, .7, noise=(.15, .1))); q = random.Random(i); cols = [0xc8382a, 0x2a6ab8, 0xe8842a, 0x2a8a5a, 0xd8d8d2, 0x6a3a8a, 0x1a9aa8, 0xe8c02a]
    for x in range(-50, 52, 7):
        if 26 < x < 40: continue
        for z in range(q.randint(3, 6)): box('c', (x, .5, 13+z*2.7), (6.4, 1, 2.5), mat(f'cn{cols[(x+z*3+i) % 8]:06x}', cols[(x+z*3+i) % 8], rough=.6, stripes=dict(axis=0, per=.8, d=.8)))
    box('br', (33, .3, 23), (11, 1, 24), P(0xf4f4f0, .5)); [box('w', (29.2+k*1.5, -.3, z), (.9, .1, 1.0), mat('shw', 0x2a4a6a, rough=.1, idc=(0, 0, .8))) for k in range(6) for z in (15, 18, 21, 24, 27, 31)]; box('bw', (33, -.3, 33.4), (14, 1.4, 2.4), P(0xf4f4f0, .5)); box('fn', (43, .3, 26), (6, 1, 13), P(hc, .5)); box('fb', (43, -.3, 28), (6.1, .2, 3), P(0xf2c21a)); TX(('FORMOSA', 'TAKAO', 'KEELUNG')[i], (-22, -.3, 6.8), 5, P(0xf4f4f0))
@sprite('t_boxes', 11, n=4, el=0, wall=1, flat=1)
def t_boxes(i):
    """containers in stacks: 24.4 x 10.4 m"""
    q = random.Random(i+3); cols = [0xc8382a, 0x2a62b0, 0xe8782a, 0x2a8a5a, 0xc8ccd0, 0x5a3a8a, 0x1a8a98, 0xe0b82a, 0x7a3a2a]
    for a in range(4):
        for z in range(4):
            if z == 3 and q.random() < .4: continue
            c = q.choice(cols); x = -9.15+a*6.1; box('c', (x, .3, 1.3+z*2.6), (6.0, .6, 2.55), mat(f'cb{c:06x}', c, rough=.55, stripes=dict(axis=0, per=.28, d=1.0), noise=(.10, .5))); [box('e', (x+d, -.02, 1.3+z*2.6), (.14, .08, 2.55), P(shade(c, .75), .6)) for d in (-2.93, 2.93)]; [box('e', (x, -.02, 1.3+z*2.6+d), (6.0, .08, .14), P(shade(c, .75), .6)) for d in (-1.21, 1.21)]
            if q.random() < .6: TX(q.choice(('EVER', 'KHH', '寶島', 'YM', 'TAKAO', '海運')), (x+.2, -.05, 1.4+z*2.6), 1.25, P(0xf4f4f0, .6))
@sprite('pagodas', 9, el=2, anchor=1)
def pagodas(i):
    """龍虎塔: two seven-storey towers on the lotus pond, a dragon and a tiger to walk in through"""
    for x in (-10, 10):
        for k in range(7): z = 4+k*4.0; r = 4.3-k*.36; lathe('b', [(r*.80, 0), (r*.80, 2.9)], P(0xf2d8a0, .6), seg=8, c=(x, 0, z)); lathe('r', [(r*1.28, 2.75), (r*1.02, 3.35), (r*.72, 4.1)], tile(0xe8882a), seg=8, c=(x, 0, z)); lathe('rl', [(r*1.05, .0), (r*1.05, .8)], P(0xd8382a, .6), seg=8, c=(x, 0, z)); [lathe('w', [(0, 0), (.62, 0)], P(0x7a2a1a), seg=12, axis='Y', c=(x+math.sin(a)*r*.78, -math.cos(a)*r*.80, z+1.7)) for a in (-.79, 0, .79)]
        lathe('f', [(.5, 0), (.25, .7), (.45, 1.3), (0, 3.4)], P(0xe8b03a, .3, metal=.6), seg=10, c=(x, 0, 32.4)); lathe('bs', [(5.6, 0), (5.6, 1.2), (4.8, 1.2), (4.8, 4.0)], P(0xe8e0d0, .8), seg=8, c=(x, 0, 0))
    g = P(0x2a9a4a, .4, coat=.4); y = P(0xf2a02a, .4, coat=.4); tube('dg', [(-19, -5, 2.4), (-16, -5.5, 3.4), (-12.5, -6, 2.6), (-8, -6.2, 3.2), (-4, -6.4, 2.6)], 1.25, g, seg=14, taper=[.3, .8, 1, 1, 1.2]); sphere('dh', (-3.0, -7.2, 3.0), (2.0, 1.7, 1.9), g); sphere('dm', (-2.4, -8.6, 2.2), (1.1, .5, .9), P(0x8a1a1a)); [sphere('ey', (-2.6+s*.8, -8.6, 4.0), .36, P(0xffffff), seg=10, rings=8) for s in (-1, 1)]; [tube('hn', [(-3+s*.9, -6.8, 4.6), (-3+s*1.6, -6.3, 6.2)], .22, P(0xe8b03a), seg=6) for s in (-1, 1)]; [sphere('sp', (-17+k*1.6, -5.4, 4.2+.3*math.sin(k)), .34, P(0xe8482a), seg=8, rings=6) for k in range(9)]
    tube('tg', [(18.6, -5, 2.0), (15, -5.4, 2.7), (11, -5.8, 2.7), (7, -6.1, 2.6)], 1.35, y, seg=14, taper=[.4, .95, 1.05, 1.1]); sphere('th', (5.2, -6.9, 3.1), (1.9, 1.6, 1.7), y); sphere('tm', (4.7, -8.3, 2.4), (1.0, .4, .7), P(0x8a1a1a)); [sphere('ey', (4.8+s*.75, -8.3, 3.9), .32, P(0xffffff), seg=10, rings=8) for s in (-1, 1)]; [lathe('st', [(1.38+.0, -.12), (1.46, 0), (1.38, .12)], P(0x2a1a14), seg=20, axis='X', c=(8+k*1.5, -5.95+k*.08, 2.65)) for k in range(6)]; [sphere('er', (5.2+s*1.2, -6.4, 4.7), .5, y, seg=10, rings=8) for s in (-1, 1)]
    n = 9; pts = [(-20+40*k/n, -9.5-(1.2 if k % 2 else 0), 1.2) for k in range(n+1)]; tube('zb', pts, .30, P(0xe8e4d8, .7), seg=6); tube('zr', [(a, b, 2.1) for a, b, c in pts], .12, P(0xd8382a), seg=6); [tube('zp', [(a, b, 0), (a, b, 2.1)], .12, P(0xe8e4d8, .7), seg=6) for a, b, c in pts]
@sprite('weiwuying', 6, el=2, anchor=1, **FARLIGHT)
def weiwuying(i):
    """衛武營: one white wave of a roof"""
    w = mat('ww', 0xeef0f0, rough=.35, coat=.3); n = 60; V = []; f = lambda u, v: 11+4.2*math.sin(u*7.2+v*1.1)+2.6*math.sin(u*3.1+1.4)-v*2.0
    for a in range(n+1):
        for b in range(9): u, v = a/n, b/8; V.append((-40+80*u, 14-28*v, f(u, v)))
    r = mesh_obj('r', V, [(a*9+b, (a+1)*9+b, (a+1)*9+b+1, a*9+b+1) for a in range(n) for b in range(8)], w, smooth=True); mod(r, 'SOLIDIFY', thickness=1.6)
    d = mat('wwg', 0x2a3a4a, rough=.08, coat=1, idc=(0, 0, .6)); [box('g', (x, -4, 4), (12, 6, 9), d, bevel=.5) for x in (-28, -8, 13, 31)]; [lathe('c', [(4.2, 0), (2.4, 2.4), (2.2, 5.5), (4.6, 10)], w, seg=20, c=(x, -8, 0)) for x in (-18, 3, 22)]; box('b', (0, -6, .3), (84, 22, .6), P(0xc8c0b0, .8)); box('n', (-31, -14.6, 2.4), (13, .4, 2.6), P(0x1c2430, .4)); TX('衛武營', (-31, -14.9, 2.4), 2.2, LIT(0xffffff, .5, .9))
@sprite('tank', 9, n=2, el=3)
def tank(i):
    r = (9.5, 7.5)[i]; h = (11, 13.5)[i]; m = P((0xe4e8ec, 0xd8e4d8)[i], .45, noise=(.06, .3)); lathe('t', [(r, 0), (r, h), (r*.5, h+1.2), (0, h+1.5)], m, seg=48); [lathe('r', [(r+.02, -.10), (r+.18, 0), (r+.02, .10)], P(0xb8bec4, .5), seg=48, c=(0, 0, z)) for z in np.arange(2.2, h, 2.3)]; n = 26; tube('st', [(math.sin(a)*(r+.5), -math.cos(a)*(r+.5), h*k/n) for k, a in [(k, -1.3+2.4*k/n) for k in range(n+1)]], .12, P(0xf2c21a), seg=5); tube('rl', [(math.cos(a)*r, math.sin(a)*r, h+1.0) for a in [k*.13 for k in range(49)]], .05, P(0xf2c21a), seg=4); TX(('中油', '油')[i] if False else ('T-12', 'T-07')[i], (0, -r-.05, h*.62), 3.2, P(0x1a4aa0)); [tube('pp', [(x, -r-2, .8), (x+3, -r-2, .8)], .3, P(0xb8bec4, .4), seg=8) for x in (-r, r-3)]
@sprite('stack', 9, el=2)
def stack(i):
    s = P(0xb8bec4, .35, metal=.6); 
    for x, h, r in ((-3.4, 32, 1.4), (0, 26, 1.9), (3.6, 21, 1.2)): lathe('c', [(r, 0), (r, h), (r*.5, h+.8), (0, h+1)], s, seg=22, c=(x, 0, 0)); [lathe('p', [(r+.9, 0), (r+.9, .12), (r, .12)], P(0x8a9098, .5), seg=20, c=(x, 0, z)) for z in np.arange(5, h, 5.2)]; [tube('ra', [(x+math.cos(a)*(r+.9), math.sin(a)*(r+.9), z+.9) for a in [k*.35 for k in range(19)]], .05, P(0xf2c21a), seg=4) for z in np.arange(5, h, 5.2)]; tube('ld', [(x+r+.2, -.4, 0), (x+r+.2, -.4, h)], .08, P(0x8a9098), seg=4); sphere('l', (x, -r-.1, h-1), .16, LIT(0xff4030, 2, 1), seg=8, rings=6)
    [tube('pp', [(-6, -2.2, z), (6, -2.2, z)], .28, P(c, .4), seg=8) for z, c in ((2.2, 0xb8bec4), (3.0, 0xe8b03a), (3.8, 0xb8bec4))]; [box('fr', (x, -2.2, 2.2), (.3, .3, 4.4), P(0x8a9098)) for x in (-6, -2, 2, 6)]
@sprite('chimney', 5.5, el=0)
def chimney(i): [lathe('c', [(3.2-z*.022, 0), (3.2-(z+6.2)*.022, 6.2)], P((0xd8302a, 0xf4f4f0)[k % 2], .7, noise=(.08, .3)), seg=24, c=(0, 0, z)) for k, z in enumerate(np.arange(0, 62, 6.2))]; [sphere('l', (s*1.8, -1.2, 60), .4, LIT(0xff4030, 2, 1), seg=8, rings=6) for s in (-1, 1)]
@sprite('ferris', 5, el=1, anchor=0, **FARLIGHT)
def ferris(i):
    """the wheel on the hill at 義大"""
    w = P(0xf0f2f6, .4); R = 26; zc = 40
    for y in (-1.4, 1.4): [tube('o', [(math.cos(a)*r, y, zc+math.sin(a)*r) for a in [k*math.pi/32 for k in range(65)]], .28, w, seg=5) for r in (R, R-2.4)]; [tube('s', [(0, y, zc), (math.cos(a)*R, y, zc+math.sin(a)*R)], .12, w, seg=4) for a in [k*math.pi/14 for k in range(28)]]
    [box('g', (math.cos(a)*(R+1.4), 0, zc+math.sin(a)*(R+1.4)), (2.5, 2.6, 2.7), LIT((0xe8482a, 0xf2c21a, 0x2a9ad8, 0x2ab06a, 0xe85a9a, 0x8a5ad8)[k % 6], .25, .8), bevel=.5) for k, a in enumerate([k*math.pi/14 for k in range(28)])]; [tube('l', [(0, y, zc), (sx*13, y*3, 10)], .9, w, seg=8) for y in (-2, 2) for sx in (-1, 1)]; lathe('h', [(0, 1), (2.6, 1), (2.6, 0)], LIT(0xe8482a, .5, 1), seg=20, axis='Y', c=(0, -2, zc))
    box('b', (0, 2, 5), (48, 14, 10), P(0xf0e4cc, .7)); [box('w', (-21+k*4.2, -5.1, 5.4), (2.2, .3, 3.6), mat('few', 0x3a5a7a, rough=.1, idc=(0, 0, .8))) for k in range(11)]; [lathe('t', [(2.6, 0), (2.6, 13), (3.1, 13), (0, 18)], P((0xf0e4cc)), seg=12, c=(x, -2, 0)) for x in (-24, 24)]; [lathe('tr', [(3.2, 0), (0, 5.4)], P(0x2a5ab0, .4), seg=12, c=(x, -2, 13)) for x in (-24, 24)]
@sprite('cijinlight', 11, el=2, anchor=1)
def cijinlight(i):
    """旗後燈塔 on its green hill"""
    gn.mound(3, 26, 13, 12, 1, False, 5, 77); w = P(0xf6f6f2, .5); box('h', (0, -1, 13.4), (11, 5, 4), w); [box('wn', (-4.2+k*1.7, -3.55, 13.6), (.8, .1, 1.7), P(0x3a4a5a, .3)) for k in range(6)]; lathe('t', [(2.4, 0), (1.7, 11), (2.3, 11.2), (2.3, 11.6)], w, seg=8, c=(0, -1, 12)); lathe('g', [(1.3, 0), (1.3, 2.2)], LIT(0xfff0c0, .8, 1), seg=12, c=(0, -1, 23.6)); lathe('r', [(1.6, 0), (.8, 1.1), (.2, 1.7), (0, 3.2)], P(0x24242c, .4), seg=12, c=(0, -1, 25.8)); tube('rl', [(math.cos(a)*2.3, -1+math.sin(a)*2.3, 24.5) for a in [k*.4 for k in range(17)]], .07, P(0x24242c), seg=4)
@sprite('rainbowchurch', 20, el=2, anchor=0)
def rainbowchurch(i):
    """彩虹教堂: seven bright frames by the sea"""
    for k, c in enumerate((0xe8382a, 0xf2841a, 0xf2ca1a, 0x3ab04a, 0x2a9ad8, 0x3a5ad0, 0x8a4ac8)): x = k*1.85-5.5; h = 5.6+1.5*math.sin(k*1.25); m = P(c, .35, coat=.6); [box('p', (x+s*.72, .2*k, h/2+.5), (.24, .5, h), m) for s in (-1, 1)]; box('t', (x, .2*k, h+.5), (1.68, .5, .24), m)
    box('b', (0, .4, .25), (18, 5, .5), P(0xf4f2ec, .7)); box('w', (0, -2.2, .28), (18.4, .6, .2), P(0x7ad0e4, .1, coat=1)); [human(random.Random(k+3), -7.6+k*7, -1.4, 3.1, 'cheer', k) for k in (0, 2)]
@sprite('windmill', 8.5, n=3, el=0, wh=None)
def windmill(i):
    w = P(0xf4f6f8, .35, coat=.4); lathe('t', [(1.15, 0), (.65, 28)], w, seg=18); box('n', (0, .4, 28.4), (1.5, 3.4, 1.6), w, bevel=.4); lathe('h', [(0, 1.5), (.55, 1.0), (.8, 0)], w, seg=16, axis='Y', c=(0, -1.6, 28.4)); a0 = i*.70+.3
    for k in range(3): a = a0+k*2*math.pi/3; V = []; n = 14; d = Vector((math.cos(a), 0, math.sin(a))); p = Vector((-math.sin(a), 0, math.cos(a))); [V.extend([Vector((0, -2.2, 28.4))+d*(.6+13.5*t)-p*(.55*(1-t*.8)*(1 if t > .06 else .5)), Vector((0, -2.2, 28.4))+d*(.6+13.5*t)+p*(.35*(1-t*.7))]) for t in [j/(n-1) for j in range(n)]]; b = mesh_obj('b', V, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(n-1)], w, smooth=True); mod(b, 'SOLIDIFY', thickness=.14)
@sprite('ferry', 15, el=2)
def ferry(i):
    boat(24, 0xf4f4f0, 0x1a9a98, 2, '旗津渡輪'); 
def boat(L, c, c2, decks, name, z0=0, bow=1):
    H = 2.2; n = 24; V = []; w = lambda t: 2.6*min(1, (1-t)*4.5)**.6*(.92 if t < .05 else 1)
    for k in range(n+1): t = k/n; x = -L/2+L*t; sh = H+1.3*max(0, t-.6)**1.6*2.2; V += [(x*(.95), -w(t)*.70, z0), (x, -w(t), z0+sh), (x, w(t), z0+sh), (x*.95, w(t)*.70, z0)]
    mesh_obj('h', V, [(4*k+j, 4*k+j+4, 4*k+j+5, 4*k+j+1) for k in range(n) for j in range(3)]+[(0, 1, 2, 3)], P(c, .4, coat=.4), smooth=False); tube('st', [(V[4*k+1][0], V[4*k+1][1]-.03, V[4*k+1][2]-.35) for k in range(n+1)], .16, P(c2, .4), seg=6); tube('gw', [(V[4*k+1][0], V[4*k+1][1], V[4*k+1][2]) for k in range(n+1)], .10, P(0xe8e4d8), seg=6); tube('wf', [(V[4*k][0]*1.05, V[4*k][1]-.4, z0+.05) for k in range(n+1)], .22, mat('foam', 0xf4faff, rough=.8, emit=0xe0f0ff, estr=.25), seg=6)
    for d in range(decks): z = z0+H+.1+d*2.3; l = L*(.62-.12*d); x0 = -L*.10; box('d', (x0, 0, z+1.05), (l, 3.8-.3*d, 2.1), P(0xf6f6f2, .4, coat=.3), bevel=.1); [box('w', (x0-l/2+1.0+k*1.55, -1.92+.15*d, z+1.3), (1.15, .06, .85), mat('btw', 0x2a4a6a, rough=.08, coat=1, idc=(0, 0, .7)), bevel=.05) for k in range(int((l-1)/1.55))]; box('r', (x0, 0, z+2.2), (l+.7, 4.3-.3*d, .16), P(c2, .4))
    z = z0+H+.1+decks*2.3; box('br', (L*.10, 0, z+.8), (3.0, 2.6, 1.6), P(0xf6f6f2, .4), bevel=.12); box('bw', (L*.10+.2, -1.32, z+1.0), (2.2, .06, .7), P(0x1c2c3c, .1)); tube('m', [(-L*.06, 0, z), (-L*.06, 0, z+3.0)], .07, P(0xd8d8d2), seg=6); mesh_obj('fl', [(-L*.06, 0, z+2.9), (-L*.06-1.2, 0, z+2.75), (-L*.06-1.2, 0, z+2.05), (-L*.06, 0, z+2.2)], [(0, 1, 2, 3)], P(0xd8302a))
    if name: TX(name, (-L*.16, -2.66, z0+1.45), 1.05, P(c2 if c > 0xe00000 else 0xffffff, .5))
@sprite('fishboat', 18, n=4, el=2)
def fishboat(i):
    """a fishing boat with its row of squid lamps"""
    L = 13; c = (0x2a6ab8, 0xf2f2ee, 0x2a9a8a, 0xe8e4d8)[i]; boat(L, c, (0xd8302a, 0x1a58b8, 0xf2c21a, 0xd8302a)[i], 0, ('東港一號', '漁順發', '海發', '滿載號')[i]); box('cb', (-2.6, 0, 3.5), (3.2, 2.6, 2.4), P(0xf4f4f0, .4), bevel=.1); [box('w', (-3.6+k*1.0, -1.33, 3.9), (.7, .05, .7), P(0x1c2c3c, .1)) for k in range(3)]; [tube('m', [(x, 0, 2.2), (x, 0, 6.4)], .07, P(0xd8d8d2), seg=6) for x in (-1.0, 3.6)]; tube('ln', [(-1.0, 0, 6.2), (3.6, 0, 6.2)], .03, P(0x3a3a3a), seg=4); [sphere('l', (-.6+k*.6, 0, 5.98), .19, LIT(0xfffbe0, 1.6, 1), seg=10, rings=8) for k in range(7)]; [lathe('b', [(.2, 0), (.28, .3), (.2, .6)], P((0xf2842a, 0xe8482a)[k % 2]), seg=10, c=(1+k*.7, -1.3, 2.0)) for k in range(4)]; [mesh_obj('f', [(3.6, 0, 6.3-.0), (4.6, 0, 6.1), (4.6, 0, 5.6), (3.6, 0, 5.7)], [(0, 1, 2, 3)], P(0xe8382a))]
@sprite('sailboat', 16, n=4, el=1)
def sailboat(i):
    a, b = ((0xf6f6f2, 0xe8382a), (0xf6f6f2, 0x2a7ad0), (0xf2c21a, 0xf6f6f2), (0xe85a9a, 0xf6f6f2))[i]; V = [(-3, -.7, .9), (-2.9, 0, .1), (3.4, 0, 1.0), (1.0, -.8, .9), (1, .8, .9), (-3, .7, .9)]; mesh_obj('h', V, [(0, 1, 2, 3), (5, 4, 2, 1), (0, 3, 2, 4, 5), (0, 5, 1)], P(0xf6f6f2, .3, coat=1)); tube('m', [(.2, 0, .8), (.2, 0, 8.4)], .05, P(0xd8dce0), seg=6); n = 10
    for s, x1, z1, m in ((-1, -2.7, 1.5, a), (1, 3.0, 1.2, b)): V = [(.2+s*.06, 0, 8.2 if s < 0 else 7.0)]+[(.2+s*.06+(x1-.2)*t, -.35*math.sin(t*3.1), (1.5 if s < 0 else 1.2)) for t in [k/n for k in range(n+1)]]; mesh_obj('s', V, [(0, k+1, k+2) for k in range(n)], P(m, .7))
@sprite('t_portal', 16, el=0, wall=1, flat=1)
def t_portal(i):
    """過港隧道's mouth: 30 m wide, an opening 17.4 x 6.4"""
    c = mat('pcn', 0xbab2a4, rough=.95, noise=(.14, .4), bump=(.3, 6, .03)); [box('s', (s*11.85, .5, 5), (6.3, 1, 10), c) for s in (-1, 1)]; box('t', (0, .5, 8.2), (30, 1, 3.6), c); box('cp', (0, .2, 10.1), (30.4, 1.6, .5), P(0xd8d0c2, .8)); [box('l', (0, -.1, z), (30, .1, .1), P(0x8a8478)) for z in (7.0, 9.2)]; box('n', (0, -.2, 8.25), (13, .3, 1.9), P(0x1a3a7a, .4), bevel=.05); TX('過港隧道', (0, -.4, 8.25), 1.6, LIT(0xffffff, .5, .9)); [box('st', (s*9.0, -.05, 3), (.5, .1, 6), P(0xf2c21a if k else 0xf2c21a)) for s in (-1, 1) for k in (0,)]; [box('hz', (s*9.0, -.12, .5+k*1.0), (.52, .06, .5), P(0x16161a)) for s in (-1, 1) for k in range(6)]; [stain(s*(10+k*1.3), 9.6, .4, 4, .2) for s in (-1, 1) for k in range(4)]
@sprite('xinglight', 38, el=2)
def xinglight(i):
    tube('p', [(0, 0, 0), (0, 0, 3.5)], .05, P(0xf2f2ee), seg=8); [box('h', (0, 0, .5+k*.6), (.13, .13, .3), P(0x16161a)) for k in range(4)]; [box('x', (0, -.06, 3.2), (1.3, .03, .20), P(0xf6f6f2), rot=(0, s*.62, 0)) for s in (-1, 1)]; box('b', (0, -.05, 2.5), (.95, .10, .40), P(0x16161a), bevel=.04); [lathe('l', [(0, .05), (.15, .03), (.17, 0)], LIT(0xff2a1a, 1.4, 1), seg=16, axis='Y', c=(s*.28, -.11, 2.5)) for s in (-1, 1)]; TX('當心火車', (0, -.12, 1.9), .2, P(0x16161a)); box('sb', (0, -.05, 1.9), (.95, .05, .3), P(0xf2c21a))
# ================================================================ 屏東
@sprite('buddha', 5.2, el=1, anchor=1, **FARLIGHT)
def buddha(i):
    """佛光山: the great seated Buddha over its eight pagodas"""
    g = P(0xc8923a, .35, metal=.7, noise=(.08, .15)); box('b', (0, 6, 9), (46, 20, 18), P(0xd8c4a0, .8)); [box('w', (-20+k*5, -4.1, 9), (2.4, .3, 8), P(0x8a6a44)) for k in range(9)]; lathe('lo', [(11, 0), (13.5, 2.5), (12, 4)], g, seg=28, c=(0, 6, 18)); lathe('lg', [(13, 0), (13, 3), (9, 8), (0, 9)], g, seg=28, c=(0, 6, 21.5)).scale = (1, .8, 1); lathe('to', [(8, 0), (9, 8), (7.6, 14), (3.4, 17), (2.8, 19)], g, seg=28, c=(0, 6, 27)).scale = (1, .72, 1); sphere('hd', (0, 6, 50.5), (4.6, 4.6, 5.6), g); sphere('us', (0, 6.6, 56), (2.0, 2.0, 1.8), g); [sphere('ea', (s*4.7, 6.2, 49.5), (.7, 1.1, 2.6), g) for s in (-1, 1)]; [tube('ar', [(s*8.2, 6, 40), (s*10.4, 3, 33), (s*4.5, -2, 28.8)], 2.1, g, seg=12) for s in (-1, 1)]; sphere('hn', (0, -2.4, 28.8), (4.6, 2, 1.7), g); [tube('ey', [(s*.7, 1.55, 51), (s*2.6, 1.9, 51)], .16, P(0x5a3a14), seg=5) for s in (-1, 1)]; tube('mo', [(-1.1, 1.5, 48.2), (0, 1.35, 48), (1.1, 1.5, 48.2)], .2, P(0x7a4a1c), seg=5)
    for k in range(8):
        x = -32+k*9.1+(4 if k > 3 else -4)*.2; 
        for f in range(5): lathe('p', [(2.5-f*.3, 0), (2.5-f*.3, 1.7)], P(0xe0c890, .7), seg=8, c=(x, -8, f*2.7)); lathe('r', [(3.7-f*.38, 1.6), (2.2-f*.3, 2.8)], tile(0xb8682a), seg=8, c=(x, -8, f*2.7))
        lathe('s', [(.4, 0), (0, 3)], P(0xe8b03a, .3, metal=.6), seg=8, c=(x, -8, 13.5))
@sprite('templegate', 20, el=2)
def templegate(i): paifang('東隆宮', 17, 11, 0xf2b01a, 3, 0xe8a01a)
@sprite('bigtemple', 19, el=2)
def bigtemple(i): temple('南天宮', 15, 9, 4.6, 2)
@sprite('zhenlan', 18, el=2, anchor=1)
def zhenlan(i): temple('鎮瀾宮', 18, 10, 5, 3, 0xf0a01a, 0xc85a3a)
@sprite('lukangtemple', 18, el=2, anchor=1)
def lukangtemple(i): temple('天后宮', 17, 10, 5, 2, 0xc8642a, 0xa8523a)
@sprite('wenwu', 15, el=2, anchor=1)
def wenwu(i):
    [box('st', (0, -8-k*1.2, 5.5-k*.8), (18, 1.4, .9), P(0xd8d0c0, .8)) for k in range(7)]; box('pl', (0, 0, 3), (34, 14, 6), P(0xc84a34, .7)); e = [o for o in bpy.data.objects]; temple('文武廟', 20, 10, 5.4, 3, 0xf0a81a, 0xd0402a, lan=8)
    for o in bpy.data.objects:
        if o not in e and o.type not in ('LIGHT', 'CAMERA'): o.location.z += 6
    lm = P(0xd8882a, .5, coat=.3)
    for s in (-1, 1): x = s*14.5; box('lp', (x, -7, 6.7), (3.0, 2.4, 1.4), P(0xe0d8c8, .7), bevel=.08); sphere('lb', (x, -6.6, 8.6), (1.05, 1.2, 1.3), lm); sphere('lh', (x, -7.4, 10.2), (.95, .9, .95), lm); [sphere('lm', (x+math.cos(a)*.95, -7.2, 10.2+math.sin(a)*.95), .34, P(0xb8501a, .6), seg=10, rings=8) for a in [q*math.pi/5 for q in range(10)]]; sphere('ls', (x, -8.2, 9.9), (.42, .3, .34), P(0xf0c070, .5)); [sphere('le', (x+t*.36, -8.2, 10.45), .13, P(0x141010), seg=8, rings=6) for t in (-1, 1)]; [tube('ll', [(x+t*.6, -7.4, 8.8), (x+t*.62, -7.8, 7.5)], .30, lm, seg=8) for t in (-1, 1)]
@sprite('shrine', 28, n=2, el=3)
def shrine(i):
    """a roadside 土地公廟"""
    box('b', (0, 0, .3), (4, 2.6, .6), P(0xb8b0a4, .8)); box('w', (0, .3, 1.5), (3.0, 1.6, 1.9), P(0xb84a34, .7)); box('in', (0, -.52, 1.45), (1.6, .06, 1.5), P(0x5a1a14)); sphere('g', (0, -.60, 1.30), (.30, .1, .42), P(0xf2c21a)); sphere('gh', (0, -.62, 1.80), .17, P(0xf0c8a0)); sphere('gb', (0, -.72, 1.66), (.11, .05, .14), P(0xffffff)); [lathe('c', [(.13, 0), (.13, 1.9)], P(0xb8281e), seg=12, c=(s*1.6, -.7, .6)) for s in (-1, 1)]; swallow(4.4, 3.0, 3.5, .9, (0xe08a1e, 0xc85a2a)[i], k=.6); [lantern(s*1.1, -1.0, 1.9, .20) for s in (-1, 1)]; box('nb', (0, -1.0, 2.42), (1.7, .08, .44), P(0x1c2a5a)); TX(('福德祠', '福德宮')[i], (0, -1.06, 2.42), .38, P(0xffd04a)); lathe('ic', [(.26, 0), (.18, .1), (.30, .5), (.26, .6)], P(0xc8923a, .4, metal=.6), seg=14, c=(0, -1.5, 0)); [tube('in', [(dx, -1.5, .55), (dx, -1.5, 1.1)], .012, P(0xd8482a), seg=4) for dx in (-.08, 0, .08)]
@sprite('tuna', 26, el=2)
def tuna(i):
    """東港's bluefin on its plinth"""
    box('p', (0, 0, .8), (5.4, 1.4, 1.6), P(0xc8c4ba, .7), bevel=.05); box('n', (0, -.73, .85), (4.4, .06, 1.0), P(0x1a3a7a, .4)); TX('東港黑鮪魚', (0, -.79, .85), .78, P(0xffffff)); n = 22; V = []; seg = 14; fr = lambda t: 1.15*math.sin(math.pi*min(1, t**.72))**.85*(1-.25*t)+.06; blue = mat('tb', 0x1c3a68, rough=.12, coat=1); wh = P(0xdfe6ea, .15, coat=1)
    for k in range(n+1): t = k/n; [V.append((-3.4+6.6*t, math.cos(a)*fr(t)*.62, 4.4+math.sin(a)*fr(t))) for a in [j*2*math.pi/seg for j in range(seg)]]
    F = [(k*seg+j, (k+1)*seg+j, (k+1)*seg+(j+1) % seg, k*seg+(j+1) % seg) for k in range(n) for j in range(seg)]; o = mesh_obj('f', V, F, blue, smooth=True); o.data.materials.append(wh); [setattr(p, 'material_index', 1 if (p.center.z < 4.15) else 0) for p in o.data.polygons]
    for pts in ([(2.9, 4.4), (4.3, 6.3), (3.6, 4.4), (4.2, 2.5)], [(-.6, 5.4), (.4, 6.6), (.5, 5.4)], [(.6, 3.2), (1.6, 2.0), (1.5, 3.3)]): f = mesh_obj('fn', [(x, 0, z) for x, z in pts], [tuple(range(len(pts)))], blue); mod(f, 'SOLIDIFY', thickness=.10)
    [mesh_obj('fl', [(1.3+k*.32, 0, 4.4+s*(.72-.1*k)), (1.62+k*.32, 0, 4.4+s*(.98-.1*k)), (1.55+k*.32, 0, 4.4+s*(.6-.1*k))], [(0, 1, 2)], P(0xf2c21a)) for k in range(5) for s in (-1, 1)]; sphere('e', (-2.75, -.42, 4.6), .15, P(0xf2f2ee), seg=12, rings=8); sphere('e2', (-2.77, -.55, 4.6), .08, P(0x101014), seg=10, rings=8); pf = mesh_obj('pf', [(-1.6, -.66, 4.2), (-.2, -.9, 3.7), (-1.0, -.7, 4.0)], [(0, 1, 2)], blue); [tube('s', [(x, 0, 1.6), (x, 0, 3.6)], .10, P(0xb8bec4, .3), seg=8) for x in (-1.2, 1.2)]
@sprite('kingboat', 24, el=3)
def kingboat(i):
    """東港迎王's king boat, on wheels and full of flags"""
    n = 20; L = 7.6; c = [0xd8302a, 0xf2f2ee, 0x1a4ab0]; w = lambda t: 1.15*min(1, (1-t)*3.4+.25)*min(1, t*4+.6)
    for r, (z0, z1, m) in enumerate(((.7, 1.4, 0xd8302a), (1.4, 1.8, 0xf2f2ee), (1.8, 2.5, 0x1a4ab0))): V = []; [V.extend([(-L/2+L*t, -w(t)*(.7+.12*r), z0+1.0*abs(2*t-1)**2.6*(.3+.3*r)), (-L/2+L*t, -w(t)*(.82+.12*r), z1+1.0*abs(2*t-1)**2.6*(.6+.3*r))]) for t in [k/n for k in range(n+1)]]; mesh_obj('h', V, [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(n)], P(m, .4, coat=.6), smooth=True)
    box('dk', (0, 0, 2.3), (L*.86, 1.7, .1), P(0xc89a5a)); [lathe('ro', [(.16, .02), (.20, 0)], P(0xf2c21a, .4), seg=14, axis='Y', c=(-2.4+k*.8, -1.13, 1.6)) for k in range(7)]; sphere('ey', (2.8, -.95, 2.35), (.24, .06, .24), P(0xf6f6f2)); sphere('ep', (2.86, -1.02, 2.35), (.11, .04, .11), P(0x101014))
    box('hs', (-1.5, 0, 3.2), (2.6, 1.4, 1.6), P(0xd8302a, .5)); swallow(3.4, 2.2, 4.9, .8, 0xf2b01a, x=-1.5, k=.5); [tube('m', [(x, 0, 2.3), (x, 0, 2.3+h)], .07, P(0xc89a5a), seg=6) for x, h in ((-.0, 5.2), (1.9, 4.4), (-3.0, 3.4))]; [mesh_obj('sl', [(x-.9, -.05, 3.6), (x+.9, -.05, 3.6), (x+.8, -.2, 3.6+h), (x-.8, -.2, 3.6+h)], [(0, 1, 2, 3)], P(0xf6d84a, .8)) for x, h in ((0, 3.2), (1.9, 2.6))]; TX('代天巡狩', (.0, -.30, 5.3), .42, P(0xc81a1a)); q = random.Random(1); [mesh_obj('fg', [(x, -.9, 2.6), (x, -.9, 3.9), (x-.5, -.95, 3.65), (x-.02, -.9, 3.3)], [(0, 1, 2, 3)], P(q.choice((0xf2c21a, 0xe8382a, 0x2ab06a, 0x3a8ad8, 0xe85a9a)), .8)) for x in [-3.2+k*.52 for k in range(13)]]
    box('ct', (0, 0, .5), (6.4, 1.5, .3), P(0x6a4424)); [lathe('wh', [(.38, -.08), (.42, 0), (.38, .08), (.0, .08)], P(0x3a2414), seg=18, axis='Y', c=(x, -.85, .42)) for x in (-2.4, 0, 2.4)]
def bridgecables(p, xs, zt, zd, m, r=.09): [tube('c', [(p, 0, zt-k*.5), (x, 0, zd)], r, m, seg=4) for k, x in enumerate(xs)]
@sprite('grandstand', 9, el=2)
def grandstand(i):
    """大鵬灣 circuit"""
    [box('s', (0, k*1.3, .6+k*.75), (40, 1.3, .75), P(0xc8c4bc, .8)) for k in range(8)]; q = random.Random(1); [sphere('p', (q.uniform(-19, 19), k*1.3-.2, 1.5+k*.75), (.24, .24, .5), P(q.choice(CL)), seg=6, rings=5) for k in range(8) for _ in range(46)]; [tube('c', [(x, 9, 0), (x, 8, 11)], .3, P(0xf2f2ee), seg=8) for x in range(-18, 20, 9)]; r = box('r', (0, 4, 11.4), (42, 12, .5), P(0xf4f6f8, .4), rot=(.10, 0, 0)); box('n', (0, -1.0, 1.2), (40, .2, 1.4), P(0x1a58b8)); TX('大鵬灣國際賽車場', (0, -1.2, 1.2), 1.2, P(0xffffff))
@sprite('dppylon', 7, el=0, anchor=1)
def dppylon(i):
    """大鵬灣跨海大橋: the one sail-shaped mast"""
    w = P(0xf6f8fa, .3, coat=.5); V = []; n = 16
    for k in range(n+1): t = k/n; x = -9*t**1.4; wd = 3.4*(1-t)**.8+.5; V += [(x-wd*.5, -.8, 46*t), (x+wd*.5, -.8, 46*t), (x+wd*.5, .8, 46*t), (x-wd*.5, .8, 46*t)]
    mesh_obj('m', V, [(4*k+j, 4*k+(j+1) % 4, 4*k+4+(j+1) % 4, 4*k+4+j) for k in range(n) for j in range(4)]+[(4*n, 4*n+1, 4*n+2, 4*n+3)], w); [tube('ln', [(-9*t**1.4, -.9, 46*t), (-9*(t+.05)**1.4, -.9, 46*(t+.05))], .10, LIT(0x7ad8ff, 1.2, 1), seg=5) for t in [k*.06 for k in range(15)]]
@sprite('pylon', 6, el=0, anchor=1)
def pylon(i): c = P(0xe8e4dc, .5, noise=(.05, .2)); [tube('l', [(s*7, 0, 0), (s*4.4, 0, 28), (0, 0, 50), (0, 0, 70)], 1.3, c, seg=10, taper=[1.2, 1.1, 1, .7]) for s in (-1, 1)]; box('b', (0, 0, 18), (12, 2, 1.8), c); box('rd', (0, -1.4, 60), (2.2, .3, 4), P(0xd8302a)); sphere('l', (0, 0, 70.5), .6, LIT(0xff4030, 2, 1), seg=8, rings=6)
@sprite('glassbridge', 7, el=1, anchor=0)
def glassbridge(i):
    """山川琉璃吊橋: glass beads along a long footbridge"""
    L = 60; st = mat('gbs', 0xa86a4a, rough=.6); n = 60; cb = lambda x: 9+24*(2*x/L-1)**2*.62+2
    for x in (4, L-4): [box('t', (x, y, 13), (2.0, 1.4, 26), st, bevel=.2) for y in (-2, 2)]; box('tt', (x, 0, 25), (3, 6, 2), st, bevel=.2); box('ec', (x, -3.2, 21), (2.4, .4, 5), P(0xe8b03a)); 
    box('d', (L/2, 0, 9), (L+8, 2.6, .7), P(0xb8bec4, .5)); [tube('c', [(x, y, cb(x)) for x in [4+(L-8)*k/40 for k in range(41)]], .22, P(0x3a3e46, .4), seg=6) for y in (-1.6, 1.6)]; [tube('h', [(4+(L-8)*k/40, -1.6, cb(4+(L-8)*k/40)), (4+(L-8)*k/40, -1.6, 9)], .06, P(0x3a3e46), seg=4) for k in range(41)]; [sphere('b', (4+(L-8)*k/40, -1.8, 10.6), .62, LIT((0xf2a02a, 0x2a9ad8, 0xe8482a, 0x2ab08a, 0x8a5ad8)[k % 5], .3, .9), seg=10, rings=8) for k in range(41)]; tube('rl', [(0, -1.5, 10.2), (L, -1.5, 10.2)], .08, P(0xe8e4dc), seg=5)
def tot(x, y, h, i, m=None):
    b = mat('totw', 0x5a3420, rough=.7, noise=(.12, 5)); box('t', (x, y, h/2), (.80, .55, h), b, bevel=.06); z = h-.8; cs = [0xd8302a, 0xf2f2ee, 0xf2b01a, 0x1a1a1e]
    k = 0
    while z > .5:
        if k % 2 == 0: sphere('f', (x, y-.28, z), (.30, .10, .34), P(0x8a5230, .6), seg=14, rings=10); [sphere('e', (x+s*.12, y-.38, z+.06), .055, P(0xf2f2ee), seg=8, rings=6) for s in (-1, 1)]; box('m', (x, y-.37, z-.15), (.2, .04, .05), P(0xd8302a)); tube('sn', [(x+math.cos(a)*.36, y-.33, z+math.sin(a)*.40) for a in [math.pi*j/10 for j in range(11)]], .045, P(0x1a1a1e), seg=5)
        else: [box('d', (x+s*.18, y-.29, z+dz), (.2, .04, .2), P(cs[(j+i) % 4]), rot=(0, .785, 0)) for j, (s, dz) in enumerate(((-1, .2), (1, .2), (-1, -.2), (1, -.2)))]
        z -= .95; k += 1
@sprite('totem', 30, n=2, el=2)
def totem(i): tot(0, 0, 5.4, i)
@sprite('tribalgate', 19, el=2)
def tribalgate(i): [tot(s*5.6, 0, 8.0, k) for k, s in enumerate((-1, 1))]; b = mat('totw', 0x5a3420); box('b', (0, 0, 8.3), (15, .8, 1.3), b, bevel=.1); box('b2', (0, 0, 6.8), (12, .5, .6), b); [box('d', (-6.6+k*.94, -.43, 8.3), (.55, .05, .55), P((0xd8302a, 0xf2f2ee, 0xf2b01a)[k % 3]), rot=(0, .785, 0)) for k in range(15)]; [mesh_obj('h', [(s*7.4, 0, 8.6), (s*8.9, 0, 10.4), (s*7.9, 0, 8.0)], [(0, 1, 2)], P(0xf2f2ee)) for s in (-1, 1)]; box('n', (0, -.5, 6.0), (6.4, .15, 1.2), P(0xe8dcc0)); TX('歡迎來部落', (0, -.62, 6.0), .95, P(0xb0241a))
@sprite('stonehouse', 22, n=2, el=4)
def stonehouse(i):
    """石板屋: slate walls, a slate roof"""
    m = mat('slt', 0x5e666c, rough=.85, brick=dict(c2=0x4a5258, m=0x2e3438, w=.55, h=.12, ms=.015), noise=(.2, 2)); r = mat('slr', 0x48505a, rough=.8, noise=(.25, 2.5), bump=(.8, 5, .05)); box('w', (0, 0, 1.1), (7, 4, 2.2), m); g = [(-3.9, -2.5, 2.0), (3.9, -2.5, 2.0), (3.9, 0, 3.5), (-3.9, 0, 3.5), (3.9, 2.5, 2.0), (-3.9, 2.5, 2.0)]; o = mesh_obj('r', g, [(0, 1, 2, 3), (3, 2, 4, 5)], r); mod(o, 'SOLIDIFY', thickness=.14); box('d', (-.6+i*1.4, -2.02, .95), (.95, .1, 1.7), P(0x4a2a18, .7)); [box('wn', (x, -2.02, 1.3), (.8, .1, .7), P(0x2a2018, .5, emit=0xffb050, estr=.12, idc=(0, 0, .7))) for x in (-2.4, 2.4)]; tot(3.3 if i else -3.2, -2.5, 2.6, i); [box('yd', (x, -2.9, .15), (1.2, .7, .3), m) for x in (-2, 1, 2.6)]
@sprite('station', 17, el=2)
def station(i): house_station('枋寮', 22, 0xf0e8d8, 0x2a6a9a)
def house_station(name, W, wall, roof, H=4.6, clock=True, wood=False):
    w = P(wall, .7, noise=(.06, .6)) if not wood else mat('wdw', wall, rough=.8, stripes=dict(axis=2, per=.22, d=.8), noise=(.15, 2)); r = tile(roof); box('w', (0, 1, H/2), (W, 6, H), w); g = [(-W/2-.8, -2.8, H-.1), (W/2+.8, -2.8, H-.1), (W/2-.6, 1, H+2.4), (-W/2+.6, 1, H+2.4)]; mesh_obj('r', g, [(0, 1, 2, 3)], r); mesh_obj('g', [(-2.8, -3.4, H-.2), (2.8, -3.4, H-.2), (0, -3.4, H+2.2), (0, 1, H+2.2), (-2.8, 1, H-.2), (2.8, 1, H-.2)], [(0, 1, 2), (0, 2, 3, 4), (1, 5, 3, 2)], w); [mesh_obj('gr', [(s*3.2, -3.7, H-.4), (0, -3.7, H+2.5), (0, 1, H+2.5), (s*3.2, 1, H-.4)], [(0, 1, 2, 3)], r) for s in (-1, 1)]
    if clock: lathe('c', [(0, .05), (.62, .05), (.7, 0)], P(0xf6f6f2, .3), seg=24, axis='Y', c=(0, -3.42, H+.75)); [box('h', (dx, -3.5, H+.75+dz), s, P(0x16161a)) for dx, dz, s in ((0, .2, (.06, .03, .4)), (.14, 0, (.3, .03, .06)))]
    box('d', (0, -2.02, 1.5), (3.6, .1, 3.0), P(0x3a2a20, .5, emit=0xffc870, estr=.12, idc=(0, 0, .7))); [box('wn', (x, -2.02, 2.1), (1.6, .1, 1.6), mat('glw2', 0x46647e, rough=.08, coat=1, idc=(0, 0, .55))) for x in np.arange(-W/2+2, W/2-1, 3) if abs(x) > 2.6]; [box('wf', (x, -2.06, 2.1+dz), (1.8, .1, .1), P(0xf6f4ec)) for x in np.arange(-W/2+2, W/2-1, 3) if abs(x) > 2.6 for dz in (-.85, 0, .85)]; [box('p', (x, -3.2, H/2-.1), (.24, .24, H-.2), P(0xe8e0cc if not wood else 0x6a4a2c)) for x in (-2.5, 2.5)]; box('n', (0, -3.46, H-.75), (len(name)*1.1+.8, .12, 1.1), P(0x1a3a7a, .4)); TX(name, (0, -3.55, H-.75), .95, LIT(0xffffff, .4, .8)); [human(random.Random(k+30), -W*.3+k*W*.2, -3.6, 3.1, 'walk', k) for k in (0, 3)]
@sprite('mangostall', 30, el=3)
def mangostall(i): fruitstall('枋山芒果', 0xf2a52a, 0xd84a2a)
@sprite('waxstall', 30, el=3)
def waxstall(i): fruitstall('黑珍珠蓮霧', 0xb8283a, 0x18884a)
def fruitstall(name, fc, tc):
    gs.parasol(0xe8382a, 0xf6f2e8, 2.2, 3.2); [box('t', (0, -.2+j*.45, .7+j*.3), (4.4, .5, .08), P(0x9a6a3a), rot=(.18, 0, 0)) for j in range(3)]; [box('l', (x, 0, .35), (.1, 1, .7), P(0x7a5230)) for x in (-2.1, 0, 2.1)]; q = random.Random(2); [sphere('f', (-2.1+k*.22, -.3+j*.45+q.uniform(-.1, .1), .86+j*.3+q.uniform(0, .10)), (.12, .11, .15), P((fc, shade(fc, 1.2), 0xe86a3a if fc == 0xf2a52a else fc)[k % 3], .35, coat=.5), seg=10, rings=8) for j in range(3) for k in range(20)]; box('n', (0, -.72, .45), (4.4, .06, .74), P(0xf6d83a)); TX(name, (0, -.77, .45), .62, P(tc)); human(q, 1.3, .9, 3.1, 'stand'); [box('cr', (2.7+.1*k, -.1, .2+k*.36), (.7, .5, .34), P((0x2a78c0, 0xe85a2a)[k % 2])) for k in range(3)]
@sprite('aquarium', 8, el=2)
def aquarium(i):
    """海生館: the wave-roofed halls and a pair of whales leaping"""
    b = P(0x2a7ac0, .35, coat=.5); [box('w', (x, 6, 5), (15.4, 12, 10), P(0xf0f0ea, .6)) for x in (-24, -8, 8, 24)]
    for j, x in enumerate((-24, -8, 8, 24)): V = []; n = 14; [V.extend([(x-8+16*k/n, -1, 9.5+(3.5+j*.8)*math.sin(math.pi*k/n)), (x-8+16*k/n, 13, 9.5+(3.5+j*.8)*math.sin(math.pi*k/n))]) for k in range(n+1)]; r = mesh_obj('r', V, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(n)], b, smooth=True); mod(r, 'SOLIDIFY', thickness=.6); mesh_obj('ga', [(x-8, -.1, 9.5)]+[(x-8+16*k/n, -.1, 9.4+(3.5+j*.8)*math.sin(math.pi*k/n)) for k in range(n+1)], [tuple(range(n+2))], mat('aqg', 0x8ac8e0, rough=.05, coat=1, idc=(0, 0, .5))); [box('wn', (x-6+k*2.4, -.1, 4.5), (1.7, .2, 6), mat('aqw', 0x2a4a6a, rough=.08, coat=1, idc=(0, 0, .6))) for k in range(6)]
    for x, s in ((-6, 1.0), (5, .72)): pts = [(x+s*(-7+12*t), -6, s*(1.0+7*math.sin(t*2.6))) for t in [k/14 for k in range(15)]]; tube('wh', pts, 2.1*s, P(0x2a3c5a, .25, coat=1), seg=16, taper=[.12, .25, .4, .55, .7, .82, .92, 1, 1.05, 1.05, 1, .95, .85, .65, .35]); tube('bl', [(a+.2*s, b-1.0*s, c-.9*s) for a, b, c in pts[7:14]], 1.15*s, P(0xe8eef2, .3), seg=12, taper=[.4, .8, 1, 1, .95, .8, .4]); [mesh_obj('t', [pts[0], (pts[0][0]-2.6*s, -6+d*2.6*s, pts[0][2]+.6*s), (pts[0][0]-.8*s, -6+d*.5, pts[0][2]-.2)], [(0, 1, 2)], P(0x2a3c5a)) for d in (-1, 1)]
    lathe('pl', [(16, .4), (17, .4), (17, 0)], P(0xe0d8c8), seg=40, c=(0, -6, 0)); cyl('pw', (0, -6, .2), 16, .3, P(0x4ac0e0, .05, coat=1), seg=40); P0 = np.array([(random.gauss(0, 6), -7+random.gauss(0, 2), abs(random.gauss(0, .9))) for _ in range(700)]); leaves(P0, np.tile([0, -1., .5], (700, 1)), .35, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('oldgate', 21, el=2)
def oldgate(i):
    """恆春古城南門"""
    s = mat('ogs', 0xb09a7a, rough=.95, brick=dict(c2=0x9a8464, m=0x6a5a44, w=.7, h=.32, ms=.03), noise=(.22, .8)); b = box('w', (0, 0, 3), (18, 4.6, 6), s); a = cyl('a', (0, 0, 2.0), 1.75, 6, s, axis='Y', seg=28); a2 = box('a2', (0, 0, 1.0), (3.5, 6, 2.0), s); cut_(b, a); cut_(b, a2); [box('m', (-8.4+k*1.4, -2.1, 6.5), (.85, .5, 1.0), s) for k in range(13)]; tube('ar', [(math.cos(t)*1.95, -2.34, 2.0+math.sin(t)*1.95) for t in [math.pi*k/14 for k in range(15)]], .18, P(0xc8b08a, .9), seg=6); box('in', (0, 2.4, 1.8), (3.6, .1, 3.8), P(0x6a7a5a, .9)); box('n', (0, -2.38, 4.7), (3.2, .12, 1.1), P(0xe8dcc0)); TX('明都門', (0, -2.46, 4.7), .92, P(0x5a2a14)); box('h', (0, 0, 7.7), (8.4, 2.6, 2.6), P(0xb8402a, .7)); [box('hw', (-3.2+k*1.6, -1.33, 7.7), (.9, .06, 1.5), P(0x3a2018)) for k in range(5)]; swallow(11, 4.4, 10.7, 1.6, 0x8a5a3a, orn=False); g = gn.BROAD; crown([((x, -2.0, 6.1), (.7, .4, .45)) for x in (-7, 5.5, 8)], 200, .15, g, leafmat('lf', g, .35))
def cut_(o, t): m = mod(o, 'BOOLEAN', object=t, operation='DIFFERENCE', solver='EXACT'); t.hide_render = True
@sprite('kentingarch', 16, el=1)
def kentingarch(i):
    """over the road into 墾丁: two shells, a wave and the name"""
    for s in (-1, 1): box('p', (s*12.6, 0, 4.6), (1.5, 1.2, 9.2), P(0xf6f2e6, .6), bevel=.2); [mesh_obj('sh', [(s*12.6, -.95, 2.2)]+[(s*12.6+math.cos(a)*1.9*(1+.05*(q % 2)), -.72, 2.4+math.sin(a)*2.3) for q, a in enumerate([math.pi*(.06+.88*w/18) for w in range(19)])], [(0, q+1, q+2) for q in range(18)], P((0xf27a9a, 0xf2a02a)[s > 0], .4)), [tube('sr', [(s*12.6, -1.0, 2.3), (s*12.6+math.cos(a)*1.85, -.78, 2.4+math.sin(a)*2.25)], .07, P(0xfff0e0, .4), seg=5) for a in [math.pi*(.1+.8*w/8) for w in range(9)]]]
    V = []; n = 40; [V.extend([(-13+26*k/n, -.3, 8.2+1.0*math.sin(k*.5)*.5), (-13+26*k/n, -.3, 11.0+1.4*math.sin(math.pi*k/n)+.5*math.sin(k*.5))]) for k in range(n+1)]; w = mesh_obj('w', V, [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(n)], P(0x18a0c0, .4, coat=.5)); mod(w, 'SOLIDIFY', thickness=.7); tube('fo', [(-13+26*k/n, -.7, 11.1+1.4*math.sin(math.pi*k/n)+.5*math.sin(k*.5)) for k in range(n+1)], .22, P(0xffffff), seg=6); TX('墾丁大街', (0, -.75, 10.0), 2.2, LIT(0xffe85a, .8, 1), extrude=.12); lathe('sn', [(0, .1), (1.8, .1), (1.8, 0)], LIT(0xff8a2a, .5, 1), seg=30, axis='Y', c=(9.6, -.4, 12.6)); [tube('ry', [(9.6+math.cos(a)*2.1, -.4, 12.6+math.sin(a)*2.1), (9.6+math.cos(a)*2.8, -.4, 12.6+math.sin(a)*2.8)], .10, LIT(0xffc83a, .8, 1), seg=5) for a in [k*math.pi/6 for k in range(12)]]
@sprite('sailrock', 13, el=1, sink=1)
def sailrock(i):
    """船帆石"""
    m = mat('sr', 0x8a7a62, rough=.95, noise=(.3, .5), bump=(1, 1.6, .25)); boulder_(m, (0, 0, 7.5), (4.4, 3, 9.6), 5, .18); boulder_(m, (-3.4, -.5, 3), (3, 2.4, 4), 9, .2); boulder_(m, (4.0, 0, 1.4), (2.8, 2, 2), 12, .2); g = gn.BROAD; crown([((x, -1.6, z), (1.1, .5, .7)) for x, z in ((-1.2, 13), (1.4, 10.5), (-3.6, 6.4), (.5, 15.6))], 40, .3, g, leafmat('lf', g, .3)); P0 = np.array([(random.gauss(0, 4), -2.6+random.gauss(0, .3), abs(random.gauss(0, .3))) for _ in range(900)]); leaves(P0, np.tile([0, -1., .5], (900, 1)), .4, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
def boulder_(m, p, r, seed, cr=.2): o = gn.boulder(p, r, seed, m); return o
def rocksea(m, parts, foamw, g=None):
    for p, r, s in parts: gn.boulder(p, r, s, m)
    P0 = np.array([(random.uniform(-foamw, foamw), -parts[0][1][1]-.4+random.gauss(0, .3), abs(random.gauss(0, .25))) for _ in range(int(foamw*150))]); leaves(P0, np.tile([0, -1., .5], (len(P0), 1)), .38, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('lighthouse', 15, el=1)
def lighthouse(i):
    """鵝鑾鼻燈塔, the fort at its foot"""
    w = P(0xf8f8f4, .5, coat=.2); lathe('t', [(3.1, 0), (2.5, 14), (3.2, 14.6), (3.2, 15.1), (2.0, 15.1)], w, seg=28, c=(0, 0, 3)); lathe('g', [(1.7, 0), (1.7, 2.6)], LIT(0xfff0b0, .9, 1), seg=20, c=(0, 0, 18.1)); [tube('b', [(math.cos(a)*1.75, math.sin(a)*1.75, 18.1), (math.cos(a)*1.75, math.sin(a)*1.75, 20.7)], .06, P(0x20242c), seg=4) for a in [k*math.pi/6 for k in range(12)]]; lathe('r', [(2.1, 0), (1.6, .8), (.5, 1.7), (.2, 2.4), (0, 3.6)], P(0x20242c, .35), seg=20, c=(0, 0, 20.7)); tube('rl', [(math.cos(a)*3.15, math.sin(a)*3.15, 19.0) for a in [k*.3 for k in range(22)]], .06, P(0x20242c), seg=4); [box('wn', (0, -2.95+z*.03, z), (.7, .3, 1.2), P(0x3a4a5a, .3)) for z in (7, 11, 15)]
    box('f', (0, 0, 1.7), (15, 8, 3.4), w); [box('m', (-7+k*1.4, -4, 3.7), (.8, .4, .7), w) for k in range(11)]; box('d', (0, -4.05, 1.2), (1.4, .1, 2.2), P(0x4a6a7a)); [lathe('gp', [(0, .02), (.22, .02)], P(0x20242c), seg=10, axis='Y', c=(x, -4.05, 2.2)) for x in (-5.5, -3.5, 3.5, 5.5)]
@sprite('southpoint', 18, el=2)
def southpoint(i): [box('p', (0, 0, h/2+z), (w, w, h), P(0xe8e4da, .7)) for z, h, w in ((0, .8, 4), (.8, .8, 3), (1.6, .8, 2.2))]; lathe('s', [(1.0, 0), (.8, 1), (1.3, 2.4), (1.0, 4), (.35, 5.6), (0, 6.6)], P(0xf4f0e4, .5), seg=8, c=(0, 0, 2.4)); box('n', (0, -1.6, 1.3), (2.6, .1, .8), P(0x1a3a7a)); TX('台灣最南點', (0, -1.68, 1.3), .48, P(0xffffff)); [human(random.Random(40+k), -2.6+k*5.2, -1.8, 3.1, 'cheer', k) for k in (0, 1)]
@sprite('catrock', 12, el=1, sink=1)
def catrock(i):
    """貓鼻頭: the crouching cat"""
    m = mat('cr', 0x8e7e66, rough=.95, noise=(.3, .5), bump=(1, 1.4, .3)); rocksea(m, [((-2, 0, 4), (6.5, 3.2, 5), 3), ((5.5, -.4, 8.4), (3.6, 2.8, 3.6), 6), ((4.2, -.4, 12.0), (.9, .8, 1.5), 8), ((7.0, -.4, 11.9), (.9, .8, 1.5), 9), ((4, 0, 3), (4, 2.6, 4), 11), ((-8, 0, 2), (3, 2, 2.6), 14)], 12)
@sprite('frogrock', 16, el=1, sink=1)
def frogrock(i): m = mat('fr', 0x7a8a62, rough=.95, noise=(.3, .7), bump=(1, 2, .2)); rocksea(m, [((0, 0, 2.2), (4.2, 2.6, 2.8), 21), ((3.0, -.4, 4.0), (2.2, 1.9, 1.8), 25), ((2.4, -1.2, 5.6), (.55, .5, .55), 27), ((4.0, -1.0, 5.6), (.55, .5, .55), 28)], 7)
@sprite('flyrock', 14, el=1, sink=1)
def flyrock(i): m = mat('sr', 0x8a7a62); rocksea(m, [((0, 0, 6), (2.6, 2.2, 7), 31), ((-3, 0, 2), (2.4, 2, 3), 33), ((3, 0, 1.6), (2.4, 2, 2.4), 35)], 6)
@sprite('shadao', 18, el=2, anchor=0)
def shadao(i): box('w', (0, 0, 1.9), (8, 4, 3.8), P(0xf4ecd8, .7)); [mesh_obj('r', [(s*4.6, -2.6, 3.6), (0, -2.6, 5.4), (0, 2.6, 5.4), (s*4.6, 2.6, 3.6)], [(0, 1, 2, 3)], tile(0x3a8ab0)) for s in (-1, 1)]; mesh_obj('g', [(-4, -2.01, 3.7), (4, -2.01, 3.7), (0, -2.01, 5.3)], [(0, 1, 2)], P(0xf4ecd8)); box('n', (0, -2.1, 3.4), (6, .1, 1.0), P(0x1a7ab0)); TX('沙島貝殼砂', (0, -2.18, 3.4), .85, P(0xffffff)); [lathe('sh', [(0, .06), (.75, .03)], P((0xf2a0b0, 0xf2d0a0)[s > 0]), seg=6, axis='Y', c=(s*2.4, -2.1, 1.5)) for s in (-1, 1)]; box('d', (0, -2.05, 1.2), (1.4, .1, 2.3), P(0x5a3a24))
@sprite('dam', 6.5, el=1, anchor=1, sink=1)
def dam(i):
    """牡丹水庫 letting go"""
    c = P(0xc8c0b0, .9, noise=(.12, .15)); box('d', (0, 2, 17), (42, 8, 34), c); [box('p', (-13+k*8.7, -3, 30), (1.4, 4, 16), c) for k in range(4)]; [box('g', (-8.7+k*8.7, -1.8, 33), (7, .6, 6), P(0x2a6ab8, .5)) for k in range(3)]; box('t', (0, 0, 39), (44, 7, 1.6), P(0xd8d0c0, .8)); [mesh_obj('w', [(-8.7+k*8.7-3.4, -2.2, 29.5), (-8.7+k*8.7+3.4, -2.2, 29.5), (-8.7+k*8.7+3.8, -7, 0), (-8.7+k*8.7-3.8, -7, 0)], [(0, 1, 2, 3)], mat('wf', 0xe8f4fa, rough=.6, noise=(.12, 1.2), emit=0xe0f0fa, estr=.25)) for k in range(3)]; [gn.boulder((s*27, 0, 12), (12, 8, 22), 40+s, mat('dmh', 0x3a6a34, rough=1, noise=(.4, .5), bump=(1, 1.2, .4))) for s in (-1, 1)]; P0 = np.array([(random.gauss(0, 9), -8+random.gauss(0, 1), abs(random.gauss(0, 1.6))) for _ in range(1500)]); leaves(P0, np.tile([0, -1., .5], (1500, 1)), .8, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('obelisk', 22, el=2)
def obelisk(i): c = P(0xc0b8aa, .8, noise=(.1, 2)); [box('b', (0, 0, z), (w, w, .5), c) for z, w in ((.25, 3.2), (.75, 2.4), (1.25, 1.7))]; v = [(-.5, -.5, 1.5), (.5, -.5, 1.5), (.5, .5, 1.5), (-.5, .5, 1.5), (-.34, -.34, 7.2), (.34, -.34, 7.2), (.34, .34, 7.2), (-.34, .34, 7.2), (0, 0, 8)]; mesh_obj('o', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], c); [TX(ch, (0, -.53+.022*k, 6.7-k*.72), .56, P(0x7a2018), rot=(math.pi/2+.03, 0, 0)) for k, ch in enumerate('石門古戰場')]
@sprite('jialeshui', 10, el=2, anchor=0, sink=1)
def jialeshui(i): m = mat('jl', 0xa88a62, rough=.95, noise=(.25, .6), bump=(1.2, 1.2, .35)); rocksea(m, [((-9, 0, 2.6), (5.5, 3, 4.2), 51), ((0, .5, 4.6), (6, 3.4, 7.4), 54), ((8.5, 0, 2.6), (5, 3, 4.2), 57), ((3.6, -1.6, 1.4), (2.2, 1.6, 1.8), 59)], 14); w = mat('wf', 0xe8f4fa, rough=.6, noise=(.12, 1.2), emit=0xe0f0fa, estr=.25); mesh_obj('f', [(-.8, -2.6, 11), (.9, -2.6, 11.2), (1.5, -3.6, 0), (-1.3, -3.6, 0)], [(0, 1, 2, 3)], w)
@sprite('ropebridge', 9, el=1, anchor=0)
def ropebridge(i):
    r = P(0xc8302a, .5); L = 34; n = 34; dk = lambda x: 5-1.5*math.sin(math.pi*x/L); cb = lambda x: 5.6+12*(2*x/L-1)**2
    for x in (0, L): [box('t', (x, y, 9), (.9, .8, 18), r) for y in (-1.6, 1.6)]; [box('c', (x, 0, z), (.8, 3.6, .7), r) for z in (17.6, 13)]
    [tube('m', [(L*k/n, y, cb(L*k/n)) for k in range(n+1)], .14, P(0x3a3e46), seg=5) for y in (-1.4, 1.4)]; tube('d', [(L*k/n, 0, dk(L*k/n)) for k in range(n+1)], .5, P(0x8a6a44), seg=6); [tube('h', [(L*k/n, -1.4, cb(L*k/n)), (L*k/n, -1.4, dk(L*k/n))], .05, P(0x3a3e46), seg=4) for k in range(n+1)]; tube('rl', [(L*k/n, -1.3, dk(L*k/n)+1.1) for k in range(n+1)], .07, r, seg=5)
@sprite('hakkahouse', 18, el=2, anchor=1)
def hakkahouse(i):
    b = mat('hk', 0xb05a42, rough=.8, brick=dict(c2=0x9a4a34, m=0x8a7264, w=.3, h=.1, ms=.012), noise=(.1, .8)); box('w', (0, 0, 2.2), (17, 5, 4.4), b); box('wh', (0, -.1, 2.4), (6, 5.1, 4.0), P(0xf0ece0, .8)); [box('g', (s*6.2, -2.6, 2.4), (1.4, .1, 1.3), P(0x3a2a20)) for s in (-1, 1)]; [tube('gb', [(s*6.2-.5+k*.25, -2.7, 1.8), (s*6.2-.5+k*.25, -2.7, 3.0)], .05, P(0x3a7a5a), seg=5) for s in (-1, 1) for k in range(5)]; box('d', (0, -2.7, 1.6), (2.2, .1, 3.2), P(0x7a1a14)); [TX(ch, (s*1.75, -2.72, 3.0-k*.62), .46, P(0xc81a1a)) for s, t in ((-1, '耕讀傳家'), (1, '晴耕雨讀')) for k, ch in enumerate(t)]; box('n', (0, -2.72, 3.75), (2.4, .1, .8), P(0x1a1a1e)); TX('濟陽堂', (0, -2.80, 3.75), .64, P(0xffd04a)); swallow(9, 6.4, 7.2, 1.9, 0x5a5e66, orn=False, ridge=0x3a3e46); [swallow(7.4, 6, 6.2, 1.6, 0x5a5e66, x=s*6.6, orn=False, ridge=0x3a3e46) for s in (-1, 1)]; box('yd', (0, -4.5, .1), (18, 4, .2), P(0xb0a490, .9))
@sprite('sugarfactory', 9, el=2, anchor=1)
def sugarfactory(i):
    """橋頭糖廠"""
    b = mat('sg', 0xb0563e, rough=.85, brick=dict(c2=0x9a4632, m=0x8a7264, w=.4, h=.14, ms=.02), noise=(.12, .3)); [box('w', (x, 0, 5), (11.6, 10, 10), b) for x in (-12, 0, 12)]; [mesh_obj('r', [(x-6, -5.4, 10), (x-6, -5.4, 14), (x+6, -5.4, 10), (x-6, 5, 10), (x-6, 5, 14), (x+6, 5, 10)], [(0, 2, 1), (1, 2, 5, 4), (0, 1, 4, 3)], mat('sgr', 0x5a6a7a, rough=.6, stripes=dict(axis=1, per=.6, d=.8))) for x in (-12, 0, 12)]; [box('wn', (x+dx, -5.05, 6), (1.8, .1, 3), P(0x3a4a5a, .2)) for x in (-12, 0, 12) for dx in (-3, 0, 3)]; box('d', (0, -5.1, 2), (4, .1, 4), P(0x4a3020)); [lathe('c', [(1.7, 0), (1.1, 28), (1.4, 28.4)], b, seg=20, c=(x, 3, 0)) for x in (17, 22)]; box('n', (0, -5.3, 11.3), (16, .3, 2.4), P(0xf0e8d8)); TX('台糖橋頭糖廠', (0, -5.5, 11.3), 2.0, P(0xb0241a))
# ================================================================ 島上其他地方
@sprite('chikan', 15, el=2, anchor=1)
def chikan(i):
    b = mat('ck', 0xb86a4a, rough=.85, brick=dict(c2=0xa05a3c, m=0x8a7264, w=.5, h=.16, ms=.02), noise=(.12, .5)); st = P(0xc8b8a0, .8); box('b', (0, 1, 2), (18, 10, 4), b); [box('st', (0, -4.2-k*.55, 3.75-k*.5-.0), (4.2, .56, .25), st) for k in range(8)]; [box('sr', (0, -4.2-k*.55+.26, 3.5-k*.5), (4.2, .04, .5), P(0x8e7e68, .9)) for k in range(8)]; [mesh_obj('sw', [(s*2.3, -4, 4.4), (s*2.3, -8.6, .5), (s*2.3, -8.6, 0), (s*2.3, -4, 0)], [(0, 1, 2, 3)], b) for s in (-1, 1)]; box('w', (0, 1, 6), (12, 6, 4), P(0xb8382a, .6)); [lathe('c', [(.24, 0), (.24, 4)], P(0xb8281e), seg=12, c=(-5.6+k*1.6, -2.6, 4)) for k in range(8)]; [box('dr', (-2.4+k*2.4, -2.05, 5.7), (1.5, .1, 3.2), P(0x5a1a14)) for k in range(3)]; swallow(16, 9.4, 10.6, 2.0, 0xc8642a); box('w2', (0, 1, 11.6), (8, 4, 2.6), P(0xb8382a, .6)); [box('wn', (s*(2.6+.0*k), -1.05, 11.4), (1.5, .1, 1.6), P(0x3a2018, .5, emit=0xffc060, estr=.2, idc=(0, 0, .7))) for s in (-1, 1) for k in (0,)]; swallow(11, 6.2, 15.2, 1.8, 0xc8642a); box('n', (0, -2.0, 11.5), (3.4, .2, 1.4), P(0x1c2a5a)); TX('赤崁樓', (0, -2.15, 11.5), 1.0, LIT(0xffd04a, .4, .8))
@sprite('confucius', 17, el=2, anchor=1)
def confucius(i): box('w', (0, 0, 1.8), (22, 1, 3.6), P(0xc84a3a, .7)); paif = paifang('全臺首學', 9, 6.4, 0xc8642a, 1, 0xb8281e); [swallow(8, 2.2, 4.6, .8, 0xc8642a, x=s*8.4, orn=False, k=.6) for s in (-1, 1)]
@sprite('fortgate', 17, el=2)
def fortgate(i): b = mat('ck', 0xb86a4a, rough=.85, brick=dict(c2=0xa05a3c, m=0x8a7264, w=.5, h=.16, ms=.02), noise=(.12, .5)); w = box('w', (0, 0, 3.6), (14, 4, 7.2), b); a = cyl('a', (0, 0, 2.2), 1.9, 6, b, axis='Y', seg=28); a2 = box('a2', (0, 0, 1.1), (3.8, 6, 2.2), b); cut_(w, a); cut_(w, a2); box('bk', (0, 2.2, 2.2), (4, .1, 4.4), P(0x5a6a4a)); [box('m', (-6.3+k*1.4, -1.8, 7.6), (.8, .5, .8), b) for k in range(10)]; box('n', (0, -2.1, 5.6), (6.4, .14, 1.5), P(0x2a2a30)); TX('億載金城', (0, -2.2, 5.6), 1.3, P(0xf6f0e0))
@sprite('fort', 14, el=2, anchor=1)
def fort(i): b = mat('ck2', 0xc05a40, rough=.85, brick=dict(c2=0xa84a32, m=0x8a7264, w=.5, h=.16, ms=.02), noise=(.12, .5)); box('w', (0, 0, 5), (12, 9, 10), b); [box('m', (-5.4+k*1.35, -4.3, 10.5), (.8, .5, 1), b) for k in range(9)]; [box('wn', (x, -4.55, z), (1.4, .1, 2), P(0x2a3a4a, .2)) for x in (-3.4, 0, 3.4) for z in (3, 7)]; [lathe('t', [(1.2, 0), (1.2, 4), (0, 6)], b, seg=14, c=(s*6, -4.5, 7)) for s in (-1, 1)]; tube('f', [(0, 0, 10), (0, 0, 16)], .1, P(0xd8d8d2)); mesh_obj('fl', [(0, 0, 15.9), (3, 0, 15.6), (3, 0, 13.9), (0, 0, 14.1)], [(0, 1, 2, 3)], P(0xd8302a)); box('n', (0, -4.7, 1.0), (4, .1, 1.1), P(0x1a3a7a)); TX('紅毛城', (0, -4.8, 1.0), .95, P(0xffffff))
@sprite('saltmountain', 11, el=2, anchor=0)
def saltmountain(i): m = mat('salt', 0xf0f4f8, rough=.9, noise=(.05, 1), bump=(.6, 1.2, .3)); lathe('s', [(19, 0), (13, 6), (6, 14.5), (2.4, 18.4), (0, 19)], m, seg=48); tube('p', [(6, -13, 3), (3, -9.5, 8), (1.5, -5, 13.5), (0, -2, 18)], .5, P(0xd0d8e0), seg=6); q = random.Random(3); [sphere('p', (6-t*6+q.uniform(-.4, .4), -13+t*11, 3.8+t*15.2), (.35, .35, .8), P(q.choice(CL)), seg=6, rings=5) for t in [k/12 for k in range(13)]]
@sprite('crystalchurch', 14, el=2, anchor=1)
def crystalchurch(i): g = mat('cc', 0xbfe8f4, rough=.03, coat=1, alpha=.55, idc=(0, 0, .6)); w = P(0xffffff, .3); H = 11; v = [(-6, -4, 0), (6, -4, 0), (6, 6, 0), (-6, 6, 0), (0, -2, H), (0, 3, H)]; mesh_obj('g', v, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], g); [tube('e', [v[a], v[b]], .18, w, seg=6) for a, b in ((0, 4), (1, 4), (2, 5), (3, 5), (4, 5), (0, 1))]; [tube('x', [(-6+12*k/9, -4, 0), (0, -2, H)], .08, w, seg=4) for k in range(10)]; [tube('y', [(-6*(1-t), -4+2*t, H*t), (6*(1-t), -4+2*t, H*t)], .08, w, seg=4) for t in (.15, .3, .45, .6, .75, .88)]; tube('c', [(0, -2, H), (0, -2, H+4)], .16, w, seg=6); tube('c2', [(-1.1, -2, H+2.6), (1.1, -2, H+2.6)], .16, w, seg=6); box('b', (0, 0, .2), (16, 12, .4), P(0xe8f0f4, .3)); box('d', (0, -4.1, 1.5), (2, .1, 3), P(0x5a9ab8, .2))
@sprite('beehive', 26, el=3)
def beehive(i): box('w', (0, 0, 1.5), (3.6, 1.2, 2.6), P(0x8a3a24, .7), bevel=.04); [cyl('t', (-1.6+(k % 13)*.27, -.62, .5+(k//13)*.27), .10, .06, P((0xf2b01a, 0xd8302a)[k % 2]), axis='Y', seg=10) for k in range(104)]; box('r', (0, 0, 2.95), (4, 1.6, .3), tile(0xe08a1e)); TX('鹽水蜂炮', (0, -.7, 3.35), .55, P(0xd8302a)); [tube('s', [(x, -.7, 2.2), (x*1.7, -.9, 3.6+k*.2)], .03, LIT(0xffd84a, 3, 1), seg=4) for k, x in enumerate((-1.4, -.5, .5, 1.4))]
@sprite('fountain', 20, el=4, anchor=0)
def fountain(i): """嘉義噴水池"""; w = mat('fw', 0xe8f6fc, rough=.3, alpha=.8, emit=0xd8f0fa, estr=.25); lathe('b', [(4.4, 0), (4.4, .8), (4.0, .8), (4.0, .5), (0, .5)], P(0xd8d0c2, .7), seg=40); cyl('p', (0, 0, .62), 4.0, .06, P(0x4ab0d8, .05, coat=1), seg=40); lathe('c', [(1.4, 0), (.8, 1.2), (1.6, 1.4), (1.6, 1.6), (.4, 1.6), (.4, 2.6)], P(0xd8d0c2), seg=24, c=(0, 0, .5)); [tube('j', [(math.cos(a)*r*t, math.sin(a)*r*t, 2.2+6*t*(1-t)*1.6-1.6*t) for t in [k/10 for k in range(11)]], .06, w, seg=5) for a in [k*math.pi/9 for k in range(18)] for r in (3.4,)]; sphere('s', (0, 0, 3.6), (.42, .36, .7), P(0x5a4a34, .4, metal=.6)); tube('ar', [(.3, -.2, 3.9), (1.3, -.5, 4.6)], .13, P(0x5a4a34, .4, metal=.6), seg=8); sphere('hd', (0, 0, 4.5), .30, P(0x5a4a34, .4, metal=.6))
def traincar(x0, L, c, band, H=3.2, loco=False, y=0):
    box('b', (x0, y, .8+H/2), (L, 2.4, H), P(c, .35, coat=.5), bevel=.12, seg=3); box('bd', (x0, y-1.22, 1.6), (L-.2, .05, .34), P(band)); [box('w', (x0-L/2+1.2+k*1.7, y-1.22, 2.9), (1.2, .06, .95), mat('trw', 0x1c2c3c, rough=.05, coat=1, idc=(0, 0, .8)), bevel=.05) for k in range(int((L-1.2)/1.7))]; box('r', (x0, y, .8+H+.1), (L-.1, 2.2, .24), P(shade(c, .7)), bevel=.08); [box('bg', (x0+s*L*.32, y, .5), (2.2, 2.0, .6), P(0x22242a)) for s in (-1, 1)]
@sprite('alitrain', 16, el=2)
def alitrain(i): [traincar(-13+k*9.2, 8.8, 0xc8281e, 0xf6f2e8) for k in range(3)]; box('lc', (12.6, 0, 2.3), (5.4, 2.4, 3.0), P(0xc8281e, .35, coat=.5), bevel=.15); box('lw', (13.6, -1.22, 2.9), (2.2, .06, 1.0), P(0x1c2c3c, .1)); tube('rl', [(-18, -1, .12), (16, -1, .12)], .08, P(0xb8bec4)); lathe('sm', [(.3, 0), (.42, .8)], P(0x22242a), seg=12, c=(14.4, 0, 3.8))
@sprite('t_train', 12, el=0, wall=1, flat=1)
def t_train(i): [ (box('b', (-50+k*20, .1, 2.3), (19.6, .2, 3.3), P(0xe8ecf0, .3, coat=.6), bevel=.08), box('s', (-50+k*20, -.02, 1.3), (19.4, .04, .5), P(0xe8782a)), box('s2', (-50+k*20, -.02, .85), (19.4, .04, .28), P(0x1a4a9a)), box('u', (-50+k*20, .1, .4), (17, .2, .6), P(0x2a2c32)), [box('w', (-58+k*20+j*1.95, -.02, 2.75), (1.5, .05, 1.1), mat('trw', 0x1c2c3c, rough=.05, coat=1, idc=(0, 0, .8)), bevel=.05) for j in range(9)]) for k in range(6)]
@sprite('sugartrain', 18, el=2)
def sugartrain(i): box('l', (6.4, 0, 1.5), (4.4, 1.8, 1.8), P(0xf2c21a, .4, coat=.4), bevel=.1); box('c', (5.0, 0, 2.6), (1.9, 1.8, 1.3), P(0xf2c21a, .4), bevel=.08); box('cw', (5.0, -.92, 2.7), (1.2, .05, .7), P(0x1c2c3c, .1)); box('st', (6.4, -.92, 1.2), (4.3, .05, .3), P(0xd8302a)); [ (box('w', (2.4-k*3.8, 0, 1.0), (3.4, 1.7, .24), P(0x6a4a30)), [box('r', (2.4-k*3.8+dx, 0, 1.8), (.1, 1.7, 1.5), P(0x8a5a30)) for dx in (-1.6, 1.6)], [tube('cn', [(2.4-k*3.8+random.uniform(-1.5, 1.5), -.8+random.random()*1.6, 1.2+random.random()*1.4), (2.4-k*3.8+random.uniform(-1.5, 1.5), -.8+random.random()*1.6, 1.3+random.random()*1.4)], .05, P(0x9ab04a), seg=5) for _ in range(46)]) for k in range(3)]; [cyl('wh', (x, -.7, .38), .34, .12, P(0x22242a), axis='Y', seg=14) for x in np.arange(-6.6, 8.4, 1.25)]
@sprite('fenqihu', 18, el=2, anchor=1)
def fenqihu(i): house_station('奮起湖', 15, 0x9a6a3e, 0x4a5058, 4.0, False, True); [lantern(-6+k*2.4, -3.2, 2.6, .24) for k in range(6)]; box('bx', (5.4, -3.0, 1.0), (2.2, 1, 2), P(0xd8302a)); TX('便當', (5.4, -3.55, 1.3), .8, P(0xffe85a))
@sprite('jijistation', 18, el=2, anchor=1)
def jijistation(i): house_station('集集車站', 18, 0xb0824e, 0x3e444c, 4.2, True, True)
@sprite('coffee', 30, el=3)
def coffee(i): gs.parasol(0x5a3420, 0xf2e8d0, 1.7, 3.1); box('c', (0, 0, .55), (2.0, .8, 1.1), P(0x6a4428)); TX('山上咖啡', (0, -.45, .7), .42, P(0xffe8b0)); [cyl('cp', (-.6+k*.4, 0, 1.18), .08, .14, P(0xf6f2e8), seg=10) for k in range(4)]; human(random.Random(6), .9, .5, 3.1, 'stand')
@sprite('bagua', 7, el=1, anchor=1)
def bagua(i):
    """八卦山大佛"""
    b = P(0x4a4238, .5, metal=.4, noise=(.12, .3)); lathe('l', [(8, 0), (9.6, 2), (8.4, 3)], b, seg=28, c=(0, 0, 0)); lathe('g', [(9, 0), (9, 2.6), (5.8, 6), (0, 7)], b, seg=28, c=(0, 0, 2.6)).scale = (1, .8, 1); lathe('t', [(5.2, 0), (6.0, 5), (5.0, 9), (2.2, 11), (1.9, 12.4)], b, seg=28, c=(0, 0, 6)).scale = (1, .72, 1); sphere('h', (0, 0, 21.4), (3.1, 3.1, 3.8), b); [sphere('cu', (math.cos(a)*r, math.sin(a)*r-.0, 21.6+z), .42, b, seg=8, rings=6) for z, r in ((1.4, 2.95), (2.3, 2.4), (3.1, 1.6), (3.8, .7)) for a in [k*.38 for k in range(17)]]; sphere('u', (0, .3, 25.6), (1.3, 1.3, 1.1), b); [sphere('e', (s*3.1, .1, 20.8), (.45, .7, 1.7), b) for s in (-1, 1)]; [tube('a', [(s*5.4, 0, 14.6), (s*7.0, -2, 10.2), (s*3, -5.2, 7.6)], 1.4, b, seg=12) for s in (-1, 1)]; sphere('hn', (0, -5.4, 7.5), (3.1, 1.4, 1.1), b); [tube('ey', [(s*.5, -3.0, 21.6), (s*1.8, -2.7, 21.6)], .12, P(0x16120e), seg=5) for s in (-1, 1)]
@sprite('sanyi', 20, el=2, anchor=1)
def sanyi(i): w = P(0xf0ead8, .8); box('w', (0, 0, 2), (9, 4, 4), w); [mesh_obj('r', [(s*5.2, -2.6, 3.8), (0, -2.6, 6), (0, 2.6, 6), (s*5.2, 2.6, 3.8)], [(0, 1, 2, 3)], tile(0x5a4a3e)) for s in (-1, 1)]; mesh_obj('g', [(-4.5, -2.01, 3.9), (4.5, -2.01, 3.9), (0, -2.01, 5.9)], [(0, 1, 2)], w); box('n', (0, -2.1, 3.4), (5.4, .1, 1.1), P(0x5a3420)); TX('三義木雕', (0, -2.2, 3.4), .95, P(0xffe0a0)); box('d', (0, -2.05, 1.2), (2.4, .1, 2.4), P(0x3a2418, .5, emit=0xffc060, estr=.2, idc=(0, 0, .7))); wd = mat('wdc', 0xb07a44, rough=.6, noise=(.15, 5)); lathe('s1', [(.5, 0), (.6, .8), (.35, 1.6), (.5, 2.2), (.3, 2.8), (0, 3)], wd, seg=16, c=(-3.6, -3, 0)); sphere('s2', (3.6, -3, 1.0), (.8, .6, 1.0), wd); sphere('s3', (3.6, -3.2, 2.2), .5, wd)
@sprite('snakekiln', 14, el=2, anchor=0)
def snakekiln(i): b = mat('sk', 0xb05a3a, rough=.9, brick=dict(c2=0x9a4a2e, m=0x7a6252, w=.4, h=.14, ms=.015), noise=(.15, .6)); pts = [(-9+18*k/16, 0, 1.2+4.2*k/16) for k in range(17)]; tube('k', pts, 1.7, b, seg=16); box('c', (9.4, 0, 6), (1.6, 1.6, 7), b); [mesh_obj('r', [(-10, -3, 3.6), (10, -3, 8.2), (10, 0, 9.6), (-10, 0, 5.0)], [(0, 1, 2, 3)], tile(0x5a5e66))]; [tube('p', [(-9+k*4.5, -2.9, 0), (-9+k*4.5, -2.9, 3.8+k*1.05)], .14, P(0x6a4a30), seg=6) for k in range(5)]; q = random.Random(4); [lathe('j', [(.3, 0), (.5, .4), (.42, .9), (.24, 1.05), (.3, 1.15)], P(q.choice((0x7a4a2a, 0xa8683a, 0x5a3a28)), .5, coat=.4), seg=14, c=(-8+k*1.35, -3.6, 0)) for k in range(13)]; box('n', (-5.6, -3.2, 3.0), (5, .12, 1.1), P(0xf0e8d8)); TX('水里蛇窯', (-5.6, -3.3, 3.0), .95, P(0x7a2a18))
@sprite('shuishe', 13, el=2, anchor=0)
def shuishe(i): w = P(0x8a6a44, .7); box('d', (0, 0, 1.2), (28, 5, .5), w); [tube('p', [(x, y, 0), (x, y, 1.2)], .22, w, seg=6) for x in range(-13, 15, 3) for y in (-2.2, 2.2)]; box('h', (0, .5, 3.6), (9, 3.4, 4), P(0xf6f2e6, .6)); [mesh_obj('r', [(-5.2, s*2.6+.5, 5.4), (5.2, s*2.6+.5, 5.4), (4.2, .5, 7.6), (-4.2, .5, 7.6)], [(0, 1, 2, 3)], tile(0xc8402a)) for s in (-1, 1)]; box('n', (0, -1.3, 4.9), (6, .14, 1.2), P(0x1a5a8a)); TX('水社碼頭', (0, -1.4, 4.9), 1.05, P(0xffffff)); [box('wn', (x, -1.25, 3.2), (1.4, .1, 1.5), P(0x3a5a6a, .1)) for x in (-3, 3)]; box('dr', (0, -1.25, 2.7), (1.6, .1, 2.4), P(0x5a3420)); [lantern(-12+k*4.8, -2.4, 3.0, .3) for k in range(6)]; [tube('lp', [(-12+k*4.8, -2.4, 1.4), (-12+k*4.8, -2.4, 3.8)], .06, w, seg=5) for k in range(6)]
@sprite('lakeboat', 17, n=3, el=2)
def lakeboat(i): boat(11, 0xf6f6f2, (0x2a7ad0, 0xd8302a, 0x2a9a5a)[i], 1, ('日月號', '水社號', '伊達邵')[i])
@sprite('gondola', 24, n=3, el=0)
def gondola(i): box('b', (0, 0, 1.2), (1.9, 1.7, 2.2), P((0xd8302a, 0xf2c21a, 0x3a5ad0)[i], .3, coat=1), bevel=.3, seg=4); box('w', (0, -.86, 1.4), (1.5, .06, 1.0), P(0x9ad0e8, .05, coat=1), bevel=.1); tube('a', [(0, 0, 2.3), (.3, 0, 3.6), (0, 0, 4.8)], .08, P(0x5a5e66), seg=6)
@sprite('balloon', 13, n=4, el=0)
def balloon(i):
    cs = ((0xe8382a, 0xf2c21a), (0x2a7ad0, 0xf6f6f2), (0xe85a9a, 0x8a4ad0), (0x2ab06a, 0xf2e83a))[i]; prof = [(.5, 0), (1.6, 1.6), (3.2, 3.8), (4.2, 6.2), (4.3, 7.6), (3.8, 9.2), (2.6, 10.5), (1.2, 11.2), (0, 11.4)]; n = 16
    for k in range(n): a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n; V = []; [V.extend([(math.cos(a0)*r, math.sin(a0)*r, 3+z), (math.cos(a1)*r, math.sin(a1)*r, 3+z)]) for r, z in prof]; mesh_obj('g', V, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(len(prof)-1)], P(cs[k % 2], .6), smooth=True)
    box('b', (0, 0, .7), (1.3, 1.3, 1.0), P(0x9a6a3a, .9), bevel=.08); [tube('r', [(sx*.6, sy*.6, 1.2), (sx*.45, sy*.45, 3.1)], .02, P(0x3a3a3a), seg=4) for sx in (-1, 1) for sy in (-1, 1)]; sphere('f', (0, 0, 2.3), (.2, .2, .4), LIT(0xffb03a, 3, 1), seg=8, rings=6)
@sprite('taipei', 2.5, el=0, anchor=0, wh=160, **FARLIGHT)
def taipei(i):
    """台北 101, drawn at a third of its height so it fits the sky"""
    g = mat('g101', 0x3a8a80, rough=.15, coat=1); r = P(0x9ad4c8, .3); k = .32
    lathe('b', [(26, 0), (19, 75)], g, seg=4, c=(0, 0, 0)).rotation_euler = (0, 0, math.pi/4); [lathe('bl', [(26.2-z*.093, 0), (26.2-z*.093, .8)], r, seg=4, c=(0, 0, z)).__setattr__('rotation_euler', (0, 0, math.pi/4)) for z in np.arange(5, 74, 5)]
    for s in range(8): z = 76+s*24; o = lathe('s', [(17.5, 0), (22, 22.5), (18, 24)], g, seg=4, c=(0, 0, z)); o.rotation_euler = (0, 0, math.pi/4); [lathe('sl', [(17.7+z2*.2, 0), (17.7+z2*.2, .8)], r, seg=4, c=(0, 0, z+z2)).__setattr__('rotation_euler', (0, 0, math.pi/4)) for z2 in (4, 8, 12, 16, 20)]; o = lathe('se', [(22.6, 0), (22.6, 1.6)], r, seg=4, c=(0, 0, z+22)); o.rotation_euler = (0, 0, math.pi/4); [sphere('ru', (sx*7, -14, z+3), (1.6, 1, 2.2), P(0xe8c86a, .3), seg=8, rings=6) for sx in (-1, 1)]
    z = 268; [lathe('t', [(w, 0), (w*.9, h)], g, seg=4, c=(0, 0, z0)).__setattr__('rotation_euler', (0, 0, math.pi/4)) for w, h, z0 in ((13, 16, z), (9.5, 14, z+16), (6.5, 18, z+30))]; tube('sp', [(0, 0, z+48), (0, 0, z+118)], 1.6, P(0xd8e8e4, .3), seg=8, taper=[1.4, .2]); sphere('l', (0, 0, z+118), 1.6, LIT(0xff4030, 2, 1), seg=8, rings=6)
    for o in bpy.data.objects:
        if o.type not in ('LIGHT', 'CAMERA'): o.scale = [q*k for q in o.scale]; o.location = [q*k for q in o.location]
@sprite('tarokogate', 15, el=1)
def tarokogate(i): paifang('太魯閣', 20, 11, 0x2a8a5a, 1, 0xc8281e)
@sprite('changchun', 9, el=1, anchor=1, sink=1)
def changchun(i):
    """長春祠 on its cliff, the river coming out from under it"""
    m = mat('mb', 0xa8a8a8, rough=.8, noise=(.3, .35), bump=(1.2, .8, .5)); [gn.boulder(p, r, s, m) for p, r, s in (((0, 6, 16), (17, 8, 24), 61), ((-13, 3, 7), (10, 6, 13), 64), ((13, 3, 8), (10, 6, 14), 67))]; e = list(bpy.data.objects); temple('長春祠', 9, 5, 3.4, 1, 0xf0a81a, 0xc8382a, wings=False, lan=3)
    for o in bpy.data.objects:
        if o not in e and o.type not in ('LIGHT', 'CAMERA'): o.location.z += 11; o.location.y -= 4
    box('ar', (0, -4.4, 9.5), (8, 5, 3), P(0xb8b0a4, .8)); mesh_obj('f', [(-1.5, -7.1, 11), (1.5, -7.1, 11), (4.4, -9.5, 0), (-4.4, -9.5, 0)], [(0, 1, 2, 3)], mat('wf', 0xe8f4fa, rough=.6, noise=(.12, 1.2), emit=0xe0f0fa, estr=.25)); g = gn.BROAD; crown([((x, -3, z), (2.4, 1.2, 1.6)) for x, z in ((-11, 19), (9, 22), (-4, 33), (14, 18), (4, 38), (-15, 14))], 16, .6, g, leafmat('lf', g, .3))
@sprite('queenhead', 20, el=1, sink=1)
def queenhead(i): m = mat('qh', 0xb89a6a, rough=.95, noise=(.22, 1.5), bump=(1, 3, .10)); lathe('n', [(2.0, 0), (1.1, 1.2), (.62, 3), (.55, 4.6), (.8, 5.6)], m, seg=20); gn.boulder((0, 0, 7.2), (1.75, 1.3, 1.9), 71, m); gn.boulder((-.9, 0, 8.6), (1.3, .95, .95), 73, m); gn.boulder((1.5, -.2, 6.6), (.5, .4, .45), 75, m); gn.boulder((0, .4, .4), (4.4, 2.2, .8), 77, m)
@sprite('yehliurocks', 18, n=2, el=2, sink=1)
def yehliurocks(i): m = mat('qh', 0xb89a6a, rough=.95, noise=(.22, 1.5), bump=(1, 3, .10)); q = random.Random(i); [ (lathe('n', [(.8, 0), (.42, 1.0), (.36, h*.6), (.7, h*.8)], m, seg=14, c=(x, 0, 0)), gn.boulder((x, 0, h), (1.15, .95, .72), 80+k+i*9, m)) for k, (x, h) in enumerate([(-4.6+k*1.9+q.uniform(-.3, .3), q.uniform(2.0, 4.6)) for k in range(6)])]; gn.boulder((0, .5, .2), (7, 2.2, .7), 99+i, m)
@sprite('fuguijiao', 18, el=1)
def fuguijiao(i): [lathe('t', [(1.7-z*.06, 0), (1.7-(z+2)*.06, 2)], P((0x16161c, 0xf6f6f2)[k % 2], .5), seg=8, c=(0, 0, z)) for k, z in enumerate(range(0, 10, 2))]; lathe('g', [(1.5, 0), (1.5, .3), (.9, .3), (.9, 1.8)], LIT(0xfff0b0, .8, 1), seg=12, c=(0, 0, 10)); lathe('r', [(1.2, 0), (0, 1.6)], P(0xd8302a), seg=12, c=(0, 0, 11.8)); box('h', (3.4, 0, 1.4), (4, 3, 2.8), P(0xf6f6f2)); box('hr', (3.4, 0, 2.95), (4.5, 3.5, .3), P(0xd8302a))
@sprite('kite', 18, n=3, el=0)
def kite(i): c = ((0xe8382a, 0xf2c21a), (0x2a7ad0, 0xf6f6f2), (0x8a4ad0, 0xf2a02a))[i]; [mesh_obj('k', [(0, 0, 15.5), (s*1.6, 0, 14), (0, 0, 14)], [(0, 1, 2)], P(c[0], .8)) for s in (-1, 1)]; [mesh_obj('k', [(0, 0, 11.6), (s*1.6, 0, 14), (0, 0, 14)], [(0, 1, 2)], P(c[1], .8)) for s in (-1, 1)]; tube('t', [(.25*math.sin(k*.9), 0, 11.6-k*.5) for k in range(10)], .06, P(c[0]), seg=5); tube('s', [(0, 0, 13.6), (1.2, 0, 7), (3.4, 0, 0)], .012, P(0xe8e8e4), seg=3)
@sprite('lanyang', 10, el=1, anchor=0)
def lanyang(i): """蘭陽博物館: a wedge of rock rising from the pond"""; m = mat('ly', 0x5a6068, rough=.6, stripes=dict(axis=0, per=2.4, d=.5), noise=(.15, .4)); v = [(-19, -4, 0), (14, -4, 0), (18, -4, 17), (-19, 8, 0), (14, 8, 0), (18, 8, 17)]; mesh_obj('a', v, [(0, 1, 2), (1, 4, 5, 2), (0, 2, 5, 3), (3, 5, 4)], m); g = mat('lyg', 0x3a6a8a, rough=.05, coat=1, idc=(0, 0, .6)); mesh_obj('g', [(2, -4.2, 0), (13, -4.2, 0), (15.6, -4.2, 11.4), (6.4, -4.2, 8.4)], [(0, 1, 2, 3)], g); [tube('mu', [(3+k*2.2, -4.3, 0), (6.8+k*1.9, -4.3, 8.4+k*.6)], .1, P(0xd8dce0), seg=4) for k in range(5)]; box('w', (0, -6, .1), (42, 5, .2), P(0x3a8ab0, .05, coat=1))
@sprite('nuke', 6, el=1, anchor=0)
def nuke(i): c = P(0xe0dcd2, .7); [lathe('d', [(7, 0), (7, 11), (5.6, 15), (3, 17.4), (0, 18.4)], c, seg=32, c=(x, 0, 0)) for x in (-10, 8)]; box('t', (0, 5, 5), (42, 12, 10), c); lathe('v', [(1, 0), (.8, 30)], P(0xe8e8e4), seg=14, c=(20, 0, 0)); [lathe('vr', [(1.0, 0), (.98, 1.4)], P(0xd8302a), seg=14, c=(20, 0, z)) for z in (22, 26)]
@sprite('wuling', 28, el=3, anchor=0)
def wuling(i): """武嶺 3275"""; m = mat('wl', 0xa89c88, rough=.95, noise=(.2, 2), bump=(.8, 5, .06)); box('b', (0, 0, .5), (4.2, 1.8, 1.0), m, bevel=.1); box('s', (0, 0, 2.6), (2.0, .6, 3.6), P(0xe0d8c8, .8, noise=(.08, 2)), bevel=.08); TX('武嶺', (0, -.33, 3.4), .85, P(0xc82a1a)); TX('3275m', (0, -.33, 2.2), .42, P(0x2a2a30)); TX('公路最高點', (0, -.33, 1.55), .34, P(0x2a2a30)); [human(random.Random(60+k), -2.2+k*4.4, -.8, 3.1, 'cheer', k) for k in (0, 1)]
@sprite('chalet', 18, n=3, el=3, anchor=1)
def chalet(i): w = P((0xf0e4c8, 0xe8d0b0, 0xf4ecd8)[i], .8); t = P(0x6a4024, .7); box('w', (0, 0, 2.6), (8, 5, 5.2), w); [mesh_obj('r', [(s*5.2, -3.4, 4.4), (0, -3.4, 9), (0, 3.4, 9), (s*5.2, 3.4, 4.4)], [(0, 1, 2, 3)], tile((0x8a3a2a, 0x3a4a6a, 0x5a3a2a)[i])) for s in (-1, 1)]; mesh_obj('g', [(-4, -2.51, 5.2), (4, -2.51, 5.2), (0, -2.51, 8.7)], [(0, 1, 2)], w); [box('t', (x, -2.56, 3.2), (.22, .1, 6), t) for x in (-3.9, 0, 3.9)]; [box('t', (0, -2.56, z), (8, .1, .22), t) for z in (2.7, 5.2)]; [box('wn', (x, -2.56, z), (1.4, .1, 1.3), P(0x4a5a5a, .1, emit=0xffc870, estr=.12, idc=(0, 0, .8))) for x in (-2, 2) for z in (1.4, 4.0)]; box('bl', (0, -3.1, 2.9), (7, 1.1, .15), t); [tube('bb', [(-3.4+k*.42, -3.6, 2.9), (-3.4+k*.42, -3.6, 3.7)], .05, t, seg=4) for k in range(17)]; q = random.Random(i); [sphere('fl', (-3.3+k*.5, -3.7, 3.7), .2, P(q.choice((0xe8382a, 0xf2a0c0, 0xf2c21a))), seg=8, rings=6) for k in range(14)]
@sprite('sheep', 36, n=3, el=3)
def sheep(i):
    q = random.Random(i); w = mat('wool', 0xf2ece0, rough=1, noise=(.08, 10), bump=(1.2, 18, .08)); n = 1+i
    for k in range(n): x = (k-(n-1)/2)*1.5; s = q.choice((-1, 1)); sphere('b', (x, 0, .70), (.58, .34, .38), w); [sphere('bc', (x+math.cos(a)*.42, math.sin(a)*.26, .72+.12*math.sin(a*3)), .22, w, seg=10, rings=8) for a in [j*.9 for j in range(7)]]; sphere('h', (x+s*.64, -.05, .88), (.18, .13, .15), P(0x3a322a), seg=12, rings=8); [tube('l', [(x+dx, dy, .45), (x+dx, dy, 0)], .05, P(0x3a322a), seg=6) for dx in (-.3, .3) for dy in (-.14, .14)]
@sprite('pavilion', 22, el=2)
def pavilion(i): [lathe('c', [(.16, 0), (.16, 3.4)], P(0xb8281e, .5), seg=12, c=(x, y, .5)) for x in (-2.2, 2.2) for y in (-1.8, 1.8)]; box('b', (0, 0, .25), (5.6, 4.8, .5), P(0xb8b0a4)); lathe('r', [(4.2, 0), (2.6, .9), (.9, 2.0), (0, 2.6)], tile(0x2a8a6a), seg=4, c=(0, 0, 3.8)).rotation_euler = (0, 0, math.pi/4); sphere('t', (0, 0, 6.5), .28, P(0xe8b03a)); box('bn', (0, 1.2, .95), (4, .5, .1), P(0x8a5a30)); human(random.Random(8), .8, .8, 3.1, 'stand')
@sprite('duoliang', 11, el=2, anchor=0)
def duoliang(i): """多良: the station over the sea"""; box('w', (0, 1, 3), (30, 4, 6), P(0x8a8a88, .9, noise=(.12, .4))); [box('p', (-13+k*5.2, -1.2, 3), (.8, .6, 6), P(0x9a9a96)) for k in range(6)]; box('d', (0, 0, 6.2), (31, 6, .5), P(0xc8c0b0)); [tube('r', [(-15, y, 7.4), (15, y, 7.4)], .1, P(0xd8302a), seg=5) for y in (-2.8,)]; [tube('b', [(-15+k*1.0, -2.8, 6.4), (-15+k*1.0, -2.8, 7.4)], .06, P(0xd8302a), seg=4) for k in range(31)]; e = list(bpy.data.objects); [traincar(-9+k*9.6, 9.2, 0xe8ecf0, 0xe8782a, 2.9) for k in range(2)]; [setattr(o.location, 'z', o.location.z+6.3) for o in bpy.data.objects if o not in e and o.type not in ('LIGHT', 'CAMERA')]; box('n', (0, -2.1, 3.6), (6.6, .2, 1.8), P(0xf6f4ec)); TX('多良', (0, -2.25, 3.6), 1.5, P(0x1a3a7a))
@sprite('brownavetree', 20, el=1)
def brownavetree(i): """金城武樹"""; b = gn.spread(16, 4.2, 7.6, 2.2, 2.4, 5, .8); gn.tree(b, gn.BROAD, (0x7a5a3c, .42, 5.0), 48, .34, 'lf')
@sprite('loversbridge', 8.5, el=1, anchor=0)
def loversbridge(i): w = P(0xf6f8fa, .3, coat=.5); L = 44; n = 40; dk = lambda x: 4+3.0*math.sin(math.pi*x/L); tube('d', [(L*k/n, 0, dk(L*k/n)) for k in range(n+1)], .55, w, seg=8); tube('m', [(17, 0, 3), (24, 0, 14), (33, 0, 23)], .8, w, seg=10, taper=[1.3, 1, .4]); [tube('c', [(L*k/n, 0, dk(L*k/n)), (19+14*min(1, .3+abs(k/n-.4)*1.5), 0, 6+17*min(1, .3+abs(k/n-.4)*1.5))], .06, w, seg=4) for k in range(1, n, 2) if abs(k/n-.4) > .06]; tube('rl', [(L*k/n, -1.3, dk(L*k/n)+1.3) for k in range(n+1)], .08, w, seg=5); [box('p', (x, 0, 1.6), (1.6, 2, 3.4), P(0xc8ccd0)) for x in (0, 17, 44)]
@sprite('tiehua', 22, n=2, el=3)
def tiehua(i): """鐵花村's painted balloons"""; q = random.Random(i); [tube('s', [(-4+k*2.7, 0, 0), (-4+k*2.7, 0, 3.0)], .05, P(0x5a4a3a), seg=5) for k in range(4)]; [tube('w', [(-4+k*2.7+2.7*t, 0, 2.9-.5*math.sin(math.pi*t)) for t in [j/8 for j in range(9)]], .015, P(0x3a3a3a), seg=3) for k in range(3)]; [sphere('b', (-4+k*2.7+2.7*t, 0, 2.55-.5*math.sin(math.pi*t)), (.26, .26, .34), LIT(q.choice((0xf2842a, 0xe85a9a, 0x3ab0d8, 0xf2d83a, 0x8ad04a, 0xa85ad8)), .7, 1), seg=12, rings=10) for k in range(3) for t in (.12, .37, .63, .88)]
@sprite('farmhouse', 21, n=3, el=3)
def farmhouse(i): b = gs.wallmat((5, 6, 0)[i]); box('w', (0, 0, 1.6), (8, 4, 3.2), b); [mesh_obj('r', [(-4.6, s*2.7, 3.0), (4.6, s*2.7, 3.0), (4.6, 0, 4.7), (-4.6, 0, 4.7)], [(0, 1, 2, 3)], tile((0xa8502e, 0x8a4a34, 0x4a5058)[i])) for s in (-1, 1)]; [mesh_obj('g', [(s*4.0, -2, 3.1), (s*4.0, 2, 3.1), (s*4.0, 0, 4.6)], [(0, 1, 2)], b) for s in (-1, 1)]; box('d', (0, -2.03, 1.1), (1.2, .1, 2.2), P(0x7a2a1c)); [box('wn', (x, -2.03, 1.7), (1.3, .1, 1.1), mat('glw2', 0x46647e, rough=.08, coat=1, idc=(0, 0, .55))) for x in (-2.4, 2.4)]; [box('wf', (x, -2.08, 1.7), (.08, .06, 1.1), P(0xe8e4dc)) for x in (-2.4, 2.4)]; [sphere('p', (-3.6+k*1.0, -2.5, .35), (.34, .3, .35), mat('ppl', 0x3a8a34, rough=.7, noise=(.35, 20), bump=(1, 25, .06)), seg=10, rings=8) for k in range(8) if abs(-3.6+k) > .8]; box('t', (3.2, 1.2, 5.0), (.0001, .0001, .0001), b)
@sprite('tinhouse', 21, n=3, el=3)
def tinhouse(i): c = (0x3a8ac0, 0x4aa07a, 0xb0b8c0)[i]; m = mat(f'tin{c:06x}', c, rough=.5, stripes=dict(axis=0, per=.22, d=.9), noise=(.14, 1)); box('w', (0, 0, 1.8), (8.4, 5, 3.6), m); [mesh_obj('r', [(-4.6, s*3, 3.4), (4.6, s*3, 3.4), (4.6, 0, 4.6), (-4.6, 0, 4.6)], [(0, 1, 2, 3)], mat(f'tin{c:06x}', c)) for s in (-1, 1)]; box('d', (-1.6, -2.53, 1.5), (3.4, .1, 3.0), P(0x2a2420)); box('wn', (2.4, -2.53, 1.9), (1.8, .1, 1.0), P(0x5a7a90, .1)); box('tr', (-1.6, -2.4, .8), (1.6, .7, 1.2), P((0xd8482a, 0x2a6ab8, 0xf2c21a)[i], .4), bevel=.08); [box('bx', (1.6+k*.7, -2.9, .3), (.6, .5, .6), P(0xb88a54)) for k in range(3)]
@sprite('betelstand', 34, n=3, el=3)
def betelstand(i):
    """檳榔攤: a glass box ringed in neon"""
    ne = (0xff3aa8, 0x3af0ff, 0x7aff5a)[i]; box('b', (0, 0, .4), (3.8, 2, .8), P((0xd8302a, 0x2a5ab8, 0x2a8a4a)[i], .5)); box('in', (0, .9, 1.7), (3.6, .1, 1.9), P(0xf2e8d0, .8, emit=0xfff0d0, estr=.4, idc=(0, 0, 1))); box('g', (0, -.95, 1.7), (3.6, .04, 1.8), mat('bsg', 0xa8e0f0, rough=.03, alpha=.18)); [box('p', (x, -.95, 1.7), (.08, .1, 1.9), P(0xd8dce0, .3)) for x in (-1.85, 0, 1.85)]; box('ct', (0, -.3, 1.05), (3.4, .6, .5), P(0xf6f4ec)); human(random.Random(i+70), .7, .1, 3.0, 'stand'); [sphere('n', (-1.5+k*.16, -.45, 1.36), .06, P(0x7ab04a), seg=8, rings=6) for k in range(12)]
    box('s', (0, -.5, 3.15), (4.2, 1.5, .9), P(0x24202c, .5), bevel=.04); box('sf', (0, -1.28, 3.15), (4.0, .04, .78), LIT((0xf2c21a, 0xd8242a, 0xf2f2ee)[i], .4, 1)); TX(('檳榔', '菁仔', '檳榔')[i], (0, -1.32, 3.15), .74, LIT((0xd8242a, 0xffe85a, 0x18884a)[i], .6, 1)); [tube('nn', pts, .035, LIT(ne, 2.6, 1), seg=6) for pts in ([(-1.95, -1.05, .82), (-1.95, -1.05, 2.66), (1.95, -1.05, 2.66), (1.95, -1.05, .82), (-1.95, -1.05, .82)], [(-2.12, -1.31, 2.7), (-2.12, -1.31, 3.6), (2.12, -1.31, 3.6), (2.12, -1.31, 2.7), (-2.12, -1.31, 2.7)])]
@sprite('tetra', 26, n=3, el=3, sink=1)
def tetra(i):
    q = random.Random(i); c = mat('ttc', 0xb0aaa0, rough=.95, noise=(.16, 2))
    for k in range(7):
        o = Vector((q.uniform(-2.4, 2.4), q.uniform(-.6, .6), q.uniform(.5, 1.5))); R = Euler((q.random()*6, q.random()*6, q.random()*6)).to_matrix(); [tube('t', [o, o+R@Vector(d)*1.05], .34, c, seg=10, taper=[1, .72]) for d in ((0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33))]
@sprite('oysters', 22, el=2)
def oysters(i): w = P(0x8a7a5a, .9); [tube('p', [(-2.2+k*.9, 0, 0), (-2.2+k*.9, 0, 1.4)], .05, w, seg=5) for k in range(6)]; [tube('b', [(-2.4, y, 1.3), (2.6, y, 1.3)], .04, w, seg=5) for y in (-.3, .3)]; [tube('s', [(-2.2+k*.3, -.3, 1.3), (-2.2+k*.3, -.3, .5)], .07, P(0x4a4640, .9), seg=5) for k in range(16)]
@sprite('aerator', 26, n=2, el=3)
def aerator(i): box('b', (0, 0, .4), (1.2, .5, .3), P((0x2a7ad0, 0xf2842a)[i], .5), bevel=.05); [lathe('w', [(.42, -.1), (.46, 0), (.42, .1), (0, 0)], P(0xe8e8e4), seg=10, axis='X', c=(s*.85, 0, .5)) for s in (-1, 1)]; P0 = np.array([(random.choice((-.85, .85))+random.gauss(0, .2), -.3+random.gauss(0, .1), abs(random.gauss(.3, .35))) for _ in range(200)]); leaves(P0, np.tile([0, -1., .5], (200, 1)), .13, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('egrets', 40, n=3, el=2)
def egrets(i):
    q = random.Random(i); w = P(0xf8f8f4, .7)
    for k in range(1+i): x = (k-i/2)*.75; s = q.choice((-1, 1)); sphere('b', (x, 0, .62), (.24, .12, .14), w, seg=14, rings=10); tube('n', [(x+s*.18, 0, .70), (x+s*.28, 0, .88), (x+s*.20, 0, 1.02), (x+s*.28, 0, 1.12)], .032, w, seg=6); tube('bk', [(x+s*.28, 0, 1.12), (x+s*.46, 0, 1.09)], .012, P(0xf2b01a), seg=4); [tube('l', [(x+dx, 0, .52), (x+dx, 0, 0)], .012, P(0x3a3a34), seg=4) for dx in (-.04, .05)]
@sprite('monkeys', 40, el=3)
def monkeys(i): f = P(0x8a7a62, .95); sk = P(0xe0a08a); [ (sphere('b', (x, 0, .34), (.20, .18, .27), f, seg=14, rings=10), sphere('h', (x, -.05, .70), (.15, .14, .15), f, seg=14, rings=10), sphere('fa', (x, -.17, .69), (.10, .05, .11), sk, seg=10, rings=8), [sphere('e', (x+s*.04, -.215, .71), .015, P(0x141010), seg=6, rings=5) for s in (-1, 1)], [tube('a', [(x+s*.16, -.02, .5), (x+s*.2, -.14, .3), (x+s*.08, -.22, .22)], .04, f, seg=6) for s in (-1, 1)], tube('t', [(x+.1, .15, .1), (x+.35, .1, .12), (x+.42, .1, .4)], .025, f, seg=5)) for x in (-.55, 0, .5)]
@sprite('jetski', 28, n=2, el=3)
def jetski(i): c = P((0xe8382a, 0xf2c21a)[i], .25, coat=1); sphere('b', (0, 0, .4), (1.4, .5, .34), c); box('s', (-.4, 0, .75), (1.0, .4, .22), P(0x1a1a1e), bevel=.06); box('h', (.55, 0, .95), (.3, .5, .3), c, bevel=.08); r, o = human(random.Random(i+5), -.3, 0, -math.pi/2, 'sit' if False else 'stand', 0, .8); r.location.z = 1.14; bpy.context.view_layer.update(); P0 = np.array([(-1.4+random.gauss(-.3, .5), random.gauss(0, .3), abs(random.gauss(.2, .3))) for _ in range(260)]); leaves(P0, np.tile([0, -1., .5], (260, 1)), .2, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('onionbags', 32, el=3)
def onionbags(i): n = mat('ob', 0xd8482a, rough=.9, noise=(.25, 26), bump=(.8, 40, .03)); [sphere('b', (-.8+k*.42+(.2 if r else 0), .05*r, .32+r*.46), (.27, .22, .36), n, seg=12, rings=8) for r in range(3) for k in range(5-r)]
@sprite('netrow', 26, n=2, el=3)
def netrow(i): [tube('p', [(x, 0, 0), (x, 0, 3.0)], .05, P(0x8a8a84), seg=5) for x in (-1.8, 1.8)]; mesh_obj('n', [(-2, -.8, 2.5), (2, -.8, 2.5), (2, .8, 3.2), (-2, .8, 3.2)], [(0, 1, 2, 3)], mat('nt', 0xe8f0f0, rough=.9, alpha=.38)); g = gn.BROAD; crown([((x, 0, 1.6), (1.0, .8, .9)) for x in (-1.0, 1.0)], 90, .26, g, leafmat('lf', g, .35)); [sphere('w', (random.uniform(-1.8, 1.8), -.85, random.uniform(1.0, 2.2)), (.11, .10, .13), P((0xc8303a, 0xf2ead8)[k % 2], .4), seg=8, rings=6) for k in range(18)]
@sprite('applight', 30, el=3)
def applight(i): tube('p', [(0, 0, 0), (0, 0, 2.2)], .05, P(0xf2842a), seg=6); [sphere('l', (dx, 0, 2.3), .12, LIT(0xffffff, 2, 1), seg=8, rings=6) for dx in (-.3, 0, .3)]; tube('b', [(-.3, 0, 2.2), (.3, 0, 2.2)], .04, P(0xf2842a), seg=5)
@sprite('hawk', 30, el=0)
def hawk(i): b = P(0x5a4028, .9); sphere('b', (0, 0, .55), (.14, .1, .30), b, seg=10, rings=8); [mesh_obj('w', [(0, 0, .75), (s*.8, 0, 1.0), (s*1.35, 0, .72), (s*.75, 0, .62), (0, 0, .42)], [(0, 1, 2, 3, 4)], b) for s in (-1, 1)]; sphere('h', (0, -.03, .88), .09, P(0xe8dcc0), seg=8, rings=6)
@sprite('mast', 22, el=0)
def mast(i): tube('p', [(0, 0, 0), (0, 0, 7)], .08, P(0x9aa4a0, .5), seg=6); tube('a', [(0, 0, 6.4), (-2.0, 0, 6.6)], .05, P(0x9aa4a0), seg=5); tube('b', [(0, 0, 5.2), (-1.9, 0, 6.5)], .04, P(0x9aa4a0), seg=5); lathe('i', [(.05, 0), (.10, .1), (.05, .2)], P(0x8a5a3a), seg=8, c=(-2.0, 0, 6.2))
@sprite('boardwalk', 13, el=3)
def boardwalk(i): """高美濕地"""; w = P(0x9a7a54, .8); box('d', (0, 0, 1.6), (24, 1.8, .16), w); [tube('p', [(x, y, 0), (x, y, 1.6)], .09, w, seg=5) for x in range(-11, 13, 2) for y in (-.8, .8)]; [tube('r', [(-12, -.9, z), (12, -.9, z)], .06, w, seg=5) for z in (2.2, 2.7)]; [tube('rp', [(x, -.9, 1.6), (x, -.9, 2.7)], .06, w, seg=5) for x in range(-12, 13, 2)]; q = random.Random(2); [human(q, x, 0, q.choice((1.5, -1.5)), 'walk', k) for k, x in enumerate((-9, -7.4, -3, 1, 2.2, 6.6, 9))]
# ---------------------------------------------------------------- signs of the road
def green(lines, w, h, base=0x0e7a48): box('b', (0, .03, h/2), (w, .06, h), P(base, .5), bevel=.03); box('l', (0, -.01, h/2), (w-.14, .02, h-.14), P(0xf4f4f0)); box('b2', (0, -.025, h/2), (w-.22, .02, h-.22), P(base, .5)); [TX(s, (x, -.045, z), sz, P(c), align=al, extrude=.003) for s, x, z, sz, c, al in lines]
@sprite('chev', 30, n=2, el=0, collide=.3)
def chev(i):
    s = 1 if i else -1; [tube('p', [(x, .08, 0), (x, .08, 1.5)], .04, P(0x9aa0a6), seg=6) for x in (-.4, .4)]; box('b', (0, 0, 1.55), (1.3, .05, 1.5), P(0xf4c41e, .5, emit=0xf4c41e, estr=.12, idc=(0, 0, .35)), bevel=.03); mesh_obj('c', [(-s*.32, -.04, 2.18), (s*.08, -.04, 2.18), (s*.45, -.04, 1.55), (s*.08, -.04, .92), (-s*.32, -.04, .92), (s*.05, -.04, 1.55)], [(0, 1, 2, 5), (5, 2, 3, 4)], P(0x141418))
@sprite('curve', 32, n=2, el=0, collide=.1)
def curve(i):
    s = 1 if i else -1; tube('p', [(0, .06, 0), (0, .06, 2.2)], .045, P(0x9aa0a6), seg=6); v = [(0, 0, 3.35), (.86, 0, 1.95), (-.86, 0, 1.95)]; mesh_obj('t', v, [(0, 1, 2)], P(0xd8242a, .5)); mesh_obj('t2', [(0, -.02, 3.08), (.62, -.02, 2.07), (-.62, -.02, 2.07)], [(0, 1, 2)], P(0xf6f4ec, .5)); tube('a', [(-s*.18, -.05, 2.12), (-s*.18, -.05, 2.36), (s*.02, -.05, 2.50), (s*.16, -.05, 2.62)], .055, P(0x141418), seg=6); mesh_obj('ah', [(s*.10, -.05, 2.78), (s*.32, -.05, 2.70), (s*.24, -.05, 2.52)], [(0, 1, 2)], P(0x141418))
@sprite('post', 40, el=0, collide=0)
def post(i): box('p', (0, 0, .46), (.13, .09, .92), P(0xf6f6f2, .5), bevel=.02); box('b', (0, -.01, .66), (.14, .09, .16), P(0x16161a)); box('r', (0, -.05, .80), (.09, .02, .10), LIT(0xff3a2a, .35, .5), bevel=.01)
@sprite('sign_fenggang', 24, el=0)
def sign_fenggang(i): [tube('p', [(x, .1, 0), (x, .1, 4.2)], .08, P(0x9aa0a6), seg=6) for x in (-1.5, 1.5)]; e = list(bpy.data.objects); green([('↖ 台9 台東', 0, 1.62, .52, 0xffffff, 'CENTER'), ('↗ 台26 墾丁', 0, .78, .52, 0xffffff, 'CENTER')], 4.2, 2.4); [setattr(o.location, 'z', o.location.z+3.0) for o in bpy.data.objects if o not in e]
@sprite('sign_aquarium', 24, el=0)
def sign_aquarium(i): [tube('p', [(x, .1, 0), (x, .1, 2.4)], .07, P(0x9aa0a6), seg=6) for x in (-1.2, 1.2)]; e = list(bpy.data.objects); green([('海生館 →', 0, .92, .62, 0xffffff, 'CENTER')], 3.4, 1.7, 0x7a4a24); [setattr(o.location, 'z', o.location.z+2.2) for o in bpy.data.objects if o not in e]
@sprite('pillar', 22, n=3, el=0, collide=.5)
def pillar(i):
    """one leg of an arch: 1.2 x 10.5"""
    c = (0x1a3ab8, 0xf2782a, 0xd8242a)[i]; box('p', (0, .2, 4.4), (1.2, .5, 8.8), P(c, .5), bevel=.05); [box('w', (0, -.07, .9+k*1.7), (1.22, .04, .5), P(0xf6f4ec)) for k in range(5)]; [TX(('GO', 'CP', 'GOAL')[i], (0, -.10, .9+k*1.7), .40, P(c)) for k in range(5)]; box('b', (0, .1, .25), (1.9, 1.2, .5), P(0x6a6a70), bevel=.05)
@sprite('banner', 13, n=3, el=0, wall=1, flat=1)
def banner(i):
    """across the road, 18 x 1.9 m, stretched to fit"""
    c, t, k = ((0x1a3ab8, '衝向寶島', 'START'), (0xf2782a, '檢查站', 'CHECKPOINT'), (0xd8242a, '終點', 'GOAL'))[i]; box('b', (0, 0, .95), (18, .1, 1.9), P(c, .5, emit=c, estr=.1, idc=(0, 0, .5))); [box('e', (0, -.06, z), (18, .04, .12), P(0xf6f4ec)) for z in (.1, 1.8)]; [box('ck', (s*(8.7-.38*j), -.07, .95+dz), (.38, .02, .38), P((0x101014, 0xf6f4ec)[(j+m) % 2])) for s in (-1, 1) for j in range(4) for m, dz in enumerate((-.57, -.19, .19, .57))]; TX(k, (-2.6 if i else -2.4, -.09, .95), 1.35, LIT(0xffffff, .5, .9)); TX(t, (4.0, -.09, .95), 1.25, LIT(0xffe85a, .5, .9))
@sprite('flag', 26, n=4, el=0, sway=1)
def flag(i):
    c = (0xd8242a, 0x1a58b8, 0xf2c21a, 0x18a07a)[i]; tube('p', [(0, 0, 0), (0, 0, 5.6)], .035, P(0xe8e8e4), seg=6); V = []; n = 10; [V.extend([(1.1*k/n, .10*math.sin(k*.9), 5.5-.05*k), (1.1*k/n, .10*math.sin(k*.9+.5), 2.2+.03*k)]) for k in range(n+1)]; mesh_obj('f', V, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(n)], P(c, .8), smooth=True); [TX(ch, (.52, -.14, 4.8-k*.80), .62, P(0xffffff if i != 2 else 0xb0141c)) for k, ch in enumerate(('加油', '寶島', '衝啊', '順風')[i])]
@sprite('billboard', 17, n=8, el=1, collide=.08)
def billboard(i):
    """the big hoardings by the road"""
    s, t, c, d = (('南國汽水', '透心涼', 0x1a8ad8, 0xffffff), ('黑鮪魚季', '東港', 0xe8542a, 0xffe85a), ('愛文芒果', '枋山直送', 0x2a9a4a, 0xffd83a), ('墾丁音樂季', 'SUMMER', 0xe83a7a, 0xffffff), ('恆星機車', '省油', 0x5a3ab8, 0xffe85a), ('海景民宿', '有空房', 0x18486a, 0xffffff), ('寶島電鍋', '用三代', 0xd8242a, 0xffffff), ('土窯雞', '前方 500m', 0x7a4424, 0xffd83a))[i]; [tube('p', [(x, .4, 0), (x, .4, 3)], .16, P(0x7a8088), seg=8) for x in (-3.6, 3.6)]; [tube('x', [(-3.6, .5, .5), (3.6, .5, 2.8)], .06, P(0x7a8088), seg=5)]; box('b', (0, .1, 5.0), (11, .3, 4.6), P(0xe8e8e4, .5), bevel=.05); box('f', (0, -.08, 5.0), (10.6, .04, 4.2), P(c, .6, emit=c, estr=.08, idc=(0, 0, .5))); lathe('s', [(0, .02), (1.5, .02)], P(d, .6), seg=32, axis='Y', c=(3.5, -.12, 4.7)); TX(s, (-1.2, -.14, 5.75), min(1.5, 7.2/len(s)), P(d if d != 0xffffff else 0xffffff)); TX(t, (-1.6, -.14, 4.05), .95, P(0xffffff)); [box('lp', (x, -.9, 7.6), (.5, .2, .12), P(0x3a3e44)) for x in (-3.6, 0, 3.6)]; [tube('la', [(x, .1, 7.3), (x, -.9, 7.65)], .04, P(0x3a3e44), seg=4) for x in (-3.6, 0, 3.6)]
    ic = {0: lambda: lathe('bt', [(.5, 0), (.5, 1.6), (.2, 2.2), (.2, 2.6), (0, 2.6)], P(0x2a9a5a, .2, coat=1), seg=18, c=(3.5, -.6, 3.4)), 1: lambda: sphere('fs', (3.5, -.3, 4.7), (1.3, .2, .6), P(0x1c3a68, .2, coat=1)), 2: lambda: sphere('mg', (3.5, -.3, 4.7), (.9, .3, 1.1), P(0xf2842a, .3, coat=1)), 7: lambda: sphere('ck', (3.5, -.3, 4.6), (1.0, .3, .8), P(0xc8743a, .3, coat=1))}.get(i); ic and ic()
# ---------------------------------------------------------------- 廟會
@sprite('marchers', 34, n=4, el=3)
def marchers(i):
    q = random.Random(i+50); f = [0xf2c21a, 0xd8302a, 0xe8782a, 0x2a8a5a][i]
    for k in range(3): r, o = human(q, (k-1)*.85, .15*(k % 2), 0, 'walk', k); lathe('v', [(.19, .0), (.20, .40), (.12, .5)], P(f, .8), seg=16, c=(0, 0, 0), parent=r).scale = (1, .7, 1); lathe('h', [(.32, -.02), (.14, .1), (0, .22)], P(0xe8c88a, .9), seg=20, c=(0, .0, .76), parent=r)
    if i % 2 == 0: tube('p', [(1.35, 0, .6), (1.4, .1, 3.6)], .025, P(0xb8a070), seg=5); mesh_obj('fl', [(1.4, .1, 3.5), (.4, .05, 3.3), (.45, .0, 2.1), (1.38, .08, 2.2)], [(0, 1, 2, 3)], P(f)); TX('令', (.9, -.02, 2.8), .75, P(0xffffff if i else 0xb0141c))
@sprite('palanquin', 32, el=3)
def palanquin(i):
    g = P(0xe8b03a, .3, metal=.5); r = P(0xc8281e, .5); box('b', (0, 0, 1.6), (1.5, 1.4, 1.5), r, bevel=.04); box('w', (0, -.72, 1.6), (.95, .05, .95), P(0x4a1410)); [box('t', (0, -.74, z), (1.52, .06, .14), g) for z in (.92, 2.28)]; [box('t', (s*.68, -.74, 1.6), (.14, .06, 1.4), g) for s in (-1, 1)]; sphere('m', (0, -.78, 1.55), (.20, .06, .30), P(0xe85a9a)); sphere('mh', (0, -.82, 1.92), .11, P(0x4a3428)); swallow(2.2, 1.9, 3.3, .6, 0xf2b01a, k=.45); [tube('p', [(s*.95, -1.6, .95), (s*.95, 1.6, .95)], .05, P(0x7a4a24), seg=6) for s in (-1, 1)]; q = random.Random(8); [human(q, s*1.05, y, 0, 'walk', j) for j, (s, y) in enumerate(((-1, -1.1), (1, -1.1), (-1, 1.1), (1, 1.1)))]; lantern(-.6, -.9, 2.3, .15); lantern(.6, -.9, 2.3, .15)
@sprite('drumcart', 34, el=3)
def drumcart(i): lathe('d', [(0, -.35), (.55, -.35), (.66, 0), (.55, .35), (0, .35)], P(0xc8281e, .4, coat=.5), seg=24, axis='Y', c=(0, 0, 1.35)); lathe('dh', [(0, .02), (.52, .02)], P(0xf0e4c8), seg=24, axis='Y', c=(0, -.36, 1.35)); box('c', (0, 0, .6), (1.4, .9, .14), P(0x7a4a24)); [lathe('w', [(.34, -.05), (.38, 0), (.34, .05), (0, 0)], P(0x3a2414), seg=16, axis='X', c=(s*.75, 0, .38)) for s in (-1, 1)]; q = random.Random(4); r, o = human(q, -1.0, .1, -.9, 'cheer'); lathe('g', [(0, .02), (.34, .03), (.36, 0)], P(0xe8b03a, .25, metal=.8), seg=20, axis='Y', c=(1.05, -.1, 1.5)); human(q, 1.1, .35, .5, 'walk'); swallow(2.0, 1.2, 2.7, .3, 0xf2b01a, k=.35, orn=False); [tube('po', [(s*.7, 0, .6), (s*.7, 0, 2.4)], .04, P(0x7a4a24), seg=5) for s in (-1, 1)]
# ---------------------------------------------------------------- slow ones on wheels
@sprite('skater', 40, n=2, el=3)
def skater(i): q = random.Random(i+90); r, o = human(q, 0, 0, 0, 'walk', i); r.location.z += .10; [box('w', (s*.10, .1, .06), (.05, .34, .10), P((0xf2c21a, 0x3ab0e8)[i]), bevel=.02) for s in (-1, 1)] if i == 0 else box('bd', (0, .1, .08), (.26, .9, .05), P(0xe85a3a), bevel=.02)
if __name__ == '__main__': main('marks')
