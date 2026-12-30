"""Bildtafeln fürs Grimoire: Pflanzen, Funde und Wesen, je 150x206, gemalt mit Tuschekontur und Schatten auf dem Papier.
Aufruf: python docs/art/baumstil/tafeln.py [name …]   schreibt assets/ui/grimoire/plates/<name>.png"""
from buch_export import *
P_=Z/'plates'; P_.mkdir(exist_ok=True); W_,H_=150,206; TAFEL={}
R['geist']=h('1c1838 322c5c 54509a 7c78c4 a4a2e0 c6c8f4 e2e8ff ffffff'); R['nachtbl']=h('0a0a1c 12143a 1e2458 2e3a7c 4456a4 6a7cc8 9aacE6 d0dcff'); R['minze']=h('08201c 0e3a30 1a5e4a 2c8a68 4cb88a 84deb0 bcf6d4 f2fff4'); R['holzr']=h('1a0f12 3a2018 5e3422 86502e aa7040 ca925a e4b67e f8dcae')
def tafel(f): TAFEL[f.__name__.rstrip('_')]=f; return f
class T(Bild):
    def __init__(s,seed=1): super().__init__(W_,H_); s.g=rng(seed); s.n=fbm(W_,H_,4,seed); s.f=fbm(W_,H_,2,seed+3); s.k=fbm(W_,H_,14,seed+7)
    def tint(s,m,r,v): s.set(m,r,np.clip(v,0,.99))
    def ueber(s,m,k=(.46,.42,.55),dx=1,dy=2):
        """Schatten und dunkle Kante dort, wo die neue Form über Gemaltem liegt."""
        da=s.a[...,3]>0; sh=schub(m,dx,dy)&~m; s.dunkel(sh&da,k); s.dunkel((edt(~m)<1.01)&~m&da,(.40,.36,.46))
def verlauf(P,n=160): return np.array(kurve(P,n))
def strang(t,P,w0,w1,r,seed=1,rau=.5,hell=0,quer=False):
    """Stängel, Wurzel, Ranke: rund schattiert, Maserung längs."""
    K_=verlauf(P); n=len(K_); X,Y=t.x+.5,t.y+.5; best=np.full((t.h,t.w),1e9); U=np.zeros((t.h,t.w)); S=np.zeros((t.h,t.w)); Wd=np.ones((t.h,t.w))
    for i in range(n-1):
        a,b=K_[i],K_[i+1]; d=b-a; L=d@d+1e-9; q=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); px,py=X-a[0]-q*d[0],Y-a[1]-q*d[1]; D=np.hypot(px,py); u=(i+q)/(n-1); w=(w0+(w1-w0)*u)/2; e=D/np.maximum(w,.55); m=e<best; best[m]=e[m]; U[m]=u[m]; L2=math.sqrt(L); S[m]=((px*-d[1]+py*d[0])/L2)[m]; Wd[m]=w[m]
        if i==0: nx=np.zeros_like(X); ny=np.zeros_like(X)
        nx[m]=(px/np.maximum(w,.55))[m]; ny[m]=(py/np.maximum(w,.55))[m]
    m=best<=1; t.ueber(m); nz=np.sqrt(np.clip(1-best**2,0,1)); mas=fbm(260,40,7,seed,sy=2)[np.clip(((S/np.maximum(Wd,.6)+1)*16).astype(int),0,39),(U*259).astype(int)]
    v=.20+hell+.62*np.clip(-.6*nx-.5*ny+.5*nz,0,1)+(mas-.5)*rau+((np.sin(U*n*.9)*.10) if quer else 0); t.tint(m,r,np.clip(v,.05,.92)); return m
def blatt(t,x,y,an,l,w,r='leaf',v=.48,krumm=0,zack=0,rippen=5,spitz=.8,rand=.16,ader=None):
    X,Y=t.x+.5-x,t.y+.5-y; c,s=math.cos(an),math.sin(an); q=(X*c+Y*s); j=-X*s+Y*c-krumm*(np.clip(q,0,l)/l)**2*l*.5; u=q/l; ww=w*np.sin(np.pi*np.clip(u,0,1)**spitz)*(1-zack*((q*.42)%1)); m=(u>0)&(u<1)&(np.abs(j)<=ww)
    if not m.any(): return m
    t.ueber(m); licht=(-s*-.6+c*-.7); seite=np.sign(j)*(1 if licht>0 else -1); rip=np.abs(((q-np.abs(j)*.9)/l*rippen*1.6)%1-.5)<.10
    vv=v+.13*seite*1.0-.16*(np.abs(j)<.55)-.09*(rip&(np.abs(j)<ww-.9))+(t.n-.5)*.22+.08*(1-u)-rand*(ww-np.abs(j)<.9)+.10*((ww-np.abs(j)<2)&(ww-np.abs(j)>=.9)&(seite>0))
    t.tint(m,r,vv)
    if ader: k=m&(np.abs(j)<.55); t.tint(k,ader[0],ader[1])
    return m
def ball(t,cx,cy,rx,ry,r,v0=.16,k=.70,rau=.18,glanz=True,mask=None):
    dx,dy=(t.x+.5-cx)/rx,(t.y+.5-cy)/ry; e=dx*dx+dy*dy; m=e<=1
    if mask is not None: m&=mask
    t.ueber(m); v=v0+k*np.clip(-.42*dx-.55*dy+.55*np.sqrt(np.clip(1-e,0,1)),0,1)+(t.n-.5)*rau+.10*((e>.72)&(dx+dy>.5)); t.tint(m,r,v)
    if glanz: t.tint(m&(np.hypot(dx+.38,dy+.42)<.17),r,.97)
    return m
def schein(t,cx,cy,r,c,k=.5):
    """Leuchten auf dem Papier in drei harten Stufen (halbdurchsichtig, kein weicher Verlauf)."""
    D=np.hypot(t.x+.5-cx,t.y+.5-cy)+1.6*np.sin(np.arctan2(t.y-cy,t.x-cx)*9); frei_=t.a[...,3]==0
    for q,a in((1,.16),(.72,.30),(.46,.46)): m=(D<r*q)&(frei_|(t.a[...,3]<250)); t.a[m,:3]=hx(c); t.a[m,3]=int(255*a*k*1.6)
def funke(t,x,y,c,gross=False):
    """Schwebender Funke: knapp unter voller Deckkraft, damit fertig() keine Kontur darum zieht."""
    for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)) if gross else ((0,0),):
        X,Y=int(x)+a,int(y)+b
        if 0<=X<W_ and 0<=Y<H_ and t.a[Y,X,3]<=250: t.a[Y,X]=(*hx(c),249)
def schub(m,dx,dy):
    o=np.zeros_like(m); o[dy:,dx:]=m[:m.shape[0]-dy,:m.shape[1]-dx]; return o
def fertig(t):
    """Tuschekontur, Schatten auf dem Papier."""
    al=t.a[...,3]>250; k=(edt(~al)<1.01)&~al; S=schub(al,4,4)&~al&~k; o=t.a.copy(); q=S&(o[...,3]<60); o[q]=(70,40,40,58); o[k]=(*hx('360e24'),255); return o
@tafel
def blood_rose():
    b=Bild(W_,H_); rosenbild(b,0,0); m=b.a[...,3]>0
    o=b.a.copy(); return o
