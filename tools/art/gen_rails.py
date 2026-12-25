"""The low walls and barriers along the road, one repeating length each."""
from spr import *
from gen_street import P, LIT, stain
F = dict(el=0, flat=1, wall=1)
R = lambda nm, ppm=36, **k: sprite('r_'+nm, ppm, **{**F, **k})
def panel(W, H): return None
@R('balustrade')
def _(i):
    """2.4 x 1.0: white posts, two bars, an orange eye on each post"""
    w = P(0xf6f6f0, .5, noise=(.04, 3)); [box('p', (x, 0, .5), (.24, .24, 1.0), w, bevel=.02) for x in (-1.08,)]; box('c', (-1.08, 0, 1.0), (.32, .30, .08), w, bevel=.02); [box('b', (0, 0, z), (2.4, .12, .14), w, bevel=.02) for z in (.86, .48)]; sphere('e', (-1.08, -.13, .74), .055, LIT(0xff8a1a, .5, .6), seg=10, rings=8)
@R('railing')
def _(i): b = P(0x2a78c0, .4); w = P(0xf4f4f0, .5); [box('p', (x, 0, .55), (.08, .08, 1.1), w) for x in (-1.16,)]; [box('b', (0, 0, z), (2.4, .05, .06), b) for z in (1.05, .12)]; [box('v', (-1.0+k*.2, 0, .58), (.03, .03, .9), w) for k in range(11)]
@R('guard')
def _(i):
    """4 x 0.8: the W-beam"""
    g = P(0xd8dce0, .32, metal=.75, noise=(.08, 2)); [box('p', (x, .12, .35), (.14, .12, .72), P(0x8a9096, .6)) for x in (-1.8, .2)]; V = []; prof = [(.42, .0), (.46, -.05), (.52, -.05), (.57, .01), (.62, .01), (.67, -.05), (.73, -.05), (.77, 0)]
    [V.extend([(x, y, z) for z, y in prof]) for x in (-2, 2)]; n = len(prof); mesh_obj('w', V, [(k, k+n, k+n+1, k+1) for k in range(n-1)], g); [cyl('bt', (x, -.06, .60), .025, .03, P(0x6a7076), axis='Y', seg=8) for x in (-1.8, .2)]; mesh_obj('r', [(-1.0, -.07, .60), (-.86, -.07, .60), (-.93, -.07, .72)], [(0, 1, 2)], LIT(0xff8a1a, .6, .7)); box('sp', (0, .3, 0), (4, .02, .02), g)
