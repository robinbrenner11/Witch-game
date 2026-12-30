"""Sammelsachen und Sperren (assets/environment/forage, gates). Frame 2/3 tragen das kleine Funkeln wie bisher."""
from stil import *
from natur import cap
E='environment/forage/'
R['berry']=h('0c0e24 161c44 283470 4256a4 6a86d0 9cb8ec d0e0fc ffffff')
def spark(im,gl,x,y,big):
    for dx,dy,v in(((0,0,1),(1,0,.8),(-1,0,.8),(0,1,.8),(0,-1,.8),(2,0,.55),(-2,0,.55),(0,2,.55),(0,-2,.55)) if big else ((0,0,1),)):
        im.p(x+dx,y+dy,ramp('gold',v)); gl and gl.p(x+dx,y+dy,ramp('gold',v))
def berries():
    A,B=[],[]; fr,L=foliage(32,32,[(10,23,8.5,6.5),(22,23,8.5,6.5),(16,15,9,8),(16,22,8,6)],151,dens=.75); g=rng(2); T=[t for t in L if t[3]>.2 and 5<t[1]<27 and 8<t[2]<27]
    P=[]; 
    for i in g.permutation(len(T)):
        if all(abs(T[i][1]-x)+abs(T[i][2]-y)>4 for x,y in P): P.append(T[i][1:3])
        if len(P)==11: break
    for f in range(4):
        im=Img(32,32); im.a=fr[0].a.copy(); gl=Img(32,32)
        for i,(x,y) in enumerate(P):
            for dx,dy,v in((0,0,.62),(1,0,.44),(0,1,.40),(1,1,.24)): im.p(x+dx,y+dy,ramp('berry',v))
            im.p(x,y,ramp('berry',.95)); gl.p(x,y,ramp('berry',.95 if (i+f)%4 else 1))
        if f==2: spark(im,gl,16,9,True)
        if f==3: spark(im,gl,16,9,False)
        A.append(im); B.append(gl)
    strip(A).save(E+'forage_berries.png'); strip(B).save(E+'forage_berries_glow.png'); fr[0].save(E+'forage_berries_picked.png')
def small():
    im=Img(20,12); n=fbm(20,12,3,4,sy=1.5)
    for y in range(12):
        for x in range(20):
            q=(y-6+1.2*math.sin(x*.35))/3.6
            if abs(q)<1 and 2<=x<18+(y%3==0): im.p(x,y,ramp('bark',.56-.34*q+(n[y,x]-.5)*.7))
    for x in range(3,17,4): im.p(x,5+int(1.2*math.sin(x*.35)*-1),ramp('leaf',.7))
    im.save(E+'forage_bark.png')
    im=Img(20,20)                                  # Blütenknospe: Ranke mit glänzender Knospe
    for t in range(9): im.p(10+2*math.sin(t*.5),18-t,ramp('bark',.5-.02*t)); im.p(11+2*math.sin(t*.5),18-t,ramp('bark',.25))
    for x,y in((13,14),(14,13),(15,13),(7,15),(6,14)): im.p(x,y,ramp('leaf',.6))
    for y in range(1,12):
        w=4.6*math.sin(math.pi*min(1,(y+1.2)/12.5))**.8
        for x in range(4,17):
            q=(x-10)/max(w,.1)
            if abs(q)<=1: im.p(x,y,ramp('mag',.52-.34*q-.02*(y-3)+(.22 if abs(q+.45)<.2 else 0)-(.25 if abs(q-.1)<.16 and y>3 else 0)))
    for x,y in((10,0),(9,1)): im.p(x,y,ramp('mag',.9))
    im.p(8,4,ramp('mag',.99)); im.save(E+'forage_bloom_bud.png')
    def crystal(P,n):
        im=Img(20,24)
        for cx,top,w,sl in P:
            for y in range(top,22):
                hw=min(w,(y-top)*.9+.4)
                for x in np.arange(-hw,hw+.01,.5): q=x/max(w,.1); im.p(cx+x+sl*(y-22),y,ramp('lila',.80-.42*(q>.15)-.16*(q>.7)+.18*(abs(q+.55)<.25)-.012*(y-top)))
        rock(im,[(10,22,8.5,2.6)],7,moss=2); im.save(E+n)
    crystal([(5,11,2,.10),(15,12,2,-.10),(8,3,2.6,.03),(12.5,7,2.3,-.06),(10,13,2,0)],'forage_crystal.png'); crystal([(8,18,1.5,.05),(13,19,1.4,-.05)],'forage_crystal_picked.png')
    fr=[]
    for f in range(4):
        im=Img(16,16)
        for t in range(28):
            q=t/27; x,y=2+11.5*q,13.5-12*q+1.6*math.sin(q*3); w=(2.9*math.sin(math.pi*min(1,q*1.05))**.7) if q>.18 else 0
            for j in np.arange(-w,w+.01,.5): im.p(x+j*.72,y+j*.72,ramp('lila',.30-.09*j+.18*(q>.8)+(.10 if int(t/3+abs(j))%3==0 else 0)))
        for t in range(28): q=t/27; im.p(2+11.5*q,13.5-12*q+1.6*math.sin(q*3),ramp('bone',.62+.2*q))
        if f==2: spark(im,None,11,3,True)
        if f==3: spark(im,None,11,3,False)
        fr.append(im)
    strip(fr).save(E+'forage_feather.png')
    A,B=[],[]; 
    for f in range(4):
        im,gl=Img(24,18),Img(24,18); rock(im,[(12,12,10.5,5.6)],9,moss=2); g=rng(4)
        for _ in range(110):
            a=g.random()*6.28; d=math.sqrt(g.random()); x,y=12+math.cos(a)*d*9.6,7.5+math.sin(a)*d*4.2; im.p(x,y,ramp('green',.42-.05*(x-12)/2-.06*(y-7)+g.normal(0,.08)+.12))
        for i,(x,y) in enumerate(((5,6),(8,4),(11,3),(14,4),(17,4),(19,7),(12,6))): im.p(x,y+1,ramp('green',.6)); im.p(x,y,ramp('green',.98)); gl.p(x,y,ramp('green',.99))
        if f==2: spark(im,gl,14,3,True)
        if f==3: spark(im,gl,14,3,False)
        A.append(im); B.append(gl)
    strip(A).save(E+'forage_moss.png'); strip(B).save(E+'forage_moss_glow.png'); im=Img(24,18); rock(im,[(12,12,10.5,5.6)],9,moss=.62); im.save(E+'forage_moss_picked.png')
    fr=[]
    for f in range(4):
        im=Img(24,20); cap(im,None,6,17,4,'red',1,stem=3); cap(im,None,18,18,4,'red',2,stem=3); cap(im,None,12,18,6,'red',3,stem=5)
        for x in range(4,21,3): im.p(x,18,ramp('grass',.6)); im.p(x+1,17,ramp('grass',.75))
        if f==2: spark(im,None,13,5,True)
        if f==3: spark(im,None,13,5,False)
        fr.append(im)
    strip(fr).save(E+'forage_mushroom.png')
    im=Img(20,20); R['swamp']=h('0c1a20 16343a 24584e 3a8a68 62bc84 9ce0a4 d0f8cc ffffff')
    for x,y,w,s in((6,18,3,8),(13,18,4,11),(17,18,2,5)):
        for t in range(s): im.p(x+.6*math.sin(t*.5),y-t,ramp('swamp',.34+.03*t))
        for dx in range(-w,w+1):
            hh_=int((w-abs(dx))*.6)+1
            for d in range(hh_): im.p(x+dx,y-s-d,ramp('swamp',.62+.08*d-.05*dx))
        im.p(x-1,y-s-1,ramp('swamp',.99))
    for x in range(3,18): im.p(x,19,ramp('leaf',.25))
    im.save(E+'forage_swamp_light.png')
