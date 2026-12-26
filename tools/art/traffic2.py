"""The everyday cars, second edition, on the new bench; the lorries, buses and scooters keep their shapes.  All painted by paintcar.
traffic2.py [ids] [--test=out.png] : art/v3t/<id>_<i>.npz and <id>.json"""
import os, sys, json, time; os.environ.setdefault('INKSS', '4')
import traffic, carpages, paintcar, artlib, numpy as np, cv2; from kit import *; from traffic import shift, YT
V = dict(traffic.V)
def veh(id, ppm=60):
    def d(f): V[id] = (f, ppm, {}); return f
    return d
def tmats(S):
    M = mats(S); M['win'] = mat('win', 0x1c2a3a, rough=.06, coat=1); M['bump'] = mat('bump', 0x2e2e36, rough=.6); M['white'] = mat('white', 0xf0f0ea, rough=.4); M['blue'] = mat('blue', 0x1e50b0, rough=.3, coat=1); return M
def ring(w, ya, yb, r, n=6):
    r = min(r, w-.01, (yb-ya)/2-.01); o = []
    for (sx, yy, a0) in ((1, yb-r, 0), (-1, yb-r, 90), (-1, ya+r, 180), (1, ya+r, 270)):
        for i in range(n+1): a = (a0+90*i/n)*D2R; o.append((sx*(w-r)+math.cos(a)*r, yy+math.sin(a)*r))
    return o
def house(M, y0, y1, zb, y2, y3, zr, wb, wr, r=.16, crown=.045):
    """the glasshouse as one smooth shell from the belt up over the roof"""
    R = []; lv = [(0, 0), (.25, .24), (.5, .49), (.75, .74), (.92, .90), (.985, .965)]
    for t, h in lv: k = t; R.append((ring(lerp(wb, wr, k), lerp(y0, y2, k), lerp(y1, y3, k), r), lerp(zb, zr, h)))
    for s, dz in ((.93, .985), (.80, 1.0), (.55, 1.0+crown*.6), (.28, 1.0+crown*.9)): cy = (y2+y3)/2; R.append((ring(wr*s, cy-(cy-y2)*s, cy+(y3-cy)*s, r*s), zb+(zr-zb)*dz))
    n = len(R[0][0]); V_ = [(x, y, z) for q, z in R for x, y in q]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(R)-1) for j in range(n)]+[tuple((len(R)-1)*n+j for j in range(n))]
    o = mesh_obj('house', V_, F, M['paint'], smooth=True); mod(o, 'SUBSURF', levels=1, render_levels=1); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o, do_unlink=True); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); ob = bpy.data.objects.new('house', me); link(ob); H = Shell(ob); H.f = lambda t: (lerp(y0, y2, t), lerp(y1, y3, t), lerp(wb, wr, t), lerp(zb, zr, t)); return H
def glaze(M, H, posts=(.5,), lo=.10, hi=.86, side=(.10, .92), trim='black', rear=True, front=True, both=1.0):
    """panes let into the glasshouse, with rubber round them and a slash of sky"""
    ya0, yb0, w0, z0 = H.f(lo); ya1, yb1, w1, z1 = H.f(hi)
    def pane(k, P, sg=1):
        patch(H, k, P, M['win'], lift=.006, sg=sg, step=.06); n = len(P); pts = [tuple(H.hit(k, a if k == 'S' else a*sg, b, sg)[0]+H.hit(k, a if k == 'S' else a*sg, b, sg)[1]*.006) for a, b in dense(P, .06, True)]; tube('rub', pts, .013, M[trim], seg=6, closed=True)
    if rear:
        P = [(-w0*.86, z0), (w0*.86, z0), (w1*.84, z1), (-w1*.84, z1)]; pane('B', P); [patch(H, 'B', [(-w0*a, z0+.03), (-w0*b, z0+.03), (w1*(.42-b), z1-.03), (w1*(.42-a), z1-.03)], M['glare'], lift=.010, step=.08) for a, b in ((.66, .52), (.46, .41))]
    if front: P = [(-w0*.88, z0), (w0*.88, z0), (w1*.86, z1), (-w1*.86, z1)]; pane('F', P)
    ts = [side[0]]+list(posts)+[side[1]]
    for sg in (1, -1):
        for a, b in zip(ts, ts[1:]):
            g = .013; y = lambda t, k: lerp(ya0, yb0, t) if k == 0 else lerp(ya1, yb1, t); pane('S', [(y(a, 0)+g*2, z0), (y(b, 0)-g*2, z0), (y(b, 1)-g*2, z1), (y(a, 1)+g*2, z1)], sg)
