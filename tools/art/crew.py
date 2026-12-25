"""The two in every car: small jointed puppets in the seats, their hair and scarves in the wind."""
from artlib import *
SK = dict(a=0xf0c39a, b=0xdca77c, c=0xc08a5e, d=0xf5d0ac)
CREW = dict(
  rosso=[dict(hair=0x241812, shirt=0xf4f4f0, style='short', shades=1), dict(hair=0x4a2a16, shirt=0xe03a3a, style='long', skin='d')],
  vespa=[dict(hair=0xe0c458, shirt=0x24242c, style='slick', shades=1), dict(hair=0x9a2050, shirt=0xf4c820, style='bob')],
  argento=[dict(hair=0xdcdcd6, shirt=0x8a6a4a, style='bald', shades=1, scarf=0xf2e8d0, cap=0x8a7048), dict(hair=0xe8e8e2, shirt=0xc84a6a, style='perm', hat=0xf2e2b0, band=0xc84a6a)],
  ballena=[dict(hair=0x1a1410, shirt=0x2e2e34, style='short', cap=0xe03a2a, big=1.14, tank=1), dict(hair=0x3a2a1a, shirt=0xf27a1a, style='spike', tank=1)],
  bamboo=[dict(hair=0x2a1a10, shirt=0x3ac8d8, style='pony'), dict(hair=0x5a321a, shirt=0xf2e8d0, style='long', scarf=0xf27aa8)],
  blanco=[dict(hair=0x1a1410, shirt=0x2ab4c8, style='spike', skin='c', tank=1), dict(hair=0x1c1612, shirt=0xffffff, style='long', skin='c', flower=0xf2508a)],
  adler=[dict(hair=0x1a1410, shirt=0x2a3a6a, style='short', police=1, shades=1), dict(hair=0x2a1a10, shirt=0xe8e8e0, style='short')],
  raiden=[dict(hair=0x18181c, shirt=0x26e0f0, style='helmet', helm=0x2a2a3a, vis=0x3af0ff), dict(hair=0xff4ab8, shirt=0x7a3ad8, style='bob')],
  arancia=[dict(hair=0x7a3018, shirt=0xf4f4f0, style='pony', scarf=0xe0302a, goggles=1), dict(dog=1)],
  oro=[dict(hair=0x1a1410, shirt=0x1c1c24, style='slick', collar=1), dict(hair=0x1a1410, shirt=0xffffff, style='bun', veil=1, skin='d')])

