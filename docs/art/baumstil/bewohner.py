"""Tafeln der Bewohner fürs Grimoire: Person in Farbe vor einer Sepia-Skizze ihres Ortes.
Aufruf: python docs/art/baumstil/bewohner.py   schreibt assets/ui/grimoire/plates/<npc>.png"""
import tafeln as TA
from tafeln import *
def sepia(im,hell=0.):
    a=np.array(im.convert('RGBA')); l=(a[...,0]*.35+a[...,1]*.5+a[...,2]*.15)/255; l=np.clip(l*1.7+hell,0,.99); F=np.array([hx(c) for c in('6e5450','8a6a5a','a4846a','bfa181','d2b995','e0cba6')],np.uint8); y,x=np.mgrid[0:a.shape[0],0:a.shape[1]]; l=np.clip(l+((x+y)%2-.5)*.06,0,.99); o=a.copy(); o[...,:3]=F[(l*6).astype(int)]; o[...,3]=np.where(a[...,3]>90,255,0); return Image.fromarray(o,'RGBA')
def bewohner():
    E=ASSETS/'environment'; lad=lambda p,f=1:(lambda i:i.crop((0,0,i.width//f,i.height)))(Image.open(E/p).convert('RGBA'))
    SZ=dict(mother_moss=[('flora/tree_willow',30,150,-.05),('buildings/moss_hut',92,166,.05),('flora/fern_1',22,186,0),('flora/mushroom_moon',126,188,0)],
        gnarl=[('flora/tree_oak',34,150,-.05),('flora/tree_fir',118,146,-.05),('flora/stump',112,182,.05),('flora/log',38,188,.05)],
        ugo=[('flora/tree_dead',34,150,0),('flora/tree_willow',112,152,-.05),('flora/mushroom_moon',30,186,.05),('flora/fern_2',122,188,0)],
        watchman=[('buildings/house_1',84,158,.04),('props/lantern_post',124,184,.1),('flora/bush_1',26,184,0)],
        wren=[('flora/tree_oak',110,148,-.04),('flora/tree_olive',30,150,0),('props/signpost',120,186,.1),('flora/bush_2',28,188,0)])
    for n,L in SZ.items():
        c=Image.new('RGBA',(150,206))
        for p,x,y,he in L:
            t=(ASSETS.parent/'scenes'/'world'/'decor'/(p.split('/')[-1]+'.tscn')); f=int((re.search(r'frame_count = (\d+)',t.read_text()) or [0,1])[1]) if t.exists() else 1; i=sepia(lad(p+'.png',f),he); c.paste(i,(x-i.width//2,y-i.height),i)
        a=np.array(c); yy,xx=np.mgrid[0:206,0:150]; n_=fbm(150,206,18,len(n)); r_=np.hypot((xx-75)/78,(yy-118)/92)+(n_-.5)*.34; a[(r_>.98)]=0; a[(r_>.90)&((xx+yy)%2==0)]=0; g=rng(5)      # Vignette, am Rand ausgedünnt
        for k in range(150):                                 # Boden: kurze Tuschestriche
            x,y=int(75+g.normal(0,34)),int(176+g.random()*18); l=int(3+g.random()*7); 
            if x+l<148 and x>3: a[y,x:x+l]=(*hx('a4846a' if k%3 else '6e5450'),255)
        al=a[...,3]>0; b=np.zeros_like(a); b[al]=a[al]; s=Image.open(ASSETS/'characters'/'npcs'/(n+'.png')).convert('RGBA'); w=s.width; fr=s
        sa=np.array(fr); m=np.zeros((206,150),bool); X0,Y0=75-w//2,186-s.height; m[Y0:Y0+s.height,X0:X0+w]=sa[...,3]>128; k=(edt(~m)<1.01)&~m; hof=(edt(~m)<4)&~m; b[hof]=(*hx('efe4cc'),255); sch=np.hypot((xx-77)/20,(yy-186)/5)<1; b[sch&~m]=(*hx('8a6a5a'),255); b[k]=(*hx('360e24'),255); q=b[Y0:Y0+s.height,X0:X0+w]; q[sa[...,3]>128]=sa[sa[...,3]>128]; Image.fromarray(b,'RGBA').save(P_/(n+'.png'))
def skizzen():
    """Kleine Sepia-Stillleben für die Übersichten, 236x92, unten auf der linken Seite."""
    E=ASSETS/'environment'; rx=re
    SZ=dict(recipes=[('props/herb_rack',50,84,.0),('props/cauldron',118,86,.10),('props/potion_crate',172,84,.0),('flora/fern_1',206,86,.05)],
        digitalis=[('flora/tree_small_red',44,84,.0),('flora/stump',104,84,.05),('props/chopping_block',150,84,.05),('flora/log',198,86,.05)],
        herbarium=[('props/garden_tools',38,84,.05),('props/clay_pots',84,85,.05),('props/herb_basket',124,84,.05),('flora/bush_berries',164,84,.10),('flora/fern_2',206,86,.05)],
        bestiary=[('flora/mushroom_moon',34,84,.05),('flora/rock_1',78,85,.05),('flora/weed_thistle',120,86,.10),('flora/log',160,85,.05),('flora/mushroom_ember',206,86,.05)],
        people=[('flora/bush_1',30,85,.05),('props/lantern_post',68,85,.10),('props/log_bench',114,85,.05),('props/signpost',160,85,.10),('flora/bush_2',206,86,.05)])
    for n,L in SZ.items():
        c=Image.new('RGBA',(236,92)); g=rng(len(n)); a=np.array(c)
        for k in range(120):
            x,y=int(118+g.normal(0,56)),int(82+g.random()*8); l=int(3+g.random()*8)
            if x>3 and x+l<233: a[y,x:x+l]=(*hx('a4846a' if k%3 else '8a6a5a'),255)
        c=Image.fromarray(a,'RGBA')
        for p,x,y,he in L:
            t=(ASSETS.parent/'scenes'/'world'/'decor'/(p.split('/')[-1]+'.tscn')); f=int((rx.search(r'frame_count = (\d+)',t.read_text()) or [0,1])[1]) if t.exists() else 1; i=Image.open(E/(p+'.png')).convert('RGBA'); f=i.width//32 if 'cauldron' in p else f; i=sepia(i.crop((0,0,i.width//f,i.height)),he); c.paste(i,(x-i.width//2,y-i.height),i)
        a=np.array(c); yy,xx=np.mgrid[0:92,0:236]; r_=np.hypot((xx-118)/122,(yy-60)/62)+(fbm(236,92,16,len(n)+2)-.5)*.3; a[r_>1.0]=0; a[(r_>.93)&((xx+yy)%2==0)]=0; Image.fromarray(a,'RGBA').save(Z/f'sketch_{n}.png')
import re
if __name__=='__main__': bewohner(); skizzen()
