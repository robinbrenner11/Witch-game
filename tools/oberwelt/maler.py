"""Malt die Landschaft der Oberwelt als ein zusammenhängendes Bild (Boden, Klippen, Wasser, Wege) im Baumstil und leitet
daraus Kollision, unsichtbare Boden-Kacheln und Baumplätze ab. Aufruf: python tools/oberwelt/maler.py
Kacheln können nur eckige Klippen und Ufer; hier sind die Formen frei. Danach baut bauen.gd die Szene daraus."""
import sys,json,math
from pathlib import Path
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'docs'/'art'/'baumstil'))
from stil import *
import karte as K
from feinschliff import felsblock
OUT=ASSETS/'environment'/'world'; DATA=Path(__file__).parent/'daten'; OUT.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
S=3.2; X0,Y0,BW,BH=K.AUSSCHNITT; W,H=int(BW*S),int(BH*S)
R['sand']=h('1a1214 2c1d1c 463028 63463a 84624a a48060 c0a07a d8c09c'); R['floor']=h('120c16 1b1320 261a27 33232d 432f36 574043 72574f 947466')
R['wiese']=h('0f161a 17241f 213626 2f4a2c 436034 5c763e 7e924e a8b468'); R['lily']=h('0c1a20 14302a 20483a 34663e 548644 7ea84c acca62 dcec94'); R['fels']=h('100d18 1b1826 2a2636 3c374a 524c62 6c667c 8e8898 b4aeb4')
RA={k:np.array([c[:3] for c in v],np.uint8) for k,v in R.items()}
P=lambda x,y:((x-X0)*S,(y-Y0)*S)
def col(r,v): return RA[r][np.clip((np.asarray(v)*8).astype(int),0,7)]
def nz(s,seed,sy=None,w=None,hh=None):
    w,hh=w or W,hh or H; sy=sy or s; g=np.random.default_rng(seed).random((int(hh/sy)+4,int(w/s)+4)).astype(np.float32)
    big=cv2.resize(g,(int(g.shape[1]*s),int(g.shape[0]*sy)),interpolation=cv2.INTER_CUBIC); o=int(s),int(sy); return np.clip(big[o[1]:o[1]+hh,o[0]:o[0]+w],0,1)
def fb(s,seed,sy=None): sy=sy or s; return nz(s,seed,sy)*.55+nz(max(s/2,1.5),seed+1,max(sy/2,1.5))*.3+nz(max(s/4,1.2),seed+2,max(sy/4,1.2))*.15
def smooth(pts,closed=True,n=10):
    p=np.array([P(*q[:2]) for q in pts],float); N=len(p); o=[]
    for i in range(N if closed else N-1):
        g=lambda j:p[j%N] if closed else p[min(max(j,0),N-1)]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return np.array(o)
def fill(pts): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(smooth(pts)).astype(np.int32)],1); return m>0
def sdf(m): m=m.astype(np.uint8); return cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)
def rough(m,a,s,seed): return sdf(m)+(fb(s,seed)-.5)*a>0
def line_d(pts):
    """Abstand zur Linie; Breite je Punkt möglich: gibt (Abstand - halbe Breite, Strecke) zurück."""
    q=smooth(pts,False,12); m=np.ones((H,W),np.uint8); cv2.polylines(m,[np.round(q).astype(np.int32)],False,0,1); return cv2.distanceTransform(m,cv2.DIST_L2,5)
def hsh(a,b,s): x=(a.astype(np.int64)*73856093)^(b.astype(np.int64)*19349663)^(s*83492791); x=(x^(x>>13))*1274126177&0x7fffffff; return ((x^(x>>16))&0xffff)/65535.
def voro(u,v,cu,cv,seed,jit=.8):
    """Steine: d2-d1 (Fuge = klein), Zufall je Stein, Lage im Stein."""
    gu,gv=np.floor(u/cu).astype(int),np.floor(v/cv).astype(int); b1=np.full(u.shape,9e9); b2=b1.copy(); rid=np.zeros(u.shape); ox=np.zeros(u.shape); oy=np.zeros(u.shape)
    for i in(-1,0,1):
        for j in(-1,0,1):
            a,b=gu+i,gv+j; px=(a+.5+(hsh(a,b,seed)-.5)*jit); py=(b+.5+(hsh(a,b,seed+1)-.5)*jit); dx,dy=u/cu-px,v/cv-py; d=np.hypot(dx,dy); n=d<b1
            b2=np.where(n,b1,np.minimum(b2,d)); rid=np.where(n,hsh(a,b,seed+2),rid); ox=np.where(n,dx,ox); oy=np.where(n,dy,oy); b1=np.where(n,d,b1)
    return b2-b1,rid,ox,oy
