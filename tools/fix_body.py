"""Attack/shoot strips take their figure height ('body') from the movement strip so a crouching pose is not blown up.
That only holds when both sheets drew the figure at the same scale. Where the copied value is more than 25 % above the strip's
own measured height, the strip's own height is used instead (fixes creatures that shrink or grow
when they attack). Run after faction_units.py / finish_sprites.py: python3 tools/fix_body.py"""
import json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
M = json.load(open('assets/sprites.json')); cache = {}


def first_frame_alpha(n):
    m = M[n]
    if m.get('atlas'):
        a = cache.setdefault(m['atlas'], Image.open(f"assets/sprites/{m['atlas']}.{m['aext']}"))
        s = a.crop((m['x'], m['y'], m['x'] + m['fw'], m['y'] + m['fh']))
    else:
        s = Image.open(f"assets/sprites/{n}.{m.get('ext', 'png')}").crop((0, 0, m['fw'], m['fh']))
    return np.asarray(s.convert('RGBA'))[..., 3] > 20


def own_body(n):
    """median figure height over the first few frames, as a share of the frame height"""
    m = M[n]; hs = []
    a = first_frame_alpha(n); ys = np.nonzero(a.any(1))[0]
    if len(ys): hs.append(ys.max() + 1 - ys.min())
    return float(np.median(hs)) / m['fh'] if hs else None


fixed = []
# monsters whose first attack frame is a low crouch: their measured height is not their size
SKIP = {'anim_drake_attack', 'anim_basilisk_attack', 'anim_basilisk_e_attack', 'anim_kite_e_attack', 'anim_kite_attack'}
for k, m in M.items():
    if not k.startswith('anim_') or not k.endswith(('_attack', '_shoot')) or 'body' not in m: continue
    mv = k.rsplit('_', 1)[0] + '_move'
    if mv not in M or k in SKIP: continue
    own = own_body(k)
    if own and m['body'] / own > 1.25:   # copied height too big: the attack would be drawn too small
        fixed.append((k, m['body'], round(own, 4))); m['body'] = round(own, 4)
json.dump(M, open('assets/sprites.json', 'w'), indent=1)
for f in fixed: print(*f)
print(len(fixed), 'strips corrected')
