"""Die Hand der Hexe (Hexenstärke), Handrücken der rechten Hand, 80x112 Pixel.
Aufbau: anatomischer Umriss in 8-facher Größe -> Höhenbild (Finger wachsen ohne Naht aus der Hand) -> Licht oben links -> vier Hauttöne
in ruhigen Flächen -> Rasterung auf 80x112 -> Kontur nach Lichtseite, Kerzenlicht-Kante, Falten, Nägel, Schmuck, Ärmel von Hand gesetzt.
Aufruf: python docs/art/baumstil/hexenhand.py <ziel.png>   (Stufe 1; Stufen 2-6 erst nach Robins Okay)"""
import sys,math
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, label
Q=8; W,H=80,112
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4))
HAUT=[hx(c) for c in('4a2527','6b392d','8c5238','ab6e48')]; KERZE=hx('ffb566'); AUSSEN=hx('1a0e21'); AUSSEN_HELL=hx('3f1d24')
GOLD=dict(d=hx('5e3a24'),b=hx('9c6834'),g=hx('d9a441'),h=KERZE,w=hx('fff2cc')); MAG=dict(d=hx('6a1c48'),m=hx('c2307a'),h=hx('ff8fd0')); NAGEL=dict(d=hx('120b1a'),m=hx('241a34'),h=hx('4a3a62'),g=hx('e8dcf4'))
# Gelenke: Wurzel (im Handrücken) -> Grundgelenk -> Mittelgelenk -> Endgelenk -> Kuppe; darunter halbe Breiten
FINGER=dict(
 zeige=([(36.4,64),(33.8,52.5),(29.6,37),(27.6,27),(27.9,19)],[4.2,3.95,3.3,2.8,1.95]),
 mittel=([(41.6,63),(41.4,49.5),(40.0,31.5),(39.7,21),(40.6,13)],[4.3,4.05,3.45,2.95,2.0]),
 ring=([(46.4,64),(48.4,51.4),(49.4,34.6),(49.4,24.8),(48.9,17.2)],[4.1,3.85,3.25,2.75,1.9]),
 klein=([(50.4,68),(54.4,57.5),(59.0,45),(60.3,37.2),(59.6,30.4)],[3.8,3.35,2.7,2.3,1.6]))
DAUMEN=([(37.5,83),(29.8,74.5),(22.0,66.5),(17.0,58.6),(16.3,51)],[5.6,5.3,3.9,3.3,2.1])
HANDR=[(30.2,51.5),(29.6,58),(29.6,65),(30.4,72),(32,79),(33.8,85.5),(34.6,91),(34.4,106),(52.4,106),(51.8,91),(52,85.5),(54,78),(56.4,70),(57.6,63),(57,57.6),(54,54),(49,50),(41.6,47.6),(34.6,49.4)]
def cat(P,n=40,zu=False):
    P=[np.array(p,float) for p in P]; N=len(P); o=[]
    for i in range(N if zu else N-1):
        a,p,q,d=(P[(i-1)%N],P[i],P[(i+1)%N],P[(i+2)%N]) if zu else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N-1)])
        for t in np.arange(n)/n: o.append(.5*(2*p+(q-a)*t+(2*a-5*p+4*q-d)*t*t+(3*p-a-3*q+d)*t**3))
    return np.array(o+([] if zu else [P[-1]]))
yy,xx=np.mgrid[0:H*Q,0:W*Q]; XX,YY=(xx+.5)/Q,(yy+.5)/Q
def rohr(P,w):
    """Abstand zur Außenhaut eines sich verjüngenden Gliedes (negativ = innen)."""
    K=cat(P,24); L=np.linspace(0,len(w)-1,len(K)); ww=np.interp(L,range(len(w)),w); d=np.full(XX.shape,1e9)
    for (x,y),r in zip(K,ww): d=np.minimum(d,np.hypot(XX-x,YY-y)-r)
    return d
def flaeche(P):
    from PIL import ImageDraw
    K=cat(P,16,True); im=Image.new('1',(W*Q,H*Q)); ImageDraw.Draw(im).polygon([(x*Q,y*Q) for x,y in K],fill=1); m=np.array(im); return np.where(m,-edt(m),edt(~m))/Q
def weich(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)      # weiche Vereinigung: natürliche Schwimmhaut statt Naht
def buckel(x,y,s,h): return h*np.exp(-((XX-x)**2+(YY-y)**2)/(2*s*s))
def grat(a,b,s,h):
    (x0,y0),(x1,y1)=a,b; dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy; t=np.clip(((XX-x0)*dx+(YY-y0)*dy)/L,0,1); return h*(1-t*.75)*np.exp(-((XX-x0-t*dx)**2+(YY-y0-t*dy)**2)/(2*s*s))
