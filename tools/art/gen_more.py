"""A few more places and the overhead gantry."""
from gen_marks import *
@sprite('gantryleg', 24, el=0, collide=.5)
def gantryleg(i): g = P(0xc8ced4, .45, metal=.4); [tube('p', [(x, .2, 0), (x, .2, 9.4)], .14, g, seg=8) for x in (-.45, .45)]; [tube('x', [((-.45, .45)[k % 2], .2, .4+k*.9), ((.45, -.45)[k % 2], .2, 1.3+k*.9)], .05, g, seg=5) for k in range(10)]; box('b', (0, .2, .3), (1.7, 1.2, .6), P(0xb0aa9e, .9), bevel=.06); [box('s', (0, -.42, .12+k*.2), (1.7, .02, .1), P((0xf4c41e, 0x16161a)[k % 2])) for k in range(3)]
@sprite('gantrybeam', 16, el=0, flat=1)
def gantrybeam(i):
    g = P(0xc8ced4, .45, metal=.4); L = 24; [tube('p', [(-L/2, 0, z), (L/2, 0, z)], .12, g, seg=8) for z in (.12, 1.5)]; [tube('x', [(-L/2+k*1.2, 0, .12 if k % 2 else 1.5), (-L/2+(k+1)*1.2, 0, 1.5 if k % 2 else .12)], .06, g, seg=5) for k in range(20)]; [box('l', (x, -.2, 1.72), (.6, .3, .14), LIT(0xfff2c8, 1.2, 1)) for x in (-9, -4.5, 0, 4.5, 9)]
@sprite('sanxiantai', 7, el=1, anchor=0)
def sanxiantai(i):
    """三仙台: the eight-arched dragon bridge out to the island"""
    w = P(0xf0e4d0, .6); r = P(0xd8482a, .5); m = mat('sx', 0x6a6a5a, rough=.95, noise=(.3, .3), bump=(1, 1, .4)); X = lambda t: t*72; Z = lambda t: 3.2+1.6*abs(math.sin(math.pi*8*t))*(1+1.1*math.sin(math.pi*t)); n = 160
    tube('d', [(X(k/n), 0, Z(k/n)) for k in range(n+1)], .5, w, seg=6); tube('h', [(X(k/n), -1.0, Z(k/n)+1.2) for k in range(n+1)], .16, r, seg=5); [tube('p', [(X(k/64), -1.0, Z(k/64)), (X(k/64), -1.0, Z(k/64)+1.2)], .08, r, seg=4) for k in range(65)]; [box('pr', (X(k/8), 0, 1.6), (1.4, 2, 3.4), w, bevel=.2) for k in range(9)]
    [gn.boulder(p, q, s, m) for p, q, s in (((88, 4, 8), (15, 10, 14), 3), ((104, 6, 6), (12, 8, 11), 5), ((78, 0, 2.4), (8, 6, 4.6), 8), ((116, 4, 3), (9, 6, 6), 9))]; g = gn.BROAD; crown([((x, -3, z), (4, 2, 2.4)) for x, z in ((84, 20), (92, 18), (103, 15), (108, 11), (97, 10))], 12, .7, g, leafmat('lf', g, .3)); P0 = np.array([(random.uniform(66, 124), -8, abs(random.gauss(0, .5))) for _ in range(700)]); leaves(P0, np.tile([0, -1., .5], (700, 1)), .9, [0xe8f6fc, 0xffffff], leafmat('foam2', [0], .3), .9)
@sprite('taitunglandmark', 13, el=1)
def taitunglandmark(i):
    """a turquoise frame over the Pacific"""
    c = P(0x18a0b0, .4, coat=.5); [box('p', (s*5.4, 0, 4.6), (1.1, 1.0, 9.2), c, bevel=.08) for s in (-1, 1)]; box('t', (0, 0, 9.4), (13.4, 1.2, 1.3), c, bevel=.08); box('n', (0, -.65, 9.4), (8, .1, 1.0), P(0xf6f4ec)); TX('台東 TAITUNG', (0, -.74, 9.4), .85, P(0x18808a)); [box('st', (0, -k*.6, .5-k*.16), (12, .7, .24), P(0xc8c0b0)) for k in range(4)]; [human(random.Random(70+k), -2+k*2, -.8, 3.1, 'cheer', k) for k in range(3)]
