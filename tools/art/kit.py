"""The car maker's bench, second edition: a smooth shell shaped by numbers, and everything a real car has bolted, cut and glued to it.
x = across (right +), y = along (nose +), z = up; metres."""
from artlib import *
from carlib import keyed, lerp, cut, REC, LASTSEAT, SEAT
from mathutils.bvhtree import BVHTree
import mathutils
V3 = Vector
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def mats(S):
    M = {}
    m = lambda k, c, **kw: M.__setitem__(k, mat(k, c, **kw))
    m('paint', 0xa8a8a8, rough=.3, coat=1); m('paint2', 0xb0b0b0, rough=.3, coat=1); m('seam', 0x0c0a10, rough=.9)
    m('black', 0x17171c, rough=.45); m('gloss', 0x0a0a10, rough=.1, coat=1); m('trim', 0x26262e, rough=.6); m('hole', 0x050508, rough=.95); m('mesh', 0x101016, rough=.8)
    m('chrome', 0xe8ecf0, rough=.1, metal=1); m('alu', 0xb8bdc6, rough=.3, metal=.9); m('pipe', 0xc4c8d0, rough=.15, metal=1); m('pipein', 0x120e10, rough=.9); m('gold', 0xe0b04a, rough=.2, metal=1)
    m('rim', S.get('rimCol', 0xd8dce0), rough=.25, metal=.75); m('rimd', S.get('rimDark', 0x2a2c34), rough=.5); m('disc', 0x9aa0aa, rough=.35, metal=1); m('cal', S.get('caliper', 0xe03020), rough=.4)
    m('tyre', 0x1e1e24, rough=.85); m('tread', 0x19191e, rough=.9); m('groove', 0x08080b, rough=.95); m('tyrew', 0xefece2, rough=.6)
    m('leather', S.get('interior', 0x8a5a38), rough=.5); m('leather2', S.get('interior2', 0x2a1c18), rough=.6); m('carpet', S.get('carpet', 0x1a1418), rough=.95); m('dash', S.get('dash', 0x1e1a20), rough=.55); m('dial', 0xf4f2e8, rough=.4); m('needle', 0xe03020, rough=.4)
    m('glass', 0x9cc8e0, rough=.05, alpha=.26); m('glare', 0xf4fbff, rough=.05, alpha=.62); m('mirg', 0x9cc4dc, rough=.05, metal=1)
    m('tail', 0xe01820, rough=.12, emit=0xe01820, estr=.5); m('tailc', 0xff5a3a, rough=.12, emit=0xff5a3a, estr=.6); m('tail2', 0x8a0e16, rough=.12, emit=0x8a0e16, estr=.2); m('amber', 0xf08a18, rough=.12, emit=0xf08a18, estr=.45); m('rev', 0xf4f2ea, rough=.12)
    m('head', 0xfbf6e2, rough=.08, emit=0xfbf6e2, estr=.5); m('refl', 0xb8c4d0, rough=.1, metal=1); m('neon', S.get('neon', 0x3af0ff), rough=.2, emit=S.get('neon', 0x3af0ff), estr=1.6)
    m('badge', 0xf2f4f8, rough=.3); m('plate', 0xf4f3ee, rough=.4); m('platef', 0xd8dade, rough=.3, metal=.6)
    return M

# ------------------------------------------------------------------ the shell
class Shell:
    """the painted body: its mesh, and a way to find the skin from any side"""
    def __init__(s, o): s.o = o; s.retree()
    def retree(s):
        me = s.o.data; s.t = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); c = np.array([v.co[:] for v in me.vertices]); s.lo, s.hi = c.min(0), c.max(0)
    def hit(s, k, a, b, sg=1):
        """k: S side (a=y, b=z, sg picks the side), T top (a=x, b=y), B tail (a=x, b=z), F nose (a=x, b=z)"""
        if k == 'S': o, d = (sg*3, a, b), (-sg, 0, 0)
        elif k == 'T': o, d = (a, b, 4), (0, 0, -1)
        elif k == 'B': o, d = (a, -6, b), (0, 1, 0)
        else: o, d = (a, 6, b), (0, -1, 0)
        p, n, i, q = s.t.ray_cast(V3(o), V3(d))
        if p is None: p, n, i, q = s.t.find_nearest(V3((sg*1.0, a, b) if k == 'S' else (a, b, 1.0) if k == 'T' else (a, -2.4, b) if k == 'B' else (a, 2.4, b)))
        if n.dot(V3(d)) > 0: n = -n
        return p, n
    def z(s, x, y): return s.hit('T', x, y)[0].z
    def x(s, y, z): return s.hit('S', y, z)[0].x
    def back(s, x, z): return s.hit('B', x, z)[0].y
    def front(s, x, z): return s.hit('F', x, z)[0].y

def shell(S, M, N=None):
    from carlib import body
    S = dict(S); o = body(S, M); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o, do_unlink=True)
    n = len(me.vertices); a = np.empty(n*3, np.float32); me.vertices.foreach_get('co', a); V = a.reshape(n, 3).astype(np.float64)
    for f in S.get('shape', []): V = f(V)
    me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.clear(); me.materials.append(M['paint'])
    ob = bpy.data.objects.new('shell', me); link(ob); return Shell(ob)
# --- things a panel beater does to the skin (all symmetric)
def _side(V): w = np.maximum(np.abs(V[:, 0]), 1e-6); return np.sign(V[:, 0]), w
def flare(ya, ra, amt=.05, wid=.15, up=.0, zmax=9, R=1.12):
    """the wing swells round its wheel"""
    def f(V):
        sg, w = _side(V); r = np.hypot(V[:, 1]-ya, (V[:, 2]-ra)); g = np.exp(-(np.maximum(r-ra*R, 0)/wid)**2)*sm(ra*.2, ra*.9, r); s = sm(.45, .72, w)*(V[:, 2] < zmax); V = V.copy(); V[:, 0] += sg*amt*g*s
        if up: V[:, 2] += up*np.exp(-((V[:, 1]-ya)/(ra*1.25))**2)*sm(.35, .62, w)*sm(ra*1.5, ra*2.3, V[:, 2])
        return V
    return f
