"""The Void (space instead of sea): map texture, floating objects, the void vessel (still + movement strips with a banner
mask, tinted in the owner's colour), the boarding flash and the space battle horizon.
Sources: assets/source/void/*.jpg. Run: python3 tools/void_art.py  (then tools/finish_sprites.py)"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain_pack import seamless, cut_piece
from sheet_cut import grid_frames
from commanders import strip
from hollow_cut import cut
from clean_cut import clean_cut

SRC = 'assets/source/void'; OUT = 'assets/sprites'; MAN = 'assets/sprites.json'
man = json.load(open(MAN))

# ground
seamless(f'{SRC}/void_ground.jpg', 'ground_void')

# floating map objects: name -> width in tiles
OBJ = {'void_asteroid': 1.3, 'void_asteroid2': 1.6, 'void_hulk': 2.2, 'void_rift': 1.5, 'void_cargo': 1.0, 'void_beacon': 1.1, 'void_dock': 2.0,
       'deck_turret': 1.0, 'deck_crates': 1.0, 'deck_spire': 1.2}   # deck_*: battle obstacles in space fights
for n, tiles in OBJ.items():
    a = np.asarray(Image.open(f'{SRC}/{n}.jpg').convert('RGB'))[4:-4, 4:-4]
    glow = n == 'void_rift'
    im = Image.fromarray(clean_cut(a, keep_colour_glow=glow, pockets=not glow), 'RGBA'); im = im.crop(im.getbbox())
    w = round(tiles * 150); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f'{OUT}/{n}.png'); man[n] = {'kind': 'decor', 'w': im.width, 'h': im.height, 'tiles': tiles}
    print(n, im.size)

# the vessel: still picture (with banner mask) and movement strips facing right / away / toward
rgba, _ = cut(np.asarray(Image.open(f'{SRC}/vessel_still.jpg').convert('RGB')), island=False)
im = Image.fromarray(rgba, 'RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
strip([np.asarray(im)], 'vessel_still', 170, man, mask=True)
for n, cols, rows in (('vessel_move_right', 5, 5), ('vessel_move_up', 4, 2), ('vessel_move_down', 4, 2)):
    fr = grid_frames(f'{SRC}/{n}.jpg', cols, rows, even=True)
    strip(fr, n, 170, man, mask=True); print(n, len(fr), 'frames')
fr = grid_frames(f'{SRC}/vessel_board.jpg', 5, 2, even=True)
strip(fr, 'vessel_board', 150, man); print('board', len(fr))

# battle horizon: horizon line at 65 % of a 1600 x 678 picture
h = Image.open(f'{SRC}/horizon_void.jpg').convert('RGB'); h = h.resize((1600, round(h.height * 1600 / h.width)), Image.LANCZOS)
t = max(0, round(0.62 * h.height - 0.65 * 678)); h.crop((0, t, 1600, t + 678)).save('assets/ui/horizon/void.webp', quality=86)
json.dump(man, open(MAN, 'w'), indent=1)
print('ok')
