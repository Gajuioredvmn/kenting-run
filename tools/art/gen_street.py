"""The street: fronts of townhouses with their arcades, shops, signs, towers, stalls, people, street furniture.
Names starting with t_ are flat textures laid on planes beside the road; the rest stand up as cards."""
from spr import *
from crew import person, limb, SK
FLAT = dict(el=0, flat=1)
LIT = lambda c, e=.6, b=1.0: mat(f'lit{c:06x}{int(b*100)}', c, rough=.4, emit=c, estr=e, idc=(0, 0, b))
def P(c, r=.6, **k): return mat(f'p{c:06x}{int(r*100)}', c, rough=r, **k)
SC = [(0xd8242a, 0xffffff), (0xf4c41e, 0xb0141c), (0x1a58b8, 0xffffff), (0x18884a, 0xfff6c0), (0xf6f4ec, 0xd8242a), (0xe8541c, 0xffffff), (0x6a2a8a, 0xffe060), (0xf6f4ec, 0x1a4aa8), (0x1c1c2a, 0xf4c41e), (0x1a9a98, 0xffffff), (0xf2a0b8, 0x8a1a3a)]
SHOPS = ['阿財牛肉麵', '港都冰城', '檳榔', '機車行', '老牌肉圓', '早餐店', '自助餐', '五金行', '大藥局', '海鮮粥', '木瓜牛奶', '豆花', '水電行', '輪胎', '眼鏡行', '洗衣店', '鍋貼', '鴨肉飯', '彩券行', '金飾', '電器行', '漁具', '書局', '理髮']
WALL = [('tile', 0xe6ddcc, 0xd8cdb8), ('tile', 0xd8b8a4, 0xc8a690), ('tile', 0xb8c4bc, 0xa8b4ac), ('mosaic', 0xdedfe0, 0xc8ccd0), ('mosaic', 0xb4c8d4, 0xa0b6c4), ('brick', 0xb0563e, 0x9a4632), ('paint', 0xe8d8a8, 0), ('paint', 0xc8d8cc, 0), ('tile', 0xc8a070, 0xb88e60), ('paint', 0xd8c0c4, 0)]
def wallmat(k):
    t, a, b = WALL[k % len(WALL)]; n = f'wall{k % len(WALL)}'
    if t == 'tile': return mat(n, a, rough=.45, brick=dict(c2=b, m=0x9a9284, w=.23, h=.075, ms=.007), noise=(.10, .8))
    if t == 'mosaic': return mat(n, a, rough=.35, brick=dict(c2=b, m=0xa8a8a4, w=.10, h=.10, ms=.008), noise=(.10, .8))
    if t == 'brick': return mat(n, a, rough=.85, brick=dict(c2=b, m=0x8a7a6a, w=.24, h=.08, ms=.010), noise=(.14, 1.2))
    return mat(n, a, rough=.8, noise=(.13, 1.1), bump=(.2, 20, .02))
def stain(x, z, w, h, a=.22):
    a *= .6
    """a dark run of rain under a ledge"""
    o = mesh_obj('st', [(x-w/2, -.012, z-h), (x+w/2*.7, -.012, z-h*.8), (x+w/2, -.012, z), (x-w/2, -.012, z)], [(0, 1, 2, 3)], mat('stain', 0x2a2620, rough=1, alpha=a)); return o
def window(q, x, z, w, h, kind, lit=True):
    y = .0; fr = P(0xc8ccd0, .35, metal=.5) if q.random() < .7 else P(0x4a4038, .5); hole = mat('wh', 0x1a2230, rough=.3)
    box('wh', (x, -.004, z), (w, .02, h), hole); g = mat('glw', 0x5a7e9c, rough=.08, coat=1, idc=(0, 0, q.choice((0, 0, .35, .6)) if lit else 0)) if False else mat(f'glw{q.randrange(4)}', (0x4e7290, 0x5e88a6, 0x46647e, 0x6a90a8)[q.randrange(4)], rough=.08, coat=1, idc=(0, 0, (0, .30, .55, .8)[q.randrange(4)]))
    n = 2 if w < 1.8 else 4
    for i in range(n): cx = x-w/2+w*(i+.5)/n; box('gl', (cx, -.022-.008*(i % 2), z), (w/n-.03, .016, h-.05), g)
    if q.random() < .55: box('cur', (x-w*.22*q.choice((-1, 1)), -.040, z+.02), (w*.42, .008, h-.12), P(q.choice((0xe8d8b8, 0xd8b0a0, 0xb8d0c0, 0xd0c0e0)), .9))
    for i in range(n+1): box('mu', (x-w/2+w*i/n, -.035, z), (.045, .07, h), fr)
    for s in (-1, 1): box('mh', (x, -.035, z+s*h/2), (w+.06, .08, .05), fr)
    box('sill', (x, -.07, z-h/2-.05), (w+.2, .18, .06), P(0xb8b2a6, .8)); stain(x-w*.35, z-h/2-.06, .10, q.uniform(.4, .9)); stain(x+w*.4, z-h/2-.06, .07, q.uniform(.3, .8))
    if kind == 'grille':
        c = P(q.choice((0xd8dadc, 0xe8e4d8, 0x5a7a5a, 0x3a4a5a)), .45, metal=.3); d = .42
        for i in range(int(w/.16)+1): xx = x-w/2-.06+(w+.12)*i/int(w/.16); tube('g', [(xx, 0, z+h/2+.1), (xx, -d, z+h/2+.1), (xx, -d, z-h/2-.1), (xx, 0, z-h/2-.1)], .011, c, seg=4)
        for j in range(4): zz = z-h/2-.1+(h+.2)*j/3; tube('g', [(x-w/2-.06, 0, zz), (x-w/2-.06, -d, zz), (x+w/2+.06, -d, zz), (x+w/2+.06, 0, zz)], .013, c, seg=4)
        if q.random() < .5: [tube('gf', [(x+dx+math.cos(a)*.18, -d-.01, z+.1+math.sin(a)*.18) for a in [k*math.pi/8 for k in range(17)]], .010, c, seg=4) for dx in (-w*.25, w*.25)]
        if q.random() < .75:
            for i in range(q.randint(2, 5)): px = x+q.uniform(-.42, .42)*w; cyl('pt', (px, -d+.14, z-h/2+.02), .09, .17, P(0xa8542e, .8), r2=.11, seg=12); sphere('pl', (px, -d+.12, z-h/2+.24), (.17, .15, .17), mat('ppl', 0x3a8a34, rough=.7, noise=(.35, 20), bump=(1, 25, .06)), seg=10, rings=8)
    if kind == 'balcony':
        box('fl', (x, -.55, z-h/2-.34), (w+1.0, 1.1, .16), P(0xc4beb2, .8)); c = P(q.choice((0xe8e8e4, 0x4a5a6a, 0xb86a3a)), .5)
        for i in range(int((w+1)/.13)): tube('b', [(x-w/2-.5+(w+1)*i/int((w+1)/.13), -1.05, z-h/2-.26), (x-w/2-.5+(w+1)*i/int((w+1)/.13), -1.05, z-h/2+.62)], .012, c, seg=4)
        box('hr', (x, -1.05, z-h/2+.64), (w+1.02, .07, .06), c); tube('pole', [(x-w/2-.3, -.7, z+h/2+.1), (x+w/2+.3, -.7, z+h/2+.1)], .014, P(0xc8ccd0, .4), seg=5)
        px = x-w/2-.2
        while px < x+w/2+.1: lw, lh = q.uniform(.28, .5), q.uniform(.45, .9); box('ln', (px+lw/2, -.7, z+h/2+.08-lh/2), (lw, .02, lh), P(q.choice((0xffffff, 0xd84a4a, 0x4a7ad8, 0xf2d24a, 0xf27aa8, 0x6ac04a, 0x3a3a4a)), .9)); px += lw+q.uniform(.04, .2)
