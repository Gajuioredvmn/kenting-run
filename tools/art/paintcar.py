"""The cars painted by hand, the arcade way: enamel you can see the sky in, chrome with a horizon, ink round the panels.
Everything is worked out from the pages of carpages.py.  Body paint stays grey: the game lays the colour on (.60 = the pure colour, less = shade, more = shine)."""
from brush import *
GLASSY = {'win': .85, 'bump': .15, 'white': .4, 'redp': .4, 'yel': .4, 'blue': .5, 'steel': .3, 'hlm': .8, 'scol': .7, 'cp': .5, 'cg': .5, 'gas': .5, 'gby': .4, 'gloss': .9, 'black': .32, 'trim': .12, 'tyre': .10, 'tread': .05, 'leather': .22, 'leather2': .12, 'dash': .22, 'rim': .55, 'rimd': .2, 'alu': .5, 'cal': .5, 'tail': .8, 'tailc': .5, 'tail2': .7, 'amber': .8, 'rev': .7, 'head': .7, 'plate': .1, 'wood': .7, 'platef': .4, 'gold': .8, 'badge': .3, 'board': .6, 'bda': .5, 'bdy': .5, 'helm': .8, 'shade': .9, 'gog': .8, 'coolb': .3, 'soft': 0, 'wave': .5}
METAL = {'chrome', 'pipe', 'refl', 'mirg', 'platef', 'gold'}
glow_ = lambda is_: is_('neon', 'hot', 'hot2')
def pst(x, th, lv, s=.02):
    o = np.full(x.shape, lv[0], np.float32)
    for t, a, b in zip(th, lv, lv[1:]): o += (b-a)*ss(t-s, t+s, x)
    return o
def grad(x, keys):
    ks = np.array([k for k, _ in keys], np.float32); cs = np.array([c for _, c in keys], np.float32); return np.stack([np.interp(x, ks, cs[:, i]) for i in range(cs.shape[1])], -1).astype(np.float32)
