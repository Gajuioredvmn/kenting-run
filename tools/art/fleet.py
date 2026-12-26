"""The ten convertibles, second edition: each its own body, its own face, its own trick."""
from kit import *
FLEET = {}
def car(id):
    def d(f): FLEET[id] = f; return f
    return d
def start(S): REC['pipes'] = []; REC['plate'] = None; M = mats(S); B = shell(S, M); return M, B

@car('rosso')
def rosso():
    # the wide Italian wedge: five fins down each flank, a tail that is one black grille with fire behind it
    S = dict(L=4.5, rimCol=0xd4d8de, rim='star', interior=0xc89a68, interior2=0x3a221a, yr=-1.27, yf=1.33, rr=.365, rf=.33, tr=.835, tf=.80, wr=.37, wf=.27, floor=.26,
      sec=dict(zb=[(0, .38), (.05, .30), (.12, .20), (.5, .16), (.92, .18), (1, .26)],
        w=[(0, .955), (.05, .985), (.20, 1.005), (.34, .985), (.50, .93), (.62, .905), (.78, .945), (.90, .905), (1, .74)],
        zw=[(0, .62), (.30, .60), (.6, .50), (.85, .45), (1, .40)],
        zs=[(0, .885), (.06, .915), (.22, .955), (.36, .92), (.46, .84), (.60, .775), (.78, .73), (.92, .59), (1, .46)],
        zc=[(0, .865), (.06, .90), (.22, .935), (.38, .92), (.50, .84), (.62, .77), (.72, .715), (.84, .645), (.93, .57), (1, .46)],
        zd=[(0, .870), (.06, .90), (.22, .925), (.38, .905), (.50, .83), (.62, .765), (.72, .71), (.84, .645), (.93, .57), (1, .46)],
        wt=[(0, .87), (.24, .875), (.5, .80), (.8, .80), (.93, .74), (1, .60)]),
      rake=[.14, .14, .09, .0, .0, .035, .03, .03], crease={4: .45, 5: .35}, endc=.80, tuck=.96,
      shape=[flare(-1.27, .365, .030, .13), flare(1.33, .33, .032, .13, up=.02), hump(0, 1.45, .30, .7, .022), hump(.70, -.95, .13, .75, .045, zmin=.7)])
    M, B = start(S); T = -2.25
    P_side = smoothpts([(.62, .555), (-.10, .640), (-.70, .735)], 6)+[(-.74, .70), (-.74, .42)]+smoothpts([(-.70, .385), (0, .400), (.62, .475)], 6)
    for i in range(5):     # the fins stand where the skin was before the scoop was cut out of it
        z0, z1 = .500+.0*i, 0; a = i/4; pts = [(.50, .492+.042*a), (.0, .432+.185*a), (-.72, .418+.268*a)]; w = .017
        up_ = smoothpts([(y, z+w) for y, z in pts], 5); dn = smoothpts([(y, z-w*.6) for y, z in pts], 5)[::-1]; patch2(B, 'S', up_+dn, M['paint'], lift=.004, thick=.035)
    x = B.x(-.3, .55); sink(B, 'S', P_side, 1.4, x-.075, M['hole'], both=True)
    # the tail panel, sunk in a body-colour surround
    y = B.back(0, .68); sink(B, 'B', rrect(0, .690, 1.77, .275, .035), -3, y+.075, M['gloss']); yp = y+.07
    for sg in (1, -1):
        for cx, k in ((.455, 'tail'), (.665, 'tail')): blamp(M, rrect(cx, .705, .185, .150, .022), yp-.005, k, d=.035, bez=.007, both=False) if sg > 0 else blamp(M, rrect(-cx, .705, .185, .150, .022), yp-.005, k, d=.035, bez=.007, both=False)
        blamp(M, rrect(sg*.807, .705, .070, .150, .018), yp-.005, 'amber', d=.03, bez=.006, both=False, bright=False); blamp(M, rrect(sg*.56, .595, .40, .034, .008), yp-.005, 'rev', d=.02, bez=.004, both=False, bright=False)
    for i in range(6): tube('slat', [(-.875, yp-.052, .580+i*.044), (.875, yp-.052, .580+i*.044)], .0062, M['trim'], seg=4)
    box('mid', (0, yp-.03, .700), (.60, .05, .20), M['black'], bevel=.01)
    for i in range(7): box('ml', (0, yp-.062, .618+i*.028), (.57, .018, .012), M['trim'], bevel=.003, rot=(-.4, 0, 0))
    text('nm', 'ROSSO', (0, yp-.078, .705), .062, M['badge'], extrude=.004, sx=1.35)
    frame(rrect(0, .690, 1.785, .290, .042), 'B', y+.004, .009, M['black'])
    seam(B, 'B', [(-.95, .530), (.95, .530)], r=.007, M=M, both=False)
    # bumper: a rubber strip, corner reflectors, a well for the plate
    patch(B, 'B', rrect(0, .500, 1.84, .030, .010), M['black'], lift=.008); sink(B, 'B', rrect(0, .425, .46, .185, .025), -3, B.back(0, .42)+.05, M['black']); numberplate(M, B.back(0, .42)+.035, .425)
    patch2(B, 'B', rrect(.60, .435, .30, .012, .004), M['seam'], lift=.002)
    # under it the black valance with its fins and four fat pipes
    box('val', (0, T+.24, .30), (1.56, .30, .16), M['black'], bevel=.03)
    for i in range(7): box('fin', (-.27+i*.09, T+.16, .27), (.012, .22, .12), M['trim'])
    for sg in (-1, 1):
        for q in (.50, .635): pipe(M, sg*q, T+.13, .325, r=.058, l=.26)
    # the deck: engine lid with two banks of slots, seams, buttresses, a lip, the filler
    seam(B, 'T', smoothpts([(.0, -2.12), (.60, -2.11), (.70, -2.06)], 4)+[(.72, -1.10)]+smoothpts([(.70, -.74), (.62, -.68), (0, -.67)], 4), M=M)
    louvres(M, B, .34, -1.88, -1.02, 9, .44); box('spine', (0, -1.42, B.z(0, -1.42)+.006), (.12, 1.15, .03), M['paint'], bevel=.012, seg=3)
    patch(B, 'T', rrect(0, -2.165, 1.70, .05, .02), M['paint'], lift=.028, thick=.03); cap(M, B, -.80, -.98, .045, m='black')
    # the doors, a black sill, the black wedge of the intake
    door(M, B, -.62, .62, .27, .80, hy=-.44, hz=.755, slant=.03); 
    for sg in (-1, 1): prism([(-.95, .155), (.98, .155), (.98, .225), (-.95, .255)], 'S', sg*.86, sg*.955, M['black'], bevel=.012); mirror(M, B, sg*.86, .66, .90, sg, s=1.05); patch(B, 'S', rrect(1.86, .47, .15, .045, .012), M['amber'], lift=.006, thick=.01, sg=sg, step=.02); patch(B, 'S', rrect(-2.04, .53, .13, .045, .012), M['tail2'], lift=.006, thick=.01, sg=sg, step=.02)
    # the nose: pop-up lids, slim lamps, an eggcrate mouth, the bonnet's gap
    seam(B, 'T', smoothpts([(0, 2.02), (.50, 1.98), (.66, 1.86)], 4)+[(.70, .98), (.64, .84)]+[(0, .80)], M=M); seam(B, 'T', rrect(.54, 1.72, .36, .24, .03), M=M, closed=True); seam(B, 'F', [(-.9, .40), (.9, .40)], M=M, both=False)
    patch(B, 'F', rrect(0, .325, 1.10, .105, .02), M['hole'], lift=.004)
    for i in range(9): box('eg', (-.48+i*.12, B.front(-.48+i*.12, .325)+.006, .325), (.008, .012, .095), M['alu'])
    for z in (.30, .35): patch(B, 'F', rrect(0, z, 1.08, .006, .002), M['alu'], lift=.010)
    for sg in (-1, 1): patch(B, 'F', rrect(sg*.66, .345, .20, .07, .015), M['amber'], lift=.008, thick=.01, step=.02); patch(B, 'F', rrect(sg*.60, .425, .30, .045, .012), M['head'], lift=.008, thick=.01, step=.02)
    badge(M, B, 'F', 0, .43, 'R', .06, 'gold')
    for i in range(4): box('nl', (0, 1.36+i*.06, B.z(0, 1.36+i*.06)+.006), (.46, .022, .010), M['black'], rot=(-.3, 0, 0))
    screen(S, M, .74, .765, .74, .28, 1.145, .60, m='black', r=.022)
    office(S, M, B, -.46, .60, .72, .67, .775, .02, .37, .36, sw=.56, sh=.52, rec=20)
    for sg in (-1, 1):       # fairings behind the heads, a hoop each
        tube('hoop', [(sg*.60, -.44, .86), (sg*.585, -.46, 1.02), (sg*.52, -.465, 1.065), (sg*.22, -.465, 1.065), (sg*.155, -.46, 1.02), (sg*.14, -.44, .86)], .024, M['black'], seg=8)
    axles(S, M, B); return S, M

def onb(B, x, z, k=.6):
    """a point on the tail and how far a thing there should turn to sit flat"""
    p, n = B.hit('B', x, z); return p.y, math.atan2(n.x, -n.y)*k
def onf(B, x, z, k=.6): p, n = B.hit('F', x, z); return p.y, -math.atan2(n.x, n.y)*k
def rack(M, B, xs, y0, y1, up=.055, rail=.36, m='chrome', r=.011):
    """a luggage rack standing on the boot"""
    for x in xs: a, b = B.z(x, y0), B.z(x, y1); tube('rk', [(x, y0-.05, a-.01), (x, y0, a+up), (x, y1, b+up), (x, y1+.05, b-.01)], r, M[m], seg=8)
    for y in (y0, (y0+y1)/2, y1): tube('rk2', [(-rail, y, B.z(0, y)+up), (rail, y, B.z(0, y)+up)], r, M[m], seg=8)
    return lambda y: B.z(0, y)+up
def bench(M, y, z, w=1.24, h=.46):
    for i in range(9): box('bp', ((i-4)*w*.108, y, z+h*.5), (w*.105, .12, h*.9), M['leather'], bevel=.032, seg=3, rot=(.24, 0, 0))
    box('bt', (0, y-.06, z+h*.97), (w, .14, .10), M['leather'], bevel=.045, seg=4); box('bc', (0, y+.28, z+.02), (w, .46, .16), M['leather'], bevel=.05, seg=4)

