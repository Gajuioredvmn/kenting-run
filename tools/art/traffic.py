"""Everything else on the road, seen from behind at nine angles.  The origin is the middle of the tail on the ground."""
from carlib import *
from crew import person, limb, SK
YT = [-46, -32, -20, -10, 0, 10, 20, 32, 46]
V = {}
def veh(id, ppm=60, **k):
    def d(f): V[id] = (f, ppm, k); return f
    return d
def tm(S=None):
    M = common_t(S or {}); return M
def common_t(S):
    M = paint_mats(S); M['glassm'] = mat('glassm', 0x9ab8cc, rough=.05, metal=1.0)
    M['win'] = mat('win', 0x16202c, rough=.06, coat=1.0, spec=.9); M['bump'] = mat('bump', 0x2a2a30, rough=.6); M['steel'] = mat('steel', 0x8a8e96, rough=.45, metal=.6, noise=(.12, 6)); M['wood'] = mat('wood', 0x8a5a30, rough=.8, noise=(.18, 8)); M['white'] = mat('white', 0xeeeee8, rough=.4, coat=.4); M['red'] = mat('redp', 0xd0202a, rough=.4, coat=.4); M['yellow'] = mat('yel', 0xf4be1e, rough=.4, coat=.4); M['dirt'] = mat('dirt', 0x8a7458, rough=1, noise=(.25, 5), bump=(.8, 9, .05)); M['rubber'] = mat('rub', 0x1a1a1e, rough=.8)
    return M
def shift(dy):
    for o in bpy.data.objects:
        if o.parent is None and o.type not in ('LIGHT', 'CAMERA'): o.location.y += dy
def twheels(S, M, ys, r, tr, w, dual=False):
    for y in ys:
        for sg in (-1, 1): wheel(S, M, sg*tr, y, r, w, sg)
def green(S, M, y0, y1, zb, y2, y3, zr, wb, wr, posts=(), m='paint', win='win', back=True):
    """the glasshouse: belt from y0 (rear) to y1 (front) at zb, roof from y2 to y3 at zr, half widths wb and wr"""
    n = 7; Vv = []; F = []
    def ring(ya, yb, z, w, r): return [(-w+r, ya, z), (w-r, ya, z), (w, ya+r*1.4, z), (w, yb-r*1.4, z), (w-r, yb, z), (-w+r, yb, z), (-w, yb-r*1.4, z), (-w, ya+r*1.4, z)]
    A = ring(y0, y1, zb, wb, .10); B = ring(y2, y3, zr-.05, wr+.02, .12); C = ring(y2+.05, y3-.06, zr, wr-.06, .12)
    Vv = A+B+C; F = [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]+[(8+i, 8+(i+1) % 8, 16+(i+1) % 8, 16+i) for i in range(8)]+[tuple(range(16, 24))]
    o = mesh_obj('gh', Vv, F, M[m], smooth=True); mod(o, 'BEVEL', width=.02, segments=2, limit_method='ANGLE', angle_limit=.5)
    def quad(p, q, r, s, inset=.08, m=win, off=.012, name='win'):
        p, q, r, s = map(Vector, (p, q, r, s)); c = (p+q+r+s)/4; nrm = (q-p).cross(s-p).normalized()
        L = [];
        for a, b, d in ((p, q, s), (q, p, r), (r, s, q), (s, r, p)): u = (b-a).normalized()*inset; v = (d-a).normalized()*inset; L.append(a+u+v+nrm*off)
        g = mesh_obj(name, L, [(0, 1, 2, 3)], M[m]); mod(g, 'SOLIDIFY', thickness=.01, offset=-1); return g
    if back: quad(A[0], A[1], B[1], B[0], .055)
    quad(A[4], A[5], B[5], B[4], .06)
    for sg, (i0, i1) in ((1, (2, 3)), (-1, (7, 6))):
        a0, a1, b0, b1 = map(Vector, (A[i0], A[i1], B[i0], B[i1])); ts = [0]+list(posts)+[1]
        for t0, t1 in zip(ts, ts[1:]):
            p, q = a0.lerp(a1, t0), a0.lerp(a1, t1); r, s = b0.lerp(b1, t1), b0.lerp(b1, t0)
            quad(p, q, r, s, .045) if sg > 0 else quad(q, p, s, r, .045)
    return o
def rearlamps(M, y, z, x0, x1, h, kinds=('tail', 'amber', 'rev'), split=(.55, .8), rotz=.0):
    for sg in (-1, 1):
        a = x1
        for k, f in zip(kinds, list(split)+[1]):
            b = x1-(x1-x0)*f; w = a-b; box('lamp', (sg*(a+b)/2, y, z), (w-.006, .05, h), M[k], bevel=.012); a = b
def plain_plate(M, y, z, w=.34, h=.15): box('pl', (0, y, z), (w, .014, h), M['plate'], bevel=.006); box('pt', (0, y-.009, z), (w*.74, .004, h*.42), mat('ptxt', 0x3a3e48, rough=.7))

