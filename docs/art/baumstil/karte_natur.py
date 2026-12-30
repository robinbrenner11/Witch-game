"""Zusätzliche Bäume nach Robins großer Karte: rote Ahorne, Kirschen, helle Weiden, kleine Laubbäume. Aufruf: python karte_natur.py"""
from stil import *
R['scharlach']=h('1a0c18 34101f 581426 82182e aa2436 cc3c3e e4664e f49c6c'); R['purpur']=h('150c1c 281428 401a3a 5c2450 7a3266 9a4a7e b86c98 d898b8'); R['kirsch']=h('241426 44203c 6c3456 965274 bc7894 daa0b0 f0c4c8 fce8e4')
R['olive']=h('10141a 1c2420 2e3a28 44542e 607036 829042 a8b058 d0d080'); R['petrol']=h('0a0e18 101a28 162a36 1e3e48 2a565a 3e746e 5e9484 90b8a0'); R['weide']=h('10141a 1a2820 2c4028 445c30 60783a 80964a a6b464 d0d48e')
F='environment/flora/'
def new(im,n): im.pil().save(ASSETS/(F+n))
AH=[[(0,0,1),(1,0,1),(-1,0,1),(0,-1,1.2),(0,1,.6),(2,-1,1.05),(-2,-1,1.1),(1,1,.45),(-1,1,.5)],[(0,0,1),(1,-1,1.15),(-1,-1,1.2),(0,-2,1.25),(1,0,.9),(-1,0,.95),(0,1,.5)],[(0,0,1),(1,0,.95),(2,0,.85),(1,-1,1.2),(0,-1,1.15),(0,1,.5),(2,1,.4),(-1,0,.9)]]
def laub(n,W,H,lobes,seed,r,stamm,accent=None,st=LEAVES,dens=.60,bark='bark',fr=8):
    def base(f):
        im=Img(W,H); cx=W/2; w0,w1,yt=stamm
        limb(im,[(cx+1,H-3),(cx-1,H*.84),(cx+1,H*.70),(cx,yt)],w0,w1,bark,seed=seed)
        for s,l in((-1,.27),(1,.26)): limb(im,[(cx,H*.70),(cx+s*W*l*.5,H*.58),(cx+s*W*l,H*.46)],w0*.5,2.2,bark,seed=seed+4+s)
        for s in(-1,1): limb(im,[(cx+s,H-6),(cx+s*w0*.8,H-3),(cx+s*w0*1.4,H-1)],w0*.55,1.8,bark,seed=seed+8)
        return im
    F_,_=foliage(W,H,lobes,seed,r=r,dens=dens,frames=fr,sway=1.1,base=base,accent=accent,stamps=st); new(strip(F_),n+'.png')
def baeume():
    A=[(48,34,30,24),(24,46,20,16),(73,46,20,16),(38,19,18,13),(60,18,17,12),(15,40,12,10),(83,38,11,10),(48,55,27,12),(34,38,17,13),(62,36,18,14)]
    laub('tree_maple',96,116,A,401,'scharlach',(12,7,62),('autumn',.35,1),AH,.52); laub('tree_maple_dark',96,116,[(96-a,b,c,d) for a,b,c,d in A],402,'purpur',(12,7,62),('autumn',.4,0),AH,.52)
    laub('tree_petrol',88,104,[(44,30,27,21),(22,42,18,14),(66,42,18,14),(36,16,16,11),(54,15,15,11),(44,48,25,11),(44,32,18,13)],403,'petrol',(11,6,56),('leaf',.4,-1))
    laub('tree_olive',72,84,[(36,26,22,17),(18,35,15,12),(54,35,15,12),(30,14,13,9),(45,14,12,9),(36,40,20,9)],404,'olive',(9,5,46),('weide',.3,-1))
    laub('tree_cherry',88,92,[(44,26,28,17),(20,36,18,12),(68,36,18,12),(34,13,16,10),(56,13,15,9),(44,42,26,10),(44,28,18,12)],405,'kirsch',(9,5,52),('bone',.16,-1),LEAVES,.62)
    laub('tree_small_red',56,68,[(28,22,18,14),(14,30,12,10),(42,30,12,10),(28,12,14,9),(28,34,16,8)],406,'scharlach',(7,4,38),('autumn',.3,1),AH,.55)
