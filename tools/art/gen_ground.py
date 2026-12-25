"""Ground: 256-pixel tiles that repeat without a seam, drawn with a small palette.  python gen_ground.py"""
import numpy as np, cv2, os
N = 256; O = '/home/claude/kr/art/out/ground'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:N, 0:N]
def vn(c, seed):
    """periodic value noise with c cells across"""
    r = np.random.default_rng(seed).random((c, c)); g = np.arange(N)*c/N; i = g.astype(int); f = g-i; f = f*f*(3-2*f); j = (i+1) % c
    a = r[np.ix_(i, i)]; b = r[np.ix_(i, j)]; d = r[np.ix_(j, i)]; e = r[np.ix_(j, j)]; fx = f[None]; fy = f[:, None]; return (a*(1-fx)+b*fx)*(1-fy)+(d*(1-fx)+e*fx)*fy
def fbm(c, seed, o=4): s = 0; w = 0; a = 1.; 
def fb(c, seed, o=4):
    s = np.zeros((N, N)); w = 0; a = 1.
    for k in range(o):
        if c*2**k > N: break
        s += vn(c*2**k, seed+k*13)*a; w += a; a *= .55
    return s/w
def hexs(c): return np.array([[(q >> 16 & 255), (q >> 8 & 255), (q & 255)] for q in c], float)
def pal(v, cols, dither=.0, seed=1):
    """v 0..1 to the nearest of a few colours"""
    C = hexs(cols); n = len(cols); q = v*n+(np.random.default_rng(seed).random((N, N))-.5)*dither; return C[np.clip(q.astype(int), 0, n-1)]
def spots(n, r0, r1, seed, sq=1.0):
    """n round grains with wrap-round; returns the height field"""
    q = np.random.default_rng(seed); h = np.zeros((N, N))
    for _ in range(n):
        cx, cy, r = q.integers(0, N), q.integers(0, N), q.uniform(r0, r1); R = int(r)+2; ys, xs = np.mgrid[-R:R+1, -R:R+1]; d = np.sqrt((xs/sq)**2+ys**2)/r; v = np.clip(1-d*d, 0, 1); iy, ix = (cy+ys) % N, (cx+xs) % N; h[iy, ix] = np.maximum(h[iy, ix], v*(.6+.4*q.random()))
    return h
def lit(h, k=2.0): return (np.roll(h, 1, 0)-np.roll(h, -1, 0))*-.5*k+(np.roll(h, 1, 1)-np.roll(h, -1, 1))*-.5*k*.7
def save(n, im): im = np.clip(im, 0, 255).astype(np.uint8); cv2.imwrite(f'{O}/{n}.png', im[..., ::-1])
def mul(im, k): return im*k[..., None]
# asphalt: grey stones in tar, a few pale ones, fine cracks
def asphalt(seed, base, cracks=5):
    g = spots(5200, 1.0, 2.2, seed); v = .34+.30*g+.18*(fb(4, seed+2)-.5)+rng.normal(0, .05, (N, N)); im = pal(np.clip(v, 0, .999), base); q = np.random.default_rng(seed)
    p = q.random((N, N)) > .992; im[p] = im[p]*.4+np.array([196, 196, 190])*.6
    for _ in range(cracks):
        x, y, a = q.uniform(0, N), q.uniform(0, N), q.uniform(0, 6.28)
        for _ in range(int(q.uniform(40, 150))): a += q.normal(0, .35); x += np.cos(a); y += np.sin(a); im[int(y) % N, int(x) % N] *= .78
    return im
save('asphalt', asphalt(1, [0x3e4046, 0x46484e, 0x4e5057, 0x565860, 0x60626a, 0x6c6e76]))
save('asphalt_old', asphalt(21, [0x54565c, 0x5e6066, 0x686a70, 0x72747a, 0x7e8086, 0x8c8e92], 7))
# grass from above: thousands of short blades over a mottled bed
def grass(seed, cols, blades=7000, bed=.35, L=(3, 9)):
    q = np.random.default_rng(seed); v = bed*fb(5, seed)+.25*fb(24, seed+5); im = pal(np.clip(v, 0, .999), cols[:4]); C = hexs(cols); n = len(cols)
    m = fb(4, seed+9)
    for _ in range(blades):
        x, y = q.integers(0, N), q.integers(0, N); l = q.integers(*L); k = int(np.clip((.30+.55*m[y, x]+q.normal(0, .16))*n, 0, n-1)); dx = q.normal(0, .35)
        for t in range(l): im[(y-t) % N, int(x+dx*t) % N] = C[min(n-1, k+(t > l*.6))]*(.82+.18*t/l)
    return im
