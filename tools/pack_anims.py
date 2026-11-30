"""Pack unit pictures and the animation / commander strips up to 8192 px wide into a few WebP pages, so the
published artifact stays under its file-count limit. Manifest entries keep their names and gain
atlas/x/y/aext; the loader (src/main.js) cuts each sprite back out. Loose files stay on disk as the source.
Run after any tool that rewrites sprites: python3 tools/pack_anims.py"""
import json, os
from PIL import Image
OUT = 'assets/sprites'; MAN = 'assets/sprites.json'
PAGE_W, PAGE_H = 8192, 4096
man = json.load(open(MAN))
for k, m in man.items():   # unpack earlier runs so every page is rebuilt from the loose files
    if str(m.get('atlas', '')).startswith('atlas_an_'):
        for f in ('atlas', 'aext', 'x', 'y'): m.pop(f, None)
names = [k for k, m in man.items() if not m.get('atlas') and (k.startswith('unit_') or (k.startswith(('anim_', 'cmd_')) and m['w'] <= PAGE_W))]
ims = []
for n in names:
    p = f"{OUT}/{n}.{man[n].get('ext', 'png')}"
    if os.path.exists(p): ims.append((n, Image.open(p).convert('RGBA')))
ims.sort(key=lambda t: (-t[1].height, -t[1].width))
pages, x, y, rowh = [[]], 0, 0, 0
for n, im in ims:
    if x + im.width > PAGE_W: x = 0; y += rowh + 2; rowh = 0
    if y + im.height > PAGE_H: pages.append([]); x = y = rowh = 0
    pages[-1].append((n, im, x, y)); x += im.width + 2; rowh = max(rowh, im.height)
for i, items in enumerate(pages):
    name = f'atlas_an_{i}'; H = max(yy + im.height for _, im, _, yy in items)
    sheet = Image.new('RGBA', (PAGE_W, H))
    for n, im, xx, yy in items:
        sheet.paste(im, (xx, yy)); man[n].update({'atlas': name, 'aext': 'webp', 'x': xx, 'y': yy, 'w': im.width, 'h': im.height})
    sheet.save(f'{OUT}/{name}.webp', quality=90, alpha_quality=100, method=4)
    print(name, sheet.size, len(items), os.path.getsize(f'{OUT}/{name}.webp') // 1024, 'KB')
json.dump(man, open(MAN, 'w'), indent=1)