# Stellen, an denen das Kerzenlicht die Haut streift: Kuppen, Mittelgelenke, Daumen, Handkante
LICHT=[(27,21,4),(28,37,4.5),(39,14,4),(37,32,4.5),(46,18,3.5),(46.5,35,3),(57.5,32,3),(55.5,46,3.5),(14.5,53,4.5),(30,57,3.5)]
def modell():
    d=flaeche(HANDR)
    for n in('klein','ring','zeige','mittel'): d=weich(d,rohr(*FINGER[n]),1.5)
    d=weich(d,rohr(*DAUMEN),2.6); m=d<0; t=np.minimum(edt(m)/Q,5.2)/5.2; z=np.sqrt(1-(1-t)**2)*3.5
    G=[(33.9,52.6),(41.4,49.8),(48.2,51.6),(54.2,57.4)]
    for x,y in G: z=z+buckel(x,y,2.5,1.15)                                           # Knöchel
    for (x,y),(u,v) in zip(zip(G,G[1:]),[(0,0)]*3): z=z-buckel((x[0]+y[0])/2,(x[1]+y[1])/2+2.2,2.0,.75)   # Mulden dazwischen
    for g,e in zip(G,((39.4,84),(41.8,85),(44.4,85),(47,84))): z=z+grat((g[0],g[1]+3),e,.95,.75)              # Strecksehnen
    z=z+buckel(28.6,74,4.0,.9)-grat((31.4,64),(34.5,80),1.2,.6)                     # Daumenballen und die Mulde davor
    for n,k in(('zeige',.5),('mittel',.5),('ring',.5),('klein',.4)): x,y=FINGER[n][0][2]; z=z+buckel(x,y,2.1,k)      # Mittelgelenke
    x,y=DAUMEN[0][2]; z=z+buckel(x,y,2.4,.5); z=gf(z,Q*.75); gy,gx=np.gradient(z,1/Q); N=np.sqrt(gx*gx+gy*gy+1); l=(.50*gx+.56*gy+.66)/N
    l=l-.10*np.clip((XX-42)/20,-.6,1)-.09*np.clip((YY-62)/28,0,1); return m,l
def raster(m,l):
    c=m.reshape(H,Q,W,Q).mean((1,3)); a=c>=.5; s=(l*m).reshape(H,Q,W,Q).sum((1,3))/np.maximum(m.reshape(H,Q,W,Q).sum((1,3)),1); ton=np.digitize(s,[.34,.53,.74])
    from collections import Counter
    for _ in range(2):                                                             # Mehrheit im 3x3-Feld: nimmt Sägezähne an den Tongrenzen weg
        neu=ton.copy()
        for y,x in np.argwhere(a):
            c_=Counter(ton[j,i] for j in range(y-1,y+2) for i in range(x-1,x+2) if 0<=j<H and 0<=i<W and a[j,i]).most_common(1)[0]
            if c_[1]>=5: neu[y,x]=c_[0]
        ton=neu
    for _ in range(3):                                                             # Einzelpixel glätten: ruhige Flächen statt Rauschen
        neu=ton.copy()
        for y in range(1,H-1):
            for x in range(1,W-1):
                if a[y,x]:
                    nb=[ton[y+j,x+i] for i,j in((1,0),(-1,0),(0,1),(0,-1)) if a[y+j,x+i]]
                    if nb and sum(q==ton[y,x] for q in nb)<=1 and len(nb)>=3: neu[y,x]=max(set(nb),key=nb.count)
        ton=neu
    return a,ton,s
class Bild:
    def __init__(s): s.a=np.zeros((H,W,4),np.uint8)
    def p(s,x,y,c):
        if 0<=x<W and 0<=y<H: s.a[int(y),int(x)]=(*c,255)
def basis():
    m,l=modell(); a,ton,s=raster(m,l); b=Bild()
    for y,x in np.argwhere(a): b.p(x,y,HAUT[ton[y,x]])
    aus=~a&(np.roll(a,1,0)|np.roll(a,-1,0)|np.roll(a,1,1)|np.roll(a,-1,1))
    for y,x in np.argwhere(aus):                                                    # Kontur: im Licht aufgehellt, im Schatten Aubergine
        licht=(x+1<W and a[y,x+1]) or (y+1<H and a[y+1,x]); dunkel=(x>0 and a[y,x-1]) or (y>0 and a[y-1,x]); b.p(x,y,AUSSEN_HELL if licht and not dunkel else AUSSEN)
    for y,x in np.argwhere(a):                                                      # Kerzenlicht: feine Kante, nur wo die Haut wirklich zum Licht zeigt
        if not a[y,x-1] and not a[y-1,x-1] and ton[y,x]==3 and any(np.hypot(x-gx,y-gy)<r for gx,gy,r in LICHT): b.p(x,y,KERZE)
    return b,a,ton
