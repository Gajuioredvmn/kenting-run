"""Sprites that stand beside the road: each is modelled at its real size, lit by the same sun and photographed square on."""
from artlib import *
import json
SP = {}
def sprite(name, ppm=26, el=5, az=0, n=1, **o):
    """n variants: the function gets the variant's number.  o: wh override, ax, tags for the game (sway, collide ...)"""
    def d(f):
        for i in range(n): SP[name+(f'#{i}' if n > 1 else '')] = (f, i if n > 1 else 0, ppm, el, az, o)
        return f
    return d
def bounds(root, el, az, ppm):
    me = root.data; n = len(me.vertices); a = np.empty(n*3, np.float32); me.vertices.foreach_get('co', a); v = a.reshape(-1, 3)
    e, z = el*D2R, az*D2R; d = np.array([math.sin(z)*math.cos(e), -math.cos(z)*math.cos(e), math.sin(e)]); r = np.array([math.cos(z), math.sin(z), 0]); u = np.cross(d, r)*1.0
    if u[2] < 0: u = -u
    X, Y = v@r, v@u; return X.min()*ppm, X.max()*ppm, Y.min()*ppm, Y.max()*ppm, d, r, u
def shoot(name, d, samples=12):
    f, i, ppm, el, az, o = SP[name]; reset(samples=samples); L = o.get('light', {}); daylight(**L); random.seed(name); np.random.seed(abs(hash_(name)) % 2**31); f(i); root = bake()
    x0, x1, y0, y1, dd, r, u = bounds(root, el, az, ppm); m = 2; x0, x1, y1 = math.floor(x0)-m, math.ceil(x1)+m, math.ceil(y1)+m; y0 = math.floor(y0)-1 if o.get('below') else min(0, math.floor(y0)) if el < 1 else math.floor(y0)-1
    if o.get('crop'): cx0, cx1, cy0, cy1 = [q*ppm for q in o['crop']]; x0, x1, y0, y1 = max(x0, cx0), min(x1, cx1), max(y0, cy0), min(y1, cy1); x0, x1, y0, y1 = map(int, (x0, x1, y0, y1))
    if o.get('sink'): y0 = max(y0, -max(1, int(.12*ppm)))      # rocks standing in water: cut at the waterline
    W, H = int(x1-x0), int(y1-y0); c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); link(co); import artlib; artlib.sc.camera = co; c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = W/ppm; c.clip_end = 9000
    D = Vector([float(q) for q in dd]); co.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); co.location = Vector([float(q) for q in (r*(x0+x1)/2/ppm+u*(y0+y1)/2/ppm+dd*3000)])
    render(f'{d}/{fn(name)}.png', W, H, ss=o.get('ss', 3)); render_id(f'{d}/{fn(name)}_id.png', W, H)
    o = {k: v for k, v in o.items() if k != 'ax'}; meta = dict(name=name, w=W, h=H, ppm=ppm, ax=-x0, ay=y1, el=el, **{k: v for k, v in o.items() if k not in ('light', 'crop', 'ss', 'below', 'sink')}); json.dump(meta, open(f'{d}/{fn(name)}.json', 'w')); print('DONE', name, W, H, flush=True)
def hash_(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c))*16777619) & 0xffffffff
    return h
def fn(n): return n.replace('#', '~').replace('/', '_')
def main(sub):
    d = f'{OUT}/{sub}' if '--test' not in sys.argv else os.environ.get('SPD', '/tmp/sp'); os.makedirs(d, exist_ok=True); a = [x for x in sys.argv[1:] if not x.startswith('--')]
    names = [n for n in SP if (not a and SP[n][0].__module__ == '__main__') or any(n == x or n.split('#')[0] == x for x in a)]
    if '--test' in sys.argv: names = [n for n in names if '#' not in n or n.endswith('#0') or '--all' in sys.argv]
    if '--new' in sys.argv: names = [n for n in names if not os.path.exists(f'{d}/{fn(n)}.json')]
    for n in names:
        try: shoot(n, d)
        except Exception as e: import traceback; print('FAIL', n, e); traceback.print_exc(limit=-3)
# ---------------------------------------------------------------- foliage in bulk
def leafmat(name, cols, trans=.35, rough=.55):
    """a leaf: colour from a vertex attribute, light coming through it"""
    if name in MATS: return MATS[name]
    m = mat(name, 0x408040, rough=rough, spec=.35); nt = m.node_tree; b = nt.nodes['B']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'lc'; nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); g = nt.nodes.new('ShaderNodeVectorMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = (1.3, 1.5, .6); nt.links.new(at.outputs['Color'], g.inputs[0]); nt.links.new(g.outputs[0], t.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); mx.name = 'MIXL'; out = nt.nodes['OUT']
    for l in list(out.inputs[0].links): nt.links.remove(l)
    nt.links.new(mx.outputs[0], out.inputs[0]); m['beauty'] = 'MIXL'; m['leafcols'] = 1; return m
def polys(name, V, F, C, m):
    """V (n,4,3) quads with a colour each C (n,3) in sRGB 0..1"""
    n = len(V); me = bpy.data.meshes.new(name); me.vertices.add(n*4); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(n*4); me.loops.foreach_set('vertex_index', np.arange(n*4)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n)*4)
    try: me.polygons.foreach_set('loop_total', np.full(n, 4))
    except Exception: pass
    at = me.attributes.new('lc', 'FLOAT_COLOR', 'POINT'); lin = np.where(C <= .04045, C/12.92, ((C+.055)/1.055)**2.4); q = np.repeat(np.concatenate([lin, np.ones((n, 1))], 1), 4, 0); at.data.foreach_set('color', q.astype(np.float32).ravel())
    me.update(); me.validate(); o = bpy.data.objects.new(name, me); link(o); me.materials.append(m); return o
