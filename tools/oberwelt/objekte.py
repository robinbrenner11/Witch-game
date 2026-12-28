"""Gebaute Dinge und fließendes Wasser für die Oberwelt. Aufruf: python tools/oberwelt/objekte.py (nach maler.py)."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'docs'/'art'/'baumstil'))
from stil import *
from scipy.spatial import cKDTree
import karte as K
W0='environment/world/'; S=3.2; X0,Y0,_,_=K.AUSSCHNITT; P=lambda x,y:((x-X0)*S,(y-Y0)*S)
R['fels']=h('100d18 1b1826 2a2636 3c374a 524c62 6c667c 8e8898 b4aeb4'); R['sand']=h('1a1214 2c1d1c 463028 63463a 84624a a48060 c0a07a d8c09c'); R['glas']=h('1a1c2c 2a3040 404a58 5c6a72 7e8c8c a4aca0 ccccb0 f4ecc8')
def new(im,n): (im.pil() if isinstance(im,Img) else im).save(ASSETS/(W0+n+'.png'))
def rect(im,x,y,w,hh,r,v,seed=0,grain='h',edge=True):
    n=fbm(max(w,4)+4,max(hh,4)+4,7,seed,sy=1.7) if grain=='h' else fbm(max(w,4)+4,max(hh,4)+4,1.7,seed,sy=7)
    for j in range(hh):
        for i in range(w):
            q=v+(n[j,i]-.5)*.5
            if edge: q+=(.16 if (j==0 or i==0) else 0)-(.20 if (j==hh-1 or i==w-1) else 0)
            im.p(x+i,y+j,ramp(r,q))
def steine(im,m,r,seed,cu=9,cv=6,v0=.5):
    g=rng(seed)
    for y in range(im.h):
        for x in range(im.w):
            if not m(x,y): continue
            row=y//cv; o=(row%2)*cu//2; c=(x+o)//cu; z=((c*7919+row*104729+seed*31)%97)/97.; e=(x+o)%cu==0 or y%cv==0
            im.p(x,y,ramp(r,.12 if e else v0+.30*(z-.5)+(.14 if y%cv==1 or (x+o)%cu==1 else 0)-(.12 if y%cv==cv-1 else 0)))
def bruecke():
    W,H=300,74; im=Img(W,H); bog=lambda x:-9*math.cos((x-W/2)/(W/2)*math.pi/2); tex=np.load(Path(__file__).parent/'zwischenstand'/'pflaster.npy'); n=fbm(W,H,5,3); PF=118          # Steg mit leichter Wölbung; PF = Pfeiler
    for x in range(W):
        y0=int(20+bog(x)); r=abs(x-W/2)
        for j in range(48):
            if r>PF+8 and (r-PF-8)/24.>.35+.9*n[min(y0+j,H-1),x]+(-.3 if 6<j<42 else .1): continue             # läuft in den Weg aus
            c=tex[j,x]*(.62 if j<4 else .80 if j<8 else 1.); im.p(x,y0+j,(*[int(v) for v in c],255))
        if r<=PF:
            for j in range(-12,0): im.p(x,y0+j,ramp('fels',(.80 if j<-10 else .58 if j<-7 else .40)+.3*(n[y0+j+12,x]-.5)-(.28 if x%17==0 and j>-8 else 0)))
            im.p(x,y0,ramp('fels',.08))
    def pfeiler(im,cx,y,hh,l=True):
        for j in range(hh):
            for i in range(-8,9):
                kap=j<5; w=9 if kap else 7
                if abs(i)<=w-1: im.p(cx+i,y+j,ramp('fels',(.82-.02*i if j<2 else .62-.02*i if kap else (.12 if j%9==5 or (i+(j//9)*5)%11==0 else .54-.025*i))-.10*(j>hh-6)+.25*(n[(y+j)%n.shape[0],(cx+i)%W]-.5)))
    for s_ in(-1,1): x=int(W/2+s_*PF); pfeiler(im,x,int(4+bog(x)),22)
    new(im,'bruecke_steg')
    H=78; im=Img(W,H); n=fbm(W,H,5,4)                                                   # vordere Brüstung mit Bogen
    for x in range(int(W/2-PF),int(W/2+PF)+1):
        y0=int(12+bog(x)); aus=58-max(0,abs(x-W/2)-84)*.55
        for j in range(H-y0):
            y=y0+j; ex=(x-W/2)/76.; ey=(H-y)/44.; offen=ex*ex+ey*ey<1; rnd=ex*ex+ey*ey<1.34 and not offen
            if offen or j>aus+8*(n[y,x]-.5): continue
            row=j//7; o=(row%2)*6; z=(((x+o)//12*53+row*29)%19)/19.; e=(x+o)%12==0 or j%7==0
            v=(.86 if j<2 else .66) if j<6 else (.12 if e else .46+.26*(z-.5)-.18*j/58)+(0 if not rnd else .10)
            if rnd: a=math.atan2(ey,ex); v=.14 if int(a*9.5)!=int((a+.03)*9.5) else .60-.14*ex
            if j==6: v=.10
            im.p(x,y,ramp('fels' if n[y,x]<.60 or j<4 else 'moss',v+.3*(n[y,x]-.5)))
    for x in range(int(W/2-74),int(W/2+74)):                                             # Schatten im Bogen
        ex=(x-W/2)/76.; t=H-44*math.sqrt(max(0,1-ex*ex))
        for k in range(7): im.p(x,t+k,(*ramp('water',.05)[:3],200-k*22))
    g=rng(8)
    for _ in range(26):
        x=int(W/2+(g.random()*2-1)*PF); y=int(14+bog(x)+4)
        for t in range(int(6+g.random()*22)):
            if im.has(x,y+t): im.p(x+(t//4)%2,y+t,ramp('moss',.70-.018*t))
    for s_ in(-1,1): x=int(W/2+s_*PF); pfeiler(im,x,int(3+bog(x)),42)
    new(im,'bruecke_front')
def steg():
    W,H=132,60; im=Img(W,H); g=rng(5)
    for x in range(8,W-6):
        b=(x-8)//9; z=((b*37)%13)/13.; o=(b*5)%3
        for j in range(6+o,42-(b%2)): im.p(x,j,ramp('wood',.12 if (x-8)%9==0 else .56+.22*(z-.5)+.10*((x-8)%9==1)-.06*((j*7+b*3)%5==0)-(.12 if j<8+o else 0)))
        for j in range(42-(b%2),47): im.p(x,j,ramp('wood',.24-.03*(j-42)))
    for x in(12,48,84,120):
        for y0,l in((0,14),(34,24)):
            for j in range(l):
                for i in range(6): im.p(x+i,y0+j,ramp('wood',(.80 if j<2 else .60-.09*i)-(.2 if j>l-6 and y0 else 0)))
            if y0: 
                for i in range(-2,8): im.p(x+i,y0+l,(*ramp('water',.8)[:3],150))
    new(im,'steg')
def gewaechshaus():
    W,H=136,140; im=Img(W,H); gl=Img(W,H); n=fbm(W,H,14,6); n2=fbm(W,H,4,7); g=rng(12)
    def glas(x,y,v,warm):
        c=ramp('flame' if warm>.62 else 'gold' if warm>.42 else 'glas',v); im.p(x,y,c); 
        if warm>.42: gl.p(x,y,c)
    ya,yf,yb=22,82,132
    for y in range(ya,yf):                                                               # Dachfläche
        q=(y-ya)/(yf-ya); x0,x1=int(16-10*q),int(W-16+10*q)
        for x in range(x0,x1):
            u=(x-x0)/(x1-x0); k=int(u*8); fr=abs(u*8-round(u*8))*(x1-x0)/8<1.3 or (y-ya)%20<2
            if fr: im.p(x,y,ramp('wood',.62-.2*u+.2*(n2[y,x]-.5)))
            else: 
                w_=.30+.5*n[y,x]-.45*abs(u-.5)+.24*q; refl=((x+y)//3+k*5)%19<2 and q<.7; glas(x,y,.40+.3*n[y,x]+(.25 if refl else 0)-.10*u,w_)
    rect(im,12,ya-5,W-24,6,'wood',.70,1); rect(im,4,yf-2,W-8,5,'wood',.62,2)
    for y in range(yf+3,yb):                                                             # Front
        for x in range(8,W-8):
            u=(x-8)/(W-16); k=int(u*8); tuer=3<=k<=4; fr=abs(u*8-round(u*8))*(W-16)/8<1.6 or (y-yf)%22<2
            if y>yb-13 and not tuer: row=(y-yb)//5; im.p(x,y,ramp('fels',.14 if (x+(row%2)*5)%11==0 or (y-yb)%5==0 else .52-.16*u+.3*(n2[y,x]-.5)))
            elif fr: im.p(x,y,ramp('wood',.58-.2*u))
            else: glas(x,y,.50+.34*n[y,x],.50+.4*n[y,x]-.12*abs(u-.5))
    for _ in range(34):                                                                  # Pflanzen dahinter
        x=int(12+g.random()*(W-24)); b=yb-13; l=int(8+g.random()*20); 
        if abs(x-W/2)<17: continue
        for t in range(l):
            X=x+round(math.sin(t*.3+x)*1.6); 
            for i in(-1,0,1):
                if (t+i)%3: im.p(X+i,b-t,ramp('leaf',.22+.25*t/l)); gl.p(X+i,b-t,(0,0,0,0))
        if g.random()<.5: 
            for dx,dy in((0,0),(1,0),(0,-1),(-1,0)): c=ramp('mag',.75-.1*dx); im.p(X+dx,b-l+dy,c); gl.p(X+dx,b-l+dy,c)
    for y in range(yf+6,yb):                                                             # Tür
        for x in range(W//2-15,W//2+15): 
            e=x in(W//2-15,W//2-14,W//2+13,W//2+14,W//2-1,W//2) or y<yf+9 or y>yb-4 or (y-yf)%17==0
            c=ramp('wood',.46+.2*(n2[y,x]-.5)) if e else ramp('flame',.60+.3*n[y,x]); im.p(x,y,c); (gl.p(x,y,(0,0,0,0)) if e else gl.p(x,y,c))
    for x0,l in((10,60),(118,70),(26,24),(104,30)):                                      # Ranken
        for t in range(l):
            x=x0+round(math.sin(t*.22+x0)*3); y=ya+6+t
            for dx,dy,v in((0,0,.6),(1,0,.44),(-1,1,.5),(2,-1,.36)):
                if (t*3+dx)%4: im.p(x+dx,y+dy,ramp('leaf',v)); gl.p(x+dx,y+dy,(0,0,0,0))
            if t%13==5: im.p(x,y,ramp('mag',.8)); im.p(x+1,y,ramp('mag',.6)); gl.p(x,y,(0,0,0,0)); gl.p(x+1,y,(0,0,0,0))
    for x in range(4,W-4):
        for y in(yb,yb+1,yb+2): im.p(x,y,ramp('fels',.24-.06*(y-yb)))
    gl.a[im.a[...,3]==0]=0; new(im,'gewaechshaus'); new(gl,'gewaechshaus_glow')
def brunnen():
    W,H=76,78; im=Img(W,H); gl=Img(W,H); n=fbm(W,H,4,9); cx,cy=38,52
    for y in range(H):
        for x in range(W):
            e=((x+.5-cx)/34)**2+((y+.5-cy-14)/15)**2; o=((x+.5-cx)/34)**2+((y+.5-cy)/15)**2; i=((x+.5-cx)/28)**2+((y+.5-cy)/11)**2; wa=abs(x+.5-cx)<34 and cy<=y<=cy+14 or e<1
            if o<=1: 
                if i<=1: im.p(x,y,ramp('water',.22+.5*n[y,x]+(.2 if ((x+y*3)%13<3 and n[y,x]>.5) else 0)-(.2 if (y-cy)<-6 else 0)))
                else: a=math.atan2(y-cy,x-cx); im.p(x,y,ramp('fels',(.12 if int(a*5)!=int((a+.05)*5) else .74-.10*(x-cx)/34)+.24*(n[y,x]-.5)))
            elif wa and e<=1 or (wa and y>cy): 
                if e<=1 or y<=cy+14 and ((x+.5-cx)/34)**2<=1 and y<=cy+14+15*math.sqrt(1-((x+.5-cx)/34)**2): u=math.asin(max(-1,min(1,(x-cx)/34))); im.p(x,y,ramp('fels' if n[y,x]<.62 else 'moss',(.12 if int(u*6+((y-cy)//6)%2*.5)!=int((u+.045)*6+((y-cy)//6)%2*.5) or (y-cy)%7==0 else .54-.22*u)+.24*(n[y,x]-.5)))
    rect(im,cx-5,26,10,28,'fels',.54,3); rect(im,cx-8,22,16,5,'fels',.66,4); rect(im,cx-7,50,14,5,'fels',.42,5)
    for y in range(4,23):
        for x in range(cx-7,cx+7):
            e=((x+.5-cx)/6.4)**2+((y-13)/8.)**2
            if e<=1: 
                fr=x in(cx-6,cx-1,cx+5) or y in(5,20); c=ramp('gold',.55-.03*(x-cx)) if fr else ramp('flame',.96-.42*e); im.p(x,y,c); 
                if not fr: gl.p(x,y,c)
    for x,y,v in((cx,3,.8),(cx-1,4,.7),(cx,4,.6),(cx,2,.95)): im.p(x,y,ramp('gold',v))
    for x,y in((26,54),(30,58),(44,57),(50,53),(38,60)): c=ramp('flame',.7); im.p(x,y,c); im.p(x+1,y,ramp('gold',.6)); gl.p(x,y,c)
    new(im,'brunnen'); new(gl,'brunnen_glow')
def bogen():
    W,H=84,92; im=Img(W,H); gl=Img(W,H); g=rng(15)
    for x in(8,68): rect(im,x,34,8,56,'wood',.52,x,'v'); rect(im,x-2,84,12,7,'fels',.5,x+1)
    for a in np.linspace(math.pi,2*math.pi,220):
        for r,v in((34,.42),(33,.55),(32,.62),(31,.50),(30,.34),(29,.2)): im.p(42+math.cos(a)*r,36+math.sin(a)*r*.86,ramp('wood',v-.12*math.cos(a)))
    for k in range(5): 
        a=math.pi*(1.17+.165*k)
        for r in range(24,31): im.p(42+math.cos(a)*r,36+math.sin(a)*r*.86,ramp('wood',.4))
    for _ in range(210):
        a=math.pi+g.random()*math.pi; r=33+g.normal(0,3.2); x,y=42+math.cos(a)*r,36+math.sin(a)*r*.86
        if g.random()<.42: x,y=(12 if g.random()<.5 else 72)+g.normal(0,3.4),34+g.random()**1.5*50
        v=.30+.36*g.random()-.12*(x>42)
        for dx,dy,m in LEAVES[g.integers(4)]: im.p(x+dx,y+dy,ramp('leaf',v*m))
    for _ in range(24):
        a=math.pi+g.random()*math.pi; x,y=42+math.cos(a)*(34+g.normal(0,3)),36+math.sin(a)*29+g.normal(0,2)
        if g.random()<.35: x,y=(12 if g.random()<.5 else 72)+g.normal(0,3),36+g.random()*40
        for dx,dy,v in((0,0,.95),(1,0,.62),(-1,0,.74),(0,-1,.84),(0,1,.46),(1,1,.3),(-1,-1,.7)): im.p(x+dx,y+dy,ramp('red' if g.random()<.02 or int(x)%3 else 'mag',v))
    for t in range(6): im.p(42,8+t,ramp('iron',.5))
    for y in range(14,26):
        for x in range(38,47):
            fr=x in(38,46) or y in(14,25) or x==42 and False; c=ramp('gold',.6) if fr else ramp('flame',.97-.10*math.hypot(x-42,y-20)); im.p(x,y,c); (None if fr else gl.p(x,y,c))
    new(im,'gartenbogen'); new(gl,'gartenbogen_glow')
def laterne_see():
    im=Img(24,30); gl=Img(24,30)
    for x in range(5,19): 
        for y in range(15,19): im.p(x,y,ramp('wood',.55-.10*(y-15)-.015*x)) if abs(x-11.5)<7-(y-15) else None
    for y in range(4,16):
        for x in range(8,16): e=((x-11.5)/4)**2+((y-10)/6)**2; (e<=1 and (im.p(x,y,ramp('flame',.99-.4*e)),gl.p(x,y,ramp('flame',.99-.4*e))))
    for y in range(19,30):
        for x in range(7,17):
            if (y*5+x*3)%7<3 and abs(x-11.5)<5-(y-19)*.32: c=(*ramp('flame',.72-.03*(y-19))[:3],200-(y-19)*14); im.p(x,y,c); gl.p(x,y,c)
    new(im,'seelaterne'); new(gl,'seelaterne_glow')
def zaun():
    """Zaun entlang der Ellipse: je Feld ein eigenes Bild, damit die Hexe davor und dahinter stehen kann."""
    zx,zy,a,b=K.ZAUN; cx,cy=P(zx,zy); a*=S; b*=S; pts=[]; t=math.radians(-28)                                    # rechts oben an der Wurzel beginnen, unten herum nach links
    while t<math.radians(208):
        pts.append((cx+math.cos(t)*a,cy+math.sin(t)*b)); t+=27/math.hypot(a*math.sin(t),b*math.cos(t))
    out=[]; ims=[]; tor=[(P(x,y)[0],w*S) for x,y,w in K.ZAUN_LUECKEN]
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        if any(abs((p[0]+q[0])/2-x)<w+13 and p[1]>cy for x,w in tor): continue
        xa,xb=min(p[0],q[0]),max(p[0],q[0]); ya,yb=min(p[1],q[1]),max(p[1],q[1]); w,hh=int(xb-xa)+10,int(yb-ya)+30; im=Img(w,hh); g=rng(i); X=lambda u:u-xa+4; Y=lambda u:u-ya+28
        for hz in(17,9):
            N_=int(max(abs(q[0]-p[0]),abs(q[1]-p[1])))+1
            for k in range(N_+1): 
                x,y=X(p[0]+(q[0]-p[0])*k/N_),Y(p[1]+(q[1]-p[1])*k/N_)-hz+math.sin(k*.4+i)*.6
                for j,v in((0,.74),(1,.58),(2,.40),(3,.16)): im.p(x,y+j,ramp('wood',v+g.normal(0,.05)))
        for u in(p,q):
            x,y=X(u[0]),Y(u[1])
            for j in range(23):
                for d in range(-2,3): im.p(x+d,y-j,ramp('wood',(.86 if j>20 else .62-.11*d-(.2 if j<3 else 0))+g.normal(0,.05)))
        if g.random()<.42:
            for _ in range(24): x,y=X(p[0])+g.random()*(w-8),Y(p[1])-g.random()*20; [im.p(x+dx,y+dy,ramp('leaf',.5*m)) for dx,dy,m in LEAVES[g.integers(4)]]
            if g.random()<.6: x,y=X(p[0])+g.random()*12,Y(p[1])-8-g.random()*10; [im.p(x+dx,y+dy,ramp('red',v)) for dx,dy,v in((0,0,.9),(1,0,.6),(-1,0,.7),(0,-1,.8),(0,1,.5))]
        ims.append(im); out.append((xa-4,ya-28,yb,w,hh))
    AW=1024; x=y=rowh=0; at=np.zeros((512,AW,4),np.uint8); reg=[]
    for im,(px,py,fy,w,hh) in zip(ims,out):
        if x+w>AW: x=0; y+=rowh+1; rowh=0
        at[y:y+hh,x:x+w]=im.a; reg.append(dict(r=[x,y,w,hh],p=[round(px),round(py)],f=round(fy))); x+=w+1; rowh=max(rowh,hh)
    Image.fromarray(at[:y+rowh],'RGBA').save(ASSETS/(W0+'zaun.png')); 
    seg=[]
    for p,q in zip(pts,pts[1:]):
        if not any(abs((p[0]+q[0])/2-x)<w+13 and p[1]>cy for x,w in tor): seg+=[round(v) for v in(*p,*q)]
    json.dump(dict(felder=reg,seg=seg),open(Path(__file__).parent/'daten'/'zaun.json','w')); print(len(reg),'Zaunfelder')
def wasser():
    """Bach und Wasserfälle: 6 Bilder, Muster wandert in Fließrichtung (3 x 2 Felder)."""
    M=np.load(Path(__file__).parent/'zwischenstand'/'masken.npz'); bach=M['bach']; see=M['see']; fe=M['fe']; st=M['st']; mitte=M['mitte']; H,W=bach.shape
    xa,ya=[int(v) for v in P(345,0)]; xb,yb=[int(v) for v in P(580,335)]; ww,hh=xb-xa,yb-ya; sl=(slice(ya,yb),slice(xa,xb)); m=bach[sl]&~fe[sl]; sm=see[sl]
    yy,xx=np.mgrid[ya:yb,xa:xb]; t=cKDTree(mitte[:,:2]); _,i=t.query(np.stack([xx,yy],-1).reshape(-1,2)); i=i.reshape(hh,ww); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(mitte[:,:2],axis=0).T))]); c=mitte[i]
    d=np.gradient(mitte[:,:2],axis=0); d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-6; dd=d[i]; along=(xx-c[...,0])*dd[...,0]+(yy-c[...,1])*dd[...,1]; q=-(xx-c[...,0])*dd[...,1]+(yy-c[...,1])*dd[...,0]; s=L[i]+along
    fall=np.zeros((hh,ww),bool); fuss=np.zeros((hh,ww)); kopf=np.zeros((hh,ww),bool)
    jit=(fbm(ww,1,9,77)[0]-.5)*14
    for y0,y1 in K.FAELLE: a,b=P(0,y0)[1]+jit,P(0,y1)[1]+jit*.7; fall|=(yy>=a)&(yy<b); fuss=np.maximum(fuss,np.exp(-((yy-b)/np.where(yy<b,9.,20.))**2)); kopf|=(yy>=a-2)&(yy<a+4)
    PER=96; N1=fbm(256,PER,5,21,True,sy=24); N2=fbm(256,PER,3,25,True,sy=32); N3=fbm(256,PER,4,29,True,sy=6); q2=(q+128).astype(int)%256; xq=(xx-xa).astype(int)%256; from cv2 import distanceTransform,DIST_L2
    rand=distanceTransform((m|sm).astype(np.uint8),DIST_L2,5); vor=np.roll(fe[sl],-6,0)|np.roll(fe[sl],-9,0); hinter=(np.roll(fe[sl],7,0)|np.roll(fe[sl],12,0))
    ex,ey=P(521,300); dist=np.hypot((xx-ex)/1.25,(yy-ey)*1.25); out=np.zeros((hh*2,ww*3,4),np.uint8); RA=np.array([c[:3] for c in R['water']]+[(222,236,236),(250,252,250)],np.uint8)
    for f in range(6):
        sh=f*PER//6; r=(s-sh).astype(int)%PER; ry=(yy-sh).astype(int)%PER; rg=rng(900+f)
        v=.30+.62*(N1[r,q2]-.18)+.10*(np.abs(q)<c[...,2]*.5); v=np.where(N3[r,q2]>.66,v+.24,v); v=np.where(vor&(N3[r,q2]>.50),.84,v); v=np.where(hinter&(N3[r,q2]>.60),.70,v); v=np.where((rand<4)&(N3[r,q2]>.40),.78,v)
        vf=.42+.86*(N2[ry,xq]-.22)-.10*(rand<7); vf=np.where(kopf,.86,vf); v=np.where(fall,vf,v)
        gi=fuss*(.30+.55*N3[r,q2])*(.55+.9*rg.random((hh//2+1,ww//2+1)).repeat(2,0).repeat(2,1)[:hh,:ww]); v=np.where(gi>.40,.82+.16*(gi>.62),v)
        a=np.where(m,255,0); ring=sm&(dist<120)&(yy>ey-26); rv=((dist-f*3)%18<4)&(N3[(yy+xx).astype(int)%PER,xq]>.34+dist/420); g2=sm&(dist<64)&(gi*(1-dist/90)>.24); a=np.where(ring&rv,235,a); v=np.where(ring&rv&~m,.74,v); a=np.where(g2,255,a); v=np.where(g2,.90,v)
        o=np.dstack([RA[np.clip((v*9.6).astype(int),0,9)],a.astype(np.uint8)]); out[(f//3)*hh:(f//3+1)*hh,(f%3)*ww:(f%3+1)*ww]=o
    Image.fromarray(out,'RGBA').save(ASSETS/(W0+'bach.png')); json.dump(dict(p=[xa,ya],size=[ww,hh]),open(Path(__file__).parent/'daten'/'bach.json','w')); print('Bach',ww,hh)
    # Lichtpunkte auf dem See (Spiel lässt sie glitzern)
    g=rng(60); ys,xs=np.where(see); k=g.integers(len(xs),size=420); json.dump([[int(xs[j]),int(ys[j]),int(3+g.random()*8)] for j in k if see[ys[j],max(xs[j]-8,0):xs[j]+9].all()],open(Path(__file__).parent/'daten'/'glitzern.json','w'))
if __name__=='__main__': bruecke(); steg(); gewaechshaus(); brunnen(); bogen(); laterne_see(); zaun(); wasser()