@R('concrete')
def _(i): c = mat('cc', 0xb6b0a4, rough=.95, noise=(.14, 1.4), bump=(.3, 9, .02)); box('w', (0, 0, .4), (4, .3, .8), c); box('t', (0, -.03, .78), (4, .36, .06), P(0xd6d0c4, .9)); [box('j', (x, -.155, .4), (.03, .02, .8), P(0x6a665e)) for x in (-1.98,)]; [box('s', (-1.5+k*1.0, -.156, .62), (.5, .01, .16), P((0xf4c41e, 0x1a1a1e)[k % 2])) for k in range(0)]; [stain(x, .74, .10, .5, .3) for x in (-1.2, .1, 1.4)]
@R('parapet')
def _(i): c = mat('pc', 0xd0cabe, rough=.9, noise=(.10, 1.4)); box('w', (0, 0, .42), (4, .3, .84), c); [box('p', (x, 0, .95), (.10, .12, .24), P(0x9aa0a8, .5)) for x in (-1.8, 0)]; box('b', (0, -.02, 1.06), (4, .10, .08), P(0xb8bec4, .35, metal=.6)); [box('in', (-1+k*2, -.155, .44), (1.5, .02, .42), P(0xbab4a8, .9)) for k in range(2)]; [stain(x, .8, .10, .6, .3) for x in (-1.5, .5)]
@R('fence')
def _(i): m = P(0x9aa2a8, .5, metal=.5); [tube('p', [(x, 0, 0), (x, 0, 2.2)], .04, m, seg=6) for x in (-1.46,)]; tube('t', [(-1.5, 0, 2.14), (1.5, 0, 2.14)], .03, m, seg=6); [tube('d', [(-1.5+k*.2, 0, .05), (-1.5+k*.2+s*1.05, 0, 2.1)], .008, m, seg=3) for s in (-1, 1) for k in range(-6, 21) if True]
@R('hedge')
def _(i): g = [0x12381a, 0x1c5222, 0x2a6e2a, 0x3e8a34, 0x62a844, 0x8cc458]; crown([((x, 0, .5), (.42, .3, .48)) for x in (-1.0, -.6, -.2, .2, .6, 1.0)], 420, .10, g, leafmat('lf', g, .35))
@R('kerb', 40)
def _(i): [box('k', (x, 0, .11), (1.0, .2, .22), P(c, .7, noise=(.10, 4))) for x, c in ((-.5, 0xd8302a), (.5, 0xf2f0ea))]
@R('kerbg', 40)
def _(i): [box('k', (-.5+k*1.0, 0, .11), (.98, .2, .22), P(0xb8b2a6, .9, noise=(.10, 4))) for k in range(2)]
@R('stonewall')
def _(i):
    m = mat('swm', 0x6a6456, rough=1); box('b', (0, .15, .7), (3, .2, 1.4), m); q = random.Random(5); c = [0xb8ac98, 0xa89c88, 0xc4b8a4, 0x9c9080, 0xb0a490]; import gen_nature as gn
    for r in range(5):
        x = -1.62+(.16 if r % 2 else 0)
        while x < 1.6: w = q.uniform(.32, .55); gn.boulder((x+w/2, 0, .15+r*.28), (w*.54, .16, .155), int(x*100)+r*77, mat(f'sw{q.randrange(5)}', c[q.randrange(5)], rough=.95, noise=(.18, 5), bump=(.5, 14, .03))); x += w
    g = [0x1c5222, 0x3e8a34, 0x8cc458]; crown([((q.uniform(-1.3, 1.3), -.12, q.uniform(1.1, 1.4)), (.26, .1, .16)) for _ in range(3)], 260, .09, g, leafmat('lf3', g, .35))
@R('cutwall', 24)
def _(i):
    """the retaining wall of an underpass: 4 x 4.2 of ribbed concrete"""
    c = mat('cw', 0xbab2a4, rough=.95, noise=(.14, .7), bump=(.3, 8, .02)); box('w', (0, .1, 2.1), (4, .2, 4.2), c); [box('r', (-1.8+k*.4, -.02, 2.5), (.20, .10, 3.0), c, bevel=.02) for k in range(10)]; box('t', (0, -.04, 4.1), (4, .3, .24), P(0xd8d0c2, .9)); box('k', (0, -.05, .45), (4, .24, .9), P(0x9a9488, .9)); [box('y', (-1.5+k*1.0, -.18, .70), (.5, .02, .26), P((0xf4c41e, 0x1c1c22)[k % 2], .8)) for k in range(4)]; [stain(q, 4.0, .2, 3, .25) for q in (-1.3, .4, 1.6)]
