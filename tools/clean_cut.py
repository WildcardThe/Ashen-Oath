"""Cut a single object off a flat grey background without grey halos.

- the background colour is estimated smoothly from the flat grey around the object
- pale glows and haze painted onto the grey (lighter than it and nearly colourless) count as background when they are
  reached from the picture's border, so they disappear instead of leaving a whitish fringe
- flat grey pockets enclosed by the object (seen through windows, between cables, between the halves of a wreck) are
  cleared, but only when they are as flat and as close to the background as the background itself, so painted grey
  stone or metal (which always has texture) stays
- colourful glows (a rift's violet light) may be kept as soft translucent light with the grey taken out of it
Use: from clean_cut import clean_cut; rgba = clean_cut(rgb_array, keep_colour_glow=False)"""
import numpy as np
from scipy import ndimage


def background(c):
    border = np.concatenate([c[:4].reshape(-1, 3), c[-4:].reshape(-1, 3), c[:, :4].reshape(-1, 3), c[:, -4:].reshape(-1, 3)])
    med = np.median(border, 0)
    near = np.sqrt(((c - med) ** 2).sum(2)) < 16
    lab, _ = ndimage.label(near)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bgm = ndimage.binary_erosion(np.isin(lab, edge[edge > 0]), iterations=3)
    num = ndimage.gaussian_filter(np.where(bgm[..., None], c, 0), (24, 24, 0))
    den = ndimage.gaussian_filter(bgm.astype(np.float32), 24)[..., None]
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), med), med


def clean_cut(rgb, keep_colour_glow=False, min_piece=14, gap_tol=11, glow_reach=90, pockets=True, glows=True, pocket_min=30):
    c = rgb.astype(np.float32)
    bg, med = background(c)
    diff = c - bg; d = np.sqrt((diff ** 2).sum(2))
    sat = c.max(2) - c.min(2); lum = c.mean(2); blum = bg.mean(2)
    # local flatness: the background is smooth, painted surfaces are not
    m = ndimage.uniform_filter(lum, 5); sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 5) - m * m, 0)); flat = sd < 3.2
    pale_glow = (lum >= blum - 3) & (sat < 34) & (((d < glow_reach) & (sd < 5.5)) | ((d < 42) & (sd < 12)))   # glows are smooth, lit rock is not
    if not glows: pale_glow = (d < 15) & (sd < 4)   # pale bone and stone on the grey: no glow guessing, it eats the walls
    colour_glow = (sat >= 34) & (d < 120) & (lum >= blum - 25)
    bgish = (d < 15) | pale_glow | (colour_glow if keep_colour_glow else False)
    lab, _ = ndimage.label(bgish)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    outside = np.isin(lab, edge[edge > 0])
    fg = ~outside
    # enclosed flat grey pockets
    pocket = fg & (((d < gap_tol) & flat & (sat < 20)) | (pale_glow & (sd < 4)))   # also smooth glow trapped between beams
    pl, pn = ndimage.label(pocket)
    if pn and pockets:
        sz = ndimage.sum(pocket, pl, range(1, pn + 1))
        fg &= ~np.isin(pl, [i + 1 for i, s in enumerate(sz) if s >= pocket_min])
    fg = ndimage.binary_opening(fg, iterations=1)
    fl, fn = ndimage.label(fg)
    if fn:
        sz = ndimage.sum(fg, fl, range(1, fn + 1))
        pale = ((lum >= blum - 3) & (sat < 34)).astype(np.float32)
        pf = ndimage.mean(pale, fl, range(1, fn + 1))
        # tiny pale flecks are leftover glow, not debris
        fg = np.isin(fl, [i + 1 for i, (s, q) in enumerate(zip(sz, pf)) if s >= min_piece and not (s < 400 and q > 0.45)])
    al = ndimage.gaussian_filter(fg.astype(np.float32), 0.7)
    al = np.where(fg, np.maximum(al, 0.5), al * 0.6)
    # the outermost ring of the object still carries some grey: take the background colour back out
    ring = (al < 0.98)
    rgb_o = np.where(ring[..., None], np.clip(bg + diff / np.maximum(al, 0.35)[..., None], 0, 255), c)
    if keep_colour_glow:
        # soft light: alpha from how far the colour is pushed away from the grey
        soft = np.clip((d - 14) / 90, 0, 1) * (outside & colour_glow) * ndimage.binary_dilation(fg, iterations=40)
        soft = ndimage.gaussian_filter(soft, 1.0)
        al = np.maximum(al, soft)
        rgb_o = np.where((soft > al - 1e-6)[..., None] & (soft > 0.02)[..., None],
                         np.clip(bg + diff / np.maximum(soft, 0.25)[..., None], 0, 255), rgb_o)
    al = np.where(al < 0.05, 0, al)
    rgba = np.dstack([rgb_o, al * 255]).astype(np.uint8)
    ys, xs = np.nonzero(al > 0.05)
    if not len(ys): return None
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
