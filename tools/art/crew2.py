"""The two in every car, second edition: bigger heads, faces that show what they feel, hair that streams, hands in line with the arm."""
from artlib import *
import random as _r
SK = dict(a=0xf2c49c, b=0xe0aa80, c=0xc48c60, d=0xf8d6b6)
CREW = dict(
  rosso=[dict(hair=0x2a1c18, shirt=0xf6f6f2, style='messy', shades=1), dict(hair=0x7a4220, shirt=0xffd23a, style='long', skin='d', band=0xffffff, sex='f', bare=1)],
  vespa=[dict(hair=0xf0cc58, shirt=0x2a2a34, style='slick', shades=1, jacket=0xd8202a), dict(hair=0xc02a68, shirt=0xffffff, style='bob', sex='f', skin='d', choker=0x1a1a20)],
  argento=[dict(hair=0xe4e4e0, shirt=0x9a7248, style='bald', shades=1, scarf=0xf6ecd2, cap=0x8a7048, tash=0xe4e4e0, old=1), dict(hair=0xeceae6, shirt=0xe05a7a, style='perm', hat=0xfaeec0, hband=0xe05a7a, sex='f', skin='d', old=1)],
  ballena=[dict(hair=0x1a1410, shirt=0xf2f2ee, style='short', capb=0xe03a2a, big=1.12, tank=1, skin='b', beard=0x1a1410), dict(hair=0xf08a2a, shirt=0xff7a1a, style='spike', tank=1)],
  bamboo=[dict(hair=0x33211a, shirt=0xffb52a, style='pony', sex='f', skin='d'), dict(hair=0x8a4a24, shirt=0xfaf0dc, style='long', scarf=0xf46aa0, sex='f', skin='d')],
  blanco=[dict(hair=0x2a201a, shirt=0x18b8cc, style='messy', skin='c', tank=1, shades=1, bleach=0xf0c060), dict(hair=0x1c1612, shirt=0xff6a8a, style='long', skin='c', flower=0xff4a8a, sex='f', bare=1)],
  adler=[dict(hair=0x1a1410, shirt=0x3a5aa0, style='short', police=1, shades=1), dict(hair=0x2a1a10, shirt=0xeaeae4, style='short', glasses=1, tie=0xc02a3a)],
  raiden=[dict(hair=0x18181c, shirt=0x28d8ec, style='none', helm=0x343448, vis=0x3af0ff), dict(hair=0xff4ab8, shirt=0xf2f2ff, style='bob', phones=0x3af0ff, sex='f', skin='d')],
  arancia=[dict(hair=0x9a3a1c, shirt=0xf6f6f2, style='pony', scarf=0xe0302a, goggles=1, leathcap=0x7a4a26, sex='f', skin='d'), dict(dog=1)],
  oro=[dict(hair=0x1a1410, shirt=0x22222c, style='slick', collar=1, bow=0xf6f6f2), dict(hair=0x1c1410, shirt=0xffffff, style='bun', veil=1, skin='d', sex='f', bare=1)])
