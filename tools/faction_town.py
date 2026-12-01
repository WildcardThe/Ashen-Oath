"""Scrapjaw Horde and Deathless Dynasty towns: the empty landscape + 24 buildings on flat grey.
Each building is cut out (tools/hollow_cut.py), its ground patch feathered into the landscape, sized and
placed on a plot, graded into the scene's light, given a contact shadow, and a glow layer is extracted
from everything that should shine (fires, toxic and necrotic green, lamps).
Writes assets/town/<faction>/. Run: python3 tools/faction_town.py scrapjaw|deathless [--preview out.png]"""
import json, os, sys, glob
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hollow_cut import cut
from rust_town import feather_ground, ground_row, glow_layer, shadow_into

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BW, BH = 1920, 1072
SRC_W = 1376

# spot: centre x, ground y (landscape pixels, 1376 wide), ground-patch width, depth (0 front .. 1 back)
# second landscapes: 11 plots in three rows made for our buildings (town_landscape_prompts.txt)
PLOTS2 = {
    # user's corrections: everything except the trade exchange 12.5% bigger, the fort also moved right
    # new painted landscape (assets/source/concord_test/empty.jpg): plots read off it, buildings raised to cover the plateaus
    'concord': {'guild': (345, 268, 215, 1.0), 'fort': (712, 278, 440, 1.0), 'dw5': (1110, 276, 255, 1.0),
                'hall': (225, 478, 240, 0.6), 'tavern': (540, 472, 250, 0.6), 'dw3': (885, 462, 235, 0.6), 'dw4': (1195, 488, 270, 0.6),
                'dw2': (162, 648, 225, 0.1), 'market': (520, 676, 275, 0.1), 'depot': (880, 688, 285, 0.1), 'dw1': (1220, 655, 225, 0.1)},
    # user's corrections: everything 12.5% bigger, the fort also moved up
    # new volcanic terrace landscape (assets/source/hollow_forge2): plots read off it; round plots take the round buildings
    'hollow': {'guild': (330, 298, 175, 1.0), 'fort': (700, 298, 490, 1.0), 'dw5': (1130, 312, 225, 1.0),
               'hall': (215, 512, 305, 0.6), 'tavern': (565, 488, 240, 0.6), 'dw3': (870, 498, 195, 0.6), 'dw4': (1190, 502, 350, 0.6),
               'dw2': (152, 708, 300, 0.1), 'market': (515, 712, 340, 0.1), 'dw1': (880, 692, 290, 0.1), 'depot': (1205, 712, 320, 0.1)},
}
_STD = {'guild': (215, 292, 205, 1.0), 'fort': (660, 290, 455, 1.0), 'dw5': (1122, 298, 240, 1.0),
        'hall': (182, 455, 325, 0.6), 'tavern': (505, 438, 250, 0.6), 'dw3': (813, 448, 276, 0.6), 'dw4': (1155, 470, 338, 0.6),
        'dw2': (168, 665, 325, 0.1), 'market': (497, 688, 300, 0.1), 'depot': (843, 667, 320, 0.1), 'dw1': (1190, 675, 338, 0.1)}
for _f in ('rustbound', 'scrapjaw', 'deathless'): PLOTS2[_f] = {k: (x, y - 14, w, d) for k, (x, y, w, d) in _STD.items()}   # user: everything a bit up
PLOTS2['rustbound']['fort'] = (660, 262, 455, 1.0)          # fort further up
PLOTS2['deathless']['dw2'] = (150, 651, 325, 0.1)           # tier 2 slightly left
PLOTS2['palefang'] = {**PLOTS2['deathless'], 'dw2': (168, 651, 325, 0.1), 'fort': (668, 222, 420, 1.0), 'dw5': (1122, 276, 240, 1.0),
                      'hall': (185, 438, 325, 0.6), 'market': (497, 664, 300, 0.1), 'dw3': (805, 470, 250, 0.55)}   # no dw3 plot: the battery stands in the surf