AERMEL=[hx(c) for c in('1c0d26','35184a','552766','7c3f8a')]
def spitze(n): P=DAUMEN[0] if n=='daumen' else FINGER[n][0]; a,b=np.array(P[-2],float),np.array(P[-1],float); return b,(b-a)/np.hypot(*(b-a))
def nagel(b,n,lang,breit):
    """Mandelförmig, spitz zulaufend; Nagelbett sitzt auf der Kuppe. Ein einziger Glanzpunkt."""
    t,d=spitze(n); X,Y=XX-t[0],YY-t[1]; q=X*d[0]+Y*d[1]+2.6; j=-X*d[1]+Y*d[0]; L=lang+2.6; u=np.clip(q/L,0,1); w=breit*np.where(u<.42,np.sqrt(np.clip(1-((.42-u)/.42)**2*.55,0,1)),np.clip(1-(u-.42)/.58,0,1)**.78); m=(q>=0)&(q<=L)&(np.abs(j)<=w)
    a=m.reshape(H,Q,W,Q).mean((1,3))>=.5; r=lambda F:F.reshape(H,Q,W,Q).mean((1,3)); jj,qq=r(j),r(q)
    aus=~a&(np.roll(a,1,0)|np.roll(a,-1,0)|np.roll(a,1,1)|np.roll(a,-1,1))
    for y,x in np.argwhere(aus): 
        if b.a[y,x,3]==0: b.p(x,y,AUSSEN)
        elif qq[y,x]<.6: b.p(x,y,HAUT[1])                                           # Nagelbett: weicher Schatten statt schwarzer Linie
    for y,x in np.argwhere(a): b.p(x,y,NAGEL['h'] if jj[y,x]<-breit*.35 and qq[y,x]<L*.72 else NAGEL['d'] if jj[y,x]>breit*.30 else NAGEL['m'])
    k=np.argwhere(a); z=min(k,key=lambda v:abs(qq[v[0],v[1]]-L*.40)+abs(jj[v[0],v[1]]+breit*.30)); b.p(z[1],z[0],NAGEL['g']); a[z[0]-1,z[1]] and b.p(z[1],z[0]-1,NAGEL['g'])
def reif(b,a,yb,x0,x1,tief,dick=2,schatten=True):
    """Reif als ovaler Bogen um Finger oder Gelenk, zur Betrachterin hin nach unten gewölbt."""
    n=x1-x0
    for x in range(x0,x1+1):
        u=(x-x0)/n*2-1; y=int(round(yb+tief*math.sqrt(max(0,1-u*u*.96)))); c='b' if u<-.82 else 'h' if u<-.45 else 'w' if u<-.28 and dick>1 else 'g' if u<.30 else 'b' if u<.74 else 'd'
        for k in range(dick): b.p(x,y+k,GOLD[c if k==0 else {'w':'h','h':'g','g':'b','b':'d','d':'d'}[c]])
        if schatten and a[min(y+dick,H-1),x]: b.p(x,y+dick,HAUT[0])
        if not a[y,x] or x in(x0,x1): (b.a[y-1,x,3]==0) and b.p(x,y-1,AUSSEN); (b.a[y+dick,x,3]==0) and b.p(x,y+dick,AUSSEN)
def edelstein(b,x,y,gross=True):
    for i,j,c in((0,0,'h'),(1,0,'m'),(2,0,'d'),(0,1,'m'),(1,1,'m'),(2,1,'d'),(0,2,'m'),(1,2,'d'),(2,2,'d')) if gross else ((0,0,'h'),(1,0,'m'),(0,1,'m'),(1,1,'d')): b.p(x+i,y+j,MAG[c])
def falten(b,a,ton):
    """Gelenkfalten: zarte, unterbrochene Querstriche im mittleren Schattenton."""
    for x,y,mu in((28,37,'##.#'),(26,26,'#.#'),(38,32,'##.##'),(38,20,'#.##'),(47,35,'#.##'),(47,24,'##.'),(57,44,'#.#'),(58,37,'##'),(19,65,'##.#'),(15,57,'#.#')):
        for i,c in enumerate(mu):
            if c=='#' and a[y,x+i] and ton[y,x+i]>=1: b.p(x+i,y,HAUT[ton[y,x+i]-1])