def feet(S, M, B, R=1.12): axles(S, M, B, R=R, lip=S.get('lip', 'paint'), lipr=.012, depth=.30)
def wing_mirrors(M, B, x, y, z, m='black'):
    for sg in (-1, 1): mirror(M, B, sg*x, y, z, sg, s=.9, m=m)
def base(L, w, sill, belt, S):
    S.update(L=L, sec=dict(zb=[(0, .40), (.06, .30), (.5, sill), (.92, sill+.02), (1, .34)], w=[(0, w*.95), (.05, w*.985), (.24, w*1.005), (.5, w), (.8, w), (.94, w*.96), (1, w*.88)], zw=[(0, .66), (.5, .62), (1, .54)],
        zs=[(0, belt), (.06, belt+.02), (.5, belt), (.75, belt-.04), (.92, belt-.14), (1, belt-.28)], zc=[(0, belt+.005), (.06, belt+.035), (.24, belt+.045), (.5, belt+.02), (.74, belt), (.92, belt-.12), (1, belt-.28)], zd=[(0, belt+.005), (.06, belt+.03), (.24, belt+.04), (.5, belt+.015), (.74, belt-.01), (.92, belt-.125), (1, belt-.28)], wt=[(0, w*.84), (.5, w*.86), (.94, w*.80), (1, w*.74)]),
      rake=[.05, .05, .03, 0, 0, .02, .02, .02], crease={3: .15, 4: .4, 5: .4}, endc=.75, tuck=.965); return S
def tail3(M, B, y, z, x0=.42, x1=.80, h=.155, badge_='', bar=True):
    """a wide ribbed cluster each side and a black garnish between"""
    sink(B, 'B', rrect(0, z, x1*2+.03, h+.035, .03), -4, y+.05, M['gloss']); yp = y+.035; w = x1-x0
    for sg in (1, -1):
        blamp(M, rrect(sg*(x0+w*.78), z, w*.42, h*.92, .018), yp, 'tail', d=.035, bez=.006, both=False, ribs=0); blamp(M, rrect(sg*(x0+w*.44), z, w*.22, h*.92, .012), yp, 'amber', d=.035, bez=.006, both=False, bright=False); blamp(M, rrect(sg*(x0+w*.18), z, w*.24, h*.92, .012), yp, 'rev', d=.035, bez=.006, both=False, bright=False)
        for i in (1, 2, 3): box('rb', (sg*(x0+w*.5), yp-.040, z-h/2+h*i/4), (w*.98, .008, .006), M['trim'])
    if bar:
        for i in range(4): box('gn', (0, yp-.012, z-h*.32+i*h*.21), (x0*1.9, .02, .010), M['trim'])
def bump(M, B, y, z, w, h=.17, front=False, m='bump', plate=None):
    sg = 1 if front else -1; bumper(M, B, y+sg*.05, z, w, h=h, m=m, wrap=.30, front=front, n=17); tube('bl', [(-w*.80, y+sg*.092, z+h*.16), (w*.80, y+sg*.092, z+h*.16)], .009, M['chrome'], seg=5) if not front else None
def lights(M, B, z, x, w=.30, h=.13):
    for sg in (-1, 1): patch(B, 'F', rrect(sg*x, z, w, h, .02), M['head'], lift=.012, thick=.01, step=.05); patch(B, 'F', rrect(sg*(x+w*.62), z, w*.20, h, .015), M['amber'], lift=.012, thick=.01, step=.04)
