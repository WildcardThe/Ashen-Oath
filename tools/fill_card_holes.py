"""Fill see-through holes in chosen creature cards (assets/ui/cards.webp): pale fur and highlights that were cut out with the
background. Closes small gaps, fills enclosed holes and paints them from the surrounding colour.
Run: python3 tools/fill_card_holes.py <dir with cards_orig.webp>"""
import json, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '.'  # folder holding cards_orig.webp, a copy of the sheet before the fix
pos=json.load(open('assets/ui/cards.json')); sh=Image.open(P+'/cards_orig.webp').convert('RGBA')
# unit: (closing radius, keep-below fraction, max enclosed hole px)
SPEC={'purger':(8,.45,3000),'purger_u':(8,.45,3000),'levy':(8,.55,3000),'stormhammer_u':(8,.7,25000),
      'knight':(6,1.0,3000),'knight_u':(6,1.0,3000),'walker':(6,1.0,3000)}
before={}
for u,(r,top,mx) in SPEC.items():
    x,y,w,h=pos[u]; a=np.array(sh.crop((x,y,x+w,y+h))); before[u]=a.copy()
    al=a[...,3]; solid=al>128
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    closed=cv2.morphologyEx(solid.astype(np.uint8),cv2.MORPH_CLOSE,k)>0
    holes=nd.binary_fill_holes(closed)&~closed; lab,n=nd.label(holes)
    if n:
        sz=nd.sum(holes,lab,range(1,n+1)); closed|=np.isin(lab,[i+1 for i,s in enumerate(sz) if s<=mx])
    interior=cv2.erode(closed.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
    fill=(closed&~solid)|(interior&(al<255))
    fill[int(h*top):]=False
    paint=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),(closed&~solid&fill).astype(np.uint8)*255,5,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
    wgt=(al[fill]/255.0)[:,None]
    a[...,:3][fill]=(a[...,:3][fill]*wgt+paint[fill]*(1-wgt)).astype(np.uint8); a[...,3][fill]=255
    sh.paste(Image.fromarray(a),(x,y)); print(u,int(fill.sum()))
sh.save('assets/ui/cards.webp',quality=88,method=4)
tiles=[]
for u in SPEC:
    x,y,w,h=pos[u]
    for arr in (before[u],np.array(sh.crop((x,y,x+w,y+h)))):
        t=Image.fromarray(arr); bg=Image.new('RGBA',t.size,(60,60,80,255)); bg.alpha_composite(t); t=bg.convert('RGB'); tiles.append(t.resize((int(t.width*0.6),int(t.height*0.6))))
rows=[tiles[i:i+4] for i in range(0,len(tiles),4)]
c=Image.new('RGB',(max(sum(t.width+8 for t in r) for r in rows),len(rows)*320),(20,20,26))
for j,r in enumerate(rows):
    xx=0
    for t in r: c.paste(t,(xx,j*320)); xx+=t.width+8
c.save('previews/hollow_fix/cards_before_after.jpg',quality=86)