def limb(a, b, r0, r1, m, p): return tube('l', [a, b], r0, m, seg=10, parent=p, taper=[1, r1/r0])
def person(o, x, y, z, side, pose='idle', ph=0, wind=1.0, S=None):
    """seated at the hip point; side -1 the driver (left).  ph 0..2 is the phase of the wind"""
    root = empty('p', (x, y, z)); k = 1.1*o.get('big', 1); root.scale = (k, k, k); q = lambda n, c, **kw: mat(f'{n}_{c:06x}', c, **kw)
    skin = q('skin', SK[o.get('skin', 'a')], rough=.55, sub=.12); sh = q('shirt', o['shirt'], rough=.8); hair = q('hair', o['hair'], rough=.42, spec=.6)
    lean = {'idle': 0, 'cheer': -.05, 'scared': .12}.get(pose, 0)
    # torso
    prof = [(.0, .0), (.145, .0), (.150, .10), (.150, .22), (.180, .36), (.165, .45), (.075, .495), (.05, .51)]
    t = lathe('torso', prof, sh, seg=20, parent=root); t.scale = (1, .62, 1); mod(t, 'SUBSURF', levels=1, render_levels=1)
    if o.get('tank'):
        for s in (-1, 1): sphere('sho', (s*.165, 0, .405), (.062, .062, .06), skin, parent=root)
    if o.get('collar'): cyl('col', (0, .0, .50), .06, .05, q('w', 0xffffff), parent=root, seg=16)
    cyl('neck', (0, .0, .53), .048, .10, skin, parent=root, seg=14)
    H = empty('head', (0, .015, .655)); H.parent = root
    turn = {'back': .0}.get(pose, 0); H.rotation_euler = ({'cheer': -.12, 'scared': .2}.get(pose, 0), 0, turn+(.10*side if pose == 'cheer' else 0))
    sphere('skull', (0, 0, 0), (.092, .108, .118), skin, seg=24, rings=16, parent=H)
    for s in (-1, 1): sphere('ear', (s*.094, .0, -.005), (.016, .026, .034), skin, seg=10, rings=8, parent=H)
    sphere('nose', (0, .108, -.01), (.016, .02, .02), skin, seg=8, rings=6, parent=H)
    if o.get('shades') or o.get('goggles'):
        g = q('shade', 0x101014 if not o.get('goggles') else 0x7a3a1a, rough=.15, coat=1)
        for s in (-1, 1): box('gl', (s*.040, .100, .018), (.066, .022, .040), g, bevel=.01, parent=H); box('gt', (s*.097, .045, .02), (.008, .11, .012), g, parent=H)
        if o.get('goggles'): lathe('gst', [(.102, -.012), (.108, -.008), (.108, .008), (.102, .012)], q('strp', 0x4a2a16), seg=28, c=(0, 0, .02), parent=H).scale = (1, 1.12, 1)
    if not o.get('helm'):
        for s in (-1, 1): sphere('eye', (s*.034, .099, .015), (.011, .008, .014), q('eye', 0x181014), seg=8, rings=6, parent=H)
    # ---- hair: a cap of it, then what the wind can lift
    st = o['style']; w = math.sin; P = ph*2*math.pi/3
    cap = lambda sx=1.0, sz=1.0, dz=.018, dy=-.012: sphere('hc', (0, dy, dz), (.102*sx, .114*sx, .118*sz), hair, seg=24, rings=16, parent=H)
    def lock(a, r, l, up, wd, th, seed, back=1.0):
        """one tapering lock from the crown's edge, streaming back"""
        pts = []; n = 7; x0, z0 = math.sin(a)*r, math.cos(a)*r*1.0
        for i in range(n):
            u = i/(n-1); sway = math.sin(P+seed*1.7+u*4.2)*.030*u*wind*(l/.3)
            pts.append((x0+math.sin(a)*wd*u+sway, -.055-l*u*back, z0+up*u-(1-wind*.75)*l*u*u*1.1+math.cos(P+seed+u*3.4)*.026*u*wind))
        return tube('lk', pts, th, hair, seg=8, parent=H, taper=[1, 1.1, 1.05, .92, .72, .45, .12])
    if st == 'short' and o.get('cap') is not None: sphere('hc', (0, -.012, -.012), (.099, .108, .085), hair, seg=24, rings=16, parent=H)
    elif st == 'short': cap(1.0, 1.0); [lock(a, .095, .055, .012, .01, .026, i, 1) for i, a in enumerate((-1.9, -1.2, -.6, 0, .6, 1.2, 1.9))]
    if st == 'slick': cap(1.0, 1.03); [lock(a, .085, .085, -.03, .0, .028, i, 1) for i, a in enumerate((-1.5, -.9, -.3, .3, .9, 1.5))]
    if st == 'spike':
        cap(1.0, .98)
        for i in range(16):
            a = i*2.4; r = .05+.05*((i*7) % 5)/5; e = Vector((math.cos(a)*r, math.sin(a)*r-.02, .10)); d = Vector((math.cos(a)*.5, -.75+math.sin(a)*.2+math.sin(P+i)*.12, .75)).normalized()*.075
            tube('sp', [e*.8, e+d*.5, e+d], .024, hair, seg=6, parent=H, taper=[1, .8, .05])
    if st == 'long':
        cap(1.05, 1.03)
        for i, a in enumerate((-2.3, -1.9, -1.5, -1.1, -.7, -.35, 0, .35, .7, 1.1, 1.5, 1.9, 2.3)): lock(a, .088, .27+.05*((i*5) % 3)/2, .05-.03*abs(a), .05, .031, i)
        for i, a in enumerate((-2.0, -1.2, -.4, .4, 1.2, 2.0)): lock(a, .05, .22, .02, .03, .034, i+20)
    if st == 'bob':
        cap(1.10, 1.06)
        for i, a in enumerate((-2.4, -2.0, -1.5, -1.0, -.5, 0, .5, 1.0, 1.5, 2.0, 2.4)): lock(a, .092, .13, -.02, .035, .034, i)
    if st == 'pony':
        cap(1.0, 1.0); sphere('tie', (0, -.12, .035), .028, q('tie', 0xf2508a), seg=10, rings=8, parent=H)
        for i in range(7):
            pts = [(0, -.12, .035)]; 
            for j in range(1, 8): u = j/7; pts.append((math.sin(P+u*4.4+i*.4)*.05*u+(i-3)*.012*u, -.12-.27*u, .035+.05*math.sin(u*2.4)+math.cos(P+u*3.6+i)*.035*u-(1-wind)*.2*u))
            tube('pt', pts, .025, hair, seg=8, parent=H, taper=[.8, 1.1, 1.15, 1.1, .95, .75, .5, .1])
    if st == 'perm':
        for i in range(34):
            a = i*2.399963; zz = 1-1.35*(i+.5)/34; r = math.sqrt(max(0, 1-zz*zz)); sphere('cu', (math.cos(a)*r*.095, math.sin(a)*r*.10-.014, zz*.10+.022), .034, hair, seg=10, rings=8, parent=H)
    if st == 'bald':
        for i in range(9): a = math.pi*(1.02+.96*i/8); sphere('bh', (math.cos(a)*.092, math.sin(a)*.092, -.02), (.026, .026, .034), hair, seg=10, rings=8, parent=H)
    if st == 'bun':
        cap(1.02, 1.0); sphere('bun', (0, -.09, .085), (.052, .05, .05), hair, parent=H)
    if o.get('cap') is not None:
        c = q('cap', o['cap'], rough=.8); s = sphere('cp', (0, -.004, .034), (.106, .118, .100), c, seg=24, rings=14, parent=H); box('brim', (0, .135 if not o.get('capb') else -.13, .045), (.15, .10, .014), c, bevel=.02, parent=H, rot=(-.15, 0, 0)); sphere('btn', (0, 0, .134), .012, c, parent=H, seg=8, rings=6)
    if o.get('police'):
        c = q('pc', 0x1e2c58, rough=.6); cyl('pcb', (0, 0, .070), .104, .045, q('pcb', 0x14141a, rough=.4), parent=H, seg=28); lathe('pct', [(.104, 0), (.135, .035), (.125, .055), (0, .066)], c, seg=28, c=(0, 0, .09), parent=H); box('pv', (0, .13, .06), (.13, .07, .012), q('pcb', 0x14141a), bevel=.02, rot=(-.4, 0, 0), parent=H); cyl('bd', (0, .118, .118), .018, .01, q('gold', 0xf2c84a, metal=.8, rough=.3), axis='Y', parent=H, seg=12)
    if o.get('hat') is not None:
        c = q('hat', o['hat'], rough=.85, noise=(.1, 40)); lathe('ht', [(.30, -.03), (.24, .0), (.13, .02), (.115, .03), (.108, .10), (.08, .125), (0, .13)], c, seg=32, c=(0, -.01, .055), parent=H); lathe('hb', [(.118, .028), (.119, .052)], q('hband', o['band']), seg=32, c=(0, -.01, .055), parent=H)
        for i in range(2): tube('hr', [(.02*(i*2-1), -.12, .09), (.05*(i*2-1)+math.sin(P)*.02, -.24, .085+math.cos(P+i)*.02), (.06*(i*2-1)+math.sin(P+1)*.04, -.36, .06+math.cos(P+1+i)*.03)], .014, q('hband', o['band']), seg=6, parent=H)
    if o.get('flower') is not None:
        for i in range(5): a = i*2*math.pi/5; sphere('fl', (.085+math.cos(a)*.024, -.01, .055+math.sin(a)*.024), (.02, .012, .02), q('fl', o['flower'], rough=.5), seg=10, rings=6, parent=H)
        sphere('flc', (.092, -.012, .055), .012, q('flc', 0xffe04a), seg=8, rings=6, parent=H)
    if o.get('helm') is not None:
        sphere('hm', (0, -.004, .012), (.128, .140, .138), q('helm', o['helm'], rough=.2, coat=1), seg=28, rings=18, parent=H); box('hv', (0, .10, .015), (.17, .10, .075), mat('vis', o['vis'], rough=.1, emit=o['vis'], estr=.8), bevel=.03, seg=3, parent=H); tube('hs', [(0, .10, .115), (0, 0, .152), (0, -.10, .10), (0, -.142, .0)], .010, mat('vis', o['vis'], emit=o['vis'], estr=.8), seg=6, parent=H)
    if o.get('veil'):
        v = q('veil', 0xffffff, rough=.7, alpha=.72); n, m2 = 11, 9; V = []; F = []
        for i in range(n):
            u = i/(n-1)
            for j in range(m2): b = -1+2*j/(m2-1); V.append((b*(.088+.10*u)+math.sin(P+u*5)*.035*u, -.075-.05*math.sin(min(1, u*3)*1.57)-.24*u*u, .105-.05*b*b-.30*u+.10*u*u+math.cos(P+u*5.2+b*2.4)*.030*u))
        for i in range(n-1):
            for j in range(m2-1): a = i*m2+j; F.append((a, a+1, a+m2+1, a+m2))
        mesh_obj('veil', V, F, v, smooth=True, parent=H); 
        for i in range(7): sphere('tr', ((i-3)*.024, -.03, .128-.004*(i-3)**2), .014, q('pearl', 0xfff6f0, rough=.2, coat=1), seg=8, rings=6, parent=H)
    if o.get('scarf') is not None:
        c = q('scarf', o['scarf'], rough=.8); lathe('sc', [(.062, -.03), (.082, 0), (.062, .035)], c, seg=20, c=(0, 0, .53), parent=root)
        for j in (0, 1):
            V = []; F = []; n = 10
            for i in range(n): u = i/(n-1); cx = (.03 if j else -.03)+math.sin(P+u*5+j)*.05*u; cz = .54+.05*u+math.cos(P+u*4.6+j*1.3)*.05*u-(1-wind)*.3*u; V += [(cx-.035, -.07-.40*u*(1-.2*j), cz), (cx+.035, -.07-.40*u*(1-.2*j), cz+.02)]
            for i in range(n-1): F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
            s = mesh_obj('scf', V, F, c, smooth=True, parent=root); mod(s, 'SOLIDIFY', thickness=.008)
    # ---- arms: shoulder, elbow, wrist; the hand carries on in the line of the forearm
    slv = skin if o.get('tank') else sh
    def arm(s, elbow, wrist, hand='fist', bare=False):
        a = Vector((s*.170, 0, .405)); e, wv = Vector(elbow), Vector(wrist); limb(a, e, .046, .038, slv, root); sphere('el', e, .038, slv if not o.get('tank') else skin, seg=10, rings=8, parent=root)
        limb(e, wv, .034, .027, skin if (o.get('tank') or bare) else slv, root); d = (wv-e).normalized(); hc = wv+d*.045
        if hand == 'fist': sphere('hd', hc, (.036, .036, .040), skin, seg=12, rings=8, parent=root)
        elif hand == 'thumb': sphere('hd', hc, (.036, .034, .036), skin, seg=12, rings=8, parent=root); limb(hc+Vector((0, .0, .02)), hc+Vector((0, .0, .085)), .013, .011, skin, root)
        elif hand == 'open':
            sphere('hd', hc, (.034, .018, .040), skin, seg=12, rings=8, parent=root)
            for i in range(4): b = hc+Vector(((i-1.5)*.017, 0, 0))+d*.022; limb(b, b+d*.062+Vector(((i-1.5)*.010, 0, 0)), .0095, .008, skin, root)
            limb(hc+Vector((-s*.026, 0, 0)), hc+Vector((-s*.056, 0, 0))+d*.03, .0105, .008, skin, root)
    wheelY, wheelZ = .40, .32
    rest = lambda s: arm(s, (s*.215, .06, .17), (s*.10, .27, .13))
    drive = lambda s: arm(s, (s*.225, .14, .24), (s*.125, .345, .315))
    base = drive if side < 0 else rest
    up = {0: 0, 1: .035, 2: -.03}[ph % 3]
    if pose == 'idle': base(-1); base(1)
    elif pose == 'scared': arm(-1, (-.235, .08, .47), (-.12, .05, .66), 'open'); arm(1, (.235, .08, .47), (.12, .05, .66), 'open')
    elif pose == 'thumb': base(-side if side > 0 else 1) if False else base(1); arm(-1, (-.33, .01, .44), (-.405, .0, .66), 'thumb')
    elif pose == 'fist': base(-1); arm(1, (.30, .02, .50+up*.6), (.255, -.01, .80+up), 'fist')
    elif pose == 'dfist': arm(-1, (-.30, .02, .50+up*.6), (-.255, -.01, .80+up), 'fist'); arm(1, (.225, .14, .24), (.125, .345, .315))
    elif pose == 'wave': base(-1); arm(1, (.31, .0, .50), (.37+(ph-1)*.075, -.02, .78), 'open')
    elif pose == 'vee':   # the inside arm goes up straighter, so it never meets the driver's
        arm(-1, (-.235, .02, .57+up*.5), (-.245, -.01, .85+up), 'open'); arm(1, (.30, .02, .52+up*.5), (.385, -.01, .82+up), 'open')
    return root