def sedan(kind='sedan', S=None):
    S = base(4.45, .865, .24, .945, dict(rimCol=0xc8ccd2, rim='split' if kind != 'sedan' else 'phone', rimR=.68, yr=-1.27, yf=1.32, rr=.335, rf=.33, tr=.745, tf=.74, wr=.225, wf=.215, caliper=0x8a8e96, **(S or {}))); M = tmats(S); REC['pipes'] = []; B = shell(S, M); T = B.back(0, .78)
    if kind == 'hatch': H = house(M, -2.10, 1.02, .95, -1.55, .18, 1.46, .81, .64); glaze(M, H, (.36, .68))
    elif kind == 'wagon': H = house(M, -2.13, 1.02, .945, -1.86, .16, 1.48, .81, .66); glaze(M, H, (.30, .55, .80))
    else: H = house(M, -1.46, 1.02, .955, -.86, .14, 1.43, .80, .61); glaze(M, H, (.24, .60))
    if kind == 'wagon':
        for sg in (1, -1): blamp(M, rrect(sg*.745, .865, .125, .30, .02), T-.0, 'tail', d=.03, bez=.007, both=False); blamp(M, rrect(sg*.745, .665, .125, .085, .015), T-.0, 'amber', d=.03, bez=.007, both=False, bright=False)
        numberplate(M, T-.020, .72, light=True); seam(B, 'B', [(-.66, .60), (-.66, .96)], M=M)
    else: tail3(M, B, T, .785, .40 if kind == 'sedan' else .46, .80, .15 if kind == 'sedan' else .19); numberplate(M, T-.012, .785, w=.32, h=.135, light=False)
    bump(M, B, T, .505, .885, .185); bump(M, B, B.front(0, .50), .46, .86, .17, True); lights(M, B, .66, .52); patch(B, 'F', rrect(0, .66, .66, .10, .02), M['hole'], lift=.006)
    pipe(M, .52, T+.06, .30, r=.030, l=.20); box('val', (0, T+.22, .33), (1.30, .18, .10), M['bump'], bevel=.02)
    if kind == 'sedan': seam(B, 'T', [(0, T+.10), (.68, T+.10), (.70, -1.50), (0, -1.46)], M=M); cyl('key', (0, B.back(0, .90)-.004, .895), .013, .012, M['chrome'], axis='Y', seg=12); badge(M, B, 'B', -.50, .90, '1800', .034); badge(M, B, 'B', .50, .90, 'SUNNY', .034)
    if kind == 'hatch': seam(B, 'B', [(-.76, .64), (.76, .64)], M=M, both=False); box('spo', (0, -1.60, 1.475), (1.20, .20, .030), M['black'], bevel=.012, rot=(-.16, 0, 0)); tube('wpr', [(0, H.back(0, 1.03)-.02, 1.02), (.30, H.back(.3, 1.06)-.02, 1.07)], .010, M['black'], seg=5); badge(M, B, 'B', -.0, .93, 'GTi', .040, 'cal')
    if kind == 'wagon': tube('wpr', [(0, H.back(0, 1.04)-.02, 1.03), (.32, H.back(.3, 1.08)-.02, 1.09)], .010, M['black'], seg=5)
    zt = H.back(0, 1.08) if kind != 'sedan' else 0; box('hms', (0, (-1.40 if kind == 'sedan' else -1.66 if kind == 'hatch' else -1.92), 1.035 if kind == 'sedan' else 1.405 if kind == 'hatch' else 1.425), (.30, .05, .035), M['tail'], bevel=.008)
    for y0, y1 in ((-.52, .28), (.28, 1.10)): seam(B, 'S', smoothpts([(y0, .96), (y0-.0, .50), (y0+.08, .29), (y1-.02, .28), (y1, .36), (y1+.02, .96)], 3), M=M)
    for y in (-.38, .42): handle(M, B, y, .845, 'flush', 'black' if kind != 'sedan' else 'chrome')
    for sg in (-1, 1): patch(B, 'S', rrect(.0, .585, 3.0, .050, .02), M['bump'], lift=.008, thick=.008, sg=sg, step=.10)
    wing_mirrors(M, B, .80, .82, 1.03); tube('ant', [(-.62, 1.1, .92), (-.64, .86, 1.62)], .005, M['black'], seg=4); feet(S, M, B); return S, M, B, H
