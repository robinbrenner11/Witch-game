"""Kleinigkeiten für die Oberwelt, die einen Ort bewohnt wirken lassen: Brennholz, Körbe, Töpfe, Werkzeug, Kräutergestell …
Aufruf: python docs/art/baumstil/kleinkram.py   schreibt assets/environment/props/<name>.png und scenes/world/decor/<name>.tscn"""
from stil import *
from scipy import ndimage as nd
R['stroh']=h('1a1014 3a2420 5e3c26 84582e a87a3a c89c50 e2c07a f6e2ac'); R['ton']=h('1a0e14 3a1c1c 5a2c24 7c4030 9c5a3e ba7852 d49c72 ecc49c'); R['fels']=h('100d18 1b1826 2a2636 3c374a 524c62 6c667c 8e8898 b4aeb4'); R['mond']=h('101828 1c2c44 2e4a6a 4a7494 78a4bc a8d0dc d8f0f0 ffffff')
def brett(im,x,y,w,hh,v=.55,seed=0,r='wood',hoch=False):
    n=fbm(w+6,hh+6,7 if not hoch else 1.8,seed+x*3+y,sy=1.8 if not hoch else 8)
    for j in range(hh):
        for i in range(w): im.p(x+i,y+j,ramp(r,v+(n[j,i]-.5)*.55+(.18 if (j==0 or i==0) else 0)-(.24 if (j==hh-1 or i==w-1) else 0)))
def rund(im,cx,cy,rx,ry,r,seed=0,v0=.14,k=.66,rau=.4,m=lambda x,y:True):
    n=fbm(im.w,im.h,4,seed)
    for y in range(int(cy-ry)-1,int(cy+ry)+2):
        for x in range(int(cx-rx)-1,int(cx+rx)+2):
            nx,ny=(x+.5-cx)/rx,(y+.5-cy)/ry; e=nx*nx+ny*ny
            if e<=1 and m(x,y) and 0<=y<im.h and 0<=x<im.w: im.p(x,y,ramp(r,v0+k*max(0,-.45*nx-.6*ny+.5*math.sqrt(1-e))+(n[y,x]-.5)*rau))
def scheit(im,cx,cy,r,seed):
    """Stirnseite eines Holzscheits mit Jahresringen."""
    for y in range(-r,r+1):
        for x in range(-r,r+1):
            d=math.hypot(x+.3,y+.3)
            if d<=r+.2: im.p(cx+x,cy+y,ramp('bark',.42-.04*(x+y)) if d>r-1 else ramp('wood',(.80 if int(d*1.1+seed)%2 else .66)-.05*(x+y)/r*1.5-.06*(seed%3)))
def blatt(im,x,y,r,v,g): [im.p(x+dx,y+dy,ramp(r,adj(v,m))) for dx,dy,m in LEAVES[g.integers(4)]]
def tupf(im,x,y,r,v=.9): [im.p(x+dx,y+dy,ramp(r,v*q)) for dx,dy,q in((0,0,1),(1,0,.72),(-1,0,.82),(0,-1,.92),(0,1,.55))]
def buendel(im,x,y,l,r,g,bl=None):
    """Kopfüber hängendes Kräuterbündel."""
    for t in range(3): im.p(x,y+t,ramp('stroh',.6)); 
    im.p(x-1,y+3,ramp('red',.6)); im.p(x,y+3,ramp('red',.72)); im.p(x+1,y+3,ramp('red',.5))
    for t in range(4,l):
        b=1+(t-4)*.42; b=min(b,3.4)
        for i in np.arange(-b,b+.1,1):
            if g.random()<.86: im.p(x+i+g.normal(0,.3),y+t,ramp(r,.60-.10*i/b*1.6-.018*t+g.normal(0,.09)))
    if bl:
        for _ in range(4): im.p(x+g.integers(-3,4),y+l-1-g.integers(0,5),ramp(bl,.85)); im.p(x+g.integers(-2,3),y+l-g.integers(1,5),ramp(bl,.62))