@car('vespa')
def vespa():
    # the hornet: all wedges and corners, stripes across its back, a wing you could land on
    S = dict(L=4.45, rimCol=0xe0b040, rimDark=0x3a2e14, rim='phone', interior=0x34343e, interior2=0x16161c, dash=0x1a1a22, yr=-1.22, yf=1.33, rr=.375, rf=.33, tr=.86, tf=.82, wr=.42, wf=.28, caliper=0xf2c21a, floor=.24, coam='black',
      sec=dict(zb=[(0, .42), (.06, .34), (.13, .20), (.5, .14), (.92, .15), (1, .22)],
        w=[(0, .93), (.06, .965), (.20, 1.02), (.32, 1.0), (.46, .93), (.58, .90), (.78, .955), (.90, .90), (1, .72)],
        zw=[(0, .64), (.30, .58), (.6, .45), (.85, .40), (1, .32)],
        zs=[(0, .92), (.08, .945), (.24, .97), (.38, .91), (.50, .80), (.62, .74), (.74, .73), (.84, .665), (.93, .54), (1, .39)],
        zc=[(0, .89), (.08, .93), (.24, .985), (.38, .965), (.50, .84), (.62, .74), (.74, .655), (.85, .56), (.93, .48), (1, .37)],
        zd=[(0, .90), (.08, .935), (.24, .975), (.38, .945), (.50, .82), (.62, .735), (.74, .655), (.85, .56), (.93, .48), (1, .37)],
        wt=[(0, .80), (.24, .82), (.5, .72), (.8, .74), (.93, .70), (1, .58)]),
      rake=[.24, .22, .13, .0, .05, .10, .08, .08], crease={3: .85, 4: .75, 5: .8, 6: .4}, endc=.95, tuck=.93,
      shape=[flare(-1.22, .375, .030, .10), flare(1.33, .33, .030, .10)])
    M, B = start(S); T = B.back(0, .7)
    # a tail like a hornet's face: a black mask, slanted eyes, fangs of pipes
    mask = [(-.80, .885), (.80, .885), (.875, .70), (.74, .575), (-.74, .575), (-.875, .70)]; sink(B, 'B', mask, -3, B.back(0, .72)+.055, M['gloss']); yp = B.back(0, .72)+.045; frame([(x*1.01, (z-.73)*1.03+.73) for x, z in mask], 'B', B.back(.3, .72)+.0, .010, M['black'])
    blamp(M, [(.47, .845), (.665, .845), (.70, .70), (.42, .70)], yp, 'tail', d=.04, bez=.008, ribs=0); blamp(M, [(.685, .845), (.775, .845), (.835, .705), (.72, .70)], yp, 'amber', d=.035, bez=.007, bright=False); blamp(M, [(.41, .675), (.70, .675), (.665, .615), (.45, .615)], yp, 'tail2', d=.03, bez=.006, ribs=5, bright=False); blamp(M, [(.30, .845), (.445, .845), (.40, .70), (.30, .70)], yp, 'rev', d=.03, bez=.007, bright=False)
    for i in range(6):
        z = .615+i*.044; tube('hc', [(-.27, yp-.02, z), (.27, yp-.02, z)], .006, M['trim'], seg=4)
    for i in range(13): x = -.27+i*.045; tube('hc', [(x, yp-.018, .60), (x, yp-.018, .86)], .004, M['trim'], seg=4)
    text('nm', 'HORNET', (0, yp-.05, .735), .060, M['gold'], extrude=.005, sx=1.2)
    # bumper, plate, and a deep black diffuser
    seam(B, 'B', [(-.9, .545), (.9, .545)], r=.008, M=M, both=False); yb = B.back(0, .49); numberplate(M, yb-.012, .488, light=False)
    v = [(-.74, .43), (.74, .43), (.66, .20), (-.66, .20)]; prism(v, 'B', T+.16, T+.55, M['black'], bevel=.012)
    for i in range(9): x = -.56+i*.14; prism([(T+.06, .37), (T+.50, .37), (T+.50, .165), (T+.18, .165)], 'S', x-.007, x+.007, M['trim'])
    for x in (-.210, -.070, .070, .210): pipe(M, x, T+.10, .335, r=.062, l=.26)
    # the engine lid: a black spine of slats, three stripes over the back
    for y0 in (-1.72, -1.40, -1.08): patch(B, 'T', [(-.80, y0+.085), (0, y0+.0), (.80, y0+.085), (.80, y0-.045), (0, y0-.13), (-.80, y0-.045)], M['paint2'], lift=.004)
    louvres(M, B, 0, -1.92, -.62, 12, .40, both=False, h=.055)
    for sg in (-1, 1):
        # shoulder scoops standing up behind the doors, their mouths forward
        zz = B.z(sg*.66, -.55); prism([(sg*.50, zz-.06), (sg*.82, zz-.08), (sg*.80, zz+.075), (sg*.53, zz+.095)], 'B', -.98, -.34, M['paint'], bevel=.03); prism([(sg*.535, zz-.01), (sg*.79, zz-.02), (sg*.775, zz+.055), (sg*.555, zz+.068)], 'B', -.36, -.325, M['hole'], bevel=.01)
        for i in range(3): box('sb', (sg*.665, -.325, zz+.005+i*.022), (.23, .008, .006), M['trim'])
    sink(B, 'S', [(-.52, .72), (.18, .60), (.10, .52), (-.52, .44)], 1.4, B.x(-.3, .58)-.09, M['hole'], both=True)
    for i in range(3): patch2(B, 'S', rrect(-.35, .535+i*.055, .32-.05*i, .014, .005), M['paint'], lift=-.015, thick=.03)
    door(M, B, -.40, .74, .24, .82, hy=-.22, hz=.735, slant=.05); 
    for sg in (-1, 1):
        prism([(-.90, .13), (1.0, .13), (1.02, .215), (-.90, .27)], 'S', sg*.88, sg*.985, M['black'], bevel=.012); mirror(M, B, sg*.82, .84, .90, sg, s=1.0, m='black'); patch(B, 'S', rrect(1.88, .40, .15, .040, .010), M['amber'], lift=.006, thick=.01, sg=sg, step=.02); patch(B, 'S', rrect(-2.00, .55, .12, .040, .010), M['tail2'], lift=.006, thick=.01, sg=sg, step=.02)
    # the wing on two struts
    yw = T+.02; prism([(-.90, 0), (.90, 0), (.86, .045), (-.86, .045)], 'B', yw-.10, yw+.32, M['paint'], bevel=.012).location = (0, 0, 1.275); prism([(-.88, 0), (.88, 0), (.88, .05), (-.88, .05)], 'B', yw-.115, yw-.075, M['black'], bevel=.008).location = (0, 0, 1.300)
    for sg in (-1, 1): prism([(yw-.13, 1.17), (yw+.34, 1.17), (yw+.30, 1.40), (yw-.10, 1.42)], 'S', sg*.895, sg*.925, M['paint'], bevel=.010); prism([(yw+.05, .90), (yw+.30, .90), (yw+.24, 1.28), (yw+.02, 1.28)], 'S', sg*.46, sg*.50, M['black'], bevel=.010)
    text('wt', '港都', (0, yw-.122, 1.325), .042, M['gold'], extrude=.003, sx=1.3) if False else None
    # the nose
    seam(B, 'T', [(0, 2.0), (.46, 1.96), (.60, 1.10), (0, 1.02)], M=M); seam(B, 'T', rrect(.52, 1.70, .34, .24, .02), M=M, closed=True); patch(B, 'F', rrect(0, .265, .86, .10, .02), M['hole'], lift=.004)
    for i in range(3): patch(B, 'F', rrect(0, .240+i*.026, .84, .006, .002), M['trim'], lift=.010)
    for sg in (-1, 1): patch(B, 'F', rrect(sg*.52, .350, .24, .042, .010), M['amber'], lift=.008, thick=.01, step=.02); patch(B, 'F', rrect(sg*.53, .268, .13, .070, .012), M['head'], lift=.008, thick=.01, step=.02)
    for y0 in (1.52, 1.30): patch(B, 'T', [(-.42, y0-.06), (0, y0+.0), (.42, y0-.06), (.42, y0-.13), (0, y0-.07), (-.42, y0-.13)], M['paint2'], lift=.004)
    screen(S, M, 1.02, .72, .70, .46, 1.12, .56, r=.022); office(S, M, B, -.28, .84, .66, .60, .715, .20, .34, .32, sw=.52, sh=.56, rec=22, floor=.24)
    axles(S, M, B, lip='black', lipr=.018); return S, M

@car('argento')
def argento():
    # the old couple's silver roadster: a long bonnet, a round tail, a picnic strapped on the back and a fox's brush on the aerial
    S = dict(L=4.45, rimCol=0xe8eaec, rim='wire', rimR=.72, interior=0xb03a2a, interior2=0x5a1c16, carpet=0x3a1410, yr=-1.20, yf=1.32, rr=.36, rf=.35, tr=.70, tf=.69, wr=.23, wf=.21, dialw=1, floor=.28, horn='chrome',
      sec=dict(zb=[(0, .46), (.06, .34), (.14, .24), (.5, .20), (.9, .22), (1, .36)],
        w=[(0, .50), (.04, .64), (.10, .755), (.20, .845), (.28, .855), (.42, .80), (.55, .775), (.70, .82), (.80, .845), (.92, .73), (1, .46)],
        zw=[(0, .60), (.27, .56), (.5, .52), (.8, .52), (1, .50)],
        zs=[(0, .70), (.06, .80), (.16, .90), (.26, .935), (.38, .86), (.50, .815), (.62, .83), (.76, .865), (.86, .81), (.94, .71), (1, .56)],
        zc=[(0, .72), (.06, .81), (.16, .885), (.30, .905), (.44, .88), (.58, .90), (.72, .875), (.86, .76), (.94, .67), (1, .55)],
        zd=[(0, .72), (.06, .81), (.16, .88), (.30, .885), (.44, .85), (.58, .865), (.72, .84), (.86, .745), (.94, .665), (1, .55)],
        wt=[(0, .30), (.06, .44), (.20, .62), (.30, .64), (.5, .60), (.8, .64), (.92, .52), (1, .28)]),
      crease={}, endc=.10, tuck=.90, shape=[flare(-1.20, .36, .030, .14, up=.018), flare(1.32, .35, .030, .14, up=.022), hump(.19, 1.20, .12, .80, .028), crease([(-.95, .66), (0, .60), (1.0, .66)], .014, .05, .05)])
    M, B = start(S); T = B.back(0, .62)
    seam(B, 'T', smoothpts([(0, -2.05), (.34, -1.98), (.50, -1.66), (.50, -1.10), (.42, -.92), (0, -.90)], 5), M=M); tube('spear', [tuple(B.hit('T', 0, y)[0]+V3((0, 0, .006))) for y in np.linspace(-2.08, -1.94, 5)], .010, M['chrome'])
    for sg in (-1, 1):
        for x, z, rr, k in ((.52, .705, .066, 'tail'), (.52, .565, .046, 'amber')): y, a = onb(B, x, z); rlamp(M, sg*x, y+.012, z, rr, k, d=.036, yaw=sg*a)
        for z in (.40,): pass
        pipe(M, sg*.13, T+.02, .335, r=.040, l=.40)
    bumper(M, B, T-.07, .475, .80, h=.105, over=(-.36, .36), wrap=.34); numberplate(M, T-.035, .625, w=.34, h=.145, frame_='chrome'); badge(M, B, 'B', 0, .775, 'SILVER FOX', .034, 'black')
    # flank: a chrome spear, a vent with three gills, a handle
    door(M, B, -.62, .44, .28, .84, r=.10, hy=-.46, hz=.70, kind='bar')
    for sg in (-1, 1):
        tube('spear', [tuple(B.hit('S', y, float(np.interp(y, [-.95, 0, 1.0], [.655, .595, .655])), sg)[0]) for y in np.linspace(-.92, .62, 24)], .0085, M['chrome']); patch(B, 'S', rrect(.80, .60, .20, .13, .03), M['hole'], lift=.003, sg=sg)
        for i in range(3): p, n = B.hit('S', .80, .560+i*.040, sg); box('gill', (p.x+sg*.010, .80, .560+i*.040), (.012, .20, .012), M['chrome'], bevel=.004)
        mirror(M, B, sg*.72, .66, .985, sg, 'round')
        y, a = onf(B, .575, .66); rlamp(M, sg*.575, y-.030, .665, .115, 'head', d=.055, sg=1, yaw=-sg*a*.4); y, a = onf(B, .56, .49); rlamp(M, sg*.56, y-.02, .49, .045, 'amber', d=.03, sg=1)
    # the nose: an oval mouth with a star in it
    y = B.front(0, .53); patch(B, 'F', oval(0, .53, .33, .105, p=2.4), M['hole'], lift=.004); 
    for i in range(9): x = -.28+i*.07; h = .10*math.sqrt(max(.05, 1-(x/.33)**2)); tube('gb', [tuple(B.hit('F', x, .53-h)[0]+V3((0, .012, 0))), tuple(B.hit('F', x, .53)[0]+V3((0, .020, 0))), tuple(B.hit('F', x, .53+h)[0]+V3((0, .016, 0)))], .0075, M['alu'], seg=5)
    tube('gr', [tuple(B.hit('F', a, b)[0]+V3((0, .008, 0))) for a, b in oval(0, .53, .34, .112, p=2.4)], .013, M['chrome'], closed=True); cyl('star', (0, y+.034, .53), .060, .02, M['black'], axis='Y', seg=28); badge(M, B, 'F', 0, .53, '★', .070, 'gold', lift=.048)
    bumper(M, B, -T+.05, .40, .76, h=.095, over=(-.30, .30), front=True, wrap=.30); seam(B, 'T', smoothpts([(0, 1.98), (.34, 1.92), (.48, 1.60), (.53, .92), (0, .84)], 5), M=M); tube('bs', [tuple(B.hit('T', 0, y)[0]+V3((0, 0, .004))) for y in np.linspace(.90, 1.98, 20)], .007, M['chrome'])
    for i in range(8): z = B.z(0, .98+i*.045); 
    screen(S, M, .60, .875, .64, .36, 1.205, .54, m='chrome', r=.015, bow=.13); office(S, M, B, -.72, .38, .57, .57, .845, -.26, .30, .34, sw=.47, sh=.44, hr=False, rec=12, wood=True, floor=.28)
    # the rack: a wicker hamper with a checked cloth, a rolled blanket
    zt = rack(M, B, (-.30, -.10, .10, .30), -1.78, -1.08, rail=.38); wk = mat('wicker', 0xc89250, rough=.7, brick=dict(c2=0xa87038, m=0x6a4420, w=.055, h=.030, ms=.005)); z = zt(-1.40); box('hamp', (0, -1.40, z+.125), (.60, .42, .23), wk, bevel=.025, seg=3); box('lid', (0, -1.40, z+.255), (.63, .45, .045), wk, bevel=.018, seg=3); ch = mat('cloth', 0xe8343a, rough=.8); cw = mat('clothw', 0xfaf6ee, rough=.8)
    for i in range(6): box('chk', (-.225+i*.09, -1.632, z+.215), (.088, .014, .075), ch if i % 2 else cw, bevel=.006)
    st = mat('strap', 0x5a2a18, rough=.5); br = mat('gold', 0xe0b04a)
    for x in (-.17, .17): box('sp', (x, -1.40, z+.13), (.040, .458, .305), st, bevel=.008); box('bk', (x, -1.636, z+.14), (.058, .012, .050), br, bevel=.004)
    o = cyl('roll', (0, -1.05, z+.10), .075, .66, mat('blanket', 0x3a6a8a, rough=.9), axis='X', seg=24, bevel=.02)
    for x in (-.2, -.02, .16): cyl('rs', (x, -1.05, z+.10), .0775, .035, cw, axis='X', seg=24)
    p, n = B.hit('T', -.60, -.98); tube('aer', [tuple(p), (-.62, -1.06, 1.30), (-.62, -1.14, 1.62)], .006, M['chrome'], seg=5); fx = mat('fox', 0x5a6072, rough=.9); fw = mat('foxw', 0xffffff, rough=.9)
    lk = [(-.62, -1.12, 1.56), (-.615, -1.26, 1.60), (-.63, -1.42, 1.545), (-.62, -1.56, 1.585)]; import crew2
    for i in range(9):
        a = i*2.4; ox, oz = math.cos(a)*.034*(i > 0), math.sin(a)*.034*(i > 0); crew2.lock(None, [(q[0]+ox*u, q[1], q[2]+oz*u) for q, u in zip(lk, (.2, .9, 1.2, 1.2))]+[(-.615+ox*2.0, -1.62-.02*(i % 3), 1.60+oz*2.0)], .050, fx, (.35, .8, 1.0, 1.0, .1)); crew2.lock(None, [(-.62+ox*.9, -1.56, 1.585+oz*.9), (-.615+ox, -1.63, 1.60+oz), (-.61+ox*.4, -1.72+.02*(i % 3), 1.61+oz*.4)], .040, fw, (.8, 1.0, .08))
    cap(M, B, .52, -1.06, .045); axles(S, M, B, R=1.10, lipr=.013, depth=.30); return S, M

