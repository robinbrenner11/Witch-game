"""Verteilt Bäume, Büsche, Laternen und Bauwerke auf der gemalten Landschaft (nach maler.py und objekte.py). Ergebnis: daten/objekte.json"""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'docs'/'art'/'baumstil'))
from stil import *
import cv2, karte as K
M=np.load(Path(__file__).parent/'zwischenstand'/'masken.npz'); S=3.2; X0,Y0,_,_=K.AUSSCHNITT; P=lambda x,y:(int((x-X0)*S),int((y-Y0)*S)); H,W=M['land'].shape
wald,land,see,wand,stufen,garten,wege,platten=[M[k] for k in('wald','land','see','wand','stufen','garten','wege','platten')]
D='res://scenes/world/decor/%s.tscn'; O=[]; weg=np.minimum(wege,platten); weg[stufen]=0
sd=lambda m:cv2.distanceTransform(m.astype(np.uint8),2,5)-cv2.distanceTransform(1-m.astype(np.uint8),2,5)
ws=sd(wald); landd=sd(land&~M['st']&~M['fe']); g=rng(7)
def add(n,x,y,**k): O.append(dict(s=D%n if '/' not in n else n,p=[int(x),int(y)],**k))
nah=lambda A,x,y,d:any((x-a)**2+((y-b)*1.35)**2<d*d for a,b in A)
sperr=np.zeros((H,W),bool); tx,ty=P(*K.BAUM); sperr|=(np.hypot((np.arange(W)-tx)/210.,(np.arange(H)[:,None]-ty+40)/170.)<1)
def verdeckt(x,y,hoch,br):
    """Wie viel Weg, Garten oder Treppe eine Krone verdecken würde."""
    y0,y1,x0,x1=max(0,y-hoch),max(1,y-24),max(0,x-br),min(W,x+br); return ((weg[y0:y1,x0:x1]<-2)|garten[y0:y1,x0:x1]).mean() if y1>y0 else 0
# von Hand: Weiden, Kirschen, Akzente (Kartenpixel)
HAND=[('tree_willow_lake',415,322),('tree_willow_lake',458,320),('tree_willow_lake',578,340),('tree_willow_lake',290,478),('tree_willow_lake',397,520),('tree_willow_lake',664,590),('tree_willow_lake',752,508),('tree_willow_lake',790,494),('tree_willow_lake',576,458),('tree_willow_lake',540,464),('tree_olive',607,468),
 ('tree_olive',450,370),('tree_cherry',372,408),('tree_cherry',262,524),('tree_cherry',628,274),('tree_cherry',632,612),('tree_cherry',760,430),('tree_cherry',436,612),('tree_cherry',560,330),('tree_small_red',880,232),('tree_small_red',330,455),('tree_olive',610,150),('tree_olive',845,520),('tree_olive',372,360),('tree_small_red',365,590),
 ('tree_petrol',800,412),('tree_maple',842,455),('tree_petrol',866,500),('tree_cherry',850,200),('tree_small_red',585,205),('tree_olive',640,350)]
ST=[]
for n,x,y in HAND:
    x,y=P(x,y)
    if 0<x<W and 0<y<H and land[min(y,H-1),x]: add(n,x,y,flip=bool(g.random()<.5)); ST.append((x,y))