@veh('sedan')
def v_sedan(): sedan(); shift(2.225)
@veh('hatch')
def v_hatch(): sedan('hatch', dict(rimDark=0x24242c)); shift(2.225)
@veh('wagon')
def v_wagon():
    S, M, B, H = sedan('wagon'); [tube('rr', [(sg*.56, -1.72, 1.50), (sg*.56, -1.66, 1.545), (sg*.56, -.02, 1.545), (sg*.56, .04, 1.50)], .014, M['chrome'], seg=6) for sg in (-1, 1)]
    for y in (-1.5, -.9, -.3): tube('rx', [(-.56, y, 1.545), (.56, y, 1.545)], .012, M['chrome'], seg=6)
    cs = [mat('cs1', 0xb0602a, rough=.5), mat('cs2', 0x2a7aa8, rough=.6), mat('cs3', 0xe0b84a, rough=.7)]; bk = mat('strap', 0x3a2418)
    for i, (x, y, w, d, h) in enumerate(((-.27, -1.28, .50, .62, .20), (.28, -1.22, .46, .70, .25), (0, -.56, .92, .40, .19))): box('bag', (x, y, 1.565+h/2), (w, d, h), cs[i], bevel=.035, seg=3); [box('bst', (x+q*w*.28, y, 1.567+h/2), (.030, d+.012, h+.012), bk, bevel=.004) for q in (-1, 1)]
    tube('rope', [(-.58, -1.40, 1.54), (-.40, -1.40, 1.80), (.40, -1.35, 1.85), (.58, -1.35, 1.54)], .009, mat('rope', 0xf0e2b8), seg=5); shift(2.225)
@veh('taxi')
def v_taxi():
    S, M, B, H = sedan(); s = mat('txl', 0xfff2b8, emit=0xffe88a, estr=.6); box('sgb', (0, -.36, 1.485), (.46, .18, .035), M['black'], bevel=.01); box('sg', (0, -.36, 1.565), (.44, .15, .135), s, bevel=.035, seg=3); text('tx', 'TAXI', (0, -.440, 1.565), .115, mat('txt', 0xc81a1a), extrude=.003)
    for sg in (-1, 1):
        for i in range(12):
            for j in (0, 1):
                if (i+j) % 2 == 0: patch(B, 'S', [(-.95+i*.16, .700+j*.045), (-.79+i*.16, .700+j*.045), (-.79+i*.16, .745+j*.045), (-.95+i*.16, .745+j*.045)], M['black'], lift=.005, sg=sg, step=.08)
    badge(M, B, 'B', .0, .915, '台灣大車隊' if False else '計程車', .050, 'black'); shift(2.225)
@veh('police')
def v_police():
    S, M, B, H = sedan(); box('lb', (0, -.36, 1.470), (1.02, .22, .045), M['black'], bevel=.012)
    for sg, c in ((-1, 0xff2a2a), (1, 0x2a6aff)): box('lt', (sg*.30, -.36, 1.545), (.40, .20, .115), mat(f'neon_pl{sg}', c, emit=c, estr=.9), bevel=.035, seg=3)
    box('lm', (0, -.36, 1.53), (.16, .16, .08), M['chrome'], bevel=.02); patch(B, 'B', rrect(0, .655, 1.60, .055, .01), M['blue'], lift=.005)
    for sg in (-1, 1): patch(B, 'S', [(-2.0, .66), (1.95, .64), (1.95, .74), (-2.0, .78)], M['blue'], lift=.005, sg=sg, step=.08); badge(M, B, 'S', .28, .70, '警察', .16, 'white', sg=sg, lift=.010)
    badge(M, B, 'B', 0, .91, '警察', .060, 'blue'); shift(2.225)