def above(m):
    """Senkrechter Abstand zum letzten Pixel von m darüber (groß, wenn keiner)."""
    y=np.arange(H)[:,None]; i=np.where(m,y,-10**6); return y-np.maximum.accumulate(i,0)
C=np.zeros((H,W,3),np.uint8); yy,xx=np.mgrid[0:H,0:W]
def put(m,r,v): C[m]=col(r,v[m] if np.ndim(v) else v)
def stamp(x,y,c):
    x,y=np.floor(x).astype(int),np.floor(y).astype(int); k=(x>=0)&(x<W)&(y>=0)&(y<H); C[y[k],x[k]]=c[k]
print('Masken')
tal=rough(fill(K.TAL),9,26,11); schl=rough(fill(K.SCHLUCHT),7,16,12)&~tal; plat=~tal&~schl
dP=above(plat); dS=above(schl); 
wand1=tal&(dP<=K.KLIPPE)&(dP<dS); wand2=tal&(dS<=K.KLIPPE-20)&(dS<=dP); wand3=schl&(dP<=K.SCHLUCHT_WAND)&(dP>0); wand=wand1|wand2|wand3
wh=np.where(wand3,K.SCHLUCHT_WAND,np.where(wand2,K.KLIPPE-20,K.KLIPPE)).astype(float); wd=np.where(wand2,dS,dP).astype(float)
insel=rough(fill(K.INSEL),6,14,14); see0=rough(fill(K.SEE),8,20,13); see=see0&~insel&~wand&tal
# Bach mit wechselnder Breite: Kreise entlang der Mitte
b=np.zeros((H,W),np.uint8); q=[(*P(x,y),w*S/2) for x,y,w in K.BACH]; mitte=[]
for (a,c) in zip(q,q[1:]):
    for t in np.linspace(0,1,40,endpoint=False): u=[a[i]+(c[i]-a[i])*t for i in range(3)]; mitte.append(u); cv2.circle(b,(int(u[0]),int(u[1])),int(u[2]),1,-1)
bach=rough(b>0,8,13,15); bach&=(~tal)|(wand2|(yy<P(0,300)[1])&see0)
land=~see&~bach&~wand
wege=np.full((H,W),1e4,np.float32); platten=np.full((H,W),1e4,np.float32)
for pts,w,art in K.WEGE:
    d=line_d(pts)-w*S/2; 
    if art=='weg': wege=np.minimum(wege,d)
    else: platten=np.minimum(platten,d)
rx,ry,rr,rw=K.RONDELL; cx,cy=P(rx,ry); platten=np.minimum(platten,np.abs(np.hypot(xx-cx,(yy-cy)*1.12)-rr*S)-rw*S/2)
wn=(fb(13,16)-.5)*13+(fb(4.5,215)-.5)*7; weg=(wege+wn<0)&land; plt=(platten+(fb(8,17)-.5)*7<0)&land
wald=np.zeros((H,W),bool)
for p in K.WALD: wald|=fill(p)
for lx,ly,lr,_ in K.LICHTUNGEN: wald&=~(np.hypot(xx-P(lx,ly)[0],(yy-P(lx,ly)[1])*1.3)<lr*S+14)
wald=(sdf(wald)+(fb(34,18)-.5)*46>0)&land; wald&=(wege>10)&(platten>10)
beet=np.zeros((H,W),bool)
for c,r,w,hh in K.BEETE: beet[r*32-3:(r+hh)*32+5,c*32-3:(c+w)*32+3]=True
zx,zy,za,zb=K.ZAUN; zcx,zcy=P(zx,zy); garten=((xx-zcx)/(za*S))**2+((yy-zcy)/(zb*S))**2<1
print('Boden')
big=fb(120,20); mid=fb(30,21); fine=fb(5,22); mix=fb(60,23)
v=.24+.30*mid+.22*(big-.5)+.16*(fine-.5); hell=np.clip(1-np.maximum(np.minimum(wege,platten),0)/70,0,1)*.07; v=v+hell+garten*.05
C[:]=col('grass',v); m=mix+(fine-.5)*.3>.44; put(m,'wiese',v-.01)
fv=.27+.36*mid+.20*(fine-.5)+.16*(big-.5); put(wald,'floor',fv)
# Waldboden: Moospolster, Laubteppich und Nadelstreu wechseln sich ab, statt einer dunklen Fläche
mo_=fb(52,231)+(fine-.5)*.42; put(wald&(mo_>.60),'moss',.20+.34*mid+.22*(fine-.5)); put(wald&(mo_>.55)&(mo_<=.60)&(fine>.52),'moss',.24+.2*mid)
la_=fb(66,235)+(nz(2.2,236)-.5)*.5; m=wald&(la_>.66)&(mo_<.55); put(m,'warm',.20+.30*mid+.30*(fine-.5)); m&=nz(1.6,237)>.62; put(m,'autumn',.34+.3*(fine-.5))
edge=(sdf(wald)>-14)&(sdf(wald)<6)&(fine+mid*.6>.86)&land; put(edge,'moss',v-.04)
# Weg: Erde mit eingetretenen Steinen
def pfad(m,d,cu,cv,seed,r,lo,stein,breite):
    """stein: Anteil der Steine, Zahl oder Karte. breite: halbe Wegbreite, damit die Mitte heller getreten ist."""
    u,w=xx[m]+(nz(9,seed)[m]-.5)*6,yy[m]+(nz(9,seed+1)[m]-.5)*6; g,rid,ox,oy=voro(u,w,cu,cv,seed); mitte=np.clip(-d[m]/breite,0,1); vv=lo-.07+.17*mitte+.30*(mid[m]-.5)+.24*(fine[m]-.5)
    if np.ndim(stein): stein=stein[m]*(1-.55*mitte)
    st=(rid<stein)&(g>.16+.1*(d[m]>-7)); vs=lo+.10+.20*(rid*7%1-.5)-.30*ox-.42*oy; fu=(rid<stein)&~st&(oy>.1); vv=np.where(st,vs,np.where(fu,lo-.20,vv)); vv-=np.clip((d[m]+6)/6,0,1)*.10; C[m]=col(r,vv)
    return np.where(st,1,0)