@sprite('trainfront', 30, n=2, el=4)
def trainfront(i):
    """the mountain train and the branch line's railcar, head on"""
    c, b = ((0xc8281e, 0xf6f2e8), (0xf2f4f6, 0x2a5ad0))[i]; box('b', (0, 6, 2.15), (2.6, 12, 2.9), P(c, .35, coat=.6), bevel=.22, seg=4); box('w', (0, -.03, 2.65), (2.1, .08, .95), P(0x16222e, .05, coat=1), bevel=.08); box('m', (0, -.08, 2.65), (.10, .06, .95), P(c)); box('bd', (0, -.04, 1.75), (2.62, .06, .26), P(b)); [lathe('l', [(0, .08), (.16, .06), (.20, 0)], LIT(0xfff6d8, 2.2, .5), seg=18, axis='Y', c=(s*.86, -.10, 1.35)) for s in (-1, 1)]; [lathe('r', [(0, .06), (.10, .04), (.12, 0)], LIT(0xff3a2a, .6, .75), seg=14, axis='Y', c=(s*.52, -.10, 1.35)) for s in (-1, 1)]; lathe('tl', [(0, .1), (.20, .08), (.25, 0)], LIT(0xfff6d8, 2.2, .5), seg=18, axis='Y', c=(0, -.06, 3.42)); box('cc', (0, -.1, .62), (2.3, .3, .5), P(0x2a2c32, .7), bevel=.06); box('cp', (0, -.35, .75), (.4, .5, .26), P(0x3a3c42, .5)); [box('st', (s*1.0, -.28, .62), (.3, .04, .4), P((0xf4c41e))) for s in (-1, 1)]; box('nm', (0, -.09, 2.02), (.9, .05, .26), P(0xf6f4ec)); TX(('阿里山', '集集')[i], (0, -.13, 2.02), .22, P(0x1a1a1e)); box('dr', (0, -.7, .02), (3.0, .1, .04), P(0x3a3632))
@sprite('puffer', 20, n=2, el=0)
def puffer(i): m = mat('pf', 0xf4f4f6, rough=1); q = random.Random(i+2); [sphere('b', (q.gauss(0, .55), q.uniform(-.2, .2), .7+abs(q.gauss(0, .5))), q.uniform(.35, .7), m, seg=16, rings=12) for _ in range(16)]
@sprite('squidhut', 26, n=3, el=3)
def squidhut(i):
    """the seaside stand: 烤魷魚, 飛魚卵香腸, 椰子汁"""
    c = (0xe8542a, 0x2a8ad0, 0x2aa05a)[i]; box('b', (0, 0, .55), (3.6, 1.6, 1.1), P(c, .5), bevel=.04); [tube('p', [(x, y, 0), (x, y, 2.7)], .05, P(0xe8e8e4), seg=6) for x in (-1.75, 1.75) for y in (-.7, .7)]; [box('r', (-1.8+k*.45, 0, 2.85), (.45, 2.3, .10), P(c if k % 2 else 0xf6f2e8, .7), rot=(.10, 0, 0)) for k in range(9)]; box('s', (0, -1.1, 3.35), (3.8, .12, .9), P(0xf6d83a, .5)); TX(('烤魷魚', '香腸・飛魚卵', '椰子汁')[i], (0, -1.19, 3.35), .66, P(0xc81a1a)); human(random.Random(i+20), .6, .4, 3.1, 'stand'); [cyl('g', (-1.3+k*.5, -.5, 1.2), .16, .2, P((0xe8b06a, 0xc8502a, 0x3a8a3a)[i], .5), seg=12) for k in range(3)]
@sprite('surfboards', 30, el=2)
def surfboards(i): [ (lambda o: setattr(o, 'scale', (1, .22, 1)))(sphere('s', (-1.2+k*.6, 0, 1.15), (.26, .26, 1.15), P(c, .25, coat=1), seg=18, rings=16)) for k, c in enumerate((0xf2c21a, 0xe85a9a, 0x3ab0d8, 0xf6f6f2, 0xf2782a))]; [box('st', (-1.2+k*.6, -.07, 1.15), (.05, .02, 2.0), P(0x1a5a8a)) for k in range(5)]; tube('r', [(-1.6, .15, .8), (1.6, .15, .8)], .04, P(0x8a6a44), seg=5)
@sprite('hotairlogo', 26, el=2)
def hotairlogo(i):
    """I ♥ KENTING letters on the grass"""
    [TX(ch, (-3.6+k*1.02, 0, .85), 1.55, P(c, .4, coat=.6), extrude=.22) for k, (ch, c) in enumerate(zip('KENTING', (0xe8382a, 0xf2841a, 0xf2ca1a, 0x3ab04a, 0x2a9ad8, 0x3a5ad0, 0x8a4ac8)))]; box('b', (-.5, .1, .06), (8, .9, .12), P(0xf0ece0))
if __name__ == '__main__': main('marks')