@car('ballena')
def ballena():
    # the whale: square shoulders, a blower through the bonnet, pipes down the sides, rubber as wide as a door
    S = dict(L=4.85, rimCol=0xd0d4d8, rim='mag', rimR=.60, letters=1, liplit=1, interior=0xf0eadc, interior2=0x8a8478, dash=0x20283a, yr=-1.34, yf=1.46, rr=.40, rf=.35, tr=.84, tf=.82, wr=.42, wf=.28, floor=.30, dish=.45,
      sec=dict(zb=[(0, .46), (.06, .38), (.14, .27), (.5, .24), (.92, .26), (1, .36)],
        w=[(0, .92), (.05, .965), (.20, 1.02), (.30, 1.01), (.44, .935), (.60, .935), (.80, .985), (.95, .955), (1, .92)],
        zw=[(0, .74), (.24, .74), (.42, .64), (.8, .68), (1, .64)],
        zs=[(0, .975), (.05, 1.00), (.20, 1.055), (.30, 1.05), (.42, .955), (.60, .945), (.80, .965), (.95, .925), (1, .87)],
        zc=[(0, .98), (.05, 1.005), (.22, 1.03), (.42, .96), (.60, .965), (.66, .985), (.80, .975), (.95, .91), (1, .85)],
        zd=[(0, .98), (.05, 1.005), (.22, 1.025), (.42, .955), (.60, .96), (.80, .970), (.95, .91), (1, .85)],
        wt=[(0, .84), (.24, .90), (.42, .84), (.8, .87), (1, .84)]),
      rake=[.10, .09, .05, .0, -.03, -.045, -.045, -.045], crease={3: .6, 4: .5, 5: .55}, endc=.85, tuck=.95,
      shape=[flare(-1.34, .40, .035, .14), flare(1.46, .35, .025, .12), hump(0, 1.45, .34, .75, .035), crease([(-2.2, .80), (-.9, .84), (.2, .70), (2.2, .78)], .018, .06, .10)])
    M, B = start(S); yb = B.back(0, .79)
    pan = rrect(0, .795, 1.70, .245, .05); sink(B, 'B', pan, -3, yb+.06, M['gloss']); yp = yb+.05; frame(rrect(0, .795, 1.72, .262, .058), 'B', yb-.004, .013, M['chrome'])
    for i in range(3): blamp(M, rrect(.415+i*.170, .795, .140, .190, .030), yp, 'tail', d=.05, bez=.011, rim='chrome', ribs=0)
    for i in range(8): tube('gl', [(-.30, yp-.012, .705+i*.026), (.30, yp-.012, .705+i*.026)], .005, M['trim'], seg=4)
    cyl('cap', (0, yp-.035, .795), .088, .05, M['chrome'], axis='Y', seg=36, bevel=.012); cyl('capi', (0, yp-.064, .795), .058, .01, M['paint'], axis='Y', seg=30); text('c427', '427', (0, yp-.072, .795), .036, M['badge'], extrude=.004)
    bumper(M, B, yb-.075, .565, 1.035, h=.150, wrap=.46, over=()); numberplate(M, yb-.135, .560, light=False, frame_='chrome')
    for sg in (-1, 1): box('rv', (sg*.60, yb-.112, .565), (.17, .02, .055), M['rev'], bevel=.012)
    box('val', (0, yb+.26, .40), (1.62, .30, .16), M['black'], bevel=.03)
    for sg in (-1, 1): pipe(M, sg*.58, yb+.10, .345, r=.066, l=.34)
    # a duck's tail, stripes over everything, seams
    for sg in (1,): prism([(yb-.02, 1.005), (yb+.30, 1.02), (yb+.05, 1.075), (yb-.055, 1.105)], 'S', -.90, .90, M['paint'], bevel=.012)
    for x in (-.185, .185):
        for (y0, y1) in ((yb+.34, -1.14), (.86, 2.36)): patch(B, 'T', rrect(x, (y0+y1)/2, .22, abs(y1-y0), .004), M['paint2'], lift=.004)
        prism([(yb-.012, 1.012), (yb+.29, 1.027), (yb+.05, 1.083), (yb-.062, 1.112)], 'S', x-.11, x+.11, M['paint2'], bevel=.004)
    seam(B, 'T', [(0, yb+.32), (.80, yb+.32), (.80, -1.20), (0, -1.18)], M=M); door(M, B, -.70, .60, .33, .93, r=.07, hy=-.50, hz=.86, hm='chrome')
    for sg in (-1, 1):
        for i in range(3): patch(B, 'S', [(-.98-i*.075, .90), (-.945-i*.075, .90), (-.985-i*.075, .76), (-1.02-i*.075, .76)], M['hole'], lift=.004, sg=sg, step=.02)
        # four into one down each side, with a pierced guard
        for i in range(4): y0 = .98-i*.13; tube('hdr', crew_bend([(sg*.88, y0, .46), (sg*1.00, y0-.03, .42), (sg*1.03, y0-.16, .34)]), .036, M['pipe'], seg=10)
        tube('side', [(sg*1.03, .86, .335), (sg*1.03, -.78, .315), (sg*1.05, -.86, .315)], .062, M['pipe'], seg=16); cyl('sidh', (sg*1.052, -.868, .315), .046, .02, M['pipein'], axis='Y', seg=20); box('guard', (sg*1.082, .02, .345), (.016, 1.10, .085), M['alu'], bevel=.008)
        for i in range(14): box('gh', (sg*1.0915, -.46+i*.074, .345), (.004, .034, .045), M['hole'], bevel=.001)
        mirror(M, B, sg*.88, .70, 1.06, sg, s=.95, m='chrome'); tube('mould', [tuple(B.hit('S', y, .50, sg)[0]) for y in np.linspace(-.78, .9, 14)], .008, M['chrome']); badge(M, B, 'S', 1.02, .80, '427', .075, sg=sg); patch(B, 'S', rrect(2.15, .62, .14, .05, .012), M['amber'], lift=.006, thick=.01, sg=sg, step=.02)
    # the nose: four lamps in a black grille; the blower with its three mouths
    yf = B.front(0, .70); sink(B, 'F', rrect(0, .70, 1.66, .235, .05), 3, yf-.07, M['gloss']); yq = yf-.06
    for sg in (-1, 1):
        for x in (.50, .72): rlamp(M, sg*x, yq+.02, .70, .092, 'head', d=.05, sg=1)
    for i in range(6): tube('gl', [(-.38, yq+.02, .62+i*.032), (.38, yq+.02, .62+i*.032)], .006, M['chrome'], seg=4)
    frame(rrect(0, .70, 1.68, .252, .058), 'F', yf+.004, .013, M['chrome']); bumper(M, B, yf+.075, .48, 1.02, h=.135, front=True, wrap=.44)
    zb = B.z(0, 1.42); box('scb', (0, 1.42, zb+.02), (.46, .66, .06), M['black'], bevel=.02); box('blow', (0, 1.40, zb+.12), (.34, .50, .17), M['alu'], bevel=.03, seg=3)
    for i in range(7): box('rib', (0, 1.20+i*.065, zb+.21), (.33, .020, .03), M['alu'], bevel=.006)
    prism([(-.24, 0), (.24, 0), (.21, .17), (-.21, .17)], 'B', 1.24, 1.62, M['paint'], bevel=.035).location = (0, 0, zb+.235)
    for x in (-.135, 0, .135): cyl('mouth', (x, 1.615, zb+.32), .056, .03, M['hole'], axis='Y', seg=22); lathe('mr', [(.054, 0), (.062, .010), (.068, 0)], M['chrome'], seg=24, c=(x, 1.625, zb+.32)).rotation_euler = (-math.pi/2, 0, 0); cyl('mouthb', (x, 1.243, zb+.32), .045, .02, M['chrome'], axis='Y', seg=20)
    cyl('pul', (0, 1.70, zb+.05), .075, .05, M['alu'], axis='Y', seg=24)
    screen(S, M, .84, .975, .80, .46, 1.325, .70, m='chrome', r=.018, bow=.10); office(S, M, B, -1.10, .62, .77, .74, .925, .06, .38, .40, sw=.56, sh=.50, rec=14, floor=.30, hr=False, dashw=1.44)
    bench(M, -.86, .44, 1.30, .48)
    box('cool', (.36, -.66, 1.02), (.46, .32, .32), mat('coolb', 0xe8343a, rough=.4), bevel=.035, seg=3); box('cooll', (.36, -.66, 1.205), (.49, .35, .08), mat('coolw', 0xfafaf6, rough=.4), bevel=.025, seg=3); tube('coolh', [(.16, -.66, 1.21), (.18, -.66, 1.31), (.54, -.66, 1.31), (.56, -.66, 1.21)], .014, mat('coolw', 0xfafaf6), seg=8)
    # a folded parasol lying along the bench
    pr = [mat('par0', 0xffd23a, rough=.8), mat('par1', 0xfafaf6, rough=.8)]
    for i in range(6): t0, t1 = i/6, (i+1)/6; a = V3((-.58, -1.06, 1.36)); b = V3((-.22, -.60, .80)); tube('par', [tuple(a.lerp(b, t0)), tuple(a.lerp(b, t1))], .055-.004*i, pr[i % 2], seg=12)
    axles(S, M, B, lip='chrome', lipr=.012); return S, M
