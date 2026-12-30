"""Bäume, Büsche, Blumen, Pilze, Steine (assets/environment/flora). Aufruf: python natur.py"""
from stil import *
F='environment/flora/'
def tree_oak():
    W,H=96,120; lobes=[(48,34,30,24),(24,48,20,15),(72,46,20,16),(38,20,18,13),(60,18,16,12),(16,40,12,10),(82,38,11,10),(48,54,26,12),(32,38,17,13),(62,36,18,14),(46,28,16,12)]
    def base(f):
        im=Img(W,H)
        limb(im,[(49,117),(47,100),(50,84),(48,64)],13,7,seed=3)
        for P,a,b,s in(([(49,82),(40,70),(26,58)],6,2.5,4),([(50,78),(60,66),(74,56)],6,2.5,5),([(48,70),(46,56),(40,40)],5,2,6)): limb(im,P,a,b,seed=s)
        for P in([(46,113),(38,117),(31,119)],[(51,113),(60,117),(68,119)],[(48,114),(47,118),(44,119.5)]): limb(im,P,7,2,seed=8)
        return im
    fr,_=foliage(W,H,lobes,11,dens=.60,frames=8,sway=1.1,base=base); strip(fr).save(F+'tree_oak.png')
def tree_elder():
    W,H=72,96; lobes=[(36,26,24,18),(16,36,14,11),(56,35,14,12),(28,14,14,10),(46,14,13,10),(36,38,18,9)]
    def base(f):
        im=Img(W,H)
        for P,a,b,s in(([(36,94),(34,78),(24,58),(16,42)],6,2.5,1),([(37,94),(38,74),(37,48),(35,34)],6.5,3,2),([(39,94),(43,78),(52,60),(58,42)],6,2.5,3)): limb(im,P,a,b,'birch',s,hi=.8)
        for P in([(34,92),(27,94),(22,95.5)],[(40,92),(47,94),(52,95.5)]): limb(im,P,5,1.5,'birch',5,hi=.7)
        return im
    fr,L=foliage(W,H,lobes,23,dens=.62,frames=8,sway=1.0,base=base); g=rng(5)
    top=[t for t in L if t[3]>.42 and t[0]>.9]; C=[top[i] for i in g.permutation(len(top))[:13]]
    for f,im in enumerate(fr):
        for _,x,y,v,q,s,fl,u in C:
            k=1.0*math.sin(2*math.pi*f/8-x*.05-y*.03+u*.6)
            for dx,dy,c in((-3,0,.45),(-2,-1,.7),(-1,-1,.85),(0,-2,.95),(1,-1,.9),(2,-1,.75),(3,0,.5),(-2,0,.6),(0,0,.7),(1,0,.6),(0,-1,.8),(-1,1,.3),(1,1,.3)): im.p(round(x+k)+dx,y+dy,ramp('bone',c))
    strip(fr).save(F+'tree_elder.png')
def tree_fir():
    W,H=72,144; T=[(20,14,17),(38,20,20),(57,25,22),(77,29,23),(98,33,24),(117,35,20)]; g=rng(31); L=[]
    for i,(yb,hw,ht) in enumerate(T[::-1]):
        for _ in range(int(hw*ht*.82)):
            t=math.sqrt(g.random()); x=(g.random()*2-1)*t; y=yb-ht*(1-t); y+=3*abs(x)**2
            tip=t>.86; v=.22+.30*(1-t)+.34*max(0,-x*.5+.4)-(.10 if x>.35 else 0)+(.16 if tip and x<.4 else 0)+g.normal(0,.07)-(.18 if t<.35 and i<5 else 0)
            L.append((i,t+g.random()*.1,36+x*hw,y,v,g.integers(4),g.random()))
    L.sort(key=lambda a:(a[0],a[1])); fr=[]
    for f in range(8):
        im=Img(W,H); limb(im,[(36,142),(36,112)],8,6,seed=2)
        for P in([(34,139),(28,142),(24,143)],[(38,139),(44,142),(48,143)]): limb(im,P,5,1.5,seed=4)
        for y in range(8,118):   # dunkler Kern hinter den Zweigen
            for b,hw,ht in T:
                if b-ht<=y<=b-1:
                    q=int(hw*(y-(b-ht))/ht*.86)
                    for x in range(36-q,37+q): im.p(x,y,ramp('fir',.14+.10*(x<36)))
        for i,_,x,y,v,s,u in L:
            k=1.3*(1-y/140)*math.sin(2*math.pi*f/8-y*.035); st=NEEDLES[(0 if x>36 else 1) if s<3 else 2]
            for dx,dy,m in st: im.p(round(x+k)+dx,y+dy,ramp('fir',adj(v,m)))
        for d in range(5): im.p(36+round(1.2*math.sin(2*math.pi*f/8)),1+d,ramp('fir',.55-.05*d))
        fr.append(im)
    strip(fr).save(F+'tree_fir.png')
