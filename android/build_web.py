"""Stage the game for the Android app: python3 android/build_web.py [out_dir]   (default android/www)
- the page wrapped as a full document with local fonts (pc/fonts), a phone viewport and the mobile flag
- src/ and only the assets the game loads
- creature and commander animation strips at reduced size (phones have far less memory): each strip is cut out of
  its atlas page, scaled so its frames are at most half as tall (never below 180 px), and packed into smaller pages
  (8192 px wide, 4096 tall). The game scales every animation from its frame size, so it draws them at the same size on screen."""
import json, os, re, shutil, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, 'www')
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
A = os.path.join(ROOT, 'assets'); SP = os.path.join(A, 'sprites')

# ---- page ----
page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
page = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', page)
page = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<link rel="stylesheet" href="fonts/fonts.css">', page)
head = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">'
        '<link rel="icon" href="data:,"><script>window.__ASHEN_MOBILE = true;</script>'
        '<style>[hidden]{display:none!important}html,body{margin:0;background:#0d0b0a}</style>\n')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(head + page + '\n</body></html>\n')
shutil.copytree(os.path.join(ROOT, 'pc', 'fonts'), os.path.join(OUT, 'fonts'))
shutil.copytree(os.path.join(ROOT, 'src'), os.path.join(OUT, 'src'))

# ---- smaller animation strips ----
M = json.load(open(os.path.join(A, 'sprites.json')))
def shrinkable(k, m):
    if m.get('kind') != 'anim' or not m.get('n') or not m.get('fh'): return False
    if f'{k}_mask' in M: return False          # strips with a banner mask stay as they are (the mask must match)
    return True
atl_cache = {}
def src_strip(k, m):
    if m.get('atlas'):
        a = m['atlas']
        if a not in atl_cache: atl_cache.clear(); atl_cache[a] = Image.open(os.path.join(SP, f"{a}.{m.get('aext', 'png')}")).convert('RGBA')
        return atl_cache[a].crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
    return Image.open(os.path.join(SP, f"{k}.{m.get('ext', 'png')}")).convert('RGBA')
keys = sorted((k for k, m in M.items() if shrinkable(k, m)), key=lambda k: (M[k].get('atlas') or '', k))
strips = []; before = after = 0
for k in keys:
    m = M[k]; n = m['n']
    fh2 = min(m['fh'], max(180, round(m['fh'] * 0.5)))
    if fh2 >= m['fh']: continue
    fw2 = max(1, round(m['fw'] * fh2 / m['fh']))
    im = src_strip(k, m).resize((fw2 * n, fh2), Image.LANCZOS)
    before += m['w'] * m['h']; after += im.width * im.height
    strips.append((k, im, fw2, fh2))
# shelf-pack into 4096-wide pages, at most 4096 tall
PW, PH = 8192, 4096; pages = []; cur = []; x = y = rowh = 0
for k, im, fw2, fh2 in sorted(strips, key=lambda t: -t[1].height):
    if im.width > PW:   # a very long strip: split into rows is not supported by the loader, so scale it to fit
        s = PW / im.width; fw2 = max(1, int(fw2 * s)); fh2 = max(1, int(fh2 * s)); im = im.resize((fw2 * M[k]['n'], fh2), Image.LANCZOS)
    if x + im.width > PW: x = 0; y += rowh + 2; rowh = 0
    if y + im.height > PH: pages.append(cur); cur = []; x = y = rowh = 0
    cur.append((k, im, fw2, fh2, x, y)); x += im.width + 2; rowh = max(rowh, im.height)
if cur: pages.append(cur)
os.makedirs(os.path.join(OUT, 'assets', 'sprites'), exist_ok=True)
for i, pg in enumerate(pages):
    name = f'atlas_mob_{i}'; H = max(y + im.height for _, im, _, _, _, y in pg)
    sheet = Image.new('RGBA', (PW, H))
    for k, im, fw2, fh2, x, y in pg:
        sheet.paste(im, (x, y)); m = M[k]
        for f in ('ext',): m.pop(f, None)
        m.update({'atlas': name, 'aext': 'webp', 'x': x, 'y': y, 'w': im.width, 'h': im.height, 'fw': fw2, 'fh': fh2})
    sheet.save(os.path.join(OUT, 'assets', 'sprites', name + '.webp'), quality=86, method=4)
print(f'animation strips: {len(strips)} shrunk, {before / 1e6:.0f} -> {after / 1e6:.0f} megapixels, {len(pages)} pages')
json.dump(M, open(os.path.join(OUT, 'assets', 'sprites.json'), 'w'))

# ---- the rest of the assets the game loads ----
need = set()
for k, m in M.items():
    need.add(f"{m['atlas']}.{m.get('aext', 'png')}" if m.get('atlas') else f"{k}.{m.get('ext', 'png')}")
packed = {}
for f in os.listdir(os.path.join(A, 'town')):
    mp = os.path.join(A, 'town', f, 'meta.json')
    if os.path.exists(mp) and json.load(open(mp)).get('atlas'): packed[f] = True
def wanted(rel):
    p = rel.split('/')
    if p[0] in ('source', 'sprites_olive') or p[-1].startswith('_') or rel == 'sprites.json': return False
    if p[0] == 'sprites' and len(p) == 2:
        n = p[1]
        return (n in need and not n.startswith('atlas_mob_')) or n.startswith(('icon_', 'commander_', 'town_'))
    if p[0] == 'town' and len(p) == 3 and p[1] in packed:
        return p[2] in ('base.webp', 'meta.json', 'atlas.webp') or p[2].endswith('_anim.webp')
    return True
n = size = 0
for d, _, fs in os.walk(A):
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), A).replace(os.sep, '/')
        if not wanted(rel): continue
        dst = os.path.join(OUT, 'assets', rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(d, f), dst); n += 1; size += os.path.getsize(dst)
missing = [x for x in need if not os.path.exists(os.path.join(OUT, 'assets', 'sprites', x))]
if missing: raise SystemExit(f'missing sprites: {missing[:10]}')
total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
print(f'{n} asset files copied; staged {total / 1e6:.0f} MB in {OUT}')
