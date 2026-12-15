"""Clear flat grey sheet background left around a cut-out figure (between legs, around horns,
inside flame rings). Works in place on assets/sprites/<name>.png; run finish_sprites.py after.

A pixel is leftover background when it is neutral grey (no colour cast), in the sheet's grey
range, and smooth (painted metal has texture). Only grey that touches the outside or a hole is
cleared, so grey armour inside the figure stays."""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
SPR = os.path.join(ROOT, 'assets', 'sprites')


def clean(a, lo=78, hi=160, satmax=9, sdmax=999.0):
    a = a.copy(); rgb = a[..., :3].astype(np.float32); al = a[..., 3]
    lum = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    m = ndimage.uniform_filter(lum, 3); sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 3) - m * m, 0))
    cand = (al > 0) & (sat < satmax) & (lum > lo) & (lum < hi) & (sd < sdmax)
    clear = al < 40
    lab, n = ndimage.label(cand)
    if not n: return a, 0
    touch = np.unique(lab[ndimage.binary_dilation(clear, iterations=2) & cand])
    kill = np.isin(lab, touch[touch > 0])
    kill = ndimage.binary_dilation(kill, iterations=1) & (sat < satmax + 4) & (lum > lo - 10) & (lum < hi + 10)
    soft = ndimage.gaussian_filter(kill.astype(np.float32), 0.8)
    a[..., 3] = np.clip(al * (1 - np.clip(soft * 1.4, 0, 1)), 0, 255).astype(np.uint8)
    return a, int(kill.sum())


def main():
    man = json.load(open(os.path.join(ROOT, 'assets', 'sprites.json')))
    for name in sys.argv[1:]:
        p = os.path.join(SPR, name + '.png'); a = np.asarray(Image.open(p).convert('RGBA'))
        e = man.get(name, {}); fw = e.get('fw') or a.shape[1]; fh = e.get('fh') or a.shape[0]
        out = a.copy(); tot = 0
        for y in range(0, a.shape[0], fh):
            for x in range(0, a.shape[1], fw):
                c, k = clean(a[y:y + fh, x:x + fw]); out[y:y + fh, x:x + fw] = c; tot += k
        Image.fromarray(out, 'RGBA').save(p); print(name, 'cleared', tot)


if __name__ == '__main__':
    main()