sk=np.clip((fb(78,241)-.42)*4,0.05,.62); pfad(weg,wege+wn,15,10,30,'sand',.48,sk,20.); pst=pfad(plt,platten,17,12,34,'sand',.55,.86,19.)
fu=np.zeros((H,W),bool); fu[plt]=pst==0; fu&=(fb(26,243)>.52)&(fine>.36); put(fu,'moss',.40+.34*(fine-.5))                     # Moos in den Fugen
# Trittspuren: kleine Mulden links und rechts der Mitte
g=rng(245)
for pts,w_,art in K.WEGE:
    if art!='weg': continue
    q=smooth(pts,False,60); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q,axis=0).T))]); s_=1
    for t in np.arange(8,L[-1],15):
        i=min(int(np.searchsorted(L,t)),len(q)-2); dx,dy=q[i+1]-q[i]; n=math.hypot(dx,dy)+1e-6; s_=-s_
        if g.random()<.34: continue
        x,y=q[i][0]-dy/n*3.6*s_+g.normal(0,1.2),q[i][1]+dx/n*3.6*s_+g.normal(0,1.2)
        for a in range(-2,3):
            for b_ in range(-1,3):
                X,Y=int(x+a),int(y+b_)
                if 0<=X<W and 0<=Y<H and weg[Y,X] and (a/2.2)**2+(b_/1.4)**2<=1.1: C[Y,X]=(C[Y,X]*(.80 if b_<1 else 1.10)).clip(0,255).astype(np.uint8)
def pflaster(w,hh,seed):
    # Pflaster für den Brückensteg: gleiche Steine wie der Gartenweg
    b,a=np.mgrid[0:hh,0:w].astype(float); g,rid,ox,oy=voro(a,b,17,12,seed,.8); vv=.62+.20*(rid-.5)-.30*ox-.42*oy; vv=np.where(g<.14,.20,vv)+.16*(fine[:hh,:w]-.5); return col('sand',vv)
