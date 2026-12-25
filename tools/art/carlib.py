"""The ten convertibles: a lofted body on a subdivision cage, wheels, cockpit, lamps and trim, all from numbers."""
from artlib import *

def keyed(keys):
    def f(t):
        if t <= keys[0][0]: return keys[0][1]
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                u = (t-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*u*u*(3-2*u) if len(b) < 3 else a[1]+(b[1]-a[1])*u
        return keys[-1][1]
    return f

def paint_mats(S):
    """body paint is rendered as neutral grey: the game lays the colour on from a ramp.  R=1 paint, R=.5 second colour"""
    M = {}
    M['paint'] = mat('paint', 0xa8a8a8, rough=.32, metal=.0, coat=1.0, spec=.5, idc=(1, 0, 0))
    M['paint2'] = mat('paint2', 0xb0b0b0, rough=.32, coat=1.0, idc=(.5, 0, 0))
    M['black'] = mat('black', 0x101014, rough=.45, spec=.4)
    M['gloss'] = mat('gloss', 0x08080c, rough=.12, coat=1.0)
    M['trim'] = mat('trim', 0x1c1c22, rough=.5)
    M['chrome'] = mat('chrome', 0xe8ecf0, rough=.12, metal=1.0)
    M['alu'] = mat('alu', 0xc4c8ce, rough=.3, metal=.9)
    M['rim'] = mat('rim', S.get('rimCol', 0xd8dce0), rough=.28, metal=.75)
    M['tyre'] = mat('tyre', 0x17171b, rough=.85, idc=(0, .25, 0))
    M['tread'] = mat('tread', 0x1b1b20, rough=.9, idc=(0, .25, 0))
    M['disc'] = mat('disc', 0x9a9ea4, rough=.35, metal=1.0)
    M['int'] = mat('int', S.get('interior', 0x5a3a28), rough=.55, noise=(.06, 9))
    M['int2'] = mat('int2', S.get('interior2', 0x241c1c), rough=.7)
    M['glass'] = mat('glass', 0x9cc4dc, rough=.05, coat=1.0, alpha=.34)
    M['tail'] = mat('tail', 0xc0141a, rough=.12, coat=1.0, emit=0xff2a14, estr=S.get('tailE', .55), idc=(0, 0, 1))
    M['tail2'] = mat('tail2', 0x8a0c10, rough=.12, coat=1.0, emit=0xff2010, estr=.18, idc=(0, 0, .75))
    M['amber'] = mat('amber', 0xe87a14, rough=.12, coat=1.0, emit=0xff8a1a, estr=.45, idc=(0, 0, .25))
    M['rev'] = mat('rev', 0xf0f0ea, rough=.15, coat=1.0)
    M['head'] = mat('head', 0xf6f4e8, rough=.08, coat=1.0, emit=0xfff4d0, estr=.5, idc=(0, 0, .5))
    M['neon'] = mat('neon', 0x3af0ff, rough=.2, emit=0x3af0ff, estr=1.6, idc=(0, 0, .5))
    M['plate'] = mat('plate', 0xf2f2ee, rough=.4)
    M['plateT'] = mat('plateT', 0x141a2a, rough=.5)
    M['pipe'] = mat('pipe', 0xb8bcc4, rough=.18, metal=1.0)
    M['hole'] = mat('hole', 0x040406, rough=.9)
    return M

def body(S, M):
    """returns the painted shell.  Every station: half widths and heights, from the tail (u=0) to the nose (u=1)"""
    L, N = S['L'], S.get('N', 34)
    f = {k: keyed(v) for k, v in S['sec'].items()}
    # 8 points of the half section: floor, sill, flank low, waist, shoulder, crown, deck, centre
    V = []; rows = N+1; C = 8
    dy = S.get('rake')          # how far each point is set back at the tail: a cut-off (Kamm) tail leans
    for i in range(rows):
        u = i/N; y = -L/2+L*u
        zb, w = f['zb'](u), f['w'](u); zw, zs, zc, zd = f['zw'](u), f['zs'](u), f['zc'](u), f['zd'](u); wt = f['wt'](u); ws = f['ws'](u) if 'ws' in f else 1-.035
        P = [(0, zb), (w*.80, zb), (w*ws, zb+.10*(zw-zb)+.04), (w, zw), (w*S.get('tuck', .955), lerp(zw, zs, .80)), (wt, zs), (wt*.62, zd), (0, zc)]
        for k, (x, z) in enumerate(P):
            yy = y
            if dy and u < .12: yy += dy[k]*(1-u/.12)
            if S.get('nose') and u > .88: yy -= S['nose'][k]*((u-.88)/.12)
            V.append((x, yy, z))
    F = []
    for i in range(N):
        for k in range(C-1): a = i*C+k; F.append((a, a+1, a+C+1, a+C))
    # the two ends
    for r, flip in ((0, False), (N, True)):
        b = r*C
        for q in ((0, 7, 6, 1), (1, 6, 5, 2), (2, 5, 4, 3)):
            q = tuple(b+j for j in q); F.append(q[::-1] if flip else q)
    o = mesh_obj('body', V, F, M['paint'], smooth=True)
    mm = mod(o, 'MIRROR'); mm.use_clip = True; mm.merge_threshold = .002
    # creases: the ends' rims, the shoulder line, whatever the car asks for
    me = o.data; cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); cs = S.get('crease', {}); endc = S.get('endc', .55)
    for e in me.edges:
        a, b = e.vertices; ra, ka, rb, kb = a//C, a % C, b//C, b % C; v = 0
        if ra == rb and ra in (0, N): v = endc if abs(ka-kb) == 1 else 0
        if ka == kb: v = max(v, cs.get(ka, 0))
        cr.data[e.index].value = v
    mod(o, 'SUBSURF', levels=3, render_levels=3)
    return o