def crease(pts, amt=.02, up=.05, down=.10, wmin=.5):
    """a line pressed along the flank: pts [(y, z)]; swells out to the line, falls away sharply under it (or over it)"""
    P = np.array(pts, float)
    def f(V):
        sg, w = _side(V); zl = np.interp(V[:, 1], P[:, 0], P[:, 1]); d = V[:, 2]-zl; e = np.where(d > 0, np.exp(-d/up), np.exp(d/down)); fade = sm(P[0, 0], P[0, 0]+.25, V[:, 1])*(1-sm(P[-1, 0]-.25, P[-1, 0], V[:, 1])); V = V.copy(); V[:, 0] += sg*amt*e*fade*sm(wmin, wmin+.12, w); return V
    return f
def hollow(yc, zc, ry, rz, amt=.05, wmin=.55, p=4):
    """a scallop pressed into the flank"""
    def f(V):
        sg, w = _side(V); q = np.abs((V[:, 1]-yc)/ry)**p+np.abs((V[:, 2]-zc)/rz)**p; V = V.copy(); V[:, 0] -= sg*amt*(1-sm(.35, 1.25, q))*sm(wmin, wmin+.1, w); return V
    return f
def hump(x0, y0, rx, ry, amt=.04, p=2, zmin=.45):
    """a bulge (or, below nought, a dip) in the deck, on both sides if x0"""
    def f(V):
        w = np.abs(V[:, 0]); q = np.abs((w-abs(x0))/rx)**p+np.abs((V[:, 1]-y0)/ry)**p; V = V.copy(); V[:, 2] += amt*np.exp(-q*1.6)*sm(zmin, zmin+.12, V[:, 2]); return V
    return f
def pinch(y0, ry, amt, zlo=0, zhi=9):
    def f(V):
        sg, w = _side(V); V = V.copy(); V[:, 0] -= sg*amt*np.exp(-((V[:, 1]-y0)/ry)**2)*sm(.4, .7, w)*sm(zlo-.1, zlo+.05, V[:, 2])*(1-sm(zhi-.05, zhi+.1, V[:, 2])); return V
    return f

# ------------------------------------------------------------------ outlines
def rrect(cx, cy, w, h, r=.03, n=5, skew=0, taper=0):
    """rounded box as an outline; skew leans the top across, taper narrows it"""
    out = []; r = min(r, w/2-.001, h/2-.001)
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n+1): a = (a0+90*i/n)*D2R; x, y = sx*(w/2-r)+math.cos(a)*r, sy*(h/2-r)+math.sin(a)*r; out.append((cx+x*(1-taper*y/h)+skew*y/h, cy+y))
    return out
def oval(cx, cy, rx, ry, n=28, rot=0, p=2):
    o = []
    for i in range(n): a = 2*math.pi*i/n; c, s = math.cos(a), math.sin(a); x, y = rx*math.copysign(abs(c)**(2/p), c), ry*math.copysign(abs(s)**(2/p), s); o.append((cx+x*math.cos(rot)-y*math.sin(rot), cy+x*math.sin(rot)+y*math.cos(rot)))
    return o
