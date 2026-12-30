"""Gegner und Katze. Käfer und Blütenherz waren vorher aus Rechtecken im Code gezeichnet; jetzt liefern Bögen die Bilder
(scripts/world/blight_beetle.gd, bloom_heart.gd). Glüh-Ebenen zeichnet das Spiel unbeleuchtet."""
from stil import *
C='characters/enemies/'
R.update(shellp=h('0c0812 1a0e22 2e1438 46204e 643066 88467e ac6496 d090b4'),shellr=h('10080e 240c18 400e24 601634 842446 a83c58 c86070 e89890'),shellg=h('0a1214 12241e 1c3c2e 2a5840 3e7852 5e9a66 8abc80 bcdca4'),
 white=h('8c8090 a498a4 b8acb4 c6b8be d8ccc8 eadfcb f6f0e4 ffffff'),fur=h('0a0814 141024 201a3a 302852 443a70 5e528e 7e74ae a8a0d0'),wither=h('16121a 26202a 3a3238 524846 6c6056 887a6a a49884 c0b6a0'))
def new(im,n): (ASSETS/n).parent.mkdir(parents=True,exist_ok=True); im.pil().save(ASSETS/n)
def beetle_frame(r,f,horned,glow=None,clean=False):
    im=Img(28,34); ox,oy=14,31; step=(0,1,0,-1)[f]
    for s in(-1,1):
        for i in range(3):
            y=oy-13+i*4.2+step*s*(1 if i%2==0 else -1); 
            for t,(dx,dy) in enumerate(((7,0),(8,-.4),(9,-.8),(10,-.6),(10.8,.2),(11.4,1.2),(11.8,2.2))): im.p(ox-.5+s*dx,y+dy,ramp(r,.34 if t<3 else .16)); t<4 and im.p(ox-.5+s*dx,y+dy+1,ramp(r,.08))
    n=fbm(28,34,2.6,5)
    for y in range(34):
        for x in range(28):
            nx,ny=(x+.5-ox)/8.4,(y+.5-(oy-8.4))/8.2; e=abs(nx)**2.2+abs(ny)**2.2
            if e<=1:
                nz=math.sqrt(max(0,1-e)); v=.16+.66*max(0,-.5*nx-.55*ny+.42*nz)+(n[y,x]-.5)*.22
                if abs(x+.5-ox)<.6 and y>oy-15: v=.05
                if y<oy-13.4: v-=.14 if y>oy-14.6 else -.05
                if e>.86: v=min(v,.14) if nx>-.2 or ny>.3 else v
                im.p(x,y,ramp(r,v))
            nx,ny=(x+.5-ox)/4.4,(y+.5-(oy-17.2))/2.9
            if nx*nx+ny*ny<=1 and e>.9: im.p(x,y,ramp(r,.46-.24*nx-.22*ny))
    for s in(-1,1):
        P=((3,-20),(3.6,-21),(4.4,-22),(5.4,-22.8),(6.4,-23.6),(6.8,-24.8),(6.6,-26)) if horned else ((2,-20),(2.6,-21),(3.4,-22),(4.4,-22.6))
        for i,(dx,dy) in enumerate(P):
            im.p(ox-.5+s*dx,oy+dy,ramp('bone' if horned else r,.30+.09*i)); 
            if horned and i<5: im.p(ox-.5+s*dx+(1 if s<0 else -1)*0+1*(s<0)-(s>0),oy+dy,ramp('bone',.18+.07*i))
    return im
def flower(gl,cx,cy,s=1.0,seed=0):
    for a in range(6):
        an=a*math.pi/3+.3+seed
        for t in np.arange(0,3.6*s,.5):
            w=1.5*s*math.sin(math.pi*min(1,(t+.7)/(4.2*s)))
            for j in np.arange(-w,w+.01,.5): gl.p(cx+math.cos(an)*t-math.sin(an)*j,cy+math.sin(an)*t*.85+math.cos(an)*j*.85,ramp('mag',.50+.10*t/s-.12*math.sin(an)+.1*(abs(j)<.4)))
    for dx,dy,v in((0,0,.95),(1,0,.7),(0,1,.62),(1,1,.45),(-1,0,.8),(0,-1,.85)): gl.p(cx+dx,cy+dy,ramp('gold',v))