CHROME = [(-1, (.40, .37, .43)), (-.45, (.58, .54, .56)), (-.16, (.36, .31, .38)), (-.035, (.10, .08, .16)), (.0, (.12, .10, .20)), (.012, (.95, .97, 1.0)), (.18, (.80, .90, .99)), (.42, (.52, .70, .93)), (.72, (.34, .52, .82)), (1, (.30, .46, .78))]
def paint(P, cam, seed=1, line=1.0, crew=False, out=3, night=False):
    """cam = (focal, cx, cy) in the game's dots -> (rgba float premasked straight, mask rgb) at `out` per dot, their origin in dots*out"""
    sc = int(P['ss']); ids, z, alb8, a8 = P['id'], P['z'], P['alb'], P['a']; h, w = ids.shape; ox, oy = P['org']; names = [str(s) for s in P['names']]; mid = np.clip(ids >> 16, 0, len(names)-1); m = ids > 0
    base = [q.split('_')[0] for q in names]; is_ = lambda *k: np.array([b in k for b in base])[mid] & m
    sun = cv2.bilateralFilter(P['sun'], 9, 60, 4).astype(np.float32)/255; sky = cv2.GaussianBlur(cv2.bilateralFilter(P['sky'], 9, 60, 5), (0, 0), 2.0).astype(np.float32)/255
    f, cx, cy = (q*sc for q in cam); X = (np.arange(w, dtype=np.float32)+ox+.5-cx)/f; Y = -(np.arange(h, dtype=np.float32)+oy+.5-cy)/f; X, Y = np.meshgrid(X, Y); L = np.sqrt(X*X+Y*Y+1); d = np.dstack([X/L, 1/L, Y/L]); n = P['n'].astype(np.float32); ln = np.linalg.norm(n, axis=-1, keepdims=True); n = n/np.maximum(ln, 1e-4); dn = (d*n).sum(-1); n = np.where((dn > 0)[..., None], -n, n); dn = -np.abs(dn); nv = np.clip(-dn, 0, 1); r = d-2*dn[..., None]*n; rz = r[..., 2]
    lo, mi = soft(12, h, w, seed+31)-.5, soft(48, h, w, seed+37)-.5; st = tile(STK[1], h, w, seed); gr = tile(STK[4], h, w, seed+9)
    La = np.array([-.483, -.379, .788]) if 'sunv' not in P else P['sunv']   # where the sun is, seen from the car: over the left shoulder
    La = La/np.linalg.norm(La); sp = np.clip((r*La).sum(-1), 0, 1); nl = np.clip((n*La).sum(-1), 0, 1); wob = lo*.05+mi*.035
    occ = ss(.10, .60, sky); up = np.clip(n[..., 2], 0, 1)
    rgb = np.zeros((h, w, 3), np.float32); pt = is_('paint', 'paint2'); alb = alb8.astype(np.float32)/255
    if pt.any():
        # the body colour in broad flat tones ...
        q = sun+wob*.7; t = pst(q, [.07, .30, .62], [.335, .47, .575, .625], .035); t += .055*(up*occ*(sun < .1)); t -= .15*(1-ss(.10, .55, sky+wob)); t -= .07*np.clip(-n[..., 2], 0, 1)*1.6
        # ... then what the enamel mirrors: the road below, a dark line of trees, the bright haze over them, blue above
        F = .50+.50*(1-nv)**2.0; e = np.interp(rz, [-1, -.5, -.16, -.03, .0, .05, .20, .50, 1], [.0, -.04, -.10, -.20, .46, .38, .20, .05, .0]).astype(np.float32); e = np.where(rz > 0, pst(e+wob*.25, [.05, .14, .27, .39], [0, .06, .15, .29, .42], .016), e); t = t+e*F*(.30+.70*occ)
        # clouds lying in the flat of the deck, and the tail growing darker toward the road
        u_, v_ = r[..., 0]/(rz.clip(.05)+.35), r[..., 1]/(rz.clip(.05)+.35); cl = cv2.remap(SOFT[12], ((u_*170+v_*60+seed*37) % N).astype(np.float32), ((v_*150+300) % N).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); t += (pst(cl, [.50, .66], [0, .05, .105], .012)-.02)*ss(.18, .42, rz)*occ*(sun > .12)
        t -= .06*ss(-.05, -.75, rz)*(1-up)
        # the sun itself, a hard spot with a soft skirt; and the light that runs along every folded edge
        s1 = ss(.965, .982, sp+wob*.10)*ss(.12, .3, sun); s0 = ss(.86, .93, sp+wob*.2)*ss(.12, .3, sun); t = t+s0*.12; t = t*(1-s1)+1.0*s1
        ns = cv2.GaussianBlur(np.where(m[..., None], n, 0), (0, 0), sc*.45); cv_ = (cv2.Sobel(ns[..., 0], cv2.CV_32F, 1, 0, ksize=3)-cv2.Sobel(ns[..., 2], cv2.CV_32F, 0, 1, ksize=3))/8*sc; ed = ss(.16, .42, cv_)*ss(.05, .4, up+.25)*occ; t += ed*.20
        t += (st*.0055+gr*.003)*(t < .8); rgb[pt] = np.clip(t, .03, 1)[pt][:, None]
    ot = m & ~pt
    if ot.any():
        gl = np.array([GLASSY.get(b, 0) for b in base], np.float32)[mid]; met = is_(*METAL); skin = is_('skin'); hair = is_('hair')
        q = sun+wob; lit = pst(q, [.10, .40], [0, .55, 1], .04)[..., None]; sh = alb*np.array([.60, .57, .73], np.float32)*(.50+.50*occ[..., None])+np.array([.010, .008, .024], np.float32); sh = np.where(is_('rim', 'disc', 'alu')[..., None], alb*np.array([.70, .74, .84], np.float32)*(.62+.38*occ[..., None]), sh); sh = np.where(is_('plate')[..., None], alb*np.array([.90, .90, .95], np.float32), sh); sh = np.where(skin[..., None], alb*np.array([.80, .60, .62], np.float32)*(.75+.25*occ[..., None]), sh); c = sh+(alb*np.array([1.04, 1.01, .97], np.float32)-sh)*lit
        F = .25+.75*(1-nv)**2.5; e = np.interp(rz, [-1, -.10, -.01, .005, .12, .5, 1], [0, -.10, -.16, .55, .34, .10, .04]).astype(np.float32); e = np.where(rz > 0, pst(e+wob*.3, [.08, .20, .40], [0, .10, .26, .50], .02), e); c = c+(e*F*gl*(.3+.7*occ))[..., None]
        s1 = ss(.95, .975, sp+wob*.12)*ss(.08, .25, sun)*np.minimum(1, gl*1.6); c = c*(1-s1[..., None])+s1[..., None]
        if met.any():
            hv = ss(.2, 1, occ)[..., None]; k = grad(rz+wob*.10, CHROME); gd = is_('gold')[..., None]; k = np.where(gd, lum(k)[..., None]*np.array([1.18, .92, .42], np.float32)+np.array([.08, .03, 0], np.float32), k); k = k*(.45+.55*hv); k = k+(sun[..., None]*.10); k = k*(1-s1[..., None])+s1[..., None]; c = np.where(met[..., None], k, c)
        glow = is_('neon', 'hot', 'hot2', 'radiolit'); lampm = is_('tail', 'tailc', 'tail2', 'amber', 'head', 'rev')
        if lampm.any(): c = np.where(lampm[..., None], np.clip(alb*(.80+.30*lit)+np.maximum(0, e*F*gl)[..., None]*.9+s1[..., None]*.8, 0, 1), c)
        if glow.any(): c = np.where(glow[..., None], np.clip(alb*(.92+.16*nv)[..., None]+.10*nv[..., None]**3, 0, 1), c)
        hl = is_('hair')
        if hl.any(): b = ss(.45, .62, np.exp(-((n[..., 2]-.52)/.20)**2)+st*.13)*ss(.05, .3, sun); c = np.where(hl[..., None], c+(alb*.55+.10)*b[..., None], c); c = np.where(hl[..., None], c*(1+np.clip(st, -1.5, 1.5)*.05)[..., None], c)
        c = c*(1+st*.012+lo*.04)[..., None]; rgb = np.where(ot[..., None], np.clip(c, 0, 1), rgb)
    # clear things: a cool tint, white glints
    gz = (~m) & (a8 > 12); rgb = np.where(gz[..., None], alb*np.array([.92, 1.0, 1.06], np.float32), rgb); over = m & (a8 >= 250)
    al = np.where(m, 1., a8/255.).astype(np.float32); al = np.where(gz, np.clip(al*1.15, 0, 1), al)
    # --- the pen
    nm = n.copy(); ab = cv2.GaussianBlur(alb8, (0, 0), 1.2).astype(np.float32)/255; sil = np.zeros((h, w), bool); ov, cr, ci = sil.copy(), sil.copy(), sil.copy(); ppm = f/6.0; quiet = is_('groove', 'tread', 'tyre', 'hole', 'mesh', 'glare', 'needle', 'pipein')
    for dy, dx in ((0, 1), (1, 0)):
        A = (slice(0, h-dy), slice(0, w-dx)); B = (slice(dy, h), slice(dx, w)); ma, mb = m[A], m[B]; both = ma & mb; sil[A] |= ma != mb; dz = np.abs(z[A]-z[B]); nd = (nm[A]*nm[B]).sum(-1); g = np.maximum(.22, np.minimum(nv[A], nv[B])); o = both & (dz > .055+3.2/ppm/g*.6); ov[A] |= o; di = ids[A] != ids[B]; mm_ = mid[A] != mid[B]; qt = quiet[A] & quiet[B]
        cr[A] |= both & ~o & ~qt & di & (nd < .72); cd = np.abs(ab[A]-ab[B]).sum(-1); ci[A] |= both & ~o & ~qt & mm_ & ((cd > .10) | (nd < .9))
    hr_ = is_('hair'); cr |= hair_lines(ids, nm, hr_); bl_ = cv2.dilate(is_('blush', 'glint').astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; cr &= ~bl_; ci &= ~bl_; ov &= ~bl_; sm_ = is_('seam'); ov &= ~sm_; cr &= ~sm_; ci &= ~sm_
    r1 = soft(24, h, w, seed+51); pr = .70+.60*r1; k = sc*line; den = lambda e: cv2.GaussianBlur(e.astype(np.float32), (0, 0), sc*1.7); crowd = ss(.10, .30, den(sil | ov)*.8+den(cr)*.8+den(ci)*.6)
    def pen(e, rad, lose): dd = dist(e); rr = rad*pr*(1-lose*crowd); return np.clip(rr-dd+.6, 0, 1)*(rr > .3)
    crh = cr & hr_; cr &= ~hr_; L = np.maximum.reduce([pen(crh, k*.15, .5)*.8, pen(sil, k*.62, .15), pen(ov, k*.34, .55), pen(cr, k*.20, .75)*.85, pen(ci, k*.20, .70)*.9, sm_.astype(np.float32)*.80]); L = warp(L.astype(np.float32), sc*.16, h, w, seed+3)*.96
    pm = np.dstack([rgb*al[..., None], al]).astype(np.float32); A_ = pm[..., 3:]; col = np.where(A_ > 1e-3, pm[..., :3]/np.maximum(A_, 1e-3), 0); fill = cv2.dilate(col, np.ones((5, 5), np.uint8)); near = cv2.dilate(pt.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    hik = cv2.dilate(is_('hair').astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; ik = np.where(near[..., None], np.float32(.05), np.array([.085, .055, .115], np.float32)+fill*np.array([.16, .12, .15], np.float32)); ik = np.where((hik & ~near & (dist(sil | ov) > sc*.7))[..., None], fill*np.array([.42, .36, .44], np.float32), ik); outc = col*(1-L[..., None])+ik*L[..., None]; al2 = np.maximum(al, L); pm = np.dstack([outc*al2[..., None], al2]).astype(np.float32)
    # --- the mask for the game: what takes the colour, what turns, what glows; and how far, to tell what stands before the crew
    M = np.zeros((h, w, 3), np.float32); M[..., 0] = np.where(is_('paint'), 1, np.where(is_('paint2'), .5, 0)); pd = cv2.dilate(is_('paint').astype(np.uint8), np.ones((sc, sc), np.uint8)) > 0; pd2 = cv2.dilate(is_('paint2').astype(np.uint8), np.ones((sc, sc), np.uint8)) > 0
    inkd = (L > .35) & (M[..., 0] == 0); M[..., 0] = np.where(inkd & near & ~is_('chrome', 'tail', 'amber', 'head'), np.where(pd, 1, np.where(pd2, .5, 1)), M[..., 0]); M[..., 1] = np.where(is_('tread', 'groove'), .25, 0)
    M[..., 2] = np.where(is_('tail', 'tailc'), 1, np.where(is_('tail2'), .75, np.where(is_('head'), .5, np.where(glow_(is_), .334, np.where(is_('amber'), .25, 0)))))
    # down to the game's size: whole cells, counted from the picture's own corner
    c = sc/out; X0, Y0 = int(np.floor(ox/c)), int(np.floor(oy/c)); X1, Y1 = int(np.ceil((ox+w)/c)), int(np.ceil((oy+h)/c)); pad = lambda a, v=0: cv2.copyMakeBorder(a, int(oy-Y0*c), int(Y1*c-oy-h), int(ox-X0*c), int(X1*c-ox-w), cv2.BORDER_CONSTANT, value=v)
    W2, H2 = X1-X0, Y1-Y0; hf = cv2.resize(pad(pm, (0, 0, 0, 0)), (W2, H2), interpolation=cv2.INTER_AREA); A_ = hf[..., 3:]; o = np.dstack([np.clip(np.where(A_ > 1e-3, hf[..., :3]/np.maximum(A_, 1e-3), 0), 0, 1), A_])
    ms = cv2.resize(pad(M, (0, 0, 0)), (W2, H2), interpolation=cv2.INTER_NEAREST); zs = cv2.resize(pad(np.where(m, z, 99).astype(np.float32), 99), (W2, H2), interpolation=cv2.INTER_NEAREST); return o, ms, zs, (X0, Y0)
def hair_lines(ids, n, hr):
    e = np.zeros(hr.shape, bool)
    if hr.any():
        for A, B in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))): e[A] |= hr[A] & hr[B] & (ids[A] != ids[B]) & ((n[A]*n[B]).sum(-1) < .80)
    return e