def smoothpts(P, k=8, closed=False):
    """a Catmull-Rom curve through the points"""
    P = [np.array(p, float) for p in P]; n = len(P); out = []; g = (lambda i: P[i % n]) if closed else (lambda i: P[max(0, min(n-1, i))])
    for i in range(n if closed else n-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for j in range(k): t = j/k; out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    if not closed: out.append(tuple(P[-1]))
    return out
def dense(P, step=.03, closed=False):
    out = []; n = len(P)
    for i in range(n if closed else n-1):
        a, b = np.array(P[i], float), np.array(P[(i+1) % n], float); k = max(1, int(np.linalg.norm(b-a)/step))
        for j in range(k): out.append(tuple(a+(b-a)*j/k))
    if not closed: out.append(tuple(P[-1]))
    return out
SG = {'S': (1, -1)}
def seam(B, k, P, r=.0046, m=None, M=None, closed=False, lift=.0, both=True, step=.03):
    """a gap between panels: a thin dark line laid on the skin.  Side lines come on both sides; top, tail and nose lines are mirrored too when both"""
    for sg in ((1, -1) if both else (1,)):
        pts = []
        for a, b in dense(P, step, closed):
            if k == 'S': p, n = B.hit(k, a, b, sg)
            else: p, n = B.hit(k, a*sg, b)
            pts.append(p+n*lift)
        tube('seam', pts, r, m or M['seam'], seg=4, closed=closed)
def patch(B, k, P, m, lift=.004, thick=0, sg=1, step=.035, smooth=True):
    """a piece of any outline laid on the skin like a transfer: stripes, lenses, black panels, grilles"""
    P = dense(P, step, True); A = np.array(P); lo, hi = A.min(0), A.max(0); vs = [V3((float(x), float(y))) for x, y in P]; n = len(vs); ed = [(i, (i+1) % n) for i in range(n)]
    ins = lambda q: _inside(q, A)
    for x in np.arange(lo[0]+step*.6, hi[0], step):
        for y in np.arange(lo[1]+step*.6, hi[1], step):
            if ins((x, y)) and np.min(np.hypot(A[:, 0]-x, A[:, 1]-y)) > step*.45: vs.append(V3((float(x), float(y))))
    v2, e2, f2, *_ = mathutils.geometry.delaunay_2d_cdt(vs, ed, [], 1, 1e-6); out = []; nr = []
    for q in v2: p, nn = B.hit(k, q.x if k == 'S' else q.x*sg, q.y, sg); out.append(p+nn*lift); nr.append(nn)
    F = [tuple(f) for f in f2]
    me = mesh_obj('patch', out, F, m, smooth=smooth); bm = bmesh.new(); bm.from_mesh(me.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me.data); bm.free()
    a = sum((p.normal.dot(nr[p.vertices[0]]) for p in me.data.polygons)); 
    if a < 0: me.data.flip_normals()
    if thick: mod(me, 'SOLIDIFY', thickness=thick, offset=-1)
    return me
def _inside(q, A):
    x, y = q; X, Y = A[:, 0], A[:, 1]; X2, Y2 = np.roll(X, -1), np.roll(Y, -1); c = ((Y > y) != (Y2 > y)); 
    with np.errstate(divide='ignore', invalid='ignore'): t = X+(y-Y)/(Y2-Y)*(X2-X)
    return (np.sum(c & (x < t)) & 1) == 1
def patch2(B, k, P, m, **kw):
    if k == 'S': return [patch(B, k, P, m, sg=s, **kw) for s in (1, -1)]
    return [patch(B, k, P, m, sg=s, **kw) for s in (1, -1)]
def prism(P, k, a0, a1, m, bevel=0):
    """an outline pushed from depth a0 to a1 along the axis of view k"""
    n = len(P); f3 = (lambda a, b, d: (d, a, b)) if k == 'S' else (lambda a, b, d: (a, b, d)) if k == 'T' else (lambda a, b, d: (a, d, b))
    V = [f3(a, b, a0) for a, b in P]+[f3(a, b, a1) for a, b in P]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = mesh_obj('prism', V, F, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if bevel: mod(o, 'BEVEL', width=bevel, segments=3, limit_method='ANGLE', angle_limit=.6); mod(o, 'WEIGHTED_NORMAL'); o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
    return o
def sink(B, k, P, a0, a1, m, both=False):
    """cut a well of this outline into the shell, from a0 (outside) to a1 (its floor)"""
    for sg in ((1, -1) if both else (1,)):
        Q = [(a*sg, b) for a, b in P] if k != 'S' else P; t = prism(Q, k, a0*(sg if k == 'S' else 1), a1*(sg if k == 'S' else 1), m); cut(B.o, t, m)
def frame(P, k, d, r, m, both=False, closed=True, lift=0):
    """a round moulding along an outline at depth d"""
    f3 = (lambda a, b: (d, a, b)) if k == 'S' else (lambda a, b: (a, b, d)) if k == 'T' else (lambda a, b: (a, d, b))
    for sg in ((1, -1) if both else (1,)): tube('frame', [f3(a*(sg if k != 'S' else 1), b) for a, b in P], r, m, seg=6, closed=closed)

# ------------------------------------------------------------------ wheels
def tyre(S, M, x, y, r, w, sg, style='star', rr=.66, lip=.0, letters=False, wide=0):
    """fat rubber with grooves and blocks, a dished rim, a disc and a caliper behind; sg +1 on the right"""
    root = empty('wheel', (x, y, r)); R = r*rr; h = w/2
    prof = [(R*.98, -h*.80), (R*1.05, -h*.94), (r*.86, -h*1.04), (r*.945, -h*1.0), (r*.985, -h*.88), (r, -h*.72)]
    lathe('wall', prof, M['tyre'], seg=56, axis='X', parent=root); lathe('wall', [(a, -b) for a, b in prof], M['tyre'], seg=56, axis='X', parent=root)
    # the tread: ribs with grooves between
    k = 4; g = .055*w*2; span = h*1.44; rib = (span-(k-1)*g)/k; x0 = -h*.72
    for i in range(k):
        a = x0+i*(rib+g); lathe('rib', [(r*.972, a), (r, a+.004), (r, a+rib-.004), (r*.972, a+rib)], M['tread'], seg=56, axis='X', parent=root)
    lathe('grv', [(r*.972, x0), (r*.972, -x0)], M['groove'], seg=40, axis='X', parent=root)
    n = 22
    for i in range(n):
        for j in range(k):
            a = 2*math.pi*(i+(.5 if j & 1 else 0))/n; c = x0+j*(rib+g)+rib/2; b = box('sipe', (c, math.cos(a)*r*1.0005, math.sin(a)*r*1.0005), (rib*1.02, .012, .012), M['groove'], parent=root); b.rotation_euler = (a+math.pi/2+(.45 if j < k/2 else -.45)*0, 0, (.35 if j < k/2 else -.35)*0)
    f = h*.80*sg; dish = S.get('dish', .35)*w
    if S.get('whitewall'): lathe('ww', [(r*.76, sg*(h*1.012)), (r*.80, sg*(h*1.046)), (r*.88, sg*(h*1.046)), (r*.90, sg*(h*1.02))], M['tyrew'], seg=56, axis='X', parent=root)
    if letters:
        for q in range(2): lathe('let', [(r*.80, sg*(h*1.028)), (r*.86, sg*(h*1.048))], M['tyrew'], seg=56, axis='X', parent=root) if False else None
        for q in (0, 1):
            for i in range(7):
                a = math.pi*q+(i-3)*.17+math.pi/2; b = box('let', (sg*h*1.035, math.cos(a)*r*.835, math.sin(a)*r*.835), (.012, r*.10, r*.10), M['tyrew'], parent=root); b.rotation_euler = (a+math.pi/2, 0, 0)
    lathe('lip', [(R*1.03, f-sg*.012), (R*1.045, f+sg*.004), (R*1.0, f+sg*.010), (R*.955, f-sg*.004), (R*.93, f-sg*dish)], M['chrome' if S.get('liplit') else 'rim'], seg=56, axis='X', parent=root)
    lathe('barrel', [(R*.93, f-sg*dish), (R*.90, -f)], M['rimd'], seg=40, axis='X', parent=root)
    cyl('back', (f-sg*w*.62, 0, 0), R*.95, .01, M['hole'], axis='X', seg=32, parent=root); cyl('disc', (f-sg*w*.50, 0, 0), R*.74, .025, M['disc'], axis='X', seg=40, parent=root)
    b = box('cal', (f-sg*w*.42, -R*.52, R*.36), (.05, R*.34, R*.52), M['cal'], bevel=.012, parent=root); b.rotation_euler = (.6, 0, 0)
    fx = f-sg*dish*.55
    def spoke(a, r0, r1, w0, w1, t=.03, m='rim', x0=0, x1=0, bev=.006):
        ca, sa = math.cos(a), math.sin(a); V = []
        for rad, ww, xx in ((r0, w0, x0), (r1, w1, x1)):
            for u in (-1, 1):
                for d in (0, -t): V.append((fx+sg*(xx+d), ca*rad-sa*u*ww/2, sa*rad+ca*u*ww/2))
        o = mesh_obj('spoke', V, [(0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5)], M[m], parent=root); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); mod(o, 'BEVEL', width=bev, segments=2); return o
    def bolts(rad, n, rb=.010, m='chrome'):
        for i in range(n): a = 2*math.pi*i/n+.3; cyl('bolt', (fx+sg*.012, math.cos(a)*rad, math.sin(a)*rad), rb, .012, M[m], axis='X', seg=6, parent=root)
    if style == 'star':          # five fat blades
        for i in range(5): spoke(2*math.pi*i/5+math.pi/2, R*.14, R*.95, R*.34, R*.24, x0=-.004, x1=.006)
        cyl('hub', (fx, 0, 0), R*.25, .035, M['rim'], axis='X', seg=28, bevel=.006, parent=root); cyl('cap', (fx+sg*.020, 0, 0), R*.11, .02, M['paint' if S.get('caps') else 'black'], axis='X', seg=20, bevel=.004, parent=root); bolts(R*.185, 5)
    elif style == 'split':       # five pairs
        for i in range(5):
            for d in (-.13, .13): spoke(2*math.pi*i/5+math.pi/2+d, R*.18, R*.95, R*.10, R*.13, x1=.004)
        cyl('hub', (fx, 0, 0), R*.24, .035, M['rim'], axis='X', seg=28, bevel=.006, parent=root); cyl('cap', (fx+sg*.02, 0, 0), R*.12, .02, M['black'], axis='X', seg=20, bevel=.004, parent=root); bolts(R*.18, 5)
    elif style == 'phone':       # a plate with five round holes
        cyl('plate', (fx-sg*.012, 0, 0), R*.93, .02, M['rim'], axis='X', seg=48, parent=root)
        for i in range(5): a = 2*math.pi*i/5+math.pi/2; cyl('hole', (fx, math.cos(a)*R*.60, math.sin(a)*R*.60), R*.215, .006, M['hole'], axis='X', seg=24, parent=root); lathe('hr', [(R*.215, 0), (R*.235, .006), (R*.26, 0)], M['rim'], seg=24, axis='X', c=(fx, math.cos(a)*R*.60, math.sin(a)*R*.60), parent=root)
        cyl('hub', (fx, 0, 0), R*.25, .04, M['rim'], axis='X', seg=28, bevel=.008, parent=root); cyl('cap', (fx+sg*.022, 0, 0), R*.13, .02, M['black'], axis='X', seg=20, bevel=.004, parent=root); bolts(R*.19, 5)
    elif style == 'mag':         # American five-spoke, polished
        for i in range(5): spoke(2*math.pi*i/5+math.pi/2, R*.16, R*.94, R*.22, R*.36, t=.04, m='chrome', x0=.012, x1=-.004); spoke(2*math.pi*i/5+math.pi/2, R*.34, R*.86, R*.07, R*.15, t=.006, m='rimd', x0=.013, x1=.0005)
        cyl('hub', (fx+sg*.006, 0, 0), R*.24, .05, M['chrome'], axis='X', seg=28, bevel=.01, parent=root); cyl('cap', (fx+sg*.034, 0, 0), R*.13, .02, M['cal'], axis='X', seg=20, bevel=.004, parent=root); bolts(R*.195, 5, .012)
    elif style == 'wire':
        for i in range(40):
            a = 2*math.pi*i/40; a2 = a+(.6 if i & 1 else -.6); tube('sp', [(fx+sg*(.05 if i & 1 else -.01), math.cos(a2)*R*.17, math.sin(a2)*R*.17), (fx-sg*(.01 if i & 1 else .03), math.cos(a)*R*.94, math.sin(a)*R*.94)], .0052, M['chrome'], seg=4, parent=root)
        lathe('hub', [(R*.20, -.05), (R*.17, .02), (R*.13, .06), (R*.10, .075), (0, .08)], M['chrome'], seg=24, axis='X', c=(fx, 0, 0), parent=root) if sg > 0 else lathe('hub', [(R*.20, .05), (R*.17, -.02), (R*.13, -.06), (R*.10, -.075), (0, -.08)], M['chrome'], seg=24, axis='X', c=(fx, 0, 0), parent=root)
        for i in range(2 if S.get('spinner', 2) == 2 else 3): a = math.pi*i+.5 if S.get('spinner', 2) == 2 else 2*math.pi*i/3+.5; spoke(a, R*.06, R*.42, R*.13, R*.10, t=.02, m='chrome', x0=.09, x1=.07)
    elif style == 'turbine':     # a fan of thin blades
        for i in range(16): spoke(2*math.pi*i/16, R*.24, R*.95, R*.06, R*.15, x0=.0, x1=-.012, m='rim')
        lathe('hub', [(R*.28, 0), (R*.22, sg*.018), (0, sg*.03)], M['rim'], seg=28, axis='X', c=(fx, 0, 0), parent=root); lathe('ring', [(R*.955, sg*.012), (R*.985, sg*.02), (R*1.01, sg*.012)], M['neon'], seg=56, axis='X', c=(f, 0, 0), parent=root)
    elif style == 'cone':        # a big chrome dish
        lathe('dish', [(R*.96, 0), (R*.80, sg*.012), (R*.66, -sg*.004), (R*.36, sg*.004), (R*.30, sg*.03), (R*.12, sg*.055), (0, sg*.06)], M['chrome'], seg=48, axis='X', c=(fx, 0, 0), parent=root)
        for i in range(24): spoke(2*math.pi*i/24, R*.68, R*.92, R*.05, R*.09, t=.004, m='rim', x0=.004, x1=.010)
        lathe('band', [(R*.38, sg*.005), (R*.64, 0)], M['paint'], seg=48, axis='X', c=(fx+sg*.002, 0, 0), parent=root); bolts(R*.22, 5, .012)
    elif style == 'steel':       # a painted wheel with a small bright cap
        lathe('dish', [(R*.96, 0), (R*.80, -sg*.02), (R*.52, sg*.012), (R*.34, sg*.006), (0, sg*.006)], M['rim'], seg=48, axis='X', c=(fx, 0, 0), parent=root)
        for i in range(12): a = 2*math.pi*i/12; cyl('hole', (fx-sg*.004, math.cos(a)*R*.68, math.sin(a)*R*.68), R*.07, .02, M['hole'], axis='X', seg=14, parent=root)
        lathe('cap', [(R*.34, sg*.006), (R*.32, sg*.03), (R*.20, sg*.045), (0, sg*.05)], M['chrome'], seg=32, axis='X', c=(fx, 0, 0), parent=root)
    return root
def axles(S, M, B, R=1.115, lip='paint', lipr=.016, both=('r', 'f'), depth=.40):
    """four wheels, the wells they stand in, and the rolled edge round each"""
    for e in ('r', 'f'):
        ya, ra, tw, ww = S['y'+e], S['r'+e], S['t'+e], S['w'+e]
        for sg in (1, -1):
            c = cyl('arch', (sg*(tw-ww/2-.06+depth/2+.2), ya, ra), ra*R, depth+.4, M['hole'], axis='X', seg=48); cut(B.o, c, M['hole'])
            if lip:
                pts = []
                for i in range(41):
                    a = (-28+236*i/40)*D2R; y, z = ya+math.cos(a)*ra*R, ra+math.sin(a)*ra*R
                    if z < .12: continue
                    p, n, *_ = B.t.ray_cast(V3((sg*3, y, z)), V3((-sg, 0, 0)))
                    if p is None or abs(p.x) < tw-ww*.7: continue
                    pts.append(p+V3((sg*.004, 0, 0)))
                if len(pts) > 6: tube('lip', pts, lipr, M[lip], seg=8)
            tyre(S, M, sg*tw, ya, ra, ww, sg, S.get('rim', 'star') if e == 'r' or not S.get('rimF') else S['rimF'], S.get('rimR', .66), letters=S.get('letters'))
    for sg in (1, -1): cyl('strut', (sg*(S['tr']-S['wr']*.5-.10), S['yr'], S['rr']), .05, .3, M['trim'], axis='X', seg=12); tube('arm', [(sg*(S['tr']-S['wr']*.4), S['yr'], S['rr']*.8), (sg*.20, S['yr']-.05, S['rr']*.9)], .025, M['trim'])
    tube('axle', [(-S['tr'], S['yr'], S['rr']), (S['tr'], S['yr'], S['rr'])], .03, M['trim']); box('floor', (0, 0, S.get('floor', .22)), (S['tr']*1.7, S['L']*.80, .05), M['hole'])

# ------------------------------------------------------------------ lamps
def rlamp(M, x, y, z, r, k='tail', d=.03, rim='chrome', sg=-1, core=True, tilt=0, yaw=0, rw=.16, deep=0, bulb='tailc'):
    """a round lamp facing astern (sg -1) or ahead: ring, reflector, a lens with rings pressed in it"""
    e = empty('lamp', (x, y, z)); e.rotation_euler = ((math.pi/2 if sg < 0 else -math.pi/2)+tilt*sg*-1, 0, yaw)
    if rim: lathe('ring', [(r*.96, -.03), (r*(1+rw*.45), d*.55), (r*(1+rw), d*.35), (r*(1+rw), -.05)], M[rim], seg=36, parent=e)
    if deep: lathe('tun', [(r*.96, -.03), (r*.9, -deep)], M['black'], seg=32, parent=e)
    b = -deep
    if k == 'head':
        lathe('refl', [(r*.96, b), (r*.6, b+d*.15), (0, b-d*.1)], M['refl'], seg=36, parent=e); lathe('lens', [(r*.95, b+d*.1), (r*.75, b+d*.8), (r*.4, b+d*1.25), (0, b+d*1.4)], M['head'], seg=36, parent=e)
        for i in range(-3, 4): h = r*math.sqrt(max(0, 1-(i/4)**2))*.80; tube('rib', [(i*r/4, -h, b+d*1.0), (i*r/4, 0, b+d*1.46), (i*r/4, h, b+d*1.0)], .0028, M['platef'], seg=4, parent=e)
    else:
        lathe('lens', [(r*.96, b), (r*.88, b+d*.7), (r*.70, b+d*.9)], M[k], seg=36, parent=e); lathe('lens2', [(r*.70, b+d*.86), (r*.66, b+d*.98), (r*.44, b+d*1.02), (r*.42, b+d*.94)], M['tail2' if k != 'amber' else k], seg=36, parent=e); lathe('core', [(r*.42, b+d*.98), (r*.30, b+d*1.25), (0, b+d*1.35)], M[bulb if k != 'amber' else 'amber'] if core else M[k], seg=28, parent=e)
    return e
def blamp(M, P, y, k='tail', d=.03, bez=.012, ribs=0, axis='x', rim='black', both=True, bright=True, tilt=0):
    """a lamp of any outline [(x, z)] on a flat tail at y: bezel, lens, ribs, and the glow of the bulb"""
    for sg in ((1, -1) if both else (1,)):
        Q = [(a*sg, b) for a, b in P]; prism(Q, 'B', y-d, y+.03, M[k], bevel=.006); A = np.array(Q); c = A.mean(0); lo, hi = A.min(0), A.max(0)
        if rim: frame([tuple(q) for q in (A-c)*(1+bez*2/np.maximum(hi-lo, .02))+c], 'B', y-d*.55, bez, M[rim])
        if bright:
            q = (A-c)*np.array([.52, .46])+c; prism([tuple(v) for v in q], 'B', y-d-.003, y-d+.01, M['tailc' if k.startswith('tail') else k], bevel=.004)
        if ribs:
            for i in range(1, ribs):
                t = i/ribs
                if axis == 'x': x = lo[0]+(hi[0]-lo[0])*t; box('rib', (x, y-d-.004, c[1]), (.005, .006, (hi[1]-lo[1])*.86), M['tail2' if k.startswith('tail') else 'black'])
                else: z = lo[1]+(hi[1]-lo[1])*t; box('rib', (c[0], y-d-.004, z), ((hi[0]-lo[0])*.92, .006, .005), M['tail2' if k.startswith('tail') else 'black'])

# ------------------------------------------------------------------ trim
def pipe(M, x, y, z, r=.05, l=.22, m='pipe', oval_=1.0, cutang=0):
    REC['pipes'].append((x, y-l/2, z)); o = lathe('pipe', [(r*.80, -l/2+.05), (r*.84, -l/2+.004), (r*.92, -l/2-.004), (r*1.03, -l/2+.002), (r*1.03, -l/2+.020), (r, -l/2+.03), (r, l/2)], M[m], seg=32, axis='Y', c=(x, y, z)); i = cyl('pipein', (x, y-l/2+.05, z), r*.82, .01, M['pipein'], axis='Y', seg=28)
    lathe('pin', [(r*.80, -l/2+.05), (r*.84, -l/2+.004)], M['pipein'], seg=28, axis='Y', c=(x, y, z)); 
    # turned end up: lathe about Y maps height to -y; keep the mouth astern
    for q in (o,): q.scale = (oval_, 1, 1) if False else (1, 1, 1)
    return o
def numberplate(M, y, z, s='', w=.36, h=.155, tilt=0, frame_='black', light=True, x=0):
    REC['plate'] = (x, y-.014, z, w, h); e = empty('plate', (x, y, z)); e.rotation_euler = (tilt, 0, 0); box('pl', (0, .004, 0), (w+.024, .014, h+.024), M[frame_], bevel=.008, parent=e); box('pf', (0, -.006, 0), (w, .012, h), M['plate'], bevel=.004, parent=e)
    if light:
        for sg in (-1, 1): box('ll', (sg*w*.28, .0, h/2+.028), (.07, .03, .018), M['chrome' if frame_ == 'chrome' else 'black'], bevel=.005, parent=e)
    return e
def bumper(M, B, y, z, w, h=.09, d=.10, front=False, wrap=.30, over=(), m='chrome', n=25, lip=True, ends=.0, oh=1.9):
    """a pressed blade wrapped round the corners, with a crease, a rubber strip or overriders"""
    sg = 1 if front else -1; pts = []
    for i in range(n):
        t = -1+2*i/(n-1); a = abs(t); c = max(0, (a-.80)/.20); pts.append((w*t*(1-.012*c), y-sg*(.05*a*a)-sg*wrap*c**1.7, z+ends*c, 1-.50*c*c))
    prof = [(-.50, -.030), (-.46, .006), (-.30, .022), (-.05, .030), (0, .022), (.05, .030), (.30, .022), (.46, .006), (.50, -.030)] if lip else [(-.5, -.03), (-.40, .012), (-.15, .026), (.15, .026), (.40, .012), (.5, -.03)]; V = []; F = []; k = len(prof)
    for (x, yy, zz, kh) in pts:
        for dz, dd in prof: V.append((x, yy+sg*dd*1.2*kh, zz+dz*h*kh))
    for i in range(n-1):
        for j in range(k-1): F.append((i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1))
    o = mesh_obj('bumper', V, F, M[m], smooth=True); mod(o, 'SOLIDIFY', thickness=.016); 
    for x in over:
        b = box('over', (x, y+sg*.045, z+.01), (.07, .085, h*oh), M[m], bevel=.030, seg=4); box('overr', (x, y+sg*.092, z+.01), (.022, .012, h*oh*.62), M['black'], bevel=.005)
    return o
def mirror(M, B, x, y, z, sg, kind='wing', s=1.0, m='paint'):
    if kind == 'round':
        tube('stalk', [(x-sg*.05, y+.02, z-.12), (x-sg*.02, y, z-.05), (x, y, z)], .009, M['chrome'], seg=6); lathe('shell', [(0, .055), (.035, .048), (.060, .022), (.066, -.004), (.060, -.012)], M['chrome'], seg=28, c=(x+sg*.03, y+.01, z+.03)).rotation_euler = (-math.pi/2, 0, 0); cyl('mg', (x+sg*.03, y-.004, z+.03), .059*s, .006, M['mirg'], axis='Y', seg=28)
    else:
        tube('arm', [(x-sg*.06, y+.05, z-.05), (x+sg*.02, y+.03, z-.01)], .020, M['black'], seg=8); p = rrect(0, 0, .21*s, .12*s, .035*s, skew=-.03*sg)
        o = prism([(x+sg*.12*s+a, z+.015+b) for a, b in p], 'B', y-.03, y+.06, M[m], bevel=.018); g = prism([(x+sg*.12*s+a*.84, z+.015+b*.80) for a, b in p], 'B', y-.036, y-.028, M['mirg'])
def screen(S, M, y0, z0, w0, y1, z1, w1, m='black', bow=.10, r=.022, glare=True, mirror_=True, header=True, wipers=2, n=15, visor=False):
    """a raked, curved windscreen with a real frame: foot at (y0, z0), top at (y1, z1)"""
    bot = []; top = []
    for i in range(n): t = -1+2*i/(n-1); b = (1-t*t); bot.append((w0*t, y0+bow*1.5*b, z0+.02*b)); top.append((w1*t, y1+bow*b, z1+.018*b))
    tube('pillar', [bot[0], top[0]], r*1.25, M[m], seg=8); tube('pillar', [bot[-1], top[-1]], r*1.25, M[m], seg=8)
    if header: tube('header', top, r, M[m], seg=8)
    tube('cowl', bot, r*.8, M['black'], seg=8)
    ev = lambda u, t: tuple(np.array([w0*t, y0+bow*1.5*(1-t*t), z0+.02*(1-t*t)])*(1-u)+np.array([w1*t, y1+bow*(1-t*t), z1+.018*(1-t*t)])*u)
    k = 6; V = [ev(j/(k-1), -1+2*i/(n-1)) for j in range(k) for i in range(n)]; mesh_obj('glass', V, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(k-1) for i in range(n-1)], M['glass'], smooth=True)
    if glare:
        for (a, b) in ((-.62, -.40), (-.34, -.28), (.42, .52)):
            q = [ev(u, a+(b-a)*v+.30*(u-.5)) for u in (.06, .35, .65, .94) for v in (0, 1)]; q = [(x, y-.012, z) for x, y, z in q]; mesh_obj('glare', q, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(3)], M['glare'], smooth=True)
    if mirror_: c = ev(.86, 0); box('rvm', (c[0], c[1]-.10, c[2]), (.24, .035, .065), M['black'], bevel=.014, seg=3); box('rvg', (c[0], c[1]-.122, c[2]), (.21, .006, .045), M['mirg']); tube('rvs', [(c[0], c[1]-.08, c[2]+.02), (c[0], c[1]-.01, c[2]+.05)], .008, M['black'], seg=4)
    if visor:
        for sg in (-1, 1): box('vis', (sg*w1*.45, y1-.07, z1-.01), (w1*.62, .11, .018), M['leather'], bevel=.008, rot=(-.5, 0, 0))
    for i in range(wipers): t = (-.45, .22)[i]; p = ev(.02, t); q = ev(.10, t+.42); tube('wip', [(p[0], p[1]+.02, p[2]+.02), (q[0], q[1]+.03, q[2]+.01)], .007, M['black'], seg=4)
    return ev
