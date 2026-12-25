from spr import *
PALM = [0x14401c, 0x1e5a24, 0x2c7a2c, 0x46983a, 0x74b84c, 0xa4d060]
def bark(n='bk', c=0x9a7a54, s=6): return mat(n, c, rough=.95, noise=(.25, s), bump=(.7, s*2.2, .04))
@sprite('palm', 30, n=5, sway=1, collide=.14)
def palm(i):
    H = (10.2, 11.2, 9.4, 10.6, 8.6)[i]; lean = (.9, -1.1, .3, 1.7, -.5)[i]; b = bark('pbk', 0xa08a68, 5); m = leafmat('pl', PALM, .4); n = 26; pts = [(lean*(t/n)**1.7, 0, H*t/n) for t in range(n+1)]; trunk(pts, .24, .13, b)
    for t in range(1, n*3): u = t/(n*3); lathe('rg', [(.245-.11*u, -.02), (.262-.115*u, 0), (.245-.11*u, .02)], mat('prg', 0x7a6648, rough=1), seg=12, c=(lean*u**1.7, 0, H*u))
    lathe('bs', [(.40, 0), (.30, .25), (.24, .6)], b, seg=16); top = (lean, 0, H); N = 22
    for k in range(N):
        a = k*2.39996+i; q = k/N; frond((top[0], top[1], H+.05), a, 1.25-1.6*q, 4.2-.5*abs(q-.4), m, PALM, n=28, ll=.70, droop=1.05+.45*q, tone=.80-.52*q, leafdroop=.25+.6*q, lw=.05)
    dry = leafmat('dry', [0x6a4a22, 0x8a6a34, 0xa8884a], .3)
    for k in range(3): frond((top[0], 0, H-.05), k*2.1+i*1.3, -.75, 2.6, dry, [0x6a4a22, 0x8a6a34, 0xa8884a], n=18, ll=.5, droop=.8)
    for k in range(7): a = k*.9; sphere('co', (top[0]+math.cos(a)*.30, math.sin(a)*.30, H-.22-.1*(k % 2)), (.15, .15, .18), mat('coc', (0x8aa83a, 0xb88a3a)[k % 2], rough=.5), seg=10, rings=8)
@sprite('royal', 26, n=2, collide=.1)
def royal(i):
    H = 11.5; g = mat('rtr', 0xb8b0a2, rough=.9, noise=(.12, 3), bump=(.3, 14, .02)); lathe('t', [(.42, 0), (.34, .5), (.30, 2), (.36, 5), (.34, 8), (.24, H)], g, seg=20)
    for k in range(24): lathe('r', [(.345, -.015), (.355, 0), (.345, .015)], mat('rtr2', 0x8e877a, rough=1), seg=16, c=(0, 0, .8+k*.42))
    lathe('cs', [(.25, 0), (.30, .3), (.24, 1.4), (.14, 2.0)], mat('rcs', 0x5aa040, rough=.4), seg=18, c=(0, 0, H)); m = leafmat('pl', PALM, .4)
    for k in range(17): q = k/17; frond((0, 0, H+1.8), k*2.39996+i, 1.35-1.55*q, 4.2, m, PALM, n=26, ll=.85, droop=1.25+.3*q, tone=.75-.42*q, leafdroop=.5)
@sprite('betel', 28, n=4, sway=1, collide=.12)
def betel(i):
    H = (10.5, 11.6, 9.4, 12.4)[i]; lean = (.25, -.35, .1, .5)[i]; g = mat('btr', 0xa8a08a, rough=.9, noise=(.15, 5)); n = 16; trunk([(lean*(t/n)**2, 0, H*t/n) for t in range(n+1)], .095, .07, g, seg=10)
    for k in range(int(H/.32)): u = k*.32/H; lathe('r', [(.098-.025*u, -.012), (.106-.025*u, 0), (.098-.025*u, .012)], mat('btr2', 0x6e684f, rough=1), seg=10, c=(lean*u*u, 0, u*H))
    lathe('cs', [(.075, 0), (.10, .15), (.085, .7), (.05, 1.05)], mat('bcs', 0x8ac050, rough=.4), seg=12, c=(lean, 0, H)); m = leafmat('pl', PALM, .4)
    for k in range(9): q = k/9; frond((lean, 0, H+1.0), k*2.39996+i, 1.25-1.15*q, 2.0, m, PALM, n=16, ll=.62, droop=1.25, lw=.09, tone=.82-.4*q, leafdroop=.35)
    for k in range(14): a = k*2.4; sphere('nut', (lean+math.cos(a)*(.12+.012*k), math.sin(a)*(.12+.012*k), H-.12-.02*k), .05, mat('nut', (0xe8a030, 0x7aa83a)[k % 2], rough=.5), seg=8, rings=6)
