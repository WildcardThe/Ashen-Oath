"""Add one homeland's mines and map structures without rebuilding the others.
Sources: assets/source/mines2/<res>_<biome>.jpg and assets/source/structures2/<kind>_<biome>.jpg (flat grey).
Each picture is cut out like mines_terrain.py / structures_terrain.py do it, given a glow layer, and packed with its
glow into assets/sprites/atlas_bio_<biome>_<n>.webp as mine_<res>_<biome> and st_<kind>_<biome> (+ _glow).
Run: python3 tools/biome_add.py grave"""
import json, os, sys, glob
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain_pack import cut_piece
from faction_town import glow_layer
B = sys.argv[1]
OUT = 'assets/sprites'; MAN = 'assets/sprites.json'
man = json.load(open(MAN))
for f in glob.glob(f'{OUT}/atlas_bio_{B}_*.webp'): os.remove(f)
ims = []
for src, pre, w in [('mines2', 'mine_', 300), ('structures2', 'st_', 280)]:
    for f in sorted(glob.glob(f'assets/source/{src}/*_{B}.jpg')):
        name = pre + os.path.basename(f)[:-4]
        a = np.asarray(Image.open(f).convert('RGB'))[4:-4, 4:-4]
        im = Image.fromarray(cut_piece(a), 'RGBA'); s = w / im.width; im = im.resize((w, round(im.height * s)), Image.LANCZOS)
        gl, n = glow_layer(np.asarray(im))
        ims.append((name, im, Image.fromarray(gl, 'RGBA') if n > 40 else None))
        man.pop(name + '_glow', None)
items = [(n, im) for n, im, _ in ims] + [(n + '_glow', gl) for n, _, gl in ims if gl is not None]
items.sort(key=lambda t: -t[1].height)
W = H = 4096; pages = []; x = y = rowh = 0; page = []
for n, im in items:
    if x + im.width > W: x = 0; y += rowh + 2; rowh = 0
    if y + im.height > H: pages.append(page); page = []; x = y = rowh = 0
    page.append((n, im, x, y)); x += im.width + 2; rowh = max(rowh, im.height)
pages.append(page)
for p, page in enumerate(pages):
    h = max(yy + im.height for _, im, _, yy in page)
    sheet = Image.new('RGBA', (W, h)); at = f'atlas_bio_{B}_{p}'
    for n, im, xx, yy in page:
        sheet.paste(im, (xx, yy))
        man[n] = {'kind': 'glow' if n.endswith('_glow') else 'site', 'w': im.width, 'h': im.height, 'atlas': at, 'aext': 'webp', 'x': xx, 'y': yy}
    sheet.save(f'{OUT}/{at}.webp', quality=86, method=6)
    print(at, sheet.size, len(page), os.path.getsize(f'{OUT}/{at}.webp') // 1024, 'KB')
json.dump(man, open(MAN, 'w'), indent=1)