def crew_bend(P): import crew2; return [tuple(p) for p in crew2.bend(P, 5)]

@car('bamboo')
def bamboo():
    # the little British one: frog eyes on the bonnet, two old suitcases, a panda riding on top
    S = dict(L=3.75, rimCol=0xf0ead8, rim='steel', rimR=.64, interior=0xd8a868, interior2=0x6a4424, carpet=0x3a2a1c, yr=-1.02, yf=1.10, rr=.335, rf=.325, tr=.66, tf=.65, wr=.225, wf=.205, dialw=1, floor=.28, horn='chrome', whitewall=0, sw=.175,
      sec=dict(zb=[(0, .46), (.07, .34), (.16, .24), (.5, .20), (.88, .22), (1, .38)],
        w=[(0, .56), (.05, .70), (.12, .79), (.23, .845), (.36, .80), (.52, .765), (.66, .79), (.79, .83), (.92, .74), (1, .50)],
        zw=[(0, .60), (.27, .56), (.5, .52), (.8, .52), (1, .52)],
        zs=[(0, .72), (.06, .82), (.16, .90), (.26, .91), (.38, .83), (.50, .80), (.64, .81), (.78, .85), (.90, .79), (.96, .70), (1, .60)],
        zc=[(0, .73), (.06, .82), (.16, .875), (.28, .87), (.42, .835), (.56, .84), (.68, .845), (.82, .79), (.93, .69), (1, .58)],
        zd=[(0, .73), (.06, .82), (.16, .87), (.28, .86), (.42, .82), (.56, .825), (.68, .82), (.82, .775), (.93, .685), (1, .58)],
        wt=[(0, .38), (.06, .52), (.20, .64), (.5, .60), (.78, .64), (.92, .56), (1, .34)]),
      crease={}, endc=.12, tuck=.90, shape=[flare(-1.02, .335, .036, .13, up=.02), flare(1.10, .325, .036, .13, up=.02), hump(0, 1.05, .20, .8, .02)])
    M, B = start(S); T = B.back(0, .62)
    seam(B, 'T', smoothpts([(0, -1.76), (.36, -1.70), (.50, -1.46), (.50, -1.0), (.40, -.82), (0, -.80)], 5), M=M)
    # a cream stripe over the middle
    patch(B, 'T', rrect(0, -1.24, .30, 1.10, .004), M['paint2'], lift=.0035); patch(B, 'T', rrect(0, 1.10, .30, 1.28, .004), M['paint2'], lift=.0035)
    for sg in (-1, 1):
        for x, z, rr, k in ((.54, .745, .070, 'tail'), (.54, .600, .048, 'amber')): y, a = onb(B, x, z); rlamp(M, sg*x, y+.010, z, rr, k, d=.040, yaw=sg*a, rw=.20)
        # half bumpers wrapped round the corners
        o = bumper(M, B, T-.045, .48, .74, h=.090, wrap=.32, over=())
    for sg in (-1, 1): box('over', (sg*.34, T-.075, .50), (.075, .085, .20), M['chrome'], bevel=.032, seg=4)
    numberplate(M, T-.030, .640, w=.34, h=.145, frame_='chrome'); pipe(M, -.42, T+.02, .335, r=.042, l=.34); badge(M, B, 'B', 0, .785, 'BAMBOO', .036, 'black')
    door(M, B, -.52, .36, .28, .80, r=.10, hy=-.36, hz=.70, kind='bar')
    for sg in (-1, 1):
        mirror(M, B, sg*.70, .52, .96, sg, 'round', s=.9); tube('sp', [tuple(B.hit('S', y, .575, sg)[0]) for y in np.linspace(-.66, .72, 14)], .008, M['chrome'])
        tube('hoop', crew_bend([(sg*.47, -.60, .82), (sg*.465, -.61, .94), (sg*.40, -.615, 1.0), (sg*.21, -.615, 1.0), (sg*.145, -.61, .94), (sg*.14, -.60, .82)]), .020, M['chrome'], seg=10)
        # the frog's eyes, standing up out of the bonnet
        zz = B.z(sg*.40, 1.42); q = sphere('pod', (sg*.40, 1.34, zz+.035), (.145, .24, .135), M['paint'], seg=36, rings=20); rlamp(M, sg*.40, 1.560, zz+.050, .118, 'head', d=.050, sg=1, rw=.14); y, a = onf(B, .52, .53); rlamp(M, sg*.52, y-.01, .53, .045, 'amber', d=.03, sg=1)
    # a smiling mouth
    mth = smoothpts([(-.36, .60), (-.20, .555), (0, .54), (.20, .555), (.36, .60)], 5)+smoothpts([(.36, .60), (.30, .485), (.14, .435), (0, .425), (-.14, .435), (-.30, .485), (-.36, .60)], 5)[1:-1]
    patch(B, 'F', mth, M['hole'], lift=.004); tube('gr', [tuple(B.hit('F', a, b)[0]+V3((0, .008, 0))) for a, b in mth], .012, M['chrome'], closed=True)
    for i in range(9): x = -.28+i*.07; tube('gb', [tuple(B.hit('F', x, z)[0]+V3((0, .014, 0))) for z in np.linspace(.455+.35*x*x, .545+.42*x*x, 4)], .0065, M['alu'], seg=5)
    bumper(M, B, B.front(0, .40)+.05, .36, .70, h=.085, over=(-.26, .26), front=True, wrap=.26); seam(B, 'T', smoothpts([(0, 1.74), (.20, 1.72), (.26, 1.60), (.27, .80), (.20, .74), (0, .72)], 4), M=M)
    for i in (0, 1): tube('belt', [tuple(B.hit('T', x, .98+i*.44)[0]+V3((0, 0, .006))) for x in np.linspace(-.30, .30, 12)], .014, mat('strap', 0x5a2a18), seg=6)
    screen(S, M, .52, .835, .60, .34, 1.150, .52, m='chrome', r=.015, bow=.08); office(S, M, B, -.62, .36, .56, .55, .800, -.18, .295, .33, sw=.45, sh=.42, hr=False, rec=8, wood=True)
    # the rack with two cases and the panda
    zt = rack(M, B, (-.30, 0, .30), -1.56, -.86, rail=.38); z = zt(-1.21); l1 = mat('lea1', 0xa05a2a, rough=.45); l2 = mat('lea2', 0xdcae6a, rough=.5); br = mat('gold', 0xe0b04a); st = mat('strap', 0x5a2a18, rough=.5); cn = mat('corner', 0x6a3818, rough=.5)
    box('c1', (0, -1.20, z+.085), (.70, .46, .145), l1, bevel=.030, seg=4); box('c1s', (0, -1.20, z+.085), (.705, .465, .012), cn); box('c2', (0, -1.18, z+.207), (.44, .36, .100), l2, bevel=.024, seg=4); box('c2s', (0, -1.18, z+.207), (.445, .365, .010), cn)
    for x in (-.22, .22): box('sb', (x, -1.20, z+.087), (.045, .476, .160), st, bevel=.006); box('bk', (x, -1.442, z+.090), (.060, .012, .055), br, bevel=.004)
    for x in (-.12, .12): box('sb2', (x-.0, -1.18, z+.207), (.032, .374, .112), cn, bevel=.005)
    tube('hnd', [(-.09, -1.438, z+.10), (-.08, -1.470, z+.112), (.08, -1.470, z+.112), (.09, -1.438, z+.10)], .012, st, seg=6); cols = [0xe8343a, 0x2a8ad0, 0xffd23a, 0x3aa85a]
    for i, (x, dz) in enumerate(((-.31, .10), (.31, .05), (.12, .11), (-.10, .04))): cyl('stk', (x, -1.434, z+.02+dz), .030, .006, mat(f'stk{i}', cols[i], rough=.6), axis='Y', seg=18)
    pw = mat('panw', 0xfafaf6, rough=.9); pk = mat('pank', 0x22222a, rough=.9); px, py, pz = .0, -1.16, z+.255
    sphere('pb', (px, py, pz+.085), (.105, .090, .110), pw); lathe('pbd', [(.100, .09), (.112, .125), (.085, .165)], pk, seg=28, c=(px, py, pz)); sphere('ph', (px, py, pz+.245), (.105, .092, .092), pw, seg=26, rings=18)
    for sg in (-1, 1):
        sphere('pe', (px+sg*.080, py, pz+.325), .036, pk); sphere('peye', (px+sg*.038, py-.080, pz+.255), (.026, .016, .030), pk, seg=14, rings=10); sphere('peyf', (px+sg*.038, py+.080, pz+.255), (.026, .016, .030), pk, seg=14, rings=10); sphere('gl', (px+sg*.036, py-.094, pz+.262), .007, pw, seg=8, rings=6); limb_(pk, (px+sg*.09, py-.02, pz+.135), (px+sg*.135, py-.085, pz+.075), .034); limb_(pk, (px+sg*.05, py-.04, pz+.035), (px+sg*.085, py-.135, pz+.030), .040)
    sphere('pn', (px, py-.092, pz+.228), (.014, .010, .010), pk, seg=10, rings=6)
    cap(M, B, .50, -.98, .042); axles(S, M, B, R=1.10, lipr=.013, depth=.30); return S, M
def limb_(m, a, b, r): return tube('limb', [a, b], r, m, seg=12, taper=[1, .9])