np.save(Path(__file__).parent/'zwischenstand'/'pflaster.npy',pflaster(300,48,36))
# Kante des Wegs: oben dunkel (liegt tiefer), unten Lichtsaum
allw=weg|plt; up=np.roll(allw,1,0); put(allw&~up&(fb(9,251)>.40),'earth',.20)
rs_=weg&(wege+wn>-7)&(fb(17,253)>.56)&(fine>.42); put(rs_,'moss',.42+.40*(fine-.5)); rs_=plt&(platten>-5)&(fb(15,254)>.60)&(fine>.46); put(rs_,'moss',.42+.40*(fine-.5))   # Moos wächst vom Rand herein
put(np.roll(allw,1,0)&~allw&land&~wald,'wiese',v+.16)
print('Beete')
for c,r,w,hh in K.BEETE:
    x0,y0,x1,y1=c*32-5,r*32-5,(c+w)*32+5,(r+hh)*32+8; g=rng(c*7+r)          # Holzrahmen AUSSEN um die Kacheln, sonst verdeckt ihn ein gewecktes Beet
    sy=slice(y0,y1); sx=slice(x0,x1); furche=.64+.20*np.sin((yy[sy,sx]-y0)*2*np.pi/10.7)+.30*(fine[sy,sx]-.5)+.14*(mid[sy,sx]-.5); C[sy,sx]=col('earth',furche)
    n=nz(26,40+c,3)[sy,sx]; ww,hw=x1-x0,y1-y0; Y,Xx=np.mgrid[0:hw,0:ww]; B=np.zeros((hw,ww),bool)
    top=Y<5; bot=Y>=hw-8; le=Xx<5; ri=Xx>=ww-5; B=top|bot|le|ri; vb=.60+.5*(n-.5)-.10*ri+np.where(top,.10-.05*Y,0)+np.where(bot,.16-.07*(Y-hw+8),0); vb=np.where((Xx%37==0)&(top|bot),.12,vb); vb=np.where((bot&(Y==hw-8))|(top&(Y==4))|(le&(Xx==4)),.12,vb)
    a=C[sy,sx]; a[B]=col('wood',vb)[B]; C[sy,sx]=a; C[y0+5:y0+9,x0+5:x1-5]=(C[y0+5:y0+9,x0+5:x1-5]*.70).astype(np.uint8); y2=min(y1+5,H); C[y1:y2,x0+2:x1+3]=(C[y1:y2,x0+2:x1+3]*.6).astype(np.uint8)
print('Klippen')
def felswand(m,d,hh,seed):
    ux=xx+(nz(18,seed)-.5)*14; vy=d+(nz(24,seed+1)-.5)*10; g,rid,ox,oy=voro(ux[m],vy[m],27,17,seed+2,.75); g2,r2,o2,p2=voro(ux[m],vy[m],11,8,seed+5,.8)
    lip=np.where(m,yy-d,0).astype(np.float32); den=cv2.blur(m.astype(np.float32),(41,1))+1e-6; ls=cv2.blur(lip,(41,1))/den; sl=np.clip((np.roll(ls,-12,1)-np.roll(ls,12,1))/24.,-1.4,1.4); sl=np.where(np.roll(m,-12,1)&np.roll(m,12,1),sl,0)
    q=(d/hh)[m]; vv=.47+.16*(rid-.5)-.24*ox-.30*oy+.10*(r2-.5)+.10*sl[m]-.17*q+.24*(fine[m]-.5); vv=np.where(g<.10,.10+.1*fine[m],np.where((g2<.09)&(r2>.45),vv-.16,vv)); vv=np.where(d[m]>hh-5,vv-.14,vv)
    C[m]=col('fels',vv)
    ms=m&(fb(15,seed+8)>.60+.10*(d/hh))&(fine>.42); put(ms,'moss',.62-.42*(d/hh)+.3*(fine-.5))
    ov=m&(d<=3+nz(4,seed+9,99)*9); put(ov,'wiese',.70-.055*d+.35*(fine-.5))
felswand(wand1,wd,K.KLIPPE,50); felswand(wand2,wd,K.KLIPPE-20,60); felswand(wand3,wd,K.SCHLUCHT_WAND,70)
# Oberkante: Steine und Gras, Fuß: Schatten und Geröll
lipu=plat&(sdf(plat)<4); sd=sdf(~(wand|bach|see)); fussd=above(wand); fuss=land&(fussd<=16)
for i,k in((5,.50),(10,.66),(16,.82)): mm=land&(fussd<=i)&(fussd>(0 if i==5 else i-5 if i==10 else 10)); C[mm]=(C[mm]*[k,k,k+.08]).clip(0,255).astype(np.uint8)
print('Wasser')
ufer=sdf(see); n1=fb(46,80); wv=.56-.24*np.clip(ufer/120,0,1)+.12*(n1-.5); 
ring=np.hypot(xx-P(565,460)[0],(yy-P(565,460)[1])*1.35); welle=((ring/15+ (fb(70,81)-.5)*5)%1<.12)&(fb(20,82,5)>.52); wv=np.where(welle,wv+.13,wv); kl=(nz(16,83,2.2)>.80)&(fine>.4); wv=np.where(kl,wv+.09,wv); wv=np.where(nz(20,84,3)<.14,wv-.09,wv)
put(see,'water',wv+.04*(nz(3,85)-.5)); sp=see&(above(insel)<44)&(nz(30,86,2.5)>.34); put(sp,'water',.12+.08*mid)
sch=see&(above(wand|land)<=7); put(sch,'water',.10)                              # Schatten der Uferkante
def ufersteine(l,w,br,seed):
    d=sdf(w); m=l&(d>-br-(nz(12,seed)-.5)*5)&~wand&(above(wand)>3); g,rid,ox,oy=voro(xx[m],yy[m],12,9,seed,.8); vv=.50+.2*(rid-.5)-.34*ox-.44*oy; C[m]=col('fels',np.where(g<.12,.08,vv)); mo=m&(fb(9,seed+4)>.60); put(mo,'moss',.55+.4*(fine-.5)); return m