def tree(blobs, cols, tr=(0x7a5a3c, .32, 3.0), dens=70, size=.30, name='lf', aspect=.5, branches=True, droop=.2, trans=.38, inner=0x14301a, jitter=.55):
    b = bark(f'bk{tr[0]:06x}', tr[0]); c0 = blobs[0][0]; trunk([(0, 0, 0), (.05, 0, tr[2]*.5), (0, 0, tr[2])], tr[1], tr[1]*.7, b, seg=16); lathe('flare', [(tr[1]*1.7, 0), (tr[1]*1.15, .3), (tr[1], .8)], b, seg=16)
    if branches:
        for c, r in blobs: trunk([(0, 0, tr[2]*.92), (c[0]*.45, c[1]*.45, (tr[2]+c[2])*.5-.1), (c[0]*.9, c[1]*.9, c[2]-r[2]*.3)], tr[1]*.42, tr[1]*.12, b, seg=8)
    crown(blobs, dens, size, cols, leafmat(name, cols, trans), aspect, droop, inner=inner, jitter=jitter)
def spread(n, R, z, dz, r, seed, sq=.8, ring=True):
    q = random.Random(seed); B = []
    for i in range(n): a = i*2.39996+q.random(); d = R*math.sqrt((i+.5)/n); k = 1-.35*d/max(R, .1); rr = r*k*q.uniform(.85, 1.15); B.append(((math.cos(a)*d, math.sin(a)*d*.75, z+dz*(1-(d/R)**2)+q.uniform(-.2, .2)), (rr, rr, rr*sq)))
    return B
BROAD = [0x12381a, 0x1c5222, 0x2a6e2a, 0x3e8a34, 0x62a844, 0x8cc458]
@sprite('banyan', 28, n=3, collide=.22)
def banyan(i):
    """榕樹: a wide dark crown, a trunk of many roots, more roots hanging down"""
    B = spread(13, 3.9, 5.4, 1.5, 1.9, 3+i, .72); b = bark('byk', 0x8a7458, 5); cols = [0x0e3218, 0x184a20, 0x246428, 0x367c30, 0x559a3e, 0x7cb44e]
    for k in range(9): a = k*.7+i; r = .55 if k else 0; trunk([(math.cos(a)*r*1.5, math.sin(a)*r*1.5, 0), (math.cos(a)*r*.6, math.sin(a)*r*.6, 1.6), (math.cos(a)*r*1.3, math.sin(a)*r*1.3, 3.4), (math.cos(a)*r*3.6, math.sin(a)*r*3.6, 5.0)], .24, .10, b, seg=10)
    q = random.Random(i)
    for k in range(46): a = q.random()*6.28; r = 1.0+q.random()*2.8; z0 = 4.5; l = q.uniform(1.0, 4.4); tube('rt', [(math.cos(a)*r, math.sin(a)*r*.7, z0), (math.cos(a)*r+q.uniform(-.1, .1), math.sin(a)*r*.7, max(0, z0-l))], .018, mat('brt', 0x6a5238, rough=1), seg=4)
    crown(B, 62, .30, cols, leafmat('bl', cols, .3), .5, .1)
@sprite('shade', 28, n=4, collide=.12)
def shade(i): tree(spread(10, 2.5, 4.9, 1.3, 1.5, 20+i), BROAD, (0x8a6a48, .20, 3.2), 74, .26, 'lf')
@sprite('mango', 28, n=3, collide=.14)
def mango(i):
    B = spread(9, 2.4, 3.9, 1.4, 1.5, 40+i, .8); cols = [0x10341a, 0x184a20, 0x266628, 0x3c8230, 0x66a03e, 0xa88a48]; tree(B, cols, (0x6e5a44, .24, 2.2), 62, .38, 'mg', aspect=.26, droop=1.2); q = random.Random(i)
    for k in range(34): c, r = B[k % 9]; a = q.random()*6.28; e = q.uniform(-.5, .3); p = (c[0]+math.cos(a)*r[0]*1.02, c[1]-abs(math.sin(a))*r[1]*1.02, c[2]+r[2]*e-.12); sphere('mg', p, (.105, .10, .145), mat(f'mgf{k%3}', (0xf0a030, 0xe86a34, 0xd8c040)[k % 3], rough=.4, coat=.4), seg=10, rings=8)
