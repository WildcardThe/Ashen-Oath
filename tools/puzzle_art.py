"""Grail puzzle art per faction (grail_puzzle_prompts.txt): the window (a frame on flat grey with a dark empty screen)
and the cover picture that is cut into 5 x 3 pieces. Sources: assets/source/puzzles/<faction>_puzzle_window.jpg and
<faction>_puzzle_cover.jpg. Writes assets/ui/puzzle/<faction>_window.webp (frame cut off its grey, screen transparent),
<faction>_cover.webp and puzzle.json {faction: [screen x, y, w, h] in window pixels, window w, h}.
Run: python3 tools/puzzle_art.py"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_cut import clean_cut

SRC = 'assets/source/puzzles'; OUT = 'assets/ui/puzzle'; W = 1100
os.makedirs(OUT, exist_ok=True); info = json.load(open(f'{OUT}/puzzle.json')) if os.path.exists(f'{OUT}/puzzle.json') else {}   # sources may be only the new ones
for f in sorted(x[:-len('_puzzle_window.jpg')] for x in os.listdir(SRC) if x.endswith('_puzzle_window.jpg')):
    a = np.asarray(Image.open(f'{SRC}/{f}_puzzle_window.jpg').convert('RGB'))[4:-4, 4:-4]
    rgba = clean_cut(a, pockets=False)
    if rgba.shape[:2] != a.shape[:2]: rgba = np.asarray(Image.fromarray(rgba).resize((a.shape[1], a.shape[0])))
    rgba = rgba.copy()
    # the screen: the big dark flat region in the middle
    # the screen: the flat, even dark region around the middle, grown from the centre
    cy, cx = a.shape[0] // 2, a.shape[1] // 2
    af = a.astype(np.float32); c0 = np.median(af[cy - 40:cy + 40, cx - 60:cx + 60].reshape(-1, 3), 0)
    lum = af.mean(2); sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 7) - ndimage.uniform_filter(lum, 7) ** 2, 0))
    flat = (np.sqrt(((af - c0) ** 2).sum(2)) < 16) & (sd < 5)
    lab, n = ndimage.label(ndimage.binary_opening(flat, iterations=2))
    scr = lab == lab[cy, cx]
    ys, xs = np.nonzero(scr); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    # grow out over the screen's darker, vignetted rim (along the middle lines) up to the frame
    dk = a.max(2) < 48; my, mx = (y0 + y1) // 2, (x0 + x1) // 2
    while x0 > 1 and dk[my - 20:my + 20, x0 - 1].mean() > 0.8: x0 -= 1
    while x1 < a.shape[1] - 1 and dk[my - 20:my + 20, x1].mean() > 0.8: x1 += 1
    while y0 > 1 and dk[y0 - 1, mx - 40:mx + 40].mean() > 0.8: y0 -= 1
    while y1 < a.shape[0] - 1 and dk[y1, mx - 40:mx + 40].mean() > 0.8: y1 += 1
    rgba[y0 + 2:y1 - 2, x0 + 2:x1 - 2, 3] = 0
    al = rgba[..., 3] > 20; yy, xx = np.nonzero(al); bx0, bx1, by0, by1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    crop = Image.fromarray(rgba[by0:by1, bx0:bx1]); k = W / crop.width
    crop = crop.resize((W, round(crop.height * k)), Image.LANCZOS)
    X0, Y0, X1, Y1 = round((x0 - bx0) * k), round((y0 - by0) * k), round(x1 * k - bx0 * k), round(y1 * k - by0 * k)
    # grow over the dark rim of the screen up to the frame, then clear it all
    c = np.asarray(crop).copy(); dk = (c[..., :3].max(2) < 45) | (c[..., 3] < 30); my, mx = (Y0 + Y1) // 2, (X0 + X1) // 2
    while X0 > 1 and dk[Y0 + 10:Y1 - 10, X0 - 1].mean() > 0.9: X0 -= 1
    while X1 < c.shape[1] - 1 and dk[Y0 + 10:Y1 - 10, X1].mean() > 0.9: X1 += 1
    while Y0 > 1 and dk[Y0 - 1, X0 + 10:X1 - 10].mean() > 0.9: Y0 -= 1
    while Y1 < c.shape[0] - 1 and dk[Y1, X0 + 10:X1 - 10].mean() > 0.9: Y1 += 1
    c[Y0 + 1:Y1 - 1, X0 + 1:X1 - 1, 3] = 0
    Image.fromarray(c).save(f'{OUT}/{f}_window.webp', quality=90)
    info[f] = {'w': crop.width, 'h': crop.height, 'screen': [X0, Y0, X1 - X0, Y1 - Y0]}
    Image.open(f'{SRC}/{f}_puzzle_cover.jpg').convert('RGB').resize((1200, 670), Image.LANCZOS).save(f'{OUT}/{f}_cover.webp', quality=86)
    print(f, info[f])
json.dump(info, open(f'{OUT}/puzzle.json', 'w'))
