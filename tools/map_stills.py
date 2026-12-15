"""Small first frames of every animation strip, for creatures standing on the adventure map. Without them the
map loaded each creature's whole animation (often 10000+ px wide, on a 128 MB page) just to show one frame,
a stall of up to a second the first time a creature came into view.
Writes f0_<strip> entries (kind 'still', frame 0 scaled to at most 200 px high) packed into atlas_f0_<i>.webp.
Run after any tool that rewrites animation strips (finish_sprites.py runs it)."""
import json, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'assets', 'sprites'); MAN = os.path.join(ROOT, 'assets', 'sprites.json')
PAGE = 4096; FH = 200
M = json.load(open(MAN))
for k in [k for k in M if k.startswith('f0_')]: del M[k]
pages_cache = {}
def strip(k, m):
    if m.get('atlas'):
        a = m['atlas']
        if a not in pages_cache: pages_cache[a] = Image.open(os.path.join(SPR, f"{a}.{m.get('aext', 'webp')}")).convert('RGBA')
        return pages_cache[a].crop((m['x'], m['y'], m['x'] + m['fw'], m['y'] + m['fh']))
    p = os.path.join(SPR, f"{k}.{m.get('ext', 'png')}")
    return Image.open(p).convert('RGBA').crop((0, 0, m['fw'], m['fh'])) if os.path.exists(p) else None
ims = []
for k, m in list(M.items()):
    if m.get('kind') != 'anim' or not k.startswith('anim_'): continue
    f = strip(k, m)
    if f is None: continue
    q = min(1, FH / m['fh']); f = f.resize((max(1, round(m['fw'] * q)), max(1, round(m['fh'] * q))), Image.LANCZOS)
    ims.append(('f0_' + k, f))
ims.sort(key=lambda t: -t[1].height)
pages, x, y, rowh = [[]], 0, 0, 0
for n, im in ims:
    if x + im.width > PAGE: x = 0; y += rowh + 2; rowh = 0
    if y + im.height > PAGE + 400: pages.append([]); x = y = rowh = 0
    pages[-1].append((n, im, x, y)); x += im.width + 2; rowh = max(rowh, im.height)
for f in os.listdir(SPR):
    if f.startswith('atlas_f0_'): os.remove(os.path.join(SPR, f))
for i, items in enumerate(pages):
    name = f'atlas_f0_{i}'; H = max(yy + im.height for _, im, _, yy in items)
    sheet = Image.new('RGBA', (PAGE, H))
    for n, im, xx, yy in items:
        sheet.paste(im, (xx, yy)); M[n] = {'kind': 'still', 'w': im.width, 'h': im.height, 'atlas': name, 'aext': 'webp', 'x': xx, 'y': yy}
    sheet.save(os.path.join(SPR, name + '.webp'), quality=88, alpha_quality=100, method=4)
    print(name, sheet.size, len(items), os.path.getsize(os.path.join(SPR, name + '.webp')) // 1024, 'KB')
json.dump(M, open(MAN, 'w'), indent=1)
