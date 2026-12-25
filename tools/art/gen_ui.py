"""The name in big letters, and the workshop the cars stand in.  python gen_ui.py [logo garage]"""
from gen_marks import *
import cv2, pix
from PIL import Image
AS = '/home/claude/kr/assets'
def out(name, src, n=72, line=1, thr=.42, k=3, q=92, lossless=True):
    im = pix.down(pix.load(src), k); a = im[..., 3]; s = a > thr; rgb = pix.curve(pix.sharpen(im[..., :3], a, .5)); rgb = pix.quant(rgb, s, n); o = np.zeros(im.shape, np.float32); o[..., :3] = rgb*s[..., None]; o[..., 3] = s; Image.fromarray((np.clip(o, 0, 1)*255+.5).astype(np.uint8)).save(f'{AS}/{name}.webp', 'WEBP', lossless=lossless, quality=q, method=5); print(name, im.shape, os.path.getsize(f'{AS}/{name}.webp')//1024, 'KB', flush=True)
def logo():
    """衝向寶島 in thick slabs of colour rising to the right, a sun behind, a wave under it and a palm leaning in"""
    reset(samples=40); daylight(az=-34, el=50); W, H = 524, 276; import artlib; c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); link(co); artlib.sc.camera = co; c.type = "ORTHO"; c.ortho_scale = W/30; co.location = (-.55, -40, .30); co.rotation_euler = (math.pi/2, 0, 0); c.clip_end = 200
    red = mat('lr', 0xe8301e, rough=.22, coat=1); cream = mat('lc', 0xfff4d8, rough=.35, coat=.4); navy = mat('ln', 0x16225a, rough=.5); gold = mat('lg', 0xffc02a, rough=.25, coat=1, emit=0xffb020, estr=.15); font = '/home/claude/kr/art/fonts/tc_black.ttf'
    lathe('sun', [(0, .3), (3.35, .3), (3.45, .1), (3.45, 0)], mat('ls', 0xffa62a, rough=.4, emit=0xff8a1a, estr=.35), seg=64, axis='Y', c=(3.4, 4.0, .75)); [box('cut', (3.4, 3.5, -1.3+k*.62), (7.2, .2, .10+.09*(3-k)), navy) for k in range(3)]
    for i, ch in enumerate('衝向寶島'):
        x = -5.35+i*3.55; z = -.95+i*.42; sz = 3.5+(.22 if i in (0, 3) else 0); r = (math.pi/2, -.07, 0)
        for nm, m, off, y, ex in (('b', navy, .26, 1.4, .55), ('c', cream, .13, .55, .35), ('r', red, 0, -.05, .30)):
            t = text(nm, ch, (x, y, z), sz, m, rot=r, extrude=ex); t.data.offset = off/TXK*.9 if hasattr(t.data, 'offset') else 0; t.data.bevel_depth = .02 if nm == 'r' else .03
    n = 60; V = []
    for k in range(n+1): x = -7.6+15.2*k/n; z = -3.15+.030*(x+7.6)*1.0+.22*math.sin(k*.52); V += [(x, .2, z+.26), (x, -.6, z), (x, .2, z-.7)]
    mesh_obj('wv', V, [(3*k+j, 3*k+3+j, 3*k+4+j, 3*k+1+j) for k in range(n) for j in range(2)], mat('lw', 0x18a0c8, rough=.2, coat=1), smooth=True); tube('fo', [(V[3*k][0], .1, V[3*k][2]+.02) for k in range(n+1)], .10, P(0xffffff, .5), seg=6)
    t = text('en', 'FORMOSA RUN', (.35, -1.0, -2.98), 1.02, cream, rot=(math.pi/2, -.03, 0), extrude=.12); t2 = text('en2', 'FORMOSA RUN', (.35, -.7, -3.02), 1.02, navy, rot=(math.pi/2, -.03, 0), extrude=.2); t2.data.offset = .03
    C = [0x1c5a22, 0x2c7a2c, 0x46a03a, 0x74c850]; lm = leafmat('lf', C, .3); trunk([(-7.0, 1.8, -3.4), (-7.15, 1.8, -.8), (-6.7, 1.8, 1.6)], .20, .13, P(0x9a7048, .9)); [frond((-6.7, 1.8, 1.65), a, u, 2.5, lm, C, n=26, ll=.62, droop=1.7, lw=.09) for a, u in ((0, .5), (.5, .8), (3.14, .5), (2.6, .9), (3.7, .3), (5.6, .4), (1.3, 1.1), (4.7, .6))]
    render('/tmp/logo.png', W, H, ss=3); out('logo', '/tmp/logo.png', 64)