PLOTS2['brood'] = {'guild': (355, 362, 225, 1.0), 'fort': (710, 366, 490, 1.0), 'dw5': (1132, 360, 250, 1.0),
                   'hall': (215, 530, 370, 0.6), 'tavern': (536, 530, 258, 0.6), 'dw3': (858, 530, 240, 0.6), 'dw4': (1168, 530, 350, 0.6),
                   'dw2': (185, 715, 325, 0.1), 'market': (513, 715, 280, 0.1), 'depot': (878, 715, 258, 0.1), 'dw1': (1200, 715, 310, 0.1)}
PLOTS2['thorn'] = {'guild': (492, 290, 120, 1.0), 'fort': (790, 300, 430, 1.0), 'dw5': (1135, 335, 250, 1.0),
                   'hall': (290, 405, 330, 0.6), 'tavern': (585, 465, 235, 0.6), 'dw3': (862, 508, 170, 0.6), 'dw4': (1095, 515, 330, 0.6),
                   'dw2': (262, 655, 340, 0.1), 'market': (585, 680, 270, 0.1), 'depot': (925, 700, 290, 0.1), 'dw1': (1220, 638, 210, 0.1)}
PLOTS2['silver'] = {'guild': (420, 305, 125, 1.0), 'fort': (735, 350, 500, 1.0), 'dw5': (1140, 340, 260, 1.0),
                    'hall': (265, 500, 330, 0.6), 'tavern': (578, 520, 270, 0.6), 'dw3': (870, 510, 215, 0.6), 'dw4': (1140, 530, 315, 0.6),
                    'dw2': (228, 705, 285, 0.1), 'market': (540, 720, 300, 0.1), 'depot': (915, 725, 300, 0.1), 'dw1': (1170, 720, 290, 0.1)}
PLOTS2_SCALE = {'brood': {'tavern': 1.13, 'market': 1.13, 'fort': 1.13, 'citadel': 1.13, 'castle': 1.13, 'dw5': 1.13, 'dw5u': 1.13, 'dw3': 1.13, 'dw3u': 1.13, 'depot': 1.13}, 'thorn': {'mg1': 1.13, 'mg2': 1.13, 'mg3': 1.13, 'mg4': 1.13, 'mg5': 1.13, 'market': 1.13, 'dw5': 1.13, 'dw5u': 1.13, 'dw3': 1.13, 'dw3u': 1.13, 'depot': 1.13, 'dw1': 1.13, 'dw1u': 1.13, 'dw4': 0.85, 'dw4u': 0.85}, 'silver': {'hall3': 1.13, 'tavern': 1.13, 'dw3u': 1.13, 'mg3': 1.13, 'citadel': 1.13, 'dw2': 1.13, 'dw3': 1.13, 'dw5': 1.13},
                'concord': {'mg1': 1.2, 'mg2': 1.2, 'mg3': 1.2, 'mg4': 1.2, 'mg5': 1.2,
                            'dw2': 1.18, 'dw2u': 1.18, 'market': 1.18, 'depot': 1.18, 'dw1': 1.28, 'dw1u': 1.28, 'hall1': 1.2},
                'hollow': {'mg1': 1.1, 'mg2': 1.1, 'mg3': 1.1, 'mg4': 1.1, 'mg5': 1.1, 'fort': 1.2, 'citadel': 1.2, 'castle': 1.2, 'dw5': 1.4, 'dw5u': 1.4, 'hall1': 1.4, 'hall2': 1.4, 'hall3': 1.4, 'tavern': 1.45, 'dw3': 1.5, 'dw3u': 1.5, 'dw4': 1.18, 'dw4u': 1.18, 'dw2': 1.4, 'dw2u': 1.26, 'market': 1.1, 'dw1': 1.36, 'dw1u': 1.36, 'depot': 1.1},
                'rustbound': {'all': 0.85 * 1.175, 'hall3': 0.8, 'hall2': 0.9, 'dw4u': 0.85, 'dw4': 0.9, 'fort': 1.05, 'citadel': 1.05, 'castle': 1.05, 'dw5': 1.15, 'dw5u': 1.15},
                'scrapjaw': {'all': 0.88 * 1.175, 'mg1': 1.1, 'mg2': 1.1, 'mg3': 1.1, 'mg4': 0.99, 'mg5': 0.99, 'tavern': 1.1},
                'palefang': {'all': 0.85 * 1.175},
                'deathless': {'all': 0.84 * 1.175, 'mg1': 1.1, 'mg2': 1.1, 'mg3': 1.1, 'mg4': 0.99, 'mg5': 0.935, 'hall1': 1.1, 'hall2': 1.1, 'hall3': 1.1, 'dw5': 1.1, 'dw5u': 0.99}}