def sedan(S, M, kind='sedan'):
    L = 4.5; S.update(L=L, rimCol=0xb8bcc2, rim='cone', yr=-1.28, yf=1.32, rr=.31, rf=.31, tr=.74, tf=.73, wr=.20, wf=.20,
      sec=dict(zb=[(0, .32), (.10, .22), (.5, .20), (.92, .20), (1, .28)], w=[(0, .82), (.06, .855), (.24, .875), (.5, .875), (.8, .865), (.94, .83), (1, .76)], zw=[(0, .62), (.5, .60), (1, .50)],
        zs=[(0, .92), (.06, .945), (.24, .95), (.5, .92), (.75, .88), (.92, .78), (1, .62)], zc=[(0, .93), (.06, .96), (.24, .97), (.5, .94), (.72, .92), (.92, .79), (1, .62)], zd=[(0, .93), (.06, .955), (.24, .965), (.5, .935), (.72, .91), (.92, .785), (1, .62)], wt=[(0, .72), (.5, .76), (.94, .70), (1, .62)]),
      crease={4: .3, 5: .3}, endc=.7, tuck=.96)
    o = body(S, M); arches_t(S, M, o)
    if kind == 'hatch': green(S, M, -2.12, .95, .97, -1.66, .22, 1.43, .82, .62, (.30, .66))
    elif kind == 'wagon': green(S, M, -2.16, .95, .93, -1.98, .20, 1.45, .82, .64, (.27, .56, .80)); [tube('rr', [(sg*.60, -1.8, 1.47), (sg*.60, .0, 1.47)], .018, M['chrome'], seg=6) for sg in (-1, 1)]
    else: green(S, M, -1.52, .95, .93, -.92, .18, 1.41, .80, .60, (.22, .60))
    T = -L/2
    if kind == 'wagon': rearlamps(M, T-.0, .80, .60, .80, .30, ('tail', 'amber'), (.6,))
    else: rearlamps(M, T-.0, .76, .38, .80, .15, ('tail', 'amber', 'rev'), (.55, .80)); box('gar', (0, T-.0, .76), (.76, .035, .13), M['bump'], bevel=.01)
    box('bmp', (0, T-.02, .45), (1.66, .16, .20), M['bump'], bevel=.05, seg=3); plain_plate(M, T-.055 if kind != 'wagon' else T-.012, .76 if kind != 'wagon' else .66); exhaust(M, .5, T+.05, .27, r=.028, l=.18)
    box('hms', (0, -1.42 if kind == 'sedan' else -1.70 if kind == 'hatch' else -1.98, .985 if kind == 'sedan' else 1.40), (.30, .04, .03), M['tail'], bevel=.006); 
    for sg in (-1, 1): box('sidem', (sg*.872, 0, .56), (.02, 3.2, .05), M['bump'], bevel=.008); mirror(S, M, sg*.80, .72, 1.0, sg, s=.9, paint=False); box('hd', (sg*.878, .02, .80), (.014, .14, .026), M['bump']); box('hd', (sg*.878, -.86, .80), (.014, .14, .026), M['bump']); box('hl', (sg*.62, L/2-.02, .62), (.28, .08, .12), M['head'], bevel=.02)
    if kind == 'hatch': pass
    twheels(S, M, (S['yr'], S['yf']), .31, .74, .20); return L
def arches_t(S, M, o, r=1.14):
    for ya, ra in ((S['yr'], S['rr']), (S['yf'], S['rf'])):
        for sg in (-1, 1): c = cyl('arch', (sg*(S['tr']+.18), ya, ra), ra*r, .56, M['hole'], axis='X', seg=36); cut(o, c, M['hole'])

@veh('sedan')
def v_sedan(): S = {}; M = tm(S); shift(sedan(S, M)/2)
@veh('hatch')
def v_hatch(): S = {}; M = tm(S); L = sedan(S, M, 'hatch'); shift(L/2)
@veh('wagon')
def v_wagon():
    S = {}; M = tm(S); L = sedan(S, M, 'wagon'); case = [mat('cs1', 0x8a4a22, rough=.5), mat('cs2', 0x2a6a8a, rough=.6), mat('cs3', 0xd8b04a, rough=.7)]
    for i, (x, y, w, d, h) in enumerate(((-.28, -1.3, .50, .66, .20), (.28, -1.25, .46, .72, .24), (0, -.65, .9, .42, .18))): box('bag', (x, y, 1.50+h/2), (w, d, h), case[i], bevel=.03)
    shift(L/2)
@veh('taxi')
def v_taxi():
    S = {}; M = tm(S); L = sedan(S, M); box('sg', (0, -.35, 1.475), (.42, .16, .13), mat('txl', 0xfff0b0, rough=.3, emit=0xffe060, estr=.9, idc=(0, 0, .6)), bevel=.03); text('tx', 'TAXI', (0, -.436, 1.475), .13, M['plateT'], extrude=.003)
    for sg in (-1, 1): box('dl', (sg*.884, -.2, .72), (.012, 1.5, .10), M['black'])
    shift(L/2)
@veh('suv')
def v_suv():
    S = dict(L=4.5, rimCol=0xb8bcc2, rim='star', yr=-1.30, yf=1.36, rr=.36, rf=.36, tr=.76, tf=.76, wr=.24, wf=.24, sec=dict(zb=[(0, .42), (.10, .34), (.92, .34), (1, .42)], w=[(0, .86), (.06, .88), (.5, .89), (.94, .86), (1, .82)], zw=[(0, .74), (1, .70)], zs=[(0, 1.10), (.06, 1.12), (.5, 1.10), (.75, 1.08), (.94, 1.02), (1, .90)], zc=[(0, 1.12), (.5, 1.12), (.75, 1.12), (.94, 1.05), (1, .92)], zd=[(0, 1.12), (.5, 1.12), (.75, 1.11), (.94, 1.05), (1, .92)], wt=[(0, .80), (.94, .78), (1, .74)]), crease={4: .5, 5: .5}, endc=.8, tuck=.97)
    M = tm(S); o = body(S, M); arches_t(S, M, o); green(S, M, -2.20, 1.02, 1.10, -2.08, .50, 1.84, .84, .72, (.30, .62)); T = -2.25
    for sg in (-1, 1): box('lamp', (sg*.78, T-.0, .98), (.13, .05, .26), M['tail'], bevel=.015); box('am', (sg*.78, T-.002, .78), (.13, .05, .10), M['amber'], bevel=.012); mirror(S, M, sg*.84, .92, 1.25, sg, s=1.0, paint=False); box('fl', (sg*.90, -1.30, .70), (.07, .95, .08), M['bump'], bevel=.03); box('st', (sg*.90, .05, .42), (.14, 1.5, .05), M['alu'], bevel=.015)
    box('bmp', (0, T-.03, .56), (1.74, .18, .20), M['bump'], bevel=.04, seg=3); plain_plate(M, T-.03, .80, .32, .14).__class__ if False else None
    w = wheel(dict(rim='star', rimR=.6), M, .14, T-.12, .33, .20, -1); w.location.z = 1.04; w.rotation_euler = (0, 0, math.pi/2); box('cv', (.14, T-.235, 1.04), (.30, .02, .30), M['paint'], bevel=.1, seg=4)
    plain_plate(M, T-.04, .70, .32, .14); [tube('rr', [(sg*.62, -1.9, 1.88), (sg*.62, .3, 1.88)], .02, M['black'], seg=6) for sg in (-1, 1)]; twheels(S, M, (S['yr'], S['yf']), .36, .76, .24); shift(2.25)