@sprite('camphor', 22, n=3, collide=.08)
def camphor(i): tree(spread(18, 5.0, 11.0, 4.2, 3.1, 60+i, .8), BROAD, (0x6a4e36, .55, 7.5), 38, .42, 'lf')
@sprite('terminalia', 28, n=2, collide=.12)
def terminalia(i):
    """欖仁: whorls of branches in flat tiers, some leaves gone red"""
    cols = [0x1a4a20, 0x2a6a28, 0x46862e, 0x76a43c, 0xc86a2a, 0xe04a2a]; b = bark('tmk', 0x7a6248); trunk([(0, 0, 0), (0, 0, 8.2)], .20, .06, b); m = leafmat('tm', cols, .4); P, N, Bi = [], [], []
    for t, (z, R) in enumerate(((3.6, 2.9), (5.1, 2.4), (6.5, 1.8), (7.7, 1.1))):
        for k in range(8):
            a = k*.785+t*.4+i; trunk([(0, 0, z), (math.cos(a)*R*.6, math.sin(a)*R*.6, z+.25), (math.cos(a)*R, math.sin(a)*R, z+.2)], .06, .02, b, seg=6)
        n = int(520*R*R/4); r = R*np.sqrt(np.random.random(n)); a = np.random.random(n)*6.28; P.append(np.stack([np.cos(a)*r, np.sin(a)*r, z+.32+np.random.normal(0, .13, n)+.1*np.cos(r*2)], 1)); N.append(np.tile([0, -.5, 1.], (n, 1))); Bi.append(np.clip(np.random.random(n)**1.9, 0, .99))
    leaves(np.concatenate(P), np.concatenate(N), .36, cols, m, .55, .5, .3, np.concatenate(Bi))
@sprite('casuarina', 26, n=3, sway=1, collide=.08)
def casuarina(i):
    """木麻黃: tall and ragged, hung with grey-green needles"""
    H = (12.5, 11, 14)[i]; b = bark('csk', 0x7a5e46); trunk([(0, 0, 0), (.12, 0, H*.5), (0, 0, H*.96)], .17, .03, b); cols = [0x203c22, 0x2e542c, 0x426e38, 0x5e8a48, 0x86a860]; m = leafmat('cs', cols, .35); V, C = [], []; q = random.Random(i+5); K = hexs(cols)
    for k in range(74):
        z = H*(.16+.82*(k/74)); R = (1.9 if z < H*.6 else 1.9*(1-(z-H*.6)/(H*.46)))*q.uniform(.6, 1.1); a = k*2.39996; tip = np.array([math.cos(a)*R, math.sin(a)*R, z+.8]); trunk([(0, 0, z), (tip[0]*.6, tip[1]*.6, z+.62), tuple(tip)], .035, .008, b, seg=5)
        for j in range(120):
            t = q.uniform(.25, 1.05); p = np.array([tip[0]*t, tip[1]*t, z+.8*min(1, t*1.2)]); l = q.uniform(.35, .85); d = np.array([q.gauss(0, .30)+math.cos(a)*.25, q.gauss(0, .30)+math.sin(a)*.25, -1.0 if q.random() < .75 else .6]); d /= np.linalg.norm(d); w = np.array([.020, 0, 0]); V.append([p-w, p+d*l*.5-w*1.2, p+d*l, p+d*l*.5+w*1.2]); C.append(K[min(4, max(0, int((t*.55+.18+q.gauss(0, .15))*5)))]*q.uniform(.88, 1.1))
    polys('nd', np.array(V), None, np.clip(np.array(C), 0, 1), m)
def conifer(H, R, cols, tiers, name, i, droop=.35, bare=.18, gap=1.0, trk=0x5a4432):
    b = bark(f'c{trk:06x}', trk, 4); trunk([(0, 0, 0), (0, 0, H*.98)], R*.11+.08, .03, b, seg=14); m = leafmat(name, cols, .25); V, C = [], []; q = random.Random(i+9); K = hexs(cols); nc = len(cols)
    for t in range(tiers):
        u = t/(tiers-1); z = H*(bare+(1-bare)*u**.92); r = R*(1-u)**.85*q.uniform(.8, 1.12)+.18; nb = 7+int(4*(1-u))
        for k in range(nb):
            a = k*6.283/nb+t*.9+q.uniform(-.2, .2); L = r*q.uniform(.75, 1.1); base = np.array([0, 0, z]); d = np.array([math.cos(a), math.sin(a), 0]); 
            for j in range(int(34*L*gap)+6):
                s = q.random()**.7; p = base+d*L*s+np.array([0, 0, -droop*L*s*s+q.gauss(0, .07)]); side = np.array([-d[1], d[0], 0])*q.uniform(-1, 1)*(.34*L*(1-s*.6)+.1); p = p+side; e = d*.7+side*.8+np.array([0, 0, -.35+q.gauss(0, .2)]); e /= np.linalg.norm(e); l = .34*q.uniform(.7, 1.3)*(1+R*.05); w = np.cross(e, [0, 0, 1.]); w = w/max(1e-6, np.linalg.norm(w))*.055*(1+R*.05)
                V.append([p-w, p+e*l*.5-w, p+e*l, p+e*l*.5+w]); C.append(K[min(nc-1, max(0, int((.18+.5*s+.2*u+q.gauss(0, .14))*nc)))]*q.uniform(.88, 1.1))
    polys('cf', np.array(V), None, np.clip(np.array(C), 0, 1), m)