@R('tunnelwall', 24)
def _(i): """tiled inside the tunnel, a light every span"""; box('w', (0, .1, 2.8), (4, .2, 5.6), mat('twt', 0xd8d4c4, rough=.3, coat=.4, brick=dict(c2=0xccc8b8, m=0x9a968a, w=.3, h=.3, ms=.012), noise=(.10, .6))); box('b', (0, -.02, .5), (4, .2, 1.0), P(0x4a6a7a, .6)); box('s', (0, -.03, 1.08), (4, .1, .12), P(0xf4c41e, .6)); box('l', (0, -.1, 4.4), (1.7, .12, .22), LIT(0xffd890, 2.0, 1)); tube('c', [(-2, -.06, 5.0), (2, -.06, 5.0)], .06, P(0x5a5e64), seg=6); box('sg', (1.4, -.06, 2.0), (.5, .04, .5), LIT(0x18a060, .6, 1)); text('e', '出口', (1.4, -.09, 2.0), .22, P(0xffffff), extrude=.002)
@R('tunnelroof', 16)
def _(i): """8 x 6 of ceiling, seen from below"""; box('w', (0, .1, 3), (8, .2, 6), mat('trf', 0x5a5852, rough=1, noise=(.2, .8))); [box('b', (0, -.05, z), (8, .3, .4), P(0x6a675f, .95)) for z in (.2, 3.0, 5.8)]; [box('l', (x, -.1, 3.0+0*k), (1.8, .14, .5), LIT(0xffd890, 2.2, 1)) for k, x in enumerate((-2.6, 2.6))]
@R('marble', 20, n=2)
def _(i):
    """the wall of the gorge: 8 x 14 of banded marble"""
    import mathutils; from mathutils import noise as mn; n, m = 90, 150; V = []; C = []; off = Vector((i*9.1, 3, 0)); W, H = 8, 14; hp = lambda t: t
    for a in range(n+1):
        for b in range(m+1):
            x, z = -W/2+W*a/n, H*b/m; px, py = math.cos(2*math.pi*a/n)*1.3, math.sin(2*math.pi*a/n)*1.3; p = Vector((px, py, z*.35)); d = .8*mn.noise(p+off)+.45*mn.noise(p*2.3+off)+.22*mn.noise(p*5+off); st = math.floor((z+1.2*mn.noise(p*.8+off))*1.1)*.10 % .55; V.append((x, -d*.9-st*.7, z))
    o = mesh_obj('m', V, [(a*(m+1)+b, (a+1)*(m+1)+b, (a+1)*(m+1)+b+1, a*(m+1)+b+1) for a in range(n) for b in range(m)], None); me = mat('mbl', 0xb8babc, rough=.55, noise=(.10, 3)); nt = me.node_tree; bs = nt.nodes['B']; w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = .45; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 4; w.bands_direction = 'Z'; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], w.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.16, .18, .20, 1); r.color_ramp.elements[1].color = (.80, .80, .78, 1); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].position = .7; nt.links.new(w.outputs[1], r.inputs[0]); [nt.links.remove(l) for l in list(bs.inputs['Base Color'].links)]; nt.links.new(r.outputs[0], bs.inputs['Base Color']); o.data.materials.append(me)
    g = [0x1c5222, 0x3e8a34, 0x8cc458]; q = random.Random(i); crown([((q.uniform(-3, 3), -1.0, q.uniform(2, 13)), (q.uniform(.4, .9), .4, q.uniform(.3, .6))) for _ in range(9)], 70, .22, g, leafmat('lf3', g, .35))
@R('seawall', 24)
def _(i): c = mat('sw', 0xb0aa9c, rough=.95, noise=(.2, .8)); box('w', (0, .1, .9), (4, .3, 1.8), c); [stain(x, 1.7, .3, 1.2, .3) for x in (-1.5, 0, 1.2)]; box('t', (0, -.02, 1.75), (4, .4, .12), P(0xccc6b8, .9))
@R('girder', 16)
def _(i): """the steel side of a bridge deck, 8 x 1.6"""; g = P(0x4a8a9a, .5, metal=.3); box('b', (0, .1, .8), (8, .2, 1.6), g); [box('f', (0, -.05, z), (8, .3, .14), g) for z in (.08, 1.52)]; [box('s', (-3.5+k, -.03, .8), (.10, .2, 1.4), g) for k in range(8)]
@R('deck', 12)
def _(i): """an overpass deck, 24 x 2.6"""; c = P(0xb4aea2, .9, noise=(.14, .5)); box('b', (0, .1, 1.3), (24, .2, 1.6), c); box('p', (0, -.05, 2.35), (24, .3, .5), P(0xccc6b8, .9)); [box('l', (-11+k*2, -.2, 2.35), (.8, .05, .16), P((0xf4c41e, 0x1c1c22)[k % 2])) for k in range(12)]; box('sg', (0, -.25, 1.3), (6.4, .1, 1.1), P(0x0e7a48)); text('t', '限高 4.6m', (0, -.32, 1.3), .85, P(0xffffff), extrude=.005)
if __name__ == '__main__': main('rails')
