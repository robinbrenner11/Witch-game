"""Bodenkacheln, Übergänge, Klippen und Wasser. Neue Materialien, aber gleiche Aufteilung wie vorher (Vorlage: art_src/alt)."""
import json
from stil import *
G='environment/ground/'; N=32
R['grave']=h('0a0e18 0f1524 141d32 1b2840 24344e 30465f 45607a 6a869a'); R['floor']=h('120c16 1b1320 261a27 33232d 432f36 574043 72574f 947466')
R['moss']=h('0d151a 142420 1c3428 284630 385a38 4c7042 6a8c50 90ac66')
def lum(a): return (a[...,0]*.30+a[...,1]*.59+a[...,2]*.11)/255.
def wrap(a,x,y,c): a[math.floor(y)%N,math.floor(x)%N]=c
def grassy(r,seed,var,lo=.10,hi=.40,n=54,lift=0.):
    """Büschel laufen über den Kachelrand (gleich in allen Varianten), Varianten unterscheiden sich nur innen."""
    a=np.zeros((N,N,4),np.uint8); n1=fbm(N,N,16,seed,True); n2=fbm(N,N,5,seed+3,True); inner=fbm(N,N,9,seed+40+var)
    yy,xx=np.mgrid[0:N,0:N]; e=np.clip(np.minimum(np.minimum(xx,yy),np.minimum(N-1-xx,N-1-yy))/7.,0,1)
    v=lo+(hi-lo)*(n1*.6+n2*.4)+(inner-.5)*.30*e
    for y in range(N):
        for x in range(N): a[y,x]=ramp(r,v[y,x]+lift)
    B=[(g_.random()*N,g_.random()*N,g_.normal(0,.2),g_.random(),g_.random()) for g_ in [rng(seed+7)] for _ in range(n)]
    g=rng(seed+90+var); B+=[(5+g.random()*22,8+g.random()*20,g.normal(0,.2),g.random(),g.random()) for _ in range(22)]
    B.sort(key=lambda b:b[1])
    for x,y,s,z,u in B:
        H=int(3+u*4)
        for k in(-1,0,1):
            hh_=H-abs(k)*(1+int(z*2))
            for t in range(max(1,hh_)): wrap(a,x+k*1.4+(s+k*.28)*t,y-t,ramp(r,lo+.06+.18*z+.34*t/max(hh_,1)+lift+v[int(y)%N,int(x)%N]*.35-.05))
    return a
def deco(a,seed,cols,k=3):
    g=rng(seed); out=a.copy()
    for i in range(k):
        x,y=int(6+g.random()*20),int(6+g.random()*20); c=cols[i%len(cols)]
        if i==0: 
            for dx,dy,v in((0,0,.95),(1,0,.7),(-1,0,.75),(0,-1,.8),(0,1,.55)): out[y+dy,x+dx]=ramp(c,v)
            out[y,x]=ramp('gold',.8)
        else: out[y,x]=ramp(c,.8); out[y,x+1]=ramp(c,.55)
    return out