@sprite('cypress', 17, n=3, collide=.05)
def cypress(i): conifer((26, 30, 23)[i], (4.2, 4.8, 3.8)[i], [0x10301e, 0x1a4428, 0x285c32, 0x3c763c, 0x5e9450], 34, 'cy', i, .30, .26, .55, 0x6a4632)
@sprite('hemlock', 22, n=3, collide=.07)
def hemlock(i): conifer((14, 17, 12)[i], (2.9, 3.3, 2.7)[i], [0x12321e, 0x1c482a, 0x2c6036, 0x447c44, 0x6a9a58], 26, 'hm', i+4, .22, .12, .8, 0x5a4636)
@sprite('sakura', 28, n=3, collide=.1)
def sakura(i): tree(spread(11, 2.4, 4.2, 1.1, 1.25, 80+i), [0xc0507a, 0xd8709a, 0xec94b6, 0xf8b8cf, 0xffd8e4, 0xfff0f4], (0x5a3e34, .17, 2.6), 90, .20, 'sk', aspect=.9, inner=0x9a4468, trans=.4)
@sprite('tung', 26, n=2, collide=.1)
def tung(i):
    B = spread(12, 2.7, 5.8, 1.5, 1.6, 90+i); tree(B, BROAD, (0x8a7458, .19, 3.8), 60, .30, 'lf'); P, N = [], []
    for c, r in B: p, n = blobpts(c, [q*1.04 for q in r], 95, .5); P.append(p); N.append(n)
    leaves(np.concatenate(P), np.concatenate(N), .24, [0xf4ece4, 0xffffff, 0xfff6ec], leafmat('tgw', [0], .3), .95, .4)
@sprite('flame', 28, n=2, collide=.1)
def flame(i):
    """鳳凰木: a flat umbrella of a tree, scarlet in June"""
    B = spread(13, 3.6, 4.6, .8, 1.25, 100+i, .55); tree(B, BROAD, (0x8a7660, .24, 2.8), 40, .26, 'lf'); P, N = [], []
    for c, r in B: p, n = blobpts(c, [q*1.05 for q in r], 330, .8); P.append(p); N.append(n)
    leaves(np.concatenate(P), np.concatenate(N), .21, [0x9a1a14, 0xc82a18, 0xe8401e, 0xff6a2a, 0xff9a4a], leafmat('flm', [0], .4), .8, .5)
@sprite('banana', 34, n=3, sway=1, collide=.15)
def banana(i):
    q = random.Random(i); cols = [0x1e5a24, 0x2e7a2c, 0x4a9a34, 0x78b848, 0xa8d060]; m = leafmat('bn', cols, .5); K = hexs(cols)
    for s in range(3):
        x0, y0 = q.uniform(-.9, .9), q.uniform(-.4, .4); h = q.uniform(2.0, 2.9); lathe('st', [(.16, 0), (.13, h*.6), (.09, h)], mat('bst', 0x8aa050, rough=.6, noise=(.2, 6)), seg=12, c=(x0, y0, 0))
        for k in range(8):
            a = k*2.39996+s; up = 1.35-.13*k; L = q.uniform(1.5, 2.1); p = np.array([x0, y0, h]); d = np.array([math.cos(a), math.sin(a), 0]); side = np.array([-d[1], d[0], 0]); V, C = [], []; n = 12
            for j in range(n):
                t = j/n; e = d*math.cos(up)+np.array([0, 0, math.sin(up)]); p2 = p+e*L/n; up -= .20+.12*t; w0, w1 = [.30*math.sin(math.pi*min(1, .12+x*.95))**.7 for x in (t, t+1/n)]
                for sg in (-1, 1):
                    dz = np.array([0, 0, -.35*w0*(1+q.random()*.6)]); g = .0 if q.random() < .7 else .05; V.append([p+e*g, p2, p2+side*sg*w1+dz, p+side*sg*w0+dz+e*g]); C.append(K[min(4, max(0, int((.42+.32*(sg*side[0] < 0)+.25*(k < 3)+q.gauss(0, .1))*5)))])
                p = p2
            polys('bl', np.array(V), None, np.array(C), m)
        if s == 0:
            for r in range(5):
                for k in range(9): a = k*.7; sphere('bn', (x0+.35+math.cos(a)*.13, y0-.2+math.sin(a)*.13, h-.45-r*.13), (.05, .05, .11), mat('bnf', 0xb8c840, rough=.5), seg=8, rings=6)