# per-building lift in landscape (1376) pixels, up is positive
PLOTS2_DY = {'brood': {'mg1': 42, 'mg2': 42, 'mg3': 42, 'mg4': 42, 'mg5': 42, 'hall1': 48, 'hall2': 48, 'hall3': 48, 'tavern': 28, 'dw2': 54, 'dw2u': 54, 'market': 55, 'dw5': 39, 'dw5u': 39, 'dw3': 30, 'dw3u': 30, 'dw4': (-26, 16), 'dw4u': (-26, 16), 'depot': 28, 'dw1': 34, 'dw1u': 34}, 'thorn': {'mg1': (0, 7), 'mg2': (0, 7), 'mg3': (0, 7), 'mg4': (0, 7), 'mg5': (0, 12), 'fort': 37, 'citadel': 37, 'castle': 37, 'hall1': (-22, 59), 'hall2': 81, 'hall3': 81, 'tavern': 47, 'dw2': 61, 'dw2u': 61, 'market': 57, 'dw5': 46, 'dw5u': 46, 'dw3': 38, 'dw3u': 38, 'dw4': (-43, 21), 'dw4u': (-27, 30), 'depot': (-4, 71), 'dw1': (0, 35), 'dw1u': (0, 33)}, 'silver': {'mg5': (-23, 0), 'hall3': 26, 'tavern': (-36, 74), 'dw2u': (-18, 21), 'dw5u': (21, 18), 'dw4u': 33, 'depot': 45, 'dw1u': (18, 26), 'hall2': (-21, 34), 'dw2': (-25, 35), 'dw3': 38, 'dw4': 38, 'dw1': 51},
             'hollow': {'mg1': 20, 'mg2': 20, 'mg3': 20, 'mg4': 20, 'hall2': 20, 'hall3': 20, 'dw3u': 20, 'dw5u': 20, 'dw5': 45,
                        'dw4u': 20, 'dw4': 45, 'dw1': 20, 'depot': 62}}
