"""Shared Blender helpers: every picture in the game is modelled, lit and rendered here, then cut down to hard pixels."""
import bpy, bmesh, math, os, sys, random, time
import numpy as np
from mathutils import Vector, Matrix, Euler
D2R = math.pi/180
OUT = '/home/claude/kr/art/out'
FOC = 394.7            # the game's focal length at 360 rows
sc = None

def reset(samples=24, world='day'):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 3; sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.threads_mode = 'AUTO'; sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
    MATS.clear(); FONT.clear()
    return sc

def link(o, coll=None):
    (coll or sc.collection).objects.link(o); return o

# ---------------------------------------------------------------- light
def daylight(az=-38, el=52, sun=3.6, sky=1.0, warm=(1.0, .95, .86), skytop=(.24, .46, .86), skyhor=(.78, .88, .96), ground=(.30, .30, .31)):
    """A sun over the viewer's left shoulder (az from the view axis, - = left) and a sky that reflects well in paint."""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs[0]); nt.links.new(mr.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*ground, 1); e[1].position = 1.0; e[1].color = (*skytop, 1)
    for p, c in ((0.485, (ground[0]*.8, ground[1]*.8, ground[2]*.8)), (0.505, skyhor), (0.62, tuple(.5*a+.5*b for a, b in zip(skytop, skyhor)))):
        q = e.new(p); q.color = (*c, 1)
    bg.inputs[1].default_value = sky
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = sun; L.angle = 1.2*D2R; L.color = warm
    o = link(bpy.data.objects.new('sun', L)); a, b = az*D2R, el*D2R
    d = Vector((math.sin(a)*math.cos(b), -math.cos(a)*math.cos(b), math.sin(b)))   # from the camera side (-Y)
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return o

