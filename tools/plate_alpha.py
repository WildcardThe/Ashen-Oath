"""Cut the cool teal backdrop off the metal button and title plates, so no dark blue box shows around the gold frame.
Only teal that reaches the picture's border is cleared: the teal panel inside the frame stays.
Run: python3 tools/plate_alpha.py   (saves lossless RGBA WebP in place; skips plates that already have alpha)"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'ui', 'panel')
for name in ('btn_plate', 'title_plate'):
    p = os.path.join(D, name + '.webp'); im = Image.open(p)
    if im.mode == 'RGBA' and np.asarray(im)[..., 3].min() < 255: print(name, 'already cut'); continue
    a = np.asarray(im.convert('RGB')).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    teal = ((b > r + 4) & (g > r)) | (lum < 26)          # cool backdrop and its dark vignette; the gold is warm (r > b)
    lab, _ = ndimage.label(teal)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, edge[edge > 0])
    bg = ndimage.binary_opening(bg, iterations=1) | (bg & ~ndimage.binary_dilation(~bg, iterations=1))
    al = 1 - ndimage.gaussian_filter(bg.astype(np.float32), 0.8)
    al = np.where(bg & (al < 0.5), 0, al)
    out = np.dstack([a, np.clip(al, 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(p, lossless=True, method=6)
    print(name, 'cut', int(bg.sum()), 'px of', bg.size)