def gates():
    old=from_alt('environment/gates/moon_bridge.png'); im=Img(192,32); g=rng(3); n=fbm(192,32,4,8); R['moonst']=h('1c2440 34406c 5668a0 8498c8 b0c0e0 d4e0f0 f0f6fc ffffff'); solid=old[...,3]>0
    from collections import deque
    lab=np.zeros(solid.shape,int); k=0; B=[]
    for y,x in zip(*np.where(solid)):
        if lab[y,x]: continue
        k+=1; Q=deque([(y,x)]); lab[y,x]=k; P=[]
        while Q:
            a,b=Q.popleft(); P.append((a,b))
            for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if 0<=c<32 and 0<=d<192 and solid[c,d] and not lab[c,d]: lab[c,d]=k; Q.append((c,d))
        B.append(P)
    for P in B:
        ys,xs=[p[0] for p in P],[p[1] for p in P]; y0,y1,x0,x1=min(ys),max(ys),min(xs),max(xs)
        if len(P)<20: [im.p(x,y,ramp('moonst',.95)) for y,x in P]; continue
        cx,cy,rx,ry=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2+.6,(y1-y0)/2+.6
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                nx,ny=(x-cx)/rx,(y-cy)/ry; e=abs(nx)**4+abs(ny)**4
                if e>1.05: continue
                v=.70-.12*nx-.12*ny+(n[y,x]-.5)*.7; 
                if e>.62: v=.86 if ny<-.2 or nx<-.6 else .30
                if ny>.72: v=.18
                im.p(x,y,ramp('moonst',v))
    im.save('environment/gates/moon_bridge.png')
    im=Img(64,64); g=rng(12); V=[]
    for i in range(15):
        y0,y1=g.random()*64,g.random()*64; m=(y0+y1)/2+g.normal(0,14); V.append((g.random(),y0,m,y1,1.3+g.random()*2.2))
    for z,y0,m,y1,w in sorted(V):
        for t in range(150):
            q=t/149; x=-2+68*q; y=(1-q)**2*y0+2*q*(1-q)*m+q*q*y1+1.6*math.sin(q*11+z*9)
            for j in np.arange(-w,w+.01,.5): im.p(x,y+j,ramp('leaf' if z<.75 else 'green',(.10+.42*z)-.13*j/w*1.2+.10*(j<-w*.4)+(.08 if t%5==0 else 0)))
            if t%9==0 and z>.35:
                s=1 if t%2 else -1
                for d in range(3): im.p(x+d*.6,y+s*(w+d),ramp('leaf',.35+.3*z-.04*d))
    for x,y in((31,23),(43,26),(45,32),(53,41),(17,38),(26,47)):
        for dx,dy,v in((0,0,.65),(1,0,.5),(0,1,.42),(1,1,.3),(0,-1,.8),(-1,0,.75),(1,-1,.62),(-1,1,.45),(0,-2,.9)): im.p(x+dx,y+dy,ramp('mag',v))
    im.save('environment/gates/swamp_vines.png')
    im2=Img(64,64); im2.a=im.a.copy(); yy,xx=np.mgrid[0:64,0:64]; r=np.minimum(xx,63-xx); e=5+7*fbm(64,64,7,3); im2.a[r>e]=0; g=rng(3)
    for _ in range(16): x,y=8+g.random()*48,6+g.random()*52; im2.p(x,y,ramp('leaf',.35)); im2.p(x+1,y,ramp('leaf',.22))
    im2.save('environment/gates/swamp_vines_open.png')
if __name__=='__main__': berries(); small(); gates()