@car('blanco')
def blanco():
    # the surfers' little one: sleepy round lamps up on their lids, a wave down each side, two boards on the back
    S = dict(L=3.90, rimCol=0xe4e6ea, rim='split', rimR=.66, interior=0x3a3a44, interior2=0x1c1c22, yr=-1.07, yf=1.16, rr=.335, rf=.325, tr=.715, tf=.705, wr=.26, wf=.235, floor=.26, caliper=0x18a8c0, coam='black',
      sec=dict(zb=[(0, .40), (.06, .30), (.14, .22), (.5, .18), (.9, .20), (1, .30)],
        w=[(0, .68), (.04, .78), (.12, .845), (.23, .885), (.38, .845), (.55, .83), (.78, .875), (.92, .82), (1, .64)],
        zw=[(0, .60), (.27, .56), (.5, .52), (.8, .50), (1, .46)],
        zs=[(0, .82), (.06, .885), (.20, .925), (.30, .905), (.42, .85), (.55, .825), (.70, .82), (.82, .79), (.92, .69), (1, .53)],
        zc=[(0, .82), (.06, .885), (.20, .915), (.34, .895), (.48, .86), (.58, .845), (.70, .81), (.84, .73), (.94, .62), (1, .50)],
        zd=[(0, .82), (.06, .885), (.20, .91), (.34, .885), (.48, .85), (.58, .835), (.70, .795), (.84, .72), (.94, .615), (1, .50)],
        wt=[(0, .56), (.06, .67), (.20, .74), (.5, .68), (.8, .70), (.92, .63), (1, .48)]),
      crease={}, endc=.20, tuck=.92, shape=[flare(-1.07, .335, .032, .13, up=.012), flare(1.16, .325, .032, .13, up=.015), hump(0, 1.05, .28, .7, .015), crease([(-1.8, .70), (0, .66), (1.6, .62)], .010, .05, .06)])
    M, B = start(S); T = B.back(0, .60)
    for sg in (-1, 1):
        # wide oval lamps set into the corners: red with an amber iris and a white pupil
        P = oval(.545, .735, .185, .085, n=36, p=2.3); patch(B, 'B', [(sg*a, b) for a, b in P], M['tail'], lift=.012, thick=.02, step=.022); tube('lr', [tuple(sum(B.hit('B', sg*a, b), V3())) if False else tuple(B.hit('B', sg*a, b)[0]+B.hit('B', sg*a, b)[1]*.010) for a, b in oval(.545, .735, .192, .092, n=36, p=2.3)], .010, M['black'], closed=True)
        patch(B, 'B', [(sg*a, b) for a, b in oval(.50, .735, .062, .062, n=24)], M['amber'], lift=.022, thick=.01, step=.02); patch(B, 'B', [(sg*a, b) for a, b in oval(.625, .745, .060, .040, n=24)], M['tailc'], lift=.022, thick=.01, step=.02); patch(B, 'B', [(sg*a, b) for a, b in oval(.425, .735, .026, .036, n=18)], M['rev'], lift=.022, thick=.01, step=.018)
        patch(B, 'S', rrect(-1.66, .56, .13, .040, .014), M['tail2'], lift=.006, thick=.01, sg=sg, step=.02); patch(B, 'S', rrect(1.62, .53, .13, .040, .014), M['amber'], lift=.006, thick=.01, sg=sg, step=.02); mirror(M, B, sg*.80, .60, .945, sg, s=1.0)
        # pop-up lamps, open
        zz = B.z(sg*.50, 1.46); box('lid', (sg*.50, 1.395, zz+.095), (.30, .10, .23), M['paint'], bevel=.035, seg=4, rot=(.10, 0, 0)); box('lidin', (sg*.50, 1.455, zz+.085), (.26, .03, .18), M['black'], bevel=.02); rlamp(M, sg*.50, 1.475, zz+.090, .076, 'head', d=.035, sg=1, rw=.10); seam(B, 'T', rrect(sg*.50, 1.53, .32, .25, .04), M=M, closed=True, both=False)
        y, a = onf(B, .50, .47); patch(B, 'F', [(sg*x, z) for x, z in rrect(.50, .475, .22, .070, .030)], M['amber'], lift=.008, thick=.01, step=.02)
        # the wave: a swell of the second colour breaking toward the tail
        top = smoothpts([(.74, .56), (.30, .52), (-.15, .56), (-.55, .70), (-.90, .815), (-1.22, .855), (-1.56, .850)], 6); bot = smoothpts([(-1.64, .815), (-1.40, .795), (-1.10, .755), (-.80, .690), (-.66, .52), (-.40, .43), (.0, .37), (.40, .37), (.76, .46)], 6); patch(B, 'S', top+bot, M['wave'] if 'wave' in M else mat('wave', 0x18b0c8, rough=.3, coat=1), lift=.0035, sg=sg, step=.03)
        for (y0, z0, r0) in ((-1.70, .860, .018), (-1.77, .825, .012), (-1.62, .895, .011)): patch(B, 'S', oval(y0, z0-.02, r0, r0, n=14), mat('wave', 0x18b0c8), lift=.004, sg=sg, step=.012)
    seam(B, 'T', smoothpts([(0, -1.82), (.48, -1.78), (.58, -1.66), (.58, -1.02), (.50, -.90), (0, -.88)], 4), M=M); seam(B, 'B', [(-.84, .585), (.84, .585)], M=M, both=False)
    sink(B, 'B', rrect(0, .485, .48, .165, .035), -3, B.back(0, .48)+.04, M['black']); numberplate(M, B.back(0, .48)+.028, .485, w=.36, h=.135); patch(B, 'B', rrect(0, .838, .30, .026, .010), M['tail'], lift=.006, thick=.01, step=.02); badge(M, B, 'B', 0, .735, 'NAMI', .058, 'wave' if 'wave' in M else 'black', lift=.008)
    box('val', (0, T+.26, .32), (1.10, .24, .12), M['black'], bevel=.03); pipe(M, .44, T+.10, .325, r=.052, l=.26); pipe(M, .325, T+.10, .325, r=.052, l=.26)
    door(M, B, -.54, .46, .27, .84, r=.09, hy=-.36, hz=.765, hm='chrome'); seam(B, 'T', smoothpts([(0, 1.80), (.52, 1.74), (.64, 1.60), (.66, .86), (.58, .74), (0, .70)], 4), M=M)
    mth = oval(0, .375, .34, .070, n=32, p=2.6); patch(B, 'F', mth, M['hole'], lift=.004); badge(M, B, 'F', 0, .57, 'N', .050, 'black')
    for i in range(3): tube('gb', [tuple(B.hit('F', x, .345+i*.03)[0]+V3((0, .008, 0))) for x in np.linspace(-.30, .30, 8)], .005, M['trim'], seg=4)
    screen(S, M, .66, .835, .66, .36, 1.170, .57, r=.020, bow=.09); office(S, M, B, -.62, .48, .61, .59, .800, -.10, .32, .32, sw=.48, sh=.44, rec=14, floor=.26)
    tube('hoop', crew_bend([(-.60, -.60, .86), (-.585, -.61, .97), (-.50, -.615, 1.02), (.50, -.615, 1.02), (.585, -.61, .97), (.60, -.60, .86)]), .022, M['black'], seg=10)
    # the rack and the two boards, noses astern
    zt = rack(M, B, (-.36, .36), -1.66, -.98, rail=.46, up=.075, m='black', r=.013); z = zt(-1.32)
    def board(zz, base, trims, x, rz, L2=1.72, W=.25):
        n = 34; m = 10; V = []; F = []
        wd = lambda u: W*(math.sin(math.pi*min(1, max(0, u))**.86)**.62)
        rk = lambda u: .16*max(0, (.30-u)/.30)**2.2+.05*max(0, (u-.75)/.25)**2
        for i in range(n):
            u = i/(n-1); w = max(.004, wd(u)); y = -L2*.56+L2*u
            for j in range(m): a = 2*math.pi*j/m; V.append((math.cos(a)*w, y, rk(u)+math.sin(a)*.030*min(1, w/.08)))
        for i in range(n-1):
            for j in range(m): F.append((i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j))
        e = empty('bd', (x, -1.43, zz)); e.rotation_euler = (.02, 0, rz); mesh_obj('board', V, F, base, smooth=True, parent=e)
        for (a, b, mm) in trims:       # stripes along the deck and underneath
            for s in (1, -1):
                V = []; F = []
                for i in range(2, n-2): u = i/(n-1); w = wd(u); y = -L2*.56+L2*u; k0, k1 = a, b; V += [(k0*w, y, rk(u)+s*(.0315*math.sqrt(max(0, 1-k0*k0))+.0015)), (k1*w, y, rk(u)+s*(.0315*math.sqrt(max(0, 1-k1*k1))+.0015))]
                q = (n-4); F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(q-1)]; mesh_obj('bst', V, F if s > 0 else [f[::-1] for f in F], mm, smooth=True, parent=e)
    yl, cr_, aq, wh, co = mat('bdy', 0xffcf33, rough=.15, coat=1), mat('bdr', 0xf0503a, rough=.2, coat=1), mat('bda', 0x2cc4d4, rough=.15, coat=1), mat('bdw', 0xfffaf0, rough=.15, coat=1), mat('bdo', 0xff8a2a, rough=.2, coat=1)
    board(z+.045, yl, [(-.72, -.50, cr_), (.50, .72, cr_), (-.06, .06, wh)], -.03, .05); board(z+.115, aq, [(-.55, -.15, wh), (.15, .55, co)], .05, -.07, 1.62, .235)
    for y in (-1.60, -1.04): tube('tie', crew_bend([(-.34, y, z+.0), (-.31, y, z+.10), (0, y, z+.165), (.33, y, z+.10), (.36, y, z+.0)]), .012, mat('tie', 0x22222a), seg=6)
    axles(S, M, B, lipr=.013); return S, M