def lerp(a, b, t): return a+(b-a)*t

def cut(o, tool, m=None, op='DIFFERENCE'):
    b = mod(o, 'BOOLEAN', object=tool, operation=op, solver='EXACT')
    try: b.material_mode = 'TRANSFER'
    except Exception: pass
    tool.hide_render = True; tool.hide_viewport = False; tool.display_type = 'WIRE'
    return b

def wheel(S, M, x, y, r, w, sg, front=False):
    """a tyre with a tread, a rim with its spokes and a disc behind; sg +1 on the right"""
    root = empty('wheel', (x, y, r)); rr = r*S.get('rimR', .64)
    # tyre
    p = [(rr*1.0, -w*.46), (rr*1.06, -w*.5), (r*.93, -w*.5), (r*.985, -w*.43), (r, -w*.36), (r, w*.36), (r*.985, w*.43), (r*.93, w*.5), (rr*1.06, w*.5), (rr, w*.46)]
    lathe('tyre', p, M['tyre'], seg=40, axis='X', parent=root)
    n = 26
    for i in range(n):                                       # tread blocks, enough to catch the light from behind
        a = 2*math.pi*i/n
        for j in (-1, 0, 1):
            b = box('tr', (j*w*.24, math.cos(a+j*.06)*r, math.sin(a+j*.06)*r), (w*.2, r*.14, r*.028), M['tread'], parent=root); b.rotation_euler = (a+j*.06+math.pi/2, 0, 0)
    # barrel and face
    f = w*.5*sg
    lathe('barrel', [(rr*.98, -w*.44), (rr*.90, -w*.3), (rr*.90, w*.3), (rr*.98, w*.44)], M['rim'], seg=40, axis='X', parent=root)
    cyl('disc', (0, 0, 0), rr*.72, .03, M['disc'], axis='X', seg=32, parent=root)
    cyl('back', (-sg*w*.1, 0, 0), rr*.9, .02, M['hole'], axis='X', seg=32, parent=root)
    k = S.get('rim', 'star'); fx = f*.72
    if k == 'star':
        for i in range(5):
            a = 2*math.pi*i/5+math.pi/2; b = box('sp', (fx, math.cos(a)*rr*.5, math.sin(a)*rr*.5), (.03, rr*.92, rr*.30), M['rim'], bevel=.012, parent=root); b.rotation_euler = (a, 0, 0)
        cyl('hub', (fx+sg*.01, 0, 0), rr*.24, .05, M['rim'], axis='X', bevel=.008, parent=root)
    elif k == 'mesh':
        for i in range(16):
            a = 2*math.pi*i/16; b = box('sp', (fx, math.cos(a)*rr*.55, math.sin(a)*rr*.55), (.025, rr*.8, rr*.07), M['rim'], parent=root); b.rotation_euler = (a+(.25 if i & 1 else -.25), 0, 0)
        cyl('hub', (fx+sg*.01, 0, 0), rr*.26, .05, M['rim'], axis='X', bevel=.008, parent=root)
    elif k == 'wire':
        for i in range(36):
            a = 2*math.pi*i/36; a2 = a+(.5 if i & 1 else -.5)
            tube('sp', [(f*.35 if i & 1 else fx*1.1, math.cos(a2)*rr*.18, math.sin(a2)*rr*.18), (fx*.5, math.cos(a)*rr*.92, math.sin(a)*rr*.92)], .005, M['chrome'], seg=4, parent=root)
        cyl('hub', (fx+sg*.02, 0, 0), rr*.2, .09, M['chrome'], axis='X', bevel=.01, parent=root)
        for i in range(2): b = box('ear', (fx+sg*.07, 0, 0), (.02, rr*.62, rr*.09), M['chrome'], bevel=.006, parent=root); b.rotation_euler = (i*math.pi/2, 0, 0)
    elif k == 'disc':
        cyl('cov', (fx, 0, 0), rr*.93, .02, M['rim'], axis='X', seg=40, bevel=.006, parent=root)
        for i in range(10): a = 2*math.pi*i/10; cyl('ho', (fx+sg*.008, math.cos(a)*rr*.68, math.sin(a)*rr*.68), rr*.1, .02, M['hole'], axis='X', seg=12, parent=root)
        cyl('hub', (fx+sg*.015, 0, 0), rr*.2, .04, M['alu'], axis='X', bevel=.008, parent=root)
    elif k == 'cone':
        lathe('cap', [(0, sg*.03), (rr*.3, sg*.028), (rr*.62, 0), (rr*.95, 0)], M['rim'], seg=40, axis='X', c=(fx, 0, 0), parent=root)
        for i in range(8): a = 2*math.pi*i/8; b = box('sl', (fx+sg*.004, math.cos(a)*rr*.78, math.sin(a)*rr*.78), (.012, rr*.16, rr*.28), M['hole'], parent=root); b.rotation_euler = (a, 0, 0)
    return root

