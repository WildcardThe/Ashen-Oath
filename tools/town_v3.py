"""Town screens from the redesign (town_redesign_prompts.txt): an empty landscape + 28 building pictures per faction.
Sources: assets/source/town_v3/<faction>/  design.jpg (the town with all 13 buildings), empty.jpg (the same land with
none), <code>.jpg (one building on flat grey). mapping.json says which delivered picture is which code.
1. locate: every plot's top-level building is found in the design picture (template match in a window around the
   plan's spot), which gives its centre, ground line and width -> <faction>/spots.json (hand corrections go there too:
   a spot with "fixed": true is never searched again).
2. build: every level of a plot is cut off its grey, scaled like the top level (the levels were made as edits of it,
   so their pictures share one scale) and stood on the same ground point; writes assets/town/<faction>/.
Run: python3 tools/town_v3.py <faction> [--preview out.png]   then tools/pack_town.py <faction>"""
import json, os, sys, glob
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_cut import clean_cut
from rust_town import feather_ground, ground_row, glow_layer, shadow_into
from faction_town import grade

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'source', 'town_v3')
BW, BH = 1920, 1072
DW, DH = 1376, 768
# plot: (centre x, ground y) as shares of the picture, width share of the top level, the codes on it (top level first)
PLOTS = {
    'guild': (0.15, 0.40, 0.11, ['mg5', 'mg4', 'mg3', 'mg2', 'mg1']),
    'fort': (0.50, 0.40, 0.33, ['castle', 'citadel', 'fort']),
    'grail': (0.85, 0.40, 0.15, ['grail']),
    'hall': (0.12, 0.64, 0.20, ['hall3', 'hall2', 'hall1']),
    'dw5': (0.31, 0.64, 0.16, ['dw5u', 'dw5']),
    'dw4': (0.50, 0.64, 0.17, ['dw4u', 'dw4']),
    'forge': (0.69, 0.64, 0.15, ['forge']),
    'tavern': (0.88, 0.64, 0.15, ['tavern']),
    'dw1': (0.12, 0.90, 0.18, ['dw1u', 'dw1']),
    'dw2': (0.31, 0.90, 0.17, ['dw2u', 'dw2']),
    'market': (0.50, 0.90, 0.18, ['market']),
    'dw3': (0.69, 0.90, 0.17, ['dw3u', 'dw3']),
    'depot': (0.88, 0.90, 0.17, ['depot']),
}
# plots read off each empty landscape (1376 x 768): plot -> (centre x, ground y, ground-patch width of the top level)
SPOTS = {
    'concord': {'guild': (330, 300, 175), 'fort': (720, 300, 440), 'grail': (1100, 300, 190), 'hall': (210, 480, 240), 'dw5': (500, 475, 190),
                'dw4': (740, 480, 220), 'forge': (960, 480, 200), 'tavern': (1190, 485, 220), 'dw1': (180, 680, 225), 'dw2': (440, 680, 215),
                'market': (680, 690, 220), 'dw3': (980, 685, 225), 'depot': (1230, 685, 230)},
    'hollow': {'guild': (230, 300, 150), 'fort': (720, 300, 430), 'grail': (1180, 310, 190), 'hall': (175, 470, 240), 'dw5': (430, 450, 200),
               'dw4': (700, 440, 220), 'forge': (950, 450, 200), 'tavern': (1215, 470, 220), 'dw1': (170, 690, 250), 'dw2': (430, 690, 240),
               'market': (700, 690, 250), 'dw3': (960, 690, 240), 'depot': (1230, 690, 240)},
    'deathless': {'guild': (310, 275, 140), 'fort': (690, 275, 420), 'grail': (1130, 285, 210), 'hall': (190, 430, 240), 'dw5': (450, 435, 190),
                  'dw4': (700, 435, 220), 'forge': (950, 425, 200), 'tavern': (1200, 450, 220), 'dw1': (180, 605, 250), 'dw2': (490, 615, 240),
                  'market': (740, 625, 240), 'dw3': (1000, 635, 230), 'depot': (1240, 640, 240)},
    'rustbound': {'guild': (350, 280, 150), 'fort': (695, 280, 350), 'grail': (1115, 275, 290), 'hall': (205, 460, 240), 'dw5': (460, 462, 190),
                  'dw4': (695, 464, 190), 'forge': (942, 460, 225), 'tavern': (1210, 460, 225), 'dw1': (150, 652, 225), 'dw2': (420, 652, 225),
                  'market': (690, 652, 225), 'dw3': (960, 652, 225), 'depot': (1228, 652, 225)},
    'scrapjaw': {'guild': (250, 330, 150), 'fort': (690, 320, 420), 'grail': (1130, 330, 200), 'hall': (200, 500, 230), 'dw5': (450, 500, 190),
                 'dw4': (700, 510, 220), 'forge': (950, 500, 210), 'tavern': (1200, 500, 220), 'dw1': (170, 680, 240), 'dw2': (430, 690, 240),
                 'market': (690, 690, 240), 'dw3': (950, 690, 250), 'depot': (1200, 680, 240)},
    'thorn': {'guild': (430, 300, 130), 'fort': (750, 305, 380), 'grail': (1120, 325, 170), 'hall': (240, 455, 220), 'dw5': (470, 450, 190),
              'dw4': (720, 485, 200), 'forge': (950, 475, 180), 'tavern': (1180, 485, 200), 'dw1': (230, 595, 220), 'dw2': (450, 625, 220),
              'market': (690, 625, 220), 'dw3': (920, 625, 190), 'depot': (1150, 615, 200)},
    'silver': {'guild': (320, 310, 140), 'fort': (720, 320, 420), 'grail': (1120, 320, 200), 'hall': (160, 470, 220), 'dw5': (465, 480, 190),
               'dw4': (720, 480, 190), 'forge': (950, 470, 180), 'tavern': (1240, 500, 200), 'dw1': (170, 685, 220), 'dw2': (480, 690, 190),
               'market': (690, 690, 200), 'dw3': (980, 690, 170), 'depot': (1240, 690, 220)},
    'palefang': {'guild': (370, 285, 140), 'fort': (720, 275, 420), 'grail': (1090, 290, 230), 'hall': (230, 445, 220), 'dw5': (480, 445, 230),
                 'dw4': (625, 525, 190), 'forge': (950, 455, 200), 'tavern': (1190, 475, 190), 'dw1': (190, 625, 210), 'dw2': (430, 615, 200),
                 'market': (720, 665, 220), 'dw3': (960, 655, 200), 'depot': (1080, 560, 170)},
    'grave': {'guild': (130, 355, 150), 'fort': (805, 305, 420), 'grail': (1210, 345, 260), 'hall': (290, 525, 240), 'dw5': (500, 470, 170),
              'dw4': (720, 500, 220), 'forge': (975, 490, 200), 'tavern': (1220, 520, 240), 'dw1': (160, 710, 270), 'dw2': (450, 660, 220),
              'market': (735, 720, 290), 'dw3': (1040, 680, 230), 'depot': (1270, 715, 180)},
}
LOOK = {'haze': (128, 128, 128), 'warm': (1.0, 1.0, 1.0)}
# the user's corrections (marked screenshots): plot size factors and moves
_B = 1.15
SIZE = {
    'concord': {'grail': _B, 'hall': _B, 'dw1': _B, 'guild': 1.2},
    'hollow': {'guild': _B, 'grail': _B, 'dw5': _B, 'forge': _B, 'dw1': _B, 'depot': _B},
    'deathless': {'guild': _B, 'hall': _B, 'dw5': _B, 'grail': _B},
    'scrapjaw': {'guild': _B, 'grail': _B, 'hall': _B, 'dw5': _B, 'forge': _B, 'dw1': _B},
    'grave': {**{p: 1.1 for p in ('hall', 'dw5', 'dw4', 'forge', 'tavern', 'dw1', 'dw3', 'depot')}, 'guild': 1.1 * 0.95, 'grail': 1.1 * 0.95},
    'silver': {p: _B for p in ('guild', 'grail', 'hall', 'dw5', 'dw4', 'forge', 'tavern', 'dw1', 'dw2', 'market', 'dw3', 'depot')},
}
# moves measured on the user's screenshots: (screen width, {plot: (right, down) in screen pixels})
_MOVES = {
    'hollow': (1302, {'guild': (28 + 17 + 28, 6), 'dw1': (31, 16), 'dw2': (-18 - 17, -24 - 20 - 27), 'market': (-15 + 14, 26 - 5), 'depot': (-24, -17)}),
    'deathless': (1313, {'hall': (-12, -16), 'dw5': (15, -15), 'market': (0, -30)}),
    'thorn': (1289, {'guild': (30, -17), 'fort': (35, 0), 'hall': (43, -14)}),
    'palefang': (1295, {'grail': (-27, 22)}),
    'silver': (1309, {p: (12, -17) for p in ('fort', 'hall', 'dw5', 'dw4', 'forge', 'dw1', 'dw2', 'market', 'dw3')}),
}
MIRROR = {'hollow': {'hall', 'dw5'}, 'grave': {'hall', 'dw5', 'dw1', 'dw3'}}   # plots whose pictures are flipped left to right
MOVE = {f: {p: (x * DW / w, y * DW / w) for p, (x, y) in m.items()} for f, (w, m) in _MOVES.items()}