@tafel
def mandrake():
    t=T(3); 
    for p,a,b in(([(66,96),(50,118),(30,128),(18,146)],15,3),([(86,96),(104,112),(122,116),(134,134)],14,3),([(68,138),(58,162),(60,182),(46,202)],19,3),([(86,138),(96,160),(90,184),(104,203)],18,3)): strang(t,p,a,b,'holzr',int(a*7+p[0][0]),.55,0,True)
    for x,y,an,l in((20,143,2.4,10),(30,128,2.0,9),(132,131,.9,11),(122,117,.2,10),(48,197,2.5,9),(60,176,2.9,9),(101,198,.3,10),(92,172,.4,9)): strang(t,[(x,y),(x+math.cos(an)*l*.6,y+math.sin(an)*l*.6+1),(x+math.cos(an)*l,y+math.sin(an)*l+4)],2.2,.8,'holzr',x,.3)
    X,Y=t.x+.5,t.y+.5; hw=np.interp(Y,[70,84,98,112,126,142,154],[12,21,25,24,22,18,6]); m=(np.abs(X-76-1.5*np.sin(Y*.09))<hw)&(Y>70)&(Y<154); t.ueber(m); u=(X-76)/np.maximum(hw,1); nz=np.sqrt(np.clip(1-u*u,0,1))
    v=.20+.60*np.clip(-.5*u+.5*nz+.10,0,1)+(fbm(W_,H_,9,31,sy=1.6)-.5)*.62-.10*((Y+u*u*5)%9<1.4); t.tint(m,'holzr',v)
    for x0,y0,sx in((66,98,1),(86,98,-1)):                           # schlafende Augen
        for i in range(9): x=x0-4+i; y=y0+int(2.4*math.sin(i/8*math.pi)); t.a[y,x]=(*hx('1a0f12'),255); t.a[y-1,x]=(*ramp('holzr',.30)[:3],255); (i%3==1) and t.a.__setitem__((y+1,x),(*hx('3a2018'),255))
        for i in range(8): t.a[y0-7-int(1.6*math.sin(i/7*math.pi)),x0-4+i]=(*ramp('holzr',.86)[:3],255)
    for i in range(7): t.a[111+(i%2),73+i]=(*hx('3a2018'),255)
    for dy in range(4): t.a[103+dy,75]=(*ramp('holzr',.90)[:3],255); t.a[103+dy,78]=(*ramp('holzr',.24)[:3],255)
    ball(t,76,118,4.6,2.6,'holzr',.02,.1,.1,False); t.tint((np.hypot((X-76)/3.4,(Y-117.4)/1.5)<1),'red',.22)
    for x,y in((58,106),(94,106)): t.tint(np.hypot((X-x)/4,(Y-y)/2.2)<1,'red',.62)
    for a,l,w,v,k in((-2.95,58,13,.38,-.5),(-.2,58,13,.36,.5),(-2.62,62,14,.44,-.3),(-.52,62,14,.42,.3),(-2.25,60,13,.50,-.2),(-.9,60,13,.47,.2),(-1.86,54,12,.55,-.1),(-1.28,54,12,.52,.1)): blatt(t,76,76,a,l,w,'leaf',v,k,0,7,.62)
    for i,(a,r_) in enumerate(((0,9),(1.05,9),(2.1,9),(3.14,9),(4.2,9),(5.2,9))): blatt(t,76+math.cos(a)*2,66+math.sin(a)*2,a,12,5,'gold',.50,0,0,3)
    ball(t,76,66,4.4,4,'warm',.30,.6); return fertig(t)
@tafel
def ghost_fern():
    t=T(5); schein(t,75,96,74,'c8c4f4',.55)
    for i,(a,l,k) in enumerate(((-2.80,45,-.8),(-.34,45,.8),(-2.52,54,-.6),(-.62,54,.6),(-2.24,98,-.45),(-.90,98,.45),(-1.92,130,-.25),(-1.22,130,.25),(-1.57,160,.05))):
        c,s=math.cos(a),math.sin(a); K_=[(75+c*l*u-s*k*l*.5*u*u,192+s*l*u+c*k*l*.5*u*u+ (0 if abs(c)<.4 else 26*u*u)) for u in(0,.33,.66,1)]; Q=verlauf(K_,60); n=len(Q)
        for j in range(6,n-1,3):
            u=j/n; d=Q[min(j+1,n-1)]-Q[j-1]; an=math.atan2(d[1],d[0]); L=(2+13*math.sin(math.pi*min(1,u*.90+.10))**.8)*(.45+l/210)
            for se in(-1,1): blatt(t,Q[j][0],Q[j][1],an+se*(1.12-.3*u),L,2.1,'geist',.42+.05*i*.6+.18*u+(.06 if se<0 else -.04),se*-.25,0,2,.7,.10)
        strang(t,K_,2.6,1,'geist',i+3,.2,-.06)
        for q in range(4): e=Q[-1]; t.a[int(np.clip(e[1]-q*.4,0,H_-1)),int(np.clip(e[0],0,W_-1))]=(255,255,255,255)
    for x,y,rx in((62,194,12),(88,195,12),(75,197,16)): ball(t,x,y,rx,7,'moss',.16,.6,.4,False)
    g=rng(8)
    for i in range(26): funke(t,12+g.random()*126,10+g.random()*150,'7c78c4' if i%3 else 'ffffff',i%5==0)
    return fertig(t)
@tafel
def lantern_berry():
    t=T(7); beeren=[(36,96,13),(112,104,14),(56,138,11.5),(98,58,11),(122,150,11)]
    for x,y,r_ in beeren: schein(t,x,y+3,r_*2.5,'ffb450',.7)
    haupt=[(76,204),(70,160),(80,118),(72,76),(80,30)]; strang(t,haupt,6,2.4,'autumn',1,.4)
    Z_=[[(72,160),(56,150),(40,120),(36,84)],[(78,124),(98,104),(112,84),(112,90)],[(71,150),(62,132),(56,122),(56,126)],[(74,84),(86,58),(98,42),(98,46)],[(74,150),(96,142),(118,128),(122,138)]]
    for i,p in enumerate(Z_): strang(t,p,3.6,1.6,'autumn',i+4,.4)
    for x,y,a,l,w in((72,178,2.8,34,8),(74,172,.4,32,8),(60,150,3.4,26,7),(78,112,3.3,30,8),(82,100,-.2,24,7),(74,66,3.6,26,7),(78,48,-.5,26,7),(80,32,-1.5,24,7),(79,34,3.9,22,6),(80,34,-.8,20,6),(104,96,-1.2,20,6),(44,122,3.8,18,6),(100,142,.9,22,6)): blatt(t,x,y,a,l,w,'autumn',.52,.2*(1 if math.cos(a)>0 else -1),0,6)
    for x,y,r_ in beeren:
        for s in(-.5,.5,0): blatt(t,x,y-r_-2,1.57+s*1.3,r_*.8,3,'leaf',.42)
        ball(t,x,y,r_,r_*1.12,'flame',.28,.62,.10,False); D=np.hypot((t.x+.5-x)/r_,(t.y+.5-y-r_*.2)/(r_*1.1)); t.tint(D<.52,'flame',.84-.25*D); t.tint(D<.26,'flame',.98)
        an=(t.x+.5-x)/r_
        for q in(-.62,-.22,.22,.62): k=(np.abs(an-q*np.sqrt(np.clip(1-((t.y+.5-y)/(r_*1.12))**2,0,1)))<.05)&(D<.98)&(D>.5); t.tint(k,'flame',.36)
        for a in(-2.6,-2.0,-1.1,-.5): blatt(t,x,y-r_+1,a+3.14 if False else (1.57+(a+1.57)*1.1),7,2.6,'autumn',.6)
    return fertig(t)
@tafel
def nightshade():
    t=T(9); strang(t,[(75,205),(74,180),(76,150)],8,5,'bark',2,.5)
    for i,p in enumerate(([(75,176),(56,150),(36,128)],[(76,176),(98,152),(116,132)],[(75,160),(62,120),(52,84)],[(76,160),(90,118),(100,82)],[(76,150),(76,100),(76,60)])): strang(t,p,4,2,'bark',i+3,.4)
    g=rng(12); L=[]
    for i in range(56): a=g.random()*6.283; r_=math.sqrt(g.random()); L.append((75+math.cos(a)*r_*52,112+math.sin(a)*r_*62,a))
    for x,y,a in sorted(L,key=lambda q:-abs(q[0]-75)-abs(q[1]-112)*.6): blatt(t,x,y,a+g.normal(0,.35),20+g.random()*9,8+g.random()*2,'nachtbl',.34+.20*(1-(y-50)/130)+.08*g.random(),0,0,5,.7,.14)
    for x,y in((52,70),(98,72),(74,112),(38,120),(114,124),(72,48),(88,150)):
        for i,(dx,dy) in enumerate(((0,0),(8,3),(-6,6),(3,9))[:3+(x%2)]):
            ball(t,x+dx,y+dy,5.2,5.4,'mag' if (i+x)%3 else 'red',.18,.66,.06); 
            for s in(-1,0,1): t.a[int(y+dy-5),int(x+dx+s)]=(*ramp('leaf',.6)[:3],255)
    for cx,cy in((58,98),(96,104),(76,78)):                        # Sternblüten
        for i in range(5): blatt(t,cx,cy,i*1.2566-1.57,11,4.2,'lila',.70,0,0,2,.7)
        ball(t,cx,cy,2.8,2.8,'gold',.4,.6,.05,False)
    return fertig(t)
