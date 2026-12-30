"""Häuser des Dorfs, Laterne, Anschlagbrett, Höhlenspalt (assets/environment/buildings). Fußpunkt = unten Mitte.
Zu jedem Haus gehört *_glow.png: die erleuchteten Fenster, die das Spiel nur zeigt, wenn dort Licht brennt."""
from stil import *
B='environment/buildings/'; T=32; PX,PT=10,22      # Überstand links/rechts und oben (Schornstein, First)
R.update(plaster=h('1a1420 2a2030 40324a 5c4a5c 7c6670 9c868a bca8a0 dccab8'),plum=h('0f0a16 1c1226 2c1a38 3e264c 543862 6e4e7a 8c6c94 b094b4'),
 rose=h('140a14 280e1e 40122a 5a1a34 78263e 963a4a b45a5c d08a78'),slate=h('0c0e18 151a28 212a3c 303c52 445268 5c6c82 7c8c9e a4b0ba'),
 thatch=h('120f16 221c1c 3a2f24 54452c 706038 8e7c48 ac9c60 ccc088'),timber=h('0c0910 181018 281a20 3a262a 503632 6a4a3e 8a6650 ae8c6c'),glowr=h('6e3418 a85a22 d98a34 f4b450 fcd078 ffe8a8 fff6dc ffffff'))
def new(im,n): (ASSETS/n).parent.mkdir(parents=True,exist_ok=True); im.pil().save(ASSETS/n)
def shingles(im,x,y,rx,ry,r,seed,dark,moss=.0):
    """Eine Schindel-Stelle: Reihe ry, laufende Breite rx -> Farbe"""
