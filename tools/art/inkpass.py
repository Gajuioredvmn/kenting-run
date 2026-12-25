"""The pages an ink artist needs instead of a photograph: what faces where, what is what, how far, its own colour, and where the sun falls.
Switched on with INK=1: artlib.render() then writes <path>.npz (n, id, z, alb, sun, sky, em) at SS times the game's size."""
import bpy, os, numpy as np
SS = int(os.environ.get('INKSS', '4'))
def _nodes(m):
    nt = m.node_tree; N = nt.nodes
    if 'PK_E' in N: return nt
    e = N.new('ShaderNodeEmission'); e.name = 'PK_E'; g = N.new('ShaderNodeNewGeometry'); g.name = 'PK_G'; cd = N.new('ShaderNodeCameraData'); cd.name = 'PK_C'; cb = N.new('ShaderNodeCombineXYZ'); cb.name = 'PK_X'; df = N.new('ShaderNodeBsdfDiffuse'); df.name = 'PK_D'; df.inputs[0].default_value = (1, 1, 1, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.name = 'PK_T'; mx = N.new('ShaderNodeMixShader'); mx.name = 'PK_M'; return nt
def rewire(kind):
    for i, m in enumerate(bpy.data.materials):
        if not m.use_nodes or 'beauty' not in m: continue
        nt = _nodes(m); N = nt.nodes; L = nt.links; out = N['OUT']
        for l in list(out.inputs[0].links): L.remove(l)
        al = m.get('alpha', 1.0)
        if kind == 'back': L.new(N[m['beauty']].outputs[0], out.inputs[0]); continue
        E = N['PK_E']
        for l in list(E.inputs[0].links): L.remove(l)
        E.inputs[1].default_value = 1.0
        if kind == 'n': L.new(N['PK_G'].outputs['Normal'], E.inputs[0]); s = E
        elif kind == 'id':
            X = N['PK_X']; L.new(N['PK_G'].outputs['Random Per Island'], X.inputs[0]); X.inputs[1].default_value = (i+1)/256.0; L.new(N['PK_C'].outputs['View Z Depth'], X.inputs[2]); L.new(X.outputs[0], E.inputs[0]); s = E
        elif kind == 'alb':
            b = N['B']; k = b.inputs['Base Color']; es = b.inputs['Emission Strength'].default_value; ec = b.inputs['Emission Color']
            if es > 0 and not ec.is_linked and max(ec.default_value[:3]) > .02 : E.inputs[0].default_value = ec.default_value
            elif k.is_linked: L.new(k.links[0].from_socket, E.inputs[0])
            else: E.inputs[0].default_value = k.default_value
            s = E
        elif kind == 'sun':
            D = N['PK_D']; s = D; bn = N['B'].inputs['Normal']
            if bn.is_linked and not D.inputs['Normal'].is_linked: L.new(bn.links[0].from_socket, D.inputs['Normal'])
        if al < 1:
            if kind in ('n', 'id', 'sun'): L.new(N['PK_T'].outputs[0], out.inputs[0]); continue
            M = N['PK_M']; M.inputs[0].default_value = al; L.new(N['PK_T'].outputs[0], M.inputs[1]); L.new(s.outputs[0], M.inputs[2]); L.new(M.outputs[0], out.inputs[0])
        else: L.new(s.outputs[0], out.inputs[0])
def grab(sc, W, H, spp):
    f = f'/tmp/ink_{os.getpid()}.exr'; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = W, H, 100, f; ims = r.image_settings; keep = ims.file_format, ims.color_depth; ims.file_format = 'OPEN_EXR'; ims.color_depth = '16'; sc.cycles.samples = spp
    bpy.ops.render.render(write_still=True); ims.file_format, ims.color_depth = keep; ims.color_mode = 'RGBA'
    im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)[::-1]
def passes(sc, path, W, H, extra=None, light=10, albs=3):
    r = sc.render; r.use_border = bool(extra); r.use_crop_to_border = False
    if extra: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = extra
    return _passes(sc, path, W, H, light, albs)
def _passes(sc, path, W, H, light, albs):
    """one npz with everything"""
    W, H = int(W*SS), int(H*SS); c = sc.cycles; keep = (c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, sc.view_settings.view_transform, sc.world, c.max_bounces, c.use_adaptive_sampling)
    c.use_denoising = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_adaptive_sampling = False; sc.view_settings.view_transform = 'Raw'
    rewire('n'); n = grab(sc, W, H, 1); rewire('id'); i = grab(sc, W, H, 1); c.filter_width = 1.0; rewire('alb'); a = grab(sc, W, H, albs)
    # sun in red, sky in blue
    if light: rewire('sun')
    w = bpy.data.worlds.new('pk'); w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); bg.inputs[0].default_value = (0, 0, 1, 1); bg.inputs[1].default_value = 1; sc.world = w; lights = [o.data for o in bpy.data.objects if o.type == 'LIGHT']; lk = [(l, tuple(l.color), l.energy) for l in lights]
    for l in lights: l.color = (1, 0, 0); l.energy = 3.14159
    c.max_bounces = 0 if False else 1; s = grab(sc, W, H, light) if light else np.zeros((H, W, 4), np.float32)
    for l, col, e in lk: l.color = col; l.energy = e
    sc.world = keep[5]; bpy.data.worlds.remove(w); rewire('back'); c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, sc.view_settings.view_transform = keep[:5]; c.max_bounces, c.use_adaptive_sampling = keep[6:]
    q8 = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8); al = a[..., 3:]; rgb = np.where(al > 1e-3, a[..., :3]/np.maximum(al, 1e-3), 0); srgb = np.where(rgb <= .0031308, rgb*12.92, 1.055*np.maximum(rgb, 1e-6)**(1/2.4)-.055)
    m = i[..., 3] > .5; z = np.where(m, i[..., 2], 0).astype(np.float32); ids = np.where(m, (np.round(i[..., 1]*256).astype(np.int32) << 16)+np.round(np.clip(i[..., 0], 0, 1)*65535).astype(np.int32), 0)
    leaf = [i+1 for i, q in enumerate(bpy.data.materials) if q.get('leafcols') and not q.name.startswith('pl')]; lf = m & np.isin(np.round(i[..., 1]*256).astype(np.int32), leaf)
    np.savez_compressed(path, leaf=np.packbits(lf, axis=1), n=np.clip(n[..., :3]*127, -127, 127).astype(np.int8), id=ids, z=z, alb=q8(srgb), a=q8(al[..., 0]), sun=q8(s[..., 0]), sky=q8(s[..., 2]), ss=SS)
