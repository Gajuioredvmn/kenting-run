"""python cars.py <id> [test|sheet]  — the ten convertibles, each with its own body and tail"""
from carlib import *
CARS = {}
def car(id): 
    def d(f): CARS[id] = f; return f
    return d
def common(S):
    M = paint_mats(S); M['glassm'] = mat('glassm', 0x9ab8cc, rough=.05, metal=1.0); return M
def arches(S, M, o, r=1.13, flare=0):
    REC['pipes'] = []; REC['plate'] = None
    """wheel wells cut through the flanks"""
    for (ya, ra, tw, ww) in ((S['yr'], S['rr'], S['tr'], S['wr']), (S['yf'], S['rf'], S['tf'], S['wf'])):
        for sg in (-1, 1):
            x0 = tw-ww/2-.05; c = cyl('arch', (sg*(x0+.28), ya, ra), ra*r, .56, M['hole'], axis='X', seg=40); cut(o, c, M['hole'])
def wheels(S, M):
    for (ya, ra, tw, w) in ((S['yr'], S['rr'], S['tr'], S['wr']), (S['yf'], S['rf'], S['tf'], S['wf'])):
        for sg in (-1, 1): wheel(S, M, sg*tw, ya, ra, w, sg)
def tub(S, M, o, y0, y1, w0, w1, z=.34, ztop=1.4, r=.10):
    """the open cockpit: a rounded well cut down into the shell"""
    v = []; n = 7
    def ring(zz, k):
        out = []
        for (x, y) in ((-w0, y0), (w0, y0), (w1, y1), (-w1, y1)): out.append((x*k, y, zz))
        return out
    v = ring(z, .93)+ring(ztop, 1.0); f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    t = mesh_obj('tub', v, f, M['int2']); mod(t, 'BEVEL', width=r, segments=4, limit_method='NONE'); cut(o, t, M['int2']); return t
def groove(o, M, c, s, rot=None, m='hole'):
    b = box('gr', c, s, M[m], rot=rot); cut(o, b, M[m]); return b

@car('rosso')
def rosso():
    S = dict(L=4.5, rimCol=0xc8ccd2, rim='star', interior=0xb89468, interior2=0x2a1c18, yr=-1.30, yf=1.32, rr=.335, rf=.315, tr=.80, tf=.79, wr=.31, wf=.24, recline=20, tailE=.7,
      sec=dict(zb=[(0, .27), (.10, .19), (.5, .15), (.92, .17), (1, .24)],
        w=[(0, .955), (.10, .985), (.28, .992), (.50, .955), (.78, .945), (.92, .90), (1, .78)],
        zw=[(0, .60), (.30, .60), (.6, .52), (.85, .46), (1, .40)],
        zs=[(0, .865), (.06, .895), (.24, .925), (.42, .86), (.60, .78), (.80, .70), (.93, .58), (1, .47)],
        zc=[(0, .845), (.06, .885), (.24, .93), (.40, .90), (.58, .80), (.68, .74), (.82, .66), (.93, .57), (1, .47)],
        zd=[(0, .850), (.06, .882), (.24, .915), (.40, .88), (.58, .79), (.68, .735), (.82, .655), (.93, .57), (1, .47)],
        wt=[(0, .86), (.24, .86), (.5, .80), (.8, .78), (.93, .74), (1, .64)]),
      rake=[.16, .16, .10, .0, .02, .06, .05, .05], crease={4: .35, 5: .35}, endc=.75)
    M = common(S); o = body(S, M); arches(S, M, o)
    tub(S, M, o, -.42, .62, .70, .64, z=.30)
    T = -2.25
    # the tail: a full-width black grille with slats, square lamps glowing behind it, a black bumper, four pipes
    box('panel', (0, T+.045, .665), (1.72, .10, .255), M['gloss'], bevel=.02)
    for sg in (-1, 1):
        for i, (cx, w, k) in enumerate(((.655, .20, 'tail'), (.435, .20, 'tail'))): box('lamp', (sg*cx, T-.004, .69), (w, .03, .135), M[k], bevel=.012); 
        box('amb', (sg*.795, T+.012, .69), (.065, .03, .135), M['amber'], bevel=.01); box('rev', (sg*.545, T-.0, .598), (.40, .02, .03), M['tail2'], bevel=.004)
    for i in range(5): box('slat', (0, T-.024, .605+i*.043), (1.70, .02, .013), M['trim'], bevel=.004)
    box('mid', (0, T-.0, .69), (.60, .03, .17), M['trim'], bevel=.01)
    for i in range(4): box('ml', (0, T-.018, .632+i*.04), (.58, .02, .014), M['black'])
    box('bump', (0, T+.10, .43), (1.86, .24, .19), M['paint'], bevel=.05, seg=4); box('bl', (0, T-.02, .505), (1.84, .03, .022), M['black'])
    box('diff', (0, T+.16, .285), (1.50, .22, .13), M['black'], bevel=.03)
    for sg in (-1, 1):
        for d in (0, .115): exhaust(M, sg*(.50+d), T+.02, .30, r=.045, l=.18)
    tail_plate(M, T-.03, .425)
    # the deck: louvres over the engine, a low black spoiler lip
    for i in range(8): box('lv', (0, -1.62+i*.105, .925-abs(i-4)*.003), (.98, .045, .02), M['black'], rot=(-.35, 0, 0))
    box('lvf', (0, -1.25, .905), (1.06, .92, .02), M['hole'], bevel=.01)
    box('lip', (0, T+.06, .885), (1.66, .07, .018), M['paint'], bevel=.008)
    for sg in (-1, 1): box('but', (sg*.70, -.86, .93), (.16, .95, .10), M['paint'], bevel=.05, seg=4, rot=(.05, 0, 0))
    # five strakes down each door into the side intake
    for sg in (-1, 1):
        box('int', (sg*.965, -.62, .50), (.07, .30, .30), M['hole'], bevel=.02)
        for i in range(5): box('st', (sg*(.968), -.10, .39+i*.062), (.028, 1.36, .017), M['paint'], bevel=.006, rot=(0, 0, -sg*.018))
        box('sill', (sg*.93, .02, .20), (.06, 1.75, .07), M['black'], bevel=.02)
        mirror(S, M, sg*.88, .60, .93, sg)
        box('sm', (sg*.955, 1.86, .47), (.02, .12, .045), M['amber'], bevel=.006)
    windscreen(S, M, .72, .765, .70, .33, 1.12, .60)
    box('dash', (0, .62, .74), (1.30, .34, .16), M['int2'], bevel=.05, seg=3); lathe('sw', [(.165, -.012), (.185, 0), (.165, .012), (.15, 0), (.165, -.012)], M['black'], seg=28, c=(-.36, .34, .76)).rotation_euler = (1.15, 0, 0)
    for sg in (-1, 1): seat(S, M, sg*.36, -.02, .36, w=.54, h=.60)
    box('tun', (0, .1, .40), (.17, .95, .22), M['int'], bevel=.04)
    tube('hoop', [(-.62, -.40, .88), (-.60, -.42, 1.03), (.60, -.42, 1.03), (.62, -.40, .88)], .022, M['black'])
    # the nose: lids of the pop-up lamps, a slim grille, amber corners
    for sg in (-1, 1): box('pop', (sg*.58, 1.72, .625), (.36, .24, .014), M['paint'], bevel=.01, rot=(-.20, 0, 0)); box('ind', (sg*.60, 2.225, .40), (.26, .03, .07), M['amber'], bevel=.01)
    box('gri', (0, 2.24, .31), (1.0, .05, .10), M['black'], bevel=.01); box('wip', (.1, .80, .775), (.5, .015, .012), M['black'], rot=(0, 0, .18))
    wheels(S, M)
    return S, M