def chair(M, x, y, z, w=.52, h=.64, rec=14, style='bucket', hr=True, m='leather', m2='leather2', piping=None):
    """a seat with its bolsters, pleats and headrest"""
    LASTSEAT[0] = (abs(x), y, z); R = rec*D2R; e = empty('seat', (x, y, z)); bk = empty('bk', (0, -.12, .02)); bk.parent = e; bk.rotation_euler = (R, 0, 0)
    box('shell', (0, -.05, h*.48), (w*.98, .09, h*.98), M[m2], bevel=.045, seg=4, parent=bk)
    for i in range(5): box('pleat', ((i-2)*w*.122, .015, h*.48), (w*.118, .09, h*.74), M[m], bevel=.026, seg=3, parent=bk)
    for s in (-1, 1): box('bol', (s*w*.40, .045, h*.44), (w*.18, .16, h*.84), M[m], bevel=.05, seg=4, parent=bk); box('cb', (s*w*.40, .20, .07), (w*.18, .50, .16), M[m], bevel=.05, seg=4, parent=e)
    box('cush', (0, .20, .04), (w*.66, .50, .15), M[m], bevel=.05, seg=4, parent=e); box('top', (0, -.02, h*.92), (w*.78, .12, .12), M[m], bevel=.05, seg=4, parent=bk)
    if hr:
        box('hr', (0, -.02, h+.115), (w*.50, .10, .165), M[m], bevel=.045, seg=4, parent=bk); box('hrb', (0, -.072, h+.115), (w*.34, .02, .10), M[m2], bevel=.02, parent=bk)
        for s in (-1, 1): cyl('post', (s*.07, -.02, h+.01), .009, .10, M['chrome'], parent=bk, seg=8)
    return e