def bluetruck(load):
    """小發財: the little blue truck, its drop-side bed and whatever it carries today"""
    S = dict(rimCol=0xd8dadc, rim='cone'); M = tm(S); W = .80
    box('bed', (0, 1.42, .80), (1.62, 2.80, .10), M['steel'], bevel=.01)
    for i in range(3): box('sd', (0, .02, .845+i*.085), (1.64, .05, .078), M['paint'], bevel=.012)
    for sg in (-1, 1):
        for i in range(3): box('sd', (sg*.80, 1.42, .845+i*.085), (.05, 2.78, .078), M['paint'], bevel=.012)
        for y in (.05, 1.0, 1.9, 2.78): box('ps', (sg*.832, y, .92), (.02, .06, .27), M['steel'])
        for y in (.25, .75): box('hk', (sg*.40, .0-.012, .92), (.05, .02, .12), M['steel'])
    box('fr', (0, 1.5, .62), (.66, 2.9, .16), M['black'], bevel=.01)
    # the cab
    v = [(-.78, 2.90, .55), (.78, 2.90, .55), (.78, 4.42, .55), (-.78, 4.42, .55), (-.78, 2.90, 1.28), (.78, 2.90, 1.28), (.78, 4.46, 1.18), (-.78, 4.46, 1.18), (-.72, 2.93, 1.93), (.72, 2.93, 1.93), (.70, 3.95, 1.95), (-.70, 3.95, 1.95)]
    c = mesh_obj('cab', v, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], M['paint']); mod(c, 'BEVEL', width=.05, segments=3)
    box('rw', (0, 2.895, 1.62), (1.10, .02, .42), M['win'], bevel=.01)
    for sg in (-1, 1):
        g = mesh_obj('sw', [(sg*.785, 3.05, 1.32), (sg*.785, 4.22, 1.26), (sg*.725, 3.86, 1.86), (sg*.735, 3.05, 1.86)], [(0, 1, 2, 3)], M['win']); mod(g, 'SOLIDIFY', thickness=.02)
        box('lamp', (sg*.62, -.02, .64), (.30, .05, .11), M['tail'], bevel=.01); box('am', (sg*.42, -.02, .64), (.09, .05, .11), M['amber'], bevel=.01); tube('ma', [(sg*.78, 4.1, 1.35), (sg*1.0, 4.18, 1.40), (sg*1.0, 4.18, 1.62)], .012, M['black'], seg=6); box('mh', (sg*1.0, 4.17, 1.55), (.16, .05, .28), M['black'], bevel=.02); box('fl', (sg*.68, .62, .28), (.26, .02, .30), M['rubber'])
    tube('hd', [(-.76, 2.84, .9), (-.76, 2.84, 1.62), (.76, 2.84, 1.62), (.76, 2.84, .9)], .022, M['paint'], seg=8)
    for x in (-.38, 0, .38): tube('hb', [(x, 2.84, .9), (x, 2.84, 1.62)], .014, M['paint'], seg=6)
    box('rb', (0, .02, .50), (1.5, .08, .10), M['bump'], bevel=.02); plain_plate(M, -.05, .50, .32, .14)
    rnd = random.Random(5)
    if load == 'cabbage':
        cr = mat('crate', 0x2a8a4a, rough=.6); cb = mat('cab', 0x9ad07a, rough=.7, noise=(.2, 14)); 
        for ix in range(3):
            for iy in range(4):
                for iz in range(2 if iy else 1):
                    x, y, z = -.50+ix*.50, .38+iy*.66, .99+iz*.30; box('cr', (x, y, z), (.46, .60, .24), cr, bevel=.02)
                    if iz == (1 if iy else 0): [sphere('c', (x+dx, y+dy, z+.14), .125, cb, seg=12, rings=8) for dx in (-.11, .11) for dy in (-.18, .02, .2)]
    if load == 'melon':
        w = mat('mel', 0x2e7a34, rough=.35, coat=.4, stripes=dict(axis=0, per=.07, d=.1)); w2 = mat('mel2', 0x4a9a42, rough=.35, coat=.4)
        for i in range(74): z = i//22; sphere('m', (rnd.uniform(-.58, .58)*(1-z*.16), .26+rnd.random()*2.3*(1-z*.12)+z*.12, .98+z*.20), (.17, .155, .15), rnd.choice((w, w2)), seg=12, rings=8)
    if load == 'gas':
        for ix in range(4):
            for iy in range(6): c = mat('gas', 0xb8bcc2, rough=.35, metal=.4) if (ix+iy) % 3 else mat('gas2', 0xd84a2a, rough=.4); lathe('g', [(0, 0), (.15, .02), (.16, .1), (.16, .52), (.11, .62), (.05, .66), (.05, .74), (0, .74)], c, seg=16, c=(-.54+ix*.36, .32+iy*.42, .86))
    if load == 'pine':
        pb = mat('pin', 0xd8962a, rough=.7, noise=(.25, 30), bump=(.8, 60, .02)); lf = mat('pinl', 0x4a8a3a, rough=.6)
        for i in range(64): 
            z = i//20; x, y = rnd.uniform(-.60, .60)*(1-z*.14), .24+rnd.random()*2.4*(1-z*.1)+z*.1; sphere('p', (x, y, 1.0+z*.19), (.10, .10, .13), pb, seg=10, rings=8)
            for k in range(5): a = k*1.26+i; tube('pl', [(x, y, 1.10+z*.19), (x+math.cos(a)*.09, y+math.sin(a)*.09, 1.24+z*.19)], .016, lf, seg=4, taper=[1, .1])
    if load == 'tarp':
        t = mat('tarp', 0x3a8ad0, rough=.55, bump=(.5, 4, .06)); b = box('tp', (0, 1.42, 1.28), (1.54, 2.66, .66), t, bevel=.16, seg=4); [tube('rp', [(-.80, y, .92), (-.70, y, 1.60), (.70, y, 1.60), (.80, y, .92)], .012, M['yellow'], seg=5) for y in (.4, 1.1, 1.8, 2.4)]
    if load == 'bikes':
        for i, c in enumerate((0xd8202a, 0xf2f2ee, 0x2a5ad0)): scooterbody(M, (-.46+i*.46, .30, .86), mat(f'sc{i}', c, rough=.3, coat=1), rz=.0)
    twheels(S, M, (.72, 3.62), .29, .66, .18)

for nm in ('cabbage', 'melon', 'gas', 'pine', 'tarp', 'bikes'): V['blue_'+nm] = ((lambda n: (lambda: bluetruck(n)))(nm), 58, {})

