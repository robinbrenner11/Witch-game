"""Stellt Bäume, Büsche, Laternen, Bauwerke und Kleinigkeiten auf die gemalte Landschaft (nach maler.py und objekte.py).
Ergebnis: daten/objekte.json und daten/freiflaechen.png (Wege, Beete, Zaun … für den Test).

Alles läuft über setz(): Die ganze Standfläche muss frei sein (Weg, Treppe, Brücke, Steg, Beet, Zaun, Wasser, Wand und
andere Objekte zählen), und die Krone darf nichts verdecken, was man sehen oder benutzen will. Einzige Ausnahme sind
Grashalme am Wegrand. Was nicht passt, rutscht zum nächsten freien Platz oder fällt weg."""
import sys,math,json,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'docs'/'art'/'baumstil'))
from stil import *
import cv2, karte as K
HIER=Path(__file__).parent; M=np.load(HIER/'zwischenstand'/'masken.npz'); S=3.2; X0,Y0,_,_=K.AUSSCHNITT; P=lambda x,y:(int((x-X0)*S),int((y-Y0)*S))
wald,land,see,wand,stufen,garten,wege,platten,allw,beet,steg=[M[k] for k in('wald','land','see','wand','stufen','garten','wege','platten','allw','beet','steg')]; H,W=land.shape
D='res://scenes/world/decor/%s.tscn'; O=[]; ORT=[]; g=rng(7); yy,xx=np.mgrid[0:H,0:W]
sd=lambda m:cv2.distanceTransform(m.astype(np.uint8),2,5)-cv2.distanceTransform(1-m.astype(np.uint8),2,5)
dick=lambda m,r:cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
ws=sd(wald); wegd=cv2.distanceTransform(1-(allw|stufen|steg).astype(np.uint8),2,5); wandd=cv2.distanceTransform(1-wand.astype(np.uint8),2,5); nass=see|M['bach']; ufer=cv2.distanceTransform(1-nass.astype(np.uint8),2,5)
tx,ty=P(*K.BAUM)
# --- was frei bleiben muss
zaun=np.zeros((H,W),np.uint8); Z_=json.load(open(HIER/'daten'/'zaun.json'))['seg']
for i in range(0,len(Z_),4): cv2.line(zaun,tuple(Z_[i:i+2]),tuple(Z_[i+2:i+4]),1,7)
zaun=zaun>0; weg=allw|stufen|steg
bau=np.zeros((H,W),bool)                # Standflächen der Bauwerke
sperr=weg|dick(beet,3)|dick(zaun,3)|~land|M['st']|M['fe']|(M['wm']&~wald); sperr|=np.hypot((xx-tx)/118.,(yy-ty+16)/72.)<1
sicht=weg.copy(); sicht|=beet           # darf keine Krone verdecken
belegt=np.zeros((H,W),bool)
kronen=np.zeros((H,W),bool)            # hinter Baumkronen wächst nichts Sammelbares
# --- Maße der Objekte aus ihren Szenen
MASS={}
def mass(n):
    if n not in MASS:
        t=(ROOT/'scenes'/'world'/'decor'/(n+'.tscn')).read_text(); f=int((re.search(r'frame_count = (\d+)',t) or [0,1])[1]); c=re.search(r'collision_size = Vector2\((\d+), (\d+)',t)
        a=np.array(Image.open(ROOT/re.search(r'path="res://(assets/[^"]+)"',t)[1]).convert('RGBA'))[...,3]>40; a=a[:,:a.shape[1]//f]; fu=np.where(a[-7:].any(0))[0]-a.shape[1]//2
        fuss=(int(fu.min()),int(fu.max())+1); 
        if n.startswith('tree') and c: k=int(c[1])//2+5; fuss=(-k,k)
        MASS[n]=dict(a=a,fuss=fuss,tief=max(6,int(c[2]) if c else 6))
    return MASS[n]
def platz(n,x,y,rand=4,krone=14,wegab=0,frei=None):
    """Passt n mit Fußpunkt (x, y)? Prüft Standfläche und Krone."""
    rand=max(rand,3); m=mass(n); a,b=m['fuss']; x0,x1,y0,y1=x+a-rand,x+b+rand,y-m['tief']-rand//2,y+max(2,rand//2)
    if x0<0 or x1>=W or y0<0: return False
    y1=min(y1,H); yq=min(y,H-1)
    if y>=H+60 or (y0<H and (sperr[y0:y1,x0:x1].any() or belegt[y0:y1,x0:x1].any() or bau[y0:y1,x0:x1].any())): return False
    if frei is not None and not frei(x,yq): return False
    if wegab and wegd[yq,x]<wegab: return False
    if krone is not None:
        al=m['a']; hh,ww=al.shape; ax,ay=x-ww//2,y-hh; X0_,Y0_,X1_,Y1_=max(ax,0),max(ay,0),min(ax+ww,W),min(y,H)
        if Y1_>Y0_ and (sicht[Y0_:Y1_,X0_:X1_]&al[Y0_-ay:Y1_-ay,X0_-ax:X1_-ax]).sum()>krone: return False
    return True
def setz(n,x,y,rand=4,krone=14,**k):
    if not platz(n,x,y,rand,krone,**k): return False
    m=mass(n); a,b=m['fuss']; belegt[max(0,y-m['tief']):max(0,min(y+1,H)),max(0,x+a):x+b]=True; O.append(dict(s=D%n,p=[int(x),int(y)],flip=bool(g.random()<.5))); ORT.append((n,x,y))
    if n.startswith('tree'):
        al=m['a']; hh,ww=al.shape; ax,ay=x-ww//2,y-hh; X0_,Y0_,X1_,Y1_=max(ax,0),max(ay,0),min(ax+ww,W),min(y-6,H)
        if Y1_>Y0_: kronen[Y0_:Y1_,X0_:X1_]|=al[Y0_-ay:Y1_-ay,X0_-ax:X1_-ax]
    return True
def rueck(n,x,y,weit=70,flip=None,**k):
    """Nächster freier Platz rund um (x, y)."""
    for r in range(0,weit+1,3):
        for i in range(max(1,int(r*2.1))):
            a=2*math.pi*i/max(1,int(r*2.1))-1.2; q=int(x+math.cos(a)*r),int(y+math.sin(a)*r*.8)
            if 0<=q[0]<W and 0<=q[1]<H+50 and setz(n,*q,**k):
                if flip is not None: O[-1]['flip']=flip
                return q
    print('kein Platz:',n,x,y); return None
def zeig(n,x,y,oben=0):
    """Dieses Objekt soll keine Krone verdecken."""
    al=mass(n)['a']; hh,ww=al.shape; ax,ay=x-ww//2,y-hh; Y0_=max(ay,0); X0_=max(ax,0); q=al[Y0_-ay:min(y,H)-ay,X0_-ax:min(ax+ww,W)-ax]; sicht[Y0_:Y0_+q.shape[0],X0_:X0_+q.shape[1]]|=q
def ding(n,x,y,flip=False,**k):
    q=rueck(n,x,y,flip=flip,**k); q and zeig(n,*q); return q
# --- Bauwerke
B=dict(tex=[],lichter=[]); T='res://assets/environment/world/%s.png'
def bild(n,x,y,oy=0,z=None,glow=False,pfad=None,**k):
    t=(pfad or T)%n; B['tex'].append(dict(t=t,g=(pfad or T)%(n+'_glow') if glow else '',p=[int(x),int(y)],o=[0,int(oy)],z=z,**k)); im=np.array(Image.open(ROOT/t.replace('res://','')).convert('RGBA'))[...,3]>40; hh,ww=im.shape
    if z is None:
        ax,ay=int(x-ww//2),int(y+oy-hh//2); Y1=min(ay+hh,H); Y0_=max(ay,0); sicht[Y0_:Y1,ax:ax+ww]|=im[Y0_-ay:Y1-ay]
        if 'c' in k: bau[int(y-k['c'][1]):int(y+4),int(x-ww//2+2):int(x+ww//2-2)]=True
licht=lambda *l:B['lichter'].append([int(l[0]),int(l[1]),l[2],l[3],l[4] if len(l)>4 else 'ffb566'])
bx,by=P(*K.BRUECKE); bild('bruecke_steg',bx,by,8,z=-8); bild('bruecke_front',bx,by+24,16)            # Front: Fuß = Südkante des Stegs
stx,sty=P(407,397); bild('steg',stx+66,sty+30,0,z=-8)
x,y=P(834,264); GH=(x,y); bild('gewaechshaus',x,y,-70,glow=True,c=[120,30]); licht(x,y-30,110,1.0); licht(x,y-90,80,.6); licht(x,y+16,70,.8)
x,y=P(728,232); bild('brunnen',x,y+20,-39,glow=True,c=[62,24]); licht(x,y-34,96,1.1)
x,y=P(728,299); bild('gartenbogen',x,y,-46,glow=True,c2=[34,8]); licht(x,y-66,84,1.0); bau[y-10:y+4,x-42:x-24]=True; bau[y-10:y+4,x+24:x+42]=True
for x,y in[(516,508),(645,474),(498,372),(700,430),(690,505),(588,498)]: x,y=P(x,y); bild('seelaterne',x,y,-8,z=-7,glow=True,schwimmt=True); licht(x,y-6,70,.9)
O.append(dict(s='res://scenes/world/hollow_tree.tscn',p=[tx,ty],name='HollowTree')); B['tex'].append(dict(t='res://assets/environment/flora/canopy_back.png',g='',p=[tx,ty-70],o=[0,-150],z=None))
hx_,hy_=P(436,566); bild('moss_hut',hx_,hy_,-59,glow=True,pfad='res://assets/environment/buildings/%s.png',c=[96,40]); licht(hx_+30,hy_-40,80,.8)
sicht[hy_-20:hy_+26,hx_-14:hx_+18]=True
def einzel(n,x,y,w=30,hh=12): O.append(dict(s=f'res://scenes/world/{n}.tscn',p=[x,y])); belegt[y-hh:y+4,x-w//2:x+w//2]=True; sicht[y-34:y+18,x-w//2:x+w//2]=True
# --- Platz für das, was in scenes/world/overworld.tscn von Hand steht (Ausgänge, Sperren, Bewohner, Sammelstellen)
for x,y,w,hh in K.FREI: belegt[max(0,y-hh):y+hh,max(0,x-w):x+w]=True; sicht[max(0,y-hh):y+hh,max(0,x-w):x+w]=True
# --- Der Garten: vier Ecken mit je einer Aufgabe, um die Beete bleibt Platz zum Arbeiten
bx0,by0=1561,742
einzel('campfire',1462,668); ding('log_bench',1466,702); ding('stump',1506,676); ding('woodpile',1470,628)                          # Feuerstelle
einzel('cauldron',1648,680); ding('herb_rack',1650,634); ding('potion_crate',1682,694); ding('herb_basket',1614,664)                     # Kräuterküche
ding('garden_tools',1436,812); ding('wheelbarrow',1476,842,flip=True)                                                                    # Werkzeug zwischen den Beeten
ding('clay_pots',GH[0]+42,GH[1]+15)         # vor dem Gewächshaus
ding('beehives',1150,690)
# --- Kleine Szenen draußen
ding('fishing_spot',stx-16,sty+20,flip=False); q=(stx+92,sty+84); bild('rowboat',*q,-8,z=-7,glow=True,pfad='res://assets/environment/props/%s.png',schwimmt=True); licht(q[0],q[1]-14,64,.8)
ix,iy=P(565,461); ding('moon_stones',ix,iy+10); licht(ix,iy+4,60,.7,'9cc8e8')
ding('log_bench',hx_+92,hy_+6); ding('woodpile',hx_-80,hy_-2); ding('herb_rack',hx_+88,hy_-34); ding('herb_basket',hx_+44,hy_+12)
ding('chopping_block',1100,470); ding('woodpile',1068,436); ding('log',1050,506)                                                         # Holzplatz am Waldrand
ding('log_bench',1240,1842); ding('log_bench',2150,540)                                                                                  # Bänke mit Aussicht
for x,y in((1150,396),(2114,1556),(1478,1140),(816,1868)): ding('signpost',x,y,wegab=6)
# --- Laternen: nur an Kreuzung, Kurve, Treppe, Brücke, Tür
am_weg=lambda x,y:7<=wegd[y,x]<=20
for x,y in[(1506,985),(1616,985),(1500,1122),(1622,1122),(1512,594),(1610,594),(1208,428),(1068,650),(1235,896),(2110,824),(2220,600),(1880,470),(bx-132,by+44),(bx+134,by+44),(150,140),(330,300),(1010,360),
           (stx-70,sty+64),(410,1210),(20,1330),(112,1452),(340,1590),(hx_+10,hy_+46),(742,1900),(1270,1874),(1660,1790),(1784,1230),(1990,1320),(2150,1480),(2060,1590),(1404,1136),(1300,742),(1772,742)]: 
    q=rueck('lantern_post',x,y,60,rand=3,krone=0,frei=am_weg); q and zeig('lantern_post',*q)
# --- Bäume von Hand: Weiden am Ufer, Kirschen als seltene Blickpunkte
for n,x,y in[('tree_willow_lake',900,1440),('tree_willow_lake',1140,1452),('tree_willow_lake',690,1010),('tree_willow_lake',1102,1100),('tree_willow_lake',440,1200),('tree_willow_lake',480,1680),('tree_willow_lake',1690,1560),('tree_willow_lake',1420,1900),('tree_willow_lake',1010,1910),
 ('tree_cherry',1130,560),('tree_cherry',2060,620),('tree_cherry',250,1480),('tree_cherry',1890,1660),('tree_cherry',640,1960),('tree_dead',90,1600),('tree_elder',560,740),('tree_small_red',1360,1180),('tree_olive',1180,1160)]:
    rueck(n,x,y,90,krone=30)
# --- Lichtungen
for x,y,r,art in K.LICHTUNGEN:
    x,y=P(x,y)
    if art=='ring': belegt[y-14:y+34,x-40:x+40]=True; sicht[y-30:y+34,x-40:x+40]=True                     # hier steht der Hexenring (overworld.tscn)
    if art=='totholz': ding('log',x,y+6); [rueck('mushroom_ember',x+a,y+b,30) for a,b in((-30,16),(22,20),(38,4))]
    if art=='stumpf': ding('stump',x,y+4); [rueck('mushroom_moon',x+a,y+b,30) for a,b in((-26,8),(18,14))]
    if art=='pilze': [rueck('mushroom_moon',x+a,y+b,30) for a,b in((-16,0),(8,10),(24,-8),(-2,-16))]
    if art=='monde': [rueck('flowers_moon',x+a,y+b,24) for a,b in((-26,2),(6,12),(30,-4),(0,-16),(-8,24))]
# --- Wald: innen dicht und hoch, dann kleinere Bäume, dann Büsche und Farn. Je Fleck ein bis zwei Arten.
FLECK=[]
for i in range(-1,W//230+2):
    for j in range(-1,H//190+2): FLECK.append((i*230+g.random()*170,j*190+g.random()*150))
FP=np.array(FLECK); ART=[]
for x,y in FLECK:
    xi,yi=int(np.clip(x,0,W-1)),int(np.clip(y,0,H-1)); b=math.hypot((x-tx)/1.25,y-ty)
    if b<470: ART.append(('tree_maple_dark','tree_maple','tree_small_red'))
    elif wandd[yi,xi]<90 or y<60: ART.append(('tree_fir','tree_petrol','tree_olive'))
    else: ART.append([('tree_oak','tree_maple','tree_olive'),('tree_petrol','tree_oak','tree_olive'),('tree_maple_dark','tree_oak','tree_small_red'),('tree_petrol','tree_fir','tree_olive'),('tree_oak','tree_olive','tree_olive'),('tree_maple','tree_maple_dark','tree_small_red'),('tree_fir','tree_fir','tree_petrol')][g.integers(7)])
wx,wy=(fbm(W//8+1,H//8+9,12,91)-.5)*150,(fbm(W//8+1,H//8+9,12,95)-.5)*150
def fleck(x,y): a,b=min(x//8,W//8),min(y//8,H//8+8); return ART[int(np.argmin((FP[:,0]-x-wx[b,a])**2+((FP[:,1]-y-wy[b,a])*1.2)**2))]
RASTER={}
def nah(x,y,d):
    for i in range(int(x)//64-1,int(x)//64+2):
        for j in range(int(y)//64-1,int(y)//64+2):
            for a,b in RASTER.get((i,j),()):
                if (x-a)**2+((y-b)*1.4)**2<d*d: return True
    return False
def merk(x,y): RASTER.setdefault((int(x)//64,int(y)//64),[]).append((x,y))
for n,x,y in ORT:
    if n.startswith('tree'): merk(x,y)
baumtabu=np.hypot((xx-tx)/215.,(yy-ty+50)/176.)<1; z=dict(gross=0,klein=0,busch=0)
for lauf,(lo,hi_,abst,n_) in enumerate(((44,9999,41,26000),(12,60,37,16000))):
    for _ in range(n_):
        x,y=int(g.random()*W),int(g.random()*(H+56)); q=min(y,H-1); t=ws[q,x]
        if not lo<=t<hi_ or baumtabu[q,x] or nah(x,y,abst+(4 if t>120 else 0)): continue
        a=fleck(x,y); wahl=[a[0] if g.random()<.74 else a[1],a[2]] if lauf==0 else [a[2]]
        if wand[max(0,q-96):max(1,q-24),x].mean()>.35 and g.random()<.55: wahl=[]                       # Klippe nicht zuwachsen lassen
        for n in wahl:
            if setz(n,x,y,3,10): merk(x,y); z['gross' if n==a[0] or n==a[1] else 'klein']+=1; break
buschig=fbm(W//8+1,H//8+1,7,101)
for _ in range(26000):                                      # Unterholz: Büsche in Gruppen am Rand, Farn im Schatten
    x,y=int(g.random()*W),int(g.random()*H); t=ws[y,x]
    if not -12<t<46 or buschig[y//8,x//8]<.44+(.10 if t>22 else 0) or garten[y,x]: continue
    a=fleck(x,y); n=('fern_1','fern_2')[g.integers(2)] if t>14 or buschig[y//8,x//8]<.52 else ('bush_2','bush_1','bush_1','bush_berries')[g.integers(4)]
    if setz(n,x,y,2,8): z['busch']+=1
print(z)
# --- Weiden und Steine am Ufer, Geröll an den Klippen
def gruppe(liste,x,y,anz,weit,**k):
    c=0
    for _ in range(anz*8):
        r=weit*abs(g.normal(0,.55)); a=g.random()*6.28; q=int(x+math.cos(a)*r*1.3),int(y+math.sin(a)*r*.8)
        if 8<q[0]<W-8 and 12<q[1]<H and setz(liste[g.integers(len(liste))],*q,**k): c+=1
        if c>=anz: break
    return c
def suche(bed,anz,abst,versuche=30000):
    A=[]
    for _ in range(versuche):
        x,y=int(g.random()*W),int(20+g.random()*(H-20))
        if bed(x,y) and all((x-a)**2+(y-b)**2>abst*abst for a,b in A): A.append((x,y))
        if len(A)>=anz: break
    return A
for x,y in suche(lambda x,y:land[y,x] and not garten[y,x] and (12<ufer[y,x]<26 or (wandd[y,x]<30 and ws[y,x]<10)),22,150): gruppe(['rock_1','rock_2','rock_2'],x,y,3,18,rand=1)
for x,y in suche(lambda x,y:land[y,x] and not garten[y,x] and wandd[y,x]<46 and ws[y,x]<30,10,170): gruppe(['fern_1','fern_2'],x,y,4,30,rand=1)
# Pilze an Stämmen
st=[(x,y) for n,x,y in ORT if n.startswith('tree') and wegd[min(y,H-1),x]<110 and y<H-10]; g.shuffle(st); c=0
for x,y in st:
    if c>=16: break
    if any((x-a)**2+(y-b)**2<150**2 for n,a,b in ORT if n.startswith('mushroom')): continue
    s_=1 if g.random()<.5 else -1; c+=rueck('mushroom_moon' if g.random()<.6 else 'mushroom_ember',int(x+s_*24),int(y+7),16,rand=1) is not None
# --- Wiese: Blumen in Flecken einer Art, dazwischen Ruhe
wiese=lambda x,y:land[y,x] and ws[y,x]<-16 and not garten[y,x] and wegd[y,x]>14 and not baumtabu[y,x]
for i,(x,y) in enumerate(suche(wiese,17,215)):
    art='flowers_moon' if ufer[y,x]<110 else 'flowers_blood' if math.hypot(x-tx,y-ty)<520 else ['flowers_lilac','bush_lavender','flowers_ember','flowers_lilac'][i%4]; gruppe([art],x,y,int(5+g.integers(5)),34,rand=0)
# Garten: Rabatten innen am Zaun und am Fuß des Baums, nichts zwischen den Beeten
zx,zy=P(*K.ZAUN[:2]); za,zb=K.ZAUN[2]*S,K.ZAUN[3]*S
for a0,a1,art in((18,44,'flowers_lilac'),(50,72,'flowers_moon'),(112,128,'bush_lavender'),(134,166,'flowers_blood')):
    for a in range(a0,a1,4): 
        if g.random()<.86: r=.90+.03*g.random(); setz(art,int(zx+math.cos(math.radians(a))*za*r),int(zy+math.sin(math.radians(a))*zb*r),0,30)
for x,y,art in((1500,560,'bush_lavender'),(1478,548,'bush_lavender'),(1624,560,'flowers_moon'),(1650,550,'flowers_moon'),(1600,892,'flowers_blood'),(1520,900,'flowers_blood')): rueck(art,x,y,20,rand=1)
# Gras: einzelne Büschel in Gruppen, dazu Halme am Wegrand (die einzige Ausnahme vom Abstand)
for x,y in suche(lambda x,y:land[y,x] and ws[y,x]<0 and wegd[y,x]>16 and not garten[y,x],34,110): gruppe(['grass_tuft_1','grass_tuft_2','grass_tuft_3'],x,y,int(3+g.integers(3)),24,rand=0)
A=[]
for _ in range(40000):
    x,y=int(8+g.random()*(W-16)),int(14+g.random()*(H-14)); d=min(wege[y,x],platten[y,x])
    if 0<d<7 and land[y,x] and not (stufen|steg|belegt|zaun|bau)[y-4:y+2,x-6:x+7].any() and not allw[y,x] and all((x-a)**2+(y-b)**2>34*34 for a,b in A) and buschig[y//8,x//8]>.5:
        A.append((x,y)); O.append(dict(s=D%('grass_tuft_%d'%(1+g.integers(3))),p=[x,y],flip=bool(g.random()<.5)))
    if len(A)>110: break
print(len(A),'Halme am Wegrand')
# --- Glühwürmchen in Gruppen: Lichtungen, Blumenflecken, Ufer
fl=[]; orte=[P(x,y) for x,y,_,_ in K.LICHTUNGEN]+[(ix,iy),(1090,560),(2060,640),(300,1500),(1880,1640),(700,1920),(1290,1130)]
for x,y in orte:
    for _ in range(3): q=x+g.normal(0,34),y+g.normal(0,22)-10; (0<q[0]<W and 0<q[1]<H) and fl.append(q)
# --- Nebel: Mitten der Schwaden, weit genug vom Ufer (hinter Klippe und Wasserfall keine)
see_d=cv2.distanceTransform(see.astype(np.uint8),2,5); nebel=suche(lambda x,y:see_d[y,x]>34 and y>1080,13,170)
json.dump(dict(nebel=[[int(a),int(b)] for a,b in nebel],objekte=O,bauten=B,beete=K.BEETE,gluehwuermchen=[[int(a),int(b)] for a,b in fl]),open(HIER/'daten'/'objekte.json','w')); print(len(O),'Objekte',len(fl),'Glühwürmchen')
# Freiflächen für tests/test_oberwelt.gd: 255 = hier darf nichts stehen (Weg, Treppe, Brücke, Steg, Beet), 128 = Zaun
F=np.zeros((H,W),np.uint8); F[zaun]=128; F[weg|beet]=255; Image.fromarray(F[::2,::2]).save(HIER/'daten'/'freiflaechen.png')

# Wo Sammelbares wachsen darf (Level.growth_map): Land, zu Fuß erreichbar, nicht auf Wegen, Beeten, Objekten oder hinter Kronen
frei=~M['fest']; fuss_=cv2.erode(frei.astype(np.uint8),np.ones((9,17))); _,lab=cv2.connectedComponents(fuss_); da=cv2.dilate((lab==lab[900,1561]).astype(np.uint8),np.ones((9,17)))>0
insel=M['insel']&frei; wachs=(da|insel)&land&~dick(weg,6)&~dick(beet,8)&~dick(zaun,4)&~bau&~dick(belegt,9)&~kronen&~sicht; Image.fromarray((wachs[::2,::2]*255).astype(np.uint8)).save(ROOT/'data'/'world'/'oberwelt_wachsen.png'); print('Fläche zum Wachsen',round(float(wachs.mean()),3))
