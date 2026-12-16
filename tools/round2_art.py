"""Art for battle cursors, quick combat, turn herald, end screens, achievements, tutorial advisor, week events and
loading screens (next_features_art_prompts.txt). Maps each delivered picture (by its hash suffix) to its code, cuts the
grey background off single items and writes web-ready files under assets/ui/.
Usage: python3 tools/round2_art.py <folder with the delivered jpgs>"""
import os, sys, glob
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_cut import clean_cut
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, 'assets', 'ui')

ITEMS = {   # code -> hash in the delivered file name
    'cur_melee': '657be156', 'cur_shoot': '2c58de93', 'cur_shoot_half': '76834aa6', 'cur_move': 'b8226507',
    'cur_fly': 'a4fef4f2', 'cur_rite': 'cb95371f', 'cur_no': '3596dbe0', 'qc_icon': '0c50dcb1',
    'herald': 'cb72ef24', 'adv_neutral': '744bb12e', 'adv_pointing': '3d098a38', 'adv_warning': '9de3eb42', 'adv_pleased': 'dcc219e4',
    'ach_first_win': '42c9785e', 'ach_all_factions': '1ab322b0', 'ach_flawless': 'e0b68ae5', 'ach_underdog': '3b5b0d71',
    'ach_siege': '6b7cbd1c', 'ach_capital': '439c84a5', 'ach_level10': '82c27bb9', 'ach_relic_set': '37617349',
    'ach_grail': '75cdce9c', 'ach_speed': '1facd9cd', 'ach_hard': '3fd19e0d', 'ach_rich': 'd0496f80',
    'ach_explorer': 'b8f1d6ad', 'ach_ritemaster': '45601e92', 'ach_horde': '677f2209', 'ach_void': '53e46bac',
}
SCENES = {  # code -> (hash, aspect w/h or None to keep, output width)
    'qc_report': ('c8894734', 3.0, 1200),
    'end_victory': ('0f52091f', 16 / 9, 1344), 'end_defeat': ('800c8b11', 16 / 9, 1344),
    'week_plain': ('ec50e0cb', 2.0, 1200), 'week_creature': ('bbb21ad6', 2.0, 1200), 'week_plenty': ('8b0473d7', 2.0, 1200),
    'week_tithe': ('4e5abcfd', 2.0, 1200), 'week_famine': ('5df49065', 2.0, 1200), 'week_swarm': ('efe4b4dc', 2.0, 1200),
    'week_plague': ('a78b5ebb', 2.0, 1200), 'week_merchant': ('687220a2', 2.0, 1200), 'week_bloodmoon': ('ff002910', 2.0, 1200),
    'load_1': ('5dbe5b17', 16 / 9, 1376), 'load_2': ('5f40711f', 16 / 9, 1376), 'load_3': ('0a754205', 16 / 9, 1376),
}
# where the interesting part sits vertically when a scene is cropped (0 top .. 1 bottom)
FOCUS = {'week_swarm': 0.62, 'qc_report': 0.55}


def find(folder, h):
    fs = glob.glob(os.path.join(folder, f'*{h}*'))
    if len(fs) != 1: raise SystemExit(f'missing or ambiguous: {h}')
    return fs[0]


def trim(rgba, pad=0.04):
    a = rgba[..., 3]; ys, xs = np.where(a > 8)
    im = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    s = max(im.size); p = int(s * pad); out = Image.new('RGBA', (s + 2 * p, s + 2 * p), (0, 0, 0, 0))
    out.paste(im, (p + (s - im.width) // 2, p + (s - im.height) // 2)); return out


def main(folder):
    for d in ('cursors', 'ach', 'advisor', 'scenes'): os.makedirs(os.path.join(UI, d), exist_ok=True)
    for code, h in ITEMS.items():
        rgb = np.array(Image.open(find(folder, h)).convert('RGB'))
        # portraits: grey hair and beards are close to the grey backdrop, so no haze or pocket guessing there
        rgba = clean_cut(rgb, glows=False, pockets=False) if code == 'herald' or code.startswith('adv_') else clean_cut(rgb)
        if code.startswith('cur_'):
            im = trim(rgba, 0.02)
            for px in (48, 96): im.resize((px, px), Image.LANCZOS).save(os.path.join(UI, 'cursors', f'{code}{"" if px == 48 else "@2x"}.png'))
        elif code == 'qc_icon':
            trim(rgba).resize((128, 128), Image.LANCZOS).save(os.path.join(UI, 'qc_icon.webp'), quality=90)
        elif code.startswith('ach_'):
            trim(rgba, 0.02).resize((256, 256), Image.LANCZOS).save(os.path.join(UI, 'ach', f'{code}.webp'), quality=88)
        else:   # portraits keep their framing: the figure stands on the bottom edge
            im = Image.fromarray(rgba); im.thumbnail((640, 640), Image.LANCZOS); im.save(os.path.join(UI, 'advisor', f'{code}.webp'), quality=88)
        print('item', code)
    for code, (h, asp, w) in SCENES.items():
        im = Image.open(find(folder, h)).convert('RGB')
        W, H = im.size
        if W / H > asp: nw = int(H * asp); x = (W - nw) // 2; im = im.crop((x, 0, x + nw, H))
        else:
            nh = int(W / asp); y = int((H - nh) * FOCUS.get(code, 0.5)); im = im.crop((0, y, W, y + nh))
        if im.width > w: im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        im.save(os.path.join(UI, 'scenes', f'{code}.webp'), quality=82)
        print('scene', code, im.size)


if __name__ == '__main__':
    main(sys.argv[1])