PALE = {'grave'}   # bone-white buildings: lit walls look like pale glow to the cutter


def fade_borders(rgba, frac=0.1):
    # smoke, banners or spires that run off the source picture would end in a hard straight line:
    # fade whatever runs off the top border out softly instead (sides are left alone: ground patches reach them)
    rgba = rgba.copy(); h, w = rgba.shape[:2]; al = rgba[..., 3].astype(np.float32)
    n = max(8, int(h * frac))
    if (al[:3] > 40).sum(1).max() >= 30:
        al[:n] *= np.linspace(0, 1, n)[:, None] ** 0.8
    rgba[..., 3] = al.clip(0, 255).astype(np.uint8)
    return rgba


def cut(fac, code):
    a = np.asarray(Image.open(f'{SRC}/{fac}/{code}.jpg').convert('RGB'))[4:-4, 4:-4]
    rgba = clean_cut(a, glows=fac not in PALE, pocket_min=600 if fac in PALE else 30)
    rgba = fade_borders(rgba)
    ys, xs = np.nonzero(rgba[..., 3] > 10)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def locate(fac, cuts):
    des = cv2.cvtColor(np.asarray(Image.open(f'{SRC}/{fac}/design.jpg').convert('RGB').resize((DW, DH))), cv2.COLOR_RGB2BGR)
    K = 0.5; D = cv2.resize(des, None, fx=K, fy=K, interpolation=cv2.INTER_AREA)
    path = f'{SRC}/{fac}/spots.json'
    spots = json.load(open(path)) if os.path.exists(path) else {}
    for plot, (fx, fy, fw, codes) in PLOTS.items():
        if spots.get(plot, {}).get('fixed'): continue
        c = cuts[codes[0]]; bgr = cv2.cvtColor(c[..., :3], cv2.COLOR_RGB2BGR); al = (c[..., 3] > 100).astype(np.uint8)
        best = None
        for w in np.linspace(fw * 0.55, fw * 1.6, 22) * DW * K:
            w = int(w); h = int(round(c.shape[0] * w / c.shape[1]))
            if h >= D.shape[0] - 2 or w < 12: continue
            t = cv2.resize(bgr, (w, h), interpolation=cv2.INTER_AREA); m = cv2.resize(al, (w, h), interpolation=cv2.INTER_NEAREST)
            # window: the picture's bottom (ground) within reach of the plot's spot
            x0 = max(0, int((fx - 0.17) * DW * K - w / 2)); x1 = min(D.shape[1], int((fx + 0.17) * DW * K + w / 2))
            yb0 = int((fy - 0.16) * DH * K); yb1 = int((fy + 0.14) * DH * K)
            y0 = max(0, yb0 - h); y1 = min(D.shape[0], yb1)
            if x1 - x0 <= w or y1 - y0 <= h: continue
            r = cv2.matchTemplate(D[y0:y1, x0:x1], t, cv2.TM_CCOEFF_NORMED, mask=m)
            r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if best is None or mx > best[0]: best = (mx, (x0 + loc[0]) / K, (y0 + loc[1]) / K, w / K, h / K)
        sc, x, y, w, h = best
        r, gx0, gx1 = ground_row(c); s = w / c.shape[1]
        spots[plot] = {'cx': round(x + (gx0 + gx1) / 2 * s, 1), 'gy': round(y + r * s, 1), 'w': round(w, 1), 'score': round(sc, 3)}
        print(fac, plot, spots[plot], flush=True)
    json.dump(spots, open(path, 'w'), indent=1)
    return spots