@sprite('pandanus', 32, n=3, collide=.2)
def pandanus(i):
    q = random.Random(i+2); cols = [0x1c4a2a, 0x2c6632, 0x46863c, 0x74a84c, 0xa8c468]; m = leafmat('pd', cols, .35); K = hexs(cols); b = bark('pdk', 0x9a8466)
    for h in range(4+i):
        x, y, z = q.uniform(-1.5, 1.5), q.uniform(-.5, .5), q.uniform(1.0, 2.2); trunk([(x*.55, y, 0), (x*.7, y, z*.6), (x, y, z)], .07, .06, b)
        for k in range(4): a = k*1.6; tube('pr', [(x*.62, y, z*.45), (x*.55+math.cos(a)*.35, y+math.sin(a)*.35, 0)], .025, b, seg=5)
        V, C = [], []
        for k in range(44):
            a = k*2.39996; up = 1.4-1.7*k/44; d = np.array([math.cos(a), math.sin(a), 0]); side = np.array([-d[1], d[0], 0])*.05; p = np.array([x, y, z]); L = q.uniform(.8, 1.2); e1 = d*math.cos(up)+np.array([0, 0, math.sin(up)]); m1 = p+e1*L*.55; e2 = d*math.cos(up-1.1)+np.array([0, 0, math.sin(up-1.1)]); m2 = m1+e2*L*.5
            c = K[min(4, max(0, int((.7-.5*k/44+q.gauss(0, .12))*5)))]; V += [[p-side, m1-side, m1+side, p+side], [m1-side, m2, m2, m1+side]]; C += [c, c*.95]
        polys('pdl', np.array(V), None, np.clip(np.array(C), 0, 1), m)
        if q.random() < .6: sphere('pf', (x+.12, y-.25, z-.12), .14, mat('pdf', 0xf08a2a, rough=.6, bump=(1, 40, .03)), seg=12, rings=8)
@sprite('mangrove', 28, n=3)
def mangrove(i):
    b = bark('mvk', 0x6a5240); q = random.Random(i)
    for k in range(26): x, y = q.uniform(-2.4, 2.4), q.uniform(-.6, .6); tube('r', [(x*1.12, y, 0), (x*1.03, y, .7), (x*.8, y*.8, 1.25)], .035, b, seg=5)
    crown([((q.uniform(-2.2, 2.2), q.uniform(-.5, .5), 1.7+q.uniform(-.2, .5)), (1.05, .9, .72)) for _ in range(9)], 90, .20, [0x14401e, 0x1e5a26, 0x32762e, 0x54963c, 0x84b850], leafmat('mv', [0], .35))
@sprite('bamboo', 28, n=2, sway=1, collide=.15)
def bamboo(i):
    q = random.Random(i+3); cols = [0x2a5a24, 0x427a2e, 0x649a3a, 0x92bc50, 0xc0d870]; g = mat('bmb', 0x9ab04a, rough=.45, noise=(.15, 2)); P, N = [], []
    for k in range(30):
        x, y = q.gauss(0, .5), q.gauss(0, .35); a = math.atan2(y, x); L = q.uniform(6.5, 9); b = q.uniform(.8, 2.6); pts = [(x+math.cos(a)*b*(t/8)**2.2, y+math.sin(a)*b*.6*(t/8)**2.2, L*(t/8)-1.6*(t/8)**4) for t in range(9)]; tube('bm', pts, .05, g, seg=6, taper=[1-.8*t/8 for t in range(9)])
        for j in range(150): t = q.uniform(.3, 1); c = pts[min(7, int(t*8))]; P.append((c[0]+q.gauss(0, .35), c[1]+q.gauss(0, .3), L*t-1.6*t**4+q.gauss(0, .3))); N.append((math.cos(a), math.sin(a)-.6, .6))
    leaves(np.array(P), np.array(N), .34, cols, leafmat('bbl', cols, .45), .20, .6, .9)
