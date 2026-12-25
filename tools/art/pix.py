"""From a clean render to hard pixels: box down, cut the edge, sharpen, few tones, a dark outline."""
import numpy as np, cv2
def load(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
def down(im, k):
    h, w = im.shape[:2]; h, w = h//k*k, w//k*k; p = im[:h, :w].copy(); p[..., :3] *= p[..., 3:]
    q = p.reshape(h//k, k, w//k, k, 4).mean((1, 3)); a = q[..., 3:]; q[..., :3] = np.where(a > 1e-4, q[..., :3]/np.maximum(a, 1e-4), 0); return q
def sharpen(rgb, a, amt=.6, s=.8):
    w = (a > .5).astype(np.float32); b = cv2.GaussianBlur(rgb*w[..., None], (0, 0), s); n = cv2.GaussianBlur(w, (0, 0), s); b = b/np.maximum(n, 1e-3)[..., None]
    return np.clip(rgb+(rgb-b)*amt, 0, 1)
def curve(rgb, c=1.12, p=.46, sat=1.12):
    g = (rgb*[.3, .59, .11]).sum(-1, keepdims=True); rgb = g+(rgb-g)*sat; return np.clip((rgb-p)*c+p, 0, 1)
def quant(rgb, mask, n=32, seed=1):
    """few colours: k-means in Lab over the pixels of the mask"""
    px = rgb[mask]; 
    if len(px) < n: return rgb
    lab = cv2.cvtColor(px[None].astype(np.float32), cv2.COLOR_RGB2LAB)[0]; cv2.setRNGSeed(seed)
    s = lab if len(lab) < 60000 else lab[np.random.default_rng(1).choice(len(lab), 60000, False)]
    _, _, C = cv2.kmeans(s.astype(np.float32), n, None, (3, 24, .5), 2, cv2.KMEANS_PP_CENTERS)
    d = ((lab[:, None]-C[None])**2).sum(-1) if len(lab) < 200000 else None
    if d is None: i = np.concatenate([((q[:, None]-C[None])**2).sum(-1).argmin(1) for q in np.array_split(lab, 32)])
    else: i = d.argmin(1)
    out = rgb.copy(); out[mask] = np.clip(cv2.cvtColor(C[i][None].astype(np.float32), cv2.COLOR_LAB2RGB)[0], 0, 1); return out
def outline(a, inside=False):
    k = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8); s = (a > .5).astype(np.uint8)
    return ((cv2.erode(s, k, borderValue=0) == 0) & (s == 1)) if inside else ((cv2.dilate(s, k) == 1) & (s == 0))
def ramp(L, col):
    """the game's paint: a tone 0..1 into this colour's shadow, body, light and glint"""
    c = np.array([(col >> 16) & 255, (col >> 8) & 255, col & 255], np.float32)/255
    keys = [(0, c*.10+np.array([.02, .01, .05])), (.22, c*.30+np.array([.03, .01, .07])), (.42, c*.62+np.array([.02, .0, .04])), (.60, c*.96), (.76, c*.92+.13), (.90, c*.45+np.array([.50, .52, .56])), (1, np.array([1, 1, 1]))]
    out = np.zeros(L.shape+(3,), np.float32)
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        m = (L >= a) & (L <= b); t = ((L-a)/(b-a))[..., None]; out = np.where(m[..., None], ca+(cb-ca)*t, out)
    return np.clip(out, 0, 1)