def cockpit(S, M, o, y0, y1, w0, w1, zdash, sy=0, sx=.36, sz=.34, sw=.52, sh=.60, hr=True, tunnel=True, steer=True, z=.30, dashw=1.2):
    tub(S, M, o, y0, y1, w0, w1, z=z)
    box('dash', (0, y1+.02, zdash), (dashw, .30, .15), M['int2'], bevel=.05, seg=3)
    if steer: lathe('sw', [(.165, -.012), (.185, 0), (.165, .012), (.15, 0), (.165, -.012)], M['black'] if S.get('swm') is None else S['swm'], seg=28, c=(-sx, y1-.26, zdash+.02)).rotation_euler = (1.15, 0, 0)
    if steer: box('spk', (-sx, y1-.255, zdash+.02), (.30, .02, .03), M['alu'], rot=(1.15-math.pi/2, 0, 0))
    for sg in (-1, 1): seat(S, M, sg*sx, sy, sz, w=sw, h=sh, hr=hr)
    if tunnel: box('tun', (0, (y0+y1)/2, sz+.05), (.16, (y1-y0)*.9, .2), M['int'], bevel=.04)
def bumper(M, y, z, w, d=.10, h=.09, r=.05, front=False, over=(), m='chrome', wrap=.28):
    """a wrapped-round chrome blade; over = where the overriders stand"""
    sg = 1 if front else -1; n = 11; pts = []
    for i in range(n):
        t = -1+2*i/(n-1); a = abs(t); pts.append((w*t, y+sg*(-.06*a*a)-(sg*wrap*max(0, a-.84)/.16 if a > .84 else 0), z))
    V = []; F = []
    prof = [(-h/2, -.018), (-h/2*.6, .012), (0, .022), (h/2*.6, .012), (h/2, -.018)]
    for (x, yy, zz) in pts:
        for dz, dd in prof: V.append((x, yy+sg*dd, zz+dz))
    k = len(prof)
    for i in range(n-1):
        for j in range(k-1): F.append((i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1))
    b = mesh_obj('bumper', V, F, M[m], smooth=True); mod(b, 'SOLIDIFY', thickness=.02); mod(b, 'SUBSURF', levels=1, render_levels=1)
    for x in over: box('ov', (x, y+sg*.03, z), (.055, .07, h*1.9), M[m], bevel=.024, seg=3)
def roundlamp(M, x, y, z, r, k='tail', ring=True, sg=-1, rim='chrome', d=.03):
    lathe('lamp', [(0, d*1.1), (r*.6, d*.9), (r*.92, d*.2), (r, -.01)], M[k], seg=28, axis='Y', c=(x, y, z)).rotation_euler = (math.pi/2 if sg < 0 else -math.pi/2, 0, 0)
    if ring: lathe('lr', [(r*.97, -.02), (r*1.02, .012), (r*1.14, .012), (r*1.18, -.02)], M[rim], seg=28, axis='Y', c=(x, y, z)).rotation_euler = (math.pi/2 if sg < 0 else -math.pi/2, 0, 0)
def strip(M, o, y0, y1, w, zf, m='paint2', n=26, lift=.004, x=0):
    """a painted stripe laid over the deck along its centre"""
    dg = None; V = []; F = []
    for i in range(n): y = y0+(y1-y0)*i/(n-1); z = zf(y); V += [(x-w/2, y, z+lift), (x+w/2, y, z+lift)]
    for i in range(n-1): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    s = mesh_obj('stripe', V, F, M[m], smooth=True); mod(s, 'SHRINKWRAP', target=o, wrap_method='PROJECT', use_project_z=True, use_negative_direction=True, use_positive_direction=True, offset=lift); mod(s, 'SUBSURF', levels=2, render_levels=2, subdivision_type='SIMPLE'); m2 = mod(s, 'SHRINKWRAP', target=o, wrap_method='PROJECT', use_project_z=True, use_negative_direction=True, use_positive_direction=True, offset=lift); m2.name = 'sw2'
    return s

@car('vespa')
def vespa():
    S = dict(L=4.6, rimCol=0x26262c, rim='disc', interior=0x30303a, interior2=0x141418, yr=-1.28, yf=1.32, rr=.345, rf=.31, tr=.83, tf=.80, wr=.36, wf=.24, recline=24, tailE=.8,
      sec=dict(zb=[(0, .30), (.10, .17), (.5, .13), (.92, .15), (1, .20)],
        w=[(0, .93), (.10, 1.01), (.30, 1.03), (.46, .96), (.56, .90), (.78, .93), (.92, .88), (1, .74)],
        zw=[(0, .62), (.30, .56), (.6, .44), (.85, .40), (1, .32)],
        zs=[(0, .93), (.10, .95), (.26, .97), (.40, .88), (.58, .76), (.70, .74), (.80, .72), (.92, .56), (1, .40)],
        zc=[(0, .90), (.10, .93), (.30, 1.00), (.44, .96), (.60, .76), (.72, .68), (.84, .59), (.93, .49), (1, .37)],
        zd=[(0, .91), (.10, .935), (.30, .985), (.44, .93), (.60, .75), (.72, .67), (.84, .585), (.93, .49), (1, .37)],
        wt=[(0, .78), (.24, .80), (.5, .72), (.8, .74), (.93, .70), (1, .60)]),
      rake=[.26, .24, .16, .0, .04, .08, .06, .06], crease={3: .8, 4: .7, 5: .8, 6: .3}, endc=.9, tuck=.93)
    M = common(S); o = body(S, M); arches(S, M, o); T = -2.30
    cockpit(S, M, o, -.12, .86, .60, .56, .69, sy=.26, sx=.32, sz=.28, sw=.50, sh=.62, dashw=1.0)
    strip(M, o, -2.2, -.30, .20, lambda y: 1.0, 'black'); strip(M, o, 1.0, 2.2, .20, lambda y: 1.0, 'black')
    # an angular black tail with slanted three-colour clusters, a mesh, four pipes in the middle
    v = [(-.86, 0, .60), (.86, 0, .60), (.78, .05, .86), (-.78, .05, .86)]; p = mesh_obj('panel', [(x, T+.02+y, z) for x, y, z in v], [(0, 1, 2, 3)], M['gloss']); mod(p, 'SOLIDIFY', thickness=.05)
    for sg in (-1, 1):
        for x0, w, k in ((.44, .15, 'tail'), (.60, .13, 'tail'), (.745, .11, 'amber')):
            q = [(sg*x0-w/2, 0, .655), (sg*x0+w/2, 0, .655), (sg*x0+w/2+(-sg*.03), .03, .81), (sg*x0-w/2+(-sg*.03), .03, .81)]; l = mesh_obj('lamp', [(x, T-.045+y, z) for x, y, z in q], [(0, 1, 2, 3)], M[k]); mod(l, 'SOLIDIFY', thickness=.02, offset=1)
        box('rv', (sg*.24, T-.02, .73), (.12, .02, .10), M['tail2'], bevel=.01)
    for i in range(7): box('ms', (0, T-.02, .63+i*.032), (.30, .01, .012), M['trim'])
    box('bump', (0, T+.12, .47), (1.78, .22, .16), M['paint'], bevel=.03, seg=3); box('bv', (0, T+.02, .555), (1.76, .06, .02), M['black'])
    box('diff', (0, T+.22, .30), (1.44, .26, .18), M['black'], bevel=.02)
    for i in range(5): box('df', (-.52+i*.26, T+.10, .28), (.02, .16, .16), M['trim'])
    for x in (-.165, -.055, .055, .165): exhaust(M, x, T+.08, .33, r=.047, l=.18)
    tail_plate(M, T-.0, .47, 'HN-0318')
    # the big wing on its two struts
    w = box('wing', (0, T+.14, 1.33), (1.86, .36, .035), M['paint'], bevel=.014, rot=(-.10, 0, 0)); box('wl', (0, T-.03, 1.365), (1.84, .03, .05), M['black'], bevel=.01)
    for sg in (-1, 1):
        box('we', (sg*.93, T+.13, 1.31), (.022, .40, .19), M['paint'], bevel=.008); box('ws', (sg*.50, T+.20, 1.13), (.03, .20, .38), M['black'], bevel=.01, rot=(.12, 0, 0))
        # the shoulder scoops and the side ducts
        box('sc', (sg*.66, -.50, 1.0), (.30, .56, .13), M['paint'], bevel=.04, seg=3, rot=(.10, 0, 0)); box('sch', (sg*.66, -.20, 1.01), (.23, .06, .08), M['hole'], bevel=.01)
        box('du', (sg*.965, -.36, .60), (.06, .44, .20), M['hole'], bevel=.02, rot=(.12, 0, 0)); box('sill', (sg*.93, .02, .19), (.08, 1.7, .10), M['black'], bevel=.02)
        for i in range(6): box('lv', (sg*.30, -1.55+i*.13, .985-abs(i-3)*.004), (.34, .05, .016), M['black'], rot=(-.35, 0, 0))
        mirror(S, M, sg*.80, .72, .90, sg); box('sm', (sg*.93, 1.9, .40), (.02, .12, .04), M['amber'], bevel=.006)
        box('pop', (sg*.52, 1.66, .575), (.36, .26, .014), M['paint'], bevel=.01, rot=(-.26, 0, 0)); box('ind', (sg*.52, 2.26, .29), (.26, .03, .06), M['amber'], bevel=.01)
    windscreen(S, M, .98, .70, .62, .44, 1.10, .52); box('gri', (0, 2.27, .25), (.9, .05, .08), M['black'], bevel=.01)
    wheels(S, M); return S, M