@tafel
def moon_chalice():
    t=T(11); schein(t,75,62,64,'cfe0ff',.75); strang(t,[(76,203),(72,176),(80,146),(76,112)],6,4,'lila',3,.35,-.08)
    for x,y,a,l,w,k in((75,190,3.0,52,11,-.45),(76,188,.14,52,11,.45),(74,186,2.35,50,10,-.3),(78,182,.75,50,10,.3),(77,154,3.5,30,8,.3),(78,146,-.4,30,8,-.3)): blatt(t,x,y,a,l,w,'cloth',.52,k,0,6,.7,.14,('gold',.62))
    for a,l,w,v,k in((-2.75,46,12,.40,-.5),(-.40,46,12,.36,.5),(-2.35,54,13,.48,-.35),(-.80,54,13,.42,.35)): blatt(t,76,96,a,l,w,'lila',v,k,0,6,.75,.12,('mag',.7))
    X,Y=t.x+.5,t.y+.5; hw=np.interp(Y,[40,56,74,90,102,110],[34,31,26,19,10,4]); wel=3.5*np.abs(np.sin((X-76)*.16)); m=(np.abs(X-76)<hw)&(Y>40+wel)&(Y<110); t.ueber(m); u=(X-76)/np.maximum(hw,1); t.tint(m,'geist',.40+.42*np.clip(-.5*u+.5*np.sqrt(np.clip(1-u*u,0,1))+.05,0,1)+(t.k-.5)*.12-.14*(np.abs(np.sin(u*5.2))<.09)-.10*(Y>98))
    e=np.hypot((X-76)/33,(Y-44)/11); m=e<1; t.ueber(m); t.tint(m,'geist',.36+.2*e); i=np.hypot((X-76)/27,(Y-46)/8)<1; t.tint(i,'water',.86-.2*np.hypot((X-76)/27,(Y-46)/8)); t.tint(np.hypot((X-70)/9,(Y-45)/3)<1,'bone',.99); k=(np.abs(e-.93)<.06); t.tint(k,'geist',.99)
    for i in range(5): a=-2.5+i*.47; strang(t,[(76,46),(76+math.cos(a)*14,30+math.sin(a)*4),(76+math.cos(a)*22,18+abs(i-2)*4)],1.6,1,'gold',i,.1,.2); ball(t,76+math.cos(a)*22,17+abs(i-2)*4,2.4,2.4,'gold',.5,.5,.05)
    g=rng(3)
    for i in range(18): funke(t,75+g.normal(0,30),30+g.normal(0,16),'ffffff' if i%2 else '7c78c4',i%4==0)
    return fertig(t)
def boden(t,y,seed,r='moss',b=60):
    g=rng(seed)
    for i in range(9): x=75+(i-4)*b/4.5; ball(t,x,y+3+abs(i-4)*.8,10+g.random()*4,6+g.random()*3,r,.14,.6,.5,False)
    for i in range(46): x=75+g.normal(0,b*.46); blatt(t,x,y+2+g.random()*4,-1.57+g.normal(0,.45),6+g.random()*8,1.3,'grass',.5+.3*g.random(),0,0,1)
def pilz(t,x,y,hh,rx,ry,hut,stiel_='bone',neig=0,punkte=0,seed=1):
    strang(t,[(x,y),(x+neig*.3,y-hh*.5),(x+neig,y-hh)],rx*.42,rx*.30,stiel_,seed,.35); cx,cy=x+neig,y-hh; X,Y=t.x+.5,t.y+.5
    m=(np.hypot((X-cx)/rx,(Y-cy)/(ry*.42))<1); t.ueber(m); t.tint(m,stiel_,.34-.18*(np.abs(((X-cx)/rx*9)%1-.5)<.2))
    m=(np.hypot((X-cx)/rx,(Y-cy-1)/ry)<1)&(Y<cy+1+ry*.10*np.cos((X-cx)/rx*1.5)); t.ueber(m); dx,dy=(X-cx)/rx,(Y-cy)/ry; v=.22+.62*np.clip(-.45*dx-.6*dy+.42*np.sqrt(np.clip(1-dx*dx-dy*dy,0,1)),0,1)+(t.n-.5)*.24-.18*(Y>cy-ry*.06); t.tint(m,hut,v); g=rng(seed+5)
    for _ in range(punkte):
        a,q=g.random()*math.pi+math.pi,g.random()**.6*.86; px,py=cx+math.cos(a)*rx*q,cy+math.sin(a)*ry*q; r_=.9+1.7*g.random()*(1-q*.5); d=np.hypot((X-px)/(r_*1.3),(Y-py)/r_)<1; t.tint(d&m,'flame' if hut=='red' else 'minze',.86)
@tafel
def ember_morel():
    t=T(13); schein(t,72,110,60,'ffb070',.5); boden(t,186,4)
    pilz(t,106,184,46,21,17,'red','bone',7,9,3); pilz(t,38,186,38,18,14,'red','bone',-6,7,5); pilz(t,72,188,88,36,29,'red','bone',2,18,7)
    pilz(t,122,192,14,9,7,'red','bone',2,3,9); pilz(t,54,194,12,8,6,'red','bone',-2,3,11); g=rng(6)
    for s,x0 in((0,66),(2,92),(4,44)):                                # Rauchfäden
        for i in range(70): y=int((64 if x0==66 else 112)-i*.8); x=x0+6*math.sin(i*.12+s)+i*.08; w=2.4*math.sin(math.pi*i/70); m=(np.abs(t.x+.5-x)<w)&(t.y==y)&(t.a[...,3]<250); t.a[m]=(120,104,116,110)
    for i in range(26): funke(t,72+g.normal(0,34),84+g.normal(0,34),'e4742c' if i%3 else 'b84428',i%5==0)
    return fertig(t)
@tafel
def dusk_berries():
    t=T(15); strang(t,[(128,18),(100,40),(74,70),(60,112),(64,150)],6,2,'bark',3,.6); 
    for i,p in enumerate(([(96,44),(112,64),(116,92)],[(78,66),(50,70),(32,92)],[(62,104),(84,120),(92,140)],[(61,112),(42,128),(34,146)])): strang(t,p,3,1.4,'bark',i+4,.5)
    for x,y,a,l,w in((122,22,2.6,32,11),(118,26,.5,28,10),(100,40,3.6,36,12),(98,44,.1,34,12),(76,66,-2.2,32,11),(74,74,.35,34,12),(52,70,3.5,30,10),(62,98,2.6,34,11),(64,104,-.1,26,9),(62,128,2.2,26,9)): blatt(t,x,y,a,l,w,'teal',.52,.15,0,6,.75)
    for cx,cy,n,s in((116,108,9,1),(32,106,8,2),(92,154,11,3),(36,160,8,4),(64,170,9,5)):
        g=rng(s+20); Pk=[(cx+g.normal(0,8),cy+g.normal(0,9)) for _ in range(n)]
        for x,y in sorted(Pk,key=lambda q:q[1]): ball(t,x,y,7,7.2,'lila' if g.random()<.35 else 'nachtbl',.24,.70,.08); t.tint((np.hypot(t.x+.5-x-1,t.y+.5-y-5.4)<1.7),'nachtbl',.08); t.tint((np.hypot((t.x+.5-x+3)/2.6,(t.y+.5-y-1)/1.2)<1),'geist',.72)
    return fertig(t)
