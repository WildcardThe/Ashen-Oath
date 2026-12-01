"""The Undervoid (the dimension beneath the map): ground textures, obstacle pieces (tz_under_*), structures that take
an Undervoid look there (st_<kind>_under, mine_<res>_under), the twin Rift Gates, Undervoid scenery, battle obstacles and
backdrop, the gate flash and the level-switch medallions.
Sources: assets/source/under/*.jpg (named by prompt code). Run: python3 tools/under_art.py, then tools/pack_terrain.py and
tools/finish_sprites.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain_pack import seamless
from sheet_cut import grid_frames
from commanders import strip
from clean_cut import clean_cut

SRC = 'assets/source/under'; OUT = 'assets/sprites'; MAN = 'assets/sprites.json'
man = json.load(open(MAN))


NO_POCKETS = {'gate_under', 'gate_surface', 'under_well'}   # their portals and pools glow pale inside: never cleared
def cut(name, glow=False):
    a = np.asarray(Image.open(f'{SRC}/{name}.jpg').convert('RGB'))[4:-4, 4:-4]
    return Image.fromarray(clean_cut(a, keep_colour_glow=glow, pockets=not glow and name not in NO_POCKETS), 'RGBA')


def save(im, out, width, entry):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(f'{OUT}/{out}.png'); man[out] = {**entry, 'w': im.width, 'h': im.height}
    for k in ('atlas', 'aext', 'x', 'y', 'ext'): man[out].pop(k, None)
    print(out, im.size)


# ---- ground ----
seamless(f'{SRC}/under_ground.jpg', 'ground_under')
seamless(f'{SRC}/under_ground2.jpg', 'ground_under2')
_a = np.asarray(Image.open('assets/terrain/ground_under2.webp').convert('RGB')).astype(np.float32); _m = _a.mean()   # calmer ash streaks
Image.fromarray(np.clip((_a - _m) * 0.6 + _m * 0.85, 0, 255).astype(np.uint8)).save('assets/terrain/ground_under2.webp', quality=92)
seamless(f'{SRC}/under_wall.jpg', 'ground_underwall')

# ---- obstacle pieces: ranges are crystal spires and clusters, woods are crystal thickets, rubble is stone and bone ----
cache = {}
def piece(src):
    if src not in cache: cache[src] = cut(src)
    return cache[src]
TZ = {'mountain': ('under_spire', 2.0), 'mtn1': ('under_obst_crystal', 2.6), 'mtn2': ('under_spire', 2.4), 'mtn3': ('under_monolith', 1.5),
      'mtn4': ('under_obst_crystal', 1.7), 'rocks': ('under_obst_stone', 1.0), 'log': ('under_obst_rib', 1.3),
      'tree': ('under_spire', 1.1), 'trees': ('under_obst_crystal', 1.35)}
for k, (src, tiles) in TZ.items():
    im = piece(src)
    if k in ('mtn2',): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    save(im, f'tz_under_{k}', round(tiles * 150), {'kind': 'decor', 'tiles': tiles})

# ---- structures with an Undervoid look ----
SITE = {'st_watcheye_under': 'under_eye', 'st_voidfont_under': 'under_well', 'st_riftspring_under': 'under_well',
        'st_mawpit_under': 'under_lair', 'st_hive_under': 'under_lair', 'st_crypt_under': 'under_lair',
        'mine_auramite_under': 'under_mine_crystal', 'mine_psycrystal_under': 'under_mine_crystal', 'mine_adamantium_under': 'under_mine_ore',
        'site_gate_surface': 'gate_surface', 'st_undergate_under': 'gate_under', 'chest_under': 'under_cache'}
for out, src in SITE.items():
    save(piece(src), out, 300 if not out.startswith('chest') else 160, {'kind': 'site'})

# ---- large Undervoid scenery (blocking) and battle obstacles ----
for out, src, tiles in (('under_bones', 'under_bones', 3.0), ('under_shard', 'under_shard', 1.7), ('under_spire_big', 'under_spire', 1.8),
                        ('under_obst_crystal', 'under_obst_crystal', 1.0), ('under_obst_stone', 'under_obst_stone', 1.0), ('under_obst_rib', 'under_obst_rib', 1.1)):
    save(piece(src), out, round(tiles * 150), {'kind': 'decor', 'tiles': tiles})

# ---- the flash when a commander crosses a gate (10 frames) ----
fr = grid_frames(f'{SRC}/gate_flash.jpg', 5, 2, even=True)
strip(fr, 'gate_flash', 150, man); print('gate_flash', len(fr))

# ---- battle backdrop: horizon line at 65 % of a 1600 x 678 picture ----
h = Image.open(f'{SRC}/horizon_under.jpg').convert('RGB'); h = h.resize((1600, round(h.height * 1600 / h.width)), Image.LANCZOS)
t = max(0, min(h.height - 678, round(0.65 * h.height - 0.65 * 678))); h.crop((0, t, 1600, t + 678)).save('assets/ui/horizon/under.webp', quality=86)

# ---- level-switch medallions ----
for n in ('ui_level_surface', 'ui_level_under'):
    im = cut(n); im = im.resize((128, round(im.height * 128 / im.width)), Image.LANCZOS)
    im.save(f'assets/ui/{n[3:]}.webp', quality=90); print(n, im.size)

json.dump(man, open(MAN, 'w'), indent=1)
print('ok')
