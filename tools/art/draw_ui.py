import sys; sys.path.insert(0, '/home/claude/kr/tools/art'); from drawcar import *; from PIL import Image
D = '/home/claude/kr/art/ink/ui'; AS = '/home/claude/kr/assets2'
for n in sys.argv[1:] or ['logo', 'garage', 'dash']:
    P = np.load(f'{D}/{n}.npz'); o = drawcar(P, loadp(f'{D}/{n}_photo.png').astype(np.float32)/255, None, dict(logo=30, garage=75, dash=560)[n]*4, seed=5); hs = hsv(o[..., :3]) if n == 'logo' else None
    if hs is not None: hs[..., 1] = np.clip(hs[..., 1]*1.22, 0, 1); hs[..., 2] *= .98; o[..., :3] = rgbf(hs)
    a = (np.clip(o, 0, 1)*255+.5).astype(np.uint8); Image.fromarray(a).save(f'{AS}/{n}.webp', 'WEBP', quality=92, method=5, alpha_quality=95); bg = np.array([.5, .75, .95]); v = o[..., :3]*o[..., 3:]+bg*(1-o[..., 3:]); cv2.imwrite(f'/tmp/ink/ui_{n}.png', (np.clip(v, 0, 1)*255).astype(np.uint8)[..., ::-1]); print(n, a.shape)
