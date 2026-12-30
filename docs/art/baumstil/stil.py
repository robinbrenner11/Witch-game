"""Gemeinsamer Malkasten im Stil des Uraltbaums. Regeln: Licht von oben links, Schatten kippen ins Violette/Blaue,
keine durchgezogenen Umrisse, Details in 1-Pixel-Büscheln statt flacher Flächen, Gold und Magenta nur als Akzent."""
import math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]; ASSETS=ROOT/'assets'; ALT=ROOT/'art_src'/'alt'
h=lambda s:[tuple(int(c[i:i+2],16) for i in(0,2,4))+(255,) for c in s.split()]
R=dict(
 leaf=h('0c0d16 121a2a 172a32 1d3c3a 28523f 3a6c48 5a8652 86a05c'), warm=h('0c0d16 1a1e28 283430 3a4830 58592f 7e7036 a88a42 d0aa56'),
 grass=h('0d151a 111f21 162a28 1c362e 244536 30563e 426a46 5e7e4a'), fir=h('0a0c16 0f1626 13242e 183434 20463c 2c5a46 447252 6c8e64'),
 teal=h('0c0e1a 131a2c 182a3c 1e3e4a 285658 3a7270 5c9288 94b8a4'), autumn=h('140d18 241226 3e1628 5e1c30 862a3c b03c48 d4605a f0947a'),
 bark=h('0e0a14 1c131e 2e1c24 442a2a 5e3a30 7c4f3a 9c6c48 c0935e'), grey=h('0f0d18 1c1a28 2c2a3a 40404e 585864 74747a 949490 b8b6a8'),
 birch=h('14101c 241e2c 3a3240 54495a 746878 988c94 bcb0ac dcd2c2'), wood=h('0e0a14 1e141c 341e22 4e2e2a 6a4032 885640 a87450 cc9a68'),
 stone=h('100d18 1c1828 2c2638 40384e 584f66 746a80 968c9c bab2b6'), earth=h('110c12 1a1217 261a1d 342421 443029 573e31 6c503d 846650'),
 cobble=h('0e0d16 171722 22222e 2f2f3b 3e3e4a 52525c 6a6a70 868684'), iron=h('0a0912 15131f 24212f 383446 514b60 716a7e 9890a0 c8c2c8'),
 gold=h('1e1218 3e2420 6e4628 9c6834 c8903c e4b450 f4cc78 fff6dc'), mag=h('1e0e20 3a1230 6a1c48 9a2660 c2307a e458b1 f48cc8 ffd2ec'),
 red=h('1a0c16 340f20 5c1628 8a1e34 c0284c e85a6c f48c84 fcc4a8'), lila=h('120e22 221a40 382a68 5a409a 8060c4 a488e0 c8b0f4 ece0ff'),
 bone=h('1e1a26 3c3440 645868 92828c bcaaa4 d8cab8 eadfcb fff8ea'), water=h('080c18 0c1426 101e38 162c4c 204064 305a80 5488a4 98c4cc'),
 skin=h('34191f 4a2527 5f3029 74402f 8c5238 a86c48 c48a5c e0ac78'), pale=h('2a1c2c 4a3140 6e4a52 946864 b88878 d4a88c e8c8a8 f8e4c8'),
 green=h('0c1418 10262a 163e34 1f5a40 2f7a4e 4ea05c 86c874 d0f0a0'), flame=h('3a1420 7a2424 b84428 e4742c f8a83c fccc64 fff0b0 ffffff'),
 cloth=h('0e0a14 170f1e 221229 2f1636 3f1840 521c47 68204c a83a56'))
R['moss']=h('0d151a 142420 1c3428 284630 385a38 4c7042 6a8c50 90ac66')
def ramp(r,v): r=R[r] if isinstance(r,str) else r; return r[int(min(max(v,0),.999)*len(r))]
def rng(s): return np.random.default_rng(s)
def noise(w,hh,s,seed,tile=False,sy=None):
    r=rng(seed); sy=sy or s
    if tile: gw,gh=max(1,round(w/s)),max(1,round(hh/sy)); g=r.random((gh,gw)); fx_,fy_=w/gw,hh/gh
    else: gw,gh=int(w/s)+3,int(hh/sy)+3; g=r.random((gh,gw)); fx_,fy_=s,sy
    y,x=np.mgrid[0:hh,0:w]; x=x/fx_; y=y/fy_; x0,y0=x.astype(int),y.astype(int); fx,fy=x-x0,y-y0; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    G=lambda a,b:g[a%gh,b%gw]
    return (G(y0,x0)*(1-fx)+G(y0,x0+1)*fx)*(1-fy)+(G(y0+1,x0)*(1-fx)+G(y0+1,x0+1)*fx)*fy