@veh('suv')
def v_suv():
    S = dict(L=4.4, rimCol=0xd0d4d8, rim='star', rimR=.62, yr=-1.28, yf=1.34, rr=.40, rf=.40, tr=.78, tf=.78, wr=.27, wf=.27, letters=1, lip='bump', caliper=0x8a8e96, sec=dict(zb=[(0, .52), (.08, .44), (.92, .42), (1, .50)], w=[(0, .86), (.05, .885), (.5, .895), (.94, .87), (1, .82)], zw=[(0, .80), (1, .76)], zs=[(0, 1.13), (.06, 1.15), (.5, 1.13), (.75, 1.11), (.94, 1.05), (1, .94)], zc=[(0, 1.14), (.5, 1.15), (.75, 1.15), (.94, 1.08), (1, .95)], zd=[(0, 1.14), (.5, 1.15), (.75, 1.14), (.94, 1.08), (1, .95)], wt=[(0, .79), (.94, .78), (1, .73)]), rake=[.03, .03, .02, 0, 0, 0, 0, 0], crease={4: .55, 5: .55}, endc=.85, tuck=.975); M = tmats(S); REC['pipes'] = []; B = shell(S, M); T = B.back(0, .9)
    H = house(M, -2.16, 1.02, 1.14, -2.04, .46, 1.86, .84, .72, r=.12); glaze(M, H, (.30, .62))
    for sg in (1, -1): blamp(M, rrect(sg*.775, 1.00, .115, .26, .02), T, 'tail', d=.035, bez=.007, both=False); blamp(M, rrect(sg*.775, .810, .115, .085, .015), T, 'amber', d=.035, bez=.007, both=False, bright=False)
    bump(M, B, T, .565, .90, .19); bump(M, B, B.front(0, .56), .54, .88, .19, True); lights(M, B, .84, .56, .22, .20); patch(B, 'F', rrect(0, .84, .70, .17, .02), M['hole'], lift=.006); [patch(B, 'F', rrect(-.28+i*.093, .84, .035, .15, .006), M['paint'], lift=.018, step=.05) for i in range(7)]
    seam(B, 'B', [(-.68, .68), (.68, .68)], M=M, both=False); numberplate(M, T-.018, .77, x=-.44, w=.34, h=.145)
    w = tyre(dict(rim='star', dish=.2), M, .16, T-.13, .37, .22, -1, 'star', .60); w.location.z = 1.06; w.rotation_euler = (0, 0, math.pi/2); cyl('cov', (.16, T-.262, 1.06), .30, .03, M['paint2'], axis='Y', seg=44, bevel=.012); lathe('cvr', [(.285, 0), (.305, .012), (.325, 0)], M['chrome'], seg=44, c=(.16, T-.272, 1.06)).rotation_euler = (math.pi/2, 0, 0); text('cvt', '玉山', (.16, T-.284, 1.06), .17, M['blue'], extrude=.004)
    for sg in (-1, 1): box('step', (sg*.93, .02, .46), (.17, 1.55, .05), M['alu'], bevel=.018); tube('rr', [(sg*.60, -1.86, 1.88), (sg*.60, -1.80, 1.96), (sg*.60, .22, 1.96), (sg*.60, .30, 1.88)], .018, M['black'], seg=6); patch(B, 'S', rrect(0, .82, 2.9, .07, .02), M['bump'], lift=.010, thick=.01, sg=sg, step=.10); tube('lad', [(sg*.0-.60+(.0 if sg > 0 else .16), T-.02, 1.10), (sg*.0-.60+(.0 if sg > 0 else .16), T-.03, 1.70)], .012, M['alu'], seg=6)
    for y in (-1.5, -.8, -.1): tube('rx', [(-.60, y, 1.96), (.60, y, 1.96)], .014, M['black'], seg=6)
    for y0, y1 in ((-.50, .30), (.30, 1.10)): seam(B, 'S', smoothpts([(y0, 1.14), (y0, .62), (y0+.06, .46), (y1-.02, .46), (y1, .54), (y1+.02, 1.14)], 3), M=M)
    for y in (-.36, .44): handle(M, B, y, 1.02)
    wing_mirrors(M, B, .84, .88, 1.24); pipe(M, .56, T+.05, .42, r=.034, l=.22); feet(S, M, B); shift(2.2)
