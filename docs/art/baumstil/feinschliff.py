"""Zweiter Durchgang (Dezember 2026): Grafiken, die neben dem Uraltbaum noch flach oder gestempelt wirkten, neu gemalt.
Größen, Bildanzahl und Fußpunkte sind dieselben wie vorher. Aufruf: python docs/art/baumstil/feinschliff.py
Läuft nach natur.py, icons.py und unterschlupf.py und ersetzt deren Bilder."""
import sys
from stil import *
from kleinkram import brett,scheit,rund,buendel
F='environment/flora/'; S='environment/shelter/shelter_'; I='items/'; PR='environment/props/'
R['fels']=h('100d18 1b1826 2a2636 3c374a 524c62 6c667c 8e8898 b4aeb4'); R['glasg']=h('12162a 1e2440 303a5c 485678 687a98 90a2b8 bccad4 eef6f8')
R['nacht']=h('0e0c20 1a1640 2a2264 40348a 5c50b0 8478cc b4ace4 e8e6fa'); R['schlamm']=h('140f12 281a18 402a22 5c3e2e 7a563c 987252 b89470 d8bc98'); R['dorn']=h('10160e 20300e 384e14 567020 789434 a0b852 c8d880 eef4bc')
R['silber']=h('1c2440 34406c 5668a0 8498c8 b0c0e0 d4e0f0 f0f6fc ffffff'); R['geist']=h('0c2430 124450 1c6c70 34988c 64c4a4 a0e4bc d4f8d8 ffffff')
R['innen']=h('0e0a14 1a1218 2a1a20 3e2628 563632 704a3c 8e644a b08860')
def neu(im,n): p=ASSETS/n; p.parent.mkdir(exist_ok=True); im.pil().save(p)
def halm(im,x,y,l,a,r='leaf',lo=.30,hi=.70,bog=.0,w=0,weg=None):
    """Stiel oder Halm von (x, y) nach oben, a = Neigung am Boden, bog = zusätzliche Neigung an der Spitze. Gibt die Spitze zurück."""
    X,Y=float(x),float(y)
    for t in range(int(l)+1):
        q=t/max(l,1); X+=math.sin(a+bog*q*q); Y-=math.cos(a+bog*q*q)
        if weg is not None: weg.append((X,Y))
        for i in range(w+1): im.p(X+i,Y,ramp(r,lo+(hi-lo)*q-.14*i))
    return X,Y
def blattform(im,x,y,l,a,b,r='leaf',v=.5):
    """Spitzes Blatt mit Mittelrippe; oben links hell."""
    for t in np.arange(0,l,.5):
        q=t/l; hw=b*math.sin(math.pi*min(1,q*.92+.06))**.8; cx,cy=x+math.sin(a)*t,y-math.cos(a)*t+q*q*l*.22*abs(math.sin(a))
        for j in np.arange(-hw,hw+.01,.5):
            X,Y=cx+math.cos(a)*j,cy+math.sin(a)*j; im.p(X,Y,ramp(r,v+.10*q-(.16 if j>0 else -.10)-(.12 if abs(j)<.3 else 0)))
def polster(im,g,x0,x1,yb,n,r='leaf',l=(5,10),b=1.7,v=.42):
    for _ in range(n):
        u=g.random(); x=x0+(x1-x0)*u; a=(u-.5)*2.0+g.normal(0,.22); blattform(im,x,yb-g.random()*2,l[0]+(l[1]-l[0])*g.random(),a,b,r,v+.14*g.random())