LASTSEAT = [None]; SEAT = {}
def seat(S, M, x, y, z, w=.50, h=.62, hr=True):
    LASTSEAT[0] = (abs(x), y, z)
    e = empty('seat', (x, y, z)); R = S.get('recline', 14)*D2R
    b = box('back', (0, -.10, h*.46), (w, .16, h), M['int'], bevel=.06, seg=4, parent=e); b.rotation_euler = (R, 0, 0)
    for sx in (-1, 1): q = box('bol', (sx*w*.42, -.02, h*.42), (w*.18, .2, h*.8), M['int'], bevel=.045, seg=3, parent=e); q.rotation_euler = (R, 0, 0)
    box('cush', (0, .22, .02), (w, .5, .16), M['int'], bevel=.05, seg=3, parent=e)
    if hr:
        q = box('hr', (0, -.10-math.tan(R)*h*.62, h*1.06), (w*.52, .10, .17), M['int'], bevel=.04, seg=3, parent=e); q.rotation_euler = (R, 0, 0)
        for sx in (-1, 1): tube('hp', [(sx*.06, -.10-math.tan(R)*h*.4, h*.9), (sx*.06, -.10-math.tan(R)*h*.6, h*1.02)], .008, M['chrome'], seg=4, parent=e)
    return e

def windscreen(S, M, y0, z0, w0, y1, z1, w1, chrome=False, glass=True, mid=.06, r=.018):
    """a curved screen: foot at (y0, z0) half width w0, top at (y1, z1) half width w1"""
    fm = M['chrome'] if chrome else M['black']; n = 9; bot = []; top = []
    for i in range(n):
        t = -1+2*i/(n-1); bow = (1-t*t)
        bot.append((w0*t, y0+mid*bow*1.6, z0+.012*bow)); top.append((w1*t, y1+mid*bow, z1+.012*bow))
    tube('fr', bot[::-1]+top if False else [bot[0]]+top+[bot[-1]], r, fm, seg=8)
    if glass:
        g = mesh_obj('glass', bot+top, [(i, i+1, n+i+1, n+i) for i in range(n-1)], M['glass'], smooth=True)
    return bot, top

REC = dict(pipes=[], plate=None)
def tail_plate(M, y, z, s='KR-1993', w=.34, h=.15, tilt=0):
    REC['plate'] = (0, y-.012, z, w, h)
    e = empty('plate', (0, y, z)); e.rotation_euler = (tilt, 0, 0)
    box('pl', (0, 0, 0), (w, .012, h), M['plate'], bevel=.008, parent=e)
    box('pf', (0, -.004, 0), (w*.95, .012, h*.88), mat('platef', 0xffffff, rough=.4), bevel=.004, parent=e)
    return e
def exhaust(M, x, y, z, r=.04, l=.16):
    REC['pipes'].append((x, y-l/2, z))
    lathe('ex', [(r*.8, -l/2), (r, -l/2), (r, l/2), (r*.8, l/2), (r*.78, -l/2+.02)], M['pipe'], seg=20, axis='Y', c=(x, y, z)); cyl('exh', (x, y+.0, z), r*.8, l*.7, M['hole'], axis='Y', seg=16)
def mirror(S, M, x, y, z, sg, chrome=False, paint=True, s=1.0):
    m = M['chrome'] if chrome else M['paint'] if paint else M['black']
    if chrome:
        tube('ms', [(x-sg*.04, y, z-.10), (x, y, z)], .009, M['chrome'], seg=6); sphere('mh', (x+sg*.03, y+.02, z+.02), (.075*s, .045*s, .055*s), m); cyl('mg', (x+sg*.03, y-.022*s, z+.02), .052*s, .01, M['glassm'], axis='Y', seg=20)
    else:
        box('ma', (x, y+.01, z-.03), (.10, .05, .03), M['black'], bevel=.01); box('mh', (x+sg*.09, y+.02, z+.02), (.19*s, .11*s, .115*s), m, bevel=.03, seg=3); box('mg', (x+sg*.09, y-.036*s, z+.02), (.16*s, .012, .085*s), M['glassm'], bevel=.004)