def dog(x, y, z, ph=0, pose='idle'):
    root = empty('dog', (x, y, z+.10)); f = mat('fur', 0xd89048, rough=.9, noise=(.12, 30)); w = mat('furw', 0xf6e8d0, rough=.9); dk = mat('furd', 0x8a4a1c, rough=.9); P = ph*2*math.pi/3
    lathe('b', [(0, 0), (.13, .02), (.145, .14), (.12, .32), (.10, .40), (0, .44)], f, seg=20, parent=root).scale = (1, .8, 1)
    H = empty('h', (0, .05, .52)); H.parent = root; H.rotation_euler = (-.10+(.12*math.sin(P) if pose != 'idle' else 0), .10*math.sin(P) if pose != 'idle' else 0, 0)
    sphere('hd', (0, 0, 0), (.115, .118, .108), f, parent=H); sphere('sn', (0, .12, -.035), (.055, .075, .045), w, parent=H); sphere('ns', (0, .19, -.02), (.018, .014, .014), mat('blk', 0x141014, rough=.3), parent=H, seg=10, rings=8)
    for s in (-1, 1):
        e = [(s*.085, -.01, .06), (s*.15, -.08+math.sin(P)*.01, .065+.03*math.cos(P+s)), (s*.17, -.18, .05+.05*math.cos(P+s+.6))]; tube('er', e, .042, dk, seg=8, parent=H, taper=[1, 1.1, .5])
        sphere('gg', (s*.045, .098, .025), (.036, .02, .032), mat('gog', 0x3ab0e8, rough=.1, coat=1), parent=H, seg=12, rings=8)
    lathe('gs', [(.116, -.012), (.121, 0), (.116, .012)], mat('gst', 0x3a2414), seg=24, c=(0, 0, .025), parent=H)
    lathe('cl', [(.10, -.02), (.118, 0), (.10, .02)], mat('collar', 0xe0302a), seg=20, c=(0, .02, .40), parent=root)
    for j in (0, 1): tube('bt', [(0, -.10, .40), (.03+.04*j+math.sin(P+j)*.03, -.22, .41+math.cos(P)*.03), (.02+math.sin(P+1+j)*.05, -.34, .38+math.cos(P+1)*.04)], .020, mat('collar', 0xe0302a), seg=6, parent=root, taper=[1, 1, .4])
    return root

def seated(id, S_seat, pose='idle', ph=0, wind=1.0, who=(0, 1)):
    sx, sy, sz = S_seat; c = CREW[id]
    for i in who:
        o = c[i]; x = (-1 if i == 0 else 1)*sx
        if o.get('dog'): dog(x, sy+.08, sz+.02, ph, pose); continue
        ps = pose
        if pose in ('fist', 'wave', 'vee') and i == 0: ps = 'idle'
        if pose == 'thumb' and i == 1: ps = 'idle'
        if pose == 'goal': ps = 'vee' if i == 1 else 'dfist'
        person(o, x, sy+.06, sz+.10, -1 if i == 0 else 1, ps, ph, wind)