def crumbs(r,seed,var,lo,hi,n=26,peb=None,amp=.5):
    a=np.zeros((N,N,4),np.uint8); n1=fbm(N,N,11,seed,True); n2=fbm(N,N,3.5,seed+3,True); inner=fbm(N,N,8,seed+40+var)
    yy,xx=np.mgrid[0:N,0:N]; e=np.clip(np.minimum(np.minimum(xx,yy),np.minimum(N-1-xx,N-1-yy))/7.,0,1)
    v=lo+(hi-lo)*(n1*(1-amp)+n2*amp)+(inner-.5)*.20*e
    for y in range(N):
        for x in range(N): a[y,x]=ramp(r,v[y,x])
    for sd,cnt,rng_ in((seed+7,n,(0,N)),(seed+90+var,n//2,(5,27))):
        g=rng(sd)
        for _ in range(cnt):
            x,y=[rng_[0]+g.random()*(rng_[1]-rng_[0]) for _ in(0,1)]; b=v[int(y)%N,int(x)%N]; w=1+int(g.random()*2)
            for dx in range(w+1): wrap(a,x+dx,y,ramp(r,b+.20-.06*dx)); wrap(a,x+dx,y+1,ramp(r,b+.02)); wrap(a,x+dx+1,y+2,ramp(r,b-.14))
        if peb:
            for _ in range(max(2,cnt//6)):
                x,y=[rng_[0]+g.random()*(rng_[1]-rng_[0]) for _ in(0,1)]
                for dx,dy,q in((0,0,.8),(1,0,.62),(2,0,.45),(0,1,.55),(1,1,.42),(2,1,.3),(1,-1,.7),(0,2,.06),(1,2,.05),(2,2,.05),(3,1,.08)): wrap(a,x+dx,y+dy,ramp(peb,q))
    return a
def litter(a,seed,n,sz=(0,32)):
    g=rng(seed)
    for _ in range(n):
        x,y=[sz[0]+g.random()*(sz[1]-sz[0]) for _ in(0,1)]; q=['autumn','warm','autumn','floor'][g.integers(4)]; b=.42+.3*g.random(); f=1 if g.random()<.5 else -1
        for dx,dy,m in((0,0,1),(f,0,.85),(0,-1,1.1),(f,-1,1.15),(2*f,-1,.9),(0,1,.4),(f,1,.3)): wrap(a,x+dx,y+dy,ramp(q,b*m*.9))
    return a
def relight(src,r,seed,lo=.06,hi=.8,amp=.22,s=4,tile=True,moss=None,q=(2,98)):
    """Alte Kachel neu ausleuchten: Helligkeit bleibt, Farbreihe und feine Struktur sind neu. moss: Fugen begrünen."""
    L=lum(src[...,:3].astype(float)); m=src[...,3]>0; a0,a1=np.percentile(L[m],q); H_,W_=L.shape
    n=np.tile(fbm(N,N,s,seed,True),(H_//N+1,W_//N+1))[:H_,:W_] if tile else fbm(W_,H_,s,seed); n2=np.tile(fbm(N,N,9,seed+5,True),(H_//N+1,W_//N+1))[:H_,:W_]
    out=np.zeros_like(src); t=np.clip((L-a0)/(a1-a0+1e-6),0,1)
    for y,x in zip(*np.where(m)):
        v=lo+(hi-lo)*t[y,x]+(n[y,x]-.5)*amp*2
        if moss and t[y,x]<moss[0] and n2[y,x]>moss[1]: c=ramp('moss',.22+n[y,x]*.6)
        else: c=ramp(r,v)
        out[y,x]=(*c[:3],src[y,x,3])
    return out
MAT={}
def materials():
    for i in range(1,7): a=grassy('grass',100,i,.15,.50); MAT['grass',i]=a if i<4 else deco(a,i,[['bone','lila'],['flame','gold'],['mag','mag']][i-4],4)
    for i in range(1,7): a=grassy('grave',200,i,.18,.52); MAT['graveyard',i]=a if i<4 else deco(a,i+20,[['bone','lila'],['lila','bone'],['mag','mag']][i-4],4)
    for i in range(1,6): a=grassy('moss',300,i,lo=.14,hi=.36,n=40); MAT['meadow',i]=a if i!=4 else deco(a,i+9,['bone','gold'],4)
    for i in range(1,6): MAT['soil',i]=crumbs('earth',400,i,.16,.50)
    for i in range(1,6): MAT['earth',i]=crumbs('earth',500,i,.24,.62,n=20,amp=.35)
    for i in range(1,6): MAT['path',i]=crumbs('earth',600,i,.38,.80,n=20,peb='stone',amp=.4)
    MAT['soil',4]=litter(MAT['soil',4],4,2,(8,24)); MAT['soil',5]=deco(MAT['soil',5],3,['flame'],2); MAT['path',4]=litter(MAT['path',4],5,3,(8,24))
    for i in range(1,6): a=crumbs('floor',700,i,.22,.62,n=18,amp=.4); litter(a,701,3); MAT['forest_floor',i]=litter(a,710+i,2+2*(i%3),(5,26))
    for i in range(1,6): MAT['cobble',i]=relight(from_alt(G+f'ground_cobble_{i}.png'),'cobble',800,.06,.96,.13,s=3.2,moss=(.14,.66))
    for i in range(1,6): MAT['slab',i]=relight(from_alt(G+f'ground_slab_{i}.png'),'stone',900,.14,.86,.20,s=4,moss=(.12,.56))
    for f in('bed_1','bed_2','bed_3','bed_cap_left_dry','bed_cap_right_dry','bed_cap_single_dry'): MAT['b',f]=relight(from_alt(G+f'ground_{f}.png'),'earth',420,.10,.92,.16,s=3)
    for f in('bed_4','bed_5','bed_6','bed_cap_left_wet','bed_cap_right_wet','bed_cap_single_wet'): MAT['b',f]=relight(from_alt(G+f'ground_{f}.png'),'floor',420,.06,.70,.14,s=3)
def save(a,n): p=ASSETS/n; assert Image.open(p).size==(a.shape[1],a.shape[0]),n; Image.fromarray(a,'RGBA').save(p)
def rgba(a): return a
def trans(up,lo):
    old=from_alt(G+f'transitions/transition_{up}_{lo}.png'); T=lambda i:old[(i//4)*N:(i//4)*N+N,(i%4)*N:(i%4)*N+N].astype(int)
    U,L=T(15),T(0); out=np.zeros_like(old); hard=up in('cobble','slab')
    nu,nl=MAT[up,1],MAT[lo,1]
    for i in range(20):
        t=T(i); du=np.abs(t-U)[...,:3].sum(-1); dl=np.abs(t-L)[...,:3].sum(-1)
        if hard: m=~(dl<=6) & ~((lum(t[...,:3].astype(float))<lum(L[...,:3].astype(float))*.85)&(np.abs(t[...,0]*L[...,1]-t[...,1]*L[...,0])<900)&(du>12)); m=m if i!=15 else np.ones((N,N),bool)
        else:
            s=(du<dl).astype(float); s[du==dl]=.5; p=np.pad(s,1,mode='edge'); k=sum(np.roll(np.roll(p,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1))[1:-1,1:-1]/9; m=k>.5
        if i==0: m[:]=False
        o=np.where(m[...,None],nu,nl).copy(); P=np.pad(m,2,mode='edge'); n=fbm(N,N,3,i+5,True)
        for y in range(N):
            for x in range(N):
                up1,up2,lf,dn,rt=P[y+1,x+2],P[y,x+2],P[y+2,x+1],P[y+3,x+2],P[y+2,x+3]
                if not m[y,x]:
                    if up1 or up2 or lf: r_={'path':'earth','soil':'earth','earth':'earth','forest_floor':'floor','grass':'grass','graveyard':'grave'}[lo]; o[y,x]=ramp(r_,(.10 if up1 else .20)+n[y,x]*.12)
                    if hard and up1 and o[y,x][3] and n[y,x]>.62: o[y,x]=ramp('moss',.35)
                else:
                    if hard: 
                        if np.abs(t[y,x]-U[y,x])[:3].sum()>40: v=lum(t[y,x][:3].astype(float)[None,None])[0,0]; o[y,x]=ramp('cobble' if up=='cobble' else 'stone',.06+v*1.0+(n[y,x]-.5)*.2)
                    elif up in('grass','meadow','graveyard'):
                        r_={'grass':'grass','meadow':'moss','graveyard':'grave'}[up]
                        if not up1: o[y,x]=ramp(r_,.62+n[y,x]*.3)
                        elif not dn: o[y,x]=ramp(r_,.30+n[y,x]*.45)
                    elif not up1 or not lf: o[y,x]=ramp('floor' if up=='forest_floor' else 'earth',.42+n[y,x]*.2)
        r,c=divmod(i,4); out[r*N:r*N+N,c*N:c*N+N]=o
    save(out,G+f'transitions/transition_{up}_{lo}.png')
def ground():
    materials()
    for k,a in MAT.items():
        if k[0]=='b': save(a,G+f'ground_{k[1]}.png')
        else: save(a,G+f'ground_{k[0]}_{k[1]}.png')
    at=from_alt(G+'ground_atlas.png').copy(); lay=json.load(open(ASSETS/(G+'ground_atlas_layout.json')))
    for n,(c,r) in lay['tiles_col_row'].items(): at[r*N:r*N+N,c*N:c*N+N]=np.array(Image.open(ASSETS/(G+n+'.png')).convert('RGBA'))
    save(at,G+'ground_atlas.png')
    for p in sorted((ALT/G/'transitions').glob('*.png')):
        n=p.stem[11:]; 
        for u in('forest_floor','cobble','earth','grass','graveyard','meadow','slab','soil'):
            if n.startswith(u+'_'): trans(u,n[len(u)+1:]); break
def cliffs():
    for n,r,seed in(('cliff_rock','stone',30),('cliff_wall','stone',31)):
        old=from_alt(f'environment/cliffs/{n}.png'); a=old.copy(); 
        top=relight(old[:192],r,seed,.08,.92,.24,s=4.5,moss=(.10,.56),q=(1,99)); a[:160]=top[:160]; low=old[192:]; a[192:]=relight(low,r,seed+1,.08,.78,.16,s=5,q=(1,99))
        L=lum(old[...,:3].astype(float)); g=rng(seed); al=old[...,3]>0
        hi=al&(L>np.percentile(L[al],95)*.92)&(np.arange(256)[:,None]<128)   # helle Oberkante wird Gras, das überhängt
        gn=np.tile(fbm(N,N,3,seed+9,True),(9,9))[:256,:256]; gl=np.tile(noise(N,1,3,seed+4,True),(1,9))[0,:256]
        for x in range(256):
            for y0 in(0,96):
                if hi[y0+1,x] or hi[y0+2,x]:
                    d=int(5+gl[x]*7)
                    for t in range(d):
                        if al[y0+t,x]: a[y0+t,x]=(*ramp('grass',.66-.42*t/d+(gn[y0+t,x]-.5)*.5)[:3],255)
        rows=slice(132,192); keep=old[rows][...,3]
        a[rows][...,3]=keep; a[...,3]=old[...,3]; save(a,f'environment/cliffs/{n}.png')
def water():
    for n in('water_animated','water_placeholder'):
        old=from_alt(f'environment/water/{n}.png'); out=old.copy()
        for c,(lo,hi,q) in enumerate(((.20,.66,(1,99.5)),(.32,.84,(1,99.5)),(.48,.97,(1,99.5)),(.20,.66,(1,99.5)))):
            s=slice(c*32,c*32+32); out[:,s]=relight(old[:,s],'water',60+c,lo,hi,.05,s=6,q=q)
        save(out,f'environment/water/{n}.png')
def tree_ground():
    """Boden unter dem Uraltbaum: Erde, Moos und Grasbüschel laufen in die Wiese aus (Weltmitte 816,128 = Bildmitte)."""
    W_,H_=320,104; X0,Y0=656,76; im=Img(W_,H_); g=rng(4); n2=fbm(W_,H_,14,13); n3=fbm(W_,H_,5,24); yy,xx=np.mgrid[0:H_,0:W_]; wx,wy=xx+X0,yy+Y0
    q=np.sqrt(((wx-816)/132.)**2+((wy-128)/40.)**2)+(n2-.5)*.42; hw=15+np.clip((wy-150)/6.,0,4)+(n2-.5)*9; path=(np.abs(wx-816-3*np.sin(wy/9.))<hw)&(wy>140)
    for y in range(H_):
        for x in range(W_):
            if path[y,x]: im.a[y,x]=ramp('earth',.46+.34*n3[y,x])
            elif q[y,x]<1: im.a[y,x]=ramp('earth',.18+.46*n3[y,x]*min(1,q[y,x]*1.2)) if n2[y,x]<.5 else ramp('grass',.14+.45*n3[y,x])
    for sx,sy,rx,ry in((813,160,8,3.4),(822,169,7,3),(811,176,8,3)):
        for y in range(sy-5,sy+7):
            for x in range(sx-9,sx+10):
                e=((x+.5-sx)/rx)**2+((y+.5-sy)/ry)**2; e2=((x+.5-sx)/rx)**2+((y-1-sy)/ry)**2
                if e<=1: im.p(x-X0,y-Y0,ramp('stone',.55+.18*(sy-y)/ry+.35*(n3[min(H_-1,y-Y0),x-X0]-.5)))
                elif e2<=1: im.p(x-X0,y-Y0,ramp('earth',.05))
    P=sorted([(g.random()*W_,g.random()*H_) for _ in range(2300)],key=lambda p:p[1])
    for x,y in P:
        k=q[int(y),int(x)]
        if path[int(y),int(x)] or k<.84 or k>1.10: continue
        for b in range(5):
            dx=g.integers(-3,4); L=int(3+g.random()*4); s=dx*.22+g.normal(0,.12); v=.20+.26*n2[int(y),int(x)]+g.normal(0,.05)
            for t in range(L): im.p(x+dx*.5+s*t,y-t,ramp('grass',v+.34*t/L))
    LV=h('6e1830 962c48 c0284c 4d1230 5c1e4e')
    for _ in range(190):
        x,y=g.random()*W_,g.random()*H_
        if q[int(y),int(x)]<1.0: c=LV[g.integers(5)]; im.p(x,y,c); im.p(x+1,y,c); im.p(x+1,y-1,LV[2])
    save(im.a,'environment/shelter/hollow_tree_ground.png')
if __name__=='__main__': tree_ground(); ground(); cliffs(); water()