# ---------------------------------------------------------------- low things
def bushes(i, cols, n=5, h=.75, w=1.5, size=.13, name='bs', flowers=None, seed=0):
    q = random.Random(i+seed); B = [((q.uniform(-w, w), q.uniform(-.35, .35), h*q.uniform(.55, .8)), (h*q.uniform(.75, 1.05), h*.8, h*q.uniform(.62, .85))) for _ in range(n)]; crown(B, 300, size, cols, leafmat(name, cols, .35))
    if flowers:
        P, N = [], []
        for c, r in B: p, nn = blobpts(c, [k*1.05 for k in r], flowers[1], .35); s = p[:, 2] > .15; P.append(p[s]); N.append(nn[s])
        leaves(np.concatenate(P), np.concatenate(N), flowers[2], flowers[0], leafmat(name+'f', [0], .4), .95, .45)
@sprite('bush', 36, n=5)
def bush(i): bushes(i, BROAD if i % 2 else [0x1a4420, 0x2a6028, 0x427e32, 0x6a9e40, 0x9cc058], 5+i % 3, .62+.1*(i % 3), 1.0+.25*(i % 3), .12, 'bs'+str(i % 2))
@sprite('bougain', 36, n=4)
def bougain(i): bushes(i, BROAD, 6, .85, 1.3, .12, 'bg', (([0x9a1a5a, 0xc82a7a, 0xe8509a, 0xff8ac0], [0x9a1a3a, 0xd03050, 0xf0607a, 0xff9ab0], [0xc85a1a, 0xe8842a, 0xffae4a, 0xffd080], [0xb050c0, 0xd070d8, 0xe898ec, 0xf6c8f8])[i], 520, .105), 30)
@sprite('hibiscus', 36, n=2)
def hibiscus(i): bushes(i, BROAD, 6, .85, 1.3, .14, 'hb', (([0xb81a1a, 0xe03028, 0xff5a48], [0xd8a020, 0xf4c83a, 0xffe48a])[i], 42, .24), 60)
@sprite('tuft', 40, n=5)
def tuft(i):
    q = random.Random(i); cols = [0x2a5a22, 0x447e2e, 0x6a9e3a, 0x98c04e, 0xc4d878]; V, C = [], []; K = hexs(cols)
    for k in range(150): x, y = q.gauss(0, .42), q.gauss(0, .16); h = q.uniform(.3, .85)*(1-abs(x)*.5); b = q.gauss(0, .22); w = .014; m1 = np.array([x+b*.35, y, h*.6]); V += [[(x-w, y, 0), (m1[0]-w, y, m1[2]), (m1[0]+w, y, m1[2]), (x+w, y, 0)], [(m1[0]-w, y, m1[2]), (x+b, y-.05, h), (x+b, y-.05, h), (m1[0]+w, y, m1[2])]]; c = K[min(4, max(0, int(q.gauss(.5, .22)*5)))]; C += [c*.85, c*1.1]
    polys('tf', np.array(V, float), None, np.clip(np.array(C), 0, 1), leafmat('tf', cols, .45))
@sprite('flowers', 40, n=5)
def flowers(i):
    q = random.Random(i+7); cols = [0x2a5a22, 0x447e2e, 0x6a9e3a, 0x98c04e]; P = np.array([(q.uniform(-1.6, 1.6), q.uniform(-.3, .3), q.uniform(.05, .32)) for _ in range(900)]); leaves(P, np.tile([0, -.5, 1.], (900, 1)), .13, cols, leafmat('fw', cols, .4), .35, .8)
    c = ([0xffffff, 0xfff0c0], [0xf2c82a, 0xffe060], [0xe85a9a, 0xff9ac8], [0xe8782a, 0xffaa4a], [0x8a5ad8, 0xb890f0])[i]; n = 110; P = np.array([(q.uniform(-1.6, 1.6), q.uniform(-.35, .3), q.uniform(.26, .52)) for _ in range(n)]); leaves(P, np.tile([0, -1., .9], (n, 1)), .115, c, leafmat('fwf', [0], .3), 1.0, .25); leaves(P+[0, -.02, .01], np.tile([0, -1., .9], (n, 1)), .045, [0xf2a01a], leafmat('fwc', [0], .1), 1.0, .1)