def blumen():
    # Mohn: Schalenblüten auf dünnen Stielen, Knospen, Samenkapsel
    im=Img(32,32); g=rng(171); polster(im,g,8,25,31,15,'leaf',(5,10),1.4)
    for x,y,art in((7,15,'k'),(26,9,'b'),(12,6,'b'),(20,12,'b'),(16,17,'b'),(24,19,'k'),(5,22,'b')):
        b=15.5+(x-15.5)*.35
        for t in range(int(30-y)): q=t/(30-y); im.p(x+(b-x)*q**1.6,y+t,ramp('leaf',.66-.26*q))
        if art=='k': [im.p(x+dx,y+dy,ramp('red' if dy>0 else 'leaf',v)) for dx,dy,v in((0,0,.7),(-1,0,.8),(0,1,.6),(-1,1,.72),(0,-1,.6),(0,2,.4))]; continue
        for dx,dy,v in((-3,-1,.62),(-2,-2,.78),(-1,-2,.70),(0,-3,.74),(1,-2,.66),(2,-2,.60),(3,-1,.44),(-3,0,.54),(-2,-1,.86),(-1,-1,.62),(0,-1,.40),(1,-1,.56),(2,-1,.52),(3,0,.34),(-2,0,.66),(-1,0,.20),(0,0,.10),(1,0,.18),(2,0,.40),(-2,1,.46),(-1,1,.52),(0,1,.44),(1,1,.36),(2,1,.26),(0,2,.24),(-1,2,.30)): im.p(x+dx,y+dy,ramp('red',v))
        im.p(x,y,ramp('gold',.62))
    neu(im,F+'flowers_blood.png')
    # Glutglocken: Bogenstiele, an denen kleine Laternenblüten hängen (leuchten)
    im=Img(32,32); gl=Img(32,32); g=rng(172); polster(im,g,9,24,31,14,'warm',(5,11),1.5,.40)
    for x,l,a,bo,N in((14,21,-.10,-1.9,2),(16,23,-.02,2.0,3),(15,15,-.35,-1.7,1),(17,14,.30,1.8,2)):
        W_=[]; halm(im,x,30,l,a,'warm',.36,.66,bo,weg=W_)
        for k in range(N):
            cx,cy=[round(v) for v in W_[len(W_)-1-k*4]]
            for dx,dy,v in((0,1,.50),(-1,2,.70),(0,2,.80),(1,2,.58),(-1,3,.88),(0,3,.98),(1,3,.74),(-2,4,.60),(-1,4,.92),(0,4,.99),(1,4,.80),(2,4,.50),(-1,5,.50),(1,5,.42),(0,5,.84)): c=ramp('flame',v); im.p(cx+dx,cy+dy,c); gl.p(cx+dx,cy+dy,c)
    neu(im,F+'flowers_ember.png'); neu(gl,F+'flowers_ember_glow.png')
    # Glockenblumen: hohe Rispen, unten offen, oben Knospen
    im=Img(32,32); g=rng(173); polster(im,g,7,26,31,15,'leaf',(5,10),1.6)
    for x,yt,a in((9,11,-.16),(16,3,.02),(23,8,.16),(13,14,-.05),(20,15,.08)):
        l=30-yt
        for t in range(l): im.p(x+a*(l-t)*.55,yt+t,ramp('leaf',.60-.012*t))
        n=min(6,l//4)
        for k in range(n):
            y=yt+1+k*2.6; s=1 if k%2 else -1; X=x+a*(l-(y-yt))*.55; gr=.45+.55*k/n
            for dx,dy,v in((s,0,.72),(s*2,0,.62),(s,1,.56),(s*2,1,.80),(s*3,1,.50),(s*2,2,.42),(0,0,.86),(0,-1,.7)):
                if abs(dx)<=1+2.4*gr: im.p(X+dx,y+dy,ramp('lila',v-.12*(dx>0)+.06*(k<2)))
    neu(im,F+'flowers_lilac.png')
    # Mondsterne: flache weiße Sterne über silbrigen Blättern (leuchten)
    im=Img(32,32); gl=Img(32,32); g=rng(174); polster(im,g,6,27,31,17,'teal',(4,9),1.5,.40)
    for x,y,r in((8,17,2),(15,9,3),(23,14,3),(18,20,2),(27,22,1),(5,24,1),(12,24,2),(22,5,1)):
        b=15.5+(x-15.5)*.5
        for t in range(int(30-y)): q=t/(30-y); im.p(x+(b-x)*q**1.5,y+t,ramp('teal',.58-.22*q))
        for dx in range(-r-1,r+2):
            for dy in range(-r-1,r+2):
                d=abs(dx)+abs(dy)*1.25
                if d<=r+.3 or (r>1 and (abs(dx)==abs(dy)==1)): v=.93-.10*(dx+dy)/max(r,1)*.8-.06*d; c=ramp('bone',v); im.p(x+dx,y+dy,c); gl.p(x+dx,y+dy,(*ramp('silber',.62-.08*d)[:3],150))
        if r>1: im.p(x,y,ramp('gold',.80)); gl.p(x,y,(*ramp('gold',.62)[:3],170))
    neu(im,F+'flowers_moon.png'); neu(gl,F+'flowers_moon_glow.png')
def farn():
    for n,seed,N,L0 in(('fern_1',161,9,17),('fern_2',162,11,13)):
        g=rng(seed); A=[(-1.25+2.5*i/(N-1)+g.normal(0,.05),L0*(.82+.3*g.random())*(1-.12*abs(i-(N-1)/2)/(N/2)),g.random()) for i in range(N)]; A.sort(key=lambda a:abs(a[0])); out=[]
        for f in range(4):
            im=Img(32,32)
            for a,L,u in A:                                         # innen zuerst, die flachen Wedel liegen davor
                k=.05*math.sin(2*math.pi*(f/4+u*.4)); x,y=16.,30.
                for t in range(int(L*1.35)):
                    q=t/(L*1.35); an=a*(.62+q*1.15)+k*q*2; x+=math.sin(an)*.86; y-=math.cos(an)*.86; v=.34+.34*q-.16*(a>.15)+.10*u
                    im.p(x,y,ramp('leaf',v+.16))
                    if t>1 and t%2==0:
                        w=(1-q)*4.0*min(1,q*4+.3); px,py=math.cos(an),math.sin(an)
                        for s in(-1,1):
                            for j in range(1,int(round(w))+1): im.p(x+px*s*j-math.sin(an)*-j*.35,y+py*s*j-j*.30+.5,ramp('leaf',v+(.10 if (s<0)==(an<1.2) else -.12)-.05*j))
            out.append(im)
        neu(strip(out),F+n+'.png')
def felsblock(p,cx,cy,rx,ry,seed,moos=.5,pal='fels'):
    """Kantiger Stein aus Facetten: jede Fläche hat eine eigene Neigung, Kanten zum Licht sind hell. p(x, y, Farbe)."""
    g=rng(seed); N=8; pt=[(math.cos(2*math.pi*(i+g.random()*.9)/N)*(.35+.55*g.random()),math.sin(2*math.pi*(i+g.random()*.9)/N)*(.35+.55*g.random())) for i in range(N)]+[(-.12+g.normal(0,.12),-.30+g.normal(0,.1))]
    li=[]
    for i,(a,b) in enumerate(pt): nx,ny=a*.95+g.normal(0,.12),b*1.05+g.normal(0,.12); nz=math.sqrt(max(.05,1-min(.95,nx*nx+ny*ny))); li.append(max(0,-.50*nx-.66*ny+.46*nz))
    ph,q1,q2=g.random()*6.28,.06+g.random()*.14,.04+g.random()*.10; n=fbm(int(rx*2)+6,int(ry*2)+6,3.2,seed)
    for y in range(int(-ry)-1,int(ry)+2):
        for x in range(int(-rx)-1,int(rx)+2):
            nx,ny=(x+.5)/rx,(y+.5)/ry; a=math.atan2(ny,nx); d=(abs(nx)**2.2+abs(ny)**(2.2 if ny<0 else 3.4))*(1+q1*math.sin(a*3+ph)+q2*math.sin(a*5-ph)+.08*math.cos(round(a*N/6.283)*6.283/N-a))
            if d>1: continue
            D=sorted(((nx-u)**2+(ny-w)**2,i) for i,(u,w) in enumerate(pt)); i=D[0][1]; k=math.sqrt(D[1][0])-math.sqrt(D[0][0]); w_=n[int(y+ry+2)%n.shape[0],int(x+rx+2)%n.shape[1]]
            v=.13+.74*li[i]+(w_-.5)*.26; 
            if k<1.0/rx: v+=.07 if li[i]>li[D[1][1]] else -.07
            v-=.20*max(0,ny-.35); mo=ny<-.05+.3*(w_-.5) and w_>1-moos and li[i]>.34
            p(cx+x,cy+y,ramp('moss' if mo else pal,v*.92+.06 if mo else v))
def steine():
    im=Img(32,32); g=rng(33); p=im.p; felsblock(p,20,20,8.6,9.4,31,.42); felsblock(p,9.5,24.5,7,6.2,32,.40); felsblock(p,21,27.5,6,3.8,38,.2)
    for x in(3,5,14,15,27,29,30): halm(im,x,31,3+g.random()*4,g.normal(0,.3),'grass',.36,.72)
    neu(im,F+'rock_1.png'); im=Img(16,16); felsblock(im.p,8,10.4,6.8,5.2,35,.40); [halm(im,x,15,2+g.random()*3,g.normal(0,.3),'grass',.36,.70) for x in(2,3,13)]; neu(im,F+'rock_2.png')
# ---------------------------------------------------------------- Tränke: jede Flasche hat ihre eigene Form
def flasche(n,prof,r,fuell,deko=None,kork='wood',top=None,glas='glasg'):
    """prof: halbe Breite je Zeile (0 = nichts), fuell: Zeile, ab der Flüssigkeit steht."""
    im=Img(16,16); H=[(-1,0)]*16
    for y,w in enumerate(prof):
        if not w: continue
        for x in range(16):
            u=(x+.5-8)/w
            if abs(u)>1: continue
            rand=abs(x+.5-8)>w-1.05 or (y+1>15 or prof[y+1]<abs(x+.5-8)) or (y and abs(x+.5-8)>max(prof[y-1],.0) and y>top_(prof)); liq=y>=fuell
            if rand: c=ramp(r if liq else glas,(.20 if u>0 or y>12 else .42)+(.16 if not liq else 0))
            elif liq: c=ramp(r,.62-.26*u-.018*(y-fuell)+(.22 if y==fuell else 0))
            else: c=ramp(glas,.40-.16*u)
            im.p(x,y,c)
    t=top_(prof); w=prof[t]
    for x in range(int(8-w-.5),int(8+w+.6)): im.p(x,t,ramp('gold',.80-.10*(x-6)))
    if kork: [im.p(x,y,ramp(kork,.76-.22*(x-7)-.08*(t-y))) for y in range(max(0,t-3),t) for x in(7,8)]
    m=int(np.argmax(prof)); X=8-int(prof[m])+1; im.p(X,m-1,ramp(r,.99) if m-1>=fuell else ramp(glas,.95)); im.p(X,m,ramp(r,.90)); im.p(X+1,m-1,ramp(r,.86) if m-1>=fuell else ramp(glas,.8))
    if deko: deko(im)
    neu(im,I+f'potion_{n}.png')
top_=lambda p:next(i for i,w in enumerate(p) if w)
def punkte(im,L,r): [im.p(x,y,ramp(r,v)) for x,y,v in L]
def traenke():
    rund_=[0,0,0,1.5,1.5,1.6,3,4.4,5.2,5.6,5.8,5.8,5.4,4.6,3.2,0]; birne=[0,0,0,1.5,1.5,1.5,2,2.8,3.8,4.8,5.4,5.6,5.6,5.0,3.8,0]; hoch=[0,1.5,1.5,1.6,2.6,3,3,3,3,3,3,3,3,3,2.6,0]; breit=[0,0,0,0,0,1.6,1.6,3,5.4,6.6,6.8,6.8,6.4,5.4,0,0]
    raute=[0,0,0,1.5,1.5,1.8,3,4.2,5.4,6,5.4,4.4,3.4,2.4,3,0]; topf=[0,0,0,0,3.4,3.4,4.6,5.4,5.8,5.8,5.8,5.6,5.2,4.6,4,0]; herz_=None
    def herz(n,stark):
        im=Img(16,16); 
        for y in range(16):
            for x in range(16):
                X,Y=(x+.5-8)/5.6,-(y+.5-10.6)/4.7; e=(X*X+Y*Y-.72)**3-X*X*Y**3*1.15
                if e<=0:
                    X2,Y2=X*1.24,Y*1.24; innen=(X2*X2+Y2*Y2-.72)**3-X2*X2*Y2**3*1.15<=0; im.p(x,y,ramp('red',.66-.24*X+.10*Y+(.2 if y==8 and innen else 0)) if innen else ramp('red',.24 if X>0 or Y<0 else .46))
        for y,w,q in((1,.76,'wood'),(2,.6,'wood'),(3,.60,'gold'),(4,.66,'glasg'),(5,.55,'glasg'),(6,.62,'red')): im.p(7,y,ramp(q,w+.1)); im.p(8,y,ramp(q,w-.12))
        im.p(6,3,ramp('gold',.8)); im.p(9,3,ramp('gold',.4))
        punkte(im,((5,8,.99),(4,9,.95),(5,9,.88)),'red')
        if stark: punkte(im,((9,3,.7),(10,2,.8),(11,2,.6),(10,3,.5),(12,3,.4),(6,3,.6),(5,2,.7),(4,3,.5)),'leaf'); punkte(im,((8,9,.95),(8,10,.8),(8,11,.95),(7,10,.8),(9,10,.8)),'gold')
        neu(im,I+f'potion_{n}.png')
    herz('mending',False); herz('mending_strong',True)
    flasche('growth',birne,'green',8,lambda im:(punkte(im,((7,2,.6),(8,1,.7),(6,1,.8),(5,0,.7),(5,1,.6),(9,1,.6),(10,0,.75),(10,1,.5)),'leaf'),punkte(im,((8,11,.95),(7,10,.9),(9,10,.85),(8,12,.8),(8,13,.7)),'grass')),kork=None)
    flasche('dusk',hoch,'nacht',5,lambda im:punkte(im,((7,8,.9),(6,9,.95),(6,10,.95),(7,11,.9),(8,11,.7),(8,8,.7)),'bone'))
    flasche('ember_bomb',rund_,'flame',7,lambda im:(punkte(im,((4,10,.2),(5,9,.3),(6,8,.3),(7,7,.4),(11,10,.2),(10,9,.25),(9,8,.3),(5,12,.2),(6,13,.2),(10,12,.2),(9,13,.2)),'wood'),punkte(im,((9,1,.95),(10,0,.8),(11,1,.7),(9,0,.6)),'flame')))
    flasche('endless_night',raute,'nacht',5,lambda im:(punkte(im,((6,8,.95),(10,9,.85),(8,11,.95),(7,10,.6),(9,7,.7)),'bone'),punkte(im,((7,0,.9),(6,1,.95),(7,2,.85),(8,0,.6),(8,2,.6)),'gold')),kork=None)
    flasche('liquid_moonlight',[0,0,0,1.3,1.4,1.6,2.2,2.4,2.4,2.4,2.4,2.4,2.4,2.4,2,0],'silber',5,lambda im:(punkte(im,((7,0,.99),(8,0,.9),(6,1,.95),(9,1,.7),(7,2,.8),(8,2,.7),(7,1,.99),(8,1,.95)),'silber'),punkte(im,((3,6,.8),(12,9,.8),(3,11,.5),(12,4,.6)),'silber')),kork=None)
    flasche('cleansing_mist',breit,'silber',9,lambda im:punkte(im,((8,4,.8),(9,3,.7),(10,3,.85),(11,2,.9),(12,2,.8),(13,1,.7),(12,3,.6),(13,3,.6),(14,2,.5),(7,4,.6)),'silber'))
    flasche('moon_harvest',[0,0,0,3.6,3.6,3.2,2.4,1.6,1.4,2.2,3.2,4,4.2,4.2,4.2,0],'gold',10,lambda im:(punkte(im,((4,14,.6),(5,14,.7),(6,14,.6),(7,14,.6),(8,14,.5),(9,14,.5),(10,14,.4),(11,14,.4),(4,3,.8),(11,3,.5)),'wood'),punkte(im,((7,5,.9),(8,5,.8),(7,8,.9),(7,9,.8)),'gold'),punkte(im,((7,0,.95),(6,1,.95),(7,2,.9),(8,2,.7),(8,0,.7)),'bone')),kork=None)
    flasche('sludge',topf,'schlamm',6,lambda im:(punkte(im,((4,3,.7),(5,3,.76),(6,3,.7),(7,3,.66),(8,3,.6),(9,3,.5),(10,3,.4),(11,3,.36)),'wood'),punkte(im,((4,6,.5),(4,7,.56),(4,8,.4),(10,6,.4),(10,7,.4)),'schlamm'),punkte(im,((8,9,.8),(7,10,.6),(9,11,.7)),'dorn')),kork=None)
    flasche('thorn_mist',rund_,'dorn',7,lambda im:(punkte(im,((3,8,.34),(4,9,.4),(5,10,.44),(6,11,.44),(7,11,.40),(8,10,.40),(9,9,.36),(10,9,.34),(11,10,.30),(12,11,.26)),'bark'),punkte(im,((4,8,.8),(7,12,.75),(9,8,.7),(12,10,.6)),'red')))
    def irr(n,r):
        im=Img(16,16)
        for y in range(4,15):
            for x in range(3,13):
                rahmen=x in(3,12) or y in(4,14) or (x in(3,12)); eck=(x in(3,12) and y in(4,14))
                if eck: continue
                d=math.hypot((x+.5-8)/2.6,(y+.5-10)/3.6-.12*(y<9)); im.p(x,y,ramp('gold',.62-.05*(x-3)-.03*(y-4)) if rahmen else ramp(r,.98-.42*d) if d<1 else ramp('glasg',.24+.2*max(0,1.7-d)))
        punkte(im,((6,3,.7),(7,3,.8),(8,3,.7),(9,3,.5),(6,2,.5),(9,2,.4),(7,1,.7),(8,1,.6)),'gold'); punkte(im,((8,6,.9),(9,5,.7),(1,7,.8),(14,9,.8),(2,12,.5),(14,4,.6)),r); neu(im,I+f'potion_{n}.png')
    irr('will_o_wisp','silber'); irr('will_o_wisp_bright','geist')
    im=Img(16,16); g=rng(9)                                       # Dämmerbeeren: Zweig mit runden Beeren statt Zopf
    for t in range(12): im.p(3+t*.8,3+t*.55-(t*t)*.02,ramp('bark',.62)); 
    for x,y,a in((4,2,-.9),(9,3,.5),(12,6,1.2)): blattform(im,x,y+1,5,a,1.5,'teal',.5)
    for cx,cy in((5,7),(9,8),(7,11),(11,12),(4,12)): rund(im,cx+.5,cy+.5,2.5,2.5,'nacht',int(cx),.22,.80,.0); im.p(cx-1+.5,cy-1+.5,ramp('nacht',.99)); im.p(cx,cy-2,ramp('leaf',.5))
    neu(im,I+'forage_berries.png')
# ---------------------------------------------------------------- Unterschlupf
def raum():
    W,H=320,252; im=Img(W,H); n=fbm(W,H,9,5,sy=40); n2=fbm(W,H,3.2,8,sy=1.6); n3=fbm(W,H,30,12); g=rng(2); cx,cy=160,153
    inn=lambda x,y:((x+.5-cx)/128.)**2+((y+.5-cy)/72.)**2
    for y in range(H):
        for x in range(W):
            u=(x+.5-cx)/136.; e=inn(x,y); top=3+34*abs(u)**3.2
            if e<=1:                                             # Boden: eine einzige Baumscheibe
                nx,ny=(x-cx)/128.,(y-cy)/72.; d=math.sqrt(e)+(n3[y,x]-.5)*.07; ring=.5+.5*math.sin(d*58); v=.47+.15*ring+(n2[y,x]-.5)*.20-.16*d**2-.05*nx
                if abs(math.sin(math.atan2(ny,nx)*3.5+d*3))<.022*(.3+d): v-=.16
                im.p(x,y,ramp('innen',v+.06))
            elif y<cy and abs(u)<1 and y>=top:                     # Wand: Innenseite des Stamms, senkrechte Rippen
                rip=math.sin(x*.21+2.2*math.sin(y*.018)+n3[y,x]*5); hell=1-abs(u)**1.7; v=.18+.26*hell+.13*rip+(n[y,x]-.5)*.55-.10*max(0,1-(y-top)/16.); k=1-min(1,(math.sqrt(e)-1)*14); v-=.16*max(0,k); im.p(x,y,ramp('innen',v))
            elif y>=cy-22 and ((x+.5-cx)/142.)**2+((y+.5-cy)/(86. if y>=cy else 22.))**2<=1:   # vorderer Rand
                q=(math.sqrt(((x+.5-cx)/142.)**2+((y+.5-cy)/86.)**2)-.86)/.14; v=.52-.42*q+(n2[y,x]-.5)*.4+.16*(e<1.035); im.p(x,y,ramp('innen',v))
    # Rundfenster mit Mond, Wurzelrahmen
    fx,fy,r=148,49,17
    for y in range(fy-r-4,fy+r+5):
        for x in range(fx-r-4,fx+r+5):
            d=math.hypot(x+.5-fx,y+.5-fy)
            if d<=r: im.p(x,y,ramp('nacht',.34+.20*(1-(y-fy+r)/(2*r))+(n3[y,x]-.5)*.3)); 
            elif d<=r+3.4: im.p(x,y,ramp('wood',.66-.018*(x-fx+y-fy)+(n2[y,x]-.5)*.3-(.2 if d>r+2.6 else 0)))
    for x,y in((138,42),(141,55),(134,50),(154,61),(160,41),(146,37)): im.p(x,y,ramp('bone',.9))
    for t in range(-r,r+1): im.p(fx+t,fy+3+t*t*.004,ramp('wood',.40)); im.p(fx-3+t*t*.006,fy+t,ramp('wood',.50))
    # Balken aus einer Wurzel, daran hängt alles
    limb(im,[(30,40),(70,30),(118,27),(160,22),(206,27),(252,30),(292,42)],7,6,'wood',seed=4,streak=6,hi=.80)
    for x,l,rr,bl in((92,15,'leaf','lila'),(104,13,'warm',None),(188,14,'grass','mag'),(202,16,'leaf','bone'),(216,13,'fir','red'),(230,14,'warm','gold')): buendel(im,x,int(30+abs(x-160)*.03),l,rr,g,bl)
    for i in range(22):
        x=34+g.random()*252; y=27+(abs(x-160)/130)**2*12+g.random()*3; l=4+g.random()*13
        for t in range(int(l)): X=x+1.1*math.sin(t*.45+i); im.p(X,y+t,ramp('leaf',.60-.4*t/l)); (t%3==1) and im.p(X+(1 if t%2 else -1),y+t,ramp('leaf',.70-.4*t/l))
    # Spiegel rechts
    for y in range(66,118):
        for x in range(272,300):
            d=((x+.5-286)/10.5)**2+((y+.5-92)/19.)**2
            if d<=1: im.p(x,y,ramp('gold',.72-.03*(x-278)-.008*(y-73)+(.14 if d>.93 else 0)) if d>.70 else ramp('nacht',.40+.018*(286-x)+(.28 if (x+y)%13<3 and d<.5 else 0)-.004*(y-80)))
    for dx,dy in((0,-20),(-1,-20),(1,-20),(0,-21),(0,20),(-1,20),(1,20)): im.p(286+dx,92+dy,ramp('gold',.86))
    # Moos und kleine Pilze, wo Wand und Boden sich treffen
    for i in range(70):
        a=math.pi+g.random()*math.pi; x,y=cx+math.cos(a)*129,cy+math.sin(a)*73+g.normal(0,1.5)
        if 118<x<190: continue
        for dx,dy,m in LEAVES[g.integers(4)]: im.p(x+dx,y+dy,ramp('moss',(.36+.26*g.random())*m))
    for x,y in((38,132),(41,135),(280,126),(276,122)): im.p(x,y,ramp('bone',.7)); im.p(x-1,y-1,ramp('mag',.7)); im.p(x,y-1,ramp('mag',.84)); im.p(x+1,y-1,ramp('mag',.55)); im.p(x,y-2,ramp('mag',.9))
    # Tür unten: Schwelle nach draußen
    for y in range(224,252):
        for x in range(134,187):
            if x<140 or x>180: im.p(x,y,ramp('wood',(.60 if x in(134,135,181,182) else .44)+(n2[y,x]-.5)*.4-(.1 if x>180 else 0)))
            elif y>=236: im.p(x,y,ramp('nacht',.30-.008*(y-236)+(n2[y,x]-.5)*.2)) if y>243 else im.p(x,y,ramp('fels',.56-.04*(y-236)+(n2[y,x]-.5)*.3))
    neu(im,S+'room.png')
def umgebung():
    """Was rund um das Zimmer liegt: der dicke Stamm, dann Erde mit Wurzeln, nach außen immer dunkler."""
    W,H=700,420; im=Img(W,H); n=fbm(W,H,16,71); n2=fbm(W,H,4,73); n3=fbm(W,H,7,75,sy=26); g=rng(70); cx,cy=360,250
    WU=Img(W,H)
    for i in range(17):
        a=-2.9+i*.37+g.normal(0,.10); x,y=cx+math.cos(a)*150,cy-12+math.sin(a)*(150 if math.sin(a)<0 else 92); P=[(x,y)]
        for t in range(8): a+=g.normal(0,.22); x+=math.cos(a)*22; y+=math.sin(a)*17+2; P.append((x,y))
        limb(WU,P,11+g.random()*8,2,'bark',seed=80+i,streak=6,hi=.72)
    for y in range(H):
        for x in range(W):
            X,Y=x-200,y-100; u=(X-160)/136.; oben=((X-160)/150.)**2+((Y-120)/134.)**2; unten=((X-160)/156.)**2+((Y-153)/100.)**2; d=min(oben,unten)
            f=max(0,1-((x-cx)/330.)**2-((y-cy+10)/236.)**2)
            if d<1.0: im.p(x,y,ramp('innen',.10+.26*n3[y,x])); continue
            v=(.10+.30*n[y,x]+.24*(n2[y,x]-.5))*(.25+.95*f); c=ramp('earth',v)
            if WU.a[y,x,3]: k=.30+.62*f; c=tuple(int(q*k+w*(1-k)) for q,w in zip(WU.a[y,x,:3],(10,8,15)))+(255,)
            elif n2[y,x]>.80 and f>.2: c=ramp('fels',.20+.3*f)
            im.p(x,y,c)
    for x,y in((214,96),(222,101),(508,110),(500,116),(150,250),(560,270),(566,264),(236,368),(470,372)):
        for dx,dy,v in((0,0,.72),(-1,0,.6),(1,0,.5),(0,-1,.84)): im.p(x+dx,y+dy,ramp('geist',v)); 
        im.p(x,y+1,ramp('bone',.45)); im.p(x,y+2,ramp('bone',.35))
    neu(im,S+'surround.png')
def moebel():
    g=rng(40)
    # Teppich: Mondsichel in der Mitte, Sternenkranz
    im=Img(96,40); n=fbm(96,40,2,41)
    for y in range(40):
        for x in range(96):
            e=((x+.5-48)/47.)**2+((y+.5-20)/19.5)**2; q=math.sqrt(e)
            if e>1: continue
            r,v=('gold',.42) if q>.95 else ('red',.30) if q>.86 else ('gold',.60) if q>.82 else ('nacht',.34) if q>.60 else ('gold',.50) if q>.565 else ('red',.34)
            a=math.atan2((y-20)*2.4,x-48)
            if .64<q<.79 and abs(math.sin(a*8))>.94: r,v='gold',.78
            m1=math.hypot((x+.5-47)/11,(y+.5-20)/7.4); m2=math.hypot((x+.5-51.5)/9.4,(y+.5-19)/6.4)
            if m1<1 and m2>1: r,v='gold',.84
            im.p(x,y,ramp(r,v-.10*(x-48)/48-.08*(y-20)/20+(n[y,x]-.5)*.18))
    for x in range(2,94,3):
        for s in(-1,1):
            yy=20+s*19.5*math.sqrt(max(0,1-((x-48)/47.)**2)); im.p(x,yy+(0 if s>0 else -1),ramp('gold',.5))
    neu(im,S+'rug.png')
    # Regal: warmes Holz, volle Bretter
    im=Img(64,64)
    for x in(2,57): brett(im,x,1,5,62,.56,x,hoch=True); [im.p(x+i,0,ramp('gold',.6)) for i in range(1,4)]
    for y in(20,42): brett(im,1,y,62,4,.64,y)
    for x in range(7,57):
        for y in range(4,20): im.p(x,y,ramp('innen',.14+.05*(y%7==0)))
        for y in range(24,42): im.p(x,y,ramp('innen',.12+.05*(y%7==0)))
    def glas(x,y,w,hh,r): 
        for j in range(hh):
            for i in range(w): im.p(x+i,y-hh+j,ramp(r,.72-.12*i+(.16 if j==2 else 0)) if j>=2 and 0<=i<w else ramp('glasg',.6))
        [im.p(x+i,y-hh-1,ramp('wood',.7)) for i in range(w)]; im.p(x+1,y-hh+3,ramp(r,.99))
    glas(9,20,5,9,'green'); glas(16,20,5,7,'red'); glas(23,20,4,11,'silber')
    for i,(r,hh) in enumerate((('red',12),('nacht',11),('leaf',13),('gold',10),('red',11),('nacht',12))):
        for j in range(hh): [im.p(30+i*3+k,20-hh+j,ramp(r,(.62 if k==0 else .44 if k==1 else .22)+(.3 if j in(2,hh-3) and k<2 else 0))) for k in range(3)]
    for dx,dy,v in((0,0,.9),(1,0,.95),(2,0,.9),(3,0,.7),(-1,1,.85),(0,1,.96),(1,1,.9),(2,1,.86),(3,1,.7),(4,1,.5),(-1,2,.8),(0,2,.1),(1,2,.8),(2,2,.1),(3,2,.6),(0,3,.8),(1,3,.4),(2,3,.7),(3,3,.5),(0,4,.7),(1,4,.6),(2,4,.5)): im.p(50+dx,15+dy,ramp('bone',v))
    for i in range(4): brett(im,9,38-i*3,13-i,3,.5,i,('red','nacht','leaf','gold')[i])
    glas(26,42,6,10,'mag'); glas(34,42,5,8,'gold'); [im.p(43+i,41-j,ramp('bone',.86-.1*i-.02*j)) for i in range(3) for j in range(8)]; im.p(44,33,ramp('flame',.9)); im.p(44,32,ramp('flame',.7))
    for _ in range(24): blattform(im,51+g.normal(0,1.6),36,5+g.random()*5,g.normal(0,1.0),1.0,'leaf',.5)
    for x in range(48,55): [im.p(x,y,ramp('wood',.62-.05*(x-48))) for y in range(37,42)]
    for i in range(3): buendel(im,14+i*14,46,12,('leaf','warm','grass')[i],g,('lila','gold','mag')[i])
    neu(im,S+'shelf.png')
    # Brennholz: Stapel mit Jahresringen
    im=Img(28,19)
    for y,xs in((14,(5,14,23)),(7,(9,18))): [scheit(im,x-1,y,4,x) for x in xs]
    neu(im,S+'firewood.png')
    # Truhe (zu, offen): Eisenbänder, Goldschloss
    A=[]
    for offen in(0,1):
        im=Img(32,28); n=fbm(32,28,6,44,sy=1.6)
        for y in range(5,28):
            for x in range(2,30):
                deckel=y<14; rk=math.sqrt(max(0,1-((14-y)/9.)**2)) if deckel else 1
                if deckel and abs(x+.5-16)>13.9*max(.72,rk): continue
                v=.62-.012*(x-2)-(.030*(y-14) if not deckel else -.030*(14-y)+.12)+(n[y,x]-.5)*.5-(.26 if y in(14,27) else 0); r='wood'
                if x in(6,7,24,25) or y==15: r,v='iron',.62-.10*(x%2)-.012*(y-5)
                im.p(x,y,ramp(r,v))
        if offen:
            for y in range(5,14):
                for x in range(3,29): im.p(x,y,ramp('innen',.10+.03*(y-5)) if 5<x<26 and y>7 else ramp('wood',.5-.01*x))
            for x,y,c in((9,12,'gold'),(12,11,'mag'),(15,12,'bone'),(18,11,'green'),(21,12,'gold'),(10,13,'red'),(14,13,'gold'),(19,13,'nacht')): im.p(x,y,ramp(c,.8)); im.p(x+1,y,ramp(c,.6)); im.p(x,y+1,ramp(c,.5))
        for y in range(14,20): [im.p(x,y,ramp('gold',.80-.07*(x-14)-.05*(y-14))) for x in range(14,19)]
        im.p(16,16,ramp('gold',.06)); im.p(16,17,ramp('gold',.06))
        for x,y in((2,26),(3,27),(28,27),(29,26),(2,15),(29,15)): im.p(x,y,ramp('gold',.62))
        A.append(im)
    neu(strip(A),S+'chest.png')
    im=Img(40,12); n=fbm(40,12,3,45)
    for y in range(12):
        for x in range(40): 
            if (x in(0,39)) and y%2: continue
            im.p(x,y,ramp('warm' if 2<x<37 and 2<y<9 and (x+y)%6<2 else 'wood',.46+(n[y,x]-.5)*.4+(.12 if (x+y)%2 else 0)-(.18 if y in(0,11) else 0)))
    neu(im,S+'doormat.png')
    # Nachttisch mit Kerze (neu) und Lichterkette (neu, hängt am Balken)
    im=Img(24,34); gl=Img(24,34); brett(im,2,15,20,3,.70,1); [brett(im,x,18,3,15,.46,x,hoch=True) for x in(3,18)]; brett(im,5,18,14,7,.52,2); im.p(12,21,ramp('gold',.85)); im.p(11,21,ramp('gold',.6))
    for y in range(7,15): [im.p(6+i,y,ramp('bone',.90-.14*i-.02*(y-7))) for i in range(4)]
    for dx,dy,v in((0,0,.95),(1,0,.9),(0,-1,.99),(1,-1,.85),(0,-2,.8),(0,-3,.55)): c=ramp('flame',v); im.p(7+dx,5+dy,c); gl.p(7+dx,5+dy,c)
    for j in range(5): [im.p(13+i,10+j,ramp('ton2' if False else 'red',.6-.08*i)) for i in range(5)]
    for _ in range(12): blattform(im,15+g.normal(0,1),10,4+g.random()*4,g.normal(0,.9),1.0,'geist',.5)
    neu(im,S+'nightstand.png'); neu(gl,S+'nightstand_glow.png')
    A,B=[],[]
    for f in range(4):
        im=Img(96,26); gl=Img(96,26)
        for x in range(96): im.p(x,2+9*math.sin(math.pi*((x%48)/48.)),ramp('wood',.44))
        for i,x in enumerate((8,18,28,38,56,66,76,86)):
            y=3+9*math.sin(math.pi*((x%48)/48.)); c=('flame','flame','mag','flame')[i%4]; k=.10*math.sin(2*math.pi*(f/4+i*.3))
            im.p(x,y,ramp('gold',.6))
            for dx,dy,v in((0,1,.80),(-1,2,.86),(0,2,.98),(1,2,.74),(-1,3,.80),(0,3,.95),(1,3,.66),(0,4,.60)): q=ramp(c,v+k); im.p(x+dx,y+dy,q); gl.p(x+dx,y+dy,q)
        A.append(im); B.append(gl)
    neu(strip(A),S+'garland.png'); neu(strip(B),S+'garland_glow.png')
def nebel():
    """Drei Schwaden, gerastert in drei Dichten (assets/effects/mist.png)."""
    W,H=224,56; im=Img(W,H*3); B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
    for k in range(3):
        n=fbm(W,H,34,300+k,sy=7); n2=fbm(W,H,12,310+k,sy=3)
        for y in range(H):
            for x in range(W):
                e=((x-W/2)/(W/2-4))**2+((y-H/2)/(H/2-3))**2; d=(1-e)*1.1*(.35+n[y,x])+(n2[y,x]-.5)*.5-.12
                stufe=0 if d<.12 else 1 if d<.42 else 2; t=(d/.42 if stufe==1 else .5+(d-.42)); 
                if stufe and t>B[y%4,x%4]: im.p(x,k*H+y,(184,200,226,96 if stufe==2 else 62))
    neu(im,'effects/mist.png')
if __name__=='__main__': nebel(); blumen(); farn(); steine(); traenke(); raum(); umgebung(); moebel()