def ramp(L, col):
    """the same as ramp() in FS_CAR: shade leans to plum and wine, light to butter; a grey car keeps cool"""
    c = np.array([(col >> 16) & 255, (col >> 8) & 255, col & 255], np.float32)/255; hi = c.max(); sa = (hi-c.min())/hi if hi > .02 else 0; w = min(1, max(0, hi*1.6-.15)); mx = lambda a, b, t: np.array(a)*(1-t)+np.array(b)*t
    keys = [(0, c*.08+np.array([.02, .008, .05])), (.22, c*mx([.27, .26, .34], [.38, .20, .32], sa)+np.array([.02, 0, .05])*(.35+.65*w)), (.42, c*mx([.60, .60, .68], [.76, .54, .62], sa)+np.array([.02, 0, .03])*(.35+.65*w)), (.60, c+(1-w)*np.array([.025, .032, .05])), (.70, c*.97+mx([.13, .15, .20], [.10, .075, .05], w)), (.82, c*.62+np.array([.36, .34, .32])), (.93, c*.22+np.array([.76, .77, .79])), (1, np.ones(3))]
    out = np.zeros(L.shape+(3,), np.float32)
    for (a, ca), (b, cb) in zip(keys, keys[1:]): q = (L >= a) & (L <= b); t = ((L-a)/(b-a))[..., None]; out = np.where(q[..., None], ca+(cb-ca)*t, out)
    return np.clip(out, 0, 1)
def tint(o, ms, c1, c2): L = lum(o[..., :3]); c = o[..., :3]; c = np.where(ms[..., :1] > .75, ramp(L, c1), c); c = np.where((ms[..., :1] > .3) & (ms[..., :1] <= .75), ramp(L, c2), c); return np.dstack([c, o[..., 3]])