@car('adler')
def adler():
    # the black turbo: hips like a boxer, a whale's tail, one bar of light from wing to wing, a beacon stuck on in a hurry
    S = dict(L=4.25, rimCol=0xd0d4da, rimDark=0x14141a, rim='split', rimR=.66, interior=0xc07a44, interior2=0x5a3018, yr=-1.08, yf=1.22, rr=.365, rf=.335, tr=.83, tf=.755, wr=.38, wf=.25, floor=.26, caliper=0xf2c21a, liplit=1,
      sec=dict(zb=[(0, .42), (.06, .32), (.14, .22), (.5, .18), (.9, .20), (1, .32)],
        w=[(0, .70), (.04, .82), (.10, .915), (.20, .985), (.28, .985), (.40, .90), (.55, .865), (.76, .905), (.90, .83), (1, .60)],
        zw=[(0, .60), (.27, .62), (.5, .54), (.8, .52), (1, .48)],
        zs=[(0, .70), (.05, .79), (.13, .89), (.24, .975), (.32, .965), (.42, .90), (.54, .86), (.66, .86), (.79, .885), (.89, .81), (.95, .71), (1, .58)],
        zc=[(0, .70), (.05, .785), (.13, .865), (.24, .925), (.36, .93), (.48, .90), (.58, .87), (.68, .82), (.82, .71), (.93, .60), (1, .50)],
        zd=[(0, .70), (.05, .785), (.13, .865), (.24, .925), (.36, .92), (.48, .885), (.58, .855), (.68, .805), (.82, .705), (.93, .60), (1, .50)],
        wt=[(0, .54), (.05, .66), (.20, .79), (.30, .78), (.5, .68), (.78, .71), (.90, .64), (1, .44)]),
      crease={}, endc=.16, tuck=.90, shape=[flare(-1.08, .365, .045, .15, up=.025), flare(1.22, .335, .034, .14, up=.022)])
    M, B = start(S)
    # the bar of light, a dozen panes following the curve of the tail
    z0, z1 = .605, .715; xs = np.linspace(-.80, .80, 15)
    patch(B, 'B', rrect(0, (z0+z1)/2, 1.66, z1-z0+.030, .03), M['black'], lift=.004)
    for i in range(14):
        a, b = xs[i]+.005, xs[i+1]-.005; k = 'amber' if i in (1, 12) else 'tailc' if i in (3, 10) else 'tail' if i in (0, 2, 11, 13) else 'tail2'; patch(B, 'B', [(a, z0), (b, z0), (b, z1), (a, z1)], M[k], lift=.016, thick=.012, step=.025)
    for i in range(1, 4): tube('rib', [tuple(B.hit('B', x, z0+(z1-z0)*i/4)[0]+B.hit('B', x, z0+(z1-z0)*i/4)[1]*.018) for x in np.linspace(-.79, .79, 26)], .0028, M['black'], seg=4)
    text('nm', 'ADLER', (0, B.back(0, .66)-.034, .660), .066, M['badge'], extrude=.003, sx=1.7)
    # the rubbered bumper with its two horns
    pts = [tuple(B.hit('B', x, .50)[0]+V3((0, -.035, 0))) for x in np.linspace(-.80, .80, 21)]; V = []; F = []; pr = [(-.055, .03), (-.05, -.02), (.0, -.032), (.045, -.02), (.055, .03)]
    for p in pts: V += [(p[0]*1.02, p[1]+d, p[2]+dz) for dz, d in pr]
    for i in range(20):
        for j in range(4): F.append((i*5+j, i*5+j+1, (i+1)*5+j+1, (i+1)*5+j))
    mesh_obj('rubb', V, F, M['paint'], smooth=True); tube('rubl', [(p[0]*1.02, p[1]-.034, p[2]) for p in pts], .014, M['black'], seg=6)
    for sg in (-1, 1): box('horn', (sg*.335, B.back(.33, .50)-.075, .515), (.095, .11, .21), M['black'], bevel=.034, seg=4); 
    numberplate(M, B.back(0, .50)-.090, .500, w=.36, h=.145)
    box('val', (0, B.back(0, .45)+.24, .33), (1.30, .26, .13), M['black'], bevel=.03)
    for sg in (-1, 1): pipe(M, sg*.55, B.back(.5, .45)+.06, .325, r=.064, l=.28)
    # the whale's tail with its rubber lip and grille
    zt = .93; v = smoothpts([(-.62, -1.28), (-.72, -1.52), (-.86, -1.86), (-.84, -2.02), (-.70, -2.10), (0, -2.13), (.70, -2.10), (.84, -2.02), (.86, -1.86), (.72, -1.52), (.62, -1.28)], 5); zf = lambda y: .905+.20*sm(-1.25, -2.12, y)
    n = len(v); V = [(x, y, zf(y)) for x, y in v]+[(x*.90, y*.985, zf(y)-.075) for x, y in v]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]; o = mesh_obj('whale', V, F, M['paint'], smooth=False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); mod(o, 'BEVEL', width=.012, segments=3, limit_method='ANGLE', angle_limit=.6)
    tube('rub', [(x*1.01, y-.006, zf(y)+.010) for x, y in v[4:-4]], .026, M['black'], seg=10); prism([(-.56, .66), (.56, .66), (.48, .90), (-.48, .90)], 'B', -1.86, -1.46, M['paint'], bevel=.02) if False else None
    for i in range(9): y = -1.44-i*.060; box('gl', (0, y, zf(y)+.008), (.86+i*.02, .026, .012), M['black'], rot=(-.30, 0, 0))
    seam(B, 'T', smoothpts([(0, -1.98), (.50, -1.90), (.60, -1.70), (.60, -1.10), (.50, -.98), (0, -.96)], 4), M=M)
    # flank: door, gills on the hips, a script
    door(M, B, -.50, .56, .27, .90, r=.08, hy=-.34, hz=.775); pz = [.86, .87, .88]
    for i in range(4): patch2(B, 'S', rrect(-.635+i*.012, .56+i*.058, .15, .026, .010), M['hole'], lift=.004, step=.02)
    for sg in (-1, 1):
        mirror(M, B, sg*.84, .72, 1.00, sg); y, a = onf(B, .60, .72); q = sphere('eye', (sg*.60, y-.13, .725), (.150, .165, .150), M['paint'], seg=36, rings=20); rlamp(M, sg*.60, y+.050, .735, .118, 'head', d=.050, sg=1, tilt=.12, rw=.12); patch(B, 'F', [(sg*x, z) for x, z in rrect(.52, .47, .24, .065, .02)], M['amber'], lift=.008, thick=.01, step=.02); patch(B, 'S', rrect(1.74, .56, .10, .035, .012), M['amber'], lift=.006, thick=.01, sg=sg, step=.02)
        badge(M, B, 'S', .02, .40, 'TURBO', .075, sg=sg)
    seam(B, 'T', smoothpts([(0, 1.92), (.36, 1.84), (.44, 1.60), (.52, .98), (0, .90)], 4), M=M); patch(B, 'F', rrect(0, .36, .80, .075, .02), M['hole'], lift=.004); badge(M, B, 'F', 0, .60, 'A', .055, 'gold'); seam(B, 'F', [(-.8, .42), (.8, .42)], M=M, both=False)
    screen(S, M, .84, .875, .73, .50, 1.225, .60, r=.021, bow=.11); office(S, M, B, -.52, .62, .68, .65, .850, .02, .34, .35, sw=.52, sh=.54, rec=14)
    # the folded roof lying behind, the beacon
    box('soft', (0, -.66, .955), (1.20, .22, .085), mat('soft', 0x3a2a22, rough=.95), bevel=.038, seg=4); 
    for x in (-.36, .36): box('sst', (x, -.66, .965), (.035, .232, .092), M['black'], bevel=.008)
    zb = B.z(-.40, -.90); cyl('bb', (-.40, -.90, zb+.012), .075, .035, M['black'], seg=28, bevel=.006); lathe('bc', [(.062, .0), (.066, .07), (.050, .125), (.020, .140), (0, .142)], M['tail'], seg=28, c=(-.40, -.90, zb+.028)); lathe('bi', [(.022, .02), (.022, .10), (0, .11)], M['tailc'], seg=14, c=(-.40, -.90, zb+.03)); lathe('br', [(.066, 0), (.074, .010), (.066, .020)], M['chrome'], seg=28, c=(-.40, -.90, zb+.022))
    axles(S, M, B, lipr=.014); return S, M

@car('raiden')
def raiden():
    # tomorrow's racer: a jet's tail with a burning ring in it, two shark fins, light running down every edge, no windscreen at all
    S = dict(L=4.55, rimCol=0x3a3a4c, rimDark=0x14141e, rim='turbine', rimR=.74, interior=0x3a3a58, interior2=0x1a1a28, dash=0x14141e, yr=-1.25, yf=1.36, rr=.375, rf=.335, tr=.84, tf=.79, wr=.40, wf=.27, floor=.22, caliper=0x3af0ff, radn=1, coam='black', dish=.12,
      sec=dict(zb=[(0, .46), (.06, .36), (.14, .18), (.5, .12), (.92, .13), (1, .19)],
        w=[(0, .84), (.06, .93), (.20, 1.01), (.32, .985), (.46, .88), (.60, .85), (.78, .94), (.90, .87), (1, .60)],
        zw=[(0, .70), (.30, .60), (.6, .42), (.85, .38), (1, .29)],
        zs=[(0, .96), (.10, .99), (.26, .98), (.42, .85), (.58, .755), (.70, .765), (.80, .745), (.91, .58), (1, .34)],
        zc=[(0, .82), (.10, .87), (.28, .92), (.42, .885), (.58, .765), (.74, .64), (.88, .48), (1, .31)],
        zd=[(0, .84), (.10, .89), (.28, .91), (.42, .86), (.58, .735), (.74, .635), (.84, .57), (.92, .46), (1, .31)],
        wt=[(0, .76), (.24, .81), (.5, .70), (.78, .75), (.92, .67), (1, .44)]),
      rake=[.40, .36, .22, .0, .02, .12, .12, .12], crease={3: .9, 4: .8, 5: .9, 6: .3}, endc=.95, tuck=.92, shape=[flare(-1.25, .375, .028, .10), flare(1.36, .335, .028, .10)])
    M, B = start(S); T = B.back(0, .72); hot = mat('hot', 0xffb84a, emit=0xffb84a, estr=1); hot2 = mat('hot2', 0xfff4c8, emit=0xfff4c8, estr=1); vio = mat('jet', 0x5a5e76, rough=.3, metal=.9)
    mask = [(-.76, .875), (.76, .875), (.83, .70), (.62, .60), (-.62, .60), (-.83, .70)]; sink(B, 'B', mask, -3, B.back(0, .74)+.07, M['gloss']); yp = B.back(0, .74)+.05
    # one bar of light, arrows running outward from the ring
    blamp(M, rrect(0, .842, 1.44, .030, .012), yp, 'tail', d=.03, bez=.004, both=False, bright=False)
    for sg in (1, -1):
        for i in range(4):
            a = .285+i*.125; P = [(sg*(a+dx), z) for dx, z in ((0, .640), (.060, .640), (.115, .728), (.060, .812), (0, .812), (.055, .728))]; prism(P if sg > 0 else P[::-1], 'B', yp-.035, yp+.02, M['tail' if i else 'tailc'], bevel=.004)
    # the ring: a nacelle, blades, a glowing throat
    zt, yt = .640, yp-.02
    lathe('nac', [(.190, .10), (.222, .02), (.226, -.10), (.212, -.15), (.196, -.155), (.186, -.13), (.180, .10)], vio, seg=56, c=(0, yt, zt)).rotation_euler = (-math.pi/2, 0, 0)
    for (r0, r1, yy, m) in ((.186, .150, -.035, M['hole']), (.150, .118, -.045, M['neon']), (.118, .078, -.050, hot), (.078, .0, -.058, hot2)): lathe('thr', [(r0, 0), (r1, 0)] if r1 else [(r0, 0), (0, 0)], m, seg=48, c=(0, yt+yy, zt)).rotation_euler = (math.pi/2, 0, 0)
    for i in range(14):
        a = i*2*math.pi/14; b = box('vane', (math.cos(a)*.150, yt-.085, zt+math.sin(a)*.150), (.074, .05, .010), vio); b.rotation_euler = (0, -a, .0)
    lathe('nr', [(.224, -.004), (.236, .006), (.224, .016)], M['neon'], seg=56, c=(0, yt-.060, zt)).rotation_euler = (math.pi/2, 0, 0)
    # fins like a shark's, edged in light
    for sg in (-1, 1):
        P = smoothpts([(-1.08, .93), (-1.45, 1.05), (-1.85, 1.24), (-2.30, 1.52)], 6)+smoothpts([(-2.36, 1.50), (-2.22, 1.22), (-2.12, .92)], 6); o = prism(P, 'S', sg*.735, sg*.790, M['paint'], bevel=.014)
        tube('fl', [(sg*.763, a-.004, b+.012) for a, b in smoothpts([(-1.12, .945), (-1.45, 1.055), (-1.85, 1.245), (-2.30, 1.525)], 6)], .013, M['neon'], seg=8); prism([(-1.62, 1.02), (-1.98, 1.17), (-2.02, 1.04), (-1.70, .97)], 'S', sg*.728, sg*.797, M['black'], bevel=.006)
        text('num', '93', (sg*.802, -2.08, 1.17), .085, M['neon'], rot=(math.pi/2, 0, sg*math.pi/2), extrude=.002)
        tube('side', [tuple(B.hit('S', y, float(np.interp(y, [-.80, .0, .95], [.40, .345, .36])), sg)[0]+V3((sg*.004, 0, 0))) for y in np.linspace(-.78, .92, 22)], .013, M['neon'], seg=8)
        sink(B, 'S', [(-.42, .80), (.10, .67), (.05, .56), (-.42, .56)], 1.4*sg if False else 1.4, B.x(-.2, .68)-.10, M['hole']) if sg > 0 else None
        if sg < 0: P = [(-.42, .80), (.10, .67), (.05, .56), (-.42, .56)]; t = prism(P, 'S', -1.4, -(B.x(-.2, .68)-.10), M['hole']); cut(B.o, t, M['hole'])
        for i in range(3): patch(B, 'S', rrect(-.28, .605+i*.055, .26-.04*i, .012, .004), M['neon'], lift=-.02, thick=.02, sg=sg, step=.03)
        louvres(M, B, sg*.40, -1.86, -1.08, 6, .28, both=False, h=.07); mirror(M, B, sg*.74, .80, .845, sg, s=.72, m='black')
        patch(B, 'F', [(sg*x, z) for x, z in ((.16, .335), (.52, .395), (.50, .355), (.18, .305))], M['neon'], lift=.008, thick=.01, step=.02); box('can', (sg*.72, 2.06, .24), (.34, .26, .018), M['black'], bevel=.006, rot=(-.10, 0, -sg*.25)); prism([(1.92, .19), (2.20, .19), (2.18, .30), (1.98, .34)], 'S', sg*.885, sg*.900, M['black'], bevel=.004)
        prism([(-.86, .11), (1.02, .11), (1.02, .20), (-.86, .24)], 'S', sg*.86, sg*.965, M['black'], bevel=.012)
    # the light down its spine
    for (y0, y1) in ((-2.02, -.62), (1.04, 2.14)): tube('spine', [tuple(B.hit('T', 0, y)[0]+V3((0, 0, .006))) for y in np.linspace(y0, y1, 24)], .017, M['neon'], seg=8)
    for w in (.09,): 
        for (y0, y1) in ((-2.0, -.64), (1.06, 2.08)): seam(B, 'T', [(w, y0), (w, y1)], M=M)
    seam(B, 'T', [(.62, 1.0), (.50, 1.55), (.30, 2.0)], M=M); door(M, B, -.44, .70, .23, .84, r=.05, slant=.10, handle_=False)
    # a deep diffuser with lit edges, the plate hung in it
    prism([(-.70, .44), (.70, .44), (.60, .16), (-.60, .16)], 'B', T+.22, T+.60, M['black'], bevel=.012)
    for i in range(7): x = -.57+i*.19; prism([(T+.10, .40), (T+.55, .40), (T+.55, .14), (T+.22, .14)], 'S', x-.008, x+.008, M['trim']); tube('dl', [(x, T+.10, .39), (x, T+.215, .15)], .006, M['neon'], seg=5)
    numberplate(M, T+.085, .315, w=.34, h=.125, light=False); REC['pipes'] = [(-.08, yt-.16, zt), (.08, yt-.16, zt)]
    # a low deflector instead of a screen
    V = []; F = []; n = 17
    for i in range(n): t = -1+2*i/(n-1); b = 1-t*t; V += [(.60*t, .86+.16*b, B.z(.60*t, min(1.0, .88+.14*b))-.02), (.54*t, .70+.14*b, .905+.02*b)]
    for i in range(n-1): F.append((2*i, 2*i+2, 2*i+3, 2*i+1))
    o = mesh_obj('defl', V, F, M['gloss'], smooth=True); mod(o, 'SOLIDIFY', thickness=.012); tube('dfl', [V[2*i+1] for i in range(n)], .011, M['neon'], seg=6)
    office(S, M, B, -.40, .72, .61, .56, .700, .12, .32, .27, sw=.50, sh=.58, rec=20, floor=.22); axles(S, M, B, lip='black', lipr=.016); return S, M