def fbm(w,hh,s,seed,tile=False,sy=None):
    sy=sy or s; return noise(w,hh,s,seed,tile,sy)*.55+noise(w,hh,max(s/2,1.01),seed+1,tile,max(sy/2,1.01))*.3+noise(w,hh,max(s/4,1.01),seed+2,tile,max(sy/4,1.01))*.15
class Img:
    def __init__(s,w,hh): s.a=np.zeros((hh,w,4),np.uint8); s.w,s.h=w,hh
    def p(s,x,y,c):
        x,y=math.floor(x),math.floor(y)
        if 0<=x<s.w and 0<=y<s.h: s.a[y,x]=c
    def has(s,x,y): x,y=math.floor(x),math.floor(y); return 0<=x<s.w and 0<=y<s.h and s.a[y,x,3]>0
    def rows(s,x,y,rows,pal,flip=False):
        for j,r in enumerate(rows):
            for i,ch in enumerate(r[::-1] if flip else r):
                if ch in pal: s.p(x+i,y+j,pal[ch])
    def over(s,o,x=0,y=0):
        for j in range(o.h):
            for i in range(o.w):
                if o.a[j,i,3]: s.p(x+i,y+j,tuple(o.a[j,i]))
    def pil(s): return Image.fromarray(s.a,'RGBA')
    def save(s,n): p=ASSETS/n; assert Image.open(p).size==(s.w,s.h),(n,Image.open(p).size,(s.w,s.h)); s.pil().save(p)
def strip(fr): 
    o=Img(sum(f.w for f in fr),fr[0].h); x=0
    for f in fr: o.a[:,x:x+f.w]=f.a; x+=f.w
    return o
LEAVES=[[(0,0,1),(1,0,1),(0,-1,1.15),(1,-1,1.25),(2,-1,1),(-1,0,.8),(-1,1,.45),(0,1,.5),(1,1,.4)],
        [(0,0,1),(1,0,.9),(0,-1,1.2),(-1,0,1),(-1,-1,1.2),(0,1,.5),(1,1,.35),(-2,0,.7)],
        [(0,0,1),(0,-1,1.1),(0,-2,1.25),(1,-1,.95),(-1,-1,1.1),(1,0,.7),(-1,0,.8),(0,1,.4)],
        [(0,0,1),(1,0,1),(2,0,.8),(1,-1,1.25),(0,-1,1.1),(1,1,.4),(2,1,.35)]]
NEEDLES=[[(0,0,1),(1,1,.9),(2,2,.7),(0,1,.6),(-1,0,1.1)],[(0,0,1),(-1,1,.9),(-2,2,.7),(0,1,.6),(1,0,1.1)],[(0,0,1.1),(0,1,.9),(0,2,.6),(1,1,.5)],[(0,0,1),(1,0,1.1),(2,1,.8),(1,1,.5)]]
def adj(v,m): return v*m if m<1 else v+(m-1)*.5
def foliage(w,hh,lobes,seed,r='leaf',dens=.62,shade=.10,stamps=LEAVES,frames=1,sway=0,accent=None,base=None):
    """Laubmasse aus Blattstempeln, von hinten nach vorn. accent=(Farbreihe, Anteil, Seite -1/0/1). Gibt Frames zurück."""
    g=rng(seed); L=[]
    x0=min(c[0]-c[2] for c in lobes); x1=max(c[0]+c[2] for c in lobes); y1=max(c[1]+c[3] for c in lobes); y0=min(c[1]-c[3] for c in lobes)
    for li,(cx,cy,rx,ry) in enumerate(lobes):
        for _ in range(max(6,int(rx*ry*dens))):
            a=g.random()*2*math.pi; d=math.sqrt(g.random()); x=cx+math.cos(a)*d*rx; y=cy+math.sin(a)*d*ry
            nx,ny=(x-cx)/rx,(y-cy)/ry; nz=math.sqrt(max(0,1-nx*nx-ny*ny))
            v=.14+.72*max(0,-.45*nx-.72*ny+.42*nz)+g.normal(0,.08)-shade*2*max(0,(y-(y0+(y1-y0)*.6))/((y1-y0)*.4))
            v*=.82+.25*(1-(x-x0)/(x1-x0))
            q=r
            if accent and v>.2:
                side=(x-x0)/(x1-x0)*2-1; pr=accent[1]*(1 if accent[2]==0 else max(0,side*accent[2]))
                if g.random()<pr: q=accent[0]
            L.append((li*.5+nz+g.random()*.25,x,y,v,q,g.integers(len(stamps)),1 if g.random()<.5 else -1,g.random()))
    L.sort(key=lambda t:t[0]); out=[]
    for f in range(frames):
        im=Img(w,hh)
        if base: im.a[:]=base(f).a
        for _,x,y,v,q,s,fl,u in L:
            k=sway*(1-(y-y0)/(y1-y0+1)*.55)*math.sin(2*math.pi*(f/frames)-x*.05-y*.03+u*.6) if frames>1 else 0
            X=round(x+k); Y=y+(abs(k)*.3)
            for dx,dy,m in stamps[s]: im.p(X+dx*fl,Y+dy,ramp(q,adj(v,m)))
        out.append(im)
    return out,L