def tree_willow():
    W,H=96,144; lobes=[(48,30,30,20),(26,40,18,13),(70,40,18,13),(38,16,17,12),(58,16,16,11),(48,42,28,11),(48,28,18,12)]
    g=rng(41); S=[(6+84*g.random(),34+14*g.random(),24+44*g.random(),g.random(),g.random()) for _ in range(74)]
    S=[(x,y+6*abs((x-48)/42)**2,l*(1-.35*abs((x-48)/42)**3),z,u) for x,y,l,z,u in S]; S.sort(key=lambda a:a[3])
    def strands(im,f,A):
        for x,y,l,z,u in A:
            for t in range(int(l)):
                q=t/l; k=2.0*q*math.sin(2*math.pi*f/8-x*.05-q*1.3+u); X=x+k
                v=.14+.42*z-.12*(x>60)+.16*(t%4==0); im.p(X,y+t,ramp('teal',v))
                if t%3==1 and z>.25: im.p(X+(1 if t%2 else -1),y+t,ramp('teal',v+.06))
            if z>.8: im.p(x+2.0*math.sin(2*math.pi*f/8-x*.05-1.3+u),y+int(l),ramp('teal',.95))
    def base(f):
        im=Img(W,H); strands(im,f,S[:30]); limb(im,[(47,141),(50,120),(47,96),(49,64)],14,8,'grey',seed=7)
        for P,a,b in(([(48,92),(38,76),(26,60)],6,2.5),([(49,88),(60,72),(72,58)],6,2.5)): limb(im,P,a,b,'grey',seed=9)
        for P in([(45,137),(36,141),(28,143)],[(50,137),(60,141),(68,143)]): limb(im,P,7,2,'grey',seed=8)
        return im
    fr,_=foliage(W,H,lobes,43,r='teal',dens=.62,frames=8,sway=1.0,base=base)
    for f,im in enumerate(fr): strands(im,f,S[30:])
    strip(fr).save(F+'tree_willow.png')
def tree_dead():
    im=Img(96,120)
    for P,a,b,s in(([(46,117),(48,96),(45,74),(47,52),(46,30),(44,14)],11,3,1),([(46,68),(32,56),(16,50),(5,42)],6,1.6,2),([(47,58),(60,44),(72,34),(83,16)],6,1.6,3),([(46,40),(54,26),(56,10)],4,1.3,4),([(33,57),(24,40),(26,26)],3.6,1.3,5),
        ([(66,40),(78,42),(90,38)],3,1.2,6),([(60,44),(74,52),(84,54)],3,1.2,7),([(47,86),(58,78),(66,76)],3.4,1.2,8),([(20,51),(12,58),(8,62)],2.4,1,9),([(75,30),(68,20),(66,12)],2.4,1,10)): limb(im,P,a,b,'grey',s)
    for P in([(44,113),(34,117),(27,119)],[(49,113),(60,117),(68,119)]): limb(im,P,6,1.8,'grey',11)
    for x,y,l in((10,44,9),(20,52,7),(78,43,10),(83,54,8),(66,38,6),(30,55,8)):
        for t in range(l): im.p(x+(t%5==3),y+t+1,ramp('teal',.42-.02*t))
    for y in range(100,117):
        for x in range(41,46):
            if im.has(x,y) and rng(y*99+x).random()<.45: im.p(x,y,ramp('leaf',.5))
    im.save(F+'tree_dead.png')