@car('argento')
def argento():
    S = dict(L=4.45, rimCol=0xe8eaec, rim='wire', rimR=.70, interior=0x8a2a1e, interior2=0x3a1410, yr=-1.22, yf=1.30, rr=.33, rf=.33, tr=.66, tf=.65, wr=.19, wf=.18, recline=10, tailE=.7,
      sec=dict(zb=[(0, .36), (.10, .22), (.5, .18), (.9, .20), (1, .34)],
        w=[(0, .52), (.06, .66), (.16, .78), (.27, .845), (.42, .79), (.55, .76), (.72, .82), (.80, .845), (.92, .74), (1, .50)],
        zw=[(0, .56), (.27, .52), (.5, .50), (.8, .50), (1, .48)],
        zs=[(0, .66), (.08, .77), (.20, .89), (.28, .91), (.40, .83), (.55, .81), (.70, .83), (.80, .85), (.92, .74), (1, .54)],
        zc=[(0, .68), (.08, .78), (.20, .85), (.32, .87), (.46, .86), (.60, .90), (.74, .86), (.88, .74), (1, .54)],
        zd=[(0, .68), (.08, .78), (.20, .84), (.32, .84), (.46, .82), (.60, .85), (.74, .82), (.88, .72), (1, .54)],
        wt=[(0, .34), (.08, .46), (.27, .64), (.5, .60), (.8, .64), (.92, .54), (1, .34)]),
      crease={}, endc=.12, tuck=.90)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.10); T = -2.225; S['swm'] = mat('wood', 0x7a4a22, rough=.3, coat=1.0)
    cockpit(S, M, o, -.72, .30, .56, .56, .84, sy=-.30, sx=.31, sz=.34, sw=.48, sh=.56, hr=False, dashw=1.08)
    bumper(M, T-.06, .46, .78, h=.085, over=(-.34, .34)); bumper(M, -T+.06, .44, .74, h=.08, front=True, over=(-.28, .28))
    for sg in (-1, 1):
        roundlamp(M, sg*.52, T+.075, .655, .062); roundlamp(M, sg*.52, T+.055, .555, .036, 'amber')
        mirror(S, M, sg*.70, .62, .98, sg, chrome=True); roundlamp(M, sg*.60, 2.02, .64, .10, 'head', sg=1, d=.05)
        exhaust(M, sg*.10, T-.02, .30, r=.035, l=.34)
        tube('strip', [(sg*.80, -1.0, .66), (sg*.775, -.2, .66), (sg*.775, .8, .66)], .008, M['chrome'], seg=6)
        box('hd', (sg*.765, -.30, .72), (.03, .12, .022), M['chrome'], bevel=.008)
    tail_plate(M, T-.02, .60, 'AG-1962', w=.32, h=.13); tube('pl', [(-.12, T-.03, .70), (.12, T-.03, .70)], .016, M['chrome'])
    windscreen(S, M, .52, .86, .60, .34, 1.17, .52, chrome=True, mid=.10, r=.015)
    # a chrome rack on the boot with a wicker picnic basket strapped on
    for x in (-.30, -.10, .10, .30): tube('rk', [(x, -1.86, .84), (x, -1.70, .895), (x, -1.02, .925), (x, -.96, .88)], .010, M['chrome'], seg=6)
    tube('rk2', [(-.36, -1.74, .895), (.36, -1.74, .895)], .010, M['chrome'], seg=6); tube('rk3', [(-.36, -1.04, .925), (.36, -1.04, .925)], .010, M['chrome'], seg=6)
    wk = mat('wicker', 0xb8844a, rough=.7, brick=dict(c2=0x8a5a2c, m=0x5a3818, w=.05, h=.025, ms=.004)); box('bask', (0, -1.40, 1.04), (.52, .36, .21), wk, bevel=.02, rot=(.04, 0, 0)); box('lid', (0, -1.40, 1.155), (.54, .38, .035), wk, bevel=.012, rot=(.04, 0, 0))
    st = mat('strap', 0x5a2a18, rough=.5)
    for x in (-.14, .14): box('sp', (x, -1.40, 1.045), (.035, .385, .27), st, bevel=.006, rot=(.04, 0, 0))
    wheels(S, M); return S, M

