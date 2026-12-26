"""寶島汽車修護: the workshop behind the turntable, built and painted like the cars.  shed.py [ss] -> assets garage.webp (2 dots per dot)"""
import os, sys; import artlib, carpages, paintcar, numpy as np, cv2; from kit import *; import crew2
W, H = 860, 360; F_, D_, Z_ = 560., 7.5, 1.35; CX, GY = 300, 268          # the garage's own camera: the car stands at (CX, GY)
YB = 3.6                                                                  # the back wall
def build():
    reset(samples=6); daylight(az=-30, el=50); S = dict(rimCol=0xd8dce2); M = mats(S); m = lambda n, c, **k: mat(n, c, **k); rnd = random.Random(11)
    teal, cream, dk, wood, steel = m('teal', 0x4f9a96), m('cream', 0xf2e6c6), m('ironw', 0x3a4a58), m('plank', 0xb87c42), m('steelw', 0x9aa4ae); red, yel, blu, wht, org, grn = m('red', 0xd83028), m('yell', 0xf6c22a), m('blu', 0x2a64b8), m('whit', 0xf4f2ea), m('oran', 0xf08a2a), m('gree', 0x3a9a5a)
    # floor: slabs, bay lines, stains, a drain
    fl = m('floor', 0xb4aca2); fl2 = m('floor2', 0xa69e96); mesh_obj('fl', [(-9, -6.2, 0), (14, -6.2, 0), (14, YB, 0), (-9, YB, 0)], [(0, 1, 2, 3)], fl)
    for i in range(12):
        for j in range(5):
            if (i*7+j*3) % 5 == 0: mesh_obj('sl', [(-9+i*2+.02, -6.2+j*2, .002), (-7.02+i*2, -6.2+j*2, .002), (-7.02+i*2, -4.24+j*2, .002), (-9+i*2+.02, -4.24+j*2, .002)], [(0, 1, 2, 3)], fl2)
    for i in range(12): box('jt', (-9+i*2, -1.2, .003), (.025, 10, .004), M['trim'])
    for j in range(5): box('jt', (2, -6.2+j*2, .003), (24, .025, .004), M['trim'])
    for x in (-3.3, 3.3): box('bay', (x, -.6, .006), (.13, 6.6, .008), yel)
    box('bay', (0, 2.6, .006), (6.7, .13, .008), yel); [box('hz', (-3.0+i*.55, 2.92, .006), (.28, .30, .008), yel if i % 2 else M['black'], rot=(0, 0, .5)) for i in range(12)]
    for (x, y, r) in ((-2.4, 1.6, .30), (1.9, 1.9, .42), (4.4, .6, .35), (-4.4, -.5, .28)): P = [(x+math.cos(a)*r*(1+.25*math.sin(a*3+x)), y+math.sin(a)*r*.8*(1+.2*math.cos(a*4)), .008) for a in np.linspace(0, 2*math.pi, 26)[:-1]]; mesh_obj('oil', P, [tuple(range(25))], m('oilst', 0x6a6468))
    # the turntable let into the floor: a ribbed steel plate in a striped ring
    pl_ = m('platefl', 0x8a929c, rough=.4); cyl('ttr', (0, 0, .004), 2.92, .012, M['black'], seg=96); cyl('tt', (0, 0, .010), 2.74, .014, pl_, seg=96)
    for i in range(48):
        a0, a1 = i*2*math.pi/48, (i+.5)*2*math.pi/48; mesh_obj('hzr', [(math.sin(a)*q, math.cos(a)*q, .0125) for a, q in ((a0, 2.76), (a1, 2.76), (a1+.05, 2.90), (a0+.05, 2.90))], [(0, 1, 2, 3)], yel)
    for i in range(12): a = i*math.pi/6; box('rib', (math.sin(a)*1.75, math.cos(a)*1.75, .018), (.022, 1.7, .006), M['trim'], rot=(0, 0, -a)); cyl('blt', (math.sin(a+.26)*2.55, math.cos(a+.26)*2.55, .019), .045, .008, steel, seg=12)
    for q in (.85, 1.75): lathe('rng', [(q-.012, .017), (q, .022), (q+.012, .017)], M['trim'], seg=72)
    # the back wall: ribbed sheet over a painted dado, posts, a high strip of windows
    def sheet_(x0, x1, z0, z1, mt, y=YB, per=.17):
        V_ = []; n = int((x1-x0)/per*6); 
        for i in range(n+1): x = x0+(x1-x0)*i/n; d = .035*math.sin(2*math.pi*(x-x0)/per); V_ += [(x, y+d, z0), (x, y+d, z1)]
        mesh_obj('rib', V_, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], mt, smooth=True)
    sheet_(-1.9, 13, 1.10, 4.6, teal); box('dado', (5.5, YB, .55), (15, .12, 1.10), cream); box('dl', (5.5, YB-.065, 1.10), (15, .04, .06), dk); box('skirt', (5.5, YB-.07, .09), (15, .04, .18), dk)
    for x in (-1.95, 4.36, 6.6): box('web', (x, YB-.16, 2.3), (.05, .24, 4.6), dk); box('fl1', (x, YB-.28, 2.3), (.24, .04, 4.6), dk); [cyl('rv', (x+s*.08, YB-.305, .4+i*.5), .018, .012, steel, axis='Y', seg=8) for i in range(9) for s in (-1, 1)]
    # the roller door on the left: half up, the harbour outside
    sk = m('neon_sky', 0x8fd0f4, emit=0x8fd0f4); cl = m('neon_cl', 0xffffff, emit=0xffffff); se = m('neon_sea', 0x2aa8cc, emit=0x2aa8cc); sa = m('neon_sand', 0xf4dfae, emit=0xf4dfae); mt = m('neon_hill', 0x6ab08a, emit=0x6ab08a); mt2 = m('neon_hill2', 0x8cc6b0, emit=0x8cc6b0); YO = 7.5
    box('sky', (-7, YO+3, 3), (18, .02, 9), sk); box('sea', (-7, YO+2.5, .62), (18, .02, 1.3), se); box('sand', (-7, YO+2.0, -.75), (18, .02, 2.2), sa)
    for (x, z, r) in ((-9.2, 2.9, .5), (-8.6, 3.1, .7), (-7.9, 2.95, .55), (-5.6, 3.6, .5), (-5.0, 3.75, .62), (-4.4, 3.6, .42)): sphere('cld', (x, YO+2.8, z), (r, .02, r*.7), cl)
    P = smoothpts([(-14, 1.25), (-11, 2.0), (-9.4, 1.6), (-7.6, 2.15), (-6.0, 1.5), (-4, 1.25)], 6); mesh_obj('hill2', [(x, YO+2.7, z) for x, z in P]+[(-4, YO+2.7, 1.2), (-14, YO+2.7, 1.2)], [tuple(range(len(P)+2))], mt2)
    for i in range(9): box('foam', (-12+i*1.1, YO+2.45, .72+.22*(i % 3)), (.5, .02, .035), cl)
    pt = m('neon_trunk', 0xa8703a, emit=0xa8703a); pl = m('neon_leaf', 0x2f9a4a, emit=0x2f9a4a); pl2 = m('neon_leaf2', 0x5cc05a, emit=0x5cc05a)
    for (x, h, s) in ((-8.8, 2.5, 1), (-5.0, 3.0, 1.15)):
        tube('tr', [(x, YO+1.5, 0), (x+.12*s, YO+1.5, h*.5), (x+.35*s, YO+1.5, h)], .075*s, pt, seg=8, taper=[1.2, .9, .8])
        for i in range(9): a = i*2*math.pi/9+.2; e = Vector((x+.35*s, YO+1.45, h)); tip = e+Vector((math.cos(a)*1.0*s, -.02*i*.2, .28*s*math.sin(a)*1.0-.28*s)); mid_ = (e+tip)/2+Vector((0, -.02, .34*s)); crew2.lock(None, [tuple(e), tuple(mid_), tuple(tip)], .085*s, pl if i % 2 else pl2, (.4, 1.3, .1))
    box('jambL', (-5.72, YB, 2.3), (.20, .3, 4.6), dk); box('jambR', (-2.05, YB, 2.3), (.16, .3, 4.6), dk); box('wallL', (-7.6, YB, 2.3), (3.6, .2, 4.6), teal)
    for i in range(13): box('sl', (-3.9, YB-.06, 2.62+i*.135), (3.55, .05, .125), steel, bevel=.018)
    box('slb', (-3.9, YB-.07, 2.54), (3.58, .09, .07), red, bevel=.012); box('hood', (-3.9, YB-.22, 4.42), (3.9, .5, .55), dk, bevel=.05); [box('hs', (-5.40+i*.60, YB-.115, 2.54), (.30, .012, .07), wht) for i in range(6)]; cyl('hdl', (-3.9, YB-.12, 2.60), .05, .04, M['black'], axis='Y', seg=14)
    text('shu', '寶島', (-3.9, YB-.095, 3.45), .62, m('sprred', 0xc8564a), extrude=.004)
    # the shop's own sign, lamps on swan necks over it
    box('sgn', (1.05, YB-.20, 3.62), (5.4, .14, .86), blu, bevel=.03); box('sgf', (1.05, YB-.215, 3.62), (5.54, .10, 1.0), yel, bevel=.03); text('sg', '寶島汽車修護', (1.05, YB-.285, 3.66), .62, yel, extrude=.02, sx=1.05); text('sg2', '鈑金・烤漆・改裝', (1.05, YB-.285, 3.29), .15, wht, extrude=.006)
    for x in (-.6, 1.05, 2.7): tube('swan', [(x, YB-.2, 4.35), (x, YB-.75, 4.45), (x, YB-.95, 4.28)], .022, M['black'], seg=8); lathe('shd', [(.05, .10), (.20, -.04), (.19, -.05)], grn, seg=24, c=(x, YB-.95, 4.20)); sphere('blb', (x, YB-.95, 4.16), .07, m('neon_bulb', 0xfff2b0, emit=0xfff2b0))
    # the tool wall: a board, its outlines, spanners from small to large, pliers, saws, hammers
    box('brd', (1.30, YB-.10, 2.28), (3.0, .05, 1.16), m('peg', 0xe8cf9a), bevel=.015); frame(rrect(1.30, 2.28, 3.04, 1.20, .02), 'B', YB-.13, .025, wood)
    tm = [m('tool', 0xd4dae2, rough=.2, metal=1)]
    def spanner(x, z, L, r): tube('spn', [(x, YB-.16, z), (x, YB-.16, z-L)], r*.42, steel, seg=8); lathe('ring', [(r*.62, -.012), (r, 0), (r*.62, .012)], steel, seg=16, c=(x, YB-.16, z)).rotation_euler = (math.pi/2, 0, 0); [box('jaw', (x+s*r*.55, YB-.16, z-L-r*.5), (r*.45, .025, r*1.3), steel, bevel=.006, rot=(0, s*.35, 0)) for s in (-1, 1)]; cyl('pin', (x, YB-.15, z), .010, .06, M['black'], axis='Y', seg=8)
    for i in range(8): spanner(.02+i*.155, 2.72-.0*i, .22+.035*i, .040+.0035*i)
    for i in range(6): x = 1.42+i*.13; c = (red, yel, blu, red, grn, org)[i]; box('hd', (x, YB-.16, 2.62), (.055, .05, .17), c, bevel=.018, seg=3); tube('shf', [(x, YB-.16, 2.54), (x, YB-.16, 2.34-.02*i)], .012, steel, seg=6)
    for i, (x, c) in enumerate(((2.33, red), (2.55, blu))): tube('hm', [(x, YB-.16, 2.70), (x, YB-.16, 2.24)], .022, wood, seg=8); box('hh', (x, YB-.16, 2.73), (.20, .07, .085), steel if i else M['black'], bevel=.015)
    for i in range(4): x = .10+i*.24; [tube('pl', crew_b([(x+s*.012, YB-.16, 2.12), (x+s*.045, YB-.16, 2.02), (x+s*.040, YB-.16, 1.84)]), .018, (red, blu, yel, grn)[i], seg=6) for s in (-1, 1)]; box('plj', (x, YB-.16, 2.17), (.055, .03, .10), steel, bevel=.010)
    sw = [(1.15, 2.10), (1.95, 2.10), (1.95, 2.02), (1.15, 1.92)]; prism(sw, 'B', YB-.17, YB-.155, steel); box('swh', (1.12, YB-.165, 2.00), (.16, .04, .20), org, bevel=.03, seg=3)
    for i in range(3): lathe('tape', [(.055, -.03), (.095, -.03), (.095, .03), (.055, .03)], (yel, M['black'], red)[i], seg=20, c=(2.20+i*.24, YB-.15, 1.98)).rotation_euler = (math.pi/2, 0, 0)
    # the bench under it: vice, cans, a radio, a cat asleep
    box('bt', (1.35, YB-.55, 1.04), (3.4, .85, .09), wood, bevel=.012); [box('bl', (x, y, .5), (.10, .10, 1.0), dk) for x in (-.26, 2.96) for y in (YB-.90, YB-.2)]; box('bs', (1.35, YB-.5, .34), (3.1, .65, .05), wood)
    for i in range(5): z0 = .37; c = (red, blu, yel, grn, org)[i]; box('jc', (.10+i*.42, YB-.55, z0+.16), (.30, .22, .32), c, bevel=.03, seg=3); cyl('jcc', (.03+i*.42, YB-.55, z0+.35), .035, .05, M['black'], seg=12); box('jl', (.10+i*.42, YB-.665, z0+.14), (.20, .01, .13), wht)
    box('v1', (-.05, YB-.80, 1.17), (.26, .16, .12), blu, bevel=.02); box('v2', (-.05, YB-.96, 1.21), (.24, .07, .15), blu, bevel=.015); tube('v3', [(-.05, YB-1.0, 1.17), (-.05, YB-1.16, 1.17)], .018, steel); tube('v4', [(-.17, YB-1.16, 1.17), (.07, YB-1.16, 1.17)], .010, steel)
    lb = [red, yel, blu, grn, wht, org]
    for i in range(9): x = .45+i*.145; c = lb[i % 6]; h = .20+.05*(i % 3); cyl('can', (x, YB-.38-.08*(i % 2), 1.09+h/2), .058, h, c, seg=20, bevel=.006); cyl('canb', (x, YB-.38-.08*(i % 2), 1.09+h*.5), .0592, h*.38, wht, seg=20); cyl('cant', (x, YB-.38-.08*(i % 2), 1.09+h+.004), .052, .010, steel, seg=20)
    box('rad', (2.20, YB-.48, 1.23), (.42, .16, .26), red, bevel=.03, seg=3); [cyl('spk', (2.20+s*.12, YB-.565, 1.22), .07, .012, M['black'], axis='Y', seg=20) for s in (-1, 1)]; box('dl', (2.20, YB-.565, 1.32), (.18, .010, .035), m('neon_dial', 0xffe08a, emit=0xffe08a)); tube('ant', [(2.36, YB-.48, 1.36), (2.52, YB-.48, 1.72)], .006, steel, seg=4)
    ct, cw = m('fur_c', 0xe89a42), m('fur_w', 0xfaf0dc); cx, cy, cz = 2.72, YB-.62, 1.09; sphere('cat', (cx, cy, cz+.10), (.22, .14, .115), ct); sphere('cath', (cx-.20, cy-.06, cz+.105), (.095, .085, .085), ct); [mesh_obj('ear', [(cx-.20+s*.03, cy-.06, cz+.17), (cx-.20+s*.085, cy-.06, cz+.15), (cx-.20+s*.075, cy-.05, cz+.235)], [(0, 1, 2)], ct) for s in (-1, 1)]; crew2.lock(None, [(cx+.20, cy, cz+.06), (cx+.26, cy-.12, cz+.05), (cx+.10, cy-.19, cz+.045), (cx-.06, cy-.18, cz+.04)], .036, ct, (1, 1, 1, .7)); [tube('st', [(cx+i*.07, cy-.135, cz+.10), (cx+i*.07+.01, cy-.06, cz+.205)], .012, m('fur_s', 0xb86a22), seg=5) for i in (-1, 0, 1)]; sphere('cm', (cx-.235, cy-.125, cz+.085), (.035, .03, .028), cw)
    # a red cabinet with drawers, tyres in a rack, a compressor, a jack, bottles of gas
    box('cab', (3.78, YB-.55, .72), (.95, .62, 1.24), red, bevel=.03, seg=3); [box('dr', (3.78, YB-.87, .28+i*.205), (.84, .03, .175), m('red2', 0xe8483a), bevel=.012) for i in range(6)]; [box('drh', (3.78, YB-.895, .33+i*.205), (.50, .02, .022), M['chrome'], bevel=.004) for i in range(6)]; [cyl('cst', (3.78+s*.38, YB-.75, .06), .06, .05, M['black'], axis='X', seg=16) for s in (-1, 1)]
    box('stk', (3.55, YB-.86, 1.05), (.18, .006, .12), yel); cyl('mug', (4.05, YB-.6, 1.40), .05, .11, wht, seg=18); box('rag', (3.55, YB-.72, 1.352), (.34, .26, .02), m('rag', 0x9ab8d8), bevel=.008)
    for lv, z in ((0, .52), (1, 1.42)):
        box('rk', (5.45, YB-.45, z-.02+.0), (1.9, .06, .05), dk); box('rk', (5.45, YB-.15, z-.02), (1.9, .06, .05), dk)
        for i in range(5): w = tyre(dict(dish=.3), M, 4.70+i*.375, YB-.30, .36, .30, -1, ('star', 'split', 'phone', 'mag', 'star')[i], .64); w.location.z = z+.36; w.rotation_euler = (0, 0, 0)
    [box('rp', (x, y, 1.1), (.06, .06, 2.2), dk) for x in (4.48, 6.42) for y in (YB-.5, YB-.1)]; box('rkl', (5.45, YB-.52, 2.22), (1.9, .03, .18), yel); text('rkt', '輪胎專賣', (5.45, YB-.54, 2.22), .14, M['black'], extrude=.003)
    tk = m('tank', 0x3a78c8, rough=.3); cyl('cmp', (7.6, YB-.7, .52), .30, 1.0, tk, axis='X', seg=28, bevel=.08); box('cmm', (7.6, YB-.7, .98), (.42, .32, .30), M['black'], bevel=.04); lathe('fly', [(.20, -.02), (.22, 0), (.20, .02)], steel, seg=24, axis='X', c=(7.30, YB-.7, .98))
    for i, c in enumerate((red, grn)): cyl('gb', (-1.60+i*.0, YB-.45-.0, .0), .01, .01, c) if False else None
    # a pile of old tyres by the door, a trolley jack, cones, the broom and a bucket
    for i in range(4): w = tyre(dict(dish=.3), M, -1.18+.03*(i % 2), YB-.62, .34, .24, -1, 'steel', .60); w.location.z = .125+i*.245; w.rotation_euler = (0, math.pi/2, i*.7)
    box('jk', (-4.55, 1.9, .13), (.32, .95, .12), red, bevel=.03, seg=3); [cyl('jw', (-4.55+s*.18, y, .08), .08, .06, M['black'], axis='X', seg=18) for s in (-1, 1) for y in (1.55, 2.28)]; tube('jh', [(-4.55, 2.3, .20), (-4.55, 2.75, 1.15)], .024, yel); cyl('jp', (-4.55, 1.62, .23), .07, .06, steel, seg=18)
    for (x, y) in ((-3.0, 3.15), (3.05, 2.2)): lathe('cone', [(.17, .03), (.13, .16), (.10, .30), (.055, .46), (.03, .52), (0, .52)], org, seg=26, c=(x, y, 0)); lathe('cb', [(.128, .17), (.103, .29)], wht, seg=26, c=(x, y, .002)).scale = (1.03, 1.03, 1); box('cbs', (x, y, .018), (.40, .40, .035), org, bevel=.01)
    tube('brm', [(-1.72, YB-.25, .10), (-1.62, YB-.16, 1.75)], .020, wood, seg=8); box('brs', (-1.73, YB-.27, .09), (.36, .10, .16), yel, bevel=.02); lathe('bkt', [(.0, .01), (.12, .01), (.155, .30), (.165, .305), (.15, .30)], blu, seg=26, c=(-2.45, YB-.75, 0)); tube('bkh', crew_b([(-2.60, YB-.75, .29), (-2.45, YB-.80, .44), (-2.30, YB-.75, .29)]), .007, steel, seg=5)
    # on the wall: calendar, clock, extinguisher, posters, a lucky charm, a fan on its bracket, the air hose
    box('cal', (-.62, YB-.11, 2.38), (.46, .02, .66), wht); box('calt', (-.62, YB-.125, 2.56), (.42, .012, .26), red); text('cln', '26', (-.62, YB-.135, 2.27), .22, red, extrude=.003); text('clm', '十二月', (-.62, YB-.14, 2.56), .10, yel, extrude=.003)
    cyl('clk', (-1.25, YB-.14, 3.30), .22, .06, wht, axis='Y', seg=36); lathe('clr', [(.215, 0), (.235, .02), (.25, 0)], red, seg=36, c=(-1.25, YB-.17, 3.30)).rotation_euler = (math.pi/2, 0, 0); tube('ch', [(-1.25, YB-.18, 3.30), (-1.18, YB-.18, 3.40)], .012, M['black']); tube('cm', [(-1.25, YB-.18, 3.30), (-1.36, YB-.18, 3.33)], .009, M['black']); [box('ck', (-1.25+math.sin(i*math.pi/6)*.175, YB-.175, 3.30+math.cos(i*math.pi/6)*.175), (.014, .006, .035), M['black'], rot=(0, i*math.pi/6, 0)) for i in range(12)]
    cyl('ext', (3.18, YB-.20, 1.52), .075, .42, red, seg=20, bevel=.03); cyl('exn', (3.18, YB-.20, 1.77), .028, .08, M['black'], seg=12); tube('exh', crew_b([(3.18, YB-.22, 1.80), (3.30, YB-.24, 1.72), (3.27, YB-.24, 1.45)]), .014, M['black'], seg=6)
    for (x, z, c, t, tc) in ((3.30, 2.40, 0xffd23a, '跑山', red), (3.88, 2.50, 0x2a9ac0, '環島', wht)): box('pst', (x, YB-.105, z), (.50, .012, .70), m(f'pst{c}', c)); text('ptx', t, (x, YB-.12, z+.17), .19, tc, extrude=.003); box('pcr', (x, YB-.12, z-.13), (.36, .008, .10), red if c != 0xffd23a else blu, bevel=.03); [cyl('pcw', (x+s*.10, YB-.125, z-.19), .035, .010, M['black'], axis='Y', seg=14) for s in (-1, 1)]
    lathe('hose', [(.16, -.06), (.24, -.05), (.24, .05), (.16, .06)], org, seg=30, c=(6.05, YB-.22, 3.05)).rotation_euler = (math.pi/2, 0, 0); tube('hs', crew_b([(6.27, YB-.22, 3.0), (6.30, YB-.24, 2.6), (6.18, YB-.25, 2.42)]), .022, org, seg=8)
    ch_ = m('charm', 0xe02828); box('chm', (-1.25, YB-.33, 2.55), (.20, .02, .20), ch_, rot=(0, math.pi/4, 0)); text('cht', '春', (-1.25, YB-.35, 2.55), .14, yel, extrude=.003); tube('chs', [(-1.25, YB-.33, 2.41), (-1.25, YB-.33, 2.18)], .022, ch_, seg=6, taper=[.5, 1.2])
    lathe('fan', [(.30, -.05), (.335, -.02), (.335, .05), (.30, .07)], M['chrome'], seg=36, c=(4.95, YB-.55, 3.35)).rotation_euler = (math.pi/2, 0, .35); [tube('fg', [(4.95, YB-.65, 3.35), (4.95+math.cos(a)*.32, YB-.60-.1*math.cos(a), 3.35+math.sin(a)*.32)], .006, M['chrome'], seg=4) for a in np.linspace(0, 2*math.pi, 17)[:-1]]; [crew2.lock(None, [(4.95, YB-.56, 3.35), (4.95+math.cos(a)*.15, YB-.55, 3.35+math.sin(a)*.15), (4.95+math.cos(a+.3)*.26, YB-.55, 3.35+math.sin(a+.3)*.26)], .085, m('fanb', 0x7ad0c4), (.4, 1.2, 1)) for a in (0, 2.1, 4.2)]; tube('fb', [(4.95, YB-.5, 3.35), (4.95, YB-.1, 3.35)], .03, dk)
    # roof timbers, lamps on chains, a hoist
    for x in (-5.0, -1.95, 4.36, 6.6): box('tr', (x, 1.0, 4.70), (.14, 7, .20), dk); 
    for y in (2.4, .4): box('tl', (2, y, 4.86), (20, .12, .12), dk)
    for x in (-2.9, .4, 4.2): tube('lc', [(x, 1.9, 4.8), (x, 1.9, 4.02)], .010, M['black'], seg=4); lathe('ls', [(.04, .16), (.10, .12), (.30, -.04), (.29, -.055)], grn, seg=30, c=(x, 1.9, 3.92)); sphere('lb', (x, 1.9, 3.88), .10, m('neon_bulb', 0xfff2b0, emit=0xfff2b0))