@tafel
def owl_feather():
    t=T(17); K_=verlauf([(44,198),(50,164),(64,116),(88,68),(106,30)],240); n=len(K_); X,Y=t.x+.5,t.y+.5; best=np.full((t.h,t.w),1e9); U=np.zeros((t.h,t.w)); S=np.zeros((t.h,t.w))
    for i in range(n-1): 
        a,b=K_[i],K_[i+1]; d=b-a; L=math.hypot(*d); px,py=X-a[0],Y-a[1]; D=np.hypot(px,py); m=D<best; best[m]=D[m]; U[m]=i/n; S[m]=((-px*d[1]+py*d[0])/L)[m]
    u=np.clip((U-.20)/.80,0,1); wl=19*np.sin(np.pi*np.clip(u*.90+.06,0,1))**.55; wr=26*np.sin(np.pi*np.clip(u*.92+.05,0,1))**.55; ww=np.where(S<0,wl,wr); fr=(np.sin(U*230+np.abs(S)*.5)+np.sin(U*97+2+np.abs(S)*.3))*1.1; luecke=((U*31+np.abs(S)*.012)%1<.055)&(np.abs(S)>ww*.45)&(np.sin(U*40)>.1)
    m=(U>.20)&(U<.995)&(Y>30-(X-106)*.3)&(np.abs(S)<ww+fr)&~luecke; barb=(U*150-np.abs(S)*.62)%1; band=np.sin(U*34-np.abs(S)*.16)
    v=.30+.16*(barb<.35)-.12*(barb>.8)+.12*(S<0)+.30*np.clip(band,0,1)*(np.abs(S)/np.maximum(ww,1)<.9)-.12*(np.abs(S)>ww-1.5)+(t.n-.5)*.14; t.tint(m,'lila',np.clip(v-.14,.04,.8)); dun=m&(band<-.2); t.tint(dun,'nachtbl',np.clip(v[dun] if False else v-.10,.04,.7))
    for i in range(16): a=.6+i*.38; g=rng(i+30); q=K_[int(n*(.17+.05*g.random()))]; strang(t,[(q[0],q[1]),(q[0]+math.cos(a+3)*8,q[1]-4+g.normal(0,3)),(q[0]+math.cos(a+3)*15,q[1]+g.normal(0,7))],1.3,.7,'geist',i,.2,.1)
    strang(t,[tuple(p) for p in K_[::24]]+[tuple(K_[-1])],3.4,1,'bone',5,.2,.12); return fertig(t)
@tafel
def moonmoss():
    t=T(19); schein(t,78,84,62,'d4e4f4',.6); X,Y=t.x+.5,t.y+.5
    for cx,cy,rx,ry,s in((36,164,28,24,3),(118,168,28,22,5),(76,146,50,44,7)):
        dx,dy=(X-cx)/rx,(Y-cy)/ry; m=(np.abs(dx)**2.5+np.abs(dy)**2.5<1+(t.k-.5)*.5); t.ueber(m); fac=np.floor((dx*.7+dy*.5+(t.k-.5)*.9)*3)/3; t.tint(m,'stone',.44-.30*fac-.14*dy+(t.n-.5)*.22); t.tint(m&(np.abs(((dx*1.3-dy*.4+t.k)*3)%1-.5)<.03),'stone',.14)
    g=rng(9)
    for cx,cy,b,n in((74,104,46,170),(40,140,20,60),(116,146,20,60),(96,126,18,40)):
        for _ in range(n):
            a=g.random()*math.pi+math.pi; q=math.sqrt(g.random()); x,y=cx+math.cos(a)*b*q,cy+math.sin(a)*b*.42*q+g.random()*8; ball(t,x,y,4+g.random()*2.4,3.4+g.random()*1.6,'moss',.16,.62,.3,False)
    for _ in range(64):
        x=75+g.normal(0,28); y0=np.where(t.a[:,int(np.clip(x,0,149)),3]>250)[0]
        if len(y0)==0: continue
        y=y0.min()+g.random()*16; l=5+g.random()*7; strang(t,[(x,y+2),(x+g.normal(0,1.4),y-l*.5),(x+g.normal(0,1.6),y-l)],1.3,1,'minze',int(x),.1,.05); ball(t,x+g.normal(0,1.2),y-l,1.9,2.3,'geist',.62,.4,0,False)
    return fertig(t)
@tafel
def wild_herb():
    t=T(21); g=rng(5)
    for i in range(34):
        a=-1.57+(i-16.5)*.036+g.normal(0,.04); l=84+g.random()*60-abs(i-16.5)*1.4; blatt(t,75+(i-16.5)*.8,196,a,l,3.1+g.random(),'grass' if i%3 else 'leaf',.44+.3*g.random(),(i-16.5)*.018,0,1,.45,.10)
    for x0,x1,y1 in((70,52,40),(76,78,22),(82,104,44),(66,34,74),(86,122,82)):
        strang(t,[(x0,190),((x0+x1)/2,(190+y1)/2),(x1,y1)],2.4,1.4,'leaf',x1,.3)
        for i in range(6): blatt(t,x1,y1,i*1.047+.3,10,3.6,'lila',.74,0,0,2,.7)
        ball(t,x1,y1,2.6,2.6,'gold',.4,.6,.05,False)
        for s in(-1,1): blatt(t,x1+(x0-x1)*.22,y1+(190-y1)*.22,-1.57+s*1.0,12,3,'leaf',.6)
    for y in(168,171,174): 
        m=(np.abs(t.y-(y+1.4*np.cos((t.x-75)*.09)))<1.3)&(np.abs(t.x-75)<18)&(t.a[...,3]>250); t.tint(m,'holzr',.70-.012*(t.x-60)+.12*((t.x+t.y)%3==0))
    strang(t,[(88,171),(98,176),(100,186)],1.8,1.2,'holzr',3,.3,.15); strang(t,[(88,171),(96,168),(104,174)],1.8,1.2,'holzr',4,.3,.15); return fertig(t)
@tafel
def willow_bark():
    t=T(23); X,Y=t.x+.5,t.y+.5
    for x0,w,y0,y1,s,nei in((36,30,44,176,1,-.05),(110,30,38,170,2,.05),(74,40,26,188,3,.0)):
        cx=x0+nei*(Y-100); u=(X-cx)/(w/2); wob=3*np.sin(X*.5+s)+2.4*np.sin(X*.23+s*3); m=(np.abs(u)<1)&(Y>y0+wob+4*u*u)&(Y<y1+wob*.8+4*u*u); t.ueber(m); mas=fbm(W_,H_,3.2,s*11,sy=17); v=.26+.52*np.clip(-.55*u+.55*np.sqrt(np.clip(1-u*u,0,1)),0,1)+(mas-.5)*.85; t.tint(m,'bark',np.clip(v,.06,.94)); r=m&(mas<.36); t.tint(r,'bark',.12)
        e=(np.hypot(u,(Y-y0-wob-3)/5)<1); t.ueber(e); t.tint(e,'holzr',.78-.2*u); t.tint(np.hypot(u,(Y-y0-wob-3)/3.2)<.72,'bark',.12)
        for q in range(3): z=m&(np.abs(Y-(y0+38+q*42+5*np.sin(X*.2)+4*u*u))<1.1)&(np.sin(X*.7+q)>-.2); t.tint(z,'moss',.52)
    for y in(100,104,108): m=(np.abs(Y-(y+5*np.cos((X-75)*.022)))<1.9)&(X>20)&(X<127); t.ueber(m); t.tint(m,'gold',.62-.26*np.abs((X-75)/55)+.16*((X+Y*2)%5<2)-.12*((Y-y)>1))
    for a,l in((2.2,16),(1.0,18)): strang(t,[(74,106),(74+math.cos(a)*l*.6,106+l*.5),(74+math.cos(a)*l,106+math.sin(a)*l+6)],2.4,1.6,'gold',int(l),.2)
    for a in(3.6,5.8): 
        c=np.hypot((X-74-math.cos(a)*9)/8.5,(Y-104+4)/5.5); t.tint(np.abs(c-.84)<.18,'gold',.66)
    strang(t,[(120,8),(128,40),(130,80),(124,120)],2,1,'leaf',3,.3)
    for i in range(9): y=16+i*12; x=np.interp(y,[8,40,80,120],[120,128,130,124]); blatt(t,x,y,1.57+(.55 if i%2 else -.55),24,3,'leaf',.60,0,0,2,.7)
    return fertig(t)