def hexs(cols): return np.array([[(c >> 16 & 255)/255, (c >> 8 & 255)/255, (c & 255)/255] for c in cols])
def leaves(P, N, size, cols, m, aspect=.5, jitter=.6, droop=0, bias=None, fold=.0):
    """P points, N outward normals: a leaf at each, facing roughly outward; cols dark..light picked by height and chance"""
    n = len(P); rs = np.random; Nn = N/np.maximum(1e-6, np.linalg.norm(N, axis=1, keepdims=True)); Nn = Nn+rs.normal(0, jitter, (n, 3)); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
    t = rs.normal(0, 1, (n, 3)); t[:, 2] -= droop; t -= (t*Nn).sum(1, keepdims=True)*Nn; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(Nn, t); s = size*rs.uniform(.7, 1.3, (n, 1)); w = s*aspect
    V = np.stack([P-t*s*.5, P+b*w*.5, P+t*s*.5, P-b*w*.5], 1); C = hexs(cols); k = len(cols)
    g = rs.random(n) if bias is None else np.clip(bias+rs.normal(0, .22, n), 0, .999); i = (g*k).astype(int); return polys('leaves', V, None, np.clip(C[i]*rs.uniform(.88, 1.12, (n, 1)), 0, 1), m)
def blobpts(c, r, n, up=0.0):
    """points on (and a little inside) an ellipsoid, more toward the top"""
    d = np.random.normal(0, 1, (n, 3)); d[:, 2] += up; d /= np.linalg.norm(d, axis=1, keepdims=True); q = np.random.uniform(.72, 1.04, (n, 1)); return np.array(c)+d*np.array(r)*q, d/np.array(r)
def crown(blobs, dens, size, cols, m, aspect=.55, droop=0, up=.25, jitter=.55, inner=0x16301a):
    """a heap of leafy blobs with something dark inside, so no sky shows through the middle"""
    Ps, Ns, Bs = [], [], []; zlo = min(b[0][2]-b[1][2] for b in blobs); zhi = max(b[0][2]+b[1][2] for b in blobs); ic = mat(f'inner{inner:06x}', inner, rough=1)
    for c, r in blobs:
        n = int(dens*(r[0]*r[2]+r[1]*r[2]+r[0]*r[1])/3*4.2); P, N = blobpts(c, r, n, up); Ps.append(P); Ns.append(N); nz = N/np.linalg.norm(N, axis=1, keepdims=True); Bs.append(.12+.50*(nz[:, 2]*.5+.5)+.30*(P[:, 2]-zlo)/(zhi-zlo)); sphere('in', c, [q*.74 for q in r], ic, seg=14, rings=9)
    return leaves(np.concatenate(Ps), np.concatenate(Ns), size, cols, m, aspect, jitter, droop, np.concatenate(Bs))
def trunk(pts, r0, r1, m, seg=12): n = len(pts); return tube('trunk', pts, r0, m, seg=seg, taper=[1+(r1/r0-1)*i/(n-1) for i in range(n)])
def frond(base, ang, up, L, m, cols, n=30, ll=.62, droop=1.25, lw=.055, leafdroop=.55, curl=0., tone=.5, taper=(.35, .2)):
    """one palm leaf: the rib bends over and hangs; leaflets down each side"""
    V = []; C = hexs(cols); cc = []; pts = []; dirv = np.array([math.cos(ang), math.sin(ang), 0.]); p = np.array(base, float); a = up; seg = L/n
    side = np.array([-dirv[1], dirv[0], 0.])
    for i in range(n+1):
        t = i/n; pts.append(p.copy()); d = dirv*math.cos(a)+np.array([0, 0, 1])*math.sin(a); p = p+d*seg; a -= droop*seg*(.30+1.5*t)/L*1.45
        if i < 2: continue
        env = min(1, t/taper[0])*min(1, (1-t)/taper[1]+.25); l = ll*env; nrm = np.cross(side, d)
        for s in (-1, 1):
            for j in range(2):
                q = p-d*seg*j*.5; ld = side*s*(.80)+d*(.55+.35*t)-np.array([0, 0, 1])*leafdroop*(1+.4*random.random())+nrm*.12; ld /= np.linalg.norm(ld); w = np.cross(ld, nrm); w /= max(1e-6, np.linalg.norm(w)); e = q+ld*l*random.uniform(.85, 1.1); mid = q+ld*l*.5+np.array([0, 0, -.04*l])
                V.append([q-w*lw*.4, mid-w*lw*.6, e, mid+w*lw*.6]); k = min(len(cols)-1, max(0, int((tone+random.gauss(0, .16)+.15*(s*side[0] < 0))*len(cols)))); cc.append(C[k]*random.uniform(.9, 1.1))
    polys('frond', np.array(V), None, np.clip(np.array(cc), 0, 1), m); return pts