@veh('pickup')
def v_pickup():
    S = dict(L=5.0, rimCol=0xb8bcc2, rim='star', yr=-1.45, yf=1.55, rr=.36, rf=.36, tr=.77, tf=.77, wr=.24, wf=.24, sec=dict(zb=[(0, .46), (.10, .38), (.92, .36), (1, .42)], w=[(0, .88), (.5, .89), (.94, .86), (1, .82)], zw=[(0, .74), (1, .70)], zs=[(0, 1.05), (.45, 1.06), (.75, 1.05), (.94, .98), (1, .86)], zc=[(0, 1.05), (.45, 1.08), (.75, 1.09), (.94, 1.0), (1, .88)], zd=[(0, 1.05), (.45, 1.07), (.75, 1.08), (.94, 1.0), (1, .88)], wt=[(0, .82), (.94, .78), (1, .74)]), crease={4: .6, 5: .6}, endc=.9, tuck=.97)
    M = tm(S); o = body(S, M); arches_t(S, M, o); t = box('tub', (0, -1.62, 1.0), (1.44, 1.56, .90), M['trim'], bevel=.03); cut(o, t, M['trim']); green(S, M, -.70, 1.05, 1.05, -.55, .55, 1.68, .82, .68, (.45,)); T = -2.5
    for sg in (-1, 1): box('lamp', (sg*.80, T-.0, .84), (.12, .05, .26), M['tail'], bevel=.015); box('am', (sg*.80, T-.002, .66), (.12, .05, .08), M['amber'], bevel=.01); mirror(S, M, sg*.84, .95, 1.2, sg, paint=False)
    box('bmp', (0, T-.05, .50), (1.76, .16, .15), M['chrome'], bevel=.03); plain_plate(M, T-.14, .50); box('gt', (0, T-.0, .84), (1.40, .03, .30), M['paint'], bevel=.01)
    for i, (x, y, c) in enumerate(((-.3, -1.9, 0x3a6a3a), (.3, -1.85, 0x8a5a30), (0, -1.35, 0xc8a060))): box('ld', (x, y, .92), (.5, .55, .50), mat(f'ld{i}', c, rough=.8, noise=(.1, 6)), bevel=.03)
    tube('rl', [(-.74, -.80, 1.05), (-.70, -.82, 1.62), (.70, -.82, 1.62), (.74, -.80, 1.05)], .03, M['chrome']); twheels(S, M, (S['yr'], S['yf']), .36, .77, .24); shift(2.5)

def busbody(M, L, W, H, z0, paintcol, deckside, rear, waist=1.35, r=.12):
    b = box('bus', (0, L/2, (H+z0)/2), (W, L, H-z0), M[paintcol], bevel=r, seg=4); return b
@veh('citybus', ppm=42)
def v_citybus():
    M = tm(); L, W, H = 11.2, 2.5, 3.15; b = box('bus', (0, L/2, (H+.42)/2), (W, L, H-.42), M['white'], bevel=.12, seg=4)
    for i in range(7): box('wn', (1.245, 1.25+i*1.42, 1.98), (.03, 1.26, 1.02), M['win'], bevel=.03); box('wn', (-1.245, 1.25+i*1.42, 1.98), (.03, 1.26, 1.02), M['win'], bevel=.03)
    box('st', (0, L/2, 1.12), (W+.02, L-.16, .34), M['paint'], bevel=.004); box('st2', (0, L/2, .86), (W+.02, L-.16, .08), M['paint'], bevel=.004); box('rw', (0, -.0, 2.18), (2.02, .04, .86), M['win'], bevel=.05)
    box('no', (0, -.012, 2.82), (.74, .04, .24), mat('led', 0x1a1410, rough=.3), bevel=.01); text('nt', '紅28', (0, -.036, 2.82), .26, mat('ledt', 0xffa030, emit=0xffa030, estr=1.4, idc=(0, 0, .6)), extrude=.002)
    for sg in (-1, 1): box('lamp', (sg*1.05, -.01, 1.02), (.18, .05, .34), M['tail'], bevel=.02); box('am', (sg*1.05, -.012, .76), (.18, .05, .14), M['amber'], bevel=.015); box('up', (sg*1.05, -.01, 2.92), (.14, .04, .07), M['tail'], bevel=.01)
    for i in range(6): box('gr', (0, -.012, .68+i*.06), (1.3, .03, .025), M['trim'])
    box('ad', (0, -.012, 1.34), (1.5, .03, .46), mat('adb', 0xf2c21a, rough=.5), bevel=.01); text('adt', '土鳳梨酥', (0, -.032, 1.34), .34, mat('adr', 0xc81a2a), extrude=.002, sx=.95)
    box('bmp', (0, .02, .48), (2.44, .14, .20), M['bump'], bevel=.04); plain_plate(M, -.05, .48, .42, .18); box('ac', (0, 6.8, H+.12), (1.7, 2.4, .26), M['white'], bevel=.08); twheels(dict(rimCol=0xc8ccd0, rim='cone'), M, (2.6, 8.6), .48, 1.12, .30)
    for sg in (-1, 1): [cyl('ar', (sg*1.145, y, .48), .60, .22, M['hole'], axis='X', seg=32) for y in (2.6, 8.6)]
