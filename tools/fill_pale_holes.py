"""Fill holes that were cut out of pale parts of a sprite (white banners, bone, fur, highlights mistaken for background).
A hole counts when it is enclosed by the figure (after closing gaps up to 3 px) and its rim is mostly pale; it is painted
from the surrounding colour and made opaque. A commander map strip's tint mask (<name>_mask) is filled the same way, so
a repaired banner still takes the player's colour. Writes the PNG and a WebP at the manifest size; run
tools/pack_anims.py, tools/pack_misc.py and tools/map_stills.py afterwards.
Run: python3 tools/fill_pale_holes.py cmd_seraphine_map unit_hybrid ...   (--dry only reports)"""
import json, os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
M = json.load(open('assets/sprites.json'))
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))


def pale_holes(f):
    al = f[..., 3]; solid = al > 128
    closed = cv2.morphologyEx(solid.astype(np.uint8), cv2.MORPH_CLOSE, K) > 0
    hole = nd.binary_fill_holes(closed) & ~solid
    rgb = f[..., :3].astype(int); pale = (rgb.mean(2) > 150) & (rgb.max(2) - rgb.min(2) < 45)
    lab, n = nd.label(hole); out = np.zeros_like(solid)
    for j, sl in enumerate(nd.find_objects(lab)):
        y0, x0 = max(0, sl[0].start - 4), max(0, sl[1].start - 4); y1, x1 = sl[0].stop + 4, sl[1].stop + 4
        hm = lab[y0:y1, x0:x1] == j + 1
        if hm.sum() < 12: continue
        rim = (cv2.dilate(hm.astype(np.uint8), K) > 0) & ~hm & solid[y0:y1, x0:x1]
        if rim.sum() >= 8 and pale[y0:y1, x0:x1][rim].mean() > 0.45: out[y0:y1, x0:x1] |= hm
    return out


def fill(f, hole):
    if not hole.any(): return f
    al = f[..., 3]
    paint = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(f[..., :3], cv2.COLOR_RGBA2BGR if f.shape[2] == 4 else cv2.COLOR_RGB2BGR), hole.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
    o = f.copy(); w = (al[hole] / 255.0)[:, None]
    o[..., :3][hole] = (f[..., :3][hole] * w + paint[hole] * (1 - w)).astype(np.uint8); o[..., 3][hole] = 255
    return o


def save(name, arr):
    im = Image.fromarray(arr); im.save(f'assets/sprites/{name}.png')
    m = M[name]
    if m.get('ext') == 'webp' or m.get('atlas'):
        w, h = m.get('w', im.width), m.get('h', im.height)
        (im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)).save(f'assets/sprites/{name}.webp', quality=88, method=4)


dry = '--dry' in sys.argv
for name in [a for a in sys.argv[1:] if not a.startswith('--')]:
    s = np.array(Image.open(f'assets/sprites/{name}.png').convert('RGBA')); n = M[name].get('n', 1) or 1; fw = s.shape[1] // n
    mk_name = name + '_mask'; mk = np.array(Image.open(f'assets/sprites/{mk_name}.png').convert('RGBA')) if os.path.exists(f'assets/sprites/{mk_name}.png') else None
    total = 0
    for i in range(n):
        sl = np.s_[:, i * fw:(i + 1) * fw]; f = s[sl]
        hole = pale_holes(f); total += int(hole.sum())
        if dry or not hole.any(): continue
        s[sl] = fill(f, hole)
        if mk is not None and mk.shape[:2] == s.shape[:2]:
            ma = mk[sl][..., 3]; grown = ma.copy()
            for _ in range(12):   # spread the mask's alpha into the hole from its edges
                g = cv2.dilate(grown, K); grown = np.where(hole & (grown < g), g, grown)
            mf = mk[sl].copy(); mf[..., 3] = np.where(hole, np.maximum(ma, grown), ma); mk[sl] = mf
    print(f'{name}: {total} px in pale holes' + ('' if dry else ' filled'))
    if not dry and total:
        save(name, s)
        if mk is not None: Image.fromarray(mk).save(f'assets/sprites/{mk_name}.png')
