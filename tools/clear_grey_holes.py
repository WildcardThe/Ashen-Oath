"""Clear grey sheet background left inside cut-out sprites (between legs and arms, under arches, between cables) and
turn flat grey ground shadow under map objects into a soft black shadow.

Leftover background is very smooth and colourless; painted grey metal and stone always carry texture, so only
patches that are as flat as the sheet itself are taken as seeds. With grow (map objects, cards), a seed spreads a little
into the darker or lighter haze round it (the sheet's gradient), never past real edges.

Works on: creature cards (assets/ui/cards.webp), map sprites inside their atlas pages (site / decor / block), and the
loose unit and animation strips (then repacked by finish_sprites.py).
Run: python3 tools/clear_grey_holes.py [--cards] [--sprites] [--anims] [--dry] [--sheet out.jpg] [--only substr] [--skip a,b]
     python3 tools/finish_sprites.py   (after --anims)"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'assets', 'sprites')
SKIP = ('sanctuary',)   # glass domes: the grey seen through the glass is meant to be there


def _stats(rgb):
    lum = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    m = ndimage.uniform_filter(lum, 5); sd = np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 5) - m * m, 0))
    return lum, sat, sd


def kill_mask(a, grow=False, min_seed=40):
    rgb = a[..., :3].astype(np.float32); al = a[..., 3]
    lum, sat, sd = _stats(rgb)
    base = (al > 128) & (sat < 6) & (lum >= 110) & (lum <= 146)
    strict = base & (sd < 2.0)
    loose = base & (sd < 3.3)
    lab, n = ndimage.label(loose)
    seeds = np.zeros(al.shape, bool)
    if n:
        idx = range(1, n + 1)
        size = ndimage.sum(loose, lab, idx); msat = ndimage.mean(sat, lab, idx); nstrict = ndimage.sum(strict, lab, idx)
        ok = [i + 1 for i in range(n) if (nstrict[i] >= min_seed) or (msat[i] >= 4 and size[i] >= 800)]
        seeds = np.isin(lab, ok) & loose
    if not seeds.any(): return seeds
    if grow:
        ml = ndimage.mean(lum, ndimage.label(seeds)[0], None) if False else lum[seeds].mean()
        room = (al > 0) & (sat < 12) & (np.abs(lum - ml) <= 24)
        k = seeds.copy()
        for _ in range(30):
            nk = ndimage.binary_dilation(k) & room
            if (nk == k).all(): break
            k = nk
        seeds = k
    return seeds


def shadow_mask(a):
    """grey ground shadow in the lower half -> black with alpha from its darkness; returns (mask, new alpha)"""
    rgb = a[..., :3].astype(np.float32); al = a[..., 3].astype(np.float32)
    lum, sat, sd = _stats(rgb); h, w = al.shape
    cand = (al > 30) & (sat < 8) & (lum > 50) & (lum < 140) & (sd < 4)
    cand[: h // 2] = False
    lab, n = ndimage.label(cand)
    if not n: return None, None
    clear = ndimage.binary_dilation(al < 40, iterations=9)
    size = ndimage.sum(cand, lab, range(1, n + 1)); near = ndimage.maximum(clear, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if near[i] and size[i] >= 30 and size[i] < 0.06 * h * w]
    m = np.isin(lab, keep)
    if not m.any(): return None, None
    na = np.clip(1 - lum / 128, 0, 1) * al
    return m, na


def clean(a, grow=False, shadows=False):
    a = a.copy(); k = kill_mask(a, grow)
    n = int(k.sum())
    if n:
        soft = ndimage.gaussian_filter(k.astype(np.float32), 0.8)
        a[..., 3] = (a[..., 3] * (1 - np.clip(soft * 1.3, 0, 1))).astype(np.uint8)
    if shadows:
        m, na = shadow_mask(a)
        if m is not None:
            a[..., :3][m] = 0; a[..., 3] = np.where(m, na, a[..., 3]).astype(np.uint8); n += int(m.sum())
    return a, n


def sheet_add(sheet, name, before, after):
    if sheet is not None and len(sheet) < 40: sheet.append((name, before, after))


def write_sheet(sheet, out):
    from PIL import ImageDraw
    H = 200; tiles = []
    for name, b, a in sheet:
        row = []
        for x in (b, a):
            im = Image.fromarray(x, 'RGBA'); s = H / im.height; im = im.resize((max(1, round(im.width * s)), H))
            bg = Image.new('RGBA', im.size, (255, 0, 255, 255)); bg.alpha_composite(im); row.append(bg.convert('RGB'))
        tiles.append((name, row))
    W = 1800; x = y = 0; pos = []
    for name, (b, a) in tiles:
        w = b.width + a.width + 12
        if x + w > W: x = 0; y += H + 20
        pos.append((name, b, a, x, y)); x += w + 20
    S = Image.new('RGB', (W, y + H + 20), (40, 40, 40)); d = ImageDraw.Draw(S)
    for name, b, a, x, y in pos:
        S.paste(b, (x, y + 16)); S.paste(a, (x + b.width + 4, y + 16)); d.text((x, y + 2), name, fill=(255, 255, 255))
    S.save(out, quality=86)


def run_cards(dry, sheet):
    p = os.path.join(ROOT, 'assets', 'ui', 'cards.webp'); J = json.load(open(os.path.join(ROOT, 'assets', 'ui', 'cards.json')))
    page = np.asarray(Image.open(p).convert('RGBA')).copy(); tot = 0
    for cid, (x, y, w, h) in J.items():
        a = page[y:y + h, x:x + w]; c, n = clean(a, grow=True)
        if n > 60:
            tot += n; sheet_add(sheet, 'card ' + cid, a, c); print('card', cid, n)
            page[y:y + h, x:x + w] = c
    if not dry: Image.fromarray(page, 'RGBA').save(p, quality=90, alpha_quality=100, method=4)
    print('cards cleared', tot)


def run_sprites(dry, sheet, only):
    M = json.load(open(os.path.join(ROOT, 'assets', 'sprites.json'))); pages = {}
    for k, m in M.items():
        if m.get('kind') not in ('site', 'decor', 'block') or not m.get('atlas') or any(s in k for s in SKIP): continue
        if only and only not in k: continue
        an = m['atlas']; ext = m.get('aext', 'webp'); key = (an, ext)
        if key not in pages: pages[key] = [np.asarray(Image.open(os.path.join(SPR, f'{an}.{ext}')).convert('RGBA')).copy(), False]
        pg = pages[key][0]; x, y, w, h = m['x'], m['y'], m['w'], m['h']
        a = pg[y:y + h, x:x + w]; c, n = clean(a, grow=True, shadows=True)
        if n > 60:
            print(k, n); sheet_add(sheet, k, a, c); pg[y:y + h, x:x + w] = c; pages[key][1] = True
    for (an, ext), (pg, ch) in pages.items():
        if ch and not dry:
            f = os.path.join(SPR, f'{an}.{ext}')
            Image.fromarray(pg, 'RGBA').save(f, **({'quality': 90, 'alpha_quality': 100, 'method': 4} if ext == 'webp' else {}))
            print('saved', an + '.' + ext)


def run_anims(dry, sheet, only, skip=()):
    M = json.load(open(os.path.join(ROOT, 'assets', 'sprites.json')))
    for k, m in M.items():
        if m.get('kind') not in ('unit', 'anim') or (only and only not in k) or any(x in k for x in skip): continue
        for ext in ('png', 'webp'):
            f = os.path.join(SPR, f'{k}.{ext}')
            if not os.path.exists(f): continue
            im = np.asarray(Image.open(f).convert('RGBA')); n_ = m.get('n', 1); fw = im.shape[1] // n_
            out = im.copy(); tot = 0
            for i in range(n_):
                c, n = clean(im[:, i * fw:(i + 1) * fw]); out[:, i * fw:(i + 1) * fw] = c; tot += n
            if tot > 60 * n_ // 4:
                print(k, ext, tot); sheet_add(sheet, k, im[:, :fw], out[:, :fw])
                if not dry:
                    Image.fromarray(out, 'RGBA').save(f, **({'quality': 88, 'method': 4} if ext == 'webp' else {}))


def main():
    args = sys.argv[1:]; dry = '--dry' in args
    out = args[args.index('--sheet') + 1] if '--sheet' in args else None
    only = args[args.index('--only') + 1] if '--only' in args else None
    sheet = [] if out else None
    if '--cards' in args: run_cards(dry, sheet)
    if '--sprites' in args: run_sprites(dry, sheet, only)
    skip = args[args.index('--skip') + 1].split(',') if '--skip' in args else ()
    if '--anims' in args: run_anims(dry, sheet, only, skip)
    if out and sheet: write_sheet(sheet, out); print('sheet', out)


if __name__ == '__main__':
    main()
