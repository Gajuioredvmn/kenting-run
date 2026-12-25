"""the app's icon: the sun, the sea, the car.  -> assets/icon.png, assets/icon-192.png"""
import numpy as np, cv2, sys
from PIL import Image, ImageDraw
sys.path.insert(0, 'tools/art')
N = 128; im = Image.new('RGBA', (N, N), (255, 120, 62, 255)); d = ImageDraw.Draw(im)
top, bot = np.array([42, 58, 132]), np.array([255, 150, 92])
for y in range(N):
    t = min(1, y/78); t = np.floor(t*12)/12; c = (top*(1-t)+bot*t).astype(int); d.line([(0, y), (N, y)], fill=tuple(c)+(255,))
d.ellipse([28, 16, 100, 88], fill=(255, 214, 84, 255)); d.ellipse([31, 19, 90, 78], fill=(255, 230, 128, 255))
for i, y in enumerate((62, 70, 78)): d.rectangle([24, y, 104, y+2+i], fill=(255, 150+i*2, 92, 255))
d.rectangle([0, 82, N, 96], fill=(30, 128, 178, 255))
rs = np.random.RandomState(4)
for _ in range(26): x, y = rs.randint(0, N), rs.randint(83, 95); d.line([(x, y), (x+rs.randint(4, 12), y)], fill=(255, 226, 160, 255) if 34 < x < 94 else (92, 186, 214, 255))
d.polygon([(-20, N), (40, 95), (88, 95), (N+20, N)], fill=(74, 70, 84, 255)); d.rectangle([0, 95, 38, 97], fill=(240, 210, 140, 255)); d.rectangle([90, 95, N, 97], fill=(240, 210, 140, 255))
d.polygon([(-20, N), (40, 97), (0, 97), (0, N)], fill=(236, 200, 128, 255)); d.polygon([(N+20, N), (88, 97), (N, 97)], fill=(236, 200, 128, 255)); d.line([(64, 97), (64, 101)], fill=(255, 246, 220, 255), width=2)
z = np.load('art/px/rosso_t20.npz')['im']; ys, xs = np.where(z[..., 3] > 0); z = z[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.float32)
L = np.load('art/px/rosso_t20.npz')['L'][ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.float32)/255
m = L[..., 0:1] > .8; g = z[..., :3].mean(-1, keepdims=True)/255; t = np.clip((g-.70)/.30, 0, 1); paint = np.clip(np.array([222, 22, 28])*np.clip(g/.70, 0, 1)**1.15*(1-t*.8)+np.array([255, 128, 104])*t*.8, 0, 255); z[..., :3] = np.where(m, paint, z[..., :3])
w = 116; h = int(z.shape[0]*w/z.shape[1]); a = z[..., 3:]/255; p = cv2.resize(np.concatenate([z[..., :3]*a, a*255], -1), (w, h), interpolation=cv2.INTER_AREA); al = p[..., 3:]/255; p[..., :3] /= np.maximum(al, .01); p[..., 3] = (al[..., 0] > .5)*255
c = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8), 'RGBA'); d.ellipse([10, 112, 118, 124], fill=(44, 40, 56, 255)); im.alpha_composite(c, ((N-w)//2, 122-h))
im.resize((512, 512), 0).convert('RGB').save('assets/icon.png'); im.resize((192, 192), Image.LANCZOS).convert('RGB').save('assets/icon-192.png'); print('ok')