def office(S, M, B, y0, y1, w0, w1, zdash, sy, sx, sz, sw=.52, sh=.62, hr=True, rec=14, floor=.28, wood=False, wheel='sport', console=True, r=.10, dials=3, dashw=None, cards=True, ztop=1.5, seats=True):
    """the cockpit: a well cut in the shell, carpet, trimmed doors, dashboard with dials, wheel, lever, two chairs"""
    v = []
    for zz, k in ((floor, .94), (ztop, 1.0)):
        for (x, y) in ((-w0, y0), (w0, y0), (w1, y1), (-w1, y1)): v.append((x*k, y, zz))
    t = mesh_obj('tub', v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M['leather2']); mod(t, 'BEVEL', width=r, segments=5, limit_method='NONE'); cut(B.o, t, M['leather2'])
    # a padded roll round the edge of the cut
    P = rrect(0, (y0+y1)/2, 2*w0, y1-y0, r*1.1, n=4, taper=(w0-w1)/w0); pts = []
    for (x, y) in dense(P, .05, True): p, n = B.hit('T', x, y); pts.append(p+V3((0, 0, .002)))
    tube('coam', pts, .020, M[S.get('coam', 'leather')], seg=8, closed=True)
    if cards:
        for sg in (-1, 1): 
            L = y1-y0; xw = lambda y: (w0+(w1-w0)*(y-y0)/L)*.965; ym = y0+L*.50; box('card', (sg*xw(ym), ym, floor+.30), (.03, L*.80, .30), M['leather'], bevel=.012); box('rest', (sg*(xw(ym)-.03), ym-.05, floor+.36), (.07, L*.42, .05), M['leather2'], bevel=.02, seg=3); tube('pull', [(sg*(xw(ym)-.025), ym+.12, floor+.44), (sg*(xw(ym)-.045), ym+.20, floor+.445), (sg*(xw(ym)-.025), ym+.28, floor+.44)], .008, M['chrome'], seg=5)
    dw = dashw or w1*1.86; dm = mat('wood', 0x8a4e22, rough=.25, coat=1) if wood else M['dash']; yd = y1-.02
    o = box('dash', (0, yd+.04, zdash+.01), (dw, .30, .15), M['dash'], bevel=.055, seg=4); box('fascia', (0, yd-.115, zdash-.015), (dw*.94, .02, .115), dm, bevel=.012)
    sw0 = -sx
    for i in range(dials):
        cx = sw0+(i-(dials-1)/2)*.115; big = .046 if i != dials//2 or dials < 3 else .038; c = lathe('ring', [(big, 0), (big*1.18, .008), (big*1.28, 0)], M['chrome'], seg=24, c=(cx, yd-.128, zdash-.005)); c.rotation_euler = (math.pi/2, 0, 0); cyl('dial', (cx, yd-.128, zdash-.005), big, .004, M['dial' if S.get('dialw') else 'hole'], axis='Y', seg=24); tube('ndl', [(cx, yd-.133, zdash-.005), (cx+big*.55, yd-.133, zdash+big*.45)], .003, M['needle'], seg=4)
    box('glove', (sx, yd-.127, zdash-.015), (.30, .006, .075), M['leather2'], bevel=.01); box('radio', (0, yd-.13, zdash-.02), (.17, .02, .055), M['gloss'], bevel=.006); box('radl', (0, yd-.142, zdash-.016), (.10, .004, .016), M['neon'] if S.get('radn') else mat('radiolit', 0x7af0b0, emit=0x7af0b0, estr=.6))
    # the wheel: rim, spokes, boss
    W = empty('steer', (sw0, y1-.30, zdash+.0)); W.rotation_euler = (math.pi/2-.42, 0, 0); wm = mat('wood', 0x8a4e22, rough=.25, coat=1) if wood else M['black']; R0 = S.get('sw', .185)
    lathe('swr', [(R0-.014, 0), (R0-.010, .010), (R0, .014), (R0+.010, .010), (R0+.014, 0), (R0+.010, -.010), (R0, -.014), (R0-.010, -.010), (R0-.014, 0)], wm, seg=40, parent=W); cyl('boss', (0, 0, -.005), .038, .03, M['black'], seg=20, bevel=.006, parent=W); cyl('horn', (0, 0, .012), .022, .008, M[S.get('horn', 'gold')], seg=16, parent=W)
    for i in range(3): a = i*2*math.pi/3-math.pi/2; tube('swk', [(math.cos(a)*.03, math.sin(a)*.03, -.004), (math.cos(a)*(R0-.01), math.sin(a)*(R0-.01), 0)], .010, M['alu'], seg=6, parent=W)
    tube('col', [(sw0, y1-.28, zdash-.02), (sw0, y1-.02, zdash-.08)], .025, M['black'], seg=8)
    if console:
        box('tun', (0, (sy+y1)/2-.06, floor+.10), (.20, (y1-sy)+.40, .20), M['leather2'], bevel=.05, seg=4); box('cons', (0, (sy+y1)/2+.05, floor+.205), (.13, .34, .02), M['alu'], bevel=.006); tube('lev', [(0, sy+.34, floor+.20), (.01, sy+.32, floor+.36)], .009, M['chrome'], seg=6); sphere('knob', (.01, sy+.318, floor+.375), .026, wm if wood else M['black'], seg=14, rings=8); lathe('gait', [(.055, 0), (.04, .03), (.014, .07)], M['leather'], seg=14, c=(0, sy+.34, floor+.21)); tube('hb', [(.075, sy+.02, floor+.20), (.075, sy+.18, floor+.25)], .012, M['black'], seg=6)
    if seats:
        for sg in (-1, 1): chair(M, sg*sx, sy, sz, sw, sh, rec=rec, hr=hr)