@car('ballena')
def ballena():
    S = dict(L=4.9, rimCol=0xc8ccd0, rim='mesh', rimR=.60, interior=0xe0d8c4, interior2=0x26304a, yr=-1.36, yf=1.42, rr=.345, rf=.335, tr=.80, tf=.79, wr=.27, wf=.24, recline=16, tailE=.7,
      sec=dict(zb=[(0, .34), (.10, .24), (.5, .22), (.92, .22), (1, .32)],
        w=[(0, .93), (.06, .97), (.24, 1.01), (.42, .945), (.60, .945), (.80, .98), (.95, .95), (1, .92)],
        zw=[(0, .70), (.24, .70), (.42, .62), (.8, .66), (1, .62)],
        zs=[(0, .93), (.05, .96), (.24, 1.01), (.42, .93), (.60, .93), (.80, .95), (.95, .91), (1, .86)],
        zc=[(0, .95), (.05, .975), (.24, .985), (.42, .94), (.60, .95), (.66, .97), (.80, .96), (.95, .90), (1, .84)],
        zd=[(0, .945), (.05, .97), (.24, .975), (.42, .93), (.60, .945), (.80, .955), (.95, .90), (1, .84)],
        wt=[(0, .84), (.24, .88), (.42, .84), (.8, .86), (1, .84)]),
      rake=[.06, .06, .04, .0, -.02, -.03, -.03, -.03], crease={3: .5, 4: .45, 5: .5}, endc=.8, tuck=.95)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.12); T = -2.45
    cockpit(S, M, o, -1.05, .52, .74, .72, .92, sy=.05, sx=.38, sz=.40, sw=.56, sh=.60, dashw=1.4)
    box('rs', (0, -.80, .60), (1.24, .24, .50), M['int'], bevel=.08, seg=4, rot=(.25, 0, 0)); box('rc', (0, -.55, .50), (1.24, .46, .18), M['int'], bevel=.06, seg=3)   # the back bench
    for x in (-.17, .17): strip(M, o, -2.42, -1.10, .22, lambda y: 1.0, 'paint2', x=x); strip(M, o, .66, 2.4, .22, lambda y: 1.0, 'paint2', x=x)
    # the tail: a black panel framed in chrome, three upright bars of light each side
    box('panel', (0, T-.0, .735), (1.72, .05, .27), M['gloss'], bevel=.015)
    for z in (.605, .865): box('cf', (0, T-.02, z), (1.74, .03, .016), M['chrome'], bevel=.006)
    for sg in (-1, 1):
        box('cs', (sg*.87, T-.02, .735), (.016, .03, .27), M['chrome'], bevel=.006)
        for i in range(3): box('lamp', (sg*(.40+i*.165), T-.028, .735), (.125, .03, .205), M['tail'], bevel=.022, seg=3); box('lf', (sg*(.40+i*.165), T-.042, .735), (.012, .02, .205), M['chrome'])
        box('rv', (sg*.62, T-.06, .47), (.17, .02, .05), M['rev'], bevel=.01)
        exhaust(M, sg*.56, T+.0, .29, r=.052, l=.24)
        box('hip', (sg*.985, -.62, .80), (.05, .34, .13), M['black'], bevel=.02); mirror(S, M, sg*.90, .62, 1.05, sg, s=.95)
        tube('sl', [(sg*.985, -2.0, .55), (sg*.965, .0, .52), (sg*.975, 2.0, .52)], .009, M['chrome'], seg=6)
        for x in (.52, .74): roundlamp(M, sg*x, 2.44, .66, .085, 'head', sg=1)
    bumper(M, T-.07, .515, .96, h=.13, over=(), wrap=.36); bumper(M, 2.52, .46, .95, h=.12, front=True, wrap=.36)
    cyl('cap', (0, T-.045, .735), .075, .03, M['chrome'], axis='Y', bevel=.008); cyl('capi', (0, T-.062, .735), .045, .01, M['paint'], axis='Y')
    tail_plate(M, T-.115, .50, 'BW-0427'); box('duck', (0, T+.07, 1.005), (1.70, .13, .03), M['paint'], bevel=.012, rot=(-.30, 0, 0))
    box('diff', (0, T+.14, .33), (1.5, .16, .12), M['black'], bevel=.02); box('gr', (0, 2.44, .66), (.70, .04, .19), M['black'], bevel=.02); box('scp', (0, 1.32, 1.00), (.52, .60, .09), M['black'], bevel=.04, seg=3)
    windscreen(S, M, .74, .955, .78, .40, 1.29, .68, chrome=True, mid=.08, r=.017)
    # a cool box and a folded parasol on the back seat
    box('cool', (.34, -.58, .80), (.46, .32, .30), mat('coolb', 0x2a8ae0, rough=.4), bevel=.03); box('cooll', (.34, -.58, .97), (.48, .34, .07), mat('coolw', 0xf2f2ee, rough=.4), bevel=.02)
    wheels(S, M); return S, M

@car('bamboo')
def bamboo():
    S = dict(L=3.9, rimCol=0xe8eaec, rim='wire', rimR=.68, interior=0xc09a68, interior2=0x3a2a1a, yr=-1.06, yf=1.14, rr=.30, rf=.30, tr=.63, tf=.63, wr=.17, wf=.165, recline=8, tailE=.7,
      sec=dict(zb=[(0, .36), (.10, .22), (.5, .18), (.9, .20), (1, .34)],
        w=[(0, .62), (.07, .74), (.22, .82), (.40, .77), (.56, .75), (.78, .81), (.92, .75), (1, .56)],
        zw=[(0, .56), (.27, .52), (.5, .50), (.8, .50), (1, .48)],
        zs=[(0, .66), (.08, .78), (.22, .87), (.36, .78), (.48, .77), (.62, .80), (.78, .84), (.92, .76), (1, .56)],
        zc=[(0, .66), (.08, .76), (.22, .81), (.36, .80), (.56, .82), (.70, .80), (.86, .70), (1, .53)],
        zd=[(0, .66), (.08, .76), (.22, .80), (.36, .78), (.56, .80), (.70, .77), (.86, .69), (1, .53)],
        wt=[(0, .46), (.08, .56), (.22, .66), (.5, .60), (.78, .64), (.92, .58), (1, .42)]),
      crease={}, endc=.15, tuck=.90)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.12); T = -1.95; S['swm'] = mat('wood', 0x7a4a22, rough=.3, coat=1.0)
    cockpit(S, M, o, -.62, .38, .56, .55, .79, sy=-.20, sx=.30, sz=.32, sw=.46, sh=.54, dashw=1.04, hr=False)
    bumper(M, T-.05, .44, .76, h=.08, over=(-.34, .34)); bumper(M, -T+.05, .42, .72, h=.08, front=True, over=(-.3, .3))
    for sg in (-1, 1):
        roundlamp(M, sg*.56, T+.05, .66, .060); roundlamp(M, sg*.56, T+.03, .545, .040, 'amber'); roundlamp(M, sg*.56, 1.84, .62, .095, 'head', sg=1, d=.045); mirror(S, M, sg*.70, .54, .90, sg, chrome=True)
        tube('strip', [(sg*.76, -.9, .60), (sg*.755, .6, .60)], .007, M['chrome'], seg=6); tube('rh', [(sg*.44, -.56, .74), (sg*.43, -.60, 1.12), (sg*.33, -.61, 1.17), (sg*.20, -.61, 1.12), (sg*.19, -.56, .74)], .017, M['chrome'], seg=8)
    exhaust(M, -.40, T-.0, .27, r=.03, l=.30); tail_plate(M, T-.005, .60, 'BM-0002', w=.32, h=.13); tube('pl', [(-.12, T-.02, .70), (.12, T-.02, .70)], .015, M['chrome'])
    windscreen(S, M, .50, .81, .56, .36, 1.12, .50, chrome=True, mid=.07, r=.014)
    # a luggage rack with two old leather cases, one on the other
    for x in (-.30, 0, .30): tube('rk', [(x, -1.72, .80), (x, -1.60, .85), (x, -.92, .875), (x, -.86, .82)], .010, M['chrome'], seg=6)
    for y in (-1.62, -.94): tube('rk2', [(-.38, y, .855), (.38, y, .87)], .010, M['chrome'], seg=6)
    l1 = mat('lea1', 0x8a4a22, rough=.45, noise=(.12, 12)); l2 = mat('lea2', 0xc89a5a, rough=.5, noise=(.1, 12)); br = mat('brass', 0xd8b050, rough=.25, metal=1)
    box('c1', (0, -1.28, .955), (.70, .44, .16), l1, bevel=.025, seg=3); box('c2', (-.06, -1.26, 1.10), (.54, .36, .13), l2, bevel=.022, seg=3)
    for x in (-.2, .2): box('sb', (x, -1.28, .955), (.04, .455, .175), mat('strap2', 0x3a1c10, rough=.5), bevel=.004); box('sbb', (x, -1.512, .965), (.05, .012, .05), br, bevel=.004)
    box('hnd', (-.06, -1.455, 1.10), (.14, .03, .03), mat('strap2', 0x3a1c10), bevel=.01)
    wheels(S, M); return S, M