st=ufersteine(land,see,8,90)|ufersteine(land,bach,10,94)
ab=see&(above(land|st)>0)&(above(land|st)<=6)&~insel; g_,r_,ox_,oy_=voro(xx[ab],yy[ab],11,30,97); C[ab]=col('fels',.30+.16*(r_-.5)-.2*ox_-.02*above(land|st)[ab])
gischt=see&(ufer<3.2)&(above(land|st)>6)&(nz(10,98)>.34); put(gischt,'water',.80); put(see&(ufer>=3.2)&(ufer<5)&(above(land|st)>6)&(nz(10,99)>.6),'water',.62)
put(bach,'water',.45+.3*(fine-.5))
print('Gras')
g=rng(100); n=int(W*H/15); tx,ty=g.random(n)*W,g.random(n)*H; ix,iy=tx.astype(int),ty.astype(int); dicht=np.where(wald,.10,1.)*np.where(allw,.0,1.)*np.where(beet,0,1.)*land*np.where(st,.25,1.)
k=g.random(n)<dicht[iy,ix]; tx,ty,ix,iy=tx[k],ty[k],ix[k],iy[k]; o=np.argsort(ty); tx,ty,ix,iy=tx[o],ty[o],ix[o],iy[o]; n=len(tx); print(n,'Büschel')
z=g.random(n); hi=(3+z*4+3*(mid[iy,ix]>.62)*g.random(n)).astype(int); ws=(mix+(fine-.5)*.3>.44)[iy,ix]; bv=v[iy,ix]; sl=g.normal(0,.2,n); T=10; A=[]
bl=np.array([-1,0,1]); BX=np.repeat(np.arange(n),3*T); kk=np.tile(np.repeat(bl,T),n); tt=np.tile(np.arange(T),3*n); hb=hi[BX]-np.abs(kk); ok=tt<hb; BX,kk,tt,hb=BX[ok],kk[ok],tt[ok],hb[ok]
px=tx[BX]+kk*1.4+(sl[BX]+kk*.28)*tt; py=ty[BX]-tt; vv=bv[BX]*.72+.05+.12*z[BX]+.30*tt/np.maximum(hb,1); c=np.where(ws[BX][:,None],col('wiese',vv),col('grass',vv)); 
kx,ky=np.clip(px.astype(int),0,W-1),np.clip(py.astype(int),0,H-1); frei=~(allw|beet)[ky,kx]|((tt>1)&(allw[ky,kx])&(z[BX]>.75)); stamp(px[frei],py[frei],c[frei])
# Laub und Steinchen im Wald, Steinchen am Weg
def streu(m,anz,seed,rs,lo,hi_,off):
    g=rng(seed); ys,xs=np.where(m); i=g.integers(len(ys),size=anz); f=np.where(g.random(anz)<.5,1,-1); b=lo+(hi_-lo)*g.random(anz); q=g.integers(len(rs),size=anz)
    for dx,dy,mm in off:
        cc=np.zeros((anz,3),np.uint8)
        for j,r in enumerate(rs): cc[q==j]=col(r,b[q==j]*mm)
        stamp(xs[i]+dx*f,ys[i]+dy,cc)
