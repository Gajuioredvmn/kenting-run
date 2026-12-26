"""The other traffic (art/v3t) -> atlases t*.webp, tm*.webp"""
import sys, os, json, glob, numpy as np; sys.path.insert(0, '/home/claude/kr/tools'); from pack2 import pages, trim, webp, shrink, AS
D = '/home/claude/kr/art/v3t'; FINE = {'sedan', 'hatch', 'wagon', 'taxi', 'police', 'suv', 'pickup'}
if __name__ == '__main__':
    I = {}; K = {}; J = {}; T = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(D+'/*.json'))}
    for t, m in T.items():
        tr = .92 if t in FINE else .74
        for i, q in enumerate(m['fr']): z = np.load(f'{D}/{t}_{i}.npz'); im, L, kx, ky = shrink(z['im'], z['ms'], tr); K[f'{t}_{i}'] = (kx, ky, z['org']); I[f'{t}_{i}'] = (*trim(im, L), False)
    A, B, P = pages(I); [os.remove(f) for p in ('t[0-9]*.webp', 'tm[0-9]*.webp') for f in glob.glob(f'{AS}/{p}')]; tot = sum(webp(f'{AS}/t{i}.webp', a, 88)+webp(f'{AS}/tm{i}.webp', B[i], 100, True) for i, a in enumerate(A))
    for t, m in T.items():
        tr = .92 if t in FINE else .74; fr = []
        for i, q in enumerate(m['fr']): p, (kx, ky, org) = P[f'{t}_{i}'], K[f'{t}_{i}']; fr.append([q['yaw'], *p[:5], round((q['ax']*2-org[0])*kx-p[5], 1), round((q['ay']*2-org[1])*ky-p[6], 1)])
        J[t] = dict(ppm=m['ppm']*2*tr, len=m['len'], wid=min(m['wid'], 2.6), h=m['h'], fr=fr)
    f = f'{AS}/atlas.json'; a = json.load(open(f)); old = a.get('traffic', {}).get('v', {}); [J[t].update(len=old[t]['len'], wid=old[t]['wid']) for t in J if t in old]; a['traffic'] = dict(n=len(A), v=J); json.dump(a, open(f, 'w'), separators=(',', ':'), ensure_ascii=False); print('traffic', len(J), 'pages', len(A), tot//1024, 'KB')
