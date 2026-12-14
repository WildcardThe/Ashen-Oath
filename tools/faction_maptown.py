"""Adventure-map towns of the Scrapjaw Horde and the Deathless Dynasty: cut from flat grey, plus a mask of
the painted blank white banners (tinted in the owner's colour by the game) and a glow layer (fires,
green lights) that the map pulses. Writes assets/sprites/town_<faction>{,_mask,_glow}.png.
Run: python3 tools/faction_maptown.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hollow_cut import cut
from rust_town import glow_layer
from commanders import banner_mask
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'sprites'); MAN = os.path.join(ROOT, 'assets', 'sprites.json')
WIDTH = {'rustbound': 440, 'scrapjaw': 440, 'deathless': 430, 'concord': 440, 'hollow': 440, 'palefang': 440, 'thorn': 430, 'silver': 440, 'brood': 440, 'grave': 440}
NO_BANNER = {'concord'}   # painted banners only (no blank white one): the game adds its own flag
SRCDIR = {'concord': 'concord_snow', 'hollow': 'hollow_forge', 'rustbound': 'rust_town'}

def hanging_banners(f):
    """plain white banners hanging anywhere on the town: bright, colourless, smooth patches clearly taller than wide
    (snow, marble and smoke are wide or textured)"""
    from scipy import ndimage
    a = f[..., :3].astype(np.float32); al = f[..., 3] / 255; lum = a.mean(2); sat = a.max(2) - a.min(2)
    mu = ndimage.uniform_filter(lum, 5); sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 5) - mu ** 2, 0))
    cand = (lum > 138) & (sat < 34) & (al > 0.5)
    lab, n = ndimage.label(ndimage.binary_closing(cand, iterations=1)); keep = np.zeros(al.shape, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = lab[sl] == i; h, w = m.shape; area = m.sum()
        if area > 30 and h > 1.2 * w and area > 0.42 * h * w and sd[sl][m].mean() < 32: keep[sl] |= m
    soft = ndimage.gaussian_filter(keep.astype(np.float32), 0.7) * al
    return np.clip(soft * np.clip((lum - 90) / 140, 0, 1) * 255, 0, 255).astype(np.uint8)


man = json.load(open(MAN))
# map_town.jpg -> town_<faction>; map_town_1/2/3.jpg (fort, citadel, castle) -> town_<faction>_<n> when delivered
for fac, W in WIDTH.items():
    for sfx in ('', '_1', '_2', '_3'):
        src = os.path.join(ROOT, 'assets', 'source', SRCDIR.get(fac, fac), f'map_town{sfx}.jpg'); name = f'town_{fac}{sfx}'
        if not os.path.exists(src): continue
        rgba, _ = cut(np.asarray(Image.open(src).convert('RGB')), island=False)
        ys, xs = np.nonzero(rgba[..., 3] > 20)
        crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = W / crop.shape[1]; size = (W, round(crop.shape[0] * k))
        im = Image.fromarray(crop, 'RGBA').resize(size, Image.LANCZOS)
        im.save(os.path.join(OUT, f'{name}.png'), optimize=True)
        man[f'{name}'] = {'kind': 'decor', 'w': size[0], 'h': size[1]}
        mk = Image.fromarray((hanging_banners if sfx else banner_mask)(np.asarray(im)), 'L')
        if os.path.exists(os.path.join(OUT, f'{name}_mask.png')) and fac in NO_BANNER and not sfx: os.remove(os.path.join(OUT, f'{name}_mask.png')); man.pop(f'{name}_mask', None)
        if (sfx or fac not in NO_BANNER) and (np.asarray(mk) > 128).sum() > 30:
            Image.merge('RGBA', (Image.new('L', size, 255),) * 3 + (mk,)).save(os.path.join(OUT, f'{name}_mask.png'), optimize=True)
            man[f'{name}_mask'] = {'kind': 'mask', 'w': size[0], 'h': size[1]}
        gl, nhot = glow_layer(crop)
        if nhot > 40:
            Image.fromarray(gl, 'RGBA').resize(size, Image.LANCZOS).save(os.path.join(OUT, f'{name}_glow.png'), optimize=True)
            man[f'{name}_glow'] = {'kind': 'decor', 'w': size[0], 'h': size[1]}
        print(name, size, 'mask' if f'{name}_mask' in man else '', 'glow' if nhot > 40 else '')
json.dump(man, open(MAN, 'w'), indent=1)