LAUB=[(0,0,1),(1,0,.85),(0,-1,1.1),(1,-1,1.15),(2,-1,.9),(0,1,.45),(1,1,.35)]; KIES=[(0,1,.35),(1,1,.35),(2,1,.25),(0,0,.9),(1,0,.7),(0,-1,1.1),(1,-1,.95),(2,0,.5)]
streu(wald,int(wald.sum()/260),110,['autumn','warm','autumn','floor'],.36,.66,LAUB); streu(wald&(la_>.60),int(wald.sum()/420),114,['autumn','warm','red'],.40,.70,LAUB); streu(wald,int(wald.sum()/1500),115,['bark','bark','wood'],.40,.62,[(0,0,1),(1,0,.95),(2,-1,.9),(3,-1,.85),(4,-2,.8),(1,1,.35),(2,0,.4),(3,0,.35)])
streu(allw&(np.minimum(wege,platten)>-9),900,116,['autumn','warm'],.40,.66,LAUB[:6]); streu(land&(wege<16)&(wege>-3)&~beet,2300,111,['fels','sand'],.40,.72,KIES); streu(land&~wald&~allw&~beet,1500,112,['autumn','warm'],.34,.6,LAUB[:5])
bk=np.hypot((xx-P(*K.BAUM)[0])/420,(yy-P(*K.BAUM)[1])/190)<1; streu(bk&land&~beet,1500,113,['autumn','red','mag'],.40,.66,LAUB[:5])
print('Blumen')
def blume(x,y,r,gold=True):
    for dx,dy,vv in((0,2,-1),(0,3,-1),(-1,0,.78),(1,0,.62),(0,-1,.86),(0,1,.50)): 
        stamp(x+dx,y+dy,np.broadcast_to(col('wiese',.62) if vv<0 else col(r,vv),(len(x),3)).copy())
    stamp(x,y,np.broadcast_to(col('gold',.85) if gold else col(r,.98),(len(x),3)).copy())
g=rng(120); wies=land&~wald&~allw&~beet&~st&(fussd>16)&~insel|(insel&land&~st)
for bx,by,sx,sy in K.BLUMEN+[(570,462,26,8)]:
    for r in ['bone','mag','lila','gold','bone']:
        N_=int(sx*sy*.10); x=P(bx,0)[0]+g.normal(0,sx*S*.5,N_)+0; y=P(0,by)[1]+g.normal(0,sy*S*.5,N_); q=(x>3)&(x<W-3)&(y>3)&(y<H-4); x,y=x[q],y[q]; q=wies[y.astype(int),x.astype(int)]; blume(x[q],y[q],r,r!='gold')
# Streublumen nur in Flecken, je Fleck eine Farbe; dazwischen bleibt die Wiese ruhig
fl_=fb(64,121); art_=(nz(210,131)*4).astype(int)%4; ys,xs=np.where(wies&(fl_>.63)&(wege>14)); i=g.integers(len(ys),size=760)
for j,r in enumerate(['bone','lila','mag','gold']): k=i[art_[ys[i],xs[i]]==j]; blume(xs[k],ys[k],r,r!='gold')
print('Seerosen')
LB=Img(W,H)
for bx,by,sx,sy in K.SEEROSEN:
    for _ in range(int(sx*sy*.045)):
        x,y=P(bx+g.normal(0,sx*.5),by+g.normal(0,sy*.5)); r=3+g.random()*4.5
        if not(9<x<W-9 and 9<y<H-9) or not see[int(y)-6:int(y)+7,int(x)-8:int(x)+9].all(): continue
        a0=g.random()*6.28; b_=.40+.22*g.random()
        for dy in range(-5,6):
            for dx in range(-8,9):
                e=(dx/r)**2+(dy/(r*.62))**2; e2=(dx/r)**2+((dy-1.5)/(r*.62))**2
                if e<=1 and not(abs((math.atan2(dy*1.6,dx)-a0+math.pi)%(2*math.pi)-math.pi)<.32 and e>.05): C[int(y)+dy,int(x)+dx]=col('lily',b_-.030*dx-.045*dy+(.12 if e>.7 and dx+dy<0 else 0))
                elif e2<=1 and e>1: C[int(y)+dy,int(x)+dx]=col('water',.06)
        if g.random()<.16:
            for dx,dy,vv in((0,0,.95),(-1,0,.8),(1,0,.7),(0,-1,.9),(-2,-1,.72),(2,-1,.6),(-1,-2,.8),(1,-2,.7),(0,1,.5),(0,-2,.95)): C[int(y)+dy-1,int(x)+dx]=col('mag' if r<5.5 else 'bone',vv)