def ac(q, x, z):
    box('ac', (x, -.22, z), (.72, .34, .46), P(0xe6e4dc, .6), bevel=.03); lathe('fan', [(.02, .02), (.17, .0), (.18, .02)], P(0x5a5a56, .6), seg=20, axis='Y', c=(x-.10, -.40, z)); [box('fb', (x-.10, -.405, z-.14+k*.07), (.34, .01, .015), P(0x8a8a84, .6)) for k in range(5)]
    [box('br', (x+d, -.2, z-.27), (.04, .40, .05), P(0x6a6a64, .7)) for d in (-.26, .26)]; tube('dr', [(x+.3, -.06, z-.2), (x+.32, -.03, z-.9)], .015, P(0xd8d8d0, .6), seg=5); stain(x+.32, z-.4, .14, 1.5, .3)
FW = [5.0, 4.6, 5.4, 6.0, 5.0, 4.8, 5.6, 5.0, 6.2, 5.0, 4.6, 5.4]
FN = [3, 2, 3, 4, 2, 3, 2, 4, 3, 2, 3, 3]
@sprite('t_fac', 30, n=12, wall=1, **FLAT)
def t_fac(i):
    """the floors above the arcade, z = 0 at the arcade's ceiling"""
    q = random.Random(i*7+1); W, N = FW[i], FN[i]; w = wallmat(i); fh = 3.2; H = N*fh+.6; box('w', (0, .2, H/2), (W, .4, H), w); ledge = P(0xbab4a8, .85)
    style = i % 4
    for f in range(N):
        z0 = f*fh; box('lg', (0, -.08, z0+.02), (W+.02, .24, .16), ledge); k = 'grille' if q.random() < .62 else 'balcony' if q.random() < .5 else 'plain'
        if style == 0 or W > 5.8: [window(q, sx*W*.245, z0+1.75, W*.36, 1.35, k if k != 'balcony' else 'grille') for sx in (-1, 1)]
        else: window(q, 0, z0+1.75, W*.66, 1.45, k)
        if q.random() < .75: ac(q, q.choice((-1, 1))*(W/2-.45), z0+.62)
        for s in (-1, 1): stain(s*(W/2-.12), z0+fh, .12, q.uniform(.8, 2.4), .16)
    box('pp', (0, -.02, H-.05), (W+.04, .5, .14), ledge); tube('dp', [(W/2-.08, -.06, 0), (W/2-.08, -.06, H)], .045, P(0x9aa0a0, .6), seg=6)
    # what stands on the roof: a tin shed, a steel tank on legs, an aerial
    if i % 3 != 2: c = (0x2a78c0, 0x3a9a6a, 0xb8c0c8, 0xa8583a)[i % 4]; sw = W*q.uniform(.55, .9); sh = mat(f'tin{c:06x}', c, rough=.5, stripes=dict(axis=0, per=.16, d=.9), noise=(.12, 2)); x0 = q.uniform(-.1, .1)*W; box('sd', (x0, .6, H+1.05), (sw, 1.0, 2.1), sh); r = box('rf', (x0, .2, H+2.16), (sw+.4, 2.2, .06), sh, rot=(.12, 0, 0)); box('swd', (x0-sw*.2, .08, H+1.2), (sw*.35, .06, .8), mat('glw1', 0x5e88a6, rough=.08, coat=1, idc=(0, 0, .30)))
    if i % 2 == 0: x0 = q.choice((-1, 1))*W*.28; st = P(0xd4d8dc, .22, metal=.9); lathe('tk', [(0, 0), (.50, 0), (.55, .1), (.55, 1.05), (.42, 1.25), (.1, 1.32), (0, 1.34)], st, seg=24, c=(x0, .3, H+2.5 if i % 3 != 2 else H+.7)); [tube('lg', [(x0+dx, .3, H), (x0+dx*.9, .3, H+2.5 if i % 3 != 2 else H+.7)], .03, P(0x7a8088, .6), seg=5) for dx in (-.42, .42)]
    if q.random() < .6: x0 = q.uniform(-.4, .4)*W; tube('an', [(x0, 0, H), (x0, 0, H+2.6)], .02, P(0x9a9ea4, .4), seg=5); [tube('a2', [(x0-.45+.05*k, 0, H+2.5-.16*k), (x0+.45-.05*k, 0, H+2.5-.16*k)], .010, P(0x9a9ea4, .4), seg=4) for k in range(5)]