# dichter Wald
tief=fbm(W//8,H//8,14,31); N=0
for _ in range(60000):
    x,y=int(g.random()*W),int(g.random()*(H+60)); yy=min(y,H-1)
    if not wald[yy,x] or ws[yy,x]<7 or weg[yy,x]<20 or landd[yy,x]<10 or sperr[yy,x]: continue
    innen=ws[yy,x]>46; d=43 if innen else 37
    if nah(ST,x,y,d): continue
    z=tief[yy//8,x//8]; u=g.random(); v=verdeckt(x,yy,92,40)
    n='tree_fir' if u<.30+.35*(z<.42) else 'tree_petrol' if u<.62 else 'tree_oak' if u<.76 else ('tree_maple' if z>.5 else 'tree_maple_dark') if u<.95 else 'tree_olive'
    if v>.10: n='tree_small_red' if u>.72 else 'bush_2'
    if v>.10 and verdeckt(x,yy,52,24)>.12 and n!='bush_2': n='bush_2'
    if wand[max(0,yy-92):yy-20,x].mean()>.35 and g.random()<.45: n='bush_2'                     # Klippe nicht ganz zuwachsen lassen
    add(n,x,y,flip=bool(g.random()<.5)); ST.append((x,y)); N+=1
print(N,'Waldbäume')
def streue(liste,anz,bed,abst,versuche=9000):
    A=[]; k=0
    for _ in range(versuche):
        x,y=int(g.random()*W),int(g.random()*H)
        if not land[y,x] or landd[y,x]<9 or weg[y,x]<9 or stufen[y,x] or M['beet'][max(0,y-20):y+6,max(0,x-18):x+18].any() or not bed(x,y) or nah(A,x,y,abst) or nah(ST[:len(HAND)],x,y,16): continue
        add(liste[g.integers(len(liste))],x,y,flip=bool(g.random()<.5)); A.append((x,y)); k+=1
        if k>=anz: break
    print(k,liste[0]); return A
streue(['bush_1','bush_2','bush_1','bush_berries','fern_1'],150,lambda x,y:-14<ws[y,x]<16 and not garten[y,x],30)
streue(['fern_1','fern_2','fern_2'],90,lambda x,y:-6<ws[y,x]<60,34)
wiese=lambda x,y:ws[y,x]<-14 and not garten[y,x]
streue(['flowers_moon','flowers_lilac','flowers_blood','flowers_ember','bush_lavender','flowers_moon'],95,wiese,42); streue(['grass_tuft_1','grass_tuft_2','grass_tuft_3','grass_tuft_1'],230,wiese,20,20000)
streue(['rock_1','rock_2','rock_2'],34,lambda x,y:not garten[y,x],90); streue(['mushroom_moon','mushroom_ember'],20,lambda x,y:0<ws[y,x]<30,130); streue(['log','stump'],10,lambda x,y:-10<ws[y,x]<30 and weg[y,x]>24,240)
streue(['flowers_lilac','flowers_blood','bush_lavender','flowers_ember','flowers_moon'],46,lambda x,y:garten[y,x] and weg[y,x]<60 and not M['wm'][y-12:y+4,x-12:x+12].any(),36); streue(['grass_tuft_1','grass_tuft_2'],40,lambda x,y:garten[y,x],26)
# Laternen am Weg (Kartenpixel)
for x,y in[(716,338),(742,338),(700,190),(756,190),(692,222),(764,222),(692,246),(764,246),(612,268),(556,112),(612,128),(300,50),(340,98),(382,90),(504,118),(800,372),(842,398),(902,456),(884,506),(790,566),(690,574),(590,588),(470,586),(382,560),(330,500),(352,452),(400,372),(244,440),(272,440),(900,262),(938,196),(800,312),(655,300)]: 
    x,y=P(x,y); add('lantern_post',x,y)
B=dict(tex=[],lichter=[]); T='res://assets/environment/world/%s.png'
def bild(n,x,y,oy=0,z=None,glow=False,**k): B['tex'].append(dict(t=T%n,g=(T%(n+'_glow')) if glow else '',p=[int(x),int(y)],o=[0,int(oy)],z=z,**k))
bx,by=P(*K.BRUECKE); bild('bruecke_steg',bx,by,8,z=-8); bild('bruecke_front',bx,by+24,16)            # Front: Fuß = Südkante des Stegs

for s_ in(-1,1): add('lantern_post',bx+s_*136,by+30); add('bush_1',bx+s_*134,by+58,flip=s_>0)
x,y=P(407,397); bild('steg',x+66,y+30,0,z=-8)
x,y=P(834,264); bild('gewaechshaus',x,y,-70,glow=True,c=[120,30]); B['lichter']+=[[x,y-30,110,1.0,'ffb566'],[x,y-90,80,.6,'ffb566'],[x,y+16,70,.8,'ffb566']]
x,y=P(728,232); bild('brunnen',x,y+20,-39,glow=True,c=[62,24]); B['lichter'].append([x,y-34,96,1.1,'ffb566'])
x,y=P(728,299); bild('gartenbogen',x,y,-46,glow=True,c2=[34,8]); B['lichter'].append([x,y-66,84,1.0,'ffb566'])
for x,y in[(516,508),(645,474),(498,372),(700,430),(690,505),(588,498)]: x,y=P(x,y); bild('seelaterne',x,y,-8,z=-7,glow=True,schwimmt=True); B['lichter'].append([x,y-6,70,.9,'ffb566'])
x,y=P(407,397); add('lantern_post',x+123,y+7)
O.append(dict(s='res://scenes/world/hollow_tree.tscn',p=[tx,ty],name='HollowTree')); B['tex'].append(dict(t='res://assets/environment/flora/canopy_back.png',g='',p=[tx,ty-70],o=[0,-150],z=None))
for n,x,y in(('cauldron',800,276),('campfire',668,284)): x,y=P(x,y); O.append(dict(s=f'res://scenes/world/{n}.tscn',p=[x,y]))
# Hütte am Südufer
x,y=P(436,566); B['tex'].append(dict(t='res://assets/environment/buildings/moss_hut.png',g='res://assets/environment/buildings/moss_hut_glow.png',p=[x,y],o=[0,-59],z=None,c=[96,40])); B['lichter'].append([x+30,y-40,80,.8,'ffb566'])
# Pflanzen in den Beeten (nur zur Ansicht, nicht erntebar)
art=['lantern_berry','blood_rose','mandrake','ghost_fern','moon_chalice','nightshade']; Pf=[]
for i,(c,r,w,h_) in enumerate(K.BEETE):
    for a in range(c,c+w):
        for b in range(r,r+h_): Pf.append(dict(a=art[i],f=int(g.choice([3,3,2,1])),p=[a*32+16,b*32+24]))
fl=[]; 
for _ in range(400):
    x,y=int(g.random()*W),int(g.random()*H)
    if (see[y,x] or land[y,x]) and ws[y,x]<20 and not nah(fl,x,y,150): fl.append((x,y))
json.dump(dict(objekte=O,bauten=B,pflanzen=Pf,gluehwuermchen=[[int(a),int(b)] for a,b in fl[:40]]),open(Path(__file__).parent/'daten'/'objekte.json','w')); print(len(O),'Objekte',len(fl),'Glühwürmchen')