def garage():
    """a tin-roofed workshop: tools on a board, tyres in a stack, the shutter half up on a bright street"""
    reset(samples=40); W, H, X, Y = 860, 360, 300, 268; artmod = __import__('artlib'); cam_persp((0, -7.5, 1.35), W, H, 560., X, Y-1.35*560/7.5)
    w = bpy.data.worlds.new('w'); artmod.sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .50, .66, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    def area(loc, rot, size, e, col): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); link(o); o.location = loc; o.rotation_euler = rot
    area((-1.2, -1.0, 4.5), (0, 0, 0), 2.6, 340, (1, .93, .80)); area((3.4, .5, 4.4), (0, .2, 0), 1.6, 150, (1, .88, .70)); area((-7.2, 1.0, 2.0), (0, -math.pi/2, 0), 3, 300, (.86, .94, 1))
    tin = mat('gt', 0x6e8a94, rough=.5, metal=.2, stripes=dict(axis=0, per=.26, d=.72), noise=(.18, 1.2)); con = mat('gf', 0x8e8a84, rough=.55, noise=(.16, .9), bump=(.2, 8, .01)); wd = mat('gw', 0xa87a48, rough=.7, noise=(.2, 4))
    box('fl', (0, 2, -.05), (24, 22, .1), con); box('bk', (2, 4.6, 2.4), (22, .2, 5.0), tin); [box('bm', (x, 4.45, 2.4), (.22, .2, 5), P(0x44505a, .6)) for x in (-5.6, 0.4, 6.4, 9.6)]; box('sk', (2, 4.44, .5), (22, .08, 1.0), P(0x2c6a6a, .6, noise=(.1, 1)))
    [lathe('ol', [(0, .001), (r, .001)], mat('oil', 0x3a3836, rough=.2), seg=24, c=(x, y, 0)) for x, y, r in ((-3.1, .8, .34), (2.7, -1.2, .22), (4.4, 1.4, .4))]; [box('ln', (s*2.55, .6, .004), (.10, 5.6, .006), P(0xf2c21a, .6)) for s in (-1, 1)]; box('ln2', (0, 3.4, .004), (5.2, .10, .006), P(0xf2c21a, .6))
    # the shutter, half up, and the street in the sun behind it
    box('do', (-4.0, 4.42, 1.55), (3.0, .1, 3.1), mat('st', 0xbfe4f4, rough=1, emit=0xcfeaff, estr=1.6)); E_ = lambda n, c, e=1.0: mat('em'+n, c, rough=1, emit=c, estr=e); box('dsea', (-4.0, 4.37, .95), (3.0, .03, .55), E_('sea', 0x2ab8d8)); box('dsn', (-4.0, 4.36, .52), (3.0, .03, .40), E_('snd', 0xf4e0a8)); box('drd', (-4.0, 4.35, .17), (3.0, .03, .36), E_('rd', 0x8a8c94, .8)); box('drl', (-4.0, 4.34, .17), (3.0, .02, .04), E_('rl', 0xffffff)); [sphere('dcl', (-4.0+dx, 4.38, 2.35+dz), (rr, .02, rr*.7), E_('cl', 0xffffff, 1.2), seg=20, rings=12) for dx, dz, rr in ((-.3, 0, .42), (.15, .1, .5), (.6, -.05, .36))]
    for px, h in ((-4.9, 2.1), (-3.15, 1.75)):
        tube('dpt', [(px, 4.33, .4), (px+.05, 4.33, h*.6), (px+.18, 4.33, h)], .045, E_('tr', 0x8a6040, .7), seg=6)
        for a in range(9): t = a/8*math.pi*1.25-.4; mesh_obj('dpf', [(px+.18, 4.32, h), (px+.18+math.cos(t)*.38, 4.32, h+math.sin(t)*.30+.10), (px+.18+math.cos(t)*.72, 4.32, h+math.sin(t)*.42-.18), (px+.18+math.cos(t)*.36, 4.32, h+math.sin(t)*.26-.04)], [(0, 1, 2, 3)], E_('lf', 0x2f9a3a, .8))
    box('sr', (-4.0, 4.25, 3.35), (3.2, .4, .7), P(0x9aa4ac, .4, metal=.4)); [box('sl', (-4.0, 4.30, 3.0-k*.12), (3.0, .05, .10), P(0xb8c0c8, .4, metal=.4)) for k in range(6)]; [box('sf', (-4.0+s*1.56, 4.3, 1.6), (.14, .3, 3.2), P(0x5a666e, .5)) for s in (-1, 1)]
    # the bench and the board of tools
    box('bt', (3.0, 3.6, .92), (3.6, 1.1, .10), wd); [box('bl', (x, y, .45), (.1, .1, .9), P(0x3a444c, .6)) for x in (1.3, 4.7) for y in (3.15, 4.05)]; box('bs', (3.0, 3.6, .28), (3.4, .9, .06), wd); box('pb', (3.0, 4.42, 2.15), (3.4, .06, 1.5), P(0xe8dcc0, .8)); q = random.Random(4)
    for k in range(9):
        x = 1.55+k*.36; m = P((0xc8ccd2, 0xd8302a, 0xf2c21a, 0x2a68b8)[k % 4], .4, metal=.4 if k % 4 == 0 else 0); box('t', (x, 4.35, 2.3-.1*(k % 3)), (.07, .04, .7-.12*(k % 3)), m); lathe('th', [(.05, -.02), (.10, 0), (.05, .02)], P(0xc8ccd2, .3, metal=.7), seg=12, axis='Y', c=(x, 4.34, 2.66))
    box('tb', (2.0, 3.5, 1.14), (.8, .4, .34), P(0xd8302a, .35, coat=.6), bevel=.03); [cyl('cn', (3.1+k*.26, 3.6, 1.10), .10, .26, P((0xf2c21a, 0x2a9a5a, 0x3a8ad8, 0xe85a2a)[k], .3), seg=14) for k in range(4)]; box('rd', (4.5, 3.6, 1.12), (.5, .3, .3), P(0x3a3a40, .4)); 
    # tyres, a jack, an oil drum, a fan, a calendar, the shop's sign
    [lathe('ty', [(.20, -.11), (.33, -.11), (.36, 0), (.33, .11), (.20, .11)], P(0x1c1c20, .8), seg=28, c=(6.0+dx, 3.4+dy, .12+k*.23)) for dx, dy, n in ((0, 0, 5), (.78, .1, 3), (.35, -.68, 2)) for k in range(n)]; cyl('dr', (-1.6, 3.9, .45), .32, .9, P(0x2a68b0, .4), seg=28); [lathe('dl', [(.33, -.02), (.34, 0), (.33, .02)], P(0x1a4a88), seg=28, c=(-1.6, 3.9, z)) for z in (.3, .6)]; box('jk', (-2.5, 2.4, .12), (.9, .32, .18), P(0xe8482a, .4), bevel=.04); tube('jh', [(-2.9, 2.4, .2), (-3.4, 2.6, 1.0)], .03, P(0x2a2a30), seg=6)
    lathe('fn', [(.44, -.05), (.46, 0), (.44, .05)], P(0x3a8a8a, .4), seg=28, axis='Y', c=(.9, 4.1, 3.3)); [mesh_obj('fb', [(.9, 4.12, 3.3), (.9+math.cos(a)*.40, 4.16, 3.3+math.sin(a)*.40), (.9+math.cos(a+.8)*.36, 4.08, 3.3+math.sin(a+.8)*.36)], [(0, 1, 2)], P(0x8ac8c8, .3)) for a in (0, 2.1, 4.2)]
    box('cl', (-1.5, 4.42, 2.3), (.8, .03, 1.1), P(0xf6f2e8)); box('cl2', (-1.5, 4.39, 2.62), (.74, .03, .44), P(0xd8302a)); TX('廿五', (-1.5, 4.36, 2.02), .34, P(0xd8302a)); box('sg', (-.55+1.0, 4.42, 4.15), (5.0, .1, .9), P(0x1c2a6a, .5)); TX('寶島汽車修護', (-.55+1.0, 4.34, 4.15), .66, LIT(0xffe05a, 1.0, 1)); box('oo', (7.6, 4.40, 2.9), (1.7, .08, .7), P(0x14141a)); TX('營業中', (7.6, 4.33, 2.9), .46, LIT(0xff4a6a, 2.4, 1)); [tube('on', [(6.8, 4.33, 2.6), (8.4, 4.33, 2.6), (8.4, 4.33, 3.2), (6.8, 4.33, 3.2), (6.8, 4.33, 2.6)], .025, LIT(0x4af0ff, 2.6, 1), seg=5)]
    box('sc', (8.4, 3.2, .9), (1.3, .7, 1.8), P(0x9aa4ac, .5)); [box('sd', (8.4, 2.83, .35+k*.55), (1.2, .04, .48), P(0xb4bcc4, .4)) for k in range(3)]; [sphere('pl', (9.5+dx, 3.0, .7+dz), .3, mat('ppl', 0x3a8a34, rough=.7, noise=(.35, 14), bump=(1, 16, .06)), seg=12, rings=10) for dx, dz in ((0, 0), (.2, .3), (-.2, .28))]; cyl('pt', (9.5, 3.0, .2), .26, .4, P(0xb85a34, .7), seg=18)
    [ (tube('lc', [(x, .4, 5.2), (x, .4, 3.95)], .015, P(0x1a1a1e), seg=4), lathe('ls', [(.05, .28), (.32, 0), (.30, -.01)], P(0x2a7a6a, .4), seg=24, c=(x, .4, 3.70)), sphere('lb', (x, .4, 3.70), .10, LIT(0xfff0c0, 5, 1), seg=12, rings=8)) for x in (-1.2, 3.4)]
    render('/tmp/garage.png', W, H, ss=2); out('garage', '/tmp/garage.png', 96, k=2, q=90)