def crew_b(P): return [tuple(p) for p in crew2.bend(P, 6)]
if __name__ == '__main__':
    ss = int(sys.argv[1]) if len(sys.argv) > 1 else 4; build(); root = bake(); cam_persp((0, -D_, Z_), W, H, F_, CX, GY-Z_*F_/D_); bpy.context.view_layer.update(); carpages.SS = ss; P = carpages.pages(artlib.sc, W, H, None, 10); o, ms, zs, org = paintcar.paint(P, (F_, CX, GY-Z_*F_/D_), seed=4, out=ss//2)
    k = ss//2; full = np.full((H*k, W*k, 3), .3, np.float32); h, w = o.shape[:2]; y0, x0 = max(0, org[1]), max(0, org[0]); q = o[y0-org[1]:, x0-org[0]:][:H*k-y0, :W*k-x0]; full[y0:y0+q.shape[0], x0:x0+q.shape[1]] = q[..., :3]*q[..., 3:]+.3*(1-q[..., 3:])
    # the light falls off into the corners; the floor shines a little toward the door
    Y, X = np.mgrid[0:H*k, 0:W*k].astype(np.float32); X /= W*k; Y /= H*k; v = 1-.42*np.clip(np.hypot((X-.36)*1.1, (Y-.56)*1.05)-.30, 0, 1); full = full*v[..., None]*np.array([1.0, .985, .97], np.float32)
    im = (np.clip(full, 0, 1)*255).astype(np.uint8); cv2.imwrite('/tmp/shed.png', im[..., ::-1]); from PIL import Image; Image.fromarray(cv2.resize(im, (W*2, H*2), interpolation=cv2.INTER_AREA) if k != 2 else im).save(os.environ.get('KR_AS', '/home/claude/kr/assets')+'/garage.webp', 'WEBP', quality=90, method=5); print('shed', im.shape)