def sehnen(b,a,ton):
    """Strecksehnen: leise Grate vom Knöchel zum Handgelenk, links Licht, rechts der nächstdunklere Ton, unterbrochen."""
    for P,mu in(([(35,57),(37,66),(39,76)],'.#######'),([(42,55),(42.4,66),(42.6,78)],'..###########'),([(48,57),(46.6,67),(45,78)],'...#######')):
        K=cat(P,30)
        for y in range(int(P[0][1]),int(P[-1][1])):
            x=int(round(np.interp(y,K[:,1],K[:,0]))); i=y-int(P[0][1])
            if i<len(mu) and mu[i]=='#': ton[y,x]<3 and i<7 and b.p(x,y,HAUT[ton[y,x]+1]); ton[y,x+1]>0 and b.p(x+1,y,HAUT[ton[y,x+1]-1])
def aermel_hinten(b):
    for y in range(92,102):
        for x in range(26,61):
            if ((x+.5-43.4)/12.4)**2+((y+.5-97)/3.6)**2<=1: b.p(x,y,AERMEL[0] if ((x+.5-43.4)/11.4)**2+((y+.5-97)/2.7)**2<=1 else GOLD['b'] if y<96 else GOLD['d'])
    for x in range(31,56): y=int(round(97-3.6*math.sqrt(max(0,1-((x+.5-43.4)/12.4)**2)))); b.p(x,y-1,AUSSEN) if b.a[y-1,x,3]==0 else None
def aermel_vorn(b):
    vorn=lambda x:97+3.8*math.sqrt(max(0,1-((x+.5-43.4)/12.6)**2)); li=lambda y:31-10.5*(max(y-98,0)/14)**.85; re=lambda y:55.8+11.5*(max(y-98,0)/14)**.80
    FA=[(-.78,.10,1),(-.50,.09,0),(-.20,.13,1),(.12,.08,0),(.40,.12,1),(.70,.10,0)]              # Falten: Lage, Breite, Grat oder Tal
    for y in range(98,H):
        l,r=li(y),re(y)
        for x in range(int(l),int(r)+1):
            if y<vorn(x) : continue
            u=(x-l)/(r-l)*2-1; d=y-vorn(x); v=1.35-.9*u+.25*(u<-.55)
            for p,w,g in FA: e=(u-p*(1+.10*math.sin(y*.21)))/w; v+=(.95 if g else -1.05)*math.exp(-e*e)*min(1,.35+d/9)
            v-=.55 if d<4.2 else 0; b.p(x,y,AERMEL[int(np.clip(round(v),0,3))])
        for x in(int(l)-1,int(r)+1): b.p(x,y,AUSSEN)
    for x in range(31,56):                                                          # Goldborte: folgt dem Bogen der Öffnung
        u=(x-31)/24*2-1; y=int(vorn(x)); c='b' if u<-.86 else 'g' if u<-.6 else 'h' if u<-.2 else 'g' if u<.35 else 'b' if u<.8 else 'd'; dn={'h':'g','g':'b','b':'d','d':'d'}
        b.p(x,y,GOLD[c]); b.p(x,y+1,GOLD[dn[c]] if x%4 else GOLD[c]); b.p(x,y+2,GOLD['d']); 
        if b.a[y-1,x,3] and tuple(b.a[y-1,x,:3])!=AUSSEN: b.p(x,y-1,AUSSEN if u>.1 else HAUT[0])
def stufe1():
    hand,a,ton=basis(); b=Bild(); aermel_hinten(b); k=hand.a[...,3]>0; b.a[k]=hand.a[k]; falten(b,a,ton); sehnen(b,a,ton)
    for n,l,w in(('zeige',8.6,2.0),('mittel',9.4,2.05),('ring',8.6,1.95),('klein',7.4,1.7),('daumen',7.6,2.2)): nagel(b,n,l,w)
    for x,y in((33,51),(41,48),(48,50),(54,56)): b.p(x,y,GOLD['h']); b.p(x+1,y,GOLD['g']); b.p(x,y+1,GOLD['g']); b.p(x+1,y+1,GOLD['d']); b.p(x,y+2,HAUT[1]); b.p(x+1,y+2,HAUT[0])
    z=np.where(a[41,44:56])[0]+44; reif(b,a,40.0,int(z.min()),int(z.max()),1.5); edelstein(b,int(z.min())+2,40)
    for yb,tief,dk in((86.6,2.4,2),(90.6,2.6,2)): z=np.where(a[91])[0]; e=1 if yb<88 else 0; reif(b,a,yb,int(z.min())-1-e,int(z.max())+1+e,tief,dk)
    edelstein(b,41,88); aermel_vorn(b); return b
if __name__=='__main__':
    b=stufe1(); Image.fromarray(b.a,'RGBA').save(sys.argv[1])
