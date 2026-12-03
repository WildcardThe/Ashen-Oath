"""Place the Forge and the Grail monument into each painted town (assets/town/<faction>/).
The new pictures (assets/source/features/<faction>_forge.jpg, <faction>_grail.jpg) are cut off their grey, scaled to the
town's building size and put where the fully built town has the most open ground: a search over the ground area for the
spot whose picture overlaps the existing buildings' outlines least (the Grail first, then the Forge), unless a spot is
fixed in SPOTS. Writes forge.webp / grail.webp + their meta.json entries; then run tools/pack_town.py <faction>.
Run: python3 tools/place_new_buildings.py [faction ...] [--preview dir]"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_cut import clean_cut

FACS = ['concord', 'hollow', 'rustbound', 'scrapjaw', 'deathless', 'palefang', 'thorn', 'silver', 'brood']
TOP = {'hall': ['hall3', 'hall2', 'hall1'], 'fort': ['castle', 'citadel', 'fort'], 'guild': ['mg5', 'mg4', 'mg3', 'mg2', 'mg1']}
# width of each new picture as a share of the town's average building width
SIZE = {'forge': 0.78, 'grail': 0.95}
# fixed spots (centre x, ground y) when the search's choice does not suit a town
SPOTS = {}


def town_mask(d, meta, W, H):
    """quarter-resolution mask of every building of the fully built town"""
    k = 4; m = np.zeros((H // k + 1, W // k + 1), bool)
    keys = [k_ for k_ in meta if k_ not in ('base', 'atlas', 'forge', 'grail')]
    full = set()
    for spot, order in TOP.items(): full.add(next((x for x in order if x in meta), None))
    for k_ in keys:
        if any(k_ in order for order in TOP.values()) and k_ not in full: continue
        if k_.startswith('dw') and not k_.endswith('u') and k_ + 'u' in meta: continue
        e = meta[k_]
        if e.get('x') is None: continue
        im = Image.open(os.path.join(d, k_ + '.webp')).convert('RGBA').resize((max(1, e['w'] // k), max(1, e['h'] // k)))
        a = np.asarray(im)[..., 3] > 40
        y0, x0 = e['y'] // k, e['x'] // k
        sy, sx = max(0, -y0), max(0, -x0); y0, x0 = max(0, y0), max(0, x0)   # buildings may reach past the picture's edge
        a = a[sy:, sx:]; h, w = a.shape; h = min(h, m.shape[0] - y0); w = min(w, m.shape[1] - x0)
        if h > 0 and w > 0: m[y0:y0 + h, x0:x0 + w] |= a[:h, :w]
    return m, k


def place(fac, preview=None):
    d = f'assets/town/{fac}'; meta = json.load(open(f'{d}/meta.json'))
    W, H = meta['base']['w'], meta['base']['h']
    widths = [e['w'] for k_, e in meta.items() if isinstance(e, dict) and e.get('x') is not None and k_ not in ('forge', 'grail')]
    avg = float(np.median(widths))
    mask, k = town_mask(d, meta, W, H)
    # the ground: below the highest building foot, above the bottom edge
    feet = [e['gy'] for k_, e in meta.items() if isinstance(e, dict) and e.get('gy') is not None and k_ not in ('forge', 'grail')]
    gmin, gmax = min(feet) + 40, H - 18
    out = {}
    for key in ('grail', 'forge'):
        a = np.asarray(Image.open(f'assets/source/features/{fac}_{key}.jpg').convert('RGB'))[4:-4, 4:-4]
        im = Image.fromarray(clean_cut(a), 'RGBA'); im = im.crop(im.getbbox())
        w = round(avg * SIZE[key]); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
        al = np.asarray(im.resize((max(1, w // k), max(1, h // k))))[..., 3] > 40
        if (fac, key) in SPOTS: cx, gy = SPOTS[(fac, key)]
        else:
            best = None
            for gy in range(int(gmin), int(gmax), 12):
                for cx in range(w // 2 + 10, W - w // 2 - 10, 16):
                    x0, y0 = (cx - w // 2) // k, (gy - h) // k
                    if y0 < 0: continue
                    sub = mask[y0:y0 + al.shape[0], x0:x0 + al.shape[1]]
                    if sub.shape != al.shape: continue
                    ov = (sub & al).sum() / al.sum()
                    sc = ov + 0.02 * abs(cx - W / 2) / W   # prefer the middle a little when two spots are equally open
                    if best is None or sc < best[0]: best = (sc, cx, gy, ov)
            _, cx, gy, ov = best; print(fac, key, 'spot', cx, gy, f'overlap {ov:.0%}')
        x, y = cx - w // 2, gy - h
        im.save(f'{d}/{key}.webp', quality=90)
        meta[key] = {'w': w, 'h': h, 'ow': w, 'oh': h, 'area': int((np.asarray(im)[..., 3] > 40).sum()), 'x': int(x), 'y': int(y), 'gy': int(gy)}
        meta[key].pop('r', None)
        # the new picture now occupies its ground for the next search
        x0, y0 = x // k, y // k; hh = min(al.shape[0], mask.shape[0] - y0); ww = min(al.shape[1], mask.shape[1] - x0)
        mask[y0:y0 + hh, x0:x0 + ww] |= al[:hh, :ww]
        out[key] = (cx, gy)
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for f in args or FACS: place(f)
