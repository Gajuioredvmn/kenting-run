"""The painted cars (art/v3) -> atlases.  python pack3.py [ids...]   Each picture: page, x, y, w, h, where its corner stands (in its own dots), dots per dot of the game."""
import sys, os, json, glob, numpy as np; sys.path.insert(0, '/home/claude/kr/tools'); from pack2 import pages, trim, webp, AS, S
V3 = '/home/claude/kr/art/v3'
def one(cid):
    d = f'{V3}/{cid}'; m = json.load(open(d+'/meta.json')); D = {k: m[k] for k in ('ax', 'ay', 'tx', 'ty', 'race', 'crew', 'turn') if k in m}; tot = 0
    if 'turn' not in m or any(not os.path.exists(f'{d}/{k}_{i}.npz') for k in ('race', 'crew', 'turn') for i in range(len(m[k]))): print('not yet', cid); return None
    for nm, ks in (('race', (('r', 'race'), ('c', 'crew'))), ('turn', (('t', 'turn'),))):
        I = {}; O = {}
        for c, k in ks:
            for i in range(len(m[k])):
                z = np.load(f'{d}/{k}_{i}.npz'); im, L, x, y = trim(z['im'], z['ms']); I[f'{c}{i}'] = (im, L, x+int(z['org'][0]), y+int(z['org'][1]), False); O[f'{c}{i}'] = float(z['out'])
        if nm == 'race': im = I['r0'][0]; h = im.shape[0]; xs = np.where((im[int(h*.62):, :, 3] > 90).any(0))[0]; D['hw'] = round(max(m['ax']*3-I['r0'][2]-xs.min(), xs.max()+I['r0'][2]-m['ax']*3)/3)
        A, B, P = pages(I); D[nm+'N'] = len(A); [os.remove(f) for f in glob.glob(f'{AS}/car_{cid}_{nm}*.webp')]
        for i, a in enumerate(A): ys = np.where(a[..., 3].any(1))[0].max()+9; h = min(S, (ys+63)//64*64); tot += webp(f'{AS}/car_{cid}_{nm}{i}.webp', a[:h], 88); tot += webp(f'{AS}/car_{cid}_{nm}{i}m.webp', B[i][:h], 100, True)
        D[nm+'P'] = {k: [*P[k], O[k] if O[k] % 1 else int(O[k])] for k in P}
    print(cid, 'pages', D['raceN'], D['turnN'], 'half width', D['hw'], tot//1024, 'KB', flush=True); return D
if __name__ == '__main__':
    f = f'{AS}/atlas.json'; J = json.load(open(f)); ids = sys.argv[1:] or [os.path.basename(p) for p in sorted(glob.glob(V3+'/*'))]
    for c in ids:
        D = one(c)
        if D: J['cars'][c] = D
    json.dump(J, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)