G = [0x2e6a26, 0x3a7c2c, 0x488f34, 0x5aa23e, 0x72b64a, 0x92ca5e, 0xb4de7a]
save('grass', grass(3, G)); save('meadow', grass(4, [0x7a8a3a, 0x8e9e46, 0xa2b254, 0xb8c464, 0xccd47a, 0xdee292, 0xeceaa8], 8000, .5, (4, 12)))
save('scrub', grass(5, [0x163c18, 0x1e4a1e, 0x285a24, 0x346c2c, 0x447e34, 0x5a9440, 0x7cb050], 6000, .45, (2, 6)))
save('verge', mul(pal(np.clip(.25+.5*fb(6, 6)+.25*spots(1500, 1, 3, 6), 0, .999), [0x8a7e64, 0x9a8e72, 0xaa9e82, 0xb8ac90, 0xc6bc9e]), .92+.16*fb(3, 61)))
def patchy(a, b, m, lo=.42, hi=.5): t = np.clip((m-lo)/(hi-lo), 0, 1)[..., None]; return a*(1-t)+b*t
save('grassdirt', patchy(cv2.imread(O+'/verge.png')[..., ::-1].astype(float), grass(8, G, 5000), fb(6, 77)+.10*rng.normal(0, .6, (N, N)), .40, .48))
# sand: ripples and footprints
s = fb(5, 31); rp = np.sin((yy+18*np.sin(xx*2*np.pi/N*2)+30*s)*2*np.pi/16)*.5+.5; save('sand', pal(np.clip(.36+.22*rp+.25*(s-.5)+.10*rng.normal(0, 1, (N, N))*.5, 0, .999), [0xd8bc82, 0xe2c88e, 0xeccf9a, 0xf2daa8, 0xf8e6ba, 0xfcf0cc]))
save('wetsand', pal(np.clip(.30+.4*fb(5, 33)+.05*rng.normal(0, 1, (N, N)), 0, .999), [0xa08862, 0xac946c, 0xb8a078, 0xc4ae86]))
# paving: 國民磚 and the harbour's slabs
def paving(cell, cols, joint, seed, bond=False):
    q = np.random.default_rng(seed); im = np.zeros((N, N, 3)); C = hexs(cols); cy, cx = cell
    for r in range(N//cy):
        for c in range(N//cx):
            col = C[q.integers(0, len(cols))]*q.uniform(.94, 1.05); y, x = r*cy, c*cx+(cx//2 if bond and r % 2 else 0); im[y:y+cy, [(x+k) % N for k in range(cx)]] = col; im[y, [(x+k) % N for k in range(cx)]] = col*1.12; im[y+cy-1, [(x+k) % N for k in range(cx)]] = hexs([joint])[0]; im[y:y+cy, (x+cx-1) % N] = hexs([joint])[0]; im[y:y+cy, x % N] = np.minimum(255, col*1.08)
    return im*(.90+.2*fb(4, seed+4))[..., None]+rng.normal(0, 4, (N, N, 1))
save('paving', paving((16, 16), [0xc8bca4, 0xd0c4ac, 0xc0b49c, 0xd6cab4], 0x8e8470, 41)); save('redpave', paving((16, 32), [0xb8705a, 0xc07a62, 0xac6450, 0xc88a70], 0x7a5a4c, 42, True)); save('slab', paving((64, 64), [0xc8c0b0, 0xd0c8b8, 0xbcb4a4], 0x8a8478, 43)); save('concrete', mul(pal(np.clip(.3+.4*fb(4, 44)+.05*rng.normal(0, 1, (N, N)), 0, .999), [0x9a9488, 0xa69f92, 0xb2ab9e, 0xbeb7aa]), .95+.1*fb(16, 45)))
save('dirt', mul(pal(np.clip(.2+.5*fb(6, 46)+.35*spots(2600, 1, 3.5, 47), 0, .999), [0x7a6444, 0x8a7250, 0x9a825e, 0xaa9470, 0xbca884]), .92+.16*fb(3, 48)))
# stones
def stones(n, r0, r1, cols, bed, seed, k=2.4): h = spots(n, r0, r1, seed, 1.25); l = lit(h, k); q = np.random.default_rng(seed); t = vn(64, seed+1); im = pal(np.clip(.25+.55*t*0.8+.2*q.random((N, N))*.3, 0, .999), cols); im = im*np.clip(.86+l*1.2+.28*h, .4, 1.35)[..., None]; im[h < .08] = hexs([bed])[0]*(.85+.3*q.random((N, N, 1)))[h < .08]; return im
save('gravel', stones(1500, 3, 7, [0x8e8878, 0xa09a88, 0xb2ac9a, 0xc4beae], 0x6e6858, 51)); save('pebble', stones(1700, 3.5, 7, [0x7a7e82, 0x8c9094, 0x9ea2a4, 0xb6b8b8, 0xd0d0cc], 0x54585c, 52)); save('rockshelf', stones(260, 9, 26, [0x5e5242, 0x6c5f4c, 0x7c6e58, 0x8c7e66], 0x3a322a, 53, 1.6)); save('marblescree', stones(520, 5, 16, [0x9a9c9e, 0xb0b2b2, 0xc6c6c4, 0xdcdcd8], 0x6a6c6e, 54, 1.9))
save('mud', mul(pal(np.clip(.2+.6*fb(5, 55)+.04*rng.normal(0, 1, (N, N)), 0, .999), [0x6a6452, 0x767060, 0x847e6c, 0x948e7c]), .9+.2*fb(32, 56)))
# fields, rows running up the picture (the road's own direction)
def rows(per, leaf, soil, seed, n=5200, w=.62, L=(2, 6), top=None, topn=0):
    q = np.random.default_rng(seed); im = pal(np.clip(.2+.6*fb(8, seed), 0, .999), soil); C = hexs(leaf); k = len(leaf); im *= (.72+.28*np.abs(((xx % per)/per)-.5)*2)[..., None]
    for _ in range(n):
        r = q.integers(0, N//per); x = int(r*per+per*.5+q.normal(0, per*w*.26)); y = q.integers(0, N); c = C[int(np.clip((.5+.9*(x-(r+.5)*per)/per*-.6+q.normal(0, .22))*k, 0, k-1))]
        for t in range(q.integers(*L)): im[(y-t) % N, (x+int(q.normal(0, .8))) % N] = c*(.85+.05*t)
    if top is not None:
        T = hexs(top)
        for _ in range(topn): r = q.integers(0, N//per); x = int(r*per+per*.5+q.normal(0, per*.14)); y = q.integers(0, N); c = T[q.integers(0, len(top))]; [im.__setitem__(((y+a) % N, (x+b) % N), c*(1.0-.12*(a+b))) for a in range(3) for b in range(2)]
    return im
SO = [0x7a5a3a, 0x8a6844, 0x9a7850]
save('crop', rows(32, [0x2e6a26, 0x428432, 0x5aa040, 0x7cbc52, 0xa2d468], SO, 61)); save('tea', rows(64, [0x1e5226, 0x2c6a2e, 0x3e8438, 0x5aa048, 0x84bc5e], [0x5a4a30, 0x6a5838, 0x7a6844], 62, 16000, 1.05)); save('pineapple', rows(42, [0x3e6a3a, 0x56824a, 0x769e5e, 0x9ab87a], SO, 63, 6000, .8, (3, 8), [0xd8902a, 0xe8b04a], 160)); save('cabbage', rows(32, [0x4a8a4a, 0x6aa862, 0x90c884, 0xb8e0a8, 0xdcf0cc], SO, 64, 6400, .9, (1, 4))); save('daylily', rows(26, [0x3a6a2a, 0x528238, 0x729e48], [0x4a5a2a, 0x5a6a32, 0x6a7a3a], 65, 6000, 1.0, (3, 8), [0xf08a1a, 0xf8a82a, 0xffc84a, 0xe87a10], 2600)); save('cane', grass(66, [0x4a6a2a, 0x5e8234, 0x749a40, 0x8eb250, 0xacc866, 0xccd888, 0xe0e4a4], 9000, .4, (8, 20)))
# paddies: young rice in straight lines, water between (the water is told from the leaf by its blue)
im = pal(np.clip(.3+.5*fb(4, 71), 0, .999), [0x5a8a9a, 0x6a9cac, 0x7eb0be]); q = np.random.default_rng(71); C = hexs([0x3a8a2a, 0x54a436, 0x74bc48, 0x9cd464])
for r in range(16):
    for c in range(20):
        x, y = c*12.8+6, r*16+8
        for _ in range(16): a = q.normal(0, .5); l = q.integers(4, 9); col = C[q.integers(0, 4)]; [im.__setitem__((int(y-t) % N, int(x+a*t+q.normal(0, .6)) % N), col) for t in range(l)]
save('paddy', im); save('ripe', grass(72, [0xa88a2a, 0xbc9e36, 0xd0b244, 0xe0c456, 0xeed470, 0xf6e494, 0x9aa840], 9000, .5, (4, 11)))
# salt: white crust, pink water
save('salt', patchy(pal(np.clip(.3+.6*fb(6, 81), 0, .999), [0xd8e0ea, 0xe6ecf2, 0xf2f6fa, 0xffffff]), pal(np.clip(.3+.6*fb(4, 82), 0, .999), [0xd8a8b8, 0xe0b8c4, 0xe8c8d0]), fb(3, 83), .56, .60))
save('ballast', stones(3000, 2.2, 4.6, [0x6a6058, 0x7c7268, 0x8e847a, 0x9e968c], 0x463e38, 84, 2.6)); save('leaflitter', mul(grass(85, [0x4a4a24, 0x5e5a2c, 0x7a6a34, 0x8a7a3e, 0x5e7a34, 0x769244, 0x94a854], 5000, .5, (2, 5)), .95+.1*fb(4, 86)))
print(sorted(os.listdir(O)))