def q(n, c, **kw): return mat(f'{n}_{c:06x}', c, **kw)
def limb(a, b, r0, r1, m, p): return tube('limb', [a, b], r0, m, seg=12, parent=p, taper=[1, r1/r0])
def bend(P, k=5):
    out = []; n = len(P); g = lambda i: Vector(P[max(0, min(n-1, i))])
    for i in range(n-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for j in range(k): t = j/k; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(Vector(P[-1])); return out
def lock(H, pts, r, m, tap=None):
    P = bend(pts, 8); n = len(P); t = tap or (.55, 1.0, .95, .7, .12); T = [np.interp(i/(n-1), np.linspace(0, 1, len(t)), t) for i in range(n)]; return tube('lock', P, r, m, seg=18, parent=H, taper=T)
HX, HY, HZ = .122, .130, .140
def hairshell(H, m, k=1.06, front=.36, low=-.45, back=-.75):
    """the hair lying on the skull, with a hairline over the brow and round the ears"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1); me = bpy.data.meshes.new('hs')
    dead = []
    for v in bm.verts:
        x, y, z = v.co; f = (y+1)/2; line = back+(front-back)*max(0, min(1, (y+.35)/1.0))**.8
        if abs(x) > .75 and y > -.1: line = max(line, -.05)
        if z < line: dead.append(v)
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = bpy.data.objects.new('hs', me); link(o); o.parent = H; o.scale = (HX*k, HY*k, HZ*k); me.materials.append(m); mod(o, 'SOLIDIFY', thickness=.06, offset=1); return o
def face(H, o, mood='smile'):
    """brows, eyes, nose, mouth: laid on the front of the head"""
    dk = q('ink', 0x20141c, rough=.6); wh = q('eyew', 0xfdfdfa, rough=.2); ir = q('iris', o.get('iris', 0x4a2a18), rough=.1); lip = q('lip', 0xd84a58 if o.get('sex') == 'f' else 0xa84a42, rough=.4); mo = q('mouth', 0x5a1420, rough=.6)
    def on(x, z, d=0):      # the skull or the jaw, whichever stands out there
        yy = math.sqrt(max(.02, 1-(x/HX)**2-(z/HZ)**2))*HY; j = 1-(x/(HX*.80))**2-((z+.058)/(HZ*.70))**2
        if j > 0: yy = max(yy, .018+math.sqrt(j)*HY*.84)
        return (x, yy+d, z)
    big = {'wow': 1.25, 'smile': 1.0, 'grin': 1.0, 'calm': .95}.get(mood, 1); f = 1.12 if o.get('sex') == 'f' else 1.0
    if not (o.get('shades') or o.get('helm')):
        for s in (-1, 1):
            x, y, z = on(s*.050, .006); e = sphere('eye', (x, y-.012, z), (.023*f, .018, .031*big*f), wh, seg=18, rings=12, parent=H); e.rotation_euler = (0, 0, -s*.30); a = sphere('ir', (x*.96, y+.0005, z-.002), (.0145*f, .008, .021*big*f if mood != 'wow' else .016), ir, seg=14, rings=8, parent=H); a.rotation_euler = (0, 0, -s*.30); sphere('gli', (x*.96-.004, y+.008, z+.008), (.005, .003, .006), wh, seg=8, rings=6, parent=H)
            tube('lash', [on(s*.027, .032*big, .003), on(s*.040, .041*big, .004), on(s*.060, .041*big, .004), on(s*.078, .026*big, .002)], .0052 if o.get('sex') == 'f' else .0040, dk, seg=6, parent=H)
    for s in (-1, 1):
        up = {'wow': .018, 'grin': .006}.get(mood, .0); tube('brow', [on(s*.024, .064+up, .003), on(s*.050, .072+up, .004), on(s*.080, .056+up*.6, .001)], .0050 if o.get('sex') == 'f' else .0080, q('brow', o.get('tash', o['hair'])), seg=6, parent=H, taper=[1, 1, .5])
    sphere('nose', (0, on(0, -.022)[1]-.004, -.022), (.013, .016, .013), q('skin', SK[o.get('skin', 'a')]), seg=12, rings=8, parent=H)
    for s in (-1, 1): x, y, z = on(s*.072, -.040); sphere('blush', (x, y-.004, z), (.020, .006, .012), q('blush', 0xf09a8a, rough=.8), seg=12, rings=8, parent=H)
    if mood in ('grin', 'wow'):
        w = .036 if mood == 'grin' else .022; h = .020 if mood == 'grin' else .032; x, y, z = on(0, -.066); sphere('mo', (0, y-.004, z-.004), (w, .012, h), mo, seg=18, rings=10, parent=H); 
        if mood == 'grin': box('teeth', (0, y+.007, z+.008), (w*1.45, .006, .011), wh, bevel=.003, parent=H)
        sphere('ton', (0, y+.004, z-.014), (w*.6, .006, h*.35), lip, seg=12, rings=6, parent=H)
    else: tube('smile', [on(-.034, -.058, .002), on(-.016, -.070, .004), on(0, -.073, .005), on(.016, -.070, .004), on(.034, -.058, .002)], .0045, lip, seg=6, parent=H, taper=[.5, 1, 1.2, 1, .5])
    if o.get('tash'):
        for s in (-1, 1): lock(H, [on(s*.004, -.042, .006), on(s*.030, -.050, .010), on(s*.060, -.044, .004)], .015, q('hair', o['tash']), (1, 1, .3))
    if o.get('beard'): 
        for i in range(9): a = (i-4)*.30; x = math.sin(a)*HX*.92; lock(H, [(x, math.cos(a)*HY*.86, -.066), (x*.9, math.cos(a)*HY*.90, -.115), (x*.7, math.cos(a)*HY*.80, -.155)], .026, q('hair', o['beard']), (1, 1, .4))
    if o.get('shades') or o.get('glasses'):
        g = q('shade', 0x14141c, rough=.1, coat=1) if o.get('shades') else q('frame', 0x20202a, rough=.3)
        for s in (-1, 1):
            x, y, z = on(s*.050, .010)
            if o.get('shades'): b = box('gl', (x, y+.006, z), (.074, .014, .050), g, bevel=.016, seg=3, parent=H); b.rotation_euler = (0, 0, -s*.30); c = box('glg', (x-.012, y+.0145, z+.010), (.024, .003, .010), q('glint', 0x9ad0f0), bevel=.003, parent=H); c.rotation_euler = (0, -.5, -s*.30)
            else: c = lathe('fr', [(.030, 0), (.033, .003), (.036, 0)], g, seg=24, c=(x, y+.010, z), parent=H); c.rotation_euler = (math.pi/2, 0, -s*.30)
            tube('arm', [on(s*.085, .014, .008), (s*(HX+.008), .02, .016), (s*(HX+.006), -.04, .008)], .005, g, seg=6, parent=H)
        box('br', (0, HY+.010, .016), (.026, .010, .008), g, parent=H)
def hair(H, o, P, wind, seed=1, near=1.0):
    st = o['style']; m = q('hair', o['hair'], rough=.4, spec=.6); R = _r.Random(seed); S_, C_ = math.sin, math.cos
    if st == 'none': return
    if st in ('messy', 'spike', 'short', 'slick', 'long', 'bob', 'pony', 'bun'): hairshell(H, m, 1.05, .42 if st != 'slick' else .52, back=-.62 if st in ('short', 'messy', 'spike', 'slick') else -.80)
    def at(a, el, k=1.03): return Vector((S_(a)*C_(el)*HX*k, C_(a)*C_(el)*HY*k, S_(el)*HZ*k))      # a = 0 is the brow, pi the nape
    if st == 'messy':
        for i in range(24):
            a = R.uniform(0, 2*math.pi); el = R.uniform(.15, 1.35); p = at(a, el); out = p.normalized(); f = .028+R.random()*.034; lock(H, [p*.93, p+out*f*.7+Vector((0, -.02, .012)), p+out*f+Vector((R.uniform(-.02, .02), -.05-.02*S_(P+i), .0+.01*C_(P+i*2)))], .036, m, (1, .9, .1))
        for i in range(7): a = (i-3)*.24; p = at(a, .52); lock(H, [p, p+Vector((a*.04, .035, .0)), p+Vector((a*.07+.012*S_(P), .030, -.045))], .024, m, (1, .9, .1))
        if o.get('bleach'):
            for i in range(9): a = R.uniform(2.2, 4.1); p = at(a, R.uniform(.4, 1.2)); out = p.normalized(); lock(H, [p, p+out*.05, p+out*.075+Vector((0, -.05, 0))], .022, q('hair', o['bleach']), (1, .9, .1))
    if st == 'spike':
        for i in range(30):
            a = i*2.399963; el = .20+1.25*((i*7) % 30)/30; p = at(a, el); out = p.normalized(); lock(H, [p*.92, p+out*.05+Vector((0, -.008, .012)), p+out*(.10+.012*S_(P+i))+Vector((0, -.035, .02))], .032, m, (1, .8, .08))
    if st == 'short':
        for i in range(16): a = math.pi+(i-7.5)*.26; p = at(a, -.05-.25*(i % 2)); lock(H, [p*1.0, p+Vector((0, -.012, -.03)), p*1.02+Vector((0, -.012-.004*S_(P+i), -.062))], .026, m, (1, .9, .2))
        for i in range(8): a = (i-3.5)*.22; p = at(a, .55); lock(H, [p, p+Vector((.01, .022, .012)), p+Vector((.022, .028, -.018))], .024, m, (1, .9, .1))
    if st == 'slick':
        for i in range(15): x = (i-7)*.155; p0 = at(x, .62, 1.04); p1 = at(x*1.05 if abs(x) < .1 else x*1.1, 1.35, 1.08); a = math.pi+(-x)*1.1; p2 = at(a, .55, 1.10); p3 = at(a, -.45, 1.12)+Vector((0, -.018-.008*S_(P+i), -.01)); lock(H, [p0, p1, p2, p3], .024, m, (.7, 1.05, 1, .15))
    if st == 'long':
        for i in range(19):          # a heavy fall from the crown, lifted by the wind
            t = (i-9)/9; a = math.pi+t*1.75; p = at(a, .35-.25*abs(t), 1.02); ph_ = P+t*2.2; L = .46-.10*abs(t); lf = wind*(1 if abs(t) < .8 else .8)
            lock(H, [at(a, 1.15, 1.0), p+Vector((0, -.015, .01)), p+Vector((t*.030, (-.10-.05*lf)*near, .005-.05*(1-lf)+.012*S_(ph_))), p+Vector((t*.055+.02*S_(ph_+1), (-.10-L*.42*lf)*near, -.002-.19*(1-lf)+.024*S_(ph_+.8))), p+Vector((t*.045+.035*S_(ph_+2), (-.10-L*.86*lf)*near, +.010-.31*(1-lf)+.030*S_(ph_+2.0)))], .044, m, (.55, 1.1, 1.05, .8, .08))
        for s in (-1, 1): p = at(s*1.15, .25, 1.05); lock(H, [at(s*.35, .95), p, p+Vector((s*.012, -.03, -.09)), p+Vector((s*.020, -.09-.02*S_(P), -.16))], .026, m, (.6, 1, .9, .1))
        for i in range(6): a = (i-2.5)*.25; p = at(a, .62); lock(H, [at(a, 1.0), p+Vector((0, .012, 0)), p+Vector((a*.02, .012, -.040))], .024, m, (.7, 1, .15))
    if st == 'bob':
        for i in range(17):
            t = (i-8)/8; a = math.pi+t*2.05; p = at(a, .45, 1.03); ph_ = P+t*2.5; lock(H, [at(a, 1.2), p, p+Vector((S_(a)*.030, C_(a)*.030-.012, -.09)), p+Vector((S_(a)*.022, C_(a)*.022-.035*wind-.01*S_(ph_), -.165+.018*S_(ph_)))], .044, m, (.55, 1.1, 1.15, .5))
        for i in range(8): a = (i-3.5)*.21; p = at(a, .60, 1.05); lock(H, [at(a, 1.1), p, p+Vector((a*.02, .008, -.050))], .025, m, (.7, 1.05, .5))
    if st == 'pony':
        tie = at(math.pi, .55, 1.12); sphere('tie', tie, .030, q('tie', 0xf2508a), seg=12, rings=8, parent=H)
        for i in range(5):
            ph_ = P+i*.5; k = (i-2)*.026; lock(H, [tie, tie+Vector((k*.8, -.09, .035)), tie+Vector((k*1.8+.02*S_(ph_), -.20, .015+.03*S_(ph_+.6))), tie+Vector((k*2.0+.045*S_(ph_+1), -.31*wind-.04, -.03-.12*(1-wind)+.05*S_(ph_+1.6))), tie+Vector((k*1.2+.06*S_(ph_+2), -.42*wind-.04, -.06-.18*(1-wind)+.06*S_(ph_+2.6)))], .034, m, (.6, 1.1, 1.1, .8, .08))
        for i in range(7): a = (i-3)*.24; p = at(a, .60); lock(H, [at(a, 1.05), p+Vector((0, .012, 0)), p+Vector((.02, .014, -.045))], .024, m, (.7, 1, .12))
        for s in (-1, 1): p = at(s*1.3, .1, 1.03); lock(H, [at(s*.9, .6), p, p+Vector((s*.006, -.02-.01*S_(P), -.10))], .017, m, (.6, 1, .1))
    if st == 'perm':
        for i in range(46):
            a = i*2.399963; zz = 1-1.42*(i+.5)/46; r = math.sqrt(max(0, 1-zz*zz)); v = Vector((S_(a)*r*HX*1.05, C_(a)*r*HY*1.05, zz*HZ*1.04+.012))
            if v.y > .05 and v.z < .055: continue
            sphere('curl', v, .040, m, seg=12, rings=8, parent=H)
    if st == 'bald':
        for i in range(13): a = math.pi+(i-6)*.27; p = at(a, -.12, 1.0); sphere('tuft', p, (.030, .030, .040), m, seg=12, rings=8, parent=H)
    if st == 'bun':
        c = at(math.pi, .55, 1.15); sphere('bun', c, (.066, .060, .062), m, seg=20, rings=14, parent=H); lathe('bt', [(.052, -.006), (.058, 0), (.052, .006)], q('pearl', 0xfff6f0, rough=.2), seg=20, c=c+Vector((0, .03, -.02)), parent=H).rotation_euler = (1.0, 0, 0)
        for i in range(6): a = .5*(i-2.5)*.5; p = at(a, .66); lock(H, [at(a, 1.1), p+Vector((0, .008, 0)), p+Vector((S_(a)*.05, .0, -.045))], .024, m, (.7, 1, .15))
        for s in (-1, 1): p = at(s*1.2, .15, 1.03); lock(H, [at(s*.8, .6), p, p+Vector((s*.012, -.02+.01*S_(P), -.12))], .015, m, (.6, 1, .1))
def headgear(H, o, P, near=1.0):
    if o.get('band'): lathe('hb', [(HX*1.09, -.018), (HX*1.14, 0), (HX*1.09, .018)], q('band', o['band']), seg=36, c=(0, 0, .058), parent=H).rotation_euler = (.30, 0, 0)
    if o.get('cap') is not None: c = q('cap', o['cap'], rough=.85); s = sphere('flat', (0, .006, .082), (HX*1.22, HY*1.24, .062), c, seg=32, rings=14, parent=H); box('peak', (0, HY*1.12, .058), (.17, .09, .016), c, bevel=.03, seg=3, parent=H, rot=(-.22, 0, 0)); sphere('btn', (0, .0, .146), .013, c, parent=H, seg=10, rings=6)
    if o.get('capb') is not None:
        c = q('cap', o['capb'], rough=.7); hs = hairshell(H, c, 1.13, .34, back=-.12); hs.data.materials.clear(); hs.data.materials.append(c); box('peak', (0, -HY*1.42, .010), (.19, .13, .016), q('peak', 0xf6f6f2), bevel=.04, seg=3, parent=H, rot=(.16, 0, 0)); sphere('btn', (0, 0, HZ*1.16), .014, q('peak', 0xf6f6f2), parent=H, seg=10, rings=6); lathe('arch', [(.036, 0), (.041, .003), (.046, 0)], q('peak', 0xf6f6f2), seg=20, c=(0, HY*1.18, .070), parent=H).rotation_euler = (math.pi/2-.4, 0, 0)
        for i in range(6): a = i*math.pi/3; tube('cs', [(math.sin(a)*HX*1.20*math.cos(e), math.cos(a)*HY*1.20*math.cos(e), math.sin(e)*HZ*1.20) for e in (.35, .8, 1.2, 1.5)], .0035, q('capd', 0xa02418), seg=4, parent=H)
    if o.get('police'):
        c = q('pol', 0x2a3c74, rough=.7); b = q('polb', 0x16161e, rough=.2, coat=1); w = q('polw', 0xf4f4f0); cyl('pb', (0, 0, .088), HX*1.10, .050, w, parent=H, seg=36); lathe('pt', [(HX*1.08, 0), (HX*1.46, .042), (HX*1.38, .070), (HX*.5, .092), (0, .094)], c, seg=36, c=(0, -.005, .112), parent=H); pk = box('pk', (0, HY*1.10, .066), (.19, .10, .014), b, bevel=.04, seg=3, parent=H, rot=(-.45, 0, 0)); lathe('bd', [(.024, 0), (.012, .008), (0, .010)], q('gold', 0xf6cc4a), seg=8, c=(0, HY*1.20, .150), parent=H).rotation_euler = (-math.pi/2+.5, 0, 0); lathe('pip', [(HX*1.47, .040), (HX*1.485, .044), (HX*1.47, .048)], w, seg=36, c=(0, -.005, .112), parent=H)
    if o.get('hat') is not None:
        c = q('hat', o['hat'], rough=.9); hb = q('hband', o['hband']); lathe('sun', [(HX*2.35, -.055), (HX*2.2, -.030), (HX*1.6, .000), (HX*1.12, .012), (HX*1.08, .070), (HX*.86, .115), (HX*.45, .132), (0, .136)], c, seg=44, c=(0, -.012, .070), parent=H).rotation_euler = (.12, 0, 0); lathe('hbd', [(HX*1.14, .010), (HX*1.15, .040), (HX*1.11, .044)], hb, seg=40, c=(0, -.012, .070), parent=H).rotation_euler = (.12, 0, 0)
        for i in (0, 1): s = i*2-1; lock(H, [(s*.012, -HY*1.22, .10), (s*.040+.02*math.sin(P+i), -HY*1.22-.10, .09+.02*math.cos(P+i)), (s*.055+.04*math.sin(P+1+i), -HY*1.22-.20, .06+.03*math.cos(P+1+i))], .018, hb, (1, 1.2, .8, .5))
        sphere('bw', (0, -HY*1.22, .10), (.045, .022, .028), hb, parent=H, seg=14, rings=8)
    if o.get('flower') is not None:
        c = Vector((HX*1.02, -.01, .062))
        for i in range(5): a = i*2*math.pi/5; sphere('pet', c+Vector((.012, math.cos(a)*.034, math.sin(a)*.034)), (.016, .026, .026), q('petal', o['flower'], rough=.6), seg=12, rings=8, parent=H)
        sphere('pc', c+Vector((.022, 0, 0)), .014, q('petc', 0xffe04a), seg=10, rings=6, parent=H)
    if o.get('helm') is not None:
        hm = q('helm', o['helm'], rough=.15, coat=1); v = q('neon', o['vis'], rough=.1, emit=o['vis'], estr=.8); sphere('hm', (0, -.004, .016), (HX*1.26, HY*1.26, HZ*1.22), hm, seg=36, rings=24, parent=H); sphere('vz', (0, .020, .012), (HX*1.18, HY*1.22, HZ*.62), v, seg=30, rings=16, parent=H); tube('cr', bend([(0, HY*1.0, .13), (0, HY*.3, .186), (0, -HY*.6, .160), (0, -HY*1.24, .06), (0, -HY*1.20, -.07)], 5), .010, v, seg=6, parent=H)
        for s in (-1, 1): cyl('ear', (s*HX*1.25, -.01, .0), .040, .025, q('helmd', 0x1c1c28), axis='X', seg=20, bevel=.006, parent=H); tube('ln', bend([(s*HX*1.05, .06, .09), (s*HX*1.16, -.04, .08), (s*HX*.85, -HY*.98, .05)], 5), .006, v, seg=6, parent=H); sphere('ed', (s*HX*1.36, -.01, 0), (.006, .016, .016), v, seg=12, rings=8, parent=H)
    if o.get('phones'):
        v = q('neon', o['phones'], rough=.1, emit=o['phones'], estr=.8); hd = q('helmd', 0x1c1c28); tube('ph', bend([(-HX*1.18, 0, .02), (-HX*.95, -.01, HZ*.95), (0, -.01, HZ*1.26), (HX*.95, -.01, HZ*.95), (HX*1.18, 0, .02)], 5), .013, hd, seg=8, parent=H)
        for s in (-1, 1): cyl('pc', (s*HX*1.20, 0, .0), .048, .040, hd, axis='X', seg=22, bevel=.010, parent=H); cyl('pl', (s*HX*1.375, 0, .0), .030, .008, v, axis='X', seg=20, parent=H)
    if o.get('leathcap') is not None:
        c = q('lcap', o['leathcap'], rough=.4); hs = hairshell(H, c, 1.10, .30, back=-.50); hs.data.materials.clear(); hs.data.materials.append(c)
        for s in (-1, 1): sphere('flap', (s*HX*1.06, .0, -.045), (.020, .045, .070), c, seg=14, rings=10, parent=H)
        g = q('gog', 0x9adcf4, rough=.05, coat=1); b = q('gogb', 0x2a1a14)
        for s in (-1, 1): sphere('gg', (s*.048, HY*1.05, .085), (.040, .022, .030), g, seg=18, rings=10, parent=H); lathe('gr', [(.040, 0), (.046, .006), (.050, 0)], q('chrome', 0xe8ecf0, metal=1, rough=.1), seg=22, c=(s*.048, HY*1.03, .085), parent=H).rotation_euler = (-math.pi/2+.35, 0, 0)
        lathe('gs', [(HX*1.17, -.012), (HX*1.20, 0), (HX*1.17, .012)], b, seg=36, c=(0, 0, .072), parent=H).rotation_euler = (.10, 0, 0)
    if o.get('veil'):
        v = mat('veil_w', 0xffffff, rough=.7, alpha=.80); n, m2 = 14, 13; V = []; F = []
        for i in range(n):
            u = i/(n-1)
            for j in range(m2): b = -1+2*j/(m2-1); V.append((b*(HX*1.05+.13*u)+math.sin(P+u*4.4)*.05*u, -HY*.95-(.09*math.sin(min(1, u*3)*1.57)+.34*u)*near, .110-.05*b*b-(.25+.12*(1-near))*u+.03*math.cos(P+u*5+b*3.0)*(.3+u)+.012*math.cos(b*14)*u))
        for i in range(n-1):
            for j in range(m2-1): a = i*m2+j; F.append((a, a+1, a+m2+1, a+m2))
        mesh_obj('veil', V, F, v, smooth=True, parent=H)
        for i in range(9): a = (i-4)*.30; sphere('tr', (math.sin(a)*HX*1.02, .03*math.cos(a)+.0, .118+.022*math.cos(a*1.2)), .015 if i % 2 else .020, q('pearl', 0xfff6f0, rough=.2), seg=10, rings=8, parent=H)
def person(o, x, y, z, side, pose='idle', ph=0, wind=1.0, rec=12):
    """seated at the hip point; side -1 the driver.  the chest can turn, so the passenger looks back at the ones left behind"""
    root = empty('p', (x, y, z)); k = o.get('big', 1.0)*(.97 if o.get('sex') == 'f' else 1.02)*1.02; root.scale = (k, k, k); f = o.get('sex') == 'f'; P = ph*2*math.pi/3
    skin = q('skin', SK[o.get('skin', 'a')], rough=.55); sh = q('shirt', o.get('jacket', o['shirt']), rough=.8); inner = q('shirt', o['shirt'], rough=.8)
    pose_ = {'idle': (0, 0, 0, 0, 'smile'), 'scared': (0, 0, .02, .16, 'wow'), 'thumb': (0, .25, 0, 0, 'grin'), 'fist': (0, .35, .03, -.10, 'grin'), 'dfist': (0, 0, .03, -.10, 'grin'), 'wave': (2.35, .30, .10, -.04, 'grin'), 'vee': (0, .0, .06, -.14, 'grin'), 'back': (2.2, .35, .09, 0, 'grin')}[pose if pose in ('idle', 'scared', 'thumb', 'fist', 'dfist', 'wave', 'vee', 'back') else 'idle']
    twist, hturn, rise, nod, mood = pose_; T = empty('t', (0, .0, rise)); T.parent = root; T.rotation_euler = (0 if twist else -rec*D2R*-1*0+(-rec*D2R*0), 0, side*twist*-1*-1 if False else (twist if side > 0 else -twist))
    lean = 0 if twist else rec*D2R; B_ = empty('b', (0, 0, 0)); B_.parent = T; B_.rotation_euler = (lean*.9, 0, 0)
    w = .92 if f else 1.06
    prof = [(0, -.02), (.150, -.01), (.158, .06), (.140 if f else .156, .17), (.158 if f else .172, .30), (.170 if f else .192, .38), (.150 if f else .172, .445), (.085, .482), (.055, .50), (0, .502)]
    t = lathe('torso', prof, sh if not o.get('tank') else inner, seg=32, parent=B_); t.scale = (w, .66, 1)
    if o.get('jacket'): lathe('col', [(.074, .455), (.094, .475), (.084, .530), (.074, .525)], sh, seg=24, parent=B_).scale = (1, .95, 1)
    if o.get('collar'): lathe('col', [(.070, .470), (.076, .490), (.064, .535), (.058, .530)], q('collar', 0xfafaf6), seg=24, parent=B_)
    if o.get('bow'):
        for s in (-1, 1): sphere('bt', (s*.030, .125, .475), (.030, .012, .020), q('bowt', 0xd8202a), seg=12, rings=8, parent=B_)
    if o.get('bare') or o.get('tank'): lathe('nk', [(.140*w, .420), (.112*w, .462), (.070, .492), (.050, .512)], skin, seg=28, parent=B_).scale = (1.05, .80, 1.005)
    if o.get('bare') or o.get('tank'):
        for s in (-1, 1): tube('strap', bend([(s*.095*w, .098, .36), (s*.105*w, .060, .452), (s*.105*w, -.040, .465), (s*.090*w, -.102, .37)], 4), .015, inner, seg=6, parent=B_)
    if o.get('tie'): box('tie', (0, .118, .34), (.034, .010, .20), q('tie', o['tie']), bevel=.006, parent=B_)
    if o.get('choker'): lathe('ck', [(.052, -.010), (.056, 0), (.052, .010)], q('chk', o['choker']), seg=20, c=(0, 0, .545), parent=B_)
    cyl('neck', (0, .004, .545), .050 if f else .058, .14, skin, parent=B_, seg=18)
    H = empty('head', (0, .022, .705)); H.parent = B_; H.rotation_euler = (-lean*.9+nod, 0, (hturn if side < 0 else hturn)*(1 if side > 0 else -1)*(-1 if not twist else 1)*(1 if pose != 'thumb' else 1)+.05*math.sin(P)); H.scale = (1.06, 1.06, 1.06)
    sphere('skull', (0, 0, 0), (HX, HY, HZ), skin, seg=32, rings=20, parent=H); sphere('jaw', (0, .018, -.058), (HX*.80, HY*.84, HZ*.70), skin, seg=28, rings=16, parent=H)
    for s in (-1, 1): sphere('ear', (s*HX*1.0, -.004, -.012), (.018, .028, .036), skin, seg=14, rings=10, parent=H)
    face(H, o, mood); hair(H, o, P, wind if not twist else .12, 7+(side > 0), .25 if twist else 1.0); headgear(H, o, P, .30 if twist else 1.0)
    if f and not o.get('hat'):
        for s in (-1, 1): sphere('stud', (s*HX*1.06, .0, -.052), .011, q('gold', 0xf6cc4a, metal=1), seg=10, rings=6, parent=H)
    if o.get('scarf') is not None:
        c = q('scarf', o['scarf'], rough=.85); lathe('sc', [(.070, -.035), (.098, -.010), (.100, .018), (.074, .040)], c, seg=26, c=(0, 0, .535), parent=B_)
        for j in (0, 1):
            V = []; F = []; n = 14; m2 = 4
            for i in range(n):
                u = i/(n-1); cx = (.035 if j else -.035)+math.sin(P+u*4.6+j*.9)*.075*u; cz = .560+.26*u+math.cos(P+u*4.4+j*1.3)*.045*u-(1-wind)*.3*u
                for b in range(m2): t_ = b/(m2-1)-.5; V.append((cx+t_*.085, -.085-.52*u*(1-.25*j), cz+.022*math.sin(t_*5+u*7+P)))
            for i in range(n-1):
                for b in range(m2-1): a = i*m2+b; F.append((a, a+1, a+m2+1, a+m2))
            s = mesh_obj('scf', V, F, c, smooth=True, parent=B_); mod(s, 'SOLIDIFY', thickness=.010)
    # arms: shoulder, elbow, wrist; the hand always carries on in the line of the forearm
    slv = skin if (o.get('tank') or o.get('bare')) else sh; sx = .178*w
    def arm(s, elbow, wrist, hand='fist', par=B_):
        a = Vector((s*sx, 0, .405)); e, wv = Vector(elbow), Vector(wrist); long_ = o.get('jacket') or o.get('collar') or o.get('police') and False or o.get('old')
        sphere('sho', a, (.060, .058, .058) if not f else (.050, .050, .050), slv, seg=16, rings=12, parent=par); mid_ = a+(e-a)*.62
        limb(a, mid_, .056 if not f else .046, .050 if not f else .040, slv, par)
        if long_: limb(mid_, e, .050, .044, slv, par); sphere('el', e, .043, slv, seg=12, rings=8, parent=par); cu = e+(wv-e)*.86; limb(e, cu, .043, .037, slv, par); limb(cu, wv, .030, .027, skin, par); 
        else: limb(a+(e-a)*.5, e, .043 if not f else .035, .037 if not f else .031, skin, par); sphere('el', e, .037 if not f else .031, skin, seg=12, rings=8, parent=par); limb(e, wv, .036 if not f else .030, .028 if not f else .024, skin, par)
        d = (wv-e).normalized(); hc = wv+d*.048; side_ = d.cross(Vector((0, 1, 0))); side_ = side_.normalized() if side_.length > .1 else Vector((1, 0, 0))
        if hand == 'fist':
            sphere('hd', hc, (.043, .040, .044), skin, seg=16, rings=10, parent=par)
            for i in range(4): c = hc+d*.022+side_*((i-1.5)*.019)+Vector((0, .024, 0)); sphere('kn', c, .0145, skin, seg=8, rings=6, parent=par)
        elif hand == 'thumb': sphere('hd', hc, (.042, .040, .040), skin, seg=16, rings=10, parent=par); limb(hc+Vector((0, .0, .02)), hc+Vector((0, .0, .100)), .0165, .0140, skin, par)
        elif hand == 'grip': sphere('hd', hc, (.040, .038, .040), skin, seg=16, rings=10, parent=par)
        elif hand == 'open':
            sphere('hd', hc, (.041, .021, .044), skin, seg=16, rings=10, parent=par)
            for i in range(4): b = hc+side_*((i-1.5)*.0205)+d*.026; limb(b, b+d*(.074-.006*abs(i-1.6))+side_*((i-1.5)*.013), .0118, .0095, skin, par)
            limb(hc-side_*s*.0+side_*(-s*.030), hc+side_*(-s*.066)+d*.036, .0128, .0098, skin, par)
        elif hand == 'peace':
            sphere('hd', hc, (.041, .026, .042), skin, seg=16, rings=10, parent=par)
            for i in (-1, 1): b = hc+side_*(i*.012)+d*.024; limb(b, b+d*.080+side_*(i*.026), .0125, .0100, skin, par)
    lift_ = {0: 0, 1: .04, 2: -.03}[ph % 3]; hc = max(.170, .315 if o.get('hat') else 0, .225 if o.get('helm') or o.get('phones') else 0, .205 if o.get('style') in ('bob', 'long', 'perm', 'spike', 'messy') else 0, .240 if o.get('police') or o.get('cap') else 0)+.055      # how wide the head is: hands stay clear of it
    rest = lambda s: arm(s, (s*(sx+.055), .05, .17), (s*.115, .275, .145), 'grip')
    drive = lambda s: arm(s, (s*(sx+.045), .15, .215), (s*.120, .345, .315), 'grip')
    base = drive if side < 0 else rest
    if pose == 'idle' or pose not in ('scared', 'thumb', 'fist', 'dfist', 'wave', 'vee', 'back'): base(-1); base(1)
    elif pose == 'scared': X = max(sx+.040, hc); arm(side, (side*(X+.075), .10, .50), (side*X, .085, .735), 'open'); (drive if side < 0 else rest)(-side)
    elif pose == 'thumb': base(1); arm(-1, (-(sx+.185), .0, .47), (-(sx+.235), .0, .70), 'thumb')
    elif pose == 'fist': base(-1); X = max(sx+.135, hc); arm(1, (X+.02, .03, .52+lift_*.6), (X, .0, .82+lift_), 'fist')
    elif pose == 'dfist': X = max(sx+.135, hc); arm(-1, (-(X+.02), .03, .52+lift_*.6), (-X, .0, .82+lift_), 'fist'); arm(1, (sx+.045, .15, .215), (.120, .345, .315), 'grip')
    elif pose in ('wave', 'back'): X = max(sx+.150, hc+.085); arm(-1, (-(X-.01), .03, .50), (-(X+(ph-1)*.085), .02, .775), 'open'); arm(1, (sx+.06, .02, .17), (sx-.04, .15, .06), 'grip')
    elif pose == 'vee': rest(-1) if o.get('hat') else arm(-1, (-(sx+.105), .02, .56+lift_*.5), (-max(sx+.125, hc), .0, .86+lift_), 'peace'); arm(1, (sx+.155, .02, .54+lift_*.5), (max(sx+.225, hc+.02), .0, .83+lift_), 'peace')
    # legs, for the views from the side
    if not twist:
        lg = q('trs', o.get('trs', 0x3a4a7a if not f else 0xf0ead8), rough=.85)
        for s in (-1, 1): limb((s*.085, .02, .02), (s*.095, .36, .10), .078, .064, lg, root)
    return root
def dog(x, y, z, ph=0, pose='idle'):
    """豆豆: goggles, a red scarf, ears like flags"""
    root = empty('dog', (x, y, z+.06)); root.scale = (1.14, 1.14, 1.14); f = q('fur', 0xe09a4c, rough=.9); w = q('fur', 0xfaeed8, rough=.9); dk = q('fur', 0x9a5222, rough=.9); P = ph*2*math.pi/3; hy = pose != 'idle'
    lathe('b', [(0, -.02), (.145, .0), (.160, .14), (.135, .32), (.105, .42), (0, .46)], f, seg=26, parent=root).scale = (1, .82, 1); sphere('ch', (0, .075, .26), (.085, .060, .13), w, seg=18, rings=12, parent=root)
    H = empty('h', (0, .05, .585)); H.parent = root; H.rotation_euler = (-.12+(.14*math.sin(P) if hy else .03*math.sin(P)), .16*math.sin(P) if hy else 0, .28 if not hy else 2.4 if pose == 'wave' else 0)
    sphere('hd', (0, 0, 0), (.140, .138, .128), f, parent=H, seg=28, rings=18); sphere('mz', (0, .128, -.040), (.070, .088, .056), w, parent=H, seg=20, rings=12); sphere('ns', (0, .212, -.018), (.026, .018, .020), q('ink', 0x20141c, rough=.2), parent=H, seg=14, rings=8)
    sphere('mo', (0, .172, -.082), (.036, .036, .020), q('mouth', 0x5a1420), parent=H, seg=14, rings=8); lock(H, [(.010, .180, -.082), (.020, .205, -.110), (.038, .180, -.150-.02*math.sin(P))], .022, q('lip', 0xf07a8a), (1, 1.2, .8))
    for s in (-1, 1):
        lock(H, [(s*.090, -.01, .085), (s*.165, -.045, .100+.02*math.cos(P+s)), (s*.200, -.150, .075+.05*math.cos(P+s+.6)), (s*.195, -.245, .040+.07*math.cos(P+s+1.3))], .050, dk, (.7, 1.1, 1.1, .8, .3))
        sphere('gg', (s*.054, .118, .034), (.046, .026, .040), q('gog', 0x6ad0f0, rough=.05, coat=1), parent=H, seg=18, rings=10); lathe('gr', [(.046, 0), (.052, .006), (.057, 0)], q('gogb', 0x2a1a14), seg=22, c=(s*.054, .114, .034), parent=H).rotation_euler = (-math.pi/2, 0, -s*.25)
        limb((s*.075, .10, .16), (s*.080, .24, .10), .036, .030, w, root)
    lathe('gs', [(.143, -.016), (.148, 0), (.143, .016)], q('gogb', 0x2a1a14), seg=32, c=(0, 0, .034), parent=H); lathe('cl', [(.112, -.030), (.142, 0), (.112, .030)], q('scarf', 0xe0302a), seg=26, c=(0, .02, .435), parent=root)
    for j in (0, 1): lock(root, [(0, -.11, .43), (.04+.05*j+math.sin(P+j)*.03, -.24, .45+math.cos(P)*.03), (.02+math.sin(P+1+j)*.06, -.38, .41+math.cos(P+1)*.05), (math.sin(P+2+j)*.08, -.50, .39+math.cos(P+2)*.06)], .030, q('scarf', 0xe0302a), (1, 1.2, 1, .4))
    return root
def seated(id, S_seat, pose='idle', ph=0, wind=1.0, who=(0, 1), rec=12):
    sx, sy, sz = S_seat; c = CREW[id]
    for i in who:
        o = c[i]; x = (-1 if i == 0 else 1)*sx
        if o.get('dog'): dog(x, sy+.10, sz+.12, ph, pose); continue
        ps = pose
        if pose in ('fist', 'wave', 'vee') and i == 0: ps = 'idle'
        if pose == 'thumb' and i == 1: ps = 'idle'
        if pose == 'goal': ps = 'vee' if i == 1 else 'dfist'
        person(o, x, sy+.09, sz+.125, -1 if i == 0 else 1, ps, ph, wind, rec)