from rust_town import KEYS as RUST_KEYS
TOWNS = {
    'rustbound': {'src': 'rust_town', 'haze': (150, 150, 112), 'warm': (1.0, 0.98, 0.9), 'checker': True,
                  'names': {f'b_{k}': v[0] for k, v in RUST_KEYS.items()}, 'spots': {}},
    'concord': {
        'src': 'concord_snow', 'haze': (150, 165, 180), 'warm': (0.97, 1.0, 1.03), 'scale': {},
        'fallback': {'b_dw4u': 'b_dw4'},   # no upgraded hangar was delivered: the base one, a little bigger
        'spots': {
            'fort': (530, 300, 330, 1.0), 'guild': (195, 418, 120, 0.8), 'dw5': (1160, 430, 220, 0.75),
            'hall': (300, 480, 260, 0.6), 'depot': (620, 455, 180, 0.62), 'dw4': (930, 505, 220, 0.55),
            'dw1': (290, 595, 260, 0.35), 'tavern': (600, 610, 230, 0.3), 'dw3': (1110, 600, 280, 0.35),
            'dw2': (400, 730, 290, 0.05), 'market': (1170, 730, 300, 0.05),
        },
    },
    'thorn': {'src': 'thorn_town', 'mirror': ['dw2', 'dw2u', 'hall1', 'hall2', 'hall3', 'tavern'], 'grey_gaps': True, 'haze': (90, 70, 120), 'warm': (0.97, 0.97, 1.04), 'spots': {}},
    'silver': {'src': 'silver_town', 'flood': True, 'mirror': ['hall2', 'dw3', 'dw4', 'dw2', 'dw5', 'mg5', 'hall3', 'tavern', 'dw2u', 'market', 'dw3u', 'dw5u', 'dw4u', 'depot', 'dw1u'], 'haze': (150, 160, 175), 'warm': (0.98, 1.0, 1.03), 'spots': {}},
    'brood': {'src': 'brood_town', 'mirror': ['depot', 'tavern'], 'grey_gaps': True, 'haze': (150, 110, 70), 'warm': (1.02, 0.99, 0.94), 'spots': {}},
    'hollow': {
        'src': 'hollow_forge2', 'grey_gaps': True, 'unblend': {'mg5': 0.42, 'market': 0.5}, 'haze': (120, 60, 50), 'warm': (1.03, 0.97, 0.92),
        'spots': {
            'fort': (690, 310, 330, 1.0), 'guild': (290, 330, 150, 0.95), 'dw5': (1080, 330, 240, 0.95),
            'hall': (450, 445, 260, 0.7), 'dw4': (960, 445, 230, 0.7), 'depot': (165, 475, 220, 0.6),
            'dw3': (1235, 480, 170, 0.6), 'tavern': (710, 545, 220, 0.5), 'dw1': (300, 625, 280, 0.3),
            'market': (1060, 625, 290, 0.3), 'dw2': (660, 725, 300, 0.05),
        },
    },
    'scrapjaw': {
        'haze': (150, 110, 80), 'warm': (1.0, 0.95, 0.86),
        'spots': {
            'fort': (712, 352, 330, 1.0), 'dw5': (985, 398, 250, 0.9), 'guild': (1195, 430, 150, 0.85),
            'dw4': (560, 392, 190, 0.85), 'hall': (318, 440, 250, 0.75),
            'dw3': (548, 505, 280, 0.55), 'depot': (1150, 512, 250, 0.55),
            'tavern': (215, 612, 280, 0.35), 'dw2': (1010, 676, 320, 0.2),
            'dw1': (735, 748, 270, 0.05), 'market': (318, 738, 290, 0.0),
        },
    },
    'palefang': {'haze': (90, 105, 120), 'warm': (0.95, 0.98, 1.03), 'spots': {}},
    'deathless': {
        'haze': (60, 110, 100), 'warm': (0.92, 1.0, 1.0), 'scale': {'dw4u': 0.8, 'hall3': 0.92},
        'spots': {
            'fort': (680, 322, 300, 1.0), 'dw5': (478, 306, 170, 1.0), 'guild': (1132, 342, 130, 0.95),
            'dw3': (948, 350, 170, 0.95), 'dw4': (455, 405, 290, 0.75), 'hall': (938, 478, 270, 0.6),
            'depot': (150, 430, 230, 0.6), 'tavern': (1235, 560, 230, 0.4), 'market': (200, 585, 280, 0.35),
            'dw2': (905, 742, 390, 0.05), 'dw1': (420, 745, 290, 0.0),
        },
    },
}
# building key: (source file, spot, size factor within the spot)
KEYS = {
    'fort': ('b_fort', 'fort', 0.82), 'citadel': ('b_citadel', 'fort', 0.92), 'castle': ('b_castle', 'fort', 1.0),
    'hall1': ('b_hall1', 'hall', 0.88), 'hall2': ('b_hall2', 'hall', 0.94), 'hall3': ('b_hall3', 'hall', 1.0),
    'mg1': ('b_mg1', 'guild', 0.85), 'mg2': ('b_mg2', 'guild', 0.88), 'mg3': ('b_mg3', 'guild', 0.92),
    'mg4': ('b_mg4', 'guild', 0.96), 'mg5': ('b_mg5', 'guild', 1.0),
    'tavern': ('b_tavern', 'tavern', 1.0), 'market': ('b_market', 'market', 1.0), 'depot': ('b_depot', 'depot', 1.0),
    **{f'dw{i}': (f'b_dw{i}', f'dw{i}', 0.95) for i in range(1, 6)},
    **{f'dw{i}u': (f'b_dw{i}u', f'dw{i}', 1.04) for i in range(1, 6)},
}


def clear_pockets(rgba, src):
    """background enclosed by lightning arcs, crane frames or spires: smooth, unsaturated and the colour of
    the sheet's grey -> transparent"""
    from scipy import ndimage
    a = src.astype(np.float32)
    border = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    bgc = np.median(border, 0)
    lum = a.mean(2); sat = a.max(2) - a.min(2)
    loc = ndimage.uniform_filter(lum, 9); std = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 9) - loc ** 2, 0))
    near = np.sqrt(((a - bgc) ** 2).sum(2)) < 22
    m = (rgba[..., 3] > 0) & near & (sat < 16) & (std < 4.5)
    m = ndimage.binary_opening(m, iterations=3)
    lab, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 400])
        soft = ndimage.gaussian_filter(m.astype(np.float32), 1.2)
        rgba = rgba.copy(); rgba[..., 3] = (rgba[..., 3] * (1 - np.clip(soft * 1.4, 0, 1))).astype(np.uint8)
    return rgba