@veh('coach', ppm=42)
def v_coach():
    """遊覽車: a painted tour coach, curtains in the windows"""
    M = tm(); L, W, H = 11.8, 2.5, 3.65; box('bus', (0, L/2, (H+.42)/2), (W, L, H-.42), M['paint'], bevel=.16, seg=4)
    c1 = mat('cg', 0xf6d23a, rough=.35, coat=.5); c2 = mat('cp', 0xf2f2ee, rough=.35, coat=.5)
    for sg in (-1, 1):
        box('wn', (sg*1.248, 6.1, 2.58), (.03, 10.4, .92), M['win'], bevel=.06); [box('cu', (sg*1.262, 1.3+i*1.6, 2.90), (.02, 1.2, .24), mat('cur', 0xd84a5a, rough=.8), bevel=.01) for i in range(6)]
        for k, (dz, c) in enumerate(((0, c1), (.16, c2), (.32, c1))):
            pts = [(sg*1.256, y, 1.05+dz+.38*math.sin(y*.55+k*.4)) for y in [i*.5 for i in range(24)]]; tube('wave', pts, .055, c, seg=6)
        box('lamp', (sg*1.04, -.01, 1.02), (.20, .05, .52), M['tail'], bevel=.03); box('am', (sg*1.04, -.012, .66), (.20, .05, .14), M['amber'], bevel=.02); box('up', (sg*1.02, .0, 3.42), (.16, .05, .08), M['tail'], bevel=.015)
        [cyl('ar', (sg*1.145, y, .50), .62, .22, M['hole'], axis='X', seg=32) for y in (2.4, 3.6, 9.4)]
    box('rw', (0, -.0, 2.62), (2.06, .04, .96), M['win'], bevel=.08, seg=3); text('nm', '寶島遊覽', (0, -.03, 1.80), .56, c2, extrude=.01); text('nm2', 'FORMOSA TOUR', (0, -.03, 1.48), .17, c1, extrude=.01); lathe('sun', [(0, .02), (.34, .02), (.34, 0)], c1, seg=32, c=(0, -.0, 1.04), axis='Y')
    for i in range(6): box('gr', (0, -.03, .82+i*.07), (.9, .03, .03), M['trim'])
    box('bmp', (0, .02, .50), (2.44, .14, .20), M['bump'], bevel=.04); plain_plate(M, -.06, .50, .42, .18); twheels(dict(rimCol=0xd8dce0, rim='cone'), M, (2.4, 3.6, 9.4), .50, 1.12, .30)

def trucktail(M, W=2.45, z=.72):
    for sg in (-1, 1): box('lamp', (sg*(W/2-.26), -.02, z), (.34, .06, .13), M['tail'], bevel=.01); box('am', (sg*(W/2-.52), -.02, z), (.14, .06, .13), M['amber'], bevel=.01); box('fl', (sg*(W/2-.32), .30, .42), (.56, .03, .56), M['rubber'])
    for i in range(8): box('hz', (-W/2+.16+i*(W-.32)/7, -.05, .50), ((W-.32)/7*.52, .03, .15), M['red'] if i % 2 == 0 else M['white'], rot=(0, 0, 0))
    box('ub', (0, -.0, .50), (W-.08, .08, .17), M['black'], bevel=.01); plain_plate(M, -.06, z, .40, .17)
def cab(M, y0, W=2.4, H=2.95, L=1.9, sleeper=True):
    v = [(-W/2, y0, .75), (W/2, y0, .75), (W/2, y0+L, .75), (-W/2, y0+L, .75), (-W/2, y0, H-.12), (W/2, y0, H-.12), (W/2, y0+L-.05, 1.75), (-W/2, y0+L-.05, 1.75), (-W/2+.08, y0+.1, H), (W/2-.08, y0+.1, H), (W/2-.1, y0+L-.35, H), (-W/2+.1, y0+L-.35, H)]
    c = mesh_obj('cab', v, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], M['paint']); mod(c, 'BEVEL', width=.07, segments=3)
    for sg in (-1, 1): box('sw', (sg*(W/2+.0), y0+L*.55, 2.22), (.04, L*.62, .76), M['win'], bevel=.06); tube('ma', [(sg*W/2, y0+L-.1, 2.6), (sg*(W/2+.28), y0+L+.05, 2.6), (sg*(W/2+.28), y0+L+.05, 1.9)], .02, M['black'], seg=6); box('mh', (sg*(W/2+.28), y0+L+.04, 2.2), (.22, .08, .50), M['black'], bevel=.03)
@veh('gravel', ppm=42)
def v_gravel():
    """砂石車: a ribbed steel tipper heaped with gravel"""
    M = tm(); W, L = 2.45, 6.0; st = mat('tip', 0xc8a02a, rough=.55, noise=(.14, 3)); 
    for sg in (-1, 1): box('sd', (sg*(W/2-.03), L/2, 1.95), (.06, L, 1.5), st); [box('rb', (sg*(W/2+.02), .25+i*.72, 1.95), (.10, .09, 1.5), st, bevel=.01) for i in range(9)]
    box('tl', (0, .02, 1.95), (W-.04, .06, 1.5), st); [box('rb', (-W/2+.12+i*(W-.24)/5, -.03, 1.95), (.09, .08, 1.5), st, bevel=.01) for i in range(6)]; [box('rh', (0, -.03, z), (W, .09, .09), st, bevel=.01) for z in (1.25, 1.95, 2.68)]
    text('no', 'KH-893', (0, -.075, 2.32), .34, M['plateT'], extrude=.004); box('fl', (0, L/2, 1.22), (W, L, .1), M['steel'])
    n = 26; Vv = []; F = []; rnd = random.Random(3)
    for i in range(n):
        for j in range(n): x, y = -W/2+.06+(W-.12)*i/(n-1), .06+(L-.12)*j/(n-1); u, v = 2*i/(n-1)-1, 2*j/(n-1)-1; Vv.append((x, y, 2.58+.62*max(0, 1-(u*u*.9+v*v*.7))**.8+rnd.uniform(-.05, .05)))
    for i in range(n-1):
        for j in range(n-1): a = i*n+j; F.append((a, a+n, a+n+1, a+1))
    mesh_obj('heap', Vv, F, mat('grv', 0x9a8a72, rough=1, noise=(.35, 14), bump=(1, 18, .06)))
    box('ch', (0, L/2+1, .92), (.9, L+2.6, .22), M['black']); cab(M, L+.35); trucktail(M); twheels(dict(rimCol=0xb8a88a, rim='cone'), M, (1.0, 2.25, 7.1), .52, .98, .46)