def build(fac, preview=None, relocate=False):
    m = json.load(open(f'{SRC}/mapping.json'))[fac]
    codes = [c for p in PLOTS.values() for c in p[3]]
    cuts = {c: cut(fac, c) for c in codes}
    mv = MOVE.get(fac, {})
    spots = {p: {'cx': v[0] + mv.get(p, (0, 0))[0], 'gy': v[1] + mv.get(p, (0, 0))[1], 'w': v[2]} for p, v in SPOTS[fac].items()}
    OUT = os.path.join(ROOT, 'assets', 'town', fac)
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, '*')): os.remove(f)
    base = Image.open(f'{SRC}/{fac}/empty.jpg').convert('RGB').resize((BW, BH), Image.LANCZOS)
    base.save(os.path.join(OUT, 'base.webp'), quality=92)
    meta = {'base': {'w': BW, 'h': BH}}; placed = {}
    K = BW / DW; sz = SIZE.get(fac, {})
    for plot, (fx, fy, fw, pcodes) in PLOTS.items():
        S = spots[plot]; top = feather_ground(cuts[pcodes[0]]); _, t0, t1 = ground_row(top)
        k = S['w'] / (t1 - t0) * K * sz.get(plot, 1)       # one scale for every level of the plot
        depth = float(np.clip((0.9 - S['gy'] / DH) / 0.5, 0, 1))
        for code in pcodes:
            c = cuts[code]
            if plot in MIRROR.get(fac, ()): c = np.ascontiguousarray(c[:, ::-1])
            c = feather_ground(c)
            r, gx0, gx1 = ground_row(c)
            # every picture stands on a ground patch the size of its plot: the patch sets the scale, lower levels a bit smaller
            kk = S['w'] / (gx1 - gx0) * K * sz.get(plot, 1) * sz.get(code, 1) * (1 if code == pcodes[0] else 0.94)
            X = round(S['cx'] * K + S.get('dx', 0) * K - (gx0 + gx1) / 2 * kk); Y = round(S['gy'] * K - S.get('dy', 0) * K - r * kk)
            glow, nhot = glow_layer(c)
            im = Image.fromarray(grade(c, depth * 0.5, LOOK['haze'], LOOK['warm']), 'RGBA')
            size = (max(1, round(c.shape[1] * kk)), max(1, round(c.shape[0] * kk)))
            im = shadow_into(im.resize(size, Image.LANCZOS), r * kk)
            im.save(os.path.join(OUT, code + '.webp'), quality=90)
            e = {'w': im.width, 'h': im.height, 'ow': im.width, 'oh': im.height, 'area': int((np.asarray(im)[..., 3] > 128).sum()),
                 'x': X, 'y': Y, 'gy': round(S['gy'] * K)}
            if nhot > 40:
                Image.fromarray(glow, 'RGBA').resize(size, Image.LANCZOS).save(os.path.join(OUT, code + '_glow.webp'), quality=88); e['glow'] = 1
            meta[code] = e; placed[code] = (im, X, Y)
    json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), indent=1)
    if preview:
        for sel, suffix in ((['fort', 'hall1', 'tavern', 'dw1'], '_start'),
                            (['castle', 'hall3', 'mg5', 'tavern', 'market', 'depot', 'forge', 'grail', 'dw1u', 'dw2u', 'dw3u', 'dw4u', 'dw5u'], '_full'),
                            (['citadel', 'hall2', 'mg3', 'tavern', 'market', 'depot', 'forge', 'dw1', 'dw2', 'dw3', 'dw4', 'dw5'], '_mid')):
            c = base.convert('RGBA')
            for code in sorted(sel, key=lambda k: meta[k]['gy']):
                im, X, Y = placed[code]; c.paste(im, (X, Y), im)
            c.convert('RGB').save(preview.replace('.jpg', suffix + '.jpg'), quality=85)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    pv = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    if pv in a: a.remove(pv)
    for f in a: build(f, pv.replace('.jpg', f'_{f}.jpg') if pv and len(a) > 1 else pv, '--relocate' in sys.argv)