def bushes():
    fr,_=foliage(32,32,[(10,23,8.5,7),(21,22,8.5,8),(15,16,8,7)],51,dens=.75); fr[0].save(F+'bush_1.png')
    fr,_=foliage(48,32,[(12,23,10,7),(36,23,9.5,7),(24,17,13,11),(24,24,14,6)],52,dens=.68); fr[0].save(F+'bush_2.png')
    fr,L=foliage(32,32,[(10,23,8.5,7),(21,22,8.5,8),(16,16,8,7.5)],53,dens=.75); im=fr[0]; g=rng(3); T=[t for t in L if t[3]>.25 and 4<t[1]<28 and t[2]<27]
    for i in g.permutation(len(T))[:11]:
        x,y=T[i][1:3]; im.p(x,y,ramp('red',.62)); im.p(x+1,y,ramp('red',.42)); im.p(x,y+1,ramp('red',.42)); im.p(x+1,y+1,ramp('red',.24)); im.p(x,y-1,ramp('red',.80))
    im.save(F+'bush_berries.png')
    g=rng(9); S=[(5+i*2.3+g.random()*1.4,5+7*g.random()+abs(i-4.5)*.7,g.random()) for i in range(10)]; out=[]
    for f in range(4):
        im,_=foliage(32,32,[(9,25,7,5),(22,25,7.5,5),(16,23,8,5)],54,r='teal',dens=.8); im=im[0]
        for x,y,u in S:
            k=1.2*math.sin(2*math.pi*(f/4+u*.3))
            for t in range(int(y),24): q=1-(t-y)/(24-y); im.p(x+k*q*q,t,ramp('leaf',.42+.2*(t%3==0)))
            for j in range(10):
                q=1-j/18; X=x+k*q*q; v=.86-.055*j+(.1 if j%3==0 else 0); im.p(X+(j%2),y+j,ramp('lila',v)); 
                if j>1: im.p(X+1-2*(j%2),y+j,ramp('lila',v-.2))
        out.append(im)
    strip(out).save(F+'bush_lavender.png')
def ferns():
    for n,seed,N,L0 in(('fern_1',61,11,15),('fern_2',62,13,12)):
        g=rng(seed); A=[(-1.35+2.7*i/(N-1)+g.normal(0,.06),L0*(.8+.35*g.random()),g.random()) for i in range(N)]; A.sort(key=lambda a:-abs(a[0])); out=[]
        for f in range(4):
            im=Img(32,32)
            for a,L,u in A:
                k=.06*math.sin(2*math.pi*(f/4+u*.4)); x,y=16.,29.
                for t in range(int(L*1.5)):
                    q=t/(L*1.5); an=a*(1.0+q*.75)+k*q*2; x+=math.sin(an)*.8; y-=math.cos(an)*.8; v=.24+.42*q-.12*(a>.2)+.1*u; im.p(x,y,ramp('leaf',v))
                    if t%2==0 and t>2:
                        w=max(1,round((1-q)*3.2)); px,py=math.cos(an),math.sin(an)
                        for s in(-1,1):
                            for j in range(1,w+1): im.p(x+px*s*j,y+py*s*j+j*.35,ramp('leaf',v+(.12 if s<0 else -.1)-.03*j))
            out.append(im)
        strip(out).save(F+n+'.png')
