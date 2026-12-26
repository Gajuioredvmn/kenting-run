import os, sys; os.environ['INKSS']='4'
import crew2, artlib, carpages, paintcar, cv2, numpy as np; from artlib import *
T=[]; ids = sys.argv[2].split(','); pose = sys.argv[3] if len(sys.argv) > 3 else 'idle'; yw = [float(q) for q in (sys.argv[4] if len(sys.argv) > 4 else '205,0').split(',')]
for id in ids:
    reset(samples=4); daylight(); crew2.seated(id, (.36, 0, .35), pose, 1); root = bake()
    for y in yw:
        root.rotation_euler = (0, 0, y*D2R); cam_persp((0, -4.0, 1.25), 150, 100, 480, 75, 58); bpy.context.view_layer.update(); P = carpages.pages(artlib.sc, 150, 100, None, 5); o, ms, zs, _ = paintcar.paint(P, (480, 75, 58), seed=3, out=3); b = np.full((330, 420, 3), (.55, .66, .74), np.float32); h, w = o.shape[:2]; h, w = min(h, 330), min(w, 420); o = o[:h, :w]; b[330-h:, (420-w)//2:(420-w)//2+w] = b[330-h:, (420-w)//2:(420-w)//2+w]*(1-o[..., 3:])+o[..., :3]*o[..., 3:]; T.append((np.clip(b, 0, 1)*255).astype(np.uint8))
n = len(yw)*2; R = [np.hstack(T[i:i+n]+[T[0]*0]*(n-len(T[i:i+n]))) for i in range(0, len(T), n)]; cv2.imwrite(sys.argv[1], np.vstack(R)[..., ::-1])