@car('blanco')
def blanco():
    S = dict(L=4.0, rimCol=0xc8ccd0, rim='star', rimR=.64, interior=0x2e2e34, interior2=0x17171b, yr=-1.09, yf=1.18, rr=.30, rf=.30, tr=.68, tf=.68, wr=.20, wf=.19, recline=14, tailE=.6,
      sec=dict(zb=[(0, .32), (.10, .20), (.5, .17), (.9, .18), (1, .28)],
        w=[(0, .70), (.06, .79), (.22, .855), (.40, .82), (.56, .81), (.78, .845), (.92, .79), (1, .64)],
        zw=[(0, .58), (.27, .54), (.5, .50), (.8, .48), (1, .44)],
        zs=[(0, .76), (.07, .84), (.22, .89), (.38, .83), (.52, .81), (.66, .80), (.80, .77), (.92, .66), (1, .50)],
        zc=[(0, .77), (.07, .845), (.22, .875), (.38, .85), (.56, .83), (.70, .79), (.84, .70), (.94, .59), (1, .48)],
        zd=[(0, .765), (.07, .84), (.22, .87), (.38, .84), (.56, .82), (.70, .77), (.84, .69), (.94, .59), (1, .48)],
        wt=[(0, .58), (.08, .66), (.22, .72), (.5, .66), (.8, .68), (.92, .62), (1, .50)]),
      crease={}, endc=.18, tuck=.92)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.12); T = -2.0
    cockpit(S, M, o, -.62, .46, .60, .58, .79, sy=-.14, sx=.32, sz=.32, sw=.48, sh=.58, dashw=1.1)
    for sg in (-1, 1):
        # oval clusters: red outside, amber and white inside
        e = lathe('lamp', [(0, .05), (.06, .045), (.105, .02), (.115, -.02)], M['tail'], seg=32, axis='Y', c=(sg*.545, T+.045, .70)); e.rotation_euler = (math.pi/2, 0, -sg*.30); e.scale = (1.42, .72, 1)
        e = lathe('lampi', [(0, .062), (.03, .058), (.042, .04)], M['amber'], seg=20, axis='Y', c=(sg*.475, T+.028, .70)); e.rotation_euler = (math.pi/2, 0, -sg*.22)
        e = lathe('lampr', [(.112, 0), (.122, .018), (.132, 0)], M['black'], seg=32, axis='Y', c=(sg*.545, T+.052, .70)); e.rotation_euler = (math.pi/2, 0, -sg*.30); e.scale = (1.42, .72, 1)
        mirror(S, M, sg*.76, .62, .93, sg, s=.95); box('pop', (sg*.50, 1.55, .705), (.32, .24, .014), M['paint'], bevel=.01, rot=(-.24, 0, 0)); box('ind', (sg*.52, 1.94, .40), (.20, .04, .06), M['amber'], bevel=.012); box('hd', (sg*.815, -.24, .70), (.02, .13, .024), M['paint'], bevel=.008)
        box('sm', (sg*.79, -1.72, .52), (.02, .10, .035), M['tail2'], bevel=.006)
    box('bl', (0, T+.045, .47), (1.38, .02, .012), M['black']); box('rec', (0, T+.03, .565), (.44, .04, .17), M['black'], bevel=.014); tail_plate(M, T-.0, .565, 'NM-1989', w=.34, h=.14)
    exhaust(M, .46, T+.02, .28, r=.042, l=.2); box('diff', (0, T+.14, .32), (1.18, .16, .08), M['black'], bevel=.02); box('brl', (0, T+.12, .835), (.26, .03, .02), M['tail'], bevel=.006)
    windscreen(S, M, .62, .82, .60, .32, 1.15, .53, mid=.07); box('gri', (0, 1.98, .36), (.62, .04, .12), M['hole'], bevel=.05, seg=4)
    tube('hoop', [(-.56, -.58, .84), (-.54, -.60, .99), (.54, -.60, .99), (.56, -.58, .84)], .018, M['black'])
    # two surfboards on a boot rack, noses up over the tail
    for x in (-.34, .34): tube('rk', [(x, -1.78, .84), (x, -1.70, .93), (x, -.86, .95), (x, -.80, .87)], .012, M['black'], seg=6)
    for y in (-1.66, -.90): tube('rk2', [(-.44, y, .94), (.44, y, .95)], .012, M['black'], seg=6)
    def board(z, c1, c2, x, rz):
        V = []; F = []; n = 22; L2 = 1.62
        for i in range(n):
            u = i/(n-1); w = .235*(math.sin(math.pi*min(1, u*1.02+.0))**.55 if 0 < u < 1 else .02); y = -L2/2+L2*u; rk = .05*(u*2-1)**2+(.05 if u < .12 else 0)*(1-u/.12)
            for s, dz in ((-1, 0), (-.5, .022), (.5, .022), (1, 0), (.5, -.022), (-.5, -.022)): V.append((s*w, y, rk+dz))
        for i in range(n-1):
            for k in range(6): a = i*6+k; b = i*6+(k+1) % 6; F.append((a, a+6, b+6, b))
        b = mesh_obj('board', V, F, c1, smooth=True); b.location = (x, -1.36, z); b.rotation_euler = (.03, 0, rz)
        s = mesh_obj('bst', [(-.03, -.78, .028), (.03, -.78, .028), (.03, .78, .028), (-.03, .78, .028)], [(0, 1, 2, 3)], c2, parent=b); mod(s, 'SUBSURF', levels=4, render_levels=4, subdivision_type='SIMPLE'); mod(s, 'SHRINKWRAP', target=b, wrap_method='PROJECT', use_project_z=True, use_negative_direction=True, offset=.004); return b
    board(1.00, mat('bd1', 0xf6d23a, rough=.2, coat=1), mat('bd1s', 0xe8432a, rough=.3), -.02, .03); board(1.075, mat('bd2', 0x3ac0d0, rough=.2, coat=1), mat('bd2s', 0xffffff, rough=.3), .05, -.05)
    wheels(S, M); return S, M