def head(im,x,y,kind,glow=None):
    pal,sh=dict(blood=('red',[(0,0,.45),(1,0,.5),(-1,0,.62),(0,-1,.75),(1,-1,.6),(-1,-1,.72),(0,1,.3),(1,1,.24),(-2,0,.5),(2,0,.36),(0,-2,.66)]),
      ember=('flame',[(0,0,.9),(1,0,.7),(-1,0,.8),(0,-1,.95),(1,-1,.75),(-1,-1,.8),(0,1,.6),(0,-2,.6),(0,2,.35),(1,1,.45),(-1,1,.5)]),
      lilac=('lila',[(0,0,.6),(1,0,.5),(-1,0,.72),(0,-1,.8),(1,-1,.66),(-1,-1,.86),(0,1,.4),(1,1,.3),(-1,1,.5),(2,0,.35),(-2,0,.6),(0,-2,.7),(2,-1,.4)]),
      moon=('bone',[(0,0,1.5),(1,0,.9),(-1,0,.92),(0,-1,.96),(0,1,.7),(1,-1,.75),(-1,1,.6),(-1,-1,.8),(1,1,.55),(2,0,.7),(-2,0,.75),(0,-2,.8)]))[kind]
    for dx,dy,v in sh:
        c=ramp('gold',.8) if v>1.2 else ramp(pal,v)
        im.p(x+dx,y+dy,c)
        if glow is not None: glow.p(x+dx,y+dy,c)
def flowers():
    for n,seed in(('blood',71),('ember',72),('lilac',73),('moon',74)):
        g=rng(seed); fr,_=foliage(32,32,[(8,26,6.5,4.5),(23,26,7,4.5),(16,24,8,5)],seed,dens=.85); im=fr[0]; gl=Img(32,32)
        for i,(x,y) in enumerate([(5.5,12.5),(11,7.5),(17,10.5),(21.5,5.5),(27,11.5),(14.5,15.5)][:6 if n!='ember' else 5]):
            x+=g.normal(0,.5); y+=g.normal(0,.7); b=24
            for t in range(int(y),b): X=x+(16-x)*.25*((t-y)/(b-y))**1.5 if t>y else x; im.p(X,t,ramp('leaf',.52-.012*(t-y)))
            m=int((y+b)/2); im.p(x+1,m,ramp('leaf',.7)); im.p(x-1,m+2,ramp('leaf',.6)); head(im,x,y,n,gl)
        im.save(F+f'flowers_{n}.png')
        if n in('ember','moon'): gl.save(F+f'flowers_{n}_glow.png')
def tufts():
    for n,seed,c in(('grass_tuft_1',81,None),('grass_tuft_2',82,'bone'),('grass_tuft_3',83,'lila')):
        out=[]
        for f in range(4):
            im=Img(16,16); T=blades(im,seed,4,12,15,11,4,12,f=f,frames=4,sway=1.2,lo=.28,hi=.95)
            if c:
                for x,y,z in sorted(T,key=lambda t:t[1])[:2]:
                    for dx,dy,v in((0,0,.95),(1,0,.7),(-1,0,.75),(0,-1,.85)): im.p(x+dx,max(1,y)+dy,ramp(c,v))
            out.append(im)
        strip(out).save(F+n+'.png')
    for n,seed,c,N in(('wild_grass_1',84,None,34),('wild_grass_2',85,None,44),('wild_grass_3',86,'bone',30)):
        out=[]
        for f in range(4):
            im=Img(32,32); T=blades(im,seed,5,27,30,N,8,23,f=f,frames=4,sway=2.0,lo=.22,hi=.95,lean=.14)
            if n=='wild_grass_2':
                for x,y,z in sorted(T,key=lambda t:t[1])[:6]:
                    for j in range(4): im.p(x,y+j,ramp('warm',.85-.1*j)); im.p(x+1-(j%2)*2,y+j,ramp('warm',.66))
            if c:
                for x,y,z in sorted(T,key=lambda t:t[1])[:5]:
                    for dx,dy,v in((0,0,.98),(1,0,.7),(-1,0,.8),(0,-1,.9),(0,1,.5)): im.p(x+dx,max(1,y)+dy,ramp(c,v))
            out.append(im)
        strip(out).save(F+n+'.png')