@tafel
def cave_crystal():
    t=T(25); schein(t,76,96,72,'b090ff',.6); X,Y=t.x+.5,t.y+.5
    def kr(x,y,an,l,w,v):
        c,s=math.cos(an),math.sin(an); q=(X-x)*c+(Y-y)*s; j=-(X-x)*s+(Y-y)*c; sp=np.clip((l-q)/(w*1.5),0,1); m=(q>0)&(q<l)&(np.abs(j)<w*sp); t.ueber(m); fl=np.where(j<-w*.35*sp,.30,np.where(j<w*.30*sp,.10,-.16)); sg=1 if -s>0 or True else -1
        vv=v+fl+(.16*(q>l-w*1.5))*np.where(j<0,1,-.6)+(t.k-.5)*.20-.10*q/l*0; t.tint(m,'lila',vv); 
        for z in(-w*.35,w*.30): t.tint(m&(np.abs(j-z*sp)<.6),'lila',.96 if z<0 else .24)
        t.tint(m&(np.abs(j+w*.62*sp)<.7)&(q>l*.25)&(q<l*.6),'geist',.99)
        for f in(.36,.62): t.tint(m&(np.abs(q-l*f-j*.5)<.5)&(np.sin(j)>.1),'lila',.80)
    for a in((44,176,-2.25,62,9,.44),(110,176,-.86,64,9,.36),(54,180,-1.92,98,12,.50),(100,180,-1.20,92,12,.42),(76,184,-1.60,150,17,.54),(64,186,-1.75,60,8,.58),(92,188,-1.36,56,8,.50),(34,184,-2.5,34,6,.5),(122,186,-.7,34,6,.42)): kr(*a)
    for x,y,rx,ry in((40,190,24,11),(112,191,26,11),(76,194,34,12)): dx,dy=(X-x)/rx,(Y-y)/ry; m=np.abs(dx)**2.4+np.abs(dy)**2.4<1; t.ueber(m); t.tint(m,'stone',.40-.22*np.floor((dx+dy+t.k)*3)/3+(t.n-.5)*.2)
    g=rng(4)
    for i in range(12): funke(t,16+g.random()*118,20+g.random()*120,'ffffff' if i%2 else '8060c4',True)
    return fertig(t)
@tafel
def swamp_light():
    t=T(27); schein(t,76,70,72,'a4f4cc',.65); boden(t,188,8,'moss',52)
    for i,(x,hh,rx,ry,n) in enumerate(((36,64,15,8,-8),(118,72,16,8,9),(56,104,18,9,-5),(98,118,19,10,6),(76,150,24,12,-2),(84,46,11,6,5),(24,30,8,5,-3),(130,34,9,5,3))): pilz(t,x,188,hh,rx,ry*1.5,'minze','minze',n,5,i+2)
    g=rng(6)
    for i in range(28): funke(t,76+g.normal(0,38),80+g.normal(0,42),'2c8a68' if i%2 else 'ffffff',i%5==0)
    return fertig(t)
@tafel
def bloom_bud():
    t=T(29); schein(t,72,62,54,'f48cc8',.45); strang(t,[(92,205),(80,176),(92,146),(84,112),(74,92)],7,5,'bark',4,.6)
    for x,y,s in((86,186,-1),(84,170,1),(92,152,1),(88,136,-1),(86,122,1),(80,104,-1)): 
        for i in range(7): t.tint((np.abs(t.x-x-s*(3+i))<1)&(np.abs(t.y-y+i*.7)<=max(0,1.6-i*.24)),'bark',.70-.05*i)
    for x,y,a,l,w,k in((84,178,2.5,48,10,-.6),(90,158,.5,46,10,.6),(88,132,2.9,38,9,-.5),(84,116,.2,40,9,.6)): blatt(t,x,y,a,l,w,'leaf',.34,k,.18,6,.75)
    X,Y=t.x+.5,t.y+.5
    for i,(dx,l,w,v,k) in enumerate(((-20,78,15,.30,.35),(20,78,15,.24,-.35),(-11,86,17,.42,.22),(12,86,17,.34,-.22),(0,92,17,.52,.03),(-6,70,12,.62,.16),(8,66,11,.50,-.16))): blatt(t,74+dx*.35,98,-1.57+dx*.016,l,w,'mag',v,k,0,7,1.25,.14)
    for s in(-1,1): t.tint((np.abs(X-74-s*(4+(98-Y)*.05)-2*np.sin(Y*.12))<.7)&(Y>26)&(Y<92)&(t.a[...,3]>250),'mag',.18)
    for a in(-2.7,-2.2,-1.57,-.95,-.45): blatt(t,74,100,a,24,6,'leaf',.46,0,0,3,.7)
    return fertig(t)
def kaefer(horn):
    t=T(31+horn); r1,r2=('red','autumn') if horn else ('lila','cloth'); X,Y=t.x+.5,t.y+.5
    for s in(-1,1):
        for (x0,y0),(x1,y1),(x2,y2),(x3,y3) in(((75+s*22,86),(75+s*44,72),(75+s*56,54),(75+s*62,42)),((75+s*30,112),(75+s*52,112),(75+s*62,126),(75+s*70,138)),((75+s*26,142),(75+s*46,152),(75+s*52,172),(75+s*62,188))):
            strang(t,[(x0,y0),(x1,y1),(x2,y2)],7,4.4,r2,int(x1),.3); strang(t,[(x2,y2),(x3,y3)],4.4,1.6,r2,int(x3),.3); 
            for q in(.35,.6,.85): px,py=x1+(x2-x1)*q,y1+(y2-y1)*q; t.tint((np.abs(X-px-s*3)<1.4)&(np.abs(Y-py)<1),r2,.8)
        strang(t,[(75+s*7,48),(75+s*16,30),(75+s*30,20),(75+s*34,10)] if not horn else [(75+s*9,46),(75+s*24,34),(75+s*26,14),(75+s*15,3)],2.4 if not horn else 8,1 if not horn else 2,r2 if not horn else 'bone',9,.3)
    ball(t,75,50,15,12,r2,.20,.62,.2,False)
    for s in(-1,1): ball(t,75+s*9,45,3.4,3.4,'mag',.4,.6,.04)
    m=ball(t,75,70,28,17,r1,.16,.66,.26,False)
    for s in(-1,1): ball(t,75+s*14,66,4,3,'nacht',.10,.4,.1,False)
    e=np.hypot((X-75)/40,(Y-124)/52); m=(e<1)&(Y>76); t.ueber(m); dx,dy=(X-75)/40,(Y-124)/52; sx=np.abs(dx); v=.18+.66*np.clip(-.34*dx-.52*dy+.5*np.sqrt(np.clip(1-e*e,0,1))+.02,0,1)+(t.n-.5)*.16-.10*(np.abs(((sx*7+np.abs(dy)*1.2))%1-.5)<.10); t.tint(m,r1,v); t.tint(m&(np.abs(X-75)<1.1+.03*(Y-76)),'nacht',.12); t.tint(m&(np.abs(e-.94)<.045),r1,.62)
    if horn:
        for s in(-1,1):
            for y,l in((92,15),(112,18),(134,16),(152,12)): x=75+s*(39*math.sqrt(max(.05,1-((y-124)/52)**2))-3); strang(t,[(x,y),(x+s*l*.6,y-3),(x+s*l,y-10)],6,1.2,'bone',y,.3)
    # Bitterblüte auf dem Panzer
    for i in range(3): strang(t,[(75,128),(75+math.cos(i*2.1+.4)*18,128+math.sin(i*2.1+.4)*18),(75+math.cos(i*2.1+.9)*31,128+math.sin(i*2.1+.9)*30)],3,1.2,'leaf',i,.3)
    for k,(n,l,w,v) in enumerate(((7,22,7.5,.42),(6,15,6,.60),(5,9,4.4,.76))):
        for i in range(n): blatt(t,75,126,i*6.283/n+k*.5,l,w,'mag',v,0,0,3,.75,.14)
    ball(t,75,126,4.4,4.4,'gold',.36,.62,.06); return fertig(t)