def fill_holes(rgba, src, bgc=None):
    """transparent specks inside a building (dark windows, doorways, checker misreads) are part of it: fill every
    enclosed hole smaller than 1.5% of the building from the source picture; larger openings stay only if they
    really look like the sheet background (sky seen between spires)"""
    from scipy import ndimage
    solid = rgba[..., 3] > 128
    holes = ndimage.binary_fill_holes(solid) & ~solid
    lab, n = ndimage.label(holes)
    if not n: return rgba
    area = solid.sum(); out = rgba.copy(); a = src.astype(np.float32)
    sizes = ndimage.sum(holes, lab, range(1, n + 1))
    for i, sz in enumerate(sizes, 1):
        m = lab == i
        if sz > area * 0.015:
            if bgc is None: continue
            if np.sqrt(((a[m] - bgc) ** 2).sum(1)).mean() < 22: continue      # genuine background seen through
        out[m, :3] = src[m]; out[m, 3] = 255
    # soften the seam a little
    al = out[..., 3].astype(np.float32); grow = ndimage.binary_dilation(holes, iterations=1) & ~holes
    out[..., 3] = np.where(grow, np.maximum(al, 200), al).astype(np.uint8)
    return out


def grade(rgba, depth, haze, warm):
    a = rgba[..., :3].astype(np.float32)
    lum = a.mean(2, keepdims=True)
    a = lum + (a - lum) * 0.9
    a = a * np.array(warm) * (0.95 - 0.05 * (1 - depth))
    a = a * (1 - 0.18 * depth) + np.array(haze, np.float32) * 0.18 * depth
    out = rgba.copy(); out[..., :3] = np.clip(a, 0, 255).astype(np.uint8)
    return out


def clear_grey_gaps(rgba, srgb, med):
    """flat sheet-grey left enclosed between towers, chimneys, chains and awnings -> transparent"""
    from scipy import ndimage
    c = srgb.astype(np.float32); d = np.sqrt(((c - med) ** 2).sum(2)); sat = c.max(2) - c.min(2)
    sd = ndimage.generic_filter(c.mean(2), np.std, size=5) if False else np.abs(ndimage.gaussian_filter(c.mean(2), 1.5) - c.mean(2))
    g = (d < 16) & (sat < 14) & (sd < 4)
    g = ndimage.binary_opening(g, iterations=2)
    lab, n = ndimage.label(g)
    if n:
        sz = ndimage.sum(g, lab, range(1, n + 1)); g = np.isin(lab, [i + 1 for i, z in enumerate(sz) if z > 150])
    g = ndimage.binary_dilation(g, iterations=1)
    out = rgba.copy(); out[..., 3] = np.where(g, 0, out[..., 3]); return out


def unblend_grey(rgba, srgb, med, frac, lo=8, hi=46):
    """top part of a picture (glowing haze, awnings): pixels painted half over the sheet grey become half transparent,
    their colour recovered as if the grey were not there"""
    a = rgba[..., 3] > 10; ys = np.nonzero(a.any(1))[0]; ycut = int(ys.min() + (ys.max() - ys.min()) * frac)
    c = srgb.astype(np.float32); d = np.sqrt(((c - med) ** 2).sum(2))
    al = np.clip((d - lo) / (hi - lo), 0, 1); al[ycut:] = 1
    out = rgba.astype(np.float32)
    fg = (c - (1 - al[..., None]) * med) / np.maximum(al[..., None], 0.05)
    out[..., :3] = np.where((al < 1)[..., None], np.clip(fg, 0, 255), out[..., :3])
    out[..., 3] = np.minimum(out[..., 3] / 255, al) * 255
    return out.astype(np.uint8)