def weeds():
    im=Img(32,32); g=rng(91)
    for a,L in((-1.45,13),(1.45,13),(-1.05,14),(1.1,14),(-.55,13),(.6,13),(.05,14)):
        x,y=16.,29.
        for t in range(int(L)):
            q=t/L; an=a*(.85+.5*q); x+=math.sin(an); y-=math.cos(an)*.85; w=2.7*math.sin(math.pi*min(q*1.06+.05,1))
            for j in np.arange(-w,w+.1,.5):
                v=.36+.24*q-.09*j*(1 if math.cos(an)>0 else -1)*.8-.1*(a>.3)+g.normal(0,.04); c=ramp('leaf',v)
                if abs(j)<.3: c=ramp('red',.42+.2*q)
                elif abs(j)>w-.6 and q>.5: c=ramp('red',.36)
                im.p(x+math.cos(an)*j,y+math.sin(an)*j,c)
    im.save(F+'weed_dock.png')
    fr,_=foliage(32,32,[(9,26,7,4),(23,26,7,4),(16,25,7,4)],92,r='teal',dens=.9,stamps=NEEDLES); im=fr[0]
    for x0,y0 in((16,8),(9,14),(23,13)):
        for t in range(y0,25): im.p(x0+(16-x0)*.3*((t-y0)/(25-y0)),t,ramp('leaf',.45+.15*(t%2)))
        for dx,dy,v in((-1,0,.3),(0,0,.35),(1,0,.25),(-1,-1,.45),(0,-1,.4),(1,-1,.3)): im.p(x0+dx,y0+dy,ramp('leaf',v+.15))
        for dx,dy,v in((-2,-3,.7),(-1,-3,.8),(0,-4,.95),(1,-3,.7),(2,-3,.55),(-1,-2,.6),(0,-2,.7),(1,-2,.5),(0,-3,.85),(-2,-4,.5),(2,-4,.45)): im.p(x0+dx,y0+dy,ramp('lila',v))
    im.save(F+'weed_thistle.png')
def cap(im,gl,x,y,w,r,seed,spots=True,up=0,stem=4):
    """Pilz: Fußpunkt x,y; w halbe Hutbreite."""
    hh=max(2,round(w*.75))
    for t in range(stem):
        for dx in range(-(w>3),1+(w>3)+(w<=3)*0): im.p(x+dx,y-t,ramp('bone',.72-.14*(dx+1)-.05*(stem-t)*.5))
    ty=y-stem
    for dy in range(-hh,1):
        q=math.sqrt(max(0,1-((dy)/(hh+.4))**2)) if dy<0 else 1.0
        for dx in range(-round(w*q),round(w*q)+1):
            nx=dx/w; v=.60-.30*nx-.40*(dy+hh)/(hh+.5)+(0 if r=='mag' else .12); c=ramp(r,v+up); im.p(x+dx,ty+dy,c)
            if gl is not None: gl.p(x+dx,ty+dy,c)
    for dx in range(-w+1,w): im.p(x+dx,ty+1,ramp(r,.16))
    if spots:
        for dx,dy in((-round(w*.5),-hh+1),(round(w*.3),-hh+1),(0,-1),(-w+1,0),(w-2,-1)):
            if w>2: im.p(x+dx,ty+dy,ramp(r,.99)); gl and gl.p(x+dx,ty+dy,ramp(r,.99))