@veh('pickup')
def v_pickup():
    S = dict(L=4.95, rimCol=0xd0d4d8, rim='mag', rimR=.62, yr=-1.42, yf=1.52, rr=.39, rf=.39, tr=.79, tf=.79, wr=.27, wf=.27, letters=1, lip='chrome', caliper=0xd8dce0, sec=dict(zb=[(0, .54), (.08, .44), (.92, .42), (1, .48)], w=[(0, .885), (.5, .895), (.94, .87), (1, .82)], zw=[(0, .80), (1, .76)], zs=[(0, 1.08), (.45, 1.09), (.75, 1.08), (.94, 1.01), (1, .89)], zc=[(0, 1.08), (.45, 1.11), (.75, 1.12), (.94, 1.03), (1, .91)], zd=[(0, 1.08), (.45, 1.10), (.75, 1.11), (.94, 1.03), (1, .91)], wt=[(0, .84), (.94, .78), (1, .73)]), rake=[0]*8, crease={4: .65, 5: .65}, endc=.92, tuck=.98); M = tmats(S); REC['pipes'] = []; B = shell(S, M); T = B.back(0, .9)
    H = house(M, -.68, 1.06, 1.09, -.50, .50, 1.71, .83, .69); glaze(M, H, (.42,)); bump(M, B, B.front(0, .56), .54, .88, .19, True); lights(M, B, .80, .56, .24, .16); patch(B, 'F', rrect(0, .80, .74, .15, .02), M['hole'], lift=.006)
    for sg in (1, -1): blamp(M, rrect(sg*.80, .885, .115, .30, .02), T, 'tail', d=.035, bez=.007, both=False); blamp(M, rrect(sg*.80, .685, .115, .075, .015), T, 'amber', d=.035, bez=.007, both=False, bright=False); patch(B, 'S', rrect(0, .74, 3.3, .10, .02), M['paint2'], lift=.005, sg=sg, step=.10); seam(B, 'S', smoothpts([(.02, 1.10), (.0, .62), (.08, .46), (.98, .46), (1.06, .56), (1.10, 1.10)], 3), M=M)
    handle(M, B, .16, .98); seam(B, 'B', rrect(0, .86, 1.36, .37, .03), M=M, closed=True, both=False); text('nm', 'FORMOSA', (0, T-.012, .87), .135, M['paint2'], extrude=.010, sx=1.25); box('hnd', (0, T-.01, 1.00), (.20, .02, .045), M['black'], bevel=.01)
    t = box('tub', (0, -1.60, 1.05), (1.46, 1.54, .90), M['trim'], bevel=.03); cut(B.o, t, M['trim']); bump(M, B, T, .545, .90, .17, m='chrome'); numberplate(M, T-.125, .545, w=.34, h=.14, light=False)
    cr = mat('crate', 0xc8883a, rough=.8); gr = [mat('mango', 0xffb02a, rough=.6), mat('guava', 0x9ad04a, rough=.6), mat('apple', 0xe84a3a, rough=.5)]; rnd = random.Random(8)
    for i, (x, y) in enumerate(((-.42, -2.0), (.42, -2.0), (0, -1.45), (-.45, -1.15), (.45, -1.15))):
        z = .74+(.26 if i == 2 else .12); box('cr', (x, y, z+.10), (.60, .46, .32), cr, bevel=.012); [box('sl', (x, y-.236, z+.0+j*.10), (.60, .012, .012), M['trim']) for j in (0, 1, 2)]
        for j in range(15): sphere('fr', (x+(j % 5-2)*.112, y+(j//5-1)*.135, z+.28+rnd.random()*.03), .072, gr[i % 3], seg=12, rings=8)
    tube('rl', [(-.76, -.80, 1.09), (-.70, -.82, 1.66), (.70, -.82, 1.66), (.76, -.80, 1.09)], .030, M['chrome'], seg=8)
    for x in (-.34, .34): rlamp(M, x, -.80, 1.735, .075, 'head', d=.03, sg=1)
    wing_mirrors(M, B, .84, .92, 1.19); pipe(M, .56, T+.05, .42, r=.036, l=.22); feet(S, M, B); shift(2.475)

def shoot(id, d, yaws=None, ss=4, keep=True):
    f, ppm, _ = V[id]; reset(samples=6); daylight(); f(); root = bake(); n = len(root.data.vertices); v = np.empty(n*3, np.float32); root.data.vertices.foreach_get('co', v); vs = v.reshape(n, 3)
    D = 15. if ppm > 50 else 22.; foc = ppm*D; z = 2.4 if ppm > 50 else 3.0; meta = dict(ppm=ppm, len=float(vs[:, 1].max()), wid=float(vs[:, 0].max()-vs[:, 0].min()), h=float(vs[:, 2].max()), fr=[]); R = []; carpages.SS = ss
    for i, y in enumerate(yaws or YT):
        a = y*D2R; X = vs[:, 0]*math.cos(a)-vs[:, 1]*math.sin(a); Y = vs[:, 0]*math.sin(a)+vs[:, 1]*math.cos(a); kk = foc/(Y+D); sx = X*kk; sy = (z-vs[:, 2])*kk-z*foc/D
        x0, x1, y0, y1 = math.floor(sx.min())-3, math.ceil(sx.max())+3, math.floor(sy.min())-3, math.ceil(sy.max())+3; W, H = int(x1-x0), int(y1-y0)
        for o in list(bpy.data.objects):
            if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
        cam_persp((0, -D, z), W, H, foc, -x0, -y0-z*foc/D); root.rotation_euler = (0, 0, a); bpy.context.view_layer.update(); P = carpages.pages(artlib.sc, W, H, None, 6); o, ms, zs, org = paintcar.paint(P, (foc, -x0, -y0-z*foc/D), seed=7+i, out=ss//2); meta['fr'].append(dict(yaw=y, ax=-x0, ay=-y0, w=W, h=H)); R.append((o, ms, org))
        if keep: np.savez_compressed(f'{d}/{id}_{i}.npz', im=(np.clip(o, 0, 1)*255+.5).astype(np.uint8), ms=(ms*255+.5).astype(np.uint8), org=np.array(org), out=ss/2)
    if keep: json.dump(meta, open(f'{d}/{id}.json', 'w'))
    print('DONE', id, round(meta['len'], 2), flush=True); return R
if __name__ == '__main__':
    d = '/home/claude/kr/art/v3t'; os.makedirs(d, exist_ok=True); ids = [a for a in sys.argv[1:] if not a.startswith('--')] or list(V); test = next((a[7:] for a in sys.argv if a.startswith('--test=')), None); T = []
    for id in ids:
        if test:
            for (o, ms, org) in shoot(id, d, [0, 32], keep=False): c = paintcar.tint(o, ms, {'taxi': 0xf6c21a, 'police': 0xf2f2ee, 'hatch': 0xe85a3a, 'suv': 0x3a5a8a, 'pickup': 0xb8382a, 'wagon': 0x3a7a5a}.get(id, 0x9aa8b8), 0xf2f2ee); bg = np.full((*c.shape[:2], 3), (.45, .45, .50), np.float32); T.append(((bg*(1-c[..., 3:])+c[..., :3]*c[..., 3:]).clip(0, 1)*255).astype(np.uint8))
        elif not os.path.exists(f'{d}/{id}.json') or '--force' in sys.argv: shoot(id, d)
    if test:
        W = 1500; x = y = rh = 0; S = np.full((4000, W, 3), 115, np.uint8)
        for t in T:
            if x+t.shape[1] > W: x = 0; y += rh+6; rh = 0
            S[y:y+t.shape[0], x:x+t.shape[1]] = t[:, :W-x]; x += t.shape[1]+6; rh = max(rh, t.shape[0])
        cv2.imwrite(test, S[:y+rh, :, ::-1])