def limb(im,P,w0,w1,r='bark',seed=0,streak=5,lo=.06,hi=.86):
    """Ast oder Stamm entlang der Punkte P mit Rindenmaserung."""
    g=rng(seed); n=fbm(220,64,streak*2.2,seed,sy=2.3); t=0; L=sum(math.dist(P[i],P[i+1]) for i in range(len(P)-1)); acc=0
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; d=math.dist(a,b); N=max(2,int(d*2.2)); dx,dy=(b[0]-a[0])/d,(b[1]-a[1])/d
        for k in range(N+1):
            s=acc+d*k/N; u=s/L; hw=(w0+(w1-w0)*u)/2; x,y=a[0]+dx*d*k/N,a[1]+dy*d*k/N
            m=max(1,int(hw*4))
            for j in range(-m,m+1):
                q=j/m; X,Y=x-dy*q*hw,y+dx*q*hw
                nx=-dy*q; ny=dx*q; nz=math.sqrt(max(0,1-q*q)); v=.16+.60*max(0,-.62*nx-.45*ny+.5*nz)+(n[int(q*20+32)%64,int(s*1.0)%220]-.5)*.62
                im.p(X,Y,ramp(r,min(max(v,lo),hi)))
        acc+=d
def rock(im,L,seed,r='stone',moss=.52):
    n=fbm(im.w,im.h,5,seed)
    for cx,cy,rx,ry in L:
        for y in range(im.h):
            for x in range(im.w):
                nx,ny=(x+.5-cx)/rx,(y+.5-cy)/ry; e=abs(nx)**2.4+abs(ny)**2.4
                if e<=1:
                    nz=math.sqrt(max(0,1-e)); v=.12+.64*max(0,-.42*nx-.7*ny+.45*nz)+(n[y,x]-.5)*.5
                    im.p(x,y,ramp('leaf',v*.8+.14) if ny<-.2 and n[y,x]>moss else ramp(r,v))
def blades(im,seed,x0,x1,yb,n,hmin,hmax,r='grass',f=0,frames=1,sway=1.2,lean=.18,lo=.16,hi=.62):
    g=rng(seed); T=[]
    B=sorted([(g.random(),x0+(x1-x0)*g.random(),hmin+(hmax-hmin)*g.random(),g.normal(0,.14),g.random()) for _ in range(n)])
    for z,x,H,sl,u in B:
        c=(x-(x0+x1)/2)/max(1,(x1-x0)/2); H=H*(1-.45*abs(c)); s=sl+c*lean*2; k=sway*math.sin(2*math.pi*(f/frames+u*.25)) if frames>1 else 0
        for t in range(int(H)+1):
            q=t/max(H,1); X=x+s*t*(1+q*.7)+k*q*q; v=lo+(hi-lo)*(.35*z+.65*q)-.08*(c>0); im.p(X,yb-t,ramp(r,v))
        T.append((x+s*H*1.7+k,yb-int(H),z))
    return T
