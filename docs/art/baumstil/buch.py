"""Grimoire: aufgeschlagenes Buch (640x360), Einband geschlossen, Lesezeichen. Zwei Einband-Varianten; das Spiel benutzt 'nacht' (Robins Wahl), exportiert von buch_export.py.
Aufruf für die Entwürfe: python buch.py <zielordner>. Malt Metall und Leder als Höhenbild und beleuchtet es von oben links."""
import sys
from stil import *
from PIL import ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
R['perg']=h('4a3230 6e5244 92745a b0947a c8b08e dac6a4 e6d6b8 efe4cc'); R['bord']=h('14080e 260c18 3c1022 54142c 6e1830 8a2440 a83a52 c85c6a')
R['nacht']=h('0b0914 14102a 1e1838 2a2148 382c5c 4a3a74 62508e 8270ac'); R['auber']=h('0e0812 1a0e20 28142e 381c3e 4a2650 603464 7c4a7e 9e6a9c'); R['seide']=h('240c20 4a1434 701c48 962860 c2307a dc549c f08cc0 ffc8e4')
R['messing']=h('1c1014 38201e 5e3a24 8a5a2c b47e38 d9a441 f0c870 fff2cc')
INK=dict(text='2b1633',vesp='360e24',titel='6e1830',sepia='47291c',spiel='8a1c55',zahl='7a4e22'); hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4))
RA=lambda r:np.array([c[:3] for c in R[r]],np.uint8)
def col(r,v): return RA(r)[np.clip((np.asarray(v)*8).astype(int),0,7)]
VAR={'bordeaux':dict(leder='bord',stein='mag',prägung='messing'),'nacht':dict(leder='nacht',stein='mag',prägung='messing')}
class Bild:
    def __init__(s,w,hh): s.w,s.h=w,hh; s.a=np.zeros((hh,w,4),np.uint8); s.y,s.x=np.mgrid[0:hh,0:w]
    def set(s,m,r,v): c=col(r,v if np.ndim(v)==0 else v[m]); s.a[m,:3]=c; s.a[m,3]=255
    def dunkel(s,m,k): s.a[m,:3]=np.clip(s.a[m,:3]*np.array(k),0,255).astype(np.uint8)
    def relief(s,m,r,hoch=4.,rund=1.,basis=.46,stark=.9,rau=0,seed=1,kontur=True):
        """Plastische Form aus einer Maske: Rand gewölbt, Licht oben links, dunkle Fuge außen, Schatten nach unten rechts."""
        if not m.any(): return
        d=np.minimum(edt(m),hoch)/hoch; z=np.sqrt(1-(1-d)**2)*hoch*rund; z=gf(z,.55); gy,gx=np.gradient(z); v=basis+stark*(.42*gx+.55*gy)
        if rau: v=v+(fbm(s.w,s.h,2.2,seed)-.5)*rau
        if kontur:
            sh=np.roll(np.roll(m,2,0),1,1)&~m; s.dunkel(sh&(s.a[...,3]>0),(.45,.42,.55)); k=(edt(~m)<1.01)&~m; s.dunkel(k&(s.a[...,3]>0),(.34,.30,.42))
        s.set(m,r,v)
    def linie(s,pts,r,v,b=1):
        q=Image.new('1',(s.w,s.h)); d=ImageDraw.Draw(q); d.line([tuple(p) for p in pts],fill=1,width=b); s.set(np.array(q),r,v)
    def pil(s): return Image.fromarray(s.a,'RGBA')
    def kleb(s,im,x,y,m=None):
        b=np.array(im.convert('RGBA')) if not isinstance(im,np.ndarray) else im; hh,w=b.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,s.w),min(y+hh,s.h); q=b[y0-y:y1-y,x0-x:x1-x]; k=q[...,3]>0; t=s.a[y0:y1,x0:x1]; t[k]=q[k]
FT=ImageFont.truetype(str(ASSETS/'ui'/'fonts'/'alagard_de.ttf'),16)
def text(b,x,y,t,farbe='text',w=None,zeile=14):
    c=hx(INK.get(farbe,farbe)); zl=[]
    if w:
        for ab in t.split('\n'):
            z=''
            for wo in ab.split():
                if FT.getlength((z+' '+wo).strip())>w: zl.append(z); z=wo
                else: z=(z+' '+wo).strip()
            zl.append(z)
    else: zl=[t]
    for i,z in enumerate(zl):
        q=Image.new('1',(b.w,b.h)); d=ImageDraw.Draw(q); d.fontmode='1'; d.text((x,y+i*zeile),z,font=FT,fill=1); m=np.array(q); b.a[m]=(*c,255)
    return y+len(zl)*zeile