@car('adler')
def adler():
    S = dict(L=4.35, rimCol=0xa8acb2, rim='star', rimR=.66, interior=0xb87a4a, interior2=0x2a1a10, yr=-1.10, yf=1.24, rr=.33, rf=.315, tr=.80, tf=.74, wr=.30, wf=.22, recline=14, tailE=.7,
      sec=dict(zb=[(0, .32), (.10, .20), (.5, .17), (.9, .18), (1, .28)],
        w=[(0, .70), (.06, .82), (.16, .925), (.26, .965), (.40, .90), (.56, .855), (.76, .90), (.90, .82), (1, .62)],
        zw=[(0, .58), (.27, .60), (.5, .52), (.8, .50), (1, .46)],
        zs=[(0, .60), (.06, .72), (.16, .88), (.26, .96), (.40, .90), (.54, .85), (.68, .85), (.80, .86), (.90, .76), (1, .54)],
        zc=[(0, .60), (.06, .71), (.16, .84), (.28, .92), (.42, .92), (.56, .88), (.68, .82), (.82, .70), (.92, .60), (1, .48)],
        zd=[(0, .60), (.06, .71), (.16, .84), (.28, .91), (.42, .90), (.56, .86), (.68, .80), (.82, .70), (.92, .60), (1, .48)],
        wt=[(0, .54), (.08, .66), (.24, .78), (.5, .68), (.78, .70), (.90, .64), (1, .46)]),
      crease={}, endc=.15, tuck=.90)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.11); T = -2.175
    cockpit(S, M, o, -.56, .56, .64, .62, .84, sy=-.02, sx=.34, sz=.34, sw=.50, sh=.60, dashw=1.2)
    # the full-width strip of light
    n = 13; xs = [-.76+1.52*i/(n-1) for i in range(n)]
    def arc(x): return T+.055+.16*(abs(x)/.76)**2.6
    for i in range(n-1):
        x0, x1 = xs[i], xs[i+1]; k = 'amber' if i in (1, n-3) else 'tail' if i in (0, 2, n-4, n-2) else 'tail2'
        q = mesh_obj('lamp', [(x0+.004, arc(x0)-.03, .60), (x1-.004, arc(x1)-.03, .60), (x1-.004, arc(x1)+.0, .69), (x0+.004, arc(x0)+.0, .69)], [(0, 1, 2, 3)], M[k]); mod(q, 'SOLIDIFY', thickness=.05, offset=-1)
    for i in range(n-1):
        x0, x1 = xs[i], xs[i+1]; q = mesh_obj('bk', [(x0, arc(x0)-.045, .50), (x1, arc(x1)-.045, .50), (x1, arc(x1)-.045, .575), (x0, arc(x0)-.045, .575)], [(0, 1, 2, 3)], M['black']); mod(q, 'SOLIDIFY', thickness=.06, offset=-1)
    for sg in (-1, 1):
        box('grd', (sg*.30, T-.02, .50), (.09, .09, .17), M['black'], bevel=.02); exhaust(M, sg*.50, T+.10, .28, r=.045, l=.22); mirror(S, M, sg*.80, .66, .97, sg)
        roundlamp(M, sg*.58, 2.02, .66, .10, 'head', sg=1, d=.06, rim='paint'); box('ind', (sg*.56, 2.10, .43), (.24, .06, .06), M['amber'], bevel=.012); box('hd', (sg*.87, -.20, .74), (.02, .14, .026), M['black'], bevel=.008)
        for i in range(4): box('sv', (sg*.955, -.74, .58+i*.05), (.03, .20, .022), M['black'], bevel=.006)
    tail_plate(M, T-.05, .535, 'AD-0930')
    # the whale tail
    v = [(-.62, -.66, 0), (.62, -.66, 0), (.78, -1.02, .07), (.70, -1.22, .10), (-.70, -1.22, .10), (-.78, -1.02, .07)]
    wt = mesh_obj('whale', [(x, y-.72, z+.93) for x, y, z in v], [(0, 1, 2, 3, 4, 5)], M['paint']); mod(wt, 'SOLIDIFY', thickness=.05, offset=-1); mod(wt, 'BEVEL', width=.015, segments=2)
    tube('rub', [(-.62, -1.36, .935), (-.80, -1.73, 1.0), (-.72, -1.96, 1.035), (.72, -1.96, 1.035), (.80, -1.73, 1.0), (.62, -1.36, .935)], .024, M['black'], seg=8)
    for i in range(8): box('gl', (0, -1.46-i*.045, .955+i*.009), (.80, .018, .014), M['black'])
    windscreen(S, M, .78, .86, .66, .44, 1.21, .56, mid=.09); wheels(S, M)
    # a red beacon stuck on the back of the deck: 林警官 is off duty, mostly
    cyl('bcb', (-.30, -.72, .985), .055, .03, M['black']); lathe('bcn', [(.048, 0), (.048, .05), (.03, .085), (0, .09)], M['tail'], seg=20, c=(-.30, -.72, 1.0))
    return S, M

