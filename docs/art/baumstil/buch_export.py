"""Grimoire fürs Spiel: Buch, Lesezeichen, Umblättern, Herbarbogen, Plätze, Einband klein.
Aufruf: python docs/art/baumstil/buch_export.py   schreibt assets/ui/grimoire/*.png (alles 1x, das Buch liegt auf 640x360)."""
from skilltree import *
Z=ASSETS/'ui'/'grimoire'; Z.mkdir(exist_ok=True)
def frei(fn,w,hh):
    """Zeichnung mit echten Halbschatten freistellen: einmal auf hellem, einmal auf dunklem Grund malen, daraus Deckkraft rechnen."""
    B=[]
    for g in(200,100):
        b=Bild(w,hh); b.a[:]=(g,g,g,255); fn(b); B.append(b.a[...,:3].astype(float))
    al=np.clip(1-(B[0]-B[1]).mean(-1)/100,0,1); c=(B[0]-200*(1-al[...,None]))/np.maximum(al[...,None],1e-3); al[al<.03]=0; al[al>.97]=1
    o=np.zeros((hh,w,4),np.uint8); o[...,:3]=np.clip(c,0,255); o[...,3]=np.round(al*255); o[al==0]=0; return o
def spar(a,n): Image.fromarray(a,'RGBA').save(Z/(n+'.png'))
def grund():
    for i,d in enumerate((3,5,7)): spar(buch('nacht',None,(),False,d).a,f'book_{i+1}')
def reiter():
    """Eine Reihe je Kapitel, drei Spalten: normal, aktiv, versiegelt. Feld 50x28, Band beginnt 4 px unter dem Rand, rechts bündig."""
    A=np.zeros((28*12,150,4),np.uint8)
    for i,k in enumerate(KAP):
        for s,(akt,zu_) in enumerate(((False,False),(True,False),(False,True))):
            def f(b): b.x=b.x; lesezeichen(b,24,4,k,akt,zu_,i+3)
            A[i*28:i*28+28,s*50:s*50+50]=frei(f,50,28)
    spar(A,'tabs')
def bogen(): spar(frei(lambda b:fotoecken(b,4,4,172,226),182,236),'sheet')
def tuschekreis(b,cx,cy,r,c,seed,dick=.62,luecke=.0):
    an=np.arctan2(b.y+.5-cy,b.x+.5-cx); D=np.hypot(b.x+.5-cx,b.y+.5-cy); w=.38*np.sin(an*2+seed)+.16*np.sin(an*5+seed*2); m=(np.abs(D+w-r)<dick)&(np.sin(an*3+seed*1.7)>-1+luecke); b.a[m]=(*hx(c),255); return D+w<r
def plaetze():
    """28x28: leer, normal, überfahren, gewählt."""
    A=np.zeros((28,28*4,4),np.uint8)
    def leer(b): tuschekreis(b,14,14,12,'b0947a',1,.55,.9)
    def norm(b): b.dunkel(tuschekreis(b,14,14,12.2,'6a5058',2),(.95,.915,.89)); tuschekreis(b,14,14,12.2,'6a5058',2)
    def hov(b): b.dunkel(tuschekreis(b,14,14,12.6,'9c6834',3),(.97,.94,.90)); tuschekreis(b,14,14,12.6,'9c6834',3,.9)
    def gew(b):
        D=np.hypot(b.x+.5-14,b.y+.5-14); m=D<12.9; t=b.a[m,:3].astype(float); b.a[m,:3]=(t*.55+np.array([255,226,160])*.45).astype(np.uint8); m=np.abs(D-12.4)<1.1; b.set(m,'messing',.62-.36*((b.x-14)+(b.y-14))/25); b.a[np.abs(D-13.6)<.45]=(*hx('5e3a24'),255); b.a[(np.abs(D-12.4)<.8)&(b.x<8)&(b.y<9)]=(*hx('fff2cc'),255)
    for i,f in enumerate((leer,norm,hov,gew)): A[:,i*28:i*28+28]=frei(f,28,28)
    spar(A,'slots')
def umblaettern():
    """Sechs Bilder: Die Seite hebt sich rechts, steht in der Mitte fast senkrecht und legt sich links hin."""
    F=[]
    for th in(18,46,74,106,134,162):
        t=math.radians(th); w=298*math.cos(t); hub=20*math.sin(t)
        def f(b):
            x0=314; x1=x0+w; u=(b.x+.5-x0)/w; ok=(u>=0)&(u<=1); bauch=np.sin(np.pi*np.clip(u,0,1))*7*math.sin(t); oben=12-hub*np.clip(u,0,1)**1.4-bauch*.5; unten=338+hub*.55*np.clip(u,0,1)**1.4-bauch
            # Schlagschatten auf der Seite darunter
            sw=40*math.sin(t)+14; s=(b.y>14)&(b.y<336)&(((b.x>=x1)&(b.x<min(x1+sw,613))) if w>0 else ((b.x<=x1)&(b.x>max(x1-sw,15)))); q=np.abs(b.x-x1)/sw; b.dunkel(s&(q<.45),(.74,.68,.72)); b.dunkel(s&(q>=.45),(.87,.83,.84))
            m=ok&(b.y>=oben)&(b.y<=unten); n=fbm(b.w,b.h,40,77); fa=fbm(b.w,b.h,14,78,sy=1.3)
            licht=.92-.30*math.sin(t)*(1 if w<0 else .55)+(n-.5)*.14+(fa-.5)*.08; v=licht-.26*np.exp(-u*9)-.16*np.clip((u-.86)/.14,0,1)*math.sin(t)+.10*np.sin(np.pi*np.clip(u,0,1))*math.sin(t)
            b.set(m,'perg',np.clip(v,0,.99)); k=m&((b.y-oben<1)|(unten-b.y<1)|(np.abs(b.x-x1)<1.5)); b.set(k,'perg',.42)
            for i in range(11):                                # blasse Zeilen, damit es eine beschriebene Seite ist
                y=oben+44+i*22; z=m&(np.abs(b.y-y)<.6)&(u>.14)&(u<(.86 if i%4 else .60))&((b.x*7+i*5)%11<8); b.dunkel(z,(.80,.72,.70))
        F.append(frei(f,640,360))
    spar(np.concatenate(F,0),'page_turn')