GOODS = [0xd84a4a, 0x4a8ad8, 0xf2c24a, 0x6ac04a, 0xf2f2ee, 0xe88a3a, 0xb05ac0]
@sprite('t_shop', 34, n=14, wall=1, **FLAT)
def t_shop(i):
    """a shop's open front at the back of the arcade: 5 m wide, 3.3 m high"""
    q = random.Random(i*13+5); W, H = 5.0, 3.3; box('bk', (0, 2.6, H/2), (W, .1, H), P(0xe8dcc0, .9, emit=0xffe8b0, estr=.35, idc=(0, 0, .8))); box('fl', (0, 1.3, 0), (W, 2.6, .06), P(0xb8b0a0, .5)); box('cl', (0, 1.3, H-.35), (W, 2.6, .08), P(0xd8d4c8, .9)); [box('tb', (x, 1.2, H-.42), (1.3, .10, .05), LIT(0xfff8e0, 2.2, 1)) for x in (-1.2, 1.2)]
    box('lt', (0, .06, H-.2), (W, .16, .42), P(0x8a8478, .7)); [box('sd', (s*(W/2-.10), .4, H/2), (.20, .9, H), wallmat(i+2)) for s in (-1, 1)]
    k = i % 7
    def shelf(x, y, z, w, n=1): box('sh', (x, y, z), (w, .36, .04), P(0x8a6a44, .7)); a = x-w/2+.06; [None for _ in ()]; 
    if k in (0, 3):   # groceries, hardware: shelves full to the ceiling, crates on the floor
        for z in (.75, 1.25, 1.75, 2.25):
            shelf(0, 2.2, z, 4.4); a = -2.15
            while a < 2.1: w = q.uniform(.09, .2); h = q.uniform(.16, .36); box('g', (a+w/2, 2.12, z+.02+h/2), (w, .2, h), P(q.choice(GOODS), .5)); a += w+.015
        for x in (-1.6, -.6, .5, 1.5): c = q.choice(((0xe84a3a, 0x8a5a30), (0xf2a01a, 0x3a7a3a), (0x6ab04a, 0x8a5a30), (0xf2d23a, 0xb84a2a))); box('cr', (x, .5, .32), (.86, .6, .40), P(c[1], .7), bevel=.02, rot=(.25, 0, 0)); [sphere('f', (x+q.uniform(-.34, .34), .34+q.uniform(-.1, .2), .56+q.uniform(-.03, .05)), .075, P(c[0], .5), seg=10, rings=6) for _ in range(26)]
    if k == 1:   # noodle shop: steam table and stools
        box('ct', (-1.3, .5, .55), (1.9, .7, 1.1), P(0xd0d4d8, .25, metal=.8), bevel=.02); [lathe('pot', [(.20, 0), (.22, .02), (.22, .34), (.24, .36)], P(0xb8bcc2, .25, metal=.8), seg=20, c=(-1.8+j*.55, .4, 1.1)) for j in range(3)]; box('gs', (-1.3, .2, 1.45), (1.8, .03, .55), mat('gsg', 0xbfe0f0, rough=.05, alpha=.3))
        for x in (.5, 1.6): box('tbt', (x, .9, .76), (.9, .8, .05), P(0xd8c8a8, .3), bevel=.02); box('tbl', (x, .9, .38), (.08, .08, .74), P(0x9a9ea4, .4)); [cyl('sl', (x+dx, .45, .42), .16, .06, P(0xd8202a, .3), seg=16) for dx in (-.3, .3)]
        box('mn', (.6, 2.5, 2.0), (2.4, .05, .7), P(0xd8202a, .6)); [text('m', '麵飯湯冰'[j], (-.3+j*.6, 2.46, 2.0), .42, P(0xffe060, .6)) for j in range(4)]
    if k == 2:   # scooter shop
        for j, x in enumerate((-1.6, -.55, .5, 1.55)):
            from traffic import scooterbody, tm; scooterbody(tm(), (x, .3, .02), P((0xd8202a, 0xf2f2ee, 0x2a5ad0, 0xf2c21a)[j], .25, coat=1), rz=.25)
        [lathe('ty', [(.18, -.05), (.26, -.05), (.28, 0), (.26, .05), (.18, .05)], P(0x1a1a1e, .8), seg=20, axis='Y', c=(-1.9+j*.62, 2.3, 2.2+.1*(j % 2))) for j in range(7)]
    if k == 4:   # roller door half down
        rd = mat('rd', 0xb4b8be, rough=.4, metal=.5, stripes=dict(axis=2, per=.11, d=.9)); box('rdr', (0, .5, 2.05), (4.6, .06, 1.9), rd); box('tb', (-.8, 1.2, .5), (1.6, .8, 1.0), P(0x9a7a54, .6), bevel=.02); [box('bx', (1.2+q.uniform(-.5, .5), 1.0+j*.1, .2+j*.36), (.6, .5, .34), P(0xc89a5a, .8)) for j in range(3)]
    if k == 5:   # clothes or books, glass front
        box('gf', (0, .3, 1.45), (4.5, .04, 2.5), mat('gfg', 0xa8d0e4, rough=.03, coat=1, alpha=.22)); [box('gm', (x, .28, 1.45), (.06, .08, 2.6), P(0xc8ccd0, .3, metal=.6)) for x in (-2.2, -1.1, 0, 1.1, 2.2)]
        for x in (-1.6, 1.6): lathe('mq', [(.0, 0), (.12, .02), (.05, .1), (.05, .8), (.20, .95), (.16, 1.25), (.22, 1.55), (.06, 1.66), (.06, 1.72), (.10, 1.85), (0, 1.98)], P(q.choice((0xe85a7a, 0x4a8ad8, 0xf2c24a)), .8), seg=18, c=(x, 1.0, .1))
        for z in (.9, 1.5, 2.1): shelf(0, 2.3, z, 1.9); [box('bk', (-.9+j*.09, 2.2, z+.15), (.07, .2, .26), P(q.choice(GOODS), .6)) for j in range(20)]
    if k == 6:   # ice and fruit
        for j in range(3): box('st', (0, .5+j*.35, .45+j*.35), (4.3, .36, .06), P(0x3a8a5a, .7)); [sphere('f', (-2.05+m*.17, .45+j*.35, .56+j*.35), .085, P((0xf2a01a, 0xd8302a, 0x8ac04a, 0xf2d23a, 0x7a3a8a)[(m//5+j) % 5], .4, coat=.3), seg=10, rings=8) for m in range(25)]
        box('mc', (1.6, 1.6, 1.0), (.8, .5, 1.7), P(0xf2f2ee, .4), bevel=.04); text('ic', '冰', (1.6, 1.32, 1.5), .6, P(0x1a6ad0, .6)); [tube('bl', [(x, 1.6, 2.7), (x, 1.6, 2.4)], .01, P(0x3a3a3a), seg=4) for x in (-1.4, 0)]; [sphere('bu', (x, 1.6, 2.34), .09, LIT(0xfff0c0, 3), seg=12, rings=8) for x in (-1.4, 0)]
@sprite('t_hsign', 36, n=24, wall=1, **FLAT)
def t_hsign(i):
    """the board over the shop: 4.8 x 1.15 m"""
    a, b = SC[(i*5+2) % len(SC)]; s = SHOPS[i]; W, H = 4.8, 1.15; box('b', (0, .1, H/2), (W, .2, H), P(0x8a8e94, .5), bevel=.02); box('f', (0, -.01, H/2), (W-.10, .04, H-.10), LIT(a, .22, .75)); n = len(s); size = min(.98, (W-.7)/n*1.02); m = LIT(b, .45, 1)
    if i % 3 == 0: box('ln', (0, -.035, .12), (W-.3, .01, .035), m); box('ln', (0, -.035, H-.12), (W-.3, .01, .035), m); size *= .86
    text('t', s, (0, -.04, H/2-.01), size, m, extrude=.004); 
    if i % 4 == 1: [sphere('dot', (sx*(W/2-.28), -.03, H/2), (.15, .02, .15), m, seg=16, rings=8) for sx in (-1, 1)]
VS = ['牛肉麵', '冰', '檳榔', '旅社', '卡拉OK', '海產', '中藥', '機車', '電影院', '撞球', '便當', '眼鏡', '當鋪', '鎖印', '麻辣鍋', '茶', '五金', '書局', '鐘錶', '藥局', '紅茶', '冰果室', '診所', '柑仔店']
@sprite('vsign', 40, n=24, el=0)
def vsign(i):
    """a light box hung out over the pavement, facing the traffic"""
    s = VS[i]; a, b = SC[(i*3+1) % len(SC)]; n = len(s); w = .98 if n < 4 else .86; h = .50+n*(w*.90); 
    if i == 1 or i == 15: w, h = 1.35, 1.35
    m = LIT(b, .5, 1); f = LIT(a, .25, .8); box('b', (0, .1, h/2), (w+.10, .22, h+.10), P(0xd0d4d8, .4, metal=.5), bevel=.03)
    if i in (1, 15): lathe('f', [(0, .03), (w/2, .03), (w/2, -.02)], f, seg=36, axis='Y', c=(0, -.02, h/2)); text('t', s, (0, -.06, h/2), 1.0, m, extrude=.004)
    else:
        box('f', (0, -.02, h/2), (w, .03, h), f)
        for k, c in enumerate(s): text('t', c, (0, -.045, h-.25-w*.90*(k+.5)+.0), w*.86, m, extrude=.004)
    [tube('br', [(sx*.4, .1, h+.02), (sx*.4, .1, h+.4)], .02, P(0x5a5e64, .5), seg=5) for sx in ()]
NE = [('墾丁', 0xff3aa8), ('夜市', 0x3af0ff), ('海產', 0xffe03a), ('冰店', 0x7aff5a), ('酒吧', 0xff7a3a), ('民宿', 0xc87aff), ('KTV', 0xff5a7a), ('衝浪', 0x5ac8ff)]
@sprite('neon', 40, n=8, el=0)
def neon(i):
    s, c = NE[i]; w, h = 1.15, .4+1.05*len(s) if i != 6 else 3.2; m = LIT(c, 2.6, 1); box('b', (0, .1, h/2), (w, .16, h), P(0x17131f, .5), bevel=.04)
    for k, ch in enumerate(s): text('t', ch, (0, -.01, h-.3-1.0*(k+.42)), .98, m, extrude=.02)
    e = w/2-.06; tube('fr', [(-e, -.0, .06), (e, -.0, .06), (e, 0, h-.06), (-e, 0, h-.06)], .022, LIT(0xffffff if i % 2 else 0xff4ab8, 2.2, 1), closed=True, seg=6)
@sprite('t_side', 24, n=5, wall=1, **FLAT)
def t_side(i):
    """the blank end wall of a row: 9 x 17 m"""
    q = random.Random(i+40); w = wallmat((3, 6, 7, 9, 0)[i]) if i != 1 else mat('cem', 0xa8a298, rough=.95, noise=(.2, .7), bump=(.3, 6, .03)); box('w', (0, .2, 8.5), (9, .4, 17), w)
    for f in range(1, 5):
        if i in (0, 3) and f in (2, 3): continue
        if q.random() < .7: window(q, q.uniform(-2.5, 2.5), 1.4+f*3.2, 1.0, .9, 'plain')
        if q.random() < .5: ac(q, q.uniform(-3, 3), f*3.2+.6)
    tube('p', [(-3.6, -.08, 0), (-3.6, -.08, 17)], .07, P(0x8a9090, .6), seg=6); tube('p', [(3.2, -.08, 0), (3.2, -.08, 12), (1.2, -.08, 13.5)], .06, P(0xb8a890, .6), seg=6)
    for k in range(16): stain(q.uniform(-4.4, 4.4), q.uniform(6, 17), q.uniform(.1, .5), q.uniform(1.5, 6), q.uniform(.08, .2))
    if i in (0, 3): c, d = ((0xe8c82a, 0xb8202a), (0x2a7ac0, 0xffffff))[i == 3]; box('ad', (0, -.02, 9), (6.4, .05, 4.2), P(c, .8, noise=(.12, 1))); text('at', ('南國汽水', '寶島電鍋')[i == 3], (0, -.05, 9.7), 1.45, P(d, .8)); text('at2', ('透心涼', '用三代')[i == 3], (0, -.05, 7.9), .95, P(d, .8))
@sprite('t_pier', 34, n=5, wall=1, **FLAT)
def t_pier(i):
    """one pillar of the arcade, .62 m wide, with what people stick on pillars"""
    q = random.Random(i+9); box('p', (0, .1, 1.65), (.62, .3, 3.3), wallmat((0, 3, 1, 5, 4)[i])); box('b', (0, .04, .22), (.66, .3, .44), P(0x7a7468, .7)); [box('st', (q.uniform(-.14, .14), -.06, q.uniform(1.0, 2.2)), (q.uniform(.16, .30), .01, q.uniform(.2, .42)), P(q.choice((0xf2e23a, 0xe85a4a, 0xf6f4ec, 0x6ac0e8)), .9), rot=(0, q.uniform(-.1, .1), 0)) for _ in range(3)]
    if i % 2: box('no', (0, -.07, 2.5), (.26, .02, .16), P(0x1a5ab0, .5)); text('n', str(12+i*31), (0, -.085, 2.5), .13, P(0xffffff))
@sprite('t_beach', 32, n=8, wall=1, **FLAT)
def t_beach(i):
    """墾丁大街: a two-storey painted shop, 6 m wide, awning, big board, everything hung out front"""
    q = random.Random(i*3+2); W, H = 6.0, 7.6; wc = (0xf6f2e8, 0xa8dce8, 0xf6c8d0, 0xf8e4a0, 0xc8ecd0, 0xf0b890, 0xd8c8f0, 0xf6f2e8)[i]; tc = (0x1a8ac8, 0xe8542a, 0x2ab0a8, 0xd83a7a, 0xe8742a, 0x1a8ac8, 0x6a4ac0, 0x18987a)[i]; w = mat(f'bw{i}', wc, rough=.8, noise=(.06, 1)); box('w', (0, .3, 3.4+2.0), (W, .6, 4.1), w); tr = P(tc, .6)
    for sx in (-1, 1): box('wn', (sx*1.55, .02, 5.7), (1.7, .2, 1.4), mat('glw1', 0x5e88a6, rough=.08, coat=1, idc=(0, 0, .30))); [box('mu', (sx*1.55+dx, -.06, 5.7), (.06, .1, 1.45), P(0xffffff, .5)) for dx in (-.85, 0, .85)]; [box('sh', (sx*1.55+d*1.10, -.05, 5.7), (.42, .06, 1.45), mat(f'shut{tc:06x}', tc, rough=.6, stripes=dict(axis=2, per=.12, d=.9))) for d in (-1, 1)]
    box('bf', (0, -.5, 4.65), (W, 1.0, .12), w); [tube('bb', [(-W/2+.1+(W-.2)*k/30, -.95, 4.7), (-W/2+.1+(W-.2)*k/30, -.95, 5.4)], .016, P(0xffffff, .5), seg=4) for k in range(31)]; box('bh', (0, -.95, 5.42), (W, .08, .06), tr); box('par', (0, .1, 7.45), (W+.1, .8, .22), tr)
    nm = ('冰品', '衝浪店', '泳裝', '海產快炒', '墾丁民宿', '沙灘排', '刨冰王', '潛水')[i]; box('sb', (0, -.35, 3.95), (W-.3, .2, 1.05), P(0xffffff, .5), bevel=.03); box('sf', (0, -.47, 3.95), (W-.5, .03, .88), LIT(tc, .25, .85)); text('st', nm, (0, -.50, 3.94), min(.84, 4.8/len(nm)), LIT(0xfff6d8, .5, 1), extrude=.005)
    for k in range(12): c = P(0xffffff, .8) if k % 2 else P(tc, .8); b = mesh_obj('aw', [(-W/2+k*.5, -.35, 3.35), (-W/2+k*.5+.5, -.35, 3.35), (-W/2+k*.5+.5, -1.7, 2.75), (-W/2+k*.5, -1.7, 2.75), (-W/2+k*.5+.25, -1.7, 2.52)], [(0, 1, 2, 3), (3, 2, 4)], c); mod(b, 'SOLIDIFY', thickness=.02)
    box('in', (0, 1.6, 1.6), (W, .1, 3.3), P(0xf2dcae, .9, emit=0xffe0a0, estr=.4, idc=(0, 0, .8))); box('fl', (0, .8, .02), (W, 1.7, .04), P(0xc8b898, .6)); [box('sd', (s*(W/2-.12), .4, 1.6), (.24, 1.2, 3.3), w) for s in (-1, 1)]
    if i in (1, 5, 7): [None for k in range(6)]; 
    for k in range(6):
        x = -2.3+k*.92
        if i in (1, 7): c = q.choice(GOODS); s = sphere('sf', (x, .5, 1.25), (.27, .05, 1.15), P(c, .2, coat=1), seg=16, rings=16); box('sl', (x, .44, 1.25), (.05, .02, 1.9), P(0xffffff, .4))
        elif i in (2, 5): box('cl', (x, .5, 1.75), (.62, .08, .8), P(q.choice(GOODS), .9), bevel=.05); lathe('rg', [(.20, -.05), (.30, 0), (.20, .05), (.16, 0), (.20, -.05)], P(q.choice(GOODS), .3, coat=.6), seg=20, axis='Y', c=(x, .1, 2.35)); box('bs', (x, .3, .4), (.7, .5, .5), P(0x3a8ac0, .7)); [sphere('b', (x+q.uniform(-.25, .25), .2, .7), .11, P(q.choice(GOODS), .4), seg=10, rings=8) for _ in range(5)]
        else: box('ct', (x, .3, .55), (.9, .6, 1.0), P(0xd8dce0, .3, metal=.5) if i == 3 else P(0xf2f2ee, .4), bevel=.02); [sphere('fd', (x+q.uniform(-.35, .35), .2, 1.1), .10, P(q.choice((0xe85a3a, 0xf2c23a, 0x6ab04a, 0xf2a0b8)), .4), seg=10, rings=8) for _ in range(8)]
    if i % 2 == 0:
        P0, N0 = [], []
        for k in range(8): p, n = blobpts((W/2*q.choice((-1, 1))*q.uniform(.55, 1.0), -.7, q.uniform(4.6, 7.0)), (.55, .3, .45), 420, .2); P0.append(p); N0.append(n)
        leaves(np.concatenate(P0), np.concatenate(N0), .13, [0x1c5222, 0x3e8a34, 0x62a844, 0xc82a7a, 0xe8509a, 0xff8ac0], leafmat('bgv', [0], .35), .7, .5)
@sprite('t_seafood', 32, n=4, wall=1, **FLAT)
def t_seafood(i):
    q = random.Random(i+60); W, H = 6.0, 9.6; box('w', (0, .3, 3.3+3.1), (W, .6, 6.2), wallmat((4, 0, 2, 3)[i])); [window(q, sx*1.5, 7.6, 1.9, 1.3, 'grille') for sx in (-1, 1)]; nm = ('活海鮮', '黑鮪魚', '東港三寶', '海鮮樓')[i]; a, b = ((0x1a58b8, 0xffffff), (0xd8242a, 0xffe060), (0x18884a, 0xffffff), (0xf4c41e, 0xb0141c))[i]
    box('sb', (0, -.3, 4.7), (W-.2, .25, 1.9), P(0x8a8e94, .5), bevel=.03); box('sf', (0, -.44, 4.7), (W-.4, .03, 1.7), LIT(a, .25, .8)); text('t', nm, (0, -.47, 4.7), min(1.35, 5.2/len(nm)), LIT(b, .5, 1)); box('in', (0, 2.4, 1.6), (W, .1, 3.3), P(0xe8e0cc, .9, emit=0xffe8b8, estr=.4, idc=(0, 0, .8))); [box('sd', (s*(W/2-.12), .4, 1.6), (.24, 1.2, 3.3), P(0xd8d0c0, .7)) for s in (-1, 1)]
    for r in range(2):
        for k in range(4): x = -2.05+k*1.37; box('tk', (x, .5+r*.5, .55+r*.85), (1.3, .6, .75), mat('tkw', 0x4ab0d0, rough=.05, coat=1, emit=0x4ab0d0, estr=.2, idc=(0, 0, .5)), bevel=.02); [sphere('fs', (x+q.uniform(-.5, .5), .18+r*.5, .55+r*.85+q.uniform(-.25, .25)), (.13, .03, .06), P(q.choice((0xe8683a, 0xd8d8d8, 0x8a4a3a, 0xf2a05a)), .3), seg=10, rings=6) for _ in range(5)]
    [lathe('ln', [(0, 0), (.16, .03), (.22, .16), (.16, .30), (0, .33)], LIT(0xff4a2a, 1.0, 1), seg=16, c=(-2.4+k*.96, -.4, 3.1)) for k in range(6)]
@sprite('t_store', 32, n=1, wall=1, **FLAT)
def t_store(i):
    """南國超商"""
    W = 10.0; box('w', (0, .3, 4.0), (W, .6, 1.4), P(0xf4f2ec, .5)); box('w2', (0, .3, 8.6), (W, .5, 7.8), wallmat(3)); q = random.Random(3); [window(q, x, z, 2.2, 1.4, 'grille') for x in (-3.3, 0, 3.3) for z in (6.9, 10.2)]
    for z, h, c in ((4.45, .30, 0x1aa04a), (4.15, .26, 0xf28a1c), (3.40, .20, 0xd8242a)): box('b', (0, -.06, z), (W, .14, h), LIT(c, .4, 1))
    text('t', '南國超商', (-1.4, -.10, 3.78), .52, LIT(0x138a40, .5, 1)); text('t2', '24H', (3.4, -.10, 3.78), .50, LIT(0xd8242a, .5, 1)); box('in', (0, 3.0, 1.65), (W, .1, 3.3), P(0xe8e0c8, .8, emit=0xfffbe8, estr=.22, idc=(0, 0, 1))); [box('lt', (x, 1.5, 3.1), (1.6, .16, .06), LIT(0xffffff, 1.2, 1)) for x in (-3.5, -1.2, 1.2, 3.5)]
    for z in (.5, .95, 1.4, 1.85):
        a = -4.7
        while a < 4.7:
            w = q.uniform(.10, .2)
            if abs(a) > .95: box('g', (a+w/2, 2.0, z+.15), (w, .3, q.uniform(.2, .34)), P(q.choice(GOODS), .5))
            a += w+.02
    box('gf', (0, .3, 1.6), (W-.3, .04, 2.9), mat('gfg', 0xa8d0e4, rough=.03, coat=1, alpha=.16)); [box('gm', (x, .28, 1.6), (.07, .08, 3.0), P(0xd8dce0, .3)) for x in (-4.9, -2.9, -1.0, 0, 1.0, 2.9, 4.9)]; [box('ps', (x, .26, .55), (1.5, .02, .8), P(c, .7)) for x, c in ((-3.9, 0xf2c21a), (-2.0, 0xe85a7a), (2.0, 0x4ab0e8), (3.9, 0xf28a1c))]
@sprite('t_tower', 7, n=6, wall=1, **FLAT)
def t_tower(i):
    """a tall block, 20 x 60 m"""
    q = random.Random(i+80); W, H = 20, 60; k = i % 3; base = (0xc8ccd0, 0x7a9cb8, 0xc8b49a, 0xb8a89c, 0x8ab0b8, 0xd8d0c4)[i]; box('w', (0, 1, H/2), (W, 2, H), P(base, .5, noise=(.05, .2))); fl = 3.3; n = int(H/fl)-1
    for f in range(1, n+1):
        z = f*fl
        if k == 1: box('b', (0, -.15, z), (W-.6, .4, 2.3), mat('tgl', 0x4a7a9c, rough=.06, coat=1, idc=(0, 0, .25)))
        else:
            for x in range(6): lit = q.choice((0, 0, 0, .5, .9)); c = q.choice((0x3e5a74, 0x4e7090, 0x5e86a4)); box('wn', (-W/2+1.7+x*3.32, -.05, z), (2.2, .3, 1.7), mat(f'tw{c:06x}{int(lit*10)}', c, rough=.08, coat=1, idc=(0, 0, lit))); 
            if k == 2: [box('bl', (-W/2+3.4+x*6.64, -.7, z-1.1), (5.2, 1.4, .9), P(0xe0d8c8, .7)) for x in range(3)]
        if q.random() < .5 and k != 1: box('ac', (q.uniform(-8, 8), -.4, z-1.2), (1.2, .7, .8), P(0xe4e2dc, .6))
    if k == 1: [box('mu', (-W/2+2*x, -.4, H/2), (.22, .3, H), P(0xd0d8de, .3, metal=.5)) for x in range(11)]
    else: [box('pl', (x, -.5, H/2), (.8, 1.0, H), P(base, .5)) for x in (-W/2+.4, 0, W/2-.4)]
    box('tp', (0, 1, H+.6), (W+.4, 3, 1.2), P(0x9a9ea2, .6)); box('sg', (0, -.8, H-3.5), (W*.6, .3, 3.2), LIT((0xd8242a, 0x1a8ac8, 0xf2a01a, 0x18884a, 0xf2f2ee, 0xe85a8a)[i], .4, 1)); text('st', ('港都大樓', '海洋', '寶島', '南方', '太平洋', '遠東')[i], (0, -1.0, H-3.5), 2.6, LIT(0xffffff, .6, 1))
    [box('rf', (q.uniform(-7, 7), 1, H+2), (3, 2, 2.6), P(0xb0b4b8, .6)) for _ in range(2)]; tube('ma', [(4, 1, H), (4, 1, H+7)], .10, P(0xd8242a, .5), seg=5)
@sprite('t_awning', 30, n=5, wall=1, **FLAT)
def t_awning(i):
    a, b = ((0xd8242a, 0xf6f2e8), (0x1a7a4a, 0xf6f2e8), (0x1a68b8, 0xf6f2e8), (0xe88a1a, 0xf6f2e8), (0x8a4a2a, 0xd8b88a))[i]; [box('s', (-2.25+k*.5, 0, .6), (.5, .02, 1.2), P(a if k % 2 else b, .85, noise=(.06, 2))) for k in range(10)]
# ---------------------------------------------------------------- people
CL = [0xd8242a, 0xf4f2ec, 0x1a58b8, 0xf2c21a, 0x18884a, 0xf27aa8, 0x3ac8d8, 0xe8781a, 0x6a4ac0, 0x3a3a46, 0xb8d8a0]
def human(q, x, y=0, face=0, pose='stand', ph=0, small=1.0):
    """a standing or walking person made from the car crews' puppet; face = heading, 0 away from us"""
    hat = q.random() < .22; st = q.choice(('short', 'long', 'bob', 'pony', 'slick', 'perm')); o = dict(hair=q.choice((0x1a1410, 0x2a1a10, 0x4a2a16, 0x8a6a3a, 0xd8d8d0)), shirt=q.choice(CL), style=st, skin=q.choice('aabcd'), tank=q.random() < .25, big=small)
    if hat: o.update(hat=q.choice((0xf2e2b0, 0xffffff)), band=q.choice(CL))
    r = person(o, x, y, .90*small*1.1/1.1, 1, 'none' if pose != 'cheer' else q.choice(('fist', 'wave', 'vee')), ph, .25); r.rotation_euler = (0, 0, face); sk = mat(f"skin_{SK[o['skin']]:06x}", SK[o['skin']]); sh = mat(f"shirt_{o['shirt']:06x}", o['shirt']); pc = q.choice((0x2a3050, 0x3a3a3a, 0xc8b088, 0x5a7ab0, 0x1a1a2a, 0xe8e4dc)); lg = mat(f'leg_{pc:06x}', pc, rough=.85); short = q.random() < .4; sw = (.20, -.20)[ph % 2] if pose == 'walk' else .03
    for s in (-1, 1):
        hp, kn, an = Vector((s*.075, 0, .02)), Vector((s*.085, s*sw*.7, -.38)), Vector((s*.085, s*sw*1.1-(.10 if s*sw < 0 else 0), -.76)); limb(hp, kn, .072, .054, lg, r); limb(kn, an, .048, .036, sk if short else lg, r); box('ft', an+Vector((0, .05, -.04)), (.08, .20, .07), P(0x2a2420 if q.random() < .5 else 0xe8e4dc, .7), bevel=.025, parent=r)
        if pose != 'cheer':
            a = Vector((s*.170, 0, .405)); e = Vector((s*.215, -s*sw*.5, .17)); w = Vector((s*.20, -s*sw*.9+.10, -.04)); limb(a, e, .046, .038, sh if not o['tank'] else sk, r); limb(e, w, .036, .026, sk, r); sphere('h', w+Vector((0, .01, -.04)), (.032, .034, .042), sk, seg=10, rings=8, parent=r)
    sphere('hip', (0, 0, .02), (.140, .10, .10), lg, parent=r); return r, o
@sprite('walkers', 40, n=8)
def walkers(i):
    q = random.Random(i*5+3); n = (2, 1, 2, 3, 1, 2, 2, 1)[i]
    for k in range(n): human(q, (k-(n-1)/2)*.62, q.uniform(-.1, .1), q.choice((0, 0, .5, -.5, 2.6, 3.1)) if n > 1 else (1.2 if i == 1 else -1.4 if i == 4 else 0), 'walk', k+i, .62 if (n == 3 and k == 1) else 1)
    if i == 5: box('bg', (.75, 0, .42), (.34, .16, .38), P(0xe85a7a, .6), bevel=.03)
    if i == 7: q2 = .30; sphere('dg', (.62, 0, .30), (.24, .11, .13), P(0xd89048, .9), seg=14, rings=8); sphere('dh', (.86, 0, .44), (.11, .09, .10), P(0xd89048, .9), seg=12, rings=8); [tube('dl', [(.62+dx, dy, .24), (.62+dx, dy, 0)], .03, P(0xd89048, .9), seg=6) for dx in (-.16, .16) for dy in (-.05, .05)]
@sprite('crowd', 40, n=5)
def crowd(i):
    q = random.Random(i*11+7); n = 6+i % 3
    for k in range(n): human(q, (k-(n-1)/2)*.58, .30*(k % 2), 3.14+q.uniform(-.6, .6), 'cheer' if q.random() < .7 else 'stand', k, .66 if q.random() < .15 else 1)
    if i in (0, 3): tube('pl', [(-1.2, -.2, 0), (-1.2, -.2, 2.3)], .015, P(0xc8c8c0), seg=5); mesh_obj('fl', [(-1.2, -.2, 2.28), (-.45, -.22, 2.2), (-.42, -.18, 1.8), (-1.2, -.2, 1.86)], [(0, 1, 2, 3)], P((0xd8242a, 0xf2c21a)[i == 3], .8))
@sprite('ped', 44, n=6)
def ped(i):
    """the ones who step out without looking: three kinds, two strides each, seen from the side walking to the right"""
    k, f = divmod(i, 2); q = random.Random(k*3+21); r, o = human(q, 0, 0, -math.pi/2, 'walk', f, .72 if k == 2 else 1.0)
    if k == 0: sk = mat(f"skin_{SK[o['skin']]:06x}", SK[o['skin']]); box('ph', (.36, -.05, 1.22), (.02, .09, .16), P(0x16161a, .2), bevel=.01); sphere('hh', (.33, -.05, 1.17), .045, sk, seg=8, rings=6)
    if k == 1: [box('bag', (sx*.10, -.28*(1 if sx > 0 else -1), .50), (.32, .14, .36), P((0xf27aa8, 0x3ac8d8)[sx > 0], .5), bevel=.04) for sx in (-1, 1)]
# ---------------------------------------------------------------- street furniture
@sprite('scooters', 34, n=4)
def scooters(i):
    from traffic import scooterbody, tm; M = tm(); q = random.Random(i+4); n = 6; [scooterbody(M, ((k-(n-1)/2)*.62, 0, 0), P(q.choice((0xd8202a, 0xf2f2ee, 0x2a5ad0, 0xf2c21a, 0x24242c, 0x2a8a6a, 0xb8bcc2)), .28, coat=1), rz=q.uniform(-.12, .12)+.22) for k in range(n)]
def lamp(double=False, col=0x8a94a0, banner=None, H=9.2):
    m = P(col, .4, metal=.5); lathe('p', [(.16, 0), (.13, .4), (.10, 1.2), (.065, H)], m, seg=12); box('bs', (0, 0, .15), (.42, .42, .30), P(0x9a968c, .8), bevel=.03)
    for s in ((-1, 1) if double else (-1,)): tube('a', [(0, 0, H-1.0), (s*.25, 0, H-.1), (s*.9, 0, H+.25), (s*2.0, 0, H+.35)], .045, m, seg=8); box('h', (s*2.25, 0, H+.33), (.85, .26, .13), P(0xd8dce0, .4), bevel=.04); box('l', (s*2.25, 0, H+.255), (.62, .20, .03), LIT(0xfff0c8, 1.2, 1))
    if banner: [box('bn', (s*.48, 0, 5.4), (.70, .02, 2.0), P(banner, .8)) for s in (1,)]; tube('bb', [(0, 0, 6.42), (.86, 0, 6.42)], .018, m, seg=5); tube('bb', [(0, 0, 4.38), (.86, 0, 4.38)], .018, m, seg=5); [text('bt', c, (.48, -.02, 5.98-k*.58), .52, P(0xffffff, .8)) for k, c in enumerate('高雄港' if banner == 0x1a68b8 else '墾丁藍' if banner == 0x18a0b0 else '寶島行')]
@sprite('lamp1', 26, ax=.5, collide=.02)
def lamp1(i): lamp()
@sprite('lamp2', 26, ax=.5, collide=.02)
def lamp2(i): lamp(True, 0x3a6a5a)
@sprite('lampC', 26, ax=.5, collide=.02)
def lampC(i): lamp(False, 0xd8dce0, 0x1a68b8, 8.6)
@sprite('lampK', 26, ax=.5, collide=.02)
def lampK(i): lamp(False, 0xd8dce0, 0x18a0b0, 8.2)
@sprite('pole', 26, n=2, collide=.04)
def pole(i):
    c = mat('conc', 0xb0aa9e, rough=.95, noise=(.12, 2)); lathe('p', [(.18, 0), (.11, 11)], c, seg=14); [box('x', (0, -.05, z), (2.3, .10, .10), P(0x8a9096, .6)) for z in (10.2, 9.5)]; [lathe('in', [(.05, 0), (.07, .05), (.04, .10), (.06, .15), (0, .2)], P(0xe8ecee, .2, coat=1), seg=10, c=(x, -.05, z+.05)) for x in (-1.05, -.4, .4, 1.05) for z in (10.2, 9.5)]
    for k in range(10): box('hz', (0, -.0, .55+k*.18), (.36, .34, .09), P(0xf2c21a if k % 2 else 0x1a1a1e, .7)) if k < 8 else None
    if i == 1: lathe('tr', [(0, 0), (.30, 0), (.32, .1), (.32, .85), (.26, .95), (0, 1.0)], P(0x9aa4ac, .5), seg=18, c=(.42, -.1, 7.2)); [tube('w', [(.42+d, -.1, 8.2), (.42+d*2, -.1, 8.9), (d*3, -.05, 9.5)], .012, P(0x1a1a1e), seg=4) for d in (-.15, .15)]
    box('nb', (0, -.18, 2.6), (.22, .02, .42), P(0xf2c21a, .6)); tube('gw', [(.10, 0, 9.0), (1.7, 0, 0)], .010, P(0x5a5e64), seg=4) if i == 0 else None
@sprite('planter', 38, n=4, collide=.35)
def planter(i):
    box('b', (0, 0, .25), (2.2, .7, .5), mat('plb', (0xb8aa96, 0xb0583c, 0xd8d4c8, 0x8a8e94)[i], rough=.85, brick=dict(c2=(0xa89a86, 0x9a4a32, 0xc8c4b8, 0x7a7e84)[i], m=0x7a7264, w=.3, h=.12, ms=.01)), bevel=.02); box('r', (0, 0, .52), (2.3, .8, .06), P(0xd0c8b8, .8), bevel=.01); B = [((x, 0, .78), (.45, .32, .30)) for x in (-.75, -.25, .3, .8)]; crown(B, 420, .11, BROAD_, leafmat('plf', BROAD_, .35)); P0, N0 = [], []
    for c, r in B: p, n = blobpts(c, [k*1.06 for k in r], 170, .5); P0.append(p); N0.append(n)
    leaves(np.concatenate(P0), np.concatenate(N0), .10, ([0xc82a7a, 0xe8509a, 0xff8ac0], [0xf2c21a, 0xffe060], [0xe03028, 0xff6a4a], [0xffffff, 0xf2d8f0])[i], leafmat('plff', [0], .35), .95, .4)
BROAD_ = [0x12381a, 0x1c5222, 0x2a6e2a, 0x3e8a34, 0x62a844, 0x8cc458]
def parasol(c1, c2, r=1.35, h=2.35, table=True, tilt=0):
    e = empty('u'); e.rotation_euler = (0, tilt, 0); tube('p', [(0, 0, 0), (0, 0, h+.05)], .025, P(0xe8e8e4, .4), seg=8, parent=e); n = 8
    for k in range(n): a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n; am = (a0+a1)/2; q = lambda a, rr, z: (math.cos(a)*rr, math.sin(a)*rr, z); mesh_obj('s', [(0, 0, h), q(a0, r*.55, h-.22), q(a1, r*.55, h-.22), q(a0, r, h-.52), q(a1, r, h-.52), q(am, r*1.0, h-.60)], [(0, 1, 2), (1, 3, 4, 2), (3, 5, 4)], P(c1 if k % 2 else c2, .75), parent=e, smooth=True)
@sprite('umbrella', 36, n=5)
def umbrella(i):
    c = ((0xd8242a, 0xf6f2e8), (0x1a78c8, 0xf6f2e8), (0xf2b01a, 0xf6f2e8), (0x18988a, 0xf2d23a), (0xe8508a, 0xf6f2e8))[i]; parasol(*c); 
    if i % 2 == 0: [box('ch', (s*.75, -.1, .30), (.52, 1.5, .06), P(0xf6f4ec, .6), rot=(.10, 0, 0)) for s in (-1, 1)]; [box('cb', (s*.75, .72, .56), (.52, .06, .62), P(c[0], .8), rot=(-.6, 0, 0)) for s in (-1, 1)]; [box('cl', (s*.75+d, -.5, .14), (.05, .05, .28), P(0xd8d4c8)) for s in (-1, 1) for d in (-.2, .2)]
    else: cyl('tb', (0, 0, .74), .45, .05, P(0xf6f4ec, .4), seg=20); [lathe('st', [(.17, 0), (.14, .42), (0, .44)], P(c[0], .5), seg=14, c=(s*.75, -.1, 0)) for s in (-1, 1)]; [cyl('gl', (dx, -.1, .84), .04, .14, P(0xf2a03a, .2), seg=10) for dx in (-.12, .14)]
@sprite('stall', 38, n=8, ax=.5)
def stall(i):
    """a night-market stall under its own bulbs"""
    nm = ('烤魷魚', '珍珠奶茶', '炸雞排', '海產粥', '烤玉米', '芒果冰', '蚵仔煎', '射氣球')[i]; a, b = SC[(i*4+1) % len(SC)]; q = random.Random(i); W = 3.2; [tube('p', [(sx*W/2, sy*.55, 0), (sx*W/2, sy*.55, 2.5)], .03, P(0x9a9ea4, .4), seg=6) for sx in (-1, 1) for sy in (-1, 1)]; box('ct', (0, -.1, .50), (W, .9, 1.0), P((0xc8d0d6, 0xb87a44)[i % 2], .35, metal=.6*(1-i % 2)), bevel=.02); box('cf', (0, -.56, .52), (W-.1, .03, .7), LIT(a, .15, .4)); text('ct2', nm, (0, -.585, .52), min(.56, 2.6/len(nm)), LIT(b, .3, .7))
    box('sb', (0, -.6, 2.72), (W+.2, .12, .74), P(0x3a3a42, .5), bevel=.02); box('sf', (0, -.67, 2.72), (W+.08, .02, .62), LIT(a, .45, 1)); text('t', nm, (0, -.69, 2.72), min(.60, 2.9/len(nm)), LIT(b, .8, 1))
    for k in range(8): c = P(0xf6f2e8 if k % 2 else a, .85); x = -W/2-.1+k*(W+.2)/8; w = (W+.2)/8; mesh_obj('aw', [(x, -.62, 2.42), (x+w, -.62, 2.42), (x+w, -1.02, 2.16), (x, -1.02, 2.16), (x+w/2, -1.02, 2.04)], [(0, 1, 2, 3), (3, 2, 4)], c)
    [sphere('bu', (-1.3+k*.52, -.62, 2.02), .075, LIT(0xffe8a8, 3, 1), seg=10, rings=8) for k in range(6)]; box('bk', (0, .55, 1.7), (W, .03, 1.5), P(0x2a2430, .9))
    if i == 7: [sphere('bl', (-1.3+(k % 7)*.43, .45, 1.25+(k//7)*.36), .15, P(q.choice(GOODS), .25, coat=1), seg=12, rings=8) for k in range(21)]
    else: [sphere('fd', (-1.4+k*.16, -.1+.12*(k % 3), 1.07), (.08, .08, .06), P(((0xc86a3a, 0xe8986a), (0x6a3a24, 0xf2d8b0), (0xd8963a, 0xe8b45a), (0xf2e8d0, 0xe85a3a), (0xf2c23a, 0xd8a02a), (0xf2a01a, 0xffd04a), (0xd8b87a, 0x7aa04a))[i][k % 2], .4), seg=10, rings=6) for k in range(18)]
    human(q, .5, .30, 3.1, 'stand', 0)
@sprite('trafficlight', 32, ax=.5)
def trafficlight(i):
    m = P(0x9aa0a6, .4, metal=.5); lathe('p', [(.13, 0), (.08, 6.0)], m, seg=12); tube('a', [(0, 0, 5.6), (-3.6, 0, 5.9)], .06, m, seg=8); box('h', (-3.0, -.1, 5.6), (1.5, .26, .48), P(0x1a5a3a, .5), bevel=.04)
    for k, c in enumerate((0x3a1010, 0x3a2a08, 0x28e07a)): cyl('l', (-3.48+k*.48, -.25, 5.6), .17, .04, P(c, .3) if k < 2 else LIT(c, 2.2, 1), axis='Y', seg=18)
@sprite('mailbox', 40)
def mailbox(i):
    for x, c in ((-.38, 0x18884a), (.38, 0xd8242a)): box('b', (x, 0, .95), (.56, .46, .92), P(c, .4, coat=.6), bevel=.10, seg=4); box('l', (x, 0, .28), (.40, .34, .5), P(0x3a3e44, .6)); box('s', (x, -.24, 1.12), (.36, .02, .05), P(0x101010)); box('w', (x, -.24, .86), (.30, .02, .16), P(0xf6f4ec, .6))
@sprite('phonebooth', 34)
def phonebooth(i): box('f', (0, 0, 2.35), (1.05, 1.0, .3), P(0xd8242a, .4), bevel=.05); text('t', '電話', (0, -.52, 2.35), .24, P(0xffffff)); [box('p', (sx*.48, sy*.45, 1.1), (.08, .08, 2.2), P(0xc8ccd0, .3, metal=.6)) for sx in (-1, 1) for sy in (-1, 1)]; box('g', (0, -.45, 1.2), (.9, .02, 1.9), mat('pbg', 0xa8d0e4, rough=.05, alpha=.25)); box('ph', (0, .3, 1.35), (.42, .2, .6), P(0x3a78c0, .4), bevel=.03); box('sl', (0, .3, .95), (.8, .4, .05), P(0xc8ccd0, .3))
@sprite('busstop', 34)
def busstop(i): 
    box('r', (0, 0, 2.6), (3.6, 1.5, .12), P(0x1a78a8, .4), bevel=.03); [tube('p', [(x, .5, 0), (x, .5, 2.6)], .05, P(0xc8ccd0, .3, metal=.6), seg=8) for x in (-1.6, 1.6)]; box('ad', (-.6, .5, 1.45), (1.7, .06, 1.7), LIT(0xf2d8a0, .2, .7)); text('a', '南國\n汽水', (-.6, .45, 1.5), .55, P(0xd8242a)); box('sb', (.9, .35, .48), (1.4, .4, .07), P(0xb87a44, .6)); tube('sp', [(2.2, 0, 0), (2.2, 0, 2.7)], .04, P(0xc8ccd0, .3), seg=6); cyl('sg', (2.2, -.05, 2.75), .34, .05, P(0x18884a, .5), axis='Y', seg=24); text('sg', '公車', (2.2, -.09, 2.75), .26, P(0xffffff)); human(random.Random(4), .9, .1, 3.1, 'stand')
if __name__ == '__main__': main('street')