def from_alt(name): return np.array(Image.open(ALT/name).convert('RGBA'))
import colorsys
from scipy import ndimage as ndi
def family(c):
    r,g,b=[v/255 for v in c[:3]]; H,S,V=colorsys.rgb_to_hsv(r,g,b); H*=360
    if V<.09: return 'dark'
    if S<.16 and V>.42: return 'bone'
    if S<.30 and V>.62 and 20<H<70: return 'bone'
    if 18<=H<62: return 'gold' if S>.45 and V>.45 else 'tan'
    if 62<=H<175: return 'green'
    if 175<=H<258: return 'blue'
    if 258<=H<295: return 'lila' if S>.3 and V>.45 else 'wood'
    if H>=316 and S>.58 and .20<V<=.6: return 'red'
    if 295<=H<338: return 'mag' if S>.55 and V>.5 else 'wood'
    return 'red' if S>.52 and V>.20 else ('flame' if S>.5 and V>.6 else 'wood')
BASE=dict(dark='wood',bone='bone',gold='gold',tan='wood',green='green',blue='iron',lila='lila',mag='mag',wood='wood',red='red',flame='flame')
def regrain(src,over={},seed=1,grain='h',amp=.16,vol=.16,lo=.12,hi=.80,frame=None,flat=(),fixed={}):
    """Alte Grafik materialgerecht neu ausleuchten: Form bleibt, Farbreihen, Maserung, Volumen und Licht sind neu.
    fixed: {Hexfarbe: (Farbreihe, Wert)} für Stellen, die exakt sitzen müssen (Augen, Glut)."""
    M={**BASE,**over}; H_,W_=src.shape[:2]; frame=frame or W_; out=np.zeros_like(src); al=src[...,3]>0; L=(src[...,0]*.30+src[...,1]*.59+src[...,2]*.11)/255.
    fam=np.empty((H_,W_),object); fc={}
    for y,x in zip(*np.where(al)): t=tuple(src[y,x,:3]); fc.setdefault(t,family(t)); fam[y,x]=fc[t]
    n=np.tile({'h':fbm(frame,H_,7,seed,sy=1.6),'v':fbm(frame,H_,1.7,seed,sy=8),'n':fbm(frame,H_,3.2,seed)}[grain],(1,W_//frame+1))[:,:W_]
    solid=np.pad(al,1); vals={}
    for f in set(fc.values()):
        l=sorted({float(L[y,x]) for y,x in zip(*np.where(fam==f))}); vals[f]=(l[0],l[-1])
    for f in set(fc.values()):
        m=fam==f; d=ndi.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]; d=np.minimum(d,5); ds=ndi.gaussian_filter(d,.8); gy,gx=np.gradient(ds); r=M[f]; a,b=vals[f]
        for y,x in zip(*np.where(m)):
            key='%02x%02x%02x'%tuple(src[y,x,:3])
            if key in fixed: q,v=fixed[key]; out[y,x]=(*ramp(q,v)[:3],src[y,x,3]); continue
            t=(L[y,x]-a)/(b-a) if b-a>.02 else min(1,L[y,x]*1.7); v=lo+(hi-lo)*(.75*t+.25*min(1,L[y,x]*1.5))
            if f=='red': v=min(v,.60)*.98
            if f not in flat: v+=vol*(gx[y,x]*.8+gy[y,x]*1.0)+(n[y,x]-.5)*amp*2
            up,lf=solid[y,x+1],solid[y+1,x]; dn,rt=solid[y+2,x+1],solid[y+1,x+2]
            if not up or not lf: v=max(v,.30)
            elif not dn or not rt: v=min(v,.20)
            out[y,x]=(*ramp(r,v)[:3],src[y,x,3])
    return out
def rg(name,**k): a=regrain(from_alt(name+'.png'),**k); put(a,name+'.png'); return a
def put(a,name): p=ASSETS/name; assert Image.open(p).size==(a.shape[1],a.shape[0]),name; Image.fromarray(a,'RGBA').save(p)
def glow_from(img,mask_name):
    """Leucht-Ebene: gleiche Pixel wie im neuen Bild, dort wo die alte Leucht-Ebene war."""
    g=from_alt(mask_name); o=np.where(g[...,3:]>0,img,0); put(o.astype(np.uint8),mask_name)