def weide():
    W,H=128,136; lobes=[(64,30,38,20),(32,40,24,14),(96,40,24,14),(48,16,24,12),(80,16,22,12),(64,42,34,12),(64,26,22,12)]
    g=rng(441); S=[(5+118*g.random(),32+16*g.random(),30+48*g.random(),g.random(),g.random()) for _ in range(150)]; S=[(x,y+7*abs((x-64)/58)**2,l*(1-.25*abs((x-64)/58)**3),z,u) for x,y,l,z,u in S]; S.sort(key=lambda a:a[3])
    def strands(im,f,A):
        for x,y,l,z,u in A:
            for t in range(int(l)):
                q=t/l; k=2.2*q*math.sin(2*math.pi*f/8-x*.05-q*1.3+u); X=x+k; v=.20+.44*z-.14*(x>80)-.10*q+.18*(t%4==0); im.p(X,y+t,ramp('weide',v)); im.p(X+1,y+t,ramp('weide',v-.12))
                if t%3==1: im.p(X+(2 if t%2 else -1),y+t,ramp('weide',v+.04))
    def base(f):
        im=Img(W,H); strands(im,f,S[:60]); limb(im,[(63,133),(66,112),(62,90),(64,60)],15,9,'bark',seed=7)
        for P,a,b in(([(63,88),(48,72),(34,58)],7,3),([(64,84),(80,68),(96,56)],7,3)): limb(im,P,a,b,'bark',seed=9)
        for P in([(60,129),(48,133),(40,135)],[(66,129),(78,133),(88,135)]): limb(im,P,8,2,'bark',seed=8)
        return im
    fr,_=foliage(W,H,lobes,443,r='weide',dens=.60,frames=8,sway=1.0,base=base)
    for f,im in enumerate(fr): strands(im,f,S[60:])
    new(strip(fr),'tree_willow_lake.png')
def krone():
    """Laubdach hinter dem Uraltbaum, damit seine Krone wie auf der Karte weit ausladend wirkt."""
    W,H=640,270; g=rng(77); im=Img(W,H); L=[]
    for i,(P,a,b) in enumerate((([(300,268),(250,220),(170,190),(90,170)],20,5),([(330,268),(390,215),(470,186),(560,168)],20,5),([(290,250),(220,180),(150,130)],14,4),([(345,250),(420,170),(500,120)],14,4),([(200,205),(160,196),(128,186)],8,3),([(440,200),(486,198),(520,190)],8,3))): limb(im,P,a,b,'bark',seed=30+i)
    for _ in range(64): a=g.random()*2*math.pi; d=math.sqrt(g.random()); x=320+math.cos(a)*d*286; y=112+math.sin(a)*d*82+26*abs((x-320)/300)**2; L.append((x,y,26+g.random()*20,15+g.random()*10))
    L+=[(78,140,34,18),(112,162,36,19),(150,186,34,17),(196,196,30,15),(442,190,32,16),(500,186,36,18),(548,172,34,17),(586,148,30,17)]
    L=[l for l in L if not(abs(l[0]-320)<60 and l[1]>150)]; L.sort(key=lambda l:l[1]*-1)
    fr,_=foliage(W,H,L,78,r='red',dens=.40,accent=('scharlach',.5,-1),stamps=AH,base=lambda f:im,shade=.02); o=fr[0]
    # dunkler Unterton nach hinten: Farbe leicht Richtung Violett, damit der Baum davor steht
    a=o.a.astype(float); m=a[...,3]>0; a[m,:3]=a[m,:3]*[.62,.56,.74]; o.a[:]=a.astype(np.uint8); new(o,'canopy_back.png')
if __name__=='__main__': baeume(); weide(); krone()
