"""logo, garage, dash as drawings.  python ink_ui.py"""
import sys, os; names = sys.argv[1:] or ['logo', 'garage', 'dash']; sys.argv = sys.argv[:1]
import gen_ui, inkpass, artlib, numpy as np, cv2
from PIL import Image
D = '/home/claude/kr/art/ink/ui'; os.makedirs(D, exist_ok=True); R0 = artlib.render
def render(path, W, H, ss=3, samples=None):
    n = os.path.basename(path)[:-4]
    if not os.path.exists(f'{D}/{n}_photo.png') or 'force' in names: R0(path, W, H, ss=3); os.replace(path, f'{D}/{n}_photo.png')
    inkpass.passes(artlib.sc, f'{D}/{n}', W, H)
gen_ui.render = render; gen_ui.out = lambda *a, **k: None; gen_ui.AS = D
for n in names:
    if n != 'force': getattr(gen_ui, n)(); print('DONE', n, flush=True)