def beetle():
    rows=[('shellp',False),('shellr',True),('shellg',False),('white',True),('white',False)]; A=Img(28*4,34*5); G=Img(28*4,34*3)
    for j,(r,horn) in enumerate(rows):
        for f in range(4): A.over(beetle_frame(r,f,horn),28*f,34*j)
    for j,horn in enumerate((False,True)):
        for f in range(4):
            g=Img(28,34); flower(g,14,22); 
            for x in(11,16): g.p(x,13,ramp('mag',.9)); g.p(x,14,ramp('mag',.55))
            if horn: [g.p(x,5,ramp('mag',.92)) or g.p(x,6,ramp('mag',.7)) for x in(7,20)]
            G.over(g,28*f,34*j)
    for f in range(4): G.p(28*f+11,34*2+13,ramp('bone',.95)); G.p(28*f+16,34*2+13,ramp('bone',.95))
    new(A,C+'beetle.png'); new(G,C+'beetle_glow.png')
def heart():
    W,H=88,72; ox,oy=44,64; A=Img(W*3,H)
    for k,(r,r2) in enumerate((('bark','shellp'),('wither','wither'),('white','white'))):
        im=Img(W,H); g=rng(4)
        for s in(-1,1):                                               # Wurzeln greifen in den Boden
            for i,(a,b,w) in enumerate(((26,3,6),(33,-1,5),(38,5,4),(16,6,6),(30,-7,4))):
                limb(im,[(ox+s*8,oy-12),(ox+s*(a*.55),oy-8+b*.4),(ox+s*a*.8,oy+b-1),(ox+s*a,oy+b+1)],w+3,1.4,r if i%2 else r2,seed=i*3+(s>0),hi=.74)
        for i in range(16):                                           # verschlungener Knoten
            an=g.random()*6.28; x0,y0=ox+math.cos(an)*14,oy-14+math.sin(an)*12; q=an+1.6+g.random(); x1,y1=ox+math.cos(q)*13,oy-15+math.sin(q)*12; m=(ox+math.cos((an+q)/2)*17,oy-15+math.sin((an+q)/2)*15)
            if i==0:
                for y in range(oy-29,oy):
                    for x in range(ox-16,ox+17):
                        if ((x-ox)/16)**2+((y-oy+14)/14.5)**2<=1: im.p(x,y,ramp(r,.10))
            limb(im,[(x0,y0),m,(x1,y1)],5.4-i*.1,3.4,r if g.random()<.62 else r2,seed=20+i,hi=.80)
        for i in range(9):                                            # Mitte: verflochtene Stränge, sonst wirkt der Knoten hohl
            u=-1+i*.25; s_=1 if i%2 else -1
            limb(im,[(ox+u*13,oy-2-abs(u)*4),(ox+u*9+s_*5,oy-10),(ox+u*7-s_*4,oy-18),(ox+u*4,oy-27)],5.2,2.6,r if i%3 else r2,seed=60+i,hi=.66)
        for i in range(18):                                           # Dornen
            an=g.random()*6.28; x,y=ox+math.cos(an)*15,oy-15+math.sin(an)*13
            for t in range(3): im.p(x+math.cos(an)*t,y+math.sin(an)*t-t*.4,ramp('bone' if k==0 else r,.22+.16*t))
        A.over(im,W*k,0)
    new(A,C+'bloom_heart.png')
    B=Img(W*8,H)                                                      # 0 Panzer, 1-6 offen (je Phase 2 Pulsbilder), 7 verdorrt
    def petal(im,cx,cy,an,L,w,r,v0,curl=0.):
        for t in np.arange(0,L,.45):
            q=t/L; ww=w*math.sin(math.pi*min(1,q*.94+.06))**.8; a=an+curl*q; x,y=cx+math.cos(a)*t,cy+math.sin(a)*t
            for j in np.arange(-ww,ww+.01,.45): im.p(x-math.sin(a)*j,y+math.cos(a)*j,ramp(r,v0+.30*q-.13*j/max(ww,.5)*(1 if math.sin(a)<0 else -1)-(.16 if abs(j)<.35 else 0)-(.18 if ww-abs(j)<.5 else 0)))
    im=Img(W,H)
    for an,v in((-2.1,.30),(-1.04,.2),(-1.9,.42),(-1.24,.34),(-1.57,.5)): petal(im,ox,oy-26,an,20,5.6,'shellr',v)
    for y in range(oy-45,oy-27): im.p(ox,y,ramp('gold',.75)); y%4==0 and [im.p(ox+d,y+abs(d)//2,ramp('gold',.62-.05*d)) for d in(-3,-2,-1,1,2,3)]
    B.over(im,0,0)
    for ph in range(3):
        for pu in range(2):
            im=Img(W,H); sp=(.55,.85,1.2)[ph]; L=(17,19,22)[ph]
            for i,a in enumerate((-1.7,1.7,-1.25,1.25,-.8,.8,-.38,.38,0)): petal(im,ox,oy-27+ph,-math.pi/2+a*sp,L*(1-.10*abs(a)),5.0,'mag',.24+.05*(i%3)+.05*(a<0),curl=.35*a)
            cy=oy-34+ph; rr=3.4+pu*1.1+ph*.4
            for y in range(int(cy-8),int(cy+9)):
                for x in range(ox-9,ox+10):
                    d=math.hypot(x-ox,(y-cy))
                    if d<=rr: im.p(x,y,ramp('flame',.98-.42*d/rr))
                    elif d<=rr+1.2: im.p(x,y,ramp('gold',.55))
            for i in range(7): an=-math.pi/2+(i-3)*.5*sp; im.p(ox+math.cos(an)*(rr+4),cy+math.sin(an)*(rr+4),ramp('gold',.9)); im.p(ox+math.cos(an)*(rr+3),cy+math.sin(an)*(rr+3),ramp('gold',.6))
            B.over(im,W*(1+ph*2+pu),0)
    im=Img(W,H)
    for an,v in((-2.4,.22),(-.8,.16),(-1.9,.3),(-1.3,.24)): petal(im,ox,oy-26,an,12,3.6,'wither',v,curl=.9 if an>-1.57 else -.9)
    B.over(im,W*7,0); new(B,C+'bloom_heart_glow.png')
    im=Img(12,20); limb(im,[(6,19),(5.4,12),(6.6,6),(6,1)],5,1,'shellr',2,hi=.9)      # Wurzelstoß
    for x,y in((3,12),(9,9),(4,7)): im.p(x,y,ramp('mag',.8)); im.p(x+(1 if x<6 else -1),y,ramp('mag',.5))
    im.p(6,1,ramp('mag',.95)); im.p(6,2,ramp('mag',.75)); new(im,C+'root_spike.png')
    im=Img(48,128); n=fbm(48,128,13,6); n2=fbm(48,128,5,9); g=rng(2)                       # Blütennebel vor der Ruine
    for y in range(128):
        for x in range(48):
            e=1-abs(x-23.5)/24.; k=min(y,127-y)/18.; v=n[y,x]*.7+n2[y,x]*.3; a=min(1,e*1.7)*min(1,k)*v
            if a>.20: c=ramp('mag',.30+v*.62); im.p(x,y,(*c[:3],60 if a<.32 else 110 if a<.46 else 160))
    for x,y in((18,30),(28,64),(20,96),(31,44),(25,110)): flower(im,x,y,.8,x)
    new(im,'environment/gates/bloom_mist.png')
def cat():
    F='characters/familiar/'
    for n in('cat_idle_down','cat_idle_side','cat_idle_up','cat_sleep','cat_walk_down','cat_walk_side','cat_walk_up'):
        a=rg(F+n,seed=5,frame=32,grain='n',amp=.14,vol=.24,lo=.16,hi=.86,over={'blue':'fur','lila':'fur','dark':'fur','wood':'fur'})
        if (ALT/(F+n+'_glow.png')).exists(): glow_from(a,F+n+'_glow.png')
if __name__=='__main__': beetle(); heart(); cat()
