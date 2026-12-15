"""After any sprite tool: WebP for every strip (strips too wide for WebP are scaled to fit), then pack into pages.
Run: python3 tools/finish_sprites.py"""
import json, os, subprocess, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
os.chdir(ROOT)
subprocess.run([sys.executable, os.path.join(D, 'sprites_webp.py')], check=True)
M = json.load(open('assets/sprites.json')); n = 0
for k, m in M.items():
    if m.get('atlas') or m.get('ext') == 'webp' or m.get('kind') == 'mask' or not k.startswith(('cmd_', 'anim_')): continue
    im = Image.open(f'assets/sprites/{k}.png'); nf = m.get('n', 1)
    fw = min(m['fw'], 16200 // nf); fh = round(m['fh'] * fw / m['fw'])
    im.resize((fw * nf, fh), Image.LANCZOS).save(f'assets/sprites/{k}.webp', quality=88, method=4)
    m.update({'w': fw * nf, 'h': fh, 'fw': fw, 'fh': fh, 'ext': 'webp'}); n += 1
json.dump(M, open('assets/sprites.json', 'w'), indent=1); print(n, 'wide strips scaled to WebP')
subprocess.run([sys.executable, os.path.join(D, 'pack_anims.py')], check=True)
subprocess.run([sys.executable, os.path.join(D, 'fix_body.py')], check=True)
subprocess.run([sys.executable, os.path.join(D, 'map_stills.py')], check=True)