@car('arancia')
def arancia():
    # number 7: a round little racer from the sixties, a fairing behind the driver's head, a fat pipe down one side, leather straps
    S = dict(L=4.0, rimCol=0xe8eaec, rim='wire', rimR=.70, interior=0x8a4a26, interior2=0x3a2012, yr=-1.10, yf=1.18, rr=.355, rf=.34, tr=.725, tf=.71, wr=.27, wf=.23, dialw=1, floor=.24, horn='chrome', spinner=3,
      sec=dict(zb=[(0, .46), (.06, .34), (.14, .22), (.5, .16), (.9, .19), (1, .34)],
        w=[(0, .52), (.04, .65), (.10, .765), (.19, .87), (.27, .885), (.40, .80), (.54, .775), (.70, .855), (.79, .885), (.91, .76), (1, .46)],
        zw=[(0, .60), (.27, .56), (.5, .50), (.8, .52), (1, .46)],
        zs=[(0, .66), (.05, .76), (.13, .875), (.23, .945), (.31, .915), (.42, .79), (.54, .735), (.66, .81), (.78, .905), (.87, .82), (.94, .69), (1, .52)],
        zc=[(0, .64), (.06, .72), (.18, .785), (.34, .81), (.50, .79), (.64, .765), (.78, .70), (.90, .60), (1, .48)],
        zd=[(0, .65), (.06, .725), (.18, .785), (.34, .79), (.50, .755), (.64, .75), (.78, .70), (.90, .60), (1, .48)],
        wt=[(0, .34), (.06, .48), (.22, .66), (.5, .60), (.79, .66), (.91, .55), (1, .30)]),
      crease={}, endc=.08, tuck=.88, shape=[flare(-1.10, .355, .036, .14, up=.03), flare(1.18, .34, .036, .14, up=.03)])
    M, B = start(S); T = B.back(0, .60); st = mat('strap', 0x6a3a1c, rough=.5); num = mat('num', 0x16161c, rough=.5)
    # stripe and roundels
    patch(B, 'T', rrect(.14, -1.22, .30, 1.26, .004), M['paint2'], lift=.0035); patch(B, 'T', rrect(0, 1.26, .34, 1.30, .004), M['paint2'], lift=.0035)
    def rnd(k, a, b, r, sg=1): patch(B, k, oval(a, b, r, r, n=36), M['paint2'], lift=.007, sg=sg)
    for sg in (-1, 1): rnd('S', -.10, .52, .205, sg); badge(M, B, 'S', -.10, .515, '7', .27, 'black', sg=sg, lift=.012)
    rnd('T', .14, -1.42, .185); p, n = B.hit('T', .14, -1.42); t = text('n7', '7', p+n*.012, .24, num, rot=(math.atan2(-n.y, n.z), 0, 0)); rnd('T', 0, 1.42, .20); p, n = B.hit('T', 0, 1.42); t = text('n7', '7', p+n*.012, .25, num, rot=(math.atan2(-n.y, n.z), 0, math.pi))
    seam(B, 'T', smoothpts([(-.06, -1.92), (-.44, -1.80), (-.58, -1.50), (-.58, -.96), (-.50, -.86)], 5), M=M, both=False); seam(B, 'T', smoothpts([(-.06, -1.92), (.44, -1.80), (.58, -1.50), (.58, -.96), (.50, -.66)], 5), M=M, both=False); seam(B, 'T', smoothpts([(0, 1.84), (.32, 1.76), (.46, 1.50), (.50, .86), (.42, .72), (0, .70)], 5), M=M)
    # the fairing behind the driver's head
    f = sphere('fair', (-.30, -.86, .77), (.180, .64, .205), M['paint'], seg=48, rings=28); box('pad', (-.30, -.385, .865), (.17, .06, .10), M['leather'], bevel=.028, seg=4)
    for sg in (-1, 1):
        for x, z, rr, k in ((.50, .690, .072, 'tail'), (.33, .690, .050, 'amber')): y, a = onb(B, x, z); rlamp(M, sg*x, y+.010, z, rr, k, d=.040, yaw=sg*a, rw=.20)
        tube('nerf', crew_bend([(sg*.28, T+.06, .42), (sg*.28, T-.08, .47), (sg*.28, T-.085, .565), (sg*.40, T-.075, .585), (sg*.54, T-.03, .565), (sg*.555, T+.02, .47), (sg*.56, T+.16, .42)]), .021, M['chrome'], seg=10)
        for i in range(4): patch(B, 'S', rrect(.735-i*.0, .55+i*.052, .20, .024, .008), M['hole'], lift=.004, sg=sg, step=.02)
        mirror(M, B, sg*.66, .66, .90, sg, 'round', s=.85); y, a = onf(B, .57, .69); q = sphere('eye', (sg*.57, y-.15, .70), (.145, .170, .140), M['paint'], seg=36, rings=20); rlamp(M, sg*.57, y+.035, .705, .114, 'head', d=.050, sg=1, tilt=.10, rw=.14)
        for (y0, xx) in ((-1.05, .56), (1.0, .48)): pass
        # leather belts over the lids
        for y0 in (1.62,): tube('belt', [tuple(B.hit('T', sg*x, y0)[0]+V3((0, 0, .007))) for x in np.linspace(.20, .50, 8)], .016, st, seg=6); p, n = B.hit('T', sg*.40, y0); box('bkl', tuple(p+n*.018), (.05, .045, .012), M['chrome'], bevel=.004)
        for y0 in (-1.70,): tube('belt', [tuple(B.hit('T', sg*x, y0)[0]+V3((0, 0, .007))) for x in np.linspace(.32, .52, 8)], .016, st, seg=6); p, n = B.hit('T', sg*.44, y0); box('bkl', tuple(p+n*.018), (.05, .045, .012), M['chrome'], bevel=.004)
    y = B.back(0, .54); numberplate(M, y-.012, .545, w=.34, h=.145, light=True); cap(M, B, .52, -1.02, .058)
    # a fat pipe along the right sill, wrapped, with its shield; twin tails under the other side
    for i in range(4): y0 = .92-i*.12; tube('hdr', crew_bend([(.80, y0, .50), (.925, y0-.03, .45), (.955, y0-.15, .36)]), .032, M['pipe'], seg=10)
    tube('sp', crew_bend([(.955, .86, .335), (.955, .0, .305), (.955, -.58, .30), (.985, -.72, .30), (1.0, -.90, .315)]), .058, M['pipe'], seg=16); cyl('spi', (1.0, -.902, .315), .044, .012, M['pipein'], axis='Y', seg=20); box('sg', (1.008, .08, .325), (.016, .92, .082), M['alu'], bevel=.008)
    for i in range(12): box('gh', (1.0175, -.32+i*.074, .325), (.004, .034, .045), M['hole'])
    REC['pipes'] = [(1.0, -.92, .315)]
    for x in (-.36, -.25): pipe(M, x, T+.06, .335, r=.040, l=.30)
    # an oval mouth with a wire net, lamps for the night stages
    mth = oval(0, .465, .31, .098, n=36, p=2.3); patch(B, 'F', mth, M['hole'], lift=.007, step=.018); tube('gr', [tuple(B.hit('F', a, b)[0]+V3((0, .008, 0))) for a, b in mth], .014, M['chrome'], closed=True)
    for i in range(3): tube('net', [tuple(B.hit('F', x, .42+i*.045)[0]+V3((0, .010, 0))) for x in np.linspace(-.27, .27, 8)], .005, M['alu'], seg=4)
    for i in range(9): x = -.26+i*.065; h = .085*math.sqrt(max(.05, 1-(x/.31)**2)); tube('net', [tuple(B.hit('F', x, z)[0]+V3((0, .010, 0))) for z in (.465-h, .465, .465+h)], .005, M['alu'], seg=4)
    for sg in (-1, 1): y = B.front(.19, .60); rlamp(M, sg*.19, y+.075, .615, .068, 'head', d=.030, sg=1, rw=.14); tube('ls', [(sg*.19, y+.05, .56), (sg*.19, y-.02, .54)], .012, M['chrome'])
    # two little aero-screens
    for sx in (-.30, .30):
        n = 13; V = []; F = []
        for i in range(n): t = -1+2*i/(n-1); b = 1-t*t; V += [(sx+.235*t, .56+.15*b, B.z(sx+.235*t, .58+.13*b)-.01), (sx+.205*t, .47+.13*b, .930+.035*b)]
        for i in range(n-1): F.append((2*i, 2*i+2, 2*i+3, 2*i+1))
        mesh_obj('aero', V, F, M['glass'], smooth=True); tube('aer', [V[0]]+[V[2*i+1] for i in range(n)]+[V[-2]], .009, M['chrome'], seg=6); q = [V[2*4], V[2*6], V[2*6+1], V[2*4+1]]; mesh_obj('glare', [(a, b-.008, c) for a, b, c in q], [(0, 1, 2, 3)], M['glare'])
    office(S, M, B, -.46, .48, .57, .55, .755, -.02, .30, .28, sw=.46, sh=.44, hr=False, rec=12, wood=True, floor=.24, dials=3); axles(S, M, B, R=1.10, lipr=.014, depth=.30); return S, M

