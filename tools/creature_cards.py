"""Large creature pictures for windows (fort, dwellings, recruitment): the delivered still of every creature, cut from its
grey sheet at 520 px tall and packed into assets/ui/cards.webp with assets/ui/cards.json ({id: [x, y, w, h]}).
Run: python3 tools/creature_cards.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from faction_units import UNITS, SRC
from hollow_cut import cut

H = 520
ims = []
# cards whose source picture is not on this machine are kept from the current sheet
old = json.load(open('assets/ui/cards.json')) if os.path.exists('assets/ui/cards.json') else {}
oldsheet = Image.open('assets/ui/cards.webp').convert('RGBA') if old else None
for uid, (fac, pre, _, _) in UNITS.items():
    p = os.path.join(SRC, fac, pre + '.jpg')
    if not os.path.exists(p):
        if uid in old: x0, y0, w0, h0 = old[uid]; ims.append((uid, oldsheet.crop((x0, y0, x0 + w0, y0 + h0))))
        continue
    rgba, _ = cut(np.asarray(Image.open(p).convert('RGB')), island=False)
    im = Image.fromarray(rgba, 'RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    if not bb: continue
    im = im.crop(bb); im = im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)
    if im.width > 900: im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    ims.append((uid, im))
ims.sort(key=lambda t: -t[1].height)
W = 8192; x = y = rowh = 0; pos = {}
for n, im in ims:
    if x + im.width > W: x = 0; y += rowh + 2; rowh = 0
    pos[n] = [x, y, im.width, im.height]; x += im.width + 2; rowh = max(rowh, im.height)
sheet = Image.new('RGBA', (W, y + rowh))
for n, im in ims: sheet.paste(im, tuple(pos[n][:2]))
sheet.save('assets/ui/cards.webp', quality=88, method=4)
json.dump(pos, open('assets/ui/cards.json', 'w'))
print(len(ims), 'cards', sheet.size, os.path.getsize('assets/ui/cards.webp') // 1024, 'KB')