def holzstapel():
    im=Img(44,32); g=rng(3); r=4
    for reihe,(y,n) in enumerate(((27,5),(20,4),(13,3))):
        x0=22-(n-1)*4.1
        for i in range(n): x=int(x0+i*8.2); [im.p(x+a,y-r-1+b,ramp('bark',.30+.1*(a%3==0))) for a in range(-3,4) for b in(0,1)]; scheit(im,x,y+(g.integers(2)-1 if reihe else 0),r,g.integers(9))
    for x in(2,40): brett(im,x,8,3,24,.55,x,hoch=True)
    for _ in range(9): blatt(im,8+g.random()*28,8+g.random()*3,'moss',.5+.2*g.random(),g)
    return im
def korb():
    im=Img(22,20); g=rng(5)
    for t in np.linspace(math.pi,2*math.pi,60): im.p(11+math.cos(t)*8,9+math.sin(t)*7,ramp('stroh',.62-.14*math.cos(t))); im.p(11+math.cos(t)*7.2,9+math.sin(t)*6.2,ramp('stroh',.34))
    for _ in range(22): blatt(im,5+g.random()*12,5+g.random()*4,'leaf' if g.random()<.7 else 'grass',.45+.4*g.random(),g)
    for x,y,c in((6,5,'mag'),(11,3,'lila'),(15,6,'red'),(9,7,'gold')): tupf(im,x,y,c)
    for y in range(9,20):
        b=8.8-(y-9)*.22
        for x in range(int(11-b),int(11+b)+1): im.p(x,y,ramp('stroh',(.74 if ((x//2+y//2)%2) else .50)-.022*(x-3)-.018*(y-9)+(.14 if y==9 else 0)-(.24 if y>17 else 0)))
    return im
def toepfe():
    im=Img(34,26); g=rng(7)
    def topf(cx,yb,w,hh,pfl):
        if pfl=='keim':
            for a in(-1,1):
                for t in range(6): im.p(cx+a*t*.7,yb-hh-t*.9,ramp('leaf',.5+.05*t)); im.p(cx+a*(t*.7+1),yb-hh-t*.9,ramp('leaf',.72))
        if pfl=='farn':
            for _ in range(16): blatt(im,cx+g.normal(0,3.4),yb-hh-1-g.random()*7,'leaf',.4+.45*g.random(),g)
            tupf(im,cx-2,yb-hh-5,'lila'); tupf(im,cx+3,yb-hh-3,'lila',.75)
        for j in range(hh):
            b=w/2-(j-3)*.16 if j>=3 else w/2+1
            for x in range(int(cx-b),int(cx+b)+1): im.p(x,yb-hh+j,ramp('ton',.68-.34*(x-cx+b)/(2*b)+(.16 if j==0 else 0)-(.26 if j==3 else 0)-(.2 if j>hh-2 else 0)+g.normal(0,.03)))
        for x in range(int(cx-w/2+1),int(cx+w/2)): im.p(x,yb-hh,ramp('earth',.35)) if pfl else None
    topf(9,20,11,11,'farn'); topf(25,19,10,10,None); topf(18,25,9,9,'keim')
    for i in range(3): im.p(23+i,11,ramp('ton',.2)); 
    return im
def werkzeug():
    im=Img(34,42); g=rng(9); brett(im,5,20,3,22,.5,1,hoch=True); brett(im,26,20,3,22,.5,2,hoch=True); brett(im,3,22,28,3,.62,3)
    for x,s in((11,.05),(20,-.06)):
        for t in range(34): im.p(x+s*t,3+t,ramp('wood',.78)); im.p(x+1+s*t,3+t,ramp('wood',.48))
    for i in range(-4,5): im.p(11+i,3,ramp('iron',.8)); im.p(11+i,4,ramp('iron',.5))                    # Harke
    for i in(-4,-2,0,2,4): im.p(11+i,1,ramp('iron',.72)); im.p(11+i,2,ramp('iron',.6))
    for j in range(9):                                                                               # Spaten
        b=3.4 if j<6 else 3.4-(j-5)*.9
        for i in np.arange(-b,b+.1,1): im.p(18+i,31+j,ramp('iron',.66-.09*i-.03*j))
    for y in range(31,41):                                                                             # Gießkanne
        for x in range(24,33): e=(x-28)/4.5; im.p(x,y,ramp('iron',.70-.30*e*1.2+(.16 if y==31 else 0)-(.2 if y>39 else 0))) if abs(e)<=1 else None
    for t in range(6): im.p(24-t*.9,37-t,ramp('iron',.62)); im.p(24-t*.9,38-t,ramp('iron',.36))
    for t in np.linspace(math.pi,2*math.pi,20): im.p(28+math.cos(t)*3.6,31+math.sin(t)*4,ramp('iron',.7))
    return im
def kraeutergestell():
    im=Img(50,46); g=rng(11)
    for x in(4,42): brett(im,x,8,4,38,.54,x,hoch=True); [im.p(x-1+i,45,ramp('wood',.2)) for i in range(6)]
    brett(im,0,6,50,4,.66,4); brett(im,8,22,34,2,.46,5)
    for x,l,r,bl in((11,14,'leaf','lila'),(18,16,'warm',None),(25,14,'grass','mag'),(32,17,'fir',None),(38,13,'leaf','bone')): buendel(im,x,9,l,r,g,bl)
    for x,l,r,bl in((15,13,'fir','gold'),(23,14,'leaf',None),(30,12,'warm','red'),(36,14,'grass',None)): buendel(im,x,23,l,r,g,bl)
    for t in range(12): im.p(2+t*.5,5-(t%3==0),ramp('leaf',.6)); im.p(42+t*.6,5-(t%4==0),ramp('leaf',.45))
    return im
def kiste():
    im=Img(28,26); gl=Img(28,26); g=rng(13)
    for x,c,y in((7,'mag',5),(13,'green',3),(20,'lila',6)):                                                # Fläschchen
        for j in range(3): im.p(x,y+j,ramp('bone',.7)); im.p(x+1,y+j,ramp('bone',.45))
        im.p(x,y-1,ramp('wood',.8)); im.p(x+1,y-1,ramp('wood',.55))
        for yy_ in range(9):
            for xx_ in range(-2,4):
                e=((xx_-.5)/3)**2+((yy_-4)/4.6)**2
                if e<=1: q=ramp(c,.92-.10*xx_-.05*yy_) if yy_>2 else ramp('iron',.8); im.p(x+xx_,y+3+yy_,q); (yy_>2 and gl.p(x+xx_,y+3+yy_,(*q[:3],255)))
    for k,y in enumerate((13,17,21)): brett(im,2,y,24,4,.60-.06*k,k+3)
    for x in(1,24): brett(im,x,11,3,15,.5,x,hoch=True)
    gl.a[13:]=0; return im,gl
def bank():
    im=Img(46,18); g=rng(15); n=fbm(60,20,8,15,sy=2)
    for x in(8,34): brett(im,x,9,5,9,.36,x,hoch=True)
    for y in range(3,12):
        for x in range(1,45): e=(y-3)/8.; im.p(x,y,ramp('wood' if y<7 else 'bark',(.80 if y<7 else .62)-.10*(y-3)*(y>=7)-.004*x+.5*(n[y,x]-.5)))
    for x in(1,44): 
        for y in range(4,11): im.p(x,y,ramp('wood',.40 if x>9 else .72))
    for _ in range(7): blatt(im,4+g.random()*9,9+g.random()*2,'moss',.5+.2*g.random(),g)
    return im
def hackklotz():
    im=Img(30,34); g=rng(17); n=fbm(30,34,2,17,sy=9)
    for y in range(20,33):
        b=10+(y>29)*1.6
        for x in range(int(14-b),int(14+b)+1): im.p(x,y,ramp('bark',.62-.022*(x-4)+.5*(n[y,x]-.5)-(.2 if y>31 else 0)))
    for y in range(-4,5):
        for x in range(-10,11):
            d=math.hypot(x/10.4,y/4.4)
            if d<=1: im.p(14+x,20+y,ramp('wood',(.86 if int(d*5)%2 else .70)-.012*x) if d<.86 else ramp('bark',.5))
    for t in range(18): im.p(15+t*.62,18-t*.92,ramp('wood',.86)); im.p(16+t*.62,18-t*.92,ramp('wood',.52))                         # Axt
    for (x,y,v) in [(12,15,.85),(13,15,.8),(14,15,.7),(11,16,.95),(12,16,.8),(13,16,.7),(14,16,.6),(15,16,.5),(11,17,.95),(12,17,.75),(13,17,.6),(14,17,.5),(15,17,.4),(12,18,.9),(13,18,.6),(14,18,.45)]: im.p(x,y,ramp('iron',v))
    for x,y in((2,31),(26,30),(24,32),(5,33)): im.p(x,y,ramp('wood',.8)); im.p(x+1,y,ramp('wood',.6)); im.p(x+2,y,ramp('wood',.4))
    return im
def schubkarre():
    im=Img(48,30); g=rng(19)
    for _ in range(46): blatt(im,12+g.random()*22,5+abs(g.normal(0,3)),['autumn','warm','leaf'][g.integers(3)],.40+.4*g.random(),g)
    for y in range(11,21):
        a=8+(y-11)*.7; b=38-(y-11)*.35
        for x in range(int(a),int(b)+1): im.p(x,y,ramp('wood',.68-.03*(y-11)-.006*x+(.2 if y==11 else 0)-(.26 if y in(15,20) else 0)+g.normal(0,.03)))
    for t in range(15): im.p(36+t*.8,19-t*.28,ramp('wood',.8)); im.p(36+t*.8,20-t*.28,ramp('wood',.46))
    for y in range(20,30): im.p(31,y,ramp('wood',.6)); im.p(32,y,ramp('wood',.36))
    for a in np.linspace(0,2*math.pi,60): im.p(9.5+math.cos(a)*5.4,23.5+math.sin(a)*5.4,ramp('iron',.52-.2*math.cos(a)-.2*math.sin(a))); im.p(9.5+math.cos(a)*4.4,23.5+math.sin(a)*4.4,ramp('wood',.34))
    for a in(0,1,2,3): [im.p(9.5+math.cos(a*math.pi/4)*t,23.5+math.sin(a*math.pi/4)*t,ramp('wood',.62)) for t in range(-4,5)]
    return im
def angelplatz():
    im=Img(30,46); g=rng(21)
    for t in range(44): im.p(4+t*.42+(t>26)*(t-26)**2*.012,44-t,ramp('wood',.78)); im.p(5+t*.42+(t>26)*(t-26)**2*.012,44-t,ramp('wood',.42))
    for t in range(20): im.p(26+math.sin(t*.3)*.6,2+t,ramp('bone',.62))
    im.p(26,22,ramp('red',.8)); im.p(26,23,ramp('bone',.9))
    for y in range(32,45):
        b=6.4-(y-32)*.14
        for x in range(int(18-b),int(18+b)+1): im.p(x,y,ramp('wood' if y not in(35,41) else 'iron',.70-.05*(x-12)+(.14 if y==32 else 0)-(.2 if y>43 else 0)))
    for x in range(13,24): im.p(x,32,ramp('water',.55+.3*(x%4==0)))
    for a in np.linspace(math.pi,2*math.pi,30): im.p(18+math.cos(a)*6,32+math.sin(a)*6,ramp('iron',.66))
    return im
def mondsteine():
    im=Img(76,58); gl=Img(76,58); n=fbm(76,58,5,23)
    def stein(cx,yb,w,hh,s):
        for j in range(hh):
            t=j/hh; b=w/2*(1-.42*(1-t)**2.2)*(1+.05*math.sin(t*9+s)); ox=math.sin(t*2+s)*1.2
            for x in range(int(cx-b+ox),int(cx+b+ox)+1):
                if j<3 and abs(x-cx-ox)>b-3+j: continue
                q=(x-cx-ox)/b; v=.56-.30*q-.12*t+(.16 if j<3 else 0)+(n[(yb-hh+j)%58,x%76]-.5)*.6; im.p(x,yb-hh+j,ramp('moss' if n[(yb-hh+j)%58,x%76]>.60 and (j<8 or t>.8) else 'fels',v))
    def rune(P): 
        for x,y in P: 
            for dx,dy,v in((0,0,.86),(1,0,.62),(-1,0,.52),(0,1,.52),(0,-1,.62)):
                if im.has(x+dx,y+dy) and (dx,dy)==(0,0) or not gl.has(x+dx,y+dy): c=ramp('mond',v); im.p(x+dx,y+dy,c); gl.p(x+dx,y+dy,(*c[:3],255 if (dx,dy)==(0,0) else 150))
    stein(14,50,17,32,1); stein(62,49,18,28,3); stein(38,46,25,44,2)
    rune([(38+math.cos(a)*5.6,16+math.sin(a)*5.6) for a in np.linspace(.9,2*math.pi-.9,26)]+[(39.5+math.cos(a)*4.2,16+math.sin(a)*4.2) for a in np.linspace(1.4,2*math.pi-1.4,16)]); rune([(14,28+t) for t in range(7)]+[(14+t,31+t) for t in(-2,-1,1,2)]); rune([(62+math.cos(a)*2.8,32+math.sin(a)*2.8) for a in np.linspace(0,6.2,14)])
    for x in range(14,64):                                                                         # flache Schale davor
        for y in range(46,58):
            e=((x-38)/22)**2+((y-51.5)/5.6)**2
            if e<=1:
                i=((x-38)/17)**2+((y-50.8)/3.6)**2
                if i<=1: c=ramp('mond',.34+.44*(1-i)+(.24 if (x+y*3)%11<2 else 0)); im.p(x,y,c); gl.p(x,y,(*c[:3],int(190*(1-i)+50)))
                else: im.p(x,y,ramp('fels',.60-.010*(x-20)-.05*(y-50)+(n[y,x]-.5)*.5))
    g=rng(4)
    for _ in range(14): blatt(im,(6 if g.random()<.5 else 66)+g.normal(0,4),51+g.random()*4,'moss',.45+.3*g.random(),g)
    return im,gl
def wegweiser():
    im=Img(38,44); g=rng(25); brett(im,17,2,4,42,.56,1,hoch=True)
    for y,x0,x1,s,v in((6,4,31,1,.66),(17,7,34,-1,.58)):
        for j in range(8):
            k=abs(j-3.5); a,b=(x0,x1+3-k) if s>0 else (x0-3+k,x1)
            for x in range(int(a),int(b)+1): im.p(x,y+j,ramp('wood',v+g.normal(0,.05)+(.16 if j==0 else 0)-(.3 if j==7 else 0)-.006*x))
        for i in range(0,14,3): 
            for d in range(2): im.p(x0+6+i+d,y+3+(i%2),ramp('gold',.62)); 
    for _ in range(12): blatt(im,19+g.normal(0,4),40+g.random()*3,'moss',.45+.25*g.random(),g)
    for t in range(9): im.p(16-(t%3==0),26+t,ramp('leaf',.6)); im.p(21+(t%4==0),20+t,ramp('leaf',.42))
    return im
def bienenkoerbe():
    im=Img(62,38); g=rng(27); brett(im,2,28,58,4,.60,2); [brett(im,x,31,4,7,.40,x,hoch=True) for x in(6,52)]
    for cx,w,hh in((12,18,19),(31,20,23),(50,17,18)):
        for j in range(hh):
            t=j/hh; b=w/2*math.sqrt(max(0,1-(1-t)**2.3)); 
            for x in range(int(cx-b),int(cx+b)+1): q=(x-cx)/max(b,1); im.p(x,28-hh+j,ramp('stroh',.64-.28*q-.10*t-(.26 if j%4==3 else 0)+.10*(j%4==0)+(.06 if (x+j//4*2)%4==0 else 0)))
        for x in range(cx-2,cx+3): im.p(x,26,ramp('stroh',.08)); im.p(x,25,ramp('stroh',.08)) if abs(x-cx)<2 else None
    for x,y in((22,6),(40,12),(4,14),(57,8)): im.p(x,y,ramp('gold',.85)); im.p(x+1,y,ramp('gold',.3)); im.p(x,y-1,ramp('bone',.8))
    return im
def mondsteg():
    """Trittsteine aus Mondlicht zur Insel, 306x40."""
    W,H=306,40; im=Img(W,H); g=rng(33); N=11
    for i in range(N):
        cx=16+i*(W-32)/(N-1); cy=17+3*math.sin(i*1.1); rx=11.5+g.random()*1.5
        for y in range(H):
            for x in range(int(cx-rx)-2,int(cx+rx)+3):
                e=((x+.5-cx)/rx)**2+((y+.5-cy)/5.4)**2; e2=((x+.5-cx)/rx)**2+((y+.5-cy-2.6)/5.6)**2
                if e<=1: im.p(x,y,ramp('mond',.92-.30*e-.012*(x-cx)-(.16 if .55<e<.68 else 0)))
                elif e2<=1: im.p(x,y,ramp('mond',.40))
                elif y>cy+7 and y<cy+19 and abs(x-cx)<rx*(1-(y-cy-7)/14) and (x*3+y*5)%7<3: im.p(x,y,(*ramp('mond',.62)[:3],int(170-(y-cy)*7)))
    return im
def _steine(im,x0,x1,y0,y1,seed,hell,g,groesse=5.5):
    """Trockenmauer: unregelmäßige Steine (Zellen), Licht von oben links, dunkle Fugen."""
    P_=[(x0+g.random()*(x1-x0),y0+g.random()*(y1-y0),g.random()) for _ in range(max(3,int((x1-x0)*(y1-y0)/groesse**2*1.25)))]
    for y in range(y0,y1):
        for x in range(x0,x1):
            d=sorted((((x+.5-a)**2+((y+.5-b)*1.25)**2)**.5,a,b,c) for a,b,c in P_); f=d[1][0]-d[0][0] if len(d)>1 else 9; _,a,b,c=d[0]
            v=hell+(c-.5)*.16-.035*(x-a)-.05*(y-b)+(g.random()-.5)*.05
            im.p(x,y,ramp('fels',.14 if f<.9 else v-(.12 if f<1.8 and (x>a or y>b) else 0)))
def pforte():
    """Hexenpforte von vorn, 136x92, Fuß unten: Trockenmauer, zwei Steinpfeiler, Bogen mit Mond und Magenta-Stein."""
    W,H=136,92; im=Img(W,H); g=rng(71); yb=H-2; lo,ro=68-19,68+19              # Durchgang 38 px
    for x0,x1,h0 in((0,lo-14,25),(ro+14,W,27)):                                # Mauer links und rechts, fällt nach außen ab
        _steine(im,x0,x1,yb-34,yb,x0+5,.46,g)
        for x in range(x0,x1):
            t=(x-x0)/(x1-x0); t=t if x0==0 else 1-t; oben=yb-int(h0+4*t+1.5*math.sin(x*.9)+1.2*math.sin(x*.37))
            im.a[:oben,x]=0
            for y in range(oben,oben+5): im.p(x,y,ramp('fels',.80-.05*(y-oben)-(.35 if (x*7+x0)%11==0 else 0)))
            im.p(x,oben+5,ramp('fels',.14)); im.p(x,yb-1,ramp('fels',.08))
        for _ in range(46): x=x0+g.random()*(x1-x0); blatt(im,x,yb-24+g.random()*(8 if g.random()<.6 else 24),'moss',.36+.36*g.random(),g)
    for cx in(lo-7,ro+7):
        _steine(im,cx-7,cx+7,yb-48,yb,cx,.52,g,6.2)
        for y in range(yb-48,yb): im.p(cx-7,y,ramp('fels',.66)); im.p(cx+6,y,ramp('fels',.18)); im.p(cx+5,y,ramp('fels',.28))
        for k,(w,v) in enumerate(((6,.92),(8,.82),(9,.70),(9,.56),(9,.40),(8,.16))):
            for x in range(cx-w,cx+w): im.p(x,yb-53+k,ramp('fels',v-.012*(x-cx+w)))
        for k,(w,v) in enumerate(((8,.50),(9,.38),(9,.20))):
            for x in range(cx-w,cx+w): im.p(x,yb-3+k,ramp('fels',v))
        for _ in range(16): blatt(im,cx-6+g.random()*12,yb-2-abs(g.normal(0,9)),'moss',.36+.34*g.random(),g)
    for t in np.linspace(math.pi,2*math.pi,220):                              # Bogen aus Schmiedeeisen
        for r_,v in((26,.60),(25,.36),(21,.42)): im.p(68+math.cos(t)*r_,yb-52+math.sin(t)*r_*.86,ramp('fels',v-.12*math.cos(t)))
    for t in np.linspace(math.pi*1.08,math.pi*1.92,15):
        for q in(22,23,24): im.p(68+math.cos(t)*q,yb-52+math.sin(t)*q*.86,ramp('fels',.40))
    cy=yb-79
    for y in range(-8,9):
        for x in range(-8,9):
            d=math.hypot(x+.5,y+.5); d2=math.hypot(x+.5,y+3.8)
            if d<=8.2 and d2>6.6: im.p(68+x,cy+y,ramp('gold',.30) if d>7.4 and (x>1 or y>5) else ramp('gold',.86-.035*(x+y)))
    for y,row in enumerate(('.ab.','abbc','bbcd','.cd.')):
        for x,c in enumerate(row):
            if c!='.': im.p(66+x,cy-4+y,ramp('mag',dict(a=.98,b=.78,c=.58,d=.38)[c]))
    return im
def pfortenfluegel():
    """Zwei eiserne Flügel, 4 Bilder zu bis offen, 48x88. Boden in Zeile 56 (GardenGate setzt das Bild 12 px höher)."""
    F=[]
    for w,vor in((19,0),(15,3),(9,5),(4,6)):
        im=Img(48,88)
        for s_ in(-1,1):
            hx=24+s_*19-(1 if s_>0 else 0); n=5
            punkt=lambda u:(hx-s_*w*u,56+vor*u)
            for h_ in(5,20,34):
                for u in np.linspace(0,.97,40): x,y=punkt(u); im.p(x,y-h_,ramp('fels',.62)); im.p(x,y-h_+1,ramp('fels',.16))
            for i in range(n+1):
                u=i/n*.97; x,y=punkt(u); hh=36+int(6*u)
                for j in range(1,hh): im.p(x,y-j,ramp('fels',.70 if j%7==0 else .46))
                im.p(x,y-hh,ramp('gold',.86)); im.p(x,y-hh-1,ramp('gold',.62))
        if w==19:                                         # Mondschloss, wo die Flügel sich treffen
            for y in range(-5,6):
                for x in range(-5,6):
                    if math.hypot(x,y)<=5 and math.hypot(x-2.4,y-1)>3.6: im.p(24+x,33+y,ramp('gold',.85-.05*(x+y)))
        F.append(im)
    return strip(F)
def boot():
    W,H=70,34; im=Img(W,H); n=fbm(W,H,7,29,sy=2)
    for y in range(H):
        for x in range(W):
            u=(x-34.5)/33.; b=1-abs(u)**2.6
            if b<=0: continue
            ob=11-5*abs(u)**2; inn=ob+8*b; un=ob+8*b+9*b**.5
            if ob<=y<inn: v=.30+.10*(y-ob)/8-.12*(u>0)+(n[y,x]-.5)*.4; v=.70-.05*(x%9==0) if y<ob+1.6 or y>inn-1.8 else v; im.p(x,y,ramp('wood',v))
            elif inn<=y<un: im.p(x,y,ramp('wood',.58-.045*(y-inn)-.10*u+(n[y,x]-.5)*.4-(.2 if int(y-inn)%4==3 else 0)))
            elif un<=y<un+2: im.p(x,y,(*ramp('water',.12)[:3],170))
    for x0 in(20,42): 
        for y in range(9,18): [im.p(x0+i,y,ramp('wood',.72-.05*i+.2*(n[y,x0+i]-.5))) for i in range(6)]
    for t in range(34): im.p(14+t*1.3,17-t*.32,ramp('wood',.84)); im.p(14+t*1.3,18-t*.32,ramp('wood',.42))
    for i in range(7): [im.p(55+i,5+j-i*.3,ramp('wood',.72-.05*j)) for j in range(4)]
    for t in np.linspace(math.pi,2*math.pi,14): im.p(33+math.cos(t)*3,9+math.sin(t)*3,ramp('iron',.6))
    return im
def boot_laterne(im): 
    gl=Img(im.w,im.h)
    for y in range(6,12):
        for x in range(31,36): c=ramp('flame',.95-.05*abs(x-33)-.04*(y-6)); im.p(x,y,c); gl.p(x,y,c)
    return im,gl
VORL='''[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/world/decor.gd" id="1_decor"]
[ext_resource type="Texture2D" path="res://assets/environment/props/%(n)s.png" id="2_tex"]
%(g)s
[node name="%(N)s" type="Node2D"]
script = ExtResource("1_decor")
texture = ExtResource("2_tex")
%(x)s'''
def szene(n,c=None,glow=False,licht=None):
    x=''; g=''
    if glow: g='[ext_resource type="Texture2D" path="res://assets/environment/props/%s_glow.png" id="3_glow"]\n'%n; x+='glow_texture = ExtResource("3_glow")\n'
    if c: x+='collision_size = Vector2(%d, %d)\n'%c
    if licht: e,f,rad,oy=licht; x+='light_energy = %s\nlight_color = Color(%s, 1)\nlight_radius = %s\nlight_offset = Vector2(0, %d)\nlight_flicker = 0.06\n'%(e,f,rad,oy)
    (ROOT/'scenes'/'world'/'decor'/(n+'.tscn')).write_text(VORL%dict(n=n,N=''.join(t.capitalize() for t in n.split('_')),g=g,x=x))
if __name__=='__main__':
    Z=ASSETS/'environment'/'props'; s=lambda im,n:im.pil().save(Z/(n+'.png'))
    for n,f,c in(('woodpile',holzstapel,(38,10)),('herb_basket',korb,(16,6)),('clay_pots',toepfe,(28,8)),('garden_tools',werkzeug,(28,6)),('herb_rack',kraeutergestell,(48,6)),('log_bench',bank,(42,8)),('chopping_block',hackklotz,(20,8)),('wheelbarrow',schubkarre,(36,8)),('fishing_spot',angelplatz,(14,6)),('signpost',wegweiser,(6,4)),('beehives',bienenkoerbe,(56,8))): s(f(),n); szene(n,c)
    s(mondsteg(),'../gates/moon_steps')
    s(pforte(),'../gates/witch_gate_wall'); s(pfortenfluegel(),'../gates/witch_gate')
    a,b=kiste(); s(a,'potion_crate'); s(b,'potion_crate_glow'); szene('potion_crate',(24,8),True)
    a,b=mondsteine(); s(a,'moon_stones'); s(b,'moon_stones_glow'); szene('moon_stones',(64,12),True,(1.1,'0.61, 0.78, 0.91',110,-22))
    a,b=boot_laterne(boot()); s(a,'rowboat'); s(b,'rowboat_glow')