# ---------------------------------------------------------------- materials.  Each has a beauty shader and an id colour
MATS = {}
def _lin(c):
    if isinstance(c, int): c = ((c >> 16 & 255)/255, (c >> 8 & 255)/255, (c & 255)/255)
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c)
def mat(name, col=0x808080, rough=.6, metal=0.0, coat=0.0, spec=.5, emit=None, estr=1.0, idc=(0, 0, 0), alpha=1.0, noise=None, bump=None, trans=0.0, vcol=None, brick=None, stripes=None, sub=0.0):
    """idc: the mask written for this material, (R paint, G flags, B light)."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); MATS[name] = m
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.name = 'OUT'; b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.name = 'B'
    c = _lin(col); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    b.inputs['Specular IOR Level'].default_value = spec
    if sub: b.inputs['Subsurface Weight'].default_value = sub
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if emit is not None: b.inputs['Emission Color'].default_value = (*_lin(emit), 1); b.inputs['Emission Strength'].default_value = estr
    N = nt.nodes.new; Lk = nt.links.new
    colsock = None
    if vcol: a = N('ShaderNodeVertexColor'); a.layer_name = vcol; colsock = a.outputs['Color']
    if brick:   # (colour2, mortar, scale xyz, brick w, h)
        tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = brick.get('rot', (math.pi/2, 0, 0)); t = N('ShaderNodeTexBrick')
        Lk(tc.outputs['Object'], mp.inputs[0]); Lk(mp.outputs[0], t.inputs['Vector']); t.inputs['Color1'].default_value = (*c, 1); t.inputs['Color2'].default_value = (*_lin(brick.get('c2', col)), 1); t.inputs['Mortar'].default_value = (*_lin(brick.get('m', 0x606060)), 1)
        t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = brick.get('w', .2); t.inputs['Row Height'].default_value = brick.get('h', .06); t.inputs['Mortar Size'].default_value = brick.get('ms', .006); t.inputs['Bias'].default_value = brick.get('bias', 0)
        colsock = t.outputs['Color']
    if stripes:  # corrugated sheet: {'axis':0,'per':.12,'d':.35}
        tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'], s.inputs[0]); mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 2*math.pi/stripes['per']; Lk(s.outputs[stripes['axis']], mm.inputs[0])
        si = N('ShaderNodeMath'); si.operation = 'SINE'; Lk(mm.outputs[0], si.inputs[0]); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = stripes.get('d', .5); bp.inputs['Distance'].default_value = stripes['per']*.25; Lk(si.outputs[0], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    if noise:   # (amount, scale) or dict: mottles the colour
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise[1]; nz.inputs['Detail'].default_value = 5; tc = N('ShaderNodeTexCoord'); Lk(tc.outputs['Object'], nz.inputs['Vector'])
        mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1-noise[0]; mr.inputs[4].default_value = 1+noise[0]; Lk(nz.outputs[0], mr.inputs[0])
        mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = c
        if colsock: Lk(colsock, mx.inputs[0])
        Lk(mr.outputs[0], mx.inputs['Scale']); colsock = mx.outputs[0]
    if colsock: Lk(colsock, b.inputs['Base Color'])
    if bump and not stripes:
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bump[1]; nz.inputs['Detail'].default_value = 6; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[0]; bp.inputs['Distance'].default_value = bump[2] if len(bump) > 2 else .02
        tc = N('ShaderNodeTexCoord'); Lk(tc.outputs['Object'], nz.inputs['Vector']); Lk(nz.outputs[0], bp.inputs['Height']); Lk(bp.outputs[0], b.inputs['Normal'])
    sh = b.outputs[0]
    if alpha < 1:
        tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); mix.inputs[0].default_value = alpha; Lk(tr.outputs[0], mix.inputs[1]); Lk(b.outputs[0], mix.inputs[2]); sh = mix.outputs[0]
    Lk(sh, out.inputs[0]); m['beauty'] = sh.node.name
    e = N('ShaderNodeEmission'); e.name = 'ID'; e.inputs[0].default_value = (*idc, 1); e.inputs[1].default_value = 1
    m['alpha'] = alpha
    return m
def use_id(on, front=None):
    """switch every material between its beauty shader and its flat id; front = view depth in front of which G gains .5"""
    for m in bpy.data.materials:
        if not m.use_nodes or 'beauty' not in m: continue
        nt = m.node_tree; out = nt.nodes['OUT']
        for l in list(out.inputs[0].links): nt.links.remove(l)
        if on:
            e = nt.nodes['ID']
            if front is not None and 'FD' not in nt.nodes:
                base = tuple(e.inputs[0].default_value)[:3]
                cd = nt.nodes.new('ShaderNodeCameraData'); lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.name = 'FD'; nt.links.new(cd.outputs['View Z Depth'], lt.inputs[0])
                mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = .5; mu.inputs[2].default_value = base[1]; nt.links.new(lt.outputs[0], mu.inputs[0])
                cb = nt.nodes.new('ShaderNodeCombineXYZ'); cb.inputs[0].default_value = base[0]; cb.inputs[2].default_value = base[2]; nt.links.new(mu.outputs[0], cb.inputs[1]); nt.links.new(cb.outputs[0], e.inputs[0])
            if front is not None: nt.nodes['FD'].inputs[1].default_value = front
            if m['alpha'] < 1:
                if 'IDT' not in nt.nodes: t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.name = 'IDT'
                nt.links.new(nt.nodes['IDT'].outputs[0], out.inputs[0])
            else: nt.links.new(e.outputs[0], out.inputs[0])
        else:
            nt.links.new(nt.nodes[m['beauty']].outputs[0], out.inputs[0])

# ---------------------------------------------------------------- mesh helpers
def mesh_obj(name, verts, faces, m=None, smooth=False, coll=None, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); link(o, coll)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if parent: o.parent = parent
    return o
def mod(o, t, **k):
    m = o.modifiers.new(t, t)
    for a, v in k.items(): setattr(m, a, v)
    return m
def box(name, c, s, m, bevel=0.0, seg=2, rot=None, parent=None, smooth=True):
    x, y, z = [q/2 for q in s]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, v, f, m, parent=parent); o.location = c
    if rot: o.rotation_euler = rot
    if bevel: mod(o, 'BEVEL', width=bevel, segments=seg); 
    if bevel and smooth: o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); mod(o, 'WEIGHTED_NORMAL')
    return o
def cyl(name, c, r, h, m, axis='Z', seg=24, r2=None, bevel=0, parent=None, smooth=True, cap=True):
    r2 = r if r2 is None else r2; v = []; f = []
    for i in range(seg): a = 2*math.pi*i/seg; v += [(math.cos(a)*r, math.sin(a)*r, -h/2), (math.cos(a)*r2, math.sin(a)*r2, h/2)]
    for i in range(seg): j = (i+1) % seg; f.append((2*i, 2*j, 2*j+1, 2*i+1))
    n = len(f)
    if cap: f.append(tuple(2*i for i in reversed(range(seg)))); f.append(tuple(2*i+1 for i in range(seg)))
    o = mesh_obj(name, v, f, m, parent=parent); o.location = c
    if smooth: o.data.polygons.foreach_set('use_smooth', [True]*n+[False]*(len(f)-n))
    if axis == 'X': o.rotation_euler = (0, math.pi/2, 0)
    elif axis == 'Y': o.rotation_euler = (math.pi/2, 0, 0)
    if bevel: mod(o, 'BEVEL', width=bevel, segments=2, limit_method='ANGLE')
    return o
def sphere(name, c, r, m, seg=20, rings=12, parent=None):
    if not hasattr(r, '__len__'): r = (r, r, r)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = bpy.data.objects.new(name, me); link(o); o.location = c; o.scale = r; me.materials.append(m)
    if parent: o.parent = parent
    return o
def tube(name, pts, r, m, seg=8, closed=False, parent=None, taper=None):
    """a round bar along points"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, seg//4); cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = 1 if taper is None else taper[i]
    s.use_cyclic_u = closed; o = bpy.data.objects.new(name, cu); link(o); cu.materials.append(m); s.use_smooth = True
    if parent: o.parent = parent
    return o