@car('raiden')
def raiden():
    S = dict(L=4.55, rimCol=0x2a2a38, rim='disc', rimR=.72, interior=0x26263a, interior2=0x101018, yr=-1.28, yf=1.34, rr=.34, rf=.32, tr=.80, tf=.77, wr=.32, wf=.24, recline=26, tailE=.9,
      sec=dict(zb=[(0, .34), (.10, .18), (.5, .12), (.92, .13), (1, .18)],
        w=[(0, .88), (.10, .98), (.28, 1.01), (.46, .90), (.60, .86), (.78, .93), (.92, .84), (1, .60)],
        zw=[(0, .66), (.30, .58), (.6, .42), (.85, .38), (1, .28)],
        zs=[(0, .98), (.10, 1.0), (.26, .98), (.42, .84), (.60, .76), (.72, .76), (.82, .74), (.92, .56), (1, .32)],
        zc=[(0, .84), (.10, .88), (.28, .92), (.42, .88), (.58, .76), (.74, .64), (.88, .48), (1, .30)],
        zd=[(0, .86), (.10, .90), (.28, .91), (.42, .86), (.58, .73), (.74, .64), (.84, .58), (.92, .46), (1, .30)],
        wt=[(0, .80), (.24, .82), (.5, .70), (.78, .76), (.92, .68), (1, .44)]),
      rake=[.36, .32, .20, .0, .02, .10, .10, .10], crease={3: .9, 4: .8, 5: .9, 6: .3}, endc=.95, tuck=.92)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.08); T = -2.275
    cockpit(S, M, o, -.30, .72, .58, .54, .70, sy=.12, sx=.31, sz=.26, sw=.48, sh=.60, dashw=1.0, steer=True)
    box('panel', (0, T+.06, .70), (1.66, .06, .22), M['gloss'], bevel=.02)
    box('ln1', (0, T+.015, .775), (1.60, .03, .022), M['tail'], bevel=.006)
    for sg in (-1, 1):
        for i in range(3): q = mesh_obj('chev', [(sg*(.40+i*.13), T+.02, .62), (sg*(.46+i*.13), T+.02, .62), (sg*(.52+i*.13), T+.02, .69), (sg*(.46+i*.13), T+.02, .755), (sg*(.40+i*.13), T+.02, .755), (sg*(.46+i*.13), T+.02, .69)], [(0, 1, 2, 3, 4, 5)] if sg > 0 else [(5, 4, 3, 2, 1, 0)], M['tail']); mod(q, 'SOLIDIFY', thickness=.02)
        # fins
        f = mesh_obj('fin', [(sg*.80, -2.26, .94), (sg*.80, -1.34, .94), (sg*.86, -1.72, 1.16), (sg*.90, -2.34, 1.34)], [(0, 1, 2, 3)], M['paint']); mod(f, 'SOLIDIFY', thickness=.045, offset=0); mod(f, 'BEVEL', width=.012, segments=2)
        tube('fl', [(sg*.862, -1.72, 1.175), (sg*.905, -2.35, 1.355)], .012, M['neon'], seg=6); tube('side', [(sg*.985, -1.0+.16, .36), (sg*.92, .0, .30), (sg*.93, .92, .30)], .014, M['neon'], seg=6)
        box('hl', (sg*.52, 2.02, .40), (.42, .05, .022), M['neon'], bevel=.006, rot=(0, 0, -sg*.25)); box('bl', (sg*.62, T+.10, .43), (.36, .12, .10), M['black'], bevel=.02)
        for i in range(5): box('lv', (sg*.44, -1.70+i*.16, .925), (.28, .07, .014), M['black'], rot=(-.3, 0, 0))
        mirror(S, M, sg*.76, .74, .82, sg, s=.7)
    # one big turbine in the middle, glowing down inside
    lathe('tb', [(.12, .10), (.175, -.06), (.19, -.06), (.20, .10)], M['pipe'], seg=36, axis='Y', c=(0, T+.02, .45)); cyl('tbi', (0, T+.05, .45), .15, .06, M['hole'], axis='Y', seg=32)
    lathe('tg', [(.10, 0), (.125, -.01), (.15, 0)], M['neon'], seg=36, axis='Y', c=(0, T+.01, .45)); cyl('cone', (0, T+.0, .45), .06, .10, M['alu'], axis='Y', r2=.01)
    for i in range(9): a = i*2*math.pi/9; b = box('bl', (math.cos(a)*.085, T+.015, .45+math.sin(a)*.085), (.09, .015, .02), M['alu']); b.rotation_euler = (0, -a, 0)
    box('diff', (0, T+.26, .26), (1.36, .24, .13), M['black'], bevel=.02); tail_plate(M, T+.02, .30, 'RX-2093', w=.30, h=.10)
    strip(M, o, -2.0, -.45, .055, lambda y: 1.0, 'neon'); strip(M, o, .95, 2.1, .055, lambda y: 1.0, 'neon')
    windscreen(S, M, .90, .72, .56, .62, .92, .50, mid=.12, r=.012); wheels(S, M)
    for (y, r, tw, w) in ((S['yr'], S['rr'], S['tr'], S['wr']), (S['yf'], S['rf'], S['tf'], S['wf'])):
        for sg in (-1, 1): lathe('ring', [(r*.60, 0), (r*.64, sg*.012), (r*.68, 0)], M['neon'], seg=40, axis='X', c=(sg*(tw+w*.42), y, r))
    return S, M

@car('arancia')
def arancia():
    S = dict(L=4.1, rimCol=0xe8eaec, rim='wire', rimR=.68, interior=0x6a3a1e, interior2=0x241408, yr=-1.12, yf=1.20, rr=.325, rf=.315, tr=.68, tf=.67, wr=.22, wf=.19, recline=12, tailE=.7,
      sec=dict(zb=[(0, .36), (.10, .20), (.5, .15), (.9, .18), (1, .30)],
        w=[(0, .56), (.06, .70), (.14, .80), (.24, .87), (.38, .79), (.54, .76), (.70, .83), (.79, .87), (.92, .74), (1, .46)],
        zw=[(0, .54), (.27, .54), (.5, .48), (.8, .50), (1, .44)],
        zs=[(0, .60), (.07, .74), (.17, .90), (.25, .93), (.38, .78), (.52, .72), (.66, .82), (.78, .90), (.90, .74), (1, .48)],
        zc=[(0, .58), (.08, .69), (.22, .77), (.36, .80), (.50, .78), (.64, .76), (.80, .68), (.92, .58), (1, .46)],
        zd=[(0, .59), (.08, .70), (.22, .77), (.36, .77), (.50, .74), (.64, .74), (.80, .68), (.92, .58), (1, .46)],
        wt=[(0, .38), (.08, .52), (.24, .66), (.5, .60), (.79, .66), (.92, .54), (1, .30)]),
      crease={}, endc=.08, tuck=.88)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.10); T = -2.05; S['swm'] = mat('wood', 0x7a4a22, rough=.3, coat=1.0)
    cockpit(S, M, o, -.46, .50, .56, .54, .76, sy=-.02, sx=.30, sz=.28, sw=.46, sh=.54, hr=False, dashw=1.0)
    for sg in (-1, 1):
        roundlamp(M, sg*.50, T+.08, .63, .062); roundlamp(M, sg*.50, T+.055, .52, .036, 'amber'); roundlamp(M, sg*.56, 1.86, .62, .10, 'head', sg=1, d=.06); 
        tube('rb', [(sg*.40, T-.02, .40), (sg*.42, T-.03, .50), (sg*.60, T+.08, .50), (sg*.60, T+.10, .40)], .016, M['chrome'], seg=8)
        for i in range(4): box('gl', (sg*.80, .66, .56+i*.045), (.03, .20, .018), M['black'], bevel=.004)
        mirror(S, M, sg*.62, .70, .84, sg, chrome=True, s=.85)
    # a side pipe along the right sill, the head fairing behind the driver, the number in its circle
    tube('sp', [(.80, .95, .30), (.885, .70, .27), (.885, -.62, .27), (.90, -.80, .27)], .05, M['pipe'], seg=12); box('spg', (.92, .05, .30), (.02, 1.1, .08), M['alu'], bevel=.008)
    f = sphere('fair', (-.30, -.74, .82), (.19, .62, .27), M['paint'], seg=28, rings=16); strip(M, o, -2.0, -.52, .30, lambda y: 1.0, 'paint2', x=.12); strip(M, o, .70, 1.98, .30, lambda y: 1.0, 'paint2', x=.0)
    num = mat('num', 0x141414, rough=.5)
    for sg in (-1, 1): 
        d = cyl('rd', (sg*.765, -.05, .52), .20, .06, M['paint2'], axis='X', seg=36); text('n', '7', (sg*.80, -.05, .52), .32, num, rot=(math.pi/2, 0, sg*math.pi/2))
    d = cyl('rd', (.13, -1.62, .735), .19, .02, M['paint2'], seg=36); d.rotation_euler = (.20, 0, 0); t = text('n', '7', (.13, -1.64, .748), .30, num, rot=(.20, 0, 0))
    box('pan', (0, T+.05, .54), (.36, .05, .15), M['paint2'], bevel=.02); tail_plate(M, T+.02, .54, '7', w=.30, h=.14); cyl('fc', (-.42, -1.40, .885), .055, .04, M['chrome'], bevel=.008)
    windscreen(S, M, .62, .765, .54, .54, .93, .48, mid=.09, r=.008); box('gri', (0, 2.02, .42), (.52, .06, .16), M['hole'], bevel=.06, seg=4)
    exhaust(M, .92, -.86, .27, r=.05, l=.14); wheels(S, M); return S, M