def flood_cut(srgb):
    """background = flat sheet grey connected to the picture border (marble and steel stay: they are textured)"""
    from scipy import ndimage
    c = srgb.astype(np.float32)
    border = np.concatenate([c[:4].reshape(-1, 3), c[-4:].reshape(-1, 3), c[:, :4].reshape(-1, 3), c[:, -4:].reshape(-1, 3)])
    med = np.median(border, 0); d = np.sqrt(((c - med) ** 2).sum(2)); lum = c.mean(2)
    sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 5) - ndimage.uniform_filter(lum, 5) ** 2, 0))
    flat = (d < 14) & (sd < 3.5)
    lab, _ = ndimage.label(flat); edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, edge[edge > 0])
    bg = ndimage.binary_opening(bg, iterations=1)
    fg = ndimage.binary_fill_holes(~bg)
    lab2, n = ndimage.label(fg)
    if n > 1:
        sz = ndimage.sum(fg, lab2, range(1, n + 1)); fg = np.isin(lab2, [i + 1 for i, z in enumerate(sz) if z > sz.max() * 0.02])
    al = ndimage.gaussian_filter(fg.astype(np.float32), 0.8)
    return np.dstack([srgb, (al * 255).astype(np.uint8)])


def main():
    fac = sys.argv[1]; T = dict(TOWNS[fac])
    SRC = os.path.join(ROOT, 'assets', 'source', T.get('src', fac)); OUT = os.path.join(ROOT, 'assets', 'town', fac)
    LAND = 'landscape.jpg'
    if fac in PLOTS2 and '--v1' not in sys.argv:   # plotted landscape (default now): fixed plots, no mockup layout
        T['spots'] = PLOTS2[fac]; T['scale'] = PLOTS2_SCALE.get(fac, {}); LAND = 'landscape2.jpg'; sys.argv.append('--no-layout')
    if '--out' in sys.argv: OUT = sys.argv[sys.argv.index('--out') + 1]
    K = BW / SRC_W
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, '*')): os.remove(f)
    base = Image.open(os.path.join(SRC, LAND)).convert('RGB').resize((BW, BH), Image.LANCZOS)
    base.save(os.path.join(OUT, 'base.webp'), quality=92)
    meta = {'base': {'w': BW, 'h': BH}}
    placed = {}
    lp = os.path.join(SRC, 'layout.json')
    layout = json.load(open(lp)) if os.path.exists(lp) and '--no-layout' not in sys.argv else None
    ref_geo = {}
    if layout:   # ground point and solid width of each spot's mockup picture, in landscape (1376) pixels
        from town_layout_match import crop_of
        for spot, L in layout.items():
            c = crop_of(SRC, KEYS[L['key']][0])
            if L['flip']: c = c[:, ::-1]
            sol = c[..., 3] > 160; sx = np.nonzero(sol.any(0))[0]; sy = np.nonzero(sol.any(1))[0]
            ref_geo[spot] = {'cx': L['x'] + (sx.min() + sx.max() + 1) / 2 * L['s'], 'by': L['y'] + (sy.max() + 1) * L['s'],
                             'sw': (sx.max() + 1 - sx.min()) * L['s']}
    for key, (src, spot, f) in KEYS.items():
        src = T.get('names', {}).get(src, src)
        if not os.path.exists(os.path.join(SRC, src + '.jpg')): src = T['fallback'][src]
        srgb = np.asarray(Image.open(os.path.join(SRC, src + '.jpg')).convert('RGB'))
        if key in T.get('mirror', ()): srgb = srgb[:, ::-1].copy()
        if T.get('flood'):
            rgba = feather_ground(flood_cut(srgb))
        elif T.get('checker'):
            from checker_cut import cut as ccut
            rgba = feather_ground(fill_holes(ccut(os.path.join(SRC, src + '.jpg')), srgb))
        else:
            rgba, _ = cut(srgb, island=False, solid_dark=True)
            border = np.concatenate([srgb[:4].reshape(-1, 3), srgb[-4:].reshape(-1, 3), srgb[:, :4].reshape(-1, 3), srgb[:, -4:].reshape(-1, 3)])
            rgba = feather_ground(fill_holes(clear_pockets(rgba, srgb), srgb, np.median(border, 0).astype(np.float32)))
            if T.get('grey_gaps'): rgba = clear_grey_gaps(rgba, srgb, np.median(border, 0))
            if key in T.get('unblend', {}): rgba = unblend_grey(rgba, srgb, np.median(border, 0).astype(np.float32), T['unblend'][key])
        r, gx0, gx1 = ground_row(rgba)
        ys, xs = np.nonzero(rgba[..., 3] > 10)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1]
        if layout and spot in layout:
            # placed as in the user's mockup (tools/town_layout_fit.py): the picture seen there sets size and
            # mirroring; every level of the spot stands on the same ground point (bottom centre of its solid part)
            L = layout[spot]
            if L['flip']: crop = crop[:, ::-1].copy()
            sol = crop[..., 3] > 160; sx = np.nonzero(sol.any(0))[0]; sy = np.nonzero(sol.any(1))[0]
            bcx, bby = (sx.min() + sx.max() + 1) / 2, sy.max() + 1
            ref = ref_geo[spot]
            if KEYS[L['key']][1] == spot: k1 = min(L['s'], ref['sw'] * 1.2 / (sx.max() + 1 - sx.min()))   # same scale, never much wider than the mockup's
            else: k1 = ref['sw'] / (sx.max() + 1 - sx.min())               # stand-in picture in the mockup: match its width
            k1 *= T.get('scale', {}).get(key, 1)
            k = k1 * K
            Xc, Yb = ref['cx'] * K, ref['by'] * K
            X = round(Xc - bcx * k); Y = round(Yb - bby * k)
            depth = float(np.clip((640 - ref['by']) / 420, 0, 1)); gyv = 10000 + L['z']   # z order from the mockup
            r = bby
        else:
            cx, gy, w, depth = T['spots'][spot]
            k = w * K * f * T.get('scale', {}).get(key, 1) * T.get('scale', {}).get('all', 1) / (gx1 - gx0)
            X = round(cx * K - ((gx0 + gx1) / 2 - x0) * k); Y = round(gy * K - (r - y0) * k)
            dd = PLOTS2_DY.get(fac, {}).get(key, 0); ddx, ddy = dd if isinstance(dd, tuple) else (0, dd)
            X += round(ddx * K); Y -= round(ddy * K)
            gyv = round(gy * K); r = r - y0
        glow, nhot = glow_layer(crop)
        im = Image.fromarray(grade(crop, depth, T['haze'], T['warm']), 'RGBA')
        size = (max(1, round(crop.shape[1] * k)), max(1, round(crop.shape[0] * k)))
        im = im.resize(size, Image.LANCZOS)
        im = shadow_into(im, r * k)
        im.save(os.path.join(OUT, key + '.webp'), quality=90)
        m = {'w': im.width, 'h': im.height, 'ow': im.width, 'oh': im.height, 'area': int((np.asarray(im)[..., 3] > 128).sum()), 'x': X, 'y': Y, 'gy': gyv}
        if nhot > 40:
            Image.fromarray(glow, 'RGBA').resize(size, Image.LANCZOS).save(os.path.join(OUT, key + '_glow.webp'), quality=88)
            m['glow'] = 1
        meta[key] = m; placed[key] = (im, X, Y)
        print(key, X, Y, im.size, 'glow' if m.get('glow') else '', flush=True)
    json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), indent=1)
    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        for sel, suffix in ((['fort', 'hall1', 'tavern', 'dw1'], '_start'),
                            (['castle', 'hall3', 'mg5', 'tavern', 'market', 'depot', 'dw1u', 'dw2u', 'dw3u', 'dw4u', 'dw5u'], '_full'),
                            (['citadel', 'hall2', 'mg3', 'tavern', 'market', 'depot', 'dw1', 'dw2', 'dw3', 'dw4', 'dw5'], '_mid')):
            c = base.convert('RGBA')
            for key in sorted(sel, key=lambda k: meta[k]['gy']):
                im, X, Y = placed[key]; c.alpha_composite(im, (X, Y)) if X >= 0 and Y >= 0 else c.paste(im, (X, Y), im)
                if meta[key].get('glow'):
                    g = Image.open(os.path.join(OUT, key + '_glow.webp')).convert('RGBA')
                    g.putalpha(g.getchannel('A').point(lambda v: v * 45 // 100))
                    c.paste(g, (X, Y), g)
            c.convert('RGB').save(out.replace('.png', suffix + '.png'))


if __name__ == '__main__':
    main()