@veh('garbage', ppm=42)
def v_garbage():
    """垃圾車: yellow, hunched, with its tune"""
    M = tm(); W = 2.4; y = mat('gby', 0xf2c21a, rough=.45, coat=.5, noise=(.06, 3)); g = mat('gbg', 0x2a8a4a, rough=.5)
    v = [(-W/2, .75, .85), (W/2, .75, .85), (W/2, 5.4, .85), (-W/2, 5.4, .85), (-W/2, .75, 2.9), (W/2, .75, 2.9), (W/2, 5.4, 2.8), (-W/2, 5.4, 2.8)]; f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; mod(mesh_obj('bd', v, f, y), 'BEVEL', width=.12, segments=3)
    v = [(-W/2+.02, 0, .95), (W/2-.02, 0, .95), (W/2-.02, 1.0, .75), (-W/2+.02, 1.0, .75), (-W/2+.02, .10, 1.50), (W/2-.02, .10, 1.50), (W/2-.02, .62, 3.02), (-W/2+.02, .62, 3.02), (-W/2+.02, 1.2, 3.02), (W/2-.02, 1.2, 3.02)]
    mod(mesh_obj('hop', v, [(0, 1, 5, 4), (4, 5, 6, 7), (7, 6, 9, 8), (0, 4, 7, 8, 3), (1, 2, 9, 6, 5), (3, 2, 1, 0)], y), 'BEVEL', width=.06, segments=2)
    box('mouth', (0, .17, 1.72), (1.86, .34, .66), M['hole'], bevel=.03, rot=(-.33, 0, 0)); box('band', (0, .33, 2.42), (2.0, .04, .40), g, bevel=.02, rot=(-.33, 0, 0)); text('bt', '環保局', (0, .29, 2.42), .42, M['white'], rot=(math.pi/2-.33, 0, 0), extrude=.004)
    rnd = random.Random(2)
    for i in range(9): sphere('bg', (-.7+i*.17, .0+rnd.uniform(-.05, .05), 1.50+rnd.uniform(-.04, .1)), (.19, .16, .17), mat(f'bg{i%3}', (0xe85a7a, 0xf2f2ee, 0x3a9ad8)[i % 3], rough=.4), seg=12, rings=8)
    for sg in (-1, 1): tube('gr', [(sg*1.12, .0, 1.0), (sg*1.12, -.02, 1.7)], .025, M['chrome'], seg=6); box('stp', (sg*.95, -.12, .58), (.40, .26, .05), M['steel'], bevel=.01); lathe('bcn', [(.10, 0), (.10, .10), (.07, .16), (0, .17)], mat('bca', 0xff8a1a, rough=.2, emit=0xff8a1a, estr=.8, idc=(0, 0, .6)), seg=16, c=(sg*.9, .9, 3.02)); box('sg', (sg*(W/2+.01), 3.2, 1.9), (.02, 3.0, .7), g, bevel=.01)
    for x in (-.3, .3): lathe('spk', [(.03, 0), (.05, .1), (.18, .26)], M['alu'], seg=20, c=(x, 1.35, 3.12), axis='Y').rotation_euler = (math.pi/2, 0, 0)
    trucktail(M, z=.80); cab(M, 5.6, H=2.7); twheels(dict(rimCol=0xb8bcc2, rim='cone'), M, (1.5, 6.6), .48, .96, .40)
def trailer(load):
    M = tm(); W, L = 2.45, 10.5; box('bed', (0, L/2, 1.18), (W, L, .16), M['wood'], bevel=.01); box('ch', (0, L/2, .92), (.9, L, .36), M['black']); [box('sr', (sg*(W/2), L/2, 1.18), (.07, L, .20), M['paint'], bevel=.01) for sg in (-1, 1)]; box('tr', (0, .0, 1.18), (W, .08, .20), M['paint'], bevel=.01)
    if load == 'logs':
        bk = mat('bark', 0x6a4a30, rough=.95, noise=(.3, 7), bump=(.9, 12, .05)); en = mat('end', 0xd8a868, rough=.8, noise=(.1, 14)); rnd = random.Random(4)
        for i, (x, z) in enumerate([(-.84, 1.56), (-.28, 1.56), (.28, 1.56), (.84, 1.56), (-.56, 2.04), (0, 2.04), (.56, 2.04), (-.28, 2.52), (.28, 2.52)]):
            r = .275+rnd.uniform(-.02, .02); y0 = rnd.uniform(-.25, .10); cyl('lg', (x, y0+4.6, z), r, 9.2, bk, axis='Y', seg=20); cyl('le', (x, y0-.004, z), r*.90, .03, en, axis='Y', seg=20); [lathe('rg', [(r*k, 0), (r*k+.012, -.004), (r*k+.024, 0)], bk, seg=20, axis='Y', c=(x, y0-.018, z)) for k in (.3, .58)]
        for y in (1.2, 4.5, 8): [tube('pt', [(sg*1.16, y, 1.2), (sg*1.16, y, 2.5)], .045, M['steel'], seg=8) for sg in (-1, 1)]; tube('sp', [(-1.16, y, 2.0), (-.6, y, 2.84), (.6, y, 2.84), (1.16, y, 2.0)], .025, M['yellow'], seg=6)
    if load == 'rebar':
        rs = mat('rst', 0x8a4a2a, rough=.7, metal=.4, noise=(.2, 10)); rnd = random.Random(6)
        for i in range(90): x, z = rnd.uniform(-.95, .95), 1.32+rnd.random()*.75*(1); z = min(z, 1.32+.8*(1-(x/1.05)**2)); y0 = rnd.uniform(-1.6, -.5); tube('rb', [(x, y0, z-.10-rnd.random()*.05), (x, 1.0, z), (x, 10, z)], .032, rs, seg=5)
        cl = box('flg', (0, -1.62, 1.62), (.42, .03, .34), M['red']); [tube('sp', [(-1.1, y, 1.26), (-.9, y, 2.0), (0, y, 2.18), (.9, y, 2.0), (1.1, y, 1.26)], .025, M['yellow'], seg=6) for y in (1.5, 5, 8.5)]
    if load == 'container':
        c = mat('cont', 0xb83a2a, rough=.5, stripes=dict(axis=0, per=.24, d=.9)); c2 = mat('cont2', 0xb83a2a, rough=.5, stripes=dict(axis=1, per=.24, d=.9)); b = box('ct', (0, 5.0, 2.52), (2.40, 10.0, 2.50), c2); box('ce', (0, -.01, 2.52), (2.40, .04, 2.50), mat('contf', 0xb83a2a, rough=.5, noise=(.08, 3)))
        for x in (-.62, -.22, .22, .62): tube('lk', [(x, -.05, 1.36), (x, -.05, 3.68)], .022, M['steel'], seg=6); box('hd', (x, -.07, 2.2), (.16, .04, .05), M['steel'])
        for x, z, w, h in ((0, 1.30, 2.44, .10), (0, 3.74, 2.44, .10), (-1.18, 2.52, .08, 2.5), (1.18, 2.52, .08, 2.5), (0, 2.52, .05, 2.4)): box('fr', (x, -.035, z), (w, .06, h), mat('contd', 0x7a2418, rough=.6))
        text('ev', 'FORMOSA LINE', (0, -.075, 3.32), .23, M['white'], extrude=.002)
    trucktail(M); cab(M, L+.6, H=3.0); twheels(dict(rimCol=0xb8bcc2, rim='cone'), M, (.9, 2.1, L-.4, L+1.6), .50, .98, .44)
