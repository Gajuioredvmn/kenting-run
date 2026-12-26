"""trycar.py id out.png [--yaws=0,27,-62,180,112] [--ss=4] [--col=hex] [--crew] : quick proofs of a car"""
import sys, os
opt = {a[2:].split('=')[0]: (a.split('=')+['1'])[1] for a in sys.argv if a.startswith('--')}; os.environ['INKSS'] = opt.get('ss', '4')
import time; import fleet, artlib, carpages, paintcar, cv2, numpy as np; from artlib import *; from make_cars import cam, RW, RH_, TW, TH_
COL = dict(rosso=(0xd8141c, 0xf4f2ec), vespa=(0xf2c21a, 0x18181c), argento=(0xc8ccd2, 0xf4f2ec), ballena=(0x1a46b0, 0xffffff), bamboo=(0x1e7a4a, 0xf4f2ec), blanco=(0xf2f2ee, 0xf4f2ec), adler=(0x18181c, 0xf4f2ec), raiden=(0x6a2ab8, 0x3af0ff), arancia=(0xf2701a, 0xffffff), oro=(0xd8b874, 0xf4f2ec))
def bg(h, w, y0): b = np.zeros((h, w, 3), np.float32); b[:] = (.42, .42, .47); b[:max(0, y0)] = (.72, .84, .92); return b
id = sys.argv[1]; T = []; t0 = time.time(); reset(samples=4); daylight(); S, M = fleet.FLEET[id](); seat_ = fleet.LASTSEAT[0]
if 'crew' in opt:
    import crew2; crew2.seated(id, seat_, opt['crew'] if opt['crew'] != '1' else 'idle', int(opt.get('ph', 0)))
root = bake(); print('built', round(time.time()-t0, 1), len(root.data.polygons)); kind = opt.get('cam', 'race'); W, H = (RW, RH_) if kind == 'race' else (TW, TH_); c_ = cam(kind); z = float(opt.get('z', 1.6))
for y in [int(q) for q in opt.get('yaws', '0,27,-62,180,112').split(',')]:
    t1 = time.time(); root.rotation_euler = (0, 0, y*D2R); bpy.context.view_layer.update(); P = carpages.pages(artlib.sc, W, H, None, int(opt.get('light', 5))); t2 = time.time(); o, ms, zs, (x0, y0) = paintcar.paint(P, c_, seed=11, out=3); c1, c2 = COL[id]; c1 = int(opt['col'], 16) if 'col' in opt else c1; o = paintcar.tint(o, ms, c1, c2); h, w = o.shape[:2]; pd = 24; b = bg(h+2*pd, w+2*pd, 60); a = o[..., 3:]; b[pd:pd+h, pd:pd+w] = b[pd:pd+h, pd:pd+w]*(1-a)+o[..., :3]*a; T.append((np.clip(b, 0, 1)*255).astype(np.uint8)); print(y, 'pages', round(t2-t1, 1), 'paint', round(time.time()-t2, 1), o.shape, flush=True)
cols = int(opt.get('cols', 2)); rows = [T[i:i+cols] for i in range(0, len(T), cols)]; R = []
for r in rows: hh = max(t.shape[0] for t in r); R.append(np.hstack([np.pad(t, ((0, hh-t.shape[0]), (0, 6), (0, 0))) for t in r]))
ww = max(r.shape[1] for r in R); s = np.vstack([np.pad(r, ((0, 6), (0, ww-r.shape[1]), (0, 0))) for r in R]); s = cv2.resize(s, None, fx=z/1.6*1.0, fy=z/1.6*1.0, interpolation=cv2.INTER_AREA) if z != 1.6 else s; cv2.imwrite(sys.argv[2], s[..., ::-1]); print(s.shape, round(time.time()-t0))