@sprite('reeds', 34, n=3, sway=1)
def reeds(i):
    """芒草: silvergrass with its plumes"""
    q = random.Random(i); cols = [0x4a6a2a, 0x74903a, 0xa0b050, 0xc8c878]; V, C = [], []; K = hexs(cols)
    for k in range(170): x = q.gauss(0, .7); h = q.uniform(.9, 1.7); b = q.gauss(0, .5); y = q.gauss(0, .15); w = .013; m1 = (x+b*.3, y, h*.65); V += [[(x-w, y, 0), (m1[0]-w, y, m1[2]), (m1[0]+w, y, m1[2]), (x+w, y, 0)], [(m1[0]-w, y, m1[2]), (x+b, y-.1, h*.95), (x+b, y-.1, h*.95), (m1[0]+w, y, m1[2])]]; c = K[min(3, max(0, int(q.gauss(.5, .25)*4)))]; C += [c*.85, c]
    for k in range(26):
        x = q.gauss(0, .7); h = q.uniform(1.7, 2.4); b = q.gauss(.25, .2); tube('stk', [(x, 0, 0), (x+b*.4, 0, h*.7), (x+b, 0, h)], .010, mat('stk', 0xa89a5a), seg=4)
        for j in range(34): t = j/34; p = np.array([x+b*(.55+.45*t)+q.gauss(0, .02), q.gauss(0, .02), h*(.74+.26*t)]); d = np.array([q.gauss(.10, .06), q.gauss(0, .05), .10]); V.append([p-[.012, 0, 0], p+d*.6-[.016, 0, 0], p+d*1.3, p+d*.6+[.016, 0, 0]]); C.append(np.array([.95, .90, .80])*q.uniform(.82, 1.02))
    polys('rd', np.array(V, float), None, np.clip(np.array(C), 0, 1), leafmat('rd', cols, .4))
def boulder(p, r, seed, m):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); q = random.Random(seed); from mathutils import noise as mn; off = Vector((q.random()*99, q.random()*99, q.random()*99)); cuts = [(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.2, 1))).normalized(), q.uniform(.55, .85)) for _ in range(9)]
    for v in bm.verts:
        c = v.co.copy()
        for n, d in cuts: k = c.dot(n); c = c-n*(k-d)*.85 if k > d else c
        c *= 1+.16*mn.noise(c*1.4+off)+.06*mn.noise(c*4+off); v.co = Vector((c.x*r[0], c.y*r[1], c.z*r[2]))
    me = bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('rock', me); link(o); o.location = p; me.materials.append(m); return o
ROCK = lambda n='rk', c=0x8e8474: mat(n, c, rough=.95, noise=(.28, 3.2), bump=(.8, 9, .06))
@sprite('rock', 34, n=5)
def rock(i):
    q = random.Random(i); m = ROCK(); n = 2+i % 3
    for k in range(n): r = q.uniform(.45, .85)*(1 if k == 0 else .6); boulder((q.uniform(-.7, .7)*(k > 0), q.uniform(-.2, .2)-.1*k, r*.42), (r*1.15, r, r*.85), i*9+k, m)
@sprite('searock', 32, n=5, below=0, sink=1)
def searock(i):
    q = random.Random(i+30); m = mat('srk', 0x6e6252, rough=.85, noise=(.3, 3), bump=(.9, 8, .08)); w = mat('foam', 0xf4faff, rough=.8, emit=0xe0f0ff, estr=.25)
    for k in range(4): r = q.uniform(.5, 1.0)*(1.15 if k == 0 else .7); boulder((q.uniform(-1.3, 1.3)*(k > 0), q.uniform(-.2, .2), r*.40), (r*1.2, r, r*.95), i*11+k, m)
    P = np.array([(q.uniform(-2.0, 2.0), -.75+q.gauss(0, .1), abs(q.gauss(0, .07))) for _ in range(260)]); leaves(P, np.tile([0, -1., 1.], (260, 1)), .17, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .8, .4)
@sprite('coral', 32, n=3, sink=1)
def coral(i):
    m = mat('crl', 0x9a8c72, rough=1, noise=(.3, 5), bump=(1.2, 16, .12)); q = random.Random(i+70)
    for k in range(5): r = q.uniform(.4, .8); boulder((q.uniform(-1.4, 1.4), q.uniform(-.2, .2), r*.5), (r*1.1, r, r*1.1), i*13+k+200, m)