def mushrooms():
    for n,r in(('mushroom_ember','flame'),('mushroom_moon','bone')):
        A,B=[],[]; r2=r if r=='flame' else h('2a2c4a 485080 6c7cb0 90a4d0 b4c8e8 d4e4f8 f0f8ff ffffff')
        for f in range(4):
            im,gl=Img(24,20),Img(24,20); up=(.0,.06,.1,.05)[f]
            cap(im,gl,6,17,3,r2,1,up=up,stem=4); cap(im,gl,14,18,5,r2,2,up=up,stem=6); cap(im,gl,20,18,2,r2,3,up=up,stem=3)
            for x,y0,p in((5,9,0),(12,6,2),(18,10,1)):
                y=y0-((f+p)%4)*1.6; im.p(x+((f+p)%4)//2,y,ramp(r2,.99)); gl.p(x+((f+p)%4)//2,y,ramp(r2,.99))
            A.append(im); B.append(gl)
        strip(A).save(F+n+'.png'); strip(B).save(F+n+'_glow.png')
    A,B=[],[]; g=rng(5); N=12; pts=[(32+26*math.cos(2*math.pi*i/N+.2)+g.normal(0,.8),30+15*math.sin(2*math.pi*i/N+.2)+g.normal(0,.6),[2,3,2,4,3,2,3,4,2,3,2,3][i],i) for i in range(N)]; pts.sort(key=lambda p:p[1])
    for f in range(8):
        im,gl=Img(64,48),Img(64,48)
        for x,y,w,i in pts:
            d=min((f*N/8-i)%N,(i-f*N/8)%N); up=.22*max(0,1-d/2.2)
            for dx in(-2,-1,1,2): im.p(x+dx*1.5,y,ramp('grass',.4)); im.p(x+dx*1.5,y-1,ramp('grass',.55))
            cap(im,gl,round(x),round(y),w,'mag',i,up=up,stem=w)
            if up>.1:
                for k in(5,8): im.p(x+(k%3)-1,y-w*2-k+2,ramp('mag',.95)); gl.p(x+(k%3)-1,y-w*2-k+2,ramp('mag',.95))
        A.append(im); B.append(gl)
    strip(A).save(F+'mushroom_ring.png'); strip(B).save(F+'mushroom_ring_glow.png')
def rocks():
    im=Img(32,32); rock(im,[(20,20,8,7),(9,24,7,6),(20,26,9,5)],3); im.save(F+'rock_1.png')
    im=Img(16,16); rock(im,[(8,10,7,5)],5,moss=.5); im.save(F+'rock_2.png')
    im=Img(64,32); n=fbm(64,32,9,7,sy=2.2)
    for y in range(8,28):
        q=(y-17.5)/10; 
        for x in range(8,61):
            if abs(q)>1 or (x>57 and abs(q)>.75): continue
            v=.62-.42*q-.18*q*q+(n[y,x]-.5)*.6; im.p(x,y,ramp('bark',v))
    for y in range(7,29):
        for x in range(1,17):
            nx,ny=(x-8.5)/6.5,(y-17.5)/10; e=nx*nx+ny*ny
            if e<=1: d=math.sqrt(e); v=.70-.2*(int(d*6)%2)-.12*nx+(.0 if d<.86 else -.35); im.p(x,y,ramp('wood',v))
    for x in range(15,58):
        t=int(7*noise(64,1,6,4)[0,x]-1.2)
        for j in range(t): im.p(x,7+j,ramp('leaf',.74-.11*j+.1*(x%3==0)))
    for x,b in((26,5),(28,3),(47,4)): 
        for t in range(b): im.p(x+t*.4,7-t,ramp('leaf',.5+.08*t))
    cap(im,None,38,25,3,'mag',1,stem=2); cap(im,None,51,26,2,'mag',2,stem=2); im.save(F+'log.png')
    im=Img(32,32); limb(im,[(16,29),(16,14)],19,16,seed=12)
    for P in([(10,27),(5,30),(1,31)],[(22,27),(27,30),(31,31)],[(15,28),(14,30),(12,31.5)]): limb(im,P,6,1.8,seed=13)
    for y in range(8,18):
        for x in range(6,27):
            nx,ny=(x-16)/8.6,(y-12.5)/4; e=nx*nx+ny*ny
            if e<=1: d=math.sqrt(e); im.p(x,y,ramp('wood',.74-.22*(int(d*5)%2)-.1*nx-(.3 if d>.87 else 0)))
    for x in range(8,14):
        for j in range(3+x%3): im.p(x,16+j,ramp('leaf',.62-.09*j))
    cap(im,None,25,30,3,'mag',1,stem=3); cap(im,None,21,31,2,'mag',2,stem=2); im.save(F+'stump.png')
if __name__=='__main__':
    for f in(tree_oak,tree_elder,tree_fir,tree_willow,tree_dead,bushes,ferns,flowers,tufts,weeds,mushrooms,rocks): f()