def breite(t): return int(FT.getlength(t))
def leder(b,m,r,seed=3):
    n=fbm(b.w,b.h,2.4,seed); g=fbm(b.w,b.h,40,seed+5); gy,gx=np.gradient(gf(n,.5)); v=.42+(g-.5)*.34+1.0*(gx+gy)*.9+(n-.5)*.10; b.set(m,r,v)
def ecke(b,x,y,sx,sy,gr=54,stein='mag'):
    """Beschlag in einer Ecke: geschwungene Platte mit Ranken-Durchbruch und gefasstem Stein."""
    u=(b.x-x)*sx; w=(b.y-y)*sy; ok=(u>=0)&(w>=0); a=np.arctan2(w,u); r=np.hypot(u,w); k=gr/54.
    platte=ok&(u+w<(41+4.5*np.cos(8*(a-np.pi/4)))*k)&(r<41*k)
    for p,q in((u,w),(w,u)):
        platte|=ok&(q<(8.5-5*np.clip((p-30*k)/(32*k),0,1)**1.3)*k)&(p<60*k); platte|=ok&(np.hypot(p-60*k,q-5.0*k)<4.6*k); platte|=ok&(np.hypot(p-44*k,q-10*k)<4.0*k)
    loch=np.zeros_like(platte)
    for p,q in((u,w),(w,u)): loch|=np.hypot(p-44*k,q-10*k)<1.4*k; loch|=(np.abs(np.hypot(p-24*k,q-3*k)-9*k)<1.0*k)&(q>5*k)&(p<31*k)&(p>17*k); loch|=np.hypot(p-60*k,q-5*k)<1.5*k
    loch|=(np.abs(u-w)<1.2)&(r>27*k)&(r<34*k)
    b.relief(platte&~loch,'messing',5*k,1.15,.50,1.0,.10,int(x+y)+2); st=ok&(np.hypot(u-13.5*k,w-13.5*k)<9.4*k); b.relief(st,'messing',2.6,1.2,.62,1.0); edel(b,x+sx*13.5*k,y+sy*13.5*k,6.4*k,stein)
def edel(b,cx,cy,r,ramp_='mag'):
    dx,dy=(b.x+.5-cx)/r,(b.y+.5-cy)/r; e=dx*dx+dy*dy; m=e<=1; v=.34+.34*np.sqrt(np.clip(1-e,0,1))+.30*np.clip(dx*.6+dy*.7,-1,1)*(e>.12); v=np.where(e>.80,.14,v); v=np.where((np.abs(dx+dy*.0)<.10)|(np.abs(dy-.1)<.09),v-.08,v); b.set(m,ramp_,v); g=(np.hypot(dx+.36,dy+.40)<.24)&m; b.set(g,ramp_,.98)
def papier(b,x,y,w,hh,seite,seed):
    n=fbm(b.w,b.h,60,seed); f=fbm(b.w,b.h,9,seed+1); fa=fbm(b.w,b.h,16,seed+2,sy=1.4); fein=rng(seed).random((b.h,b.w)); ex=np.minimum(b.x-x,x+w-1-b.x); ey=np.minimum(b.y-y,y+hh-1-b.y); aussen=(b.x-x) if seite=='l' else (x+w-1-b.x); d=np.minimum(aussen,ey)
    m=(ex>=0)&(ey>=0)&(d+(f-.5)*3.4>-.4); ecke_=np.hypot(np.maximum(9-aussen,0),np.maximum(9-ey,0)); m&=ecke_<11.4
    v=.90+(n-.5)*.16+(fa-.5)*.10+(fein-.5)*.035; v-=np.clip(1-(d+(f-.5)*22)/24,0,1)**1.7*.34; v-=.30*np.clip((fbm(b.w,b.h,34,seed+9)-.66)/.2,0,1)
    zum=(x+w-1-b.x) if seite=='l' else (b.x-x); v-=np.clip(1-zum/34,0,1)**1.6*.42; v+=np.where((zum>34)&(zum<60),.03,0)
    b.set(m,'perg',v); 
    # Stockflecken und Fasern
    g=rng(seed+20)
    for _ in range(26):
        X,Y=x+g.random()*w,y+g.random()*hh; r=.6+g.random()*1.5; k=(np.hypot(b.x-X,b.y-Y)<r)&m; b.dunkel(k,(.90,.84,.78))
    for i in(9,12):                                        # blasser Doppelrahmen, von Hand gezogen
        wob=(fbm(b.w,b.h,30,seed+30+i)-.5)*2.4; e=np.abs(np.minimum(b.x-x-(0 if seite=='l' else 8),np.minimum(x+w-1-b.x-(8 if seite=='l' else 0),np.minimum(b.y-y,y+hh-1-b.y)))+wob-i)<.5; b.dunkel(e&m&(f>.36),(.84,.76,.70))
    return m