@tafel
def blight_beetle(): return kaefer(False)
@tafel
def blight_beetle_horned(): return kaefer(True)
@tafel
def bloom_heart_1():
    t=T(41); schein(t,75,96,74,'e458b1',.55); g=rng(7)
    for i in range(14):
        s=-1 if i%2 else 1; q=(i//2)/6; x=75+s*(6+q*62); strang(t,[(75+s*(8+q*20),132+q*4),(75+s*(18+q*36),150+q*8+g.normal(0,4)),(x,184+g.normal(0,8)-q*4),(x+s*8,200-q*8)],13-q*5,2,'bark' if i%3 else 'cloth',i+3,.55)
    ball(t,75,96,48,52,'bark',.06,.3,.4,False)
    for i in range(30):
        a=g.random()*6.283; q=math.sqrt(g.random())*.9; x,y=75+math.cos(a)*44*q,96+math.sin(a)*48*q; b=a+1.57+g.normal(0,.6); l=22+g.random()*22; strang(t,[(x-math.cos(b)*l*.6,y-math.sin(b)*l*.6),(x+math.cos(a)*6,y+math.sin(a)*6),(x+math.cos(b)*l*.6,y+math.sin(b)*l*.6)],7+g.random()*5,3,'cloth' if g.random()<.35 else 'bark',i+30,.6)
    X,Y=t.x+.5,t.y+.5; q=np.hypot((X-75)/19,(Y-96)/27)+.10*np.sin(np.arctan2(Y-96,X-75)*5); m=q<1; t.tint(m,'mag',.10+.9*np.clip(1-q,0,1)); t.dunkel((np.abs(q-1.04)<.07),(.35,.25,.35)); t.tint(q<.34,'mag',.98)
    for i in range(5): strang(t,[(60+i*7,70-abs(i-2)*3),(66+i*4+3*math.sin(i*2),96),(60+i*8,124+abs(i-2)*-3)],3.4,2.2,'bark',i+70,.6)
    for x,y in((38,70),(112,78),(100,50),(50,132),(108,122),(66,46)): 
        for i in range(5): blatt(t,x,y,i*1.2566+.4,10,4,'mag',.62,0,0,2,.75)
        ball(t,x,y,2.4,2.4,'gold',.4,.6,.05,False)
    return fertig(t)
@tafel
def digitalis_thornwhip():
    """Nur als Silhouette im Buch, bis es die Form gibt."""
    t=T(71); P=[(40,196),(50,164),(62,134)]; strang(t,P,11,8,'bark',2,.5); Q=[(62,134),(80,96),(118,84),(124,118),(92,136),(66,112),(74,66),(112,44),(122,20),(98,14)]; strang(t,Q,7,1.6,'cloth',3,.4); V=verlauf(Q,140)
    for i in range(8,136,9): d=V[i+1]-V[i-1]; a=math.atan2(d[1],d[0])+(1.57 if (i//9)%2 else -1.57); blatt(t,V[i][0],V[i][1],a,10-i*.04,3,'mag',.6,0,0,1,.45)
    ball(t,39,198,8,7,'gold',.3,.6,.1,False); return fertig(t)
@tafel
def digitalis_rootmaul():
    """Nur als Silhouette im Buch, bis es die Form gibt."""
    t=T(72); strang(t,[(74,202),(70,150),(78,100),(75,70)],12,10,'bark',2,.5); ball(t,75,56,50,30,'bark',.12,.5,.5,False)
    for i,(a,b) in enumerate((((30,50),(10,30)),((34,70),(12,84)),((118,48),(140,28)),((116,70),(138,88)),((60,30),(52,8)),((92,30),(100,8)))): strang(t,[a,((a[0]+b[0])/2,(a[1]+b[1])/2-4),b],13,3,'bark',i+5,.5)
    for i in range(4): strang(t,[(40+i*18,36),(48+i*16,56),(42+i*20,78)],5,4,'cloth',i+20,.5)
    return fertig(t)
def formicons():
    """16x16-Zeichen der beiden Formen für die Übersicht."""
    for n,Zl in dict(thornwhip=['..........###...','.........#...#..','........#..#..#.','.......##.###.#.','.......#...#..#.','.......#.....#..','.......##..##...','......#.###.....','.....#.#........','....##..........','....#...........','...##...........','..###...........','..##............','.###............','.##.............'],rootmaul=['..#.....#.....#.','..##...##....##.','.##############.','################','.###############','################','.##############.','..##.######.##..','.#....####....#.','......###.......','......###.......','......###.......','.......###......','.......###......','......####......','......###.......']).items():
        a=np.zeros((16,16,4),np.uint8)
        for y,z in enumerate(Zl):
            for x,c in enumerate(z): c=='#' and a.__setitem__((y,x),(*ramp('bark',.7-.03*y)[:3],255))
        spar(a,'form_'+n)
# --- Tränke: Glas als Drehkörper, Füllung mit Schlieren, jeder mit eigener Form wie sein Icon -------------------------
R['glas']=h('1a2238 2c3a58 4a6080 7a96ae a8c0cc cadce0 e6f2f0 ffffff')
def glas(t,prof,r,fuell,cx=75,klar=.5,seed=1,form=None):
    """prof: (y, halbe Breite). r: Farbe der Füllung, fuell: y des Spiegels. form: eigene Maske statt Profil."""
    X,Y=t.x+.5,t.y+.5
    if form is None: ys,ws=zip(*prof); fy=np.linspace(ys[0],ys[-1],200); fw=gf(np.interp(fy,ys,ws),3.0,mode='nearest'); hw=np.interp(Y,fy,fw,left=0,right=0); m=(np.abs(X-cx)<hw)&(Y>=ys[0])&(Y<=ys[-1]); u=(X-cx)/np.maximum(hw,1)
    else: m=form; d=edt(m); zx=np.zeros(H_); hw=np.maximum(m.sum(1)/2.,1)[:,None]*np.ones((1,W_)); mit=np.where(m.any(1),(m*X).sum(1)/np.maximum(m.sum(1),1),cx)[:,None]; u=np.clip((X-mit)/hw,-1,1)
    t.ueber(m); d=edt(m); innen=d>3.2; t.tint(m,'glas',.34+.26*np.clip(-u*.8+.4,0,1)-.20*(d<1.2)); fl=innen&(Y>fuell+1.2*np.sin(X*.22)); sch=fbm(W_,H_,16,seed,sy=9); wir=np.sin(X*.09+Y*.13+sch*9)
    v=.26+.40*np.sqrt(np.clip(1-u*u,0,1))-.16*u+.13*wir+.14*np.clip((Y-fuell)/70,0,1)*0-.12*np.clip((Y-fuell-60)/60,0,1); t.tint(fl,r,v); t.tint(innen&~fl,'glas',.50+.20*np.clip(-u,0,1)); sp=innen&(np.abs(Y-fuell-1.2*np.sin(X*.22)-1)<1.3); t.tint(sp,r,.96)
    g=rng(seed+4); idx=np.argwhere(fl&(d>7))
    for _ in range(16 if len(idx) else 0): y,x=idx[g.integers(len(idx))]; q=.8+g.random()*1.6; b=np.hypot(X-x,Y-y); t.tint(fl&(np.abs(b-q)<.6),r,.92)
    t.tint(m&(np.abs(u+.62)<.07)&(d>3.4),'glas',.99); t.tint(m&(np.abs(u+.44)<.03)&(d>3.4)&(np.sin(Y*.13)>-.2),'glas',.90); t.tint(m&(np.abs(u-.80)<.04)&(d>2),'glas',.78); return m,fl
def hals(t,y0,y1,w,cx=75,kork='holzr',band_=True):
    X,Y=t.x+.5,t.y+.5; k=(np.abs(X-cx)<w-1.5-(Y-(y0-15))*.05)&(Y>y0-15)&(Y<y0+3); t.ueber(k); t.tint(k,kork,.66-.30*((X-cx)/w)+(t.f-.5)*.55); t.tint(k&(Y<y0-12),kork,.88)
    m=(np.abs(X-cx)<w+(3.5 if False else 0))&(Y>=y0)&(Y<=y1); t.ueber(m); u=(X-cx)/w; t.tint(m,'glas',.42+.34*np.clip(-u,0,1)-.14*(np.abs(u)>.84)); t.tint(m&(np.abs(u+.5)<.10),'glas',.99); l=(np.abs(X-cx)<w+3)&(np.abs(Y-y0-1.5)<2.6); t.ueber(l); t.tint(l,'glas',.70-.24*u)
    if band_: b=(np.abs(X-cx)<w+1.5)&(np.abs(Y-y1+3)<3.2); t.ueber(b); t.tint(b,'gold',.66-.30*u+.14*((X.astype(int)%4)==0)-.2*(np.abs(Y-y1+3)>2.2))
def anhaenger(t,x,y,r='bone',zeichen=None):
    strang(t,[(75,y-16),(x-4,y-14),(x,y-8)],1.2,1,'holzr',2,.2); X,Y=t.x+.5,t.y+.5; a=.18; p,q=(X-x)*math.cos(a)+(Y-y)*math.sin(a),-(X-x)*math.sin(a)+(Y-y)*math.cos(a); m=(np.abs(p)<8)&(q>-8+np.clip(np.abs(p)-4,0,4))&(q<13); t.ueber(m); t.tint(m,'perg',.88-.02*p+(t.k-.5)*.2); t.tint(np.hypot(p,q+4.5)<1.3,'bark',.1)
    if zeichen: 
        for j,z in enumerate(zeichen):
            for i,c in enumerate(z): 
                if c=='#': t.a[int(y-1+j),int(x-3+i+j*.18)]=(*hx('6e1830'),255)
def dampf(t,x,y,n=3,c=(150,140,176,120)):
    for s in range(n):
        for i in range(58): yy=int(y-i); xx=x+(s-(n-1)/2)*13+6*math.sin(i*.11+s*2.1); w=3.1*math.sin(math.pi*(i+4)/64); m=(np.abs(t.x+.5-xx)<w)&(t.y==yy)&(t.a[...,3]<250); t.a[m]=c
def stern(t,x,y,r_,rr='gold',v=.9,n=4):
    D=np.hypot(t.x+.5-x,t.y+.5-y); a=np.arctan2(t.y+.5-y,t.x+.5-x); q=np.abs((a+math.pi/n)%(2*math.pi/n)-math.pi/n); m=D*(np.cos(q)+np.sin(q)*2.6)<r_; t.tint(m,rr,v-.2*D/r_)
def sichel(t,x,y,r_,rr='gold',v=.86): m=(np.hypot(t.x+.5-x,t.y+.5-y)<r_)&(np.hypot(t.x+.5-x-r_*.5,t.y+.5-y+r_*.12)>r_*.82); t.ueber(m,(.7,.6,.7)); t.tint(m,rr,v-.3*(t.x-x)/r_*.5)
@tafel
def potion_growth():
    t=T(51); schein(t,75,136,68,'a4ea8c',.4); hals(t,58,86,10); glas(t,[(84,10),(100,16),(140,44),(172,56),(186,54),(192,44)],'green',112,seed=3); strang(t,[(76,44),(74,28),(78,14)],2.6,1.6,'leaf',2,.3)
    for x,y,a,l,w,k in((75,36,3.7,24,8,.3),(76,34,-.5,26,8,-.3),(77,22,3.9,18,6,.2),(78,18,-.9,20,6,-.2)): blatt(t,x,y,a,l,w,'leaf',.58,k)
    anhaenger(t,118,104,zeichen=['..#..','.###.','#.#.#','..#..','..#..']); return fertig(t)
@tafel
def potion_moon_harvest():
    t=T(52); schein(t,75,120,70,'ffdc80',.5); X,Y=t.x+.5,t.y+.5; glas(t,[(48,12),(58,28),(76,30),(96,20),(112,7),(128,20),(148,34),(170,34),(184,20)],'flame',134,seed=5)
    k=(np.abs(X-75)<np.interp(Y,[58,76,96,110],[23,25,15,2]))&(Y>78)&(Y<110); t.tint(k,'flame',.55+.3*np.clip(-(X-75)/20,-.5,1)+(t.f-.5)*.3); t.tint((np.abs(X-75)<1.1)&(Y>108)&(Y<152),'flame',.92)
    for y in(46,186): m=(np.abs(X-75)<40)&(np.abs(Y-y)<5); t.ueber(m); t.tint(m,'gold',.62-.30*(X-75)/44-.05*(Y-y)); t.tint(m&(np.abs(Y-y)<1)&((X.astype(int)%6)<3),'gold',.26)
    for x in(41,109): strang(t,[(x,50),(x+(2 if x<75 else -2),116),(x,182)],5,5,'gold',x,.15); ball(t,x+(2 if x<75 else -2),116,4.6,5,'mag',.3,.6,.05)
    sichel(t,75,26,14); return fertig(t)
@tafel
def potion_will_o_wisp(r='geist',c='cfe0ff',s_=53):
    t=T(s_); schein(t,75,122,74,c,.9); X,Y=t.x+.5,t.y+.5; m=(np.abs(X-75)<34)&(np.abs(Y-122)<52)&(np.abs(X-75)+np.abs(Y-122)<78); t.ueber(m); t.tint(m,'nachtbl',.18+.06*np.sin(Y*.2)); q=np.hypot((X-75)/22,(Y-126)/36)+.06*np.sin(np.arctan2(Y-126,X-75)*4+1); 
    for g_,v in((1.0,.30),(.82,.50),(.62,.72),(.42,.90),(.24,.99)): t.tint(m&(q<g_),r,v)
    fl=[(75,150),(60,128),(66,106),(76,84)]; t.tint(m&(np.hypot((X-75-5*np.sin(Y*.1))/7,(Y-96)/16)<1),r,.92)
    t.tint(m&(np.abs(X-52)<1.6)&(np.abs(Y-120)<32),'glas',.9)
    for x in(41,109): strang(t,[(x,82),(x,162)],7,7,'gold',x,.2)
    for x in(63,87): t.tint((np.abs(X-x)<1.2)&(np.abs(Y-122)<50),'gold',.38)
    for y,w in((72,40),(172,44),(180,38)): m=(np.abs(X-75)<w)&(np.abs(Y-y)<5); t.ueber(m); t.tint(m,'gold',.66-.32*(X-75)/w-.05*(Y-y))
    m=(np.abs(X-75)<np.interp(Y,[48,68],[10,34]))&(Y>48)&(Y<68); t.ueber(m); t.tint(m,'gold',.56-.3*(X-75)/34+.12*(np.abs((X-75)/np.interp(Y,[48,68],[10,34])*3%1-.5)<.1)); q=np.abs(np.hypot(X-75,Y-34)-11)<2.2; t.ueber(q); t.tint(q,'gold',.7-.02*(X-75)-.02*(Y-34)); g=rng(4)
    for i in range(12): funke(t,75+g.normal(0,48),110+g.normal(0,46),'ffffff' if i%2 else 'a4a2e0',True)
    return fertig(t)
@tafel
def potion_will_o_wisp_bright(): return potion_will_o_wisp('minze','a4f4cc',63)
@tafel
def potion_endless_night():
    t=T(54); schein(t,75,126,68,'8a86d8',.4); hals(t,52,76,9); X,Y=t.x+.5,t.y+.5; f=(np.abs(X-75)/54+np.abs(Y-132)/60<1)&(Y>72); f|=(np.abs(X-75)<9)&(Y>70)&(Y<90); m,fl=glas(t,None,'nachtbl',98,form=f,seed=7,klar=.3); g=rng(9)
    for x,y,s in((60,120,5),(92,136,6),(76,158,4),(98,116,3.4),(58,144,3.4),(76,110,3)): stern(t,x,y,s,'gold',.98)
    for _ in range(34): x,y=int(75+g.normal(0,20)),int(136+g.normal(0,18)); fl[y,x] and t.a.__setitem__((y,x),(*hx('d0dcff'),255))
    sichel(t,76,134,11,'gold',.96); t.tint(fl&(np.abs(np.abs(X-75)/54+np.abs(Y-132)/60-.62)<.02),'nachtbl',.62); anhaenger(t,116,96,zeichen=['.###.','##...','##...','##...','.###.']); return fertig(t)
@tafel
def potion_liquid_moonlight():
    t=T(55); schein(t,75,112,72,'ffffff',.9); X,Y=t.x+.5,t.y+.5; glas(t,[(50,13),(60,15),(150,16),(176,15),(188,8)],'geist',74,seed=8); m=(np.abs(X-75)<6)&(Y>84)&(Y<176); t.tint(m,'geist',.99); sichel(t,75,122,8,'geist',.62)
    hals(t,38,52,12,band_=True); ball(t,75,20,8,9,'geist',.4,.6,.06)
    for y in(92,150): b=(np.abs(X-75)<18.5)&(np.abs(Y-y)<3); t.ueber(b); t.tint(b,'gold',.66-.3*(X-75)/18+.14*((X.astype(int)+y)%4==0))
    strang(t,[(57,92),(48,112),(50,134),(57,150)],3,3,'gold',2,.15); strang(t,[(93,92),(102,112),(100,134),(93,150)],3,3,'gold',3,.15); g=rng(6)
    for i in range(20): funke(t,75+g.normal(0,42),104+g.normal(0,46),'ffffff' if i%2 else '7c78c4',i%2==0)
    return fertig(t)
def herzglas(stark):
    t=T(56+stark); schein(t,75,128,68,'f48c84',.45); hals(t,48,76,10); X,Y=t.x+.5,t.y+.5; x,y=(X-75)/50,-(Y-126)/50; f=(x*x+(y*1.05-.62*np.sqrt(np.abs(x)))**2<1.0)&(Y>70); f|=(np.abs(X-75)<11)&(Y>70)&(Y<100); m,fl=glas(t,None,'red',104,form=f,seed=9)
    x,y=(X-75)/17,-(Y-134)/17; k=(x*x+(y*1.05-.62*np.sqrt(np.abs(x)))**2<1); t.tint(k&fl,'red' if not stark else 'gold',.90 if not stark else .92); 
    if stark:
        for x,y,a,l,w,k in((70,70,3.5,30,9,.3),(80,70,-.35,30,9,-.3),(66,76,2.8,26,8,.2),(84,76,.35,26,8,-.2)): blatt(t,x,y,a,l,w,'leaf',.52,k)
        for x,y in((62,64),(88,64),(75,58)): ball(t,x,y,3.6,3.6,'mag',.3,.6,.05)
    else: anhaenger(t,112,92,zeichen=['.#.#.','#####','#####','.###.','..#..'])
    return fertig(t)
@tafel
def potion_mending(): return herzglas(0)
@tafel
def potion_mending_strong(): return herzglas(1)
@tafel
def potion_ember_bomb():
    t=T(58); schein(t,75,130,72,'ffa850',.8); hals(t,54,78,11); X,Y=t.x+.5,t.y+.5; m,fl=glas(t,[(76,11),(88,22),(104,44),(130,54),(158,44),(176,22),(184,14)],'flame',100,seed=10); ri=np.abs(fbm(W_,H_,17,77)-.5)<.022; t.tint(fl&ri,'flame',.10); n=fl&(np.abs(fbm(W_,H_,17,77)-.5)<.045)&~ri; t.tint(n,'flame',.92)
    for q in(-.62,0,.62): b=m&(np.abs((X-75)/np.sqrt(np.clip(1-((Y-130)/54)**2,.02,1))/54-q)<.045); t.tint(b,'iron',.34-.2*q)
    b=m&(np.abs(Y-130)<4); t.tint(b,'iron',.44-.3*(X-75)/54); t.tint(b&((X.astype(int)%13)<3)&(np.abs(Y-130)<2),'iron',.86); strang(t,[(75,40),(80,26),(92,20),(98,10)],2.6,2,'holzr',3,.4); stern(t,99,8,8,'flame',.98); g=rng(3)
    for i in range(12): funke(t,96+g.normal(0,14),18+abs(g.normal(0,14)),'e4742c' if i%2 else 'b84428',i%3==0)
    return fertig(t)
@tafel
def potion_thorn_mist():
    t=T(59); hals(t,52,78,11); m,fl=glas(t,[(76,11),(90,24),(106,44),(132,54),(158,46),(178,26),(186,16)],'moss',104,seed=11); R_=[(24,176),(40,150),(66,142),(96,150),(122,132),(128,104),(110,88)]; strang(t,R_,5,4,'bark',5,.6); strang(t,[(126,174),(108,164),(84,170),(56,166),(34,130),(38,104)],4.6,3.4,'bark',6,.6); 
    for P in(R_,[(126,174),(108,164),(84,170),(56,166),(34,130),(38,104)]):
        Q=verlauf(P,80)
        for i in range(6,78,9): d=Q[i+1]-Q[i-1]; a=math.atan2(d[1],d[0])+(1.57 if (i//9)%2 else -1.57); blatt(t,Q[i][0],Q[i][1],a,10,2.6,'red',.62,0,0,1,.45)
    for x,y in((112,88),(38,102)): 
        for i in range(6): blatt(t,x,y,i*1.047,9,3.4,'mag',.6,0,0,2,.75)
        ball(t,x,y,2.4,2.4,'gold',.4,.6,.05,False)
    dampf(t,75,34,2,(110,130,90,120)); return fertig(t)
@tafel
def potion_cleansing_mist():
    t=T(60); schein(t,75,130,70,'d8e8ff',.6); hals(t,74,94,14); glas(t,[(92,14),(104,30),(120,54),(144,62),(166,58),(180,40)],'geist',122,seed=12); dampf(t,75,56,4,(130,126,190,130)); X,Y=t.x+.5,t.y+.5
    for i in range(3): D=np.abs(np.hypot((X-75)/(16+i*13),(Y-150)/(7+i*5))-1)<(.10-.02*i); t.tint(D&(Y>126),'geist',.97)
    anhaenger(t,122,118,zeichen=['..#..','..#..','.#.#.','#...#','.###.']); return fertig(t)
@tafel
def potion_dusk():
    t=T(61); schein(t,75,120,62,'a488e0',.4); hals(t,44,64,11); X,Y=t.x+.5,t.y+.5; m,fl=glas(t,[(62,11),(72,20),(84,27),(120,27),(168,27),(186,24),(192,18)],'nachtbl',86,seed=13); v=np.clip((Y-90)/100,0,1); w=5*np.sin(X*.16+1)+3*np.sin(X*.31); t.tint(fl&(Y>158+w)&~((np.abs((X-75)/27+.62)<.07)),'lila',.44+.02*(X-60)*-.3); t.tint(fl&(Y>172+w*.8),'mag',.50-.006*(X-60)); t.tint(fl&(Y>184+w*.5),'red',.62)
    e=(np.abs(X-75)<19)&(np.abs(Y-132)<22)&(np.abs(X-75)+np.abs(Y-132)<36); t.ueber(e); t.tint(e,'nachtbl',.14); t.tint(e&(edt(e)<1.6),'gold',.66); sichel(t,74,132,12,'gold',.94); stern(t,83,126,4,'gold',.99); dampf(t,75,26,2,(110,90,150,110)); return fertig(t)
@tafel
def moon_water():
    t=T(62); schein(t,75,128,70,'cfe0ff',.7); hals(t,50,76,11); X,Y=t.x+.5,t.y+.5; m,fl=glas(t,[(74,11),(88,24),(104,46),(130,56),(158,48),(178,28),(186,18)],'nachtbl',104,seed=14); D=np.hypot(X-72,Y-136); t.tint(fl&(D<17),'geist',.92); t.tint(fl&(D<17)&(fbm(W_,H_,7,8)>.60),'geist',.70)
    for i in range(5): t.tint(fl&(np.abs(Y-158-i*4)<.9)&(np.abs(X-72+3*math.sin(i*2))<16-i*2.4),'geist',.80)
    for i in range(3): t.tint(fl&(np.abs(D-24-i*8)<.7)&(np.sin(np.arctan2(Y-136,X-72)*5+i*2)>-.1),'nachtbl',.74)
    anhaenger(t,116,102,zeichen=['.###.','#...#','#...#','#...#','.###.']); return fertig(t)
if __name__=='__main__':
    formicons()
    for n in sys.argv[1:] or TAFEL: Image.fromarray(TAFEL[n](),'RGBA').save(P_/(n+'.png')); print(n,end=' ',flush=True)