@car('oro')
def oro():
    # the wedding ship: fins like sails, chrome like a jukebox, the word for double joy on the boot, tins dancing behind
    S = dict(L=5.10, rimCol=0xf0e0b0, rim='cone', rimR=.62, whitewall=1, interior=0xfaf4e8, interior2=0xc8a870, carpet=0xa83a3a, dash=0xf0e6d0, yr=-1.36, yf=1.56, rr=.375, rf=.365, tr=.80, tf=.80, wr=.26, wf=.25, dialw=1, floor=.32, horn='gold', sw=.20,
      sec=dict(zb=[(0, .46), (.05, .36), (.12, .29), (.5, .25), (.92, .27), (1, .38)],
        w=[(0, .92), (.05, .965), (.24, 1.0), (.50, .975), (.80, .99), (.95, .96), (1, .92)],
        zw=[(0, .72), (.5, .66), (1, .62)],
        zs=[(0, 1.02), (.10, 1.02), (.24, .985), (.42, .94), (.62, .935), (.80, .96), (.95, .93), (1, .87)],
        zc=[(0, .88), (.06, .92), (.24, .95), (.42, .945), (.60, .955), (.70, .965), (.84, .945), (.95, .89), (1, .81)],
        zd=[(0, .88), (.06, .92), (.24, .94), (.42, .935), (.60, .945), (.84, .935), (.95, .89), (1, .81)],
        wt=[(0, .82), (.24, .84), (.8, .86), (1, .84)]),
      rake=[.05, .05, .03, .0, .0, -.02, -.02, -.02], crease={3: .3, 4: .45, 5: .55}, endc=.7, tuck=.95, shape=[flare(-1.36, .375, .018, .12), flare(1.56, .365, .018, .12), crease([(-2.4, .72), (0, .66), (2.4, .70)], .020, .06, .12)])
    M, B = start(S); yb = B.back(0, .74); red = mat('xi', 0xe01e30, rough=.5); gd = mat('gold', 0xe0b04a)
    # the fins: tall blades with twin bullets in chrome pods
    for sg in (-1, 1):
        P = smoothpts([(-.70, .955), (-1.20, 1.02), (-1.75, 1.17), (-2.30, 1.40), (-2.56, 1.475)], 6)+smoothpts([(-2.62, 1.44), (-2.46, 1.20), (-2.42, 1.02), (-2.40, .90)], 5)+[(-1.0, .88)]; prism(P, 'S', sg*.835, sg*.945, M['paint'], bevel=.026); tube('ft', [(sg*.89, a, b+.010) for a, b in smoothpts([(-.72, .965), (-1.20, 1.03), (-1.75, 1.18), (-2.30, 1.41), (-2.57, 1.485)], 6)], .011, M['chrome'], seg=8)
        sphere('pod', (sg*.89, -2.28, 1.165), (.105, .26, .135), M['paint'], seg=32, rings=20)
        for z in (1.105, 1.225): lathe('bul', [(.058, 0), (.056, .05), (.040, .12), (.018, .165), (0, .175)], M['tail'], seg=28, c=(sg*.89, -2.50, z)).rotation_euler = (math.pi/2, 0, 0); lathe('br', [(.056, -.03), (.072, .0), (.066, .022), (.056, .026)], M['chrome'], seg=28, c=(sg*.89, -2.50, z)).rotation_euler = (math.pi/2, 0, 0); lathe('bulc', [(.026, .10), (.020, .13), (0, .142)], M['tailc'], seg=20, c=(sg*.89, -2.508, z)).rotation_euler = (math.pi/2, 0, 0)
    # a grille of bright studs across the tail, wide lamps let into its ends
    sink(B, 'B', rrect(0, .775, 1.60, .150, .05), -3, yb+.06, M['hole']); yp = yb+.045; frame(rrect(0, .775, 1.63, .172, .06), 'B', yb-.006, .015, M['chrome'])
    for i in range(3): tube('gh', [(-.50, yp-.02, .735+i*.040), (.50, yp-.02, .735+i*.040)], .006, M['chrome'], seg=5)
    for i in range(17):
        x = -.48+i*.06; tube('gv', [(x, yp-.018, .712), (x, yp-.018, .838)], .0055, M['chrome'], seg=5)
        for j in range(3): sphere('stud', (x, yp-.028, .735+j*.040), .0125, M['chrome'], seg=10, rings=6)
    for sg in (-1, 1): blamp(M, rrect(sg*.655, .775, .245, .100, .045), yp, 'tail', d=.045, bez=.010, rim='chrome', both=False)
    bumper(M, B, yb-.105, .520, 1.055, h=.190, wrap=.50, over=(), n=33); numberplate(M, yb-.180, .515, w=.38, h=.150, light=False, frame_='chrome')
    for sg in (-1, 1):
        lathe('gull', [(.0, .13), (.030, .12), (.062, .06), (.078, -.02), (.080, -.10)], M['chrome'], seg=32, c=(sg*.44, yb-.150, .555)).rotation_euler = (math.pi/2, 0, 0); lathe('exo', [(.075, .06), (.094, .05), (.090, -.10)], M['chrome'], seg=32, c=(sg*.76, yb-.115, .500)).rotation_euler = (math.pi/2, 0, 0); cyl('exi', (sg*.76, yb-.160, .500), .076, .02, M['pipein'], axis='Y', seg=28); REC['pipes'].append((sg*.76, yb-.18, .50))
    # flank: two spears with a brushed panel between, skirts, handles
    for sg in (-1, 1):
        a = [tuple(B.hit('S', y, float(np.interp(y, [-2.35, 0, 2.3], [.755, .690, .735])), sg)[0]) for y in np.linspace(-2.30, 2.25, 40)]; b = [tuple(B.hit('S', y, float(np.interp(y, [-2.35, -1.8, 0, .9], [.60, .60, .575, .60])), sg)[0]) for y in np.linspace(-.90, .98, 24)]; tube('sp1', a, .013, M['chrome'], seg=8); tube('sp2', b, .011, M['chrome'], seg=8)
        patch(B, 'S', [(-.93, .605), (.98, .610), (1.04, .690), (.0, .672), (-.93, .700)], M['gold'], lift=.003, sg=sg, step=.05); mirror(M, B, sg*.88, .84, 1.08, sg, 'round', s=1.15); badge(M, B, 'S', 1.02, .815, 'Imperial', .070, 'black', sg=sg)
        yf = B.front(.60, .72)
        for x in (.53, .745): rlamp(M, sg*x, yf+.01, .735, .098, 'head', d=.05, sg=1, rw=.18)
        rlamp(M, sg*.70, yf+.09, .50, .050, 'amber', d=.03, sg=1)
    door(M, B, -.42, .82, .32, .93, r=.07, hy=-.24, hz=.86, kind='bar'); yf = B.front(0, .72); sink(B, 'F', rrect(0, .70, .78, .20, .05), 3, yf-.06, M['hole']); frame(rrect(0, .70, .80, .215, .055), 'F', yf+.004, .014, M['chrome'])
    for i in range(3): tube('fgh', [(-.38, yf-.01, .645+i*.055), (.38, yf-.01, .645+i*.055)], .008, M['chrome'], seg=5)
    for i in range(13): tube('fgv', [(-.36+i*.06, yf-.012, .61), (-.36+i*.06, yf-.012, .79)], .006, M['chrome'], seg=5)
    bumper(M, B, yf+.095, .485, 1.04, h=.165, front=True, wrap=.48)
    for sg in (-1, 1): lathe('gull', [(.0, .13), (.030, .12), (.062, .06), (.078, -.02), (.080, -.10)], M['chrome'], seg=32, c=(sg*.36, yf+.130, .52)).rotation_euler = (-math.pi/2, 0, 0)
    seam(B, 'T', smoothpts([(0, 2.36), (.66, 2.32), (.76, 2.20), (.78, 1.0), (0, .96)], 3), M=M); tube('orn', crew_bend([(0, 1.7, B.z(0, 1.7)+.01), (0, 2.1, B.z(0, 2.1)+.02), (0, 2.34, B.z(0, 2.34)+.05)]), .014, M['chrome'], seg=8)
    # the red card with the gold characters standing on the boot, a bow, ribbons to the corners
    zc = B.z(0, -2.10); e = empty('card', (0, -2.13, zc+.165)); e.rotation_euler = (-.42, 0, 0); box('xb', (0, 0, 0), (.40, .022, .40), gd, bevel=.010, parent=e); box('xr', (0, -.010, 0), (.372, .022, .372), red, bevel=.008, parent=e); text('xit', '囍', (0, -.028, 0), .305, gd, extrude=.006, parent=e)
    for sg in (-1, 1): box('leg', (sg*.13, .05, -.18), (.03, .12, .03), M['chrome'], parent=e); crew_lock(e, [(sg*.01, -.02, .20), (sg*.08, -.03, .265), (sg*.16, -.02, .245), (sg*.135, -.02, .185), (sg*.03, -.02, .195)], .034, red); crew_lock(e, [(sg*.01, -.03, .20), (sg*.07, -.05, .155), (sg*.13, -.055, .115)], .026, red)
    sphere('knot', (0, -.03, .20), .036, red, parent=e, seg=18, rings=12)
    for sg in (-1, 1): tube('rib', [tuple(B.hit('T', sg*x, y)[0]+V3((0, 0, .010))) for x, y in zip(np.linspace(.10, .76, 16), np.linspace(-2.02, -1.22, 16))], .014, red, seg=6)
    pk = [mat('ros0', 0xff8aa8, rough=.8), mat('ros1', 0xffffff, rough=.8), mat('ros2', 0xf04a6a, rough=.8)]; rr_ = random.Random(5)
    for i in range(22):
        t = i/21; x = -.72+1.44*t; y = -1.30; p, n = B.hit('T', x, y+rr_.uniform(-.05, .05)); sphere('rose', p+V3((0, 0, .030+rr_.random()*.02)), rr_.uniform(.040, .058), pk[i % 3], seg=14, rings=9)
        if i % 2: q_ = sphere('leaf', p+V3((rr_.uniform(-.03, .03), rr_.uniform(-.08, .08), .012)), (.05, .025, .012), mat('leaf', 0x3a9a4a, rough=.8), seg=10, rings=6)
    # tins on strings, still in the air
    tc = [mat('tin1', 0xe8432a, rough=.4), mat('tin2', 0x2a9a5a, rough=.4), mat('tin3', 0x2a78d0, rough=.4)]
    for i, (x, y, z) in enumerate(((-.42, -.34, .085), (-.14, -.44, .150), (.14, -.33, .080), (.42, -.42, .130))):
        a = .5*(i-1.5); c = cyl('can', (x, yb+y, z), .060, .150, tc[i % 3], axis='X', seg=24, bevel=.006); c.rotation_euler = (0, math.pi/2, a); u = V3((math.cos(a), math.sin(a), 0))
        for s in (-1, 1): d = cyl('cant', V3((x, yb+y, z))+u*(s*.076), .057, .010, M['chrome'], axis='X', seg=24); d.rotation_euler = (0, math.pi/2, a)
        tube('str', crew_bend([(x*.5, yb-.14, .42), (x*.8, yb+y*.55, .20), (x, yb+y+.05, z+.05)]), .006, M['badge'], seg=5)
    screen(S, M, .92, .965, .82, .50, 1.350, .72, m='chrome', r=.020, bow=.14, visor=True); office(S, M, B, -1.12, .70, .77, .75, .930, .12, .385, .42, sw=.58, sh=.46, hr=False, rec=14, floor=.32, dashw=1.46); bench(M, -.88, .46, 1.30, .46)
    axles(S, M, B, lip='chrome', lipr=.012, depth=.34); return S, M
def crew_lock(H, P, r, m): import crew2; return crew2.lock(H, P, r, m, (.6, 1, 1.1, 1, .5))

if __name__ == '__main__':
    pass