def stapel(b,x,y,w,hh,seite,n=6):
    for i in range(n,0,-1):
        xx=x-i if seite=='l' else x+i; m=(b.x>=xx)&(b.x<xx+w)&(b.y>=y+2+i//2)&(b.y<y+hh+i); b.set(m,'perg',(.52 if i%2 else .80)-.03*i+(fbm(b.w,b.h,18,70+i,sy=18)-.5)*.3)
        b.set(m&(b.y==y+hh+i-1),'perg',.30)
IC={ # 13x13, o = Hauptton, h = Licht, d = Schatten, m = Magenta, g = Gold
 'cover':['....ooooo....','..ooo.h.ooo..','.oo...h...oo.','.o....h....o.','oo...hhh...oo','o...hmMmh...o','ohhhhMMMhhhho','o...hmMmh...o','oo...hhh...oo','.o....h....o.','.oo...h...oo.','..ooo.h.ooo..','....ooooo....'],
 'recipes':['.....ggg.....','.....hod.....','.....hod.....','.....hod.....','....hoood....','...h...ood...','..h.....ood..','.hmmmmmmmmod.','.hmMmmmmmmod.','.hmmmmMmmmod.','..hmmmmmmod..','...hoooood...','.............'],
 'digitalis':['....oooo.....','...o....o....','..o......o...','..o.....mm...','..o....mMMm..','..o....mMMm..','..o.....m....','..o...mm.....','..g..mMMm....','..o..mMMm....','..o...m......','..o..........','..g..........'],
 'herbalism':['..........hh.','.......hhhoo.','.....hhhooo..','....hhoohoo..','...hhoohooo..','...hoohoood..','..hoohoood...','..ohhooood...','..hooood.....','..hoddd......','.o...........','o............','.............'],
 'brewing':['....h...h....','...h...h.....','....h...h....','.............','.ooooooooooo.','..mmMmmMmmm..','.hoooooooood.','.hoooooooood.','.hoooooooood.','.hoooooooood.','..hoooooood..','...ooooood...','..o.......o..'],
 'wildcraft':['....hhhh.....','..hhmmmmoo...','.hmmMMmmmmo..','.mmMMmmmMMmo.','hmmmmmmmMMmoo','ommMmmmmmmmoo','..oddddddo...','....hhod.....','....hood.....','....hood.....','...hoood.....','...hooood....','.............'],
 'warding':['.....hh......','..hhhoooood..','.hooooooooood','.hooomMooood.','.hoomMMMoood.','.hoommMmoood.','.hooomMooood.','.hoooomooood.','..hoooooood..','..hoooooood..','...hooood....','....hood.....','.....od......'],
 'bonding':['...oo...oo...','..hoo..hoo...','..hoo..hoo...','oo.o....o.oo.','hoo..hoo..hoo','hoo.hoooo.hoo','.o.hoooooo.o.','..hooooooood.','..hooooooood.','..ooooooood..','...oo..ood...','.............','.............'],
 'journal':['..........hh.','........hhho.','.......hhooo.','......hhohoo.','.....hhohoo..','....hhohood..','....hohooo...','...hohood....','...ohood.....','..ohdd.......','..o..........','.g...........','g............'],
 'people':['.....hho.....','....hoooo....','....hoooo....','....hoood....','.....ood.....','...hhoooo....','..hooooooo...','..hoooooood..','.hooooooood..','.hoooggoood..','.hoooooooood.','.hoooooooood.','.............'],
 'herbarium':['....mm.mm....','...mMMmMMm...','...mMmgmMm...','....mgggm....','...mMmgmMm...','...mMMmMMm...','....mmomm....','......o......','..hh..o......','..hoo.o.hh...','...oooohoo...','......ooo....','......o......'],
 'bestiary':['.............','....ooooo....','..ooh...hoo..','.oh..mmm..ho.','oh..mMMMm..ho','o..mMMdMMm..o','o..mMdddMm..o','oh..mMMMm..ho','.oh..mmm..ho.','..ooh...hoo..','....ooooo....','..o...o...o..','.............']}
KAP=['cover','recipes','digitalis','herbalism','brewing','wildcraft','warding','bonding','journal','people','herbarium','bestiary']; GRP=[0,1,1,2,2,2,2,2,3,3,3,3]
R.update(tcov=h('2a160e 4a2a16 6e4420 966428 bc8634 dca84a f4cc78 fff2c8'),torange=h('28120e 4a2016 703420 984e2a be6e38 dc9450 f4be80 fff0d0'),tbraun=h('1a0e10 301818 4a2620 66382a 845036 a87048 cc9a6c f0d0a8'),tblau=h('0c1024 161e3c 223056 324674 486094 6a86b4 98b2d4 d8e4f4'),tpink=h('24081e 460e36 6c1850 922468 b8387e d85c98 f090bc ffd0e4'))
TON=dict(cover='tcov',recipes='green',digitalis='lila',herbalism='leaf',brewing='torange',wildcraft='tbraun',warding='tblau',bonding='tpink',journal='bone',people='tcov',herbarium='teal',bestiary='lila')
def lesezeichen(b,x,y,kap,aktiv,zu,seed):
    L=46 if aktiv else 26; x0=x-(L-26); hh=20; r=TON[kap]; m=(b.x>=x0)&(b.x<x+26)&(b.y>=y)&(b.y<y+hh); u=b.x-x0; w=b.y-y
    m&=~((u<6)&(np.abs(w-9.5)<6-u))                                 # Schwalbenschwanz links
    n=fbm(b.w,b.h,3,seed); f=.36+.12*np.sin(u*.32+seed)+(n-.5)*.24+(.10 if aktiv else 0); f=np.where(w<2,f+.16,np.where(w>hh-3,f-.18,f)); f=np.where((u+w)%2==0,f+.025,f)
    sh=np.roll(np.roll(m,3,0),-1,1)&~m; b.dunkel(sh&(b.a[...,3]>0),(.55,.48,.56)); b.set(m,'grey' if zu else r,f*(.55 if zu else 1)); naht=m&((w==3)|(w==hh-4))&(u%4<2)&(u>7); b.set(naht,'grey' if zu else r,.30 if zu else .80)
    ix,iy=x0+(12 if aktiv else 8),y+4; Z={'o':(r,.86),'h':('bone',.97),'d':(r,.62),'m':('mag',.60),'M':('mag',.90),'g':('messing',.80)}; q=np.zeros((b.h,b.w),bool)
    for j,ro in enumerate(IC[kap]):
        for i,c in enumerate(ro):
            if c!='.' and ix+i<b.w: q[iy+j,ix+i]=True
    k=(edt(~q)<1.5)&~q&m; b.dunkel(k,(.30,.26,.36))
    for j,ro in enumerate(IC[kap]):
        for i,c in enumerate(ro):
            if c!='.' and ix+i<b.w: rr,v=Z[c]; b.a[iy+j,ix+i]=ramp('grey',v*.55) if zu else ramp(rr,v)
    if zu: 
        g=rng(seed)
        for s in range(3):
            X,Y=x0+6+s*8,y-1+g.random()*3; an=1.4+g.normal(0,.5)
            for t in range(26):
                an+=g.normal(0,.35); X+=math.cos(an); Y+=math.sin(an)
                if 0<=int(X)<b.w and y-2<=Y<y+hh+2: b.a[int(Y),int(X)]=ramp('moss',.52 if t%3 else .30); (t%6==2 and int(X)+1<b.w) and b.a.__setitem__((int(Y),int(X)+1),ramp('moss',.64))
        for X,Y in((x0+9,y+5),(x0+17,y+16)): edel(b,X,Y,2.4,'mag')
def rücken(b,var):
    r=VAR[var]['leder']
    for y0,y1 in((0,13),(337,360)):
        m=(b.x>=294)&(b.x<334)&(b.y>=y0)&(b.y<y1); b.relief(m,r,9,1.1,.40,.8,.22,9)
        for yy in((3,9) if y0==0 else (342,353)): q=(b.x>=296)&(b.x<332)&(np.abs(b.y-yy)<=1); b.relief(q,'messing',1.6,1,.58,.9)
def band(b,x=326,y0=322,y1=359):
    s=b.y-y0; cx=x+2.2*np.sin(s*.16); m=(np.abs(b.x-cx)<=5)&(b.y>=y0)&(b.y<=y1)&~((b.y>y1-6)&(np.abs(b.x-cx)<(b.y-(y1-6)))); u=(b.x-cx)/5; sh=np.roll(np.roll(m,2,0),3,1)&~m; b.dunkel(sh,(.55,.48,.58)); v=.50-.18*u+.14*np.sin(s*.30)+(np.abs(u+.45)<.18)*.20-(np.abs(u)>.86)*.16; b.set(m,'seide',v)
def buch(var='nacht',aktiv='herbarium',zu=('bonding',),tabs=True,dick=6):
    b=Bild(640,360); V=VAR[var]; al=np.ones((360,640),bool); leder(b,al,V['leder']); d=np.minimum(np.minimum(b.x,639-b.x),np.minimum(b.y,359-b.y)); b.dunkel(d<1,(.3,.26,.34)); b.set((d==1)&((b.x<4)|(b.y<4)),V['leder'],.74)
    k=(d==5); b.relief(d==5,'messing',1,1,.60,0,kontur=False); b.dunkel(d==6,(.5,.45,.55))
    for i in range(20,620,26) if tabs else ():                               # Prägung am unteren und rechten Rand
        if 288<i<340: continue
        yy=352; 
        if var=='bordeaux': 
            for dx,dy in((0,-2),(-1,-1),(0,-1),(1,-1),(-2,0),(0,0),(2,0),(-1,1),(1,1)): b.a[yy+dy,i+dx]=ramp('messing',.62-.06*dx)
        else:
            for dx,dy,v in((0,-3,.5),(0,-2,.7),(0,-1,.9),(0,0,.99),(0,1,.8),(0,2,.6),(0,3,.4),(-3,0,.5),(-2,0,.7),(-1,0,.9),(1,0,.8),(2,0,.6),(3,0,.4)) if (i//26)%2 else ((-1,-2,.8),(0,-3,.8),(-2,-1,.8),(-2,0,.7),(-2,1,.7),(-1,2,.6),(0,3,.6),(1,3,.5),(1,-3,.7)): b.a[yy+dy,i+dx]=ramp('messing',v*.8)
    rücken(b,var); m=(b.x>=9)&(b.x<620)&(b.y>=11)&(b.y<346); b.dunkel((edt(~((b.x>=8)&(b.x<622)&(b.y>=12)&(b.y<346)))<4)&~m,(.5,.45,.55))
    stapel(b,14,12,296,326,'l',dick); stapel(b,318,12,296,326,'r',dick); f=(b.x>=308)&(b.x<320)&(b.y>=12)&(b.y<340); b.set(f,V['leder'],.10)
    papier(b,14,12,298,326,'l',5); papier(b,316,12,298,326,'r',9); f=(b.x>=312)&(b.x<316)&(b.y>=12)&(b.y<339); b.set(f,V['leder'],.16+.10*(b.x==313)); fad=f&((b.y%40)<7)&(b.x>312)&(b.x<315); b.set(fad,'perg',.46-.14*(b.x>313)); 
    y=45; g=-1; T=[]
    for i,kn in enumerate(KAP):
        if g>=0 and GRP[i]!=g: y+=6
        g=GRP[i]; T.append((y,kn,i)); y+=21
    if not tabs: T=[]
    for y,kn,i in T:
        if kn!=aktiv: lesezeichen(b,614,y,kn,False,kn in zu,i+3)
    for x,y,sx,sy in((2,2,1,1),(637,2,-1,1),(2,357,1,-1),(637,357,-1,-1)): 
        ecke(b,x,y,sx,sy,54 if sx>0 else 40,V['stein'])
    for y,kn,i in T:
        if kn==aktiv: lesezeichen(b,614,y,kn,True,False,i+3)
    band(b); return b
def zierlinie(b,x,y,w):
    for i in range(w): b.a[y,x+i]=(*hx('9c6834'),255)
    m=x+w//2
    for dx,dy,c in((0,-3,'d9a441'),(-1,-2,'d9a441'),(0,-2,'f4cc78'),(1,-2,'d9a441'),(-2,-1,'d9a441'),(-1,-1,'f4cc78'),(0,-1,'fff6dc'),(1,-1,'d9a441'),(2,-1,'9c6834'),(-1,0,'d9a441'),(0,0,'d9a441'),(1,0,'9c6834'),(0,1,'9c6834')): b.a[y+dy+1,m+dx]=(*hx(c),255)
    for s in(-1,1):
        for t in range(9): b.a[y-1-(t in(3,4,5)),m+s*(6+t)]=(*hx('9c6834'),255)
def rosenbild(b,ox,oy):
    """Botanische Tafel: Blutrose, gemalt mit Tusche-Kontur."""
    im=Img(150,206); g=rng(4)
    def stiel(P,w0,w1,s): limb(im,P,w0,w1,'green' if False else 'leaf',seed=s,streak=5,hi=.72)
    def blatt(x,y,an,l,w,v):
        for t in np.arange(0,l,.5):
            q=t/l; ww=w*math.sin(math.pi*q**.8); cx,cy=x+math.cos(an)*t,y+math.sin(an)*t+3*q*q
            for j in np.arange(-ww,ww+.01,.5):
                z=(int(t*1.1)%5==0) and abs(j)<ww-.6; im.p(cx-math.sin(an)*j,cy+math.cos(an)*j,ramp('leaf',v+(.16 if j*(1 if math.cos(an)>0 else -1)<0 else -.06)-(.20 if abs(j)<.4 else 0)-(.10 if z else 0)-(.18 if ww-abs(j)<.6 else 0)))
    stiel([(76,204),(72,160),(80,118),(75,70)],5,3.4,1); stiel([(74,150),(100,132),(116,104)],3.4,2.4,2); stiel([(77,120),(56,104),(40,92)],3,2,3)
    for x,y,s in((71,188,-1),(76,172,1),(72,142,-1),(80,128,1),(78,98,1),(74,88,-1),(92,139,1),(108,119,1),(60,107,-1)):
        for t in range(5): im.p(x+s*(2+t),y-t*.7,ramp('red',.62-.06*t)); im.p(x+s*(2+t),y+1-t*.5,ramp('red',.30)) if t<3 else None
    for a in((72,176,2.7,34,9,.50),(74,168,.35,36,10,.46),(76,136,2.9,28,8,.54),(98,132,.75,26,7,.44),(80,112,.1,26,7,.48),(58,104,2.3,24,7,.50),(110,112,.2,20,6,.44),(48,97,3.5,18,5,.52)): blatt(*a)
    def rose(cx,cy,r,seed):
        for i in range(5): blatt(cx+math.cos(i*1.25+.3)*r*.5,cy+r*.55,.3+i*.65,r*.72,r*.16,.42)
        y,x=np.mgrid[0:im.h,0:im.w]; L=[(1.0,5,.3),(.86,5,.95),(.70,4,.2),(.55,4,.9),(.40,3,.1),(.27,3,1.1),(.16,2,.4)]
        for k,(f,n,ph) in enumerate(L):
            for i in sorted(range(n),key=lambda i:math.sin(ph+i*6.283/n)):
                a=ph+i*6.283/n+seed; px,py=cx+math.cos(a)*r*f*.52,cy+math.sin(a)*r*f*.46-k*r*.03; ra,rb=r*f*.60,r*f*.52; dx,dy=(x+.5-px)/ra,(y+.5-py)/rb; e=dx*dx+dy*dy; m=e<=1
                aus=(dx*math.cos(a)+dy*math.sin(a)); v=.20+.025*k+.20*aus-.13*dx-.19*dy+.05*np.sin(np.arctan2(dy,dx)*9); v=np.where(e>.80,np.where(aus>.15,v+.20,.06),v)
                for Y,X in zip(*np.where(m)): im.p(X,Y,ramp('red' if k<5 else 'mag',v[Y,X]-(.06 if k>=5 else 0)))
        for i in range(18): t=i/18*7; im.p(cx+math.cos(t)*t*.45*r/38,cy-r*.19+math.sin(t)*t*.36*r/38,ramp('mag',.86-.02*i))
    rose(74,44,38,.2); rose(118,92,17,1.1)
    # Knospe
    for t in np.arange(0,18,.5):
        q=t/18; ww=6.5*math.sin(math.pi*min(1,q*.86+.14))
        for j in np.arange(-ww,ww,.5): im.p(38+j-(t*.25),92-t,ramp('red',.50-.05*j-(.2 if abs(j-1)<.5 else 0)))
    for s in(-1,0,1): blatt(37,93,-1.6+s*.55,13,3,.5)
    a=im.a; al=a[...,3]>0; k=(edt(~al)<1.01)&~al; S=np.roll(np.roll(al,4,0),4,1)&~al&~k                 # Tuschekontur, Schatten auf dem Papier
    hh,w=al.shape; t=b.a[oy:oy+hh,ox:ox+w]; t[S,:3]=(t[S,:3]*[.86,.80,.78]).astype(np.uint8); t[k]=(*hx('360e24'),255); t[al]=a[al]
def fotoecken(b,x,y,w,hh,g=17):
    """Herbarbogen: eingelegtes Blatt, das vier geklebte Papierecken halten."""
    m=(b.x>=x)&(b.x<x+w)&(b.y>=y)&(b.y<y+hh); rau=(fbm(b.w,b.h,5,31)-.5); d=np.minimum(np.minimum(b.x-x,x+w-1-b.x),np.minimum(b.y-y,y+hh-1-b.y)); blatt=m&(d+rau*2.4>0)
    b.dunkel(np.roll(np.roll(blatt,2,0),2,1)&~blatt,(.80,.74,.70)); t=b.a[blatt,:3].astype(float); b.a[blatt,:3]=(t*.62+np.array([248,238,214])*.38).astype(np.uint8); rand=blatt&(d+rau*2.4<=1); b.dunkel(rand,(.86,.79,.72))
    for sx,sy,cx,cy in((1,1,x-3,y-3),(-1,1,x+w+2,y-3),(1,-1,x-3,y+hh+2),(-1,-1,x+w+2,y+hh+2)):
        u,v=(b.x-cx)*sx,(b.y-cy)*sy; e=(u>=0)&(v>=0)&(u+v<g+rau*2.2); b.dunkel(np.roll(np.roll(e,2,0),1,1)&~e,(.74,.66,.64))
        b.set(e,'perg',.50+.10*(sy>0)+rau*.22-.10*((u+v)>g-4)); b.a[e&((u==0)|(v==0))]=(*hx('6a4630'),255); b.a[e&~(np.roll(e,-sx,1)&np.roll(e,-sy,0))&(u>0)&(v>0)]=(*hx('6a4630'),255)
        n=e&(np.abs(u+v-(g-5))<1)&((u-v)%4<2)&(u>1)&(v>1); b.a[n]=(*hx('9c6834'),255)
def eintrag(b):
    """Doppelseite eines Herbarium-Eintrags."""
    text(b,30,26,'Herbarium','sepia'); text(b,30+breite('Herbarium')+6,26,'· Garten','sepia'); t='Blutrose'; text(b,30,42,t,'titel'); zierlinie(b,30,60,258)
    fotoecken(b,74,72,172,226); rosenbild(b,86,80); text(b,176,284,'rosa noctis','spiel') if False else None
    x=334; text(b,x,26,'Wuchs','titel'); text(b,x+232-breite('3 von 3 bekannt')+12,26,'3 von 3 bekannt','sepia'); zierlinie(b,x,44,248)
    st=Image.open(ASSETS/'plants'/'blood_rose_stages.png').convert('RGBA'); w=st.width//4
    for i in range(4):
        cx=x+22+i*62; c=st.crop((w*i,0,w*i+w,64)); bb=c.getbbox(); b.kleb(c.crop(bb),cx-(bb[2]-bb[0])//2+4,113-(bb[3]-bb[1]))
        for k in range(-20,21): (rng(i*50+k+99).random()<.86) and b.a.__setitem__((114+(k%7==0),cx+4+k),(*hx('4e3446'),255))
        for k in range(8): 
            if i<3: b.a[107,cx+34+k-2]=(*hx('92745a'),255)
    for i in range(3):
        for dx,dy in((0,-2),(1,-1),(2,0),(1,1),(0,2)): b.a[107+dy,x+22+i*62+38+dx+2]=(*hx('92745a'),255)
    y=text(b,x,134,'Bordeauxrote Blüten mit magentafarbenem Herz.','spiel',244); y=text(b,x,y+5,'Dornig, langsam und stur.','spiel',244); y=text(b,x,y+5,'Richtig gebraut, hält sie die Nacht fest.','spiel',244)
    y+=12; zierlinie(b,x,y,248); y+=9; text(b,x,y,'Daraus wird','titel'); y+=20
    for i,(ic,na) in enumerate((('potion_endless_night','Ewige Nacht'),('seed_blood_rose','Blutrosensamen'))):
        cx,cy=x+13,y+12+i*30; g=np.abs(np.hypot(b.x+.5-cx,b.y+.5-cy)-12.4)<.6; b.a[g]=(*hx('9c6834' if i==0 else '4e3446'),255); b.kleb(Image.open(ASSETS/'items'/(ic+'.png')).convert('RGBA'),cx-8,cy-8); text(b,x+32,cy-8,na,'text')
    text(b,32,316,'59','sepia'); text(b,596-breite('60'),316,'60','sepia')
def zu(var):
    """Geschlossener Einband von vorn, für Lesepult, HUD und Vorschau."""
    b=Bild(196,236); V=VAR[var]; S=(b.x>=14)&(b.x<184)&(b.y>=16)&(b.y<226); 
    hinten=(b.x>=18)&(b.x<188)&(b.y>=20)&(b.y<231); b.relief(hinten,V['leder'],3,1,.24,.6); bl=(b.x>=20)&(b.x<183)&(b.y>=22)&(b.y<227); b.set(bl,'perg',np.where(b.x>=178,.72-.26*(b.x%2),.72-.26*(b.y%2))+(fbm(b.w,b.h,14,8)-.5)*.3); 
    m=(b.x>=10)&(b.x<178)&(b.y>=8)&(b.y<220); leder(b,m,V['leder'],7); d=np.minimum(np.minimum(b.x-10,177-b.x),np.minimum(b.y-8,219-b.y)); b.dunkel(m&(d<1),(.3,.26,.34)); b.set(m&(d==1)&((b.x<14)|(b.y<12)),V['leder'],.72); b.dunkel(m&(d==1)&((b.x>174)|(b.y>216)),(.6,.55,.62))
    r=(b.x>=10)&(b.x<27)&m; b.relief(r&(d>0),V['leder'],8,1.1,.40,.8,.22,9)
    for y in(34,80,142,190): b.relief((b.x>=9)&(b.x<30)&(np.abs(b.y-y)<=3),'messing',2.6,1,.56,.9)
    b.dunkel((b.x>=28)&(b.x<30)&m,(.45,.4,.5))
    e=m&(b.x>=38)&(np.abs(np.minimum(np.minimum(b.x-38,169-b.x),np.minimum(b.y-16,211-b.y)))<1); b.set(e,'messing',.52); e2=m&(b.x>=42)&(np.abs(np.minimum(np.minimum(b.x-42,165-b.x),np.minimum(b.y-20,207-b.y)))<1)&((b.x+b.y)%4<2); b.set(e2,'messing',.40)
    cx,cy=103.5,108; D=np.hypot(b.x+.5-cx,(b.y+.5-cy)); an=np.arctan2(b.y+.5-cy,b.x+.5-cx)
    b.relief(np.abs(D-45)<1.6,'messing',1.6,1,.56,.9); b.relief(np.abs(D-33)<1.1,'messing',1.2,1,.50,.8)
    for i in range(8):                                        # Mondphasen im Ring
        a=-math.pi/2+i*math.pi/4; X,Y=cx+math.cos(a)*39,cy+math.sin(a)*39; q=np.hypot(b.x+.5-X,b.y+.5-Y); s=(b.x+.5-X); ph=math.cos(i*math.pi/4); hell=(q<4.6)&((s>ph*4.6) if i<4 else (s<-ph*4.6)) if i not in(0,4) else ((q<4.6) if i==4 else (np.abs(q-4)<.7)); b.set(q<5.2,V['leder'],.10); b.set(hell,'bone' if i==4 else 'messing',.90 if i==4 else .74); b.set((np.abs(q-5)<.55),'messing',.44)
    for n_,off,l_,br in((4,math.pi/4,25,.42),(4,0,31.5,.50)):
        q=(an-off+math.pi/n_)%(2*math.pi/n_)-math.pi/n_; quer=np.abs(np.sin(q))*D; lg=np.cos(q)*D; st=(quer<(l_-lg)*br)&(lg<l_)&(lg>0); b.relief(st,'messing',5,1.2,.50 if off else .60,1.0); b.dunkel(st&(quer<.6),(.72,.66,.6)); b.relief(np.hypot(b.x+.5-cx,b.y+.5-cy)<14.5,'messing',4,1.2,.60,1.0); edel(b,cx,cy,10.4,V['stein'])
    if var=='bordeaux':                                       # Fingerhut-Ranken oben und unten
        for s in(-1,1):
            for t in range(46):
                X=cx+s*(4+t); Y=cy+66+10*math.sin(t*.09)-t*.12; b.a[int(Y),int(X)]=ramp('messing',.62); b.a[int(Y)+1,int(X)]=ramp('messing',.36)
                if t%8==5:
                    for j,z in enumerate(('.o.','ooo','ooo','o.o')):
                        for i,c in enumerate(z): c=='o' and b.a.__setitem__((int(Y)+3+j,int(X)+i-1),ramp('messing',.78-.10*j))
    else:                                                     # Sternbild
        g=rng(6); P=[(-44,66),(-26,78),(-6,68),(12,80),(30,70),(46,78),(-48,-70),(-30,-80),(-12,-72),(8,-82),(28,-72),(48,-80)]
        for A,B in list(zip(P[:6],P[1:6]))+list(zip(P[6:],P[7:])): 
            for t in np.linspace(0,1,24)[2:-2]: b.a[int(cy+A[1]+(B[1]-A[1])*t),int(cx+A[0]+(B[0]-A[0])*t)]=ramp('messing',.40)
        for i,(x,y) in enumerate(P):
            for dx,dy,v in((0,0,.99),(1,0,.8),(-1,0,.8),(0,1,.7),(0,-1,.9))+(((0,-2,.6),(0,2,.5),(2,0,.5),(-2,0,.6)) if i%3==0 else ()): b.a[int(cy+y+dy),int(cx+x+dx)]=ramp('messing',v)
        for _ in range(26): x,y=int(44+g.random()*118),int(24+g.random()*180); (np.hypot(x-cx,y-cy)>50) and b.a.__setitem__((y,x),ramp('messing',.34+.3*g.random()))
    ecke(b,177,8,-1,1,42,V['stein']); ecke(b,177,219,-1,-1,42,V['stein']); ecke(b,31,8,1,1,34,V['stein']); ecke(b,31,219,1,-1,34,V['stein'])
    band(b,128,218,235); return b
if __name__=='__main__':
    Z=Path(sys.argv[1]); 
    for v in VAR: b=buch(v); eintrag(b); b.pil().save(Z/f'buch_{v}.png'); zu(v).pil().save(Z/f'einband_{v}.png')
