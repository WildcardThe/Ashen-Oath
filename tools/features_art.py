"""Art for the war machines, the Ashen Heart (Grail), the new skills, the new Void and Undervoid objects and monsters.
Sources: assets/source/features/<code>.jpg (named by the prompt codes in prompts_next_features.txt).
Writes battle units (unit_<id> + anim strips), map sprites, assets/ui/skills.webp + skills.json, assets/ui/puzzle_frame.webp.
Run: python3 tools/features_art.py   (then tools/finish_sprites.py)"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faction_units as FU
from sheet_cut import write_grid, grid_frames
from clean_cut import clean_cut

SRC = 'assets/source/features'; OUT = 'assets/sprites'; TMP = 'assets/source/_cut'
man = FU.manifest
os.makedirs(TMP, exist_ok=True)


def cut(name, **kw):
    a = np.asarray(Image.open(f'{SRC}/{name}.jpg').convert('RGB'))[4:-4, 4:-4]
    return Image.fromarray(clean_cut(a, **kw), 'RGBA')


def save(im, out, width, entry):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(f'{OUT}/{out}.png'); man[out] = {**entry, 'w': im.width, 'h': im.height}
    for k in ('atlas', 'aext', 'x', 'y', 'ext'): man[out].pop(k, None)
    return im


# ---- battle units: war machines and the new monsters ----
# id: (picture, {pose: (sheet, rows, hit/fire frame)}, 'shoot' pose or None)
UNITS = {
    'wm_bombard': ('wm_bombard', {'shoot': ('wm_bombard_fire', 5, 7)}),
    'wm_earthshaker': ('wm_earthshaker', {'shoot': ('wm_earthshaker_fire', 5, 8)}),
    'wm_medicae': ('wm_medicae', {'attack': ('wm_medicae_work', 4, 8)}),
    'wm_hauler': ('wm_hauler', {'attack': ('wm_hauler_work', 5, 10)}),
    'voidleviathan': ('mon_leviathan', {'move': ('mon_leviathan_move', 5, None), 'attack': ('mon_leviathan_attack', 5, 12)}),
    'starkraken': ('mon_kraken', {'move': ('mon_kraken_move', 5, None), 'attack': ('mon_kraken_attack', 5, 11)}),
    'hullleech': ('mon_leech', {'move': ('mon_leech_move', 5, None), 'attack': ('mon_leech_attack', 5, 11)}),
    'crystalhorror': ('mon_crystal_horror', {'move': ('mon_crystal_horror_move', 4, None), 'attack': ('mon_crystal_horror_attack', 5, 12)}),
    'tunnelwyrm': ('mon_tunnel_wyrm', {'move': ('mon_tunnel_wyrm_move', 5, None), 'attack': ('mon_tunnel_wyrm_attack', 5, 11)}),
}
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
MON = {'voidleviathan', 'starkraken', 'hullleech', 'crystalhorror', 'tunnelwyrm'}
for uid, (pic, sheets) in UNITS.items():
    if ONLY and uid not in ONLY: continue
    im = cut(pic); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    still = im.resize((round(im.width * 260 / im.height), 260), Image.LANCZOS)
    still.save(f'{OUT}/unit_{uid}.png'); man[f'unit_{uid}'] = {'kind': 'unit', 'w': still.width, 'h': still.height}
    if 'move' not in sheets:   # machines stand still: their movement strip is the picture itself
        g = f'{TMP}/{uid}_move.png'; write_grid([np.asarray(im)], g, max(im.size) + 8, align=True)
        FU.anim_sheet(g, f'anim_{uid}_move', 1, hit=None)
    for pose, (sheet, rows, hit) in sheets.items():
        # monsters overlap their cells: find each figure by the gaps between them; machines sit inside equal cells
        if uid in MON: fr = grid_frames(f'{SRC}/{sheet}.jpg', 5, rows)
        else: fr = FU.fixed_grid_frames(f'{SRC}/{sheet}.jpg', 5, rows, inset=2, noshadow=uid == 'wm_medicae')
        area = [int((f[..., 3] > 20).sum()) for f in fr]; med = sorted(area)[len(area) // 2]
        fr = [f for f, n in zip(fr, area) if n > med * 0.35]   # a cell the cutter found empty or with only a sliver
        g = f'{TMP}/{uid}_{pose}.png'; write_grid(fr, g, max(max(f.shape[:2]) for f in fr) + 8, align=True)
        if pose == 'shoot': FU.anim_sheet(g, f'anim_{uid}_shoot', len(fr), fire=FU.first_flash(fr, hit))
        else: FU.anim_sheet(g, f'anim_{uid}_{pose}', len(fr), hit=hit)
    mv = man[f'anim_{uid}_move']
    for pose in sheets:
        if pose != 'move': at = man[f'anim_{uid}_{pose}']; at['body'] = round(mv['body'] * mv['src'] / at['src'], 4)
    print(uid, still.size, {p: man[f'anim_{uid}_{p}']['n'] for p in ['move', *sheets]})

if ONLY: json.dump(man, open(FU.MAN, 'w'), indent=1); sys.exit(0)
# ---- map sprites ----
save(cut('art_ashen_heart'), 'art_ashenheart', 256, {'kind': 'artifact'})
save(cut('map_dig_pit'), 'dig_pit', 160, {'kind': 'decor', 'tiles': 1.1})
for out, src, tiles, glow in (('void_hulk_bank', 'void_hulk_bank', 3.0, False), ('void_siren', 'void_siren', 1.5, False), ('void_choir', 'void_choir', 2.0, False),
                              ('void_navspire', 'void_navspire', 1.7, False), ('void_academy', 'void_academy', 2.6, False)):
    save(cut(src, pockets=False), out, round(tiles * 150), {'kind': 'decor', 'tiles': tiles})
save(cut('under_titan_graveyard'), 'site_titan_graveyard', 360, {'kind': 'site'})

# ---- puzzle-map frame (the inside stays parchment) ----
fr = Image.open(f'{SRC}/ui_puzzle_frame.jpg').convert('RGB')
fr.resize((1376, round(fr.height * 1376 / fr.width)), Image.LANCZOS).save('assets/ui/puzzle_frame.webp', quality=88)

# ---- skill icons: one atlas, 112 px each ----
names = sorted(f[6:-4] for f in os.listdir(SRC) if f.startswith('skill_'))
S = 112; cols = 8; rows = (len(names) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * S, rows * S)); pos = {}
for i, n in enumerate(names):
    im = cut('skill_' + n); im = im.crop(im.getbbox()); im.thumbnail((S - 4, S - 4), Image.LANCZOS)
    x, y = (i % cols) * S, (i // cols) * S
    sheet.paste(im, (x + (S - im.width) // 2, y + (S - im.height) // 2)); pos[n] = [x, y, S, S]
sheet.save('assets/ui/skills.webp', quality=90); json.dump({'size': S, 'icons': pos}, open('assets/ui/skills.json', 'w'))
print(len(names), 'skill icons')

json.dump(man, open(FU.MAN, 'w'), indent=1)
print('ok')
