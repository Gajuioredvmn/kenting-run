"""The pages the car painter needs (what faces where, what is what, how far, its colour, where sun and sky fall), at SS times the game's size."""
import bpy, os, numpy as np, artlib
from inkpass import rewire
def grab(sc, W, H, spp, win=None):
    """one render; win = (x0, y0, x1, y1) in dots from the top left: only that is drawn, kept and read"""
    f = f'/tmp/ink_{os.getpid()}.exr'; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = W, H, 100, f; ims = r.image_settings; keep = ims.file_format, ims.color_depth; ims.file_format = 'OPEN_EXR'; ims.color_depth = '16'; ims.exr_codec = 'NONE'; sc.cycles.samples = spp
    x0, y0, x1, y1 = win or (0, 0, W, H); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0+.01)/W, (x1+.01)/W, (H-y1+.01)/H, (H-y0+.01)/H
    bpy.ops.render.render(write_still=True); ims.file_format, ims.color_depth = keep; ims.color_mode = 'RGBA'; im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; assert (w, h) == (x1-x0, y1-y0), (w, h, win); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); r.use_border = r.use_crop_to_border = False; return a.reshape(h, w, 4)[::-1]
SS = int(os.environ.get('INKSS', '6'))
def pages(sc, W, H, bb=None, light=6):
    """bb: the part of the picture that matters, as fractions x0, x1, y0, y1 (y up).  -> dict cropped to it"""
    W, H = int(W*SS), int(H*SS); c = sc.cycles; r = sc.render; keep = (c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, sc.view_settings.view_transform, sc.world, c.max_bounces, c.use_adaptive_sampling)
    win = (int(bb[0]*W), int((1-bb[3])*H), min(W, int(np.ceil(bb[1]*W))), min(H, int(np.ceil((1-bb[2])*H)))) if bb else (0, 0, W, H)
    c.use_denoising = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_adaptive_sampling = False; sc.view_settings.view_transform = 'Raw'
    rewire('n'); n = grab(sc, W, H, 1, win); rewire('id'); i = grab(sc, W, H, 1, win); c.filter_width = 1.0; rewire('alb'); a = grab(sc, W, H, 2, win)
    rewire('sun'); w = bpy.data.worlds.new('pk'); w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); bg.inputs[0].default_value = (0, 0, 1, 1); bg.inputs[1].default_value = 1; sc.world = w
    lights = [o.data for o in bpy.data.objects if o.type == 'LIGHT']; lk = [(l, tuple(l.color), l.energy) for l in lights]
    for l in lights: l.color = (1, 0, 0); l.energy = 3.14159
    c.max_bounces = 0; s = grab(sc, W, H, light, win)
    for l, col, e in lk: l.color = col; l.energy = e
    sc.world = keep[5]; bpy.data.worlds.remove(w); rewire('back'); c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, sc.view_settings.view_transform = keep[:5]; c.max_bounces, c.use_adaptive_sampling = keep[6:]
    q8 = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8); al = a[..., 3:]; rgb = np.where(al > 1e-3, a[..., :3]/np.maximum(al, 1e-3), 0); srgb = np.where(rgb <= .0031308, rgb*12.92, 1.055*np.maximum(rgb, 1e-6)**(1/2.4)-.055)
    m = i[..., 3] > .5; full = m | (al[..., 0] > .1); ys, xs = np.where(full)
    if len(ys) == 0: ys, xs = np.array([0, 1]), np.array([0, 1])
    p = 10; h_, w_ = full.shape; y0, y1, x0, x1 = max(0, ys.min()-p), min(h_, ys.max()+p+1), max(0, xs.min()-p), min(w_, xs.max()+p+1); S = (slice(y0, y1), slice(x0, x1))
    ids = np.where(m, (np.round(i[..., 1]*256).astype(np.int32) << 16)+np.round(np.clip(i[..., 0], 0, 1)*65535).astype(np.int32), 0)
    return dict(n=n[S][..., :3].astype(np.float16), id=ids[S], z=np.where(m, i[..., 2], 0).astype(np.float32)[S], alb=q8(srgb)[S], a=q8(al[..., 0])[S], sun=q8(s[..., 0])[S], sky=q8(s[..., 2])[S], org=np.array([x0+win[0], y0+win[1]]), size=np.array([W, H]), ss=SS, names=np.array(['']+[q.name for q in bpy.data.materials]))