@car('oro')
def oro():
    S = dict(L=5.15, rimCol=0xe8d8a8, rim='cone', rimR=.60, interior=0xf0e8d8, interior2=0x8a6a3a, yr=-1.38, yf=1.56, rr=.345, rf=.345, tr=.78, tf=.78, wr=.21, wf=.21, recline=14, tailE=.8,
      sec=dict(zb=[(0, .36), (.10, .26), (.5, .22), (.92, .24), (1, .34)],
        w=[(0, .92), (.06, .97), (.24, 1.0), (.50, .975), (.80, .99), (.95, .96), (1, .92)],
        zw=[(0, .66), (.5, .62), (1, .60)],
        zs=[(0, .97), (.10, .985), (.24, .95), (.42, .92), (.62, .92), (.80, .95), (.95, .92), (1, .86)],
        zc=[(0, .86), (.06, .90), (.24, .93), (.42, .93), (.60, .94), (.70, .95), (.84, .93), (.95, .88), (1, .80)],
        zd=[(0, .86), (.06, .90), (.24, .92), (.42, .92), (.60, .93), (.84, .92), (.95, .88), (1, .80)],
        wt=[(0, .84), (.24, .86), (.8, .86), (1, .84)]),
      rake=[.04, .04, .03, .0, .0, -.02, -.02, -.02], crease={4: .35, 5: .5}, endc=.6, tuck=.95)
    M = common(S); o = body(S, M); arches(S, M, o, r=1.10); T = -2.575
    cockpit(S, M, o, -1.10, .62, .76, .74, .92, sy=.10, sx=.38, sz=.42, sw=.58, sh=.58, hr=False, dashw=1.42)
    box('rs', (0, -.86, .62), (1.32, .24, .50), M['int'], bevel=.09, seg=4, rot=(.22, 0, 0)); box('rc', (0, -.60, .52), (1.32, .46, .18), M['int'], bevel=.06, seg=3)
    ww = mat('ww', 0xf2efe6, rough=.5)
    for sg in (-1, 1):
        # the tail fins with their twin bullets
        f = mesh_obj('fin', [(sg*.90, T-.02, .92), (sg*.90, -1.0, .93), (sg*.915, -1.9, 1.08), (sg*.93, T-.16, 1.22), (sg*.92, T-.08, 1.0)], [(0, 1, 2, 3, 4)], M['paint']); mod(f, 'SOLIDIFY', thickness=.10, offset=0); mod(f, 'BEVEL', width=.028, segments=3)
        for z in (1.02, 1.12): lathe('bul', [(.05, .06), (.05, 0), (.036, -.09), (.0, -.15)], M['tail'], seg=20, axis='Y', c=(sg*.92, T-.05, z)).rotation_euler = (-math.pi/2, 0, 0); lathe('br', [(.05, .02), (.062, .0), (.05, -.02)], M['chrome'], seg=20, axis='Y', c=(sg*.92, T-.06, z))
        box('lamp', (sg*.70, T-.03, .74), (.34, .05, .075), M['tail'], bevel=.02, seg=3); box('lc', (sg*.70, T-.015, .74), (.38, .05, .11), M['chrome'], bevel=.02)
        tube('sl', [(sg*.985, T+.2, .70), (sg*.985, .3, .66), (sg*.985, 2.4, .70)], .014, M['chrome'], seg=6); tube('sl2', [(sg*.99, T+.2, .60), (sg*.985, .3, .40), (sg*.985, 2.3, .40)], .010, M['chrome'], seg=6)
        mirror(S, M, sg*.88, .66, 1.05, sg, chrome=True, s=1.15)
        for x in (.52, .74): roundlamp(M, sg*x, 2.56, .70, .085, 'head', sg=1)
        exhaust(M, sg*.62, T-.02, .33, r=.045, l=.22)
        for (ya, r, tw, w) in ((S['yr'], S['rr'], S['tr'], S['wr']), (S['yf'], S['rf'], S['tf'], S['wf'])): lathe('ww', [(r*.70, 0), (r*.74, sg*.008), (r*.88, sg*.006), (r*.90, 0)], ww, seg=40, axis='X', c=(sg*(tw+w*.505), ya, r))
    bumper(M, T-.12, .50, .98, h=.17, over=(-.42, .42), wrap=.40); bumper(M, 2.68, .48, .97, h=.15, front=True, over=(-.4, .4), wrap=.40)
    box('gr', (0, T-.01, .74), (.96, .03, .11), M['chrome'], bevel=.01)
    for i in range(16): box('gb', (-.45+i*.06, T-.03, .74), (.02, .02, .09), M['trim'])
    # just married: a red 囍 on the boot lid, ribbons, and tins on strings behind
    red = mat('xi', 0xd8182a, rough=.5); gd = mat('xig', 0xffd84a, rough=.35, metal=.3)
    p = box('xip', (0, T+.10, .885), (.46, .46, .02), red, bevel=.01, rot=(1.05, 0, 0)); p.location = (0, T-.045, 1.035); b = box('xib', (0, T-.052, 1.038), (.42, .42, .012), gd, bevel=.004, rot=(1.05, 0, 0)); c = box('xic', (0, T-.058, 1.041), (.39, .39, .012), red, bevel=.004, rot=(1.05, 0, 0))
    text('xit', '囍', (0, T-.072, 1.045), .36, gd, rot=(1.05+math.pi/2-1.05-.52, 0, 0)).rotation_euler = (1.05, 0, 0)
    for sg in (-1, 1): sphere('bow', (sg*.09, T+.06, 1.24), (.10, .05, .065), red, seg=16, rings=10); tube('rib', [(sg*.05, T+.05, 1.22), (sg*.40, -1.5, .975), (sg*.62, -1.16, .95)], .010, red, seg=5)
    sphere('bown', (0, T+.05, 1.24), .045, red)
    tn = mat('tin', 0xc8ccd0, rough=.25, metal=1); tc = [mat('tin1', 0xe8432a, rough=.4), mat('tin2', 0x2a8a4a, rough=.4), mat('tin3', 0xf2c21a, rough=.4)]
    for i, (x, y) in enumerate(((-.30, -.42), (.05, -.56), (.34, -.36), (-.10, -.30))):
        c = cyl('can', (x, T+y, .055), .05, .13, tc[i % 3], axis='X', seg=18, bevel=.006); c.rotation_euler = (0, math.pi/2, .4*(i-1)); cyl('cant', (x+.066*math.cos(.4*(i-1)), T+y+.066*math.sin(.4*(i-1)), .055), .046, .012, tn, axis='X', seg=18).rotation_euler = (0, math.pi/2, .4*(i-1)); tube('str', [(x*.3, T-.10, .42), (x, T+y, .10)], .006, M['trim'], seg=4)
    tail_plate(M, T-.165, .50, 'OR-0520'); windscreen(S, M, .86, .945, .80, .44, 1.33, .70, chrome=True, mid=.12, r=.02); wheels(S, M); return S, M