def lathe(name, prof, m, seg=32, axis='Z', c=(0, 0, 0), parent=None, smooth=True, arc=None):
    """prof: [(radius, height)] turned round the axis"""
    v = []; f = []; n = len(prof)
    for i in range(seg):
        a = 2*math.pi*i/seg
        for r, h in prof: v.append((math.cos(a)*r, math.sin(a)*r, h))
    for i in range(seg):
        j = (i+1) % seg
        for k in range(n-1): f.append((i*n+k, j*n+k, j*n+k+1, i*n+k+1))
    o = mesh_obj(name, v, f, m, smooth=smooth, parent=parent); o.location = c
    if axis == 'X': o.rotation_euler = (0, math.pi/2, 0)
    elif axis == 'Y': o.rotation_euler = (math.pi/2, 0, 0)
    return o
FONT = {}
TXK = 2.85     # Blender sizes a face by its line height: this makes 'size' the height of a Chinese character
def text(name, s, c, size, m, font=None, rot=(math.pi/2, 0, 0), align='CENTER', extrude=0.01, parent=None, vertical=False, valign='CENTER', sx=1.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = '\n'.join(s) if vertical else s; cu.size = size*TXK; cu.extrude = extrude; cu.align_x = align; cu.align_y = valign
    f = font or '/home/claude/kr/art/fonts/tc_black.ttf'
    if f not in FONT: FONT[f] = bpy.data.fonts.load(f)
    cu.font = FONT[f]
    if vertical: cu.space_line = .92
    o = bpy.data.objects.new(name, cu); link(o); o.location = c; o.rotation_euler = rot; o.scale = (sx, 1, 1); cu.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name='e', loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o); o.location = loc; return o

# ---------------------------------------------------------------- cameras
def cam_persp(loc, W, H, foc, cx, cy, look=None):
    """a level camera at loc looking along +Y; the picture is W x H px, the principal point at (cx, cy) from its top left"""
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); link(o); o.location = loc; o.rotation_euler = (math.pi/2, 0, 0); sc.camera = o
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = foc*36/W; M = W   # shift is in units of the fitted side
    c.shift_x = (W/2-cx)/M; c.shift_y = (cy-H/2)/M; c.clip_start = .05; c.clip_end = 5000
    return o
def cam_ortho(target, W, H, ppm, el=4, az=0, dist=200):
    """an orthographic side-on camera, W x H px at ppm px per metre; target lands at the bottom centre of the picture"""
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); link(o); sc.camera = o; c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = W/ppm; c.clip_end = 5000
    e, a = el*D2R, az*D2R; d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); up = o.rotation_euler.to_matrix() @ Vector((0, 1, 0))
    o.location = Vector(target)+d*dist+up*(H/2/ppm)
    return o
def render(path, W, H, ss=3, samples=None):
    sc.render.resolution_x = int(W*ss); sc.render.resolution_y = int(H*ss); sc.render.resolution_percentage = 100; sc.render.filepath = path
    if samples: sc.cycles.samples = samples
    bpy.ops.render.render(write_still=True)
def render_id(path, W, H, front=None, ss=1):
    s, d, f = sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.pixel_filter_type
    use_id(True, front); sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.pixel_filter_type = 'BOX'; fw = sc.cycles.filter_width; sc.cycles.filter_width = .01
    vt = sc.view_settings.view_transform; sc.view_settings.view_transform = 'Raw'
    render(path, W, H, ss)
    sc.view_settings.view_transform = vt; use_id(False); sc.cycles.samples = s; sc.cycles.use_denoising = d; sc.cycles.pixel_filter_type = f; sc.cycles.filter_width = fw
def clear_objs(keep=()):
    for o in list(bpy.data.objects):
        if o.name not in keep: bpy.data.objects.remove(o, do_unlink=True)

def bake(root=None, exclude=('LIGHT', 'CAMERA', 'EMPTY')):
    """apply every modifier and join everything into one mesh, so a turn of the car costs only the drawing"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []; idx = {}
    for o in list(bpy.data.objects):
        if o.type in exclude or o.hide_render: continue
        oe = o.evaluated_get(dg)
        try: me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=dg)
        except RuntimeError: continue
        if not me: continue
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        remap = []
        for m in (me.materials if len(me.materials) else [None]):
            if m not in idx: idx[m] = len(mats); mats.append(m)
            remap.append(idx[m])
        a = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', a); a = np.array(remap)[np.clip(a, 0, len(remap)-1)]; me.polygons.foreach_set('material_index', a.tolist())
        while len(me.materials) < max(a.max()+1 if len(a) else 1, 1): me.materials.append(None)
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in list(bpy.data.objects):
        if o.type not in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new('baked'); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new('baked', me); link(ob); return ob