for nm in ('logs', 'rebar', 'container'): V[nm] = ((lambda n: (lambda: trailer(n)))(nm), 40, {})
@veh('police')
def v_police():
    S = {}; M = tm(S); L = sedan(S, M); box('lb', (0, -.38, 1.44), (.96, .20, .06), M['black'], bevel=.01)
    for sg, c in ((-1, 0xff2a2a), (1, 0x2a6aff)): box('lt', (sg*.28, -.38, 1.51), (.40, .20, .11), mat(f'pl{sg}', c, rough=.2, emit=c, estr=.9, idc=(0, 0, .8)), bevel=.03)
    text('po', '警察', (0, -2.262, .60), .13, M['white'], extrude=.004); [text('ps', '警察', (sg*.888, -.2, .70), .24, M['white'], rot=(math.pi/2, 0, sg*math.pi/2), extrude=.004) for sg in (-1, 1)]
    shift(L/2)

# ---------------------------------------------------------------- scooters and the people on them
def scooterbody(M, p, col, rz=0, side=False):
    e = empty('sc', p); e.rotation_euler = (0, 0, rz); S = dict(rimCol=0xc8ccd0, rim='star', rimR=.62); r = .235
    for y in (.28, 1.52): w = wheel(S, M, 0, y, r, .10, 1); w.parent = e
    q = lambda n, c, s, m, b=.05, rot=None: box(n, c, s, m, bevel=b, seg=3, rot=rot, parent=e)
    q('tail', (0, .30, .62), (.30, .66, .28), col, .10, (.16, 0, 0)); q('eng', (0, .46, .36), (.24, .56, .20), M['trim'], .05); q('seat', (0, .42, .81), (.27, .82, .10), M['rubber'], .045, (.03, 0, 0)); q('floor', (0, 1.02, .34), (.28, .54, .07), col, .02); q('shield', (0, 1.36, .66), (.36, .10, .66), col, .05, (.30, 0, 0)); q('fend', (0, 1.52, .43), (.15, .40, .10), col, .04)
    q('lamp', (0, -.045, .64), (.20, .05, .09), M['tail'], .02); q('fnd', (0, .10, .42), (.14, .28, .06), M['black'], .02, (.5, 0, 0)); q('pl', (0, -.03, .47), (.19, .012, .11), M['plate'], .005); q('ex', (.15, .28, .30), (.09, .60, .10), M['alu'], .04)
    for sg in (-1, 1): q('ind', (sg*.13, -.035, .61), (.045, .05, .05), M['amber'], .012); tube('ms', [(sg*.18, 1.24, 1.0), (sg*.28, 1.24, 1.18)], .008, M['black'], seg=5, parent=e); q('mr', (sg*.29, 1.235, 1.21), (.11, .03, .07), M['black'], .015)
    tube('bar', [(-.32, 1.18, .98), (-.12, 1.26, 1.0), (.12, 1.26, 1.0), (.32, 1.18, .98)], .018, M['black'], seg=8, parent=e); q('head', (0, 1.29, .98), (.22, .16, .16), col, .05); return e
def rider(o, y=.52, z=.86, arms='bars', helmet=None, legs=0x2a3050, wind=.6, ph=0):
    """a person on a scooter: up on the seat, hands on the bars, feet on the boards"""
    o = dict(o); r = person(o, 0, y, z, 1, 'none', ph, wind); k = 1.1*o.get('big', 1); sk = mat(f"skin_{SK[o.get('skin','a')]:06x}", SK[o.get('skin', 'a')]); sh = mat(f"shirt_{o['shirt']:06x}", o['shirt']); lg = mat(f'leg_{legs:06x}', legs, rough=.8); r.rotation_euler = (-.12, 0, 0)
    for s in (-1, 1):
        a = Vector((s*.170, 0, .405)); inv = r.matrix_basis.inverted() if False else None
        if arms == 'bars': e, w = Vector((s*.25, .22, .24)), Vector((s*.255, .50, .20))
        else: e, w = Vector((s*.22, .14, .20)), Vector((s*.10, .28, .16))
        limb(a, e, .046, .038, sh, r); limb(e, w, .036, .028, sh if not o.get('tank') else sk, r); sphere('h', w+(w-e).normalized()*.03, .036, sk, seg=10, rings=8, parent=r)
        hp, kn, an = Vector((s*.09, .02, .02)), Vector((s*.13, .40, -.02)), Vector((s*.11, .42, -.42)); limb(hp, kn, .075, .058, lg, r); limb(kn, an, .054, .040, lg, r); box('ft', an+Vector((0, .05, -.03)), (.085, .22, .07), mat('shoe', 0x2a2420, rough=.6), bevel=.025, parent=r)
    sphere('hip', (0, .0, .03), (.150, .13, .10), lg, parent=r)
    if helmet is not None:
        c = mat(f'hlm_{helmet:06x}', helmet, rough=.2, coat=1); sphere('hlm', (0, .01, .675), (.130, .142, .135), c, seg=24, rings=16, parent=r); lathe('hr', [(.128, -.012), (.136, 0), (.128, .012)], mat('hrm', 0x18181c), seg=28, c=(0, .01, .650), parent=r)
    return r