def handle(M, B, y, z, kind='flush', m='black', l=.13):
    for sg in (1, -1):
        p, n = B.hit('S', y, z, sg)
        if kind == 'flush': patch(B, 'S', rrect(y, z, l*1.25, .050, .018), M['black'], lift=.002, sg=sg, step=.02); box('hd', (p.x+sg*.010, y, z+.006), (.018, l, .020), M[m], bevel=.007)
        else: tube('hd', [(p.x, y-l/2, z), (p.x+sg*.028, y-l/2+.02, z+.004), (p.x+sg*.028, y+l/2-.02, z+.004), (p.x, y+l/2, z)], .009, M['chrome'], seg=6); cyl('lock', (p.x+sg*.004, y-l/2-.03, z), .011, .010, M['chrome'], axis='X', seg=12)
def door(M, B, y0, y1, zlo, ztop, r=.06, hy=None, hz=None, kind='flush', hm='black', slant=0, handle_=True):
    """the door's gap down the flank and its handle"""
    P = [(y0, ztop), (y0-slant*.4, zlo+r*2.2), (y0+r*.7, zlo+.01), (y1-r*1.4, zlo), (y1-r*.15, zlo+r*1.6), (y1+slant, ztop)]; seam(B, 'S', smoothpts(P, 6), M=M)
    if handle_: handle(M, B, hy if hy is not None else y0+.16, hz if hz is not None else ztop-.12, kind, hm)