def mound(i, W, H, D, face, slope, ncol, seed):
    """a wooded hillside: hundreds of little crowns over a bank of earth"""
    q = random.Random(seed); from mathutils import noise as mn; off = Vector((seed*3.1, 0, 0))
    def h(x, y): u = x/W; env = max(0, 1-abs(u*2)**2.6) if not slope else max(0, min(1, (.5-u)*1.25))**.8; return H*env*(.80+.30*mn.noise(Vector((x*.09, y*.09, 0))+off))*min(1, max(0, (y+D*.5)/(D*.6)))**.6
    n = 40; V = [(-W/2+W*a/n, -D/2+D*b/n, h(-W/2+W*a/n, -D/2+D*b/n)-.3) for a in range(n+1) for b in range(n+1)]; F = [(a*(n+1)+b, (a+1)*(n+1)+b, (a+1)*(n+1)+b+1, a*(n+1)+b+1) for a in range(n) for b in range(n)]; mesh_obj('bank', V, F, mat('bank', 0x2a4a24, rough=1), smooth=True)
    cols = [0x123a1a, 0x1c5022, 0x2a6a2a, 0x3e8434, 0x60a040, 0x8cbc54]; P, N, B = [], [], []
    for k in range(int(W*D*1.15)):
        x, y = q.uniform(-W/2, W/2), q.uniform(-D/2, D/2); z = h(x, y)
        if z < .4: continue
        r = q.uniform(.7, 1.45); p, nn = blobpts((x, y, z+r*.30), (r, r, r*.85), int(52*r*r), .7); nz = nn/np.linalg.norm(nn, axis=1, keepdims=True); tone = q.gauss(0, .10); P.append(p); N.append(nn); B.append(.16+.52*(nz[:, 2]*.5+.5)+tone); sphere('in', (x, y, z+r*.3), (r*.8, r*.8, r*.7), mat('inh', 0x163418, rough=1), seg=8, rings=6)
    leaves(np.concatenate(P), np.concatenate(N), .36, cols, leafmat('hl', cols, .25), .7, .45, 0, np.concatenate(B))
@sprite('hill', 13, n=4, el=1.5)
def hill(i): mound(i, (34, 38, 30, 42)[i], (17, 21, 15, 24)[i], 16, 1, True, 5, 5+i)
@sprite('knoll', 15, n=3, el=1.5)
def knoll(i): mound(i, (30, 24, 36)[i], (9, 11, 8)[i], 14, 1, False, 5, 50+i)
@sprite('dune', 22, n=3, el=1.5)
def dune(i):
    from mathutils import noise as mn
    W, D, H = 14, 9, 3.6; n = 90; V = []; off = Vector((i*7.7, 0, 0))
    for a in range(n+1):
        for b in range(n+1): x, y = -W/2+W*a/n, -D/2+D*b/n; u, v = x/W*2, y/D*2; e = max(0, 1-u*u)*max(0, 1-v*v*.8); V.append((x, y, H*e*(.75+.35*mn.noise(Vector((x*.22, y*.3, 0))+off))+.05*math.sin(x*5+y*2+3*mn.noise(Vector((x*.4, y*.4, 0))))*e))
    mesh_obj('d', V, [(a*(n+1)+b, (a+1)*(n+1)+b, (a+1)*(n+1)+b+1, a*(n+1)+b+1) for a in range(n) for b in range(n)], mat('sand', 0xe0c890, rough=1, noise=(.06, 4), bump=(.3, 30, .02)), smooth=True)
@sprite('cane', 30, n=2, sway=1)
def cane(i):
    """a stand of sugar cane, three metres tall and thick as a wall"""
    q = random.Random(i); cols = [0x34602a, 0x52843a, 0x78a44a, 0xa4c260, 0xd0d880]; V, C = [], []; K = hexs(cols); g = mat('cst', 0xa89a58, rough=.6)
    for k in range(150):
        x, y = q.uniform(-2.4, 2.4), q.uniform(-.7, .7); h = q.uniform(1.7, 2.4); tube('c', [(x, y, 0), (x+q.gauss(0, .06), y, h)], .022, g, seg=5)
        for j in range(9): a = q.random()*6.28; z = h*q.uniform(.55, 1.02); L = q.uniform(.8, 1.35); d = np.array([math.cos(a), math.sin(a)*.6, 0]); p = np.array([x, y, z]); m1 = p+d*L*.35+[0, 0, L*.45]; e = m1+d*L*.45-[0, 0, L*.22]; w = np.array([.028, 0, 0]); c = K[min(4, max(0, int((.25+.5*(z/2.4)+q.gauss(0, .16))*5)))]; V += [[p-w*.6, m1-w, m1+w, p+w*.6], [m1-w, e, e, m1+w]]; C += [c*.9, c*1.06]
    polys('cn', np.array(V, float), None, np.clip(np.array(C), 0, 1), leafmat('cn', cols, .45))
if __name__ == '__main__': main('nature')