def knoepfe():
    """Knopf 24x19 in vier Zuständen: normal, überfahren, gedrückt, gesperrt (als StyleBoxTexture mit 6 px Rand)."""
    A=np.zeros((19,96,4),np.uint8)
    for i,(v,g_) in enumerate(((.48,'messing'),(.62,'messing'),(.36,'messing'),(.40,'grey'))):
        def f(b):
            m=(b.x>=1)&(b.x<23)&(b.y>=0)&(b.y<18); ek=(np.minimum(b.x-1,22-b.x)+np.minimum(b.y,17-b.y))<1; m&=~ek; b.relief(m,g_,2,1,.56 if i<3 else .5,.9); m2=(b.x>=3)&(b.x<21)&(b.y>=2)&(b.y<16); b.set(m2,'nacht' if i<3 else 'grey',v-.16*((b.y-2)/14.)+(.16*(b.y==2))-(.1*(b.y==15)))
        A[:,i*24:i*24+24]=frei(f,24,19)
    spar(A,'button')
def linie():
    b=Bild(258,9); zierlinie(b,0,4,258); spar(b.a,'rule')
def kleinbuch():
    """Buch im HUD (18x20) und auf dem Lesepult (32x40): derselbe nachtblaue Einband."""
    Zl=['..kkkkkkkkkkkkk...','.kggnnnnnnnnnggk..','.kgNNNNNNNNNNngkk.','.krNnnnnnnnnnnnkpk','.krNnngggggnnnnkpk','.kgNngnnnnngnnnkpk','.krNgnnnMnnngnnkpk','.krNgnnMWMnngnnkpk','.kgNgnMMmMmngnnkpk','.krNgnnMmmnngnnkpk','.krNgnnnmnnngnnkpk','.krNngnnnnngnnnkpk','.kgNnngggggnnnnkpk','.krNnnnnnnnnnnnkpk','.kgnnnnnnnnnnngkpk','.kggnnnnnnnnnggkpk','..kkkkkkkkkkkkkppk','...kpppppppsspppk.','....kkkkkkksskkk..','...........s......']
    F=dict(k='0b0914',g='d9a441',n='1e1838',N='382c5c',r='14102a',p='dac6a4',M='dc549c',W='ffc8e4',m='962860',s='c2307a')
    A=np.zeros((20,18,4),np.uint8)
    for y,z in enumerate(Zl):
        for x,c in enumerate(z.ljust(18,'.')[:18]):
            if c!='.': A[y,x]=(*hx(F[c]),255)
    spar(A,'book_small')
    a=np.array(Image.open(ALT/'feinschliff'/'environment'/'props'/'lectern_book.png').convert('RGBA')); q=a.copy(); r_,g_,b_=[a[...,i].astype(int) for i in range(3)]; rot=(r_>g_*1.9)&(r_>b_*1.25)&(r_>70)&(a[...,3]>0); y,x=np.mgrid[0:40,0:32]; rot&=(y<21)
    for Y,X in np.argwhere(rot): q[Y,X]=ramp('nacht',.30+.5*(r_[Y,X]/255.))
    hell=(r_>190)&(g_>180)&(y<21); 
    for Y,X in np.argwhere(hell): q[Y,X]=ramp('perg',.97 if r_[Y,X]>235 else .72)
    ys,xs=np.where(rot); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    for X,Y in((x0,y0),(x0+1,y0),(x0,y0+1),(x1,y0),(x1-1,y0),(x1,y0+1),(x0,y1),(x0+1,y1),(x0,y1-1),(x1,y1),(x1-1,y1),(x1,y1-1)): q[Y,X]=ramp('messing',.80 if X<16 else .66)
    for Y in(20,21,22): q[Y,13]=ramp('seide',.62-.1*(Y-20)); 
    Image.fromarray(q,'RGBA').save(ASSETS/'environment'/'props'/'lectern_book.png')
if __name__=='__main__':
    import sys; W=sys.argv[1:] or ['grund','reiter','bogen','plaetze','umblaettern','knoepfe','linie','kleinbuch']
    for n in W: print(n); globals()[n]()