def cap(M, B, x, y, r=.05, kind='T', m='chrome', sg=1):
    """a filler cap on the skin"""
    p, n = B.hit(kind, x, y, sg); q = n.to_track_quat('Z', 'Y'); e = empty('cap', p); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = q; lathe('fc', [(r*1.25, -.01), (r*1.25, .006), (r*1.05, .012), (r, .012), (r*.96, .026), (r*.5, .034), (0, .035)], M[m], seg=28, parent=e)
    for i in range(6): a = i*math.pi/3; cyl('scr', (math.cos(a)*r*1.14, math.sin(a)*r*1.14, .010), .006, .006, M['black'], seg=6, parent=e)
def badge(M, B, k, a, b, s, size=.05, m='badge', sg=1, lift=.006):
    """letters standing on the skin"""
    p, n = B.hit(k, a, b, sg); q = {'B': (math.pi/2, 0, 0), 'F': (math.pi/2, 0, math.pi), 'S': (math.pi/2, 0, sg*math.pi/2)}.get(k, (0, 0, 0)); o = text('badge', s, p+n*lift, size, M[m], rot=q, extrude=.004); return o
def louvres(M, B, x, y0, y1, n, w, m='black', tilt=-.45, both=True, h=.045, frame_=True, lift=.004):
    if frame_:
        for sg in ((1, -1) if both and x else (1,)): patch(B, 'T', rrect(x*sg, (y0+y1)/2, w*1.06, abs(y1-y0)+h*1.4, .03), M['hole'], lift=.003)
    for i in range(n):
        y = y0+(y1-y0)*(i+.5)/n
        for sg in ((1, -1) if both and x else (1,)): z = B.z(x*sg, y); z2 = B.z(x*sg, y+.03); s = math.atan2(z2-z, .03); box('lv', (x*sg, y, z+lift+.012), (w, h, .012), M[m], bevel=.004, rot=(s+tilt, 0, 0))
def shade(o): return o
