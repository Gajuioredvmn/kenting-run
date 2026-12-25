"""signs_raw (4x) -> pen and brush -> hand/.  python signs2.py"""
import sys, glob, json, os; sys.path.insert(0, '/home/claude/kr/tools/art'); from brush import *
R = '/home/claude/kr/art/ink/signs_raw'; O = '/home/claude/kr/art/ink/hand'; T = []
G = {n: cv2.cvtColor(cv2.imread(f'/home/claude/kr/art/out/ground2/{n}.png'), cv2.COLOR_BGR2RGB).astype(np.float32)/255 for n in ('ballast', 'grass')}
def track(W, H, lawn):
    """4x: rails and sleepers from above; one length meets the next"""
    g = G['grass' if lawn else 'ballast']; g = cv2.resize(g, (H, H), interpolation=cv2.INTER_LINEAR); im = np.tile(g, (1, W//H+1, 1))[:H, :W].copy(); r = np.random.default_rng(3); ik = np.array([.13, .10, .18], np.float32)
    for x in ([W*.30, W*.70] if lawn else [W/2]):
        if not lawn:
            for k in range(6): y = (k+.5)*H/6; cv2.rectangle(im, (int(x-162), int(y-21)), (int(x+162), int(y+21)), ik.tolist(), -1, cv2.LINE_AA); c = np.array([.66, .54, .44])*r.uniform(.9, 1.08); cv2.rectangle(im, (int(x-155), int(y-15)), (int(x+155), int(y+15)), c.tolist(), -1, cv2.LINE_AA); [cv2.line(im, (int(x-150), int(y+q)), (int(x+r.uniform(20, 150)), int(y+q+r.uniform(-2, 2))), (c*.82).tolist(), 2, cv2.LINE_AA) for q in (-8, 1, 9)]
        for s in (-92, 92): cv2.rectangle(im, (int(x+s-17), 0), (int(x+s+17), H), ik.tolist(), -1); cv2.rectangle(im, (int(x+s-9), 0), (int(x+s+9), H), (.80, .84, .90), -1); cv2.rectangle(im, (int(x+s-7), 0), (int(x+s-2), H), (.97, .98, 1.), -1)
    return np.dstack([im, np.ones((H, W), np.float32)])
for f in sorted(glob.glob(R+'/*.json')):
    m = json.load(open(f)); k = os.path.basename(f)[:-5]; im = cv2.cvtColor(cv2.imread(f[:-5]+'.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)/255; H, W = im.shape[:2]; sd = seedof(k)
    if 'track' in k: out = track(W, H, 'lawn' in k); m['keep'] = 1
    elif m['flat']:
        h, w = H, W; st = tile(STK[7], h, w, sd)*.6+tile(STK[6], h, w, sd)*.4; a = im[..., 3]; pm = np.dstack([im[..., :3]*a[..., None], a]); pm = warp(pm.astype(np.float32), 3.0, h, w, sd, border=cv2.BORDER_CONSTANT); a = pm[..., 3]*ss(-1.75, -1.15, st+(soft(24, h, w, sd)-.5)*1.4); c = np.where(pm[..., 3:] > .01, pm[..., :3]/np.maximum(pm[..., 3:], .01), 0); c *= (1+st*.02)[..., None]; out = np.dstack([c, a])
    else:
        p = 12; im = cv2.copyMakeBorder(im, p, 0, p, p, cv2.BORDER_CONSTANT); h, w = im.shape[:2]; a = im[..., 3]; pm = np.dstack([im[..., :3]*a[..., None], a]).astype(np.float32); pm = warp(pm, 2.4, h, w, sd, border=cv2.BORDER_CONSTANT); a = pm[..., 3]; c = np.where(a[..., None] > .01, pm[..., :3]/np.maximum(a, .01)[..., None], 0); st = tile(STK[4], h, w, sd); lo = soft(12, h, w, sd)-.5; hs = hsv(np.clip(c, 0, 1)); hs[..., 1] = np.clip(hs[..., 1]*1.08, 0, 1); c = rgbf(hs); c *= (1+st*.035+lo*.10)[..., None]; m_ = a > .5
        s = np.zeros((h, w), bool); s[:, 1:] |= m_[:, 1:] != m_[:, :-1]; s[1:] |= m_[1:] != m_[:-1]; s[-1] |= False; pr = .6+.8*soft(24, h, w, sd+3); L = np.clip(3.2*pr-dist(s)+.6, 0, 1); cc = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 1.2); e = np.zeros((h, w), bool); e[:, 1:] |= np.abs(cc[:, 1:]-cc[:, :-1]).sum(-1) > .30; e[1:] |= np.abs(cc[1:]-cc[:-1]).sum(-1) > .30; txt = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 14); L = np.maximum(L, np.clip(1.5*pr-dist(e)+.4, 0, 1)*.8*(1-ss(.06, .14, txt))); c = c*(1-L[..., None])+np.array([.13, .10, .18])*L[..., None]; out = np.dstack([c, np.maximum(a, L)]); m['w'] = m['w']+2*p/4; m['h'] = m['h']+p/4; m['ax'] = m['ax']+p/4; m['ay'] = m['ay']+p/4; H, W = h, w
    pm = np.dstack([out[..., :3]*out[..., 3:], out[..., 3]]).astype(np.float32); q = cv2.resize(pm, (W//2, H//2), interpolation=cv2.INTER_AREA); al = q[..., 3:]; rgb = np.where(al > .004, q[..., :3]/np.maximum(al, .004), 0); v = (np.clip(np.dstack([rgb, al]), 0, 1)*255+.5).astype(np.uint8); cv2.imwrite(f'{O}/{k}.png', cv2.cvtColor(v, cv2.COLOR_RGBA2BGRA)); 
    if m['glow'] and not m['flat']: L_ = np.zeros(v.shape[:2]+(4,), np.uint8); L_[:int((m['glowH']+3)*2), :, 0] = m['glow']; L_[..., 3] = 255; cv2.imwrite(f'{O}/{k}_id.png', L_)
    if not m.get('keep'): m['res'] = .82 if k.startswith('sight_') else .9
    m = {a: b for a, b in m.items() if a not in ('glow', 'glowH')};  m['flat'] = bool(m['flat'])
    if not m['flat']: m.pop('flat')
    json.dump(m, open(f'{O}/{k}.json', 'w'), ensure_ascii=False); T.append(v)
S = np.full((1200, 1900, 3), 190, np.uint8); x = y = rh = 0
for t in T[::4]:
    if x+t.shape[1] > 1900: x = 0; y += rh+4; rh = 0
    if y+t.shape[0] > 1200: break
    a = t[..., 3:]/255; S[y:y+t.shape[0], x:x+t.shape[1]] = t[..., :3]*a+190*(1-a); x += t.shape[1]+4; rh = max(rh, t.shape[0])
cv2.imwrite('/tmp/ink/signs.png', S[..., ::-1]); print(len(T))