print('Treppen und Wurzeln')
stufen=np.zeros((H,W),bool); fb_t=fb(11,205)
for tx_,ty_,tw in K.TREPPEN:
    x,_=P(tx_,0); x0,x1=int(x-tw*S/2),int(x+tw*S/2); xm=int(x); ys_=np.where(wand[:,xm])[0]; ys_=ys_[np.abs(ys_-P(0,ty_)[1])<130]; t0,t1=ys_.min()-6,ys_.max()+8; stufen[t0:t1,x0:x1]=True
    for y in range(t0,t1):                                  # Stufen: breite helle Trittfläche, dunkle Kante, unten etwas breiter
        i_,s_=divmod(y-t0,13); w=int(4*(1-(y-t0)/(t1-t0))); a=xx[y,x0+w:x1-w]; u=(a-x0)/(x1-x0); stein=hsh((a+i_*9)//19,np.full(a.shape,i_),5); fuge=(a+i_*9)%19==0
        vb=np.where(s_<8,.66-.018*s_+.05*(s_==0),.30-.05*(s_-8))+.20*(stein-.5)-.14*u+.26*(fine[y,x0+w:x1-w]-.5)-.22*(1-np.minimum(1,(y-t0)/40.))*.4; vb=np.where(fuge,vb-.24,vb); C[y,x0+w:x1-w]=col('fels',vb)
        mo=(fb_t[y,x0+w:x1-w]>.60)&(s_>5)|(np.minimum(a-x0,x1-a)<7)&(fb_t[y,x0+w:x1-w]>.50); r_=C[y,x0+w:x1-w]; r_[mo]=col('moss',.50+.3*(fine[y,x0+w:x1-w]-.5))[mo]; C[y,x0+w:x1-w]=r_
    for y in range(t0-5,t1+3):
        for xa,q in((x0-9,0),(x1,1)):
            for i in range(9): C[y,xa+i]=col('fels',(.62 if i<3 else .44 if i<7 else .14)-(.14*q)+.3*(fine[y,xa+i]-.5)-(.25 if (y-t0)%15==0 else 0))
WU=Img(W,H); 
g=rng(222)
def wurzel(q,br,seed,tiefe=0):
    q=np.array(q); d=np.gradient(q,axis=0); L=np.hypot(d[:,0],d[:,1])+1e-6; t=np.linspace(0,1,len(q)); w=np.sin(t*9+seed)*br*.34*t+np.sin(t*21+seed*2)*br*.13; q=q+np.stack([-d[:,1]/L*w,d[:,0]/L*w],1)
    for k in range(3 if tiefe==0 else 1):                  # mehrere Stränge, die sich umeinander legen
        o=(k-1)*br*.26 if tiefe==0 else 0; p=q+np.stack([-d[:,1]/L*(o*np.cos(t*7+k*2)),d[:,0]/L*(o*np.cos(t*7+k*2))],1); limb(WU,[tuple(u) for u in p],br*(.62 if tiefe==0 else 1),2.2,'bark',seed=seed+k,streak=5,hi=.86)
    if tiefe<2:
        for f in((.38,.58,.76) if tiefe==0 else (.55,)):
            i=int(len(q)*f); n=max(5,int(len(q)*(.42 if tiefe==0 else .4))); s_=1 if g.random()<.5 else -1; a=math.atan2(*(q[min(i+2,len(q)-1)]-q[i])[::-1])+s_*(.5+.4*g.random()); p=[q[i]]; 
            for j in range(n): a+=g.normal(0,.10)+(.05 if math.cos(a)>0 else -.05); p.append(p[-1]+np.array([math.cos(a),math.sin(a)*.8])*7)
            wurzel(p,br*(1-f*.6)*.55,seed+31+int(f*10),tiefe+1)
for i,(pts,br) in enumerate(K.WURZELN): wurzel(smooth(pts,False,8),br*1.15,200+i*7)
wm=(WU.a[...,3]>0)&(np.minimum(wege,platten)+(fb(6,211)-.5)*10>9)&~(cv2.dilate(beet.astype(np.uint8),np.ones((15,15)))>0); sh=np.zeros((H,W),bool)
for dx,dy in((3,5),(2,4),(4,7),(1,3),(3,8)): sh|=np.roll(np.roll(wm,dy,0),dx,1)
sh&=~wm; C[sh]=(C[sh]*[.50,.50,.60]).astype(np.uint8); C[wm]=WU.a[wm][:,:3]; mo=wm&~np.roll(wm,3,0)&(fb(10,210)>.50); put(mo,'moss',.60+.4*(fine-.5))
# Bachfelsen
fe=np.zeros((H,W),bool); g=rng(130)
def fels(x,y,r,seed):
    def p(X,Y,c):
        X,Y=int(X),int(Y)
        if 0<=X<W and 0<=Y<H: C[Y,X]=c[:3]; fe[Y,X]=True
    x,y=int(x),int(y); X,Y=np.ogrid[0:H,0:W]; sch=((Y-x-3)/(r*1.12))**2+((X-y-r*.42)/(r*.62))**2<1; sch&=land|wand; C[sch]=(C[sch]*[.56,.56,.66]).astype(np.uint8); felsblock(p,x,y,r*1.06,r*.84,seed,.46)
for i,(x,y,r) in enumerate(K.BACHFELSEN): fels(*P(x,y),r*S,300+i)
rand=smooth(K.SCHLUCHT); 
for i in range(0,len(rand),2):
    x,y=rand[i]
    if g.random()<.42: continue
    if P(0,118)[1]<y<P(0,262)[1]: r=4+g.random()**2*17; fels(x+g.normal(0,7),y+g.normal(0,6),r,400+i)
for i in range(46):                                       # Geröll am Fuß der Klippen
    ys_,xs_=np.where(fuss&(wege>14)) if i==0 else (ys_,xs_); j=g.integers(len(ys_)); fels(xs_[j],ys_[j]-2,4+g.random()*7,500+i)
print('Kollision')
steg=np.zeros((H,W),bool); bx,by=P(*K.BRUECKE); steg[int(by-24):int(by+22),int(bx-150):int(bx+150)]=True
sx_,sy_=[int(u) for u in P(407,397)]; steg[sy_+8:sy_+40,sx_-6:sx_+122]=True; frei=(np.minimum(wege,platten)<90)|(land&~wald); dick=wald&(sdf(frei|(wege<60))<-34)
kante=land&plat&(sdf(plat)<3.5); block=(wand|see|bach|dick|kante|fe)&~stufen&~steg; block|=(wm&(cv2.erode(wm.astype(np.uint8),np.ones((5,5)))>0)&~garten)
oben=np.zeros((H,W),bool); oben[:int(P(0,96)[1])]=True; dk=np.hypot((xx-P(728,90)[0])/480.,(yy-P(728,70)[1])/250.)<1; block|=dk&(wege>24)&(platten>20)&(yy<P(0,150)[1])
mx0,my0=[int(u) for u in P(*K.MONDSTEG[:2])]; mx1,my1=[int(u) for u in P(*K.MONDSTEG[2:])]; block[my0:my1,mx0:mx1]&=~(see|(ufer>-6))[my0:my1,mx0:mx1]            # im Spiel sperrt ein Gate den Steg
b8=cv2.morphologyEx(block.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); b8=cv2.morphologyEx(b8,cv2.MORPH_OPEN,np.ones((3,3))); con,_=cv2.findContours(b8,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); seg=[]
for c in con:
    if cv2.contourArea(c)<40: continue
    a=cv2.approxPolyDP(c,1.6,True)[:,0]
    for i in range(len(a)):
        p,q=a[i],a[(i+1)%len(a)]
        if (p[0]==q[0] and p[0] in(0,W-1)) or (p[1]==q[1] and p[1] in(0,H-1)): continue
        seg+=[int(p[0]),int(p[1]),int(q[0]),int(q[1])]
print(len(seg)//4,'Kanten')
# unsichtbare Kacheln: Material je Kachel (Schrittgeräusch, Beete)
COLT=dict(grass=(64,125,89),path=(153,115,76),soil=(92,61,46),forest_floor=(56,33,51),slab=None,meadow=(84,128,92)); GT=Image.new('RGBA',(W//32,H//32)); 
for r in range(H//32):
    for c in range(W//32):
        s=(slice(r*32,r*32+32),slice(c*32,c*32+32)); t='soil' if beet[s].mean()>.4 else 'path' if (allw|stufen|steg)[s].mean()>.45 else 'forest_floor' if wald[s].mean()>.5 else 'meadow' if (mix[s].mean()>.45) else 'grass'; GT.putpixel((c,r),COLT[t]+(255,))
plan=Path(__file__).parents[1]/'world_builder'/'plans'/'oberwelt'; plan.mkdir(exist_ok=True); GT.save(plan/'ground.png'); Image.new('RGBA',GT.size,(128,128,128,255)).save(plan/'height.png')
json.dump(dict(scene='res://scenes/world/overworld/overworld_base.tscn',levels=3,default_level=1,default_ground='grass',depth_shade=False),open(plan/'plan.json','w'),indent=1)
Image.fromarray(C).save(OUT/'oberwelt_boden.png')
ZW=Path(__file__).parent/'zwischenstand'
np.savez_compressed(ZW/'masken.npz',land=land,wald=wald,wege=wege,platten=platten,see=see,bach=bach,wand=wand,fuss=fussd<=16,garten=garten,beet=beet,plat=plat,tal=tal,insel=insel,stufen=stufen,block=block,wm=wm,fe=fe,mitte=np.array(mitte),st=st,steg=steg,allw=allw,fest=b8>0)
json.dump(dict(size=[W,H],seg=seg),open(DATA/'gelaende.json','w'))