def dash():
    """from the driver's seat: the wheel, two dials, the radio, a charm swinging from the mirror, a cat on the dash"""
    reset(samples=36); daylight(az=-60, el=58, sun=2.6); W, H = 860, 360; cam_persp((0, -.2, -.07), W, H, FOC, 430, 149); import json as J_; A = {}
    def px(x, y, z): y += .2; z += .07; return [round(430+x/y*FOC, 1), round(149-z/y*FOC, 1)]
    lea = mat('dl', 0x4a2c20, rough=.55, coat=.2, noise=(.10, 8), bump=(.2, 40, .004)); blk = mat('db', 0x1c1a1e, rough=.55, noise=(.05, 10)); chrome = mat('dc', 0xd8dce2, rough=.12, metal=1); wd = mat('dw', 0x8a4a22, rough=.25, coat=1, noise=(.25, 3), stripes=dict(axis=2, per=.03, d=.86)); cx = .0
    # the shelf of the dash, its padded lip, the wooden face under it
    n = 40; V = []
    for k in range(n+1): x = -1.6+3.2*k/n; b = .05*math.exp(-((x-cx)/.24)**4); V += [(x, 1.25, -.27+b*.6), (x, .80, -.235+b), (x, .72, -.262+b), (x, .72, -.31)]
    mesh_obj('ds', V, [(4*k+j, 4*k+4+j, 4*k+5+j, 4*k+1+j) for k in range(n) for j in range(3)], blk, smooth=True); box('df', (0, .76, -.44), (3.2, .06, .28), wd); box('dk', (0, .70, -.62), (3.2, .10, .14), blk, bevel=.02); tube('dt', [(-1.6, .715, -.318), (1.6, .715, -.318)], .006, chrome, seg=6); tube('dt2', [(-1.6, .715, -.565), (1.6, .715, -.565)], .006, chrome, seg=6)
    # two dials before the driver
    for nm, x in (('spd', -.115), ('rpm', .115)):
        lathe('gr', [(.098, 0), (.106, .012), (.110, 0), (.108, -.03)], chrome, seg=48, axis='Y', c=(x, .715, -.415)); lathe('gf', [(0, .004), (.099, .004)], mat('gfa', 0x101014, rough=.7), seg=40, axis='Y', c=(x, .714, -.415))
        for k in range(11): a = math.radians(225-27*k); r0, r1 = .074, .092; tube('gt', [(x+math.cos(a)*r0, .706, -.415+math.sin(a)*r0), (x+math.cos(a)*r1, .706, -.415+math.sin(a)*r1)], .0022 if k % 2 else .0034, LIT(0xff4a2a if nm == 'rpm' and k > 7 else 0xf4f0e4, .5, .8), seg=4)
        TX({'spd': 'km/h', 'rpm': 'x1000'}[nm], (x, .705, -.455), .018, LIT(0xf4f0e4, .4, .8)); A[nm] = px(x, .706, -.415)+[round(.09/.906*FOC, 1)]
    for k, c in enumerate((0xff3020, 0xffb020, 0x30e070)): sphere('lp', (-.024+k*.024, .706, -.352), .006, P(shade(c, .4), .3), seg=10, rings=8); A[f'lamp{k}'] = px(-.024+k*.024, .70, -.352)
    # the wheel: thin rim, three spokes, a horn button
    wc = Vector((0, .56, -.425)); rot = Euler((math.radians(-68), 0, 0)); R = .185; e = empty('wh', tuple(wc)); e.rotation_euler = (math.radians(68), 0, 0)
    tube('rim', [(math.cos(a)*R, math.sin(a)*R, 0) for a in [q*math.pi/32 for q in range(64)]], .0135, mat('rim', 0x3a2418, rough=.35, coat=.5), closed=True, seg=12, parent=e); [tube('sp', [(math.cos(a)*.035, math.sin(a)*.035, -.012), (math.cos(a)*R*.97, math.sin(a)*R*.97, 0)], .010, chrome, seg=8, parent=e) for a in (math.radians(180), math.radians(0), math.radians(270))]; lathe('hb', [(.046, -.015), (.046, .006), (.030, .014), (0, .016)], blk, seg=28, parent=e)
    # the lock and the radio, knobs, vents
    lathe('ig', [(.024, 0), (.024, .01), (.016, .014), (0, .014)], chrome, seg=20, axis='Y', c=(.262, .715, -.468)); A['key'] = px(.262, .69, -.468); box('ra', (.50, .705, -.405), (.26, .05, .085), blk, bevel=.006); box('rs', (.50, .676, -.392), (.15, .01, .034), LIT(0xffa83a, .7, .8)); TX('98.3  港都', (.50, .668, -.392), .020, P(0x3a1a08)); [lathe('kn', [(.017, 0), (.015, .02), (0, .02)], chrome, seg=16, axis='Y', c=(x, .68, -.405)) for x in (.392, .608)]; box('cs', (.50, .676, -.428), (.13, .01, .018), P(0x08080a, .4)); [box('vn', (x, .708, -.405), (.13, .03, .075), blk, bevel=.01) for x in (-.42, .80, -.60)]; [box('vs', (x, .69, -.430+k*.012), (.118, .02, .004), P(0x4a4a52, .4)) for x in (-.42, .80, -.60) for k in range(5)]; box('gb', (.95, .72, -.44), (.42, .02, .17), wd, bevel=.01); lathe('gk', [(.012, 0), (.010, .012), (0, .012)], chrome, seg=12, axis='Y', c=(.95, .70, -.40))
    # windscreen frame, the mirror, the charm on its string, the lucky cat
    fr = mat('fr', 0x2a2c32, rough=.3, coat=.6); [tube('ap', [(s*1.02, 1.15, -.28), (s*.90, .95, .30)], .022, fr, seg=8) for s in (-1, 1)]; tube('tp', [(-.90, .95, .30), (.90, .95, .30)], .022, fr, seg=8); box('mr', (.42, .82, .205), (.24, .03, .066), fr, bevel=.015); box('mg', (.42, .802, .205), (.222, .006, .050), mat('mg', 0x9ac4e0, rough=.05, coat=1, emit=0x6a9ac0, estr=.25), bevel=.008); tube('ms', [(.42, .84, .24), (.42, .93, .30)], .008, fr, seg=6)
    tube('ps', [(.42, .80, .17), (.424, .80, .06)], .0022, P(0xd8242a), seg=4); box('pf', (.425, .80, .028), (.044, .010, .062), P(0xd8242a, .8), bevel=.004); TX('平安', (.425, .792, .030), .021, P(0xffd84a)); [tube('pt', [(.425+dx, .80, -.004), (.425+dx*2.2, .80, -.045)], .0016, P(0xf2c21a), seg=3) for dx in (-.008, -.003, .003, .008)]; tube('pb', [(.405, .80, .055), (.425, .80, .066), (.445, .80, .055)], .003, P(0xf2c21a), seg=5)
    w = P(0xfaf6ec, .35, coat=.5); X_ = .72; sphere('cb', (X_, .92, -.195), (.034, .028, .042), w); sphere('ch', (X_, .915, -.140), (.032, .027, .028), w); [mesh_obj('ce', [(X_+s*.028, .91, -.122), (X_+s*.010, .91, -.114), (X_+s*.024, .91, -.096)], [(0, 1, 2)], w) for s in (-1, 1)]; tube('ca', [(X_+.026, .90, -.180), (X_+.044, .89, -.150), (X_+.042, .885, -.118)], .009, w, seg=8); sphere('cg', (X_-.012, .893, -.200), (.016, .006, .020), P(0xf2c21a, .3, coat=1)); [tube('cy', [(X_+s*.018, .889, -.138), (X_+s*.012, .888, -.133), (X_+s*.006, .889, -.138)], .0018, P(0x1a1410), seg=4) for s in (-1, 1)]; tube('cc', [(X_-.026, .905, -.163), (X_, .888, -.168), (X_+.026, .905, -.163)], .004, P(0xd8242a), seg=5)
    render('/tmp/dash.png', W, H, ss=3); out('dash', '/tmp/dash.png', 80); J_.dump(A, open(f'{AS}/dash.json', 'w')); print(A)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['logo', 'garage']: globals()[n]()