SCOOT = [
  ('sc_man', 0xd8202a, lambda M: rider(dict(hair=0x1a1410, shirt=0x3a5a8a, style='none'), helmet=0xf2f2ee)),
  ('sc_pair', 0xf2f2ee, lambda M: (rider(dict(hair=0x1a1410, shirt=0x2a2a30, style='none'), y=.72, helmet=0x24242c), rider(dict(hair=0x4a2a16, shirt=0xf27aa8, style='none'), y=.34, z=.90, helmet=0xf27aa8, arms='hug', legs=0x5a7ab0))),
  ('sc_mum', 0x3ab0a0, lambda M: (rider(dict(hair=0x2a1a10, shirt=0xf2c21a, style='none', big=.72), y=.98, z=.72, helmet=0xe03a3a, legs=0x3a6ad0), rider(dict(hair=0x2a1a10, shirt=0xe88ab0, style='none'), y=.62, helmet=0xf2f2ee), [box('bag', (sg*.24, .30, .46), (.10, .34, .36), mat(f'bag{sg}', c, rough=.6), bevel=.04) for sg, c in ((-1, 0xe85a4a), (1, 0x4ab04a))])),
  ('sc_gas', 0x3a3a42, lambda M: (rider(dict(hair=0x1a1410, shirt=0xf4f4f0, style='none', tank=1, skin='c', big=1.05), y=.66, helmet=0x2a6ad0, legs=0x4a4438), [lathe('g', [(0, 0), (.15, .02), (.16, .1), (.16, .50), (.11, .60), (.05, .64), (.05, .72), (0, .72)], mat('gas', 0xb8bcc2, rough=.35, metal=.4), seg=18, c=(sg*.21, .12, .42)) for sg in (-1, 1)])),
  ('sc_rain', 0x2a5ad0, lambda M: (rider(dict(hair=0x1a1410, shirt=0xf2d23a, style='none'), helmet=0xf2d23a, legs=0xe8c82a), mod(mesh_obj('cape', [(-.26, .50, 1.28), (.26, .50, 1.28), (.40, .02, .72), (-.40, .02, .72), (-.34, .95, .70), (.34, .95, .70)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2)], mat('cape', 0xf2d23a, rough=.35, coat=.6), smooth=True), 'SOLIDIFY', thickness=.01))),
  ('sc_uncle', 0x2a7a4a, lambda M: (rider(dict(hair=0xd8d8d0, shirt=0xf4f4f0, style='none', tank=1, skin='c', hat=0xe0c070, band=0x2a4a8a), helmet=None, legs=0x3a4a6a), box('crt', (0, .02, .96), (.50, .42, .32), mat('crt', 0xe85a3a, rough=.6), bevel=.02), [sphere('fr', (-.15+.15*(i % 3), -.08+.16*(i//3), 1.15), .085, mat('ora', 0xf2941a, rough=.5), seg=10, rings=8) for i in range(6)])),
  ('sc_food', 0xf2c21a, lambda M: (rider(dict(hair=0x1a1410, shirt=0xd8202a, style='none'), y=.70, helmet=0xd8202a), box('bx', (0, .10, 1.08), (.46, .44, .46), mat('fbx', 0xf2f2ee, rough=.35, coat=.4), bevel=.03), text('bt', '便當', (0, -.125, 1.12), .18, mat('btr', 0xd8202a), extrude=.004), box('btb', (0, -.122, .94), (.46, .012, .10), mat('btr', 0xd8202a)))),
]
def mk(i):
    def f(): M = tm(); n, c, g = SCOOT[i]; scooterbody(M, (0, 0, 0), mat('scol', c, rough=.28, coat=1)); g(M)
    return f
for i, (n, c, g) in enumerate(SCOOT): V[n] = (mk(i), 74, {})
@veh('bike', ppm=74)
def v_bike():
    M = tm(); fr = mat('bfr', 0x2a9ad0, rough=.3, coat=1)
    for y in (.33, 1.36): lathe('ty', [(.31, -.016), (.335, 0), (.31, .016)], M['tyre'], seg=32, axis='X', c=(0, y, .335)); [tube('s', [(0, y, .335), (0, y+math.cos(a)*.31, .335+math.sin(a)*.31)], .003, M['chrome'], seg=4) for a in [i*math.pi/8 for i in range(16)]]
    for p in ([(0, .33, .335), (0, .62, .78)], [(0, .62, .78), (0, .82, .30)], [(0, .33, .335), (0, .82, .30)], [(0, .64, .74), (0, 1.22, .80)], [(0, .82, .30), (0, 1.24, .74)], [(0, 1.20, .92), (0, 1.36, .335)]): tube('f', p, .018, fr, seg=8)
    box('st', (0, .60, .86), (.15, .26, .06), M['rubber'], bevel=.025); tube('br', [(-.22, 1.24, .96), (0, 1.20, .94), (.22, 1.24, .96)], .012, M['chrome'], seg=6); rider(dict(hair=0x1a1410, shirt=0x3ac86a, style='none'), y=.58, z=.88, helmet=0xf2f2ee, legs=0x24242c); box('rl', (0, .56, .70), (.05, .04, .05), M['tail'], bevel=.01)

def render_vehicle(id, d):
    f, ppm, k = V[id]; reset(samples=9); daylight(); f(); root = bake(); vs = np.array([v.co[:] for v in root.data.vertices]) if len(root.data.vertices) < 400000 else np.array([v.co[:] for v in root.data.vertices[::7]])
    D = 15. if ppm > 50 else 22.; foc = ppm*D; z = 2.4 if ppm > 50 else 3.0; meta = dict(ppm=ppm, len=float(vs[:, 1].max()), wid=float(vs[:, 0].max()-vs[:, 0].min()), h=float(vs[:, 2].max()), fr=[])
    for i, y in enumerate(YT):
        a = y*D2R; X = vs[:, 0]*math.cos(a)-vs[:, 1]*math.sin(a); Y = vs[:, 0]*math.sin(a)+vs[:, 1]*math.cos(a); kk = foc/(Y+D); sx = X*kk; sy = (z-vs[:, 2])*kk-z*foc/D
        x0, x1, y0, y1 = math.floor(sx.min())-3, math.ceil(sx.max())+3, math.floor(sy.min())-3, math.ceil(sy.max())+3; W, H = int(x1-x0), int(y1-y0)
        for o in list(bpy.data.objects):
            if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
        cam_persp((0, -D, z), W, H, foc, -x0, -y0-z*foc/D); root.rotation_euler = (0, 0, a); render(f'{d}/{id}_{i}.png', W, H, ss=3); render_id(f'{d}/{id}_{i}_id.png', W, H); meta['fr'].append(dict(yaw=y, ax=-x0, ay=-y0, w=W, h=H))
    import json; json.dump(meta, open(f'{d}/{id}.json', 'w')); print('DONE', id, meta['len'], flush=True)
if __name__ == '__main__':
    d = '/tmp/tr' if '--test' in sys.argv else OUT+'/traffic'; os.makedirs(d, exist_ok=True)
    if '--test' in sys.argv: YT[:] = [0, 32]
    for id in [a for a in sys.argv[1:] if not a.startswith('--')] or list(V): render_vehicle(id, d)