def house(name,w,hh,roof_rows,door,wins,roof='rose',wall='plaster',seed=1,chimney=None,kind='house',timber=True,ivy=1,thatch=False):
    WW,HH=w*T+2*PX,hh*T+PT; im,gl=Img(WW,HH),Img(WW,HH); g=rng(seed); wt=PT+roof_rows*T; wb=HH-1; xl,xr=PX,PX+w*T-1; cx=WW/2
    n=fbm(WW,HH,4,seed); n2=fbm(WW,HH,12,seed+3); nh=fbm(WW,HH,9,seed+5,sy=2); nv=fbm(WW,HH,2,seed+6,sy=9)
    # Wand
    for y in range(wt-4,wb+1):
        for x in range(xl,xr+1):
            v=.60-.20*(x-xl)/(xr-xl)+(n[y,x]-.5)*.17+(n2[y,x]-.5)*.10-.10*max(0,(y-wb+34)/34.)-.42*max(0,1-(y-wt)/7.)
            if kind=='chapel' or y>wb-11:                     # Sockel aus Feldstein, Kapelle ganz aus Stein
                r=int((wb-y)/5.4); k=(x+(r%2)*5+3*n2[y,x])/10.; u=((wb-y)/5.4)%1; j=k%1; sv=.56-.18*(x-xl)/(xr-xl)+(rng(int(k)*13+r*97+seed).random()-.5)*.24+(n[y,x]-.5)*.26-.40*max(0,1-(y-wt)/8.)
                if j<.11 or u<.17: sv=.10
                elif u>.72: sv+=.14
                im.p(x,y,ramp('moss',.25+n[y,x]*.5) if n2[y,x]>.62 and y>wb-9 else ramp('stone',sv))
            else: im.p(x,y,ramp(wall,v))
    def beam(x0,y0,x1,y1,wd=4):
        L=max(abs(x1-x0),abs(y1-y0),1); hor=abs(x1-x0)>abs(y1-y0)
        for t in range(int(L*1.5)+1):
            q=t/(L*1.5); X,Y=x0+(x1-x0)*q,y0+(y1-y0)*q
            for d in range(wd):
                a,b=(X,Y+d) if hor else (X+d,Y); yy,xx=min(HH-1,int(b)),min(WW-1,int(a)); v=.62-.13*d+((nh if hor else nv)[yy,xx]-.5)*.5-.25*max(0,1-(b-wt)/7.); im.p(a,b,ramp('timber',.10 if d==wd-1 else v))
    if timber and kind!='chapel':
        beam(xl,wt+2,xr,wt+2); beam(xl,wb-14,xr,wb-14,3)
        mid=wt+(wb-wt)//2-2 if hh-roof_rows>=3 else None
        if mid: beam(xl,mid,xr,mid)
        for x in(xl,xr-3): beam(x,wt,x,wb-11)
        for c in range(1,w):
            if c!=door and c-1!=door: beam(xl+c*T-2,wt,xl+c*T-2,wb-11)
        for c in range(w):
            if c not in wins and c!=door: s=1 if c%2 else -1; a,b=xl+c*T+4,xl+c*T+T-6; beam(a if s>0 else b,(mid or wt)+5,b if s>0 else a,wb-15,3)
    # Tür
    if door>=0:
        dx=xl+door*T+T//2; dw,dh=9,27
        for y in range(HH-1-dh-3,HH):
            for x in range(dx-dw-3,dx+dw+4):
                yy=y-(HH-1-dh); arch=lambda W_,o: abs(x+.5-dx)<=W_ and (yy>=o+W_*.75 or ((x+.5-dx)/W_)**2+((yy-o-W_*.75)/(W_*.75))**2<=1)
                if arch(dw+2.6,-2.6): im.p(x,y,ramp('stone' if kind!='hut' else 'timber',.66-.03*(x-dx)-(.32 if (y*3+abs(x-dx))%7==0 else 0)+(n[y,x]-.5)*.3))
                if arch(dw-.4,0):
                    pl=(x-dx+dw)//4; v=.52-.05*pl+(nv[y,x]-.5)*.5; v=.10 if (x-dx+dw)%4==0 else v
                    if yy in(9,10,20,21): v=.66 if yy in(9,20) else .22; im.p(x,y,ramp('iron',v))
                    else: im.p(x,y,ramp('wood',v))
        for a,b,v in((dx+4,HH-13,.9),(dx+4,HH-12,.6)): im.p(a,b,ramp('gold',v))
        if kind=='chapel':
            for a,b in((0,0),(-1,1),(-1,2),(-1,3),(0,4),(1,4),(0,1),(0,3)): im.p(dx+a,HH-24+b,ramp('gold',.7))
        for x in range(dx-dw-2,dx+dw+3): im.p(x,HH-1,ramp('stone',.62)); im.p(x,HH-2,ramp('stone',.8) if abs(x-dx)<dw+1 else (0,0,0,0) if False else ramp('stone',.7))
    # Fenster
    for c in wins:
        x0=xl+c*T+T//2; y0=wt+11; ww,wh=7,15
        for y in range(y0-3,y0+wh+4):
            for x in range(x0-ww-2,x0+ww+3):
                yy=y-y0; arc=kind=='chapel'
                ins=abs(x+.5-x0)<=ww-1 and 0<=yy<wh and (not arc or yy>=5 or ((x+.5-x0)/(ww-1))**2+((yy-5)/5.)**2<=1)
                frm=abs(x+.5-x0)<=ww+1 and -2<=yy<wh+2 and (not arc or yy>=4 or ((x+.5-x0)/(ww+1))**2+((yy-4)/6.5)**2<=1)
                if ins:
                    bar=x==x0-1 or x==x0 and False or yy==6
                    if bar: im.p(x,y,ramp('timber',.35)); gl.p(x,y,ramp('glowr',.10))
                    else:
                        im.p(x,y,ramp('slate' if not arc else 'lila',.22+.16*((x+yy)%5==0)+(.12 if yy<3 else 0)))
                        d=math.hypot((x-x0)/ww,(yy-9)/9.); gl.p(x,y,ramp('glowr',.92-.55*d-(.1 if (x*7+yy*3)%11==0 else 0)))
                elif frm: im.p(x,y,ramp('timber' if not arc else 'stone',.70-.02*(x-x0)*2-(.3 if yy>=wh else 0)))
        for x in range(x0-ww-2,x0+ww+2): im.p(x,y0+wh+2,ramp('timber',.74)); im.p(x,y0+wh+3,ramp('timber',.22))
        if kind=='house':                                     # Blumenkasten
            for x in range(x0-ww-1,x0+ww+1):
                im.p(x,y0+wh+4,ramp('wood',.40)); im.p(x,y0+wh+3,ramp('leaf',.45+.3*g.random())); 
                if g.random()<.7: im.p(x,y0+wh+2,ramp('leaf',.55+.3*g.random()))
                if g.random()<.42: im.p(x,y0+wh+1,ramp(['mag','red','bone','lila'][(seed+c)%4],.6+.3*g.random()))
    # Schornstein
    if chimney is not None:
        cxh=xl+int(chimney*T)
        for y in range(3,PT+roof_rows*T//2+8):
            for x in range(cxh,cxh+12):
                r=(y//4); v=.60-.045*(x-cxh)+(rng(((x-cxh+(r%2)*3)//6)*7+r*13+seed).random()-.5)*.24; v=.12 if y%4==0 or (x-cxh+(r%2)*3)%6==0 else v
                if y<6: v=.74-.05*(x-cxh); 
                if y<6 or True: im.p(x-(1 if False else 0),y,ramp('stone',v))
        for x in range(cxh-1,cxh+13): im.p(x,3,ramp('stone',.8)); im.p(x,4,ramp('stone',.62)); im.p(x,5,ramp('stone',.2))
    # Dach: leicht durchhängend, Schindel für Schindel
    top=PT-8; rb=wt+3; ins_=(w*T)*(.13 if kind!='chapel' else .34); 
    if kind=='hut': ins_=w*T*.20; top=PT-14
    for y in range(top,rb+4):
        t=(y-top)/(rb-top)
        for x in range(WW):
            sag=2.6*math.cos((x-cx)/(WW/2)*math.pi/2)*(1-t)*(1 if kind!='chapel' else 0); yy=y-sag; tt=(yy-top)/(rb-top)
            hw=(w*T/2-ins_)+(ins_+PX-1.5)*max(0,tt)**(1.0 if kind!='hut' else .55); low=rb+(1.5 if ((x+seed)//5)%2 else 0)+n[min(HH-1,y),x]*2
            if tt<0 or abs(x+.5-cx)>hw or yy>low: continue
            v=.62-.26*((x-cx)/hw*.5+.5)-.10*tt+(n2[y,x]-.5)*.34
            if thatch:
                v+=(nv[y,x]-.5)*.7-(.26 if int(yy)%11==0 else 0); c=ramp(roof,v)
                if n2[y,x]>.52: c=ramp('moss',.25+.6*n[y,x]-.15*(x>cx))
            else:
                rh=5; r=int((yy-top)/rh); u=((yy-top)/rh)%1; k=(x+(r%2)*3.5+r*1.3)/7.; j=k%1; z=rng(int(k)*31+r*57+seed).random(); v+=(z-.5)*.30
                if u>.80 or j<.13: v-=.34
                elif u<.22: v+=.13
                c=ramp(roof,v)
                if n2[y,x]>.66 and z>.35 or (tt>.86 and n[y,x]>.66): c=ramp('moss',.20+.65*n[y,x])
            if yy>low-1.6: c=ramp(roof,.08)
            if tt<.045 : c=ramp(roof,.80-.3*((x-cx)/hw*.5+.5)-(.35 if x%7==0 else 0))
            im.p(x,y,c)
    if kind=='chapel':                                        # Glockentürmchen mit Mond
        for y in range(0,top+7):
            hw=1+y*.42 if y<11 else 5.5
            for x in range(int(cx-hw),int(cx+hw)+1):
                v=.60-.05*(x-cx)+(n[y,x]-.5)*.3; im.p(x,y,ramp(roof if y<11 else 'stone',v if y%4 else v-.3))
        for y in range(13,top+3):
            for x in range(int(cx)-2,int(cx)+3): im.p(x,y,ramp('slate',.06))
        for a,b in((0,0),(-1,1),(0,1),(1,1),(-1,2),(0,2),(1,2)): im.p(cx+a,14+b,ramp('gold',.7-.1*a))
    # Efeu
    for i in range(int(ivy*5)):
        side=xl+2 if (i+seed)%2 else xr-4; x=side+g.normal(0,3); y=wb-g.random()*4; L=18+g.random()*(wb-wt+(14 if i%3==0 else -4))
        for t in range(int(L)):
            x+=g.normal(0,.55); y-=.8; X=min(max(x,2),WW-3)
            if im.has(X,y):
                s=LEAVES[g.integers(4)]
                if t%2==0:
                    for a,b,m in s[:6]: im.has(X+a,y+b) and im.p(X+a,y+b,ramp('leaf',adj(.40+.22*g.random()-(.12 if side>cx else 0),m)))
                if g.random()<.07: im.p(X,y,ramp('mag',.75)); im.p(X+1,y,ramp('mag',.55))
    # Gras am Fuß
    for x in range(xl-5,xr+6):
        if door>=0 and abs(x-(xl+door*T+T//2))<12: continue
        if g.random()<.62:
            H_=2+g.random()*5
            for t in range(int(H_)): im.p(x+.2*t*(1 if x%2 else -1),HH-1-t,ramp('grass',.30+.45*t/H_))
    new(im,B+name+'.png'); new(gl,B+name+'_glow.png')
def small():
    im=Img(32,40); g=rng(3); n=fbm(32,40,7,3,sy=1.6)           # Anschlagbrett
    for x in(4,26): limb(im,[(x,39),(x,6)],4,3.4,'wood',x)
    for y in range(7,28):
        for x in range(1,31): im.p(x,y,ramp('wood',.50-.009*x+(n[y,x]-.5)*.6-(.34 if (y-7)%7==6 else 0)))
    for y in range(3,8):
        for x in range(0,32):
            if y>=3+abs(x-15.5)*.16: im.p(x,y,ramp('rose',.66-.012*x-(.3 if x%5==0 or y==7 else 0)))
    for x0,y0,w,hh_,c in((4,10,9,12,'bone'),(15,9,7,9,'gold'),(23,12,6,10,'bone'),(15,20,8,6,'bone')):
        for y in range(y0,y0+hh_):
            for x in range(x0,x0+w): im.p(x,y,ramp('bone' if c=='bone' else 'thatch',.86-.02*(x-x0)-.015*(y-y0)-(.38 if (y-y0)%3==2 and x0<x<x0+w-2 else 0)))
        for x in range(x0,x0+w): im.p(x+1,y0+hh_,ramp('wood',.08))
        im.p(x0+w//2,y0,ramp('red',.62))
    for x in range(0,31,2):
        for t in range(int(2+g.random()*4)): im.p(x,39-t,ramp('grass',.35+.1*t)) if x<9 or x>21 else None
    new(im,B+'notice_board.png')
    im=Img(48,72); g=rng(6)                                     # Höhlenspalt in der Felswand
    for y in range(4,72):
        q=(y-4)/68; hw=3+15*q**.55+1.5*math.sin(y*.5)
        for x in range(48):
            d=abs(x+.5-24-1.5*math.sin(y*.13))-hw
            if d<-3.5: im.p(x,y,(8,6,14,255))
            elif d<0: im.p(x,y,ramp('water',.10+.05*(x%3)))
            elif d<5 and g.random()>d/6.5: im.p(x,y,ramp('stone',(.62 if x<24 else .34)-.06*d+g.normal(0,.08)))
    for _ in range(26):
        x=6+g.random()*36; y=6+g.random()*20
        for t in range(int(4+g.random()*10)): im.has(x,y+t) and im.p(x,y+t,ramp('leaf',.55-.03*t))
    new(im,B+'cave_slit.png')
if __name__=='__main__':
    house('watch_house',5,5,2,2,[1,3],'rose',seed=1,chimney=3.6,ivy=1)
    house('house_1',4,4,2,2,[1],'plum',seed=2,chimney=.7,ivy=1.2)
    house('house_2',5,4,2,1,[3],'rose',seed=3,chimney=4,ivy=1)
    house('house_3',3,4,2,1,[],'slate',seed=4,chimney=1.9,ivy=1.4)
    house('house_4',4,4,2,1,[2],'plum',seed=5,chimney=2.9,ivy=.8)
    house('house_5',4,4,2,1,[2],'slate',seed=6,chimney=.8,ivy=1.2)
    house('workshop',5,5,2,2,[1,3],'thatch',seed=7,chimney=.5,ivy=.8,thatch=False)
    house('chapel',5,5,3,2,[1,3],'slate',seed=8,kind='chapel',ivy=1.6)
    house('moss_hut',3,3,1,1,[2],'thatch',seed=9,kind='hut',ivy=2,thatch=True,chimney=.4)
    small()
