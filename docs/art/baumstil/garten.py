"""Gartensachen, Tiere im Garten (assets/environment/props, fauna)."""
from stil import *
Pp='environment/props/'; Fa='environment/fauna/'
def campfire():
    fr=[]
    for f in range(3):
        im=Img(32,32); g=rng(70+f)
        rock(im,[(8,22.5,4,3),(16,21,4,2.6),(24,22.5,4,3)],3,moss=2)
        limb(im,[(8,27),(24,22)],5,4,seed=3); limb(im,[(24,27),(9,22)],5,4,seed=5)
        for x in range(9,24):
            for y in range(20,26):
                if im.has(x,y) and g.random()<.5: im.p(x,y,ramp('flame',.35+.4*g.random()))
        for cx,w,H_,s in((16,6.2,18,0),(12,3.4,11,1.5),(20.5,3.4,12,3)):
            H2=H_*(.88+.12*math.sin(f*2.1+s))
            for t in range(int(H2)):
                q=t/H2; k=1.6*math.sin(q*4.2+f*2.1+s)*q; ww=w*(1-q)**.75*(1+.25*math.sin(q*5))
                for x in np.arange(-ww,ww+.01,.5):
                    e=abs(x)/max(ww,.1); im.p(cx+x+k,24-t,ramp('flame',max(.16,.98-.62*e-.55*q)))
        for _ in range(4): im.p(10+g.random()*12,2+g.random()*7,ramp('flame',.7))
        rock(im,[(6,26,4,3.2),(13,28,4.2,3),(20,28,4.2,3),(26.5,26,4,3.2)],4,moss=2)
        fr.append(im)
    strip(fr).save(Pp+'campfire.png')
def cauldron():
    fr=[]
    for f in range(2):
        im=Img(32,32); n=fbm(32,32,4,5)
        for x in(8,23): limb(im,[(x,27),(x-1 if x<16 else x+1,30.5)],3,2,'iron',2)
        for y in range(9,30):
            for x in range(3,29):
                nx,ny=(x-15.5)/11.5,(y-18.5)/10.; e=nx*nx+ny*ny
                if e<=1 and y>10:
                    nz=math.sqrt(1-e); v=.10+.62*max(0,-.5*nx-.5*ny+.42*nz)+(n[y,x]-.5)*.22+(.20 if nx>.72 and ny>-.1 else 0); im.p(x,y,ramp('iron',v))
        for y in range(6,14):
            for x in range(3,29):
                nx,ny=(x-15.5)/12.2,(y-9.8)/3.7; e=nx*nx+ny*ny
                if e<=1: im.p(x,y,ramp('iron',.80 if ny<-.35 or nx<-.72 else .34))
                nx,ny=(x-15.5)/10.2,(y-9.8)/2.5; e=nx*nx+ny*ny
                if e<=1: im.p(x,y,ramp('green',.66-.22*nx-.2*ny+(n[(y+f*7)%32,x]-.5)*.6))
        for x,y,r in(((9,9,1.6),(17,10.5,2),(22,8.5,1.2)),((12,10.5,1.9),(19,8.5,1.5),(8,9.5,1)))[f]:
            for dy in range(-2,3):
                for dx in range(-2,3):
                    if dx*dx+dy*dy<=r*r+.3: im.p(x+dx,y+dy,ramp('green',.95 if dx<=0 and dy<=0 else .72))
        for x,y in(((11,3),(18,1),(14,5)),((13,2),(20,4),(9,5)))[f]: im.p(x,y,ramp('green',.9)); im.p(x+1,y,ramp('green',.7))
        for dx,dy in((0,-3),(-1,-2),(-2,-1),(-2,0),(-2,1),(-1,2),(0,3),(1,3),(-1,-1),(-1,1),(1,-3),(0,2),(0,-2)): im.p(15+dx,20+dy,ramp('gold',.72-.06*dy-.05*dx))
        fr.append(im)
    strip(fr).save(Pp+'cauldron.png')
def lamp():
    im,gl=Img(11,38),Img(11,38)
    for y in range(14,36):
        for x,v in((4,.72),(5,.52),(6,.28)): im.p(x,y,ramp('bark',v+(.12 if (y*7)%11<3 else 0)-(.14 if (y*5)%13<2 else 0)))
    for y,w in((36,3),(37,4),(35,2)):
        for x in range(5-w,6+w): im.p(x,y,ramp('stone',.72-.08*(x-2)-(.2 if y==37 else 0)))
    im.rows(0,0,['.....g.....','....gGg....','...bdGdb...','..bdGGcdb..','.bddccccdb.','..cYWWYYc..','..bYWWWYb..','..bGWWWGb..','..bYWWWYb..','..bGYWYGb..','.cddccccdc.','...bdcdb...','....bcb....','....bcb....'],{'g':ramp('gold',.55),'G':ramp('gold',.75),'b':ramp('gold',.12),'c':ramp('gold',.32),'d':ramp('gold',.48),'Y':ramp('gold',.86),'W':ramp('gold',.99)})
    a=im.a.copy(); 
    for y in range(5,10):
        for x in range(3,8):
            if a[y,x,3]: gl.a[y,x]=a[y,x]
    for x,y in((3,16),(7,20),(3,24)): im.p(x,y,ramp('leaf',.6)); im.p(x,y+1,ramp('leaf',.4))
    im.save(Pp+'lantern_post.png'); gl.save(Pp+'lantern_post_glow.png')
def well():
    im=Img(32,40); n=fbm(32,40,3,6); g=rng(3)
    def ring(cy,rx,ry,y0,y1):
        for y in range(40):
            for x in range(32):
                nx=(x-15.5)/rx
                if abs(nx)<=1:
                    d=ry*math.sqrt(1-nx*nx); a,b=y0+d,y1+d
                    if a<=y<=b:
                        r=int((y-a)/5.2); k=(math.asin(nx)/math.pi+.5)*9+(.5 if r%2 else 0); j=k%1; u=((y-a)/5.2)%1
                        v=.60-.34*nx+(rng(int(k)*7+r*31).random()-.5)*.26+(n[y,x]-.5)*.3; 
                        if j<.10 or u<.16: v=.10
                        elif u<.34: v+=.16
                        im.p(x,y,ramp('moss',.3+n[y,x]*.6) if n[y,x]>.60 and u<.5 else ramp('stone',v))
    ring(20,14.5,4.6,20,33)
    for y in range(14,27):
        for x in range(32):
            nx,ny=(x-15.5)/15.3,(y-20)/5.6; e=nx*nx+ny*ny; ix,iy=(x-15.5)/11.6,(y-20)/3.6; e2=ix*ix+iy*iy
            if e<=1:
                if e2>1: im.p(x,y,ramp('stone',.84-.22*nx-.16*ny-(.34 if int((math.atan2(ny,nx)+3.2)*3.2)!=int((math.atan2(ny,nx)+3.2)*3.2+.10) else 0)+(n[y,x]-.5)*.24))
                else: im.p(x,y,ramp('water',.10+.34*max(0,iy)+.1*n[y,x]))
    for x,y,c in((10,21,'lila'),(18,22,'mag'),(21,20,'lila'),(14,22,'water')): im.p(x,y,ramp(c,.85))
    im.save(Pp+'well.png')
def rest():
    rg(Pp+'bed',seed=2,over={'wood':'wood','dark':'wood'}); rg(Pp+'bed_sleeping',seed=2)
    rg(Pp+'fence_atlas',seed=4,frame=32,grain='h',amp=.22,vol=.24,lo=.16,hi=.86,over={'wood':'wood','lila':'wood'})
    rg(Pp+'fence_gate_h',seed=5,frame=32,grain='v',amp=.18,vol=.18,lo=.14,hi=.84); rg(Pp+'fence_gate_v',seed=5,frame=32,grain='v',amp=.18,lo=.14,hi=.84)
    rg(Pp+'lectern',seed=6,amp=.2); rg(Pp+'lectern_book',seed=6,amp=.10,vol=.10,hi=.92); rg(Pp+'loose_page',seed=7,amp=.08,vol=.08,hi=.92)
def fauna():
    for n in('owl','owl_fly'):
        a=rg(Fa+n,seed=8,frame=16 if n=='owl' else 32,grain='n',amp=.20,vol=.14,over={'wood':'wood','tan':'gold'},hi=.86); glow_from(a,Fa+n+'_glow.png')
    rg(Fa+'bat',seed=9,frame=16,grain='n',amp=.10,over={'blue':'lila'},hi=.7); rg(Fa+'moth',seed=9,frame=8,grain='n',amp=.1,hi=.95); rg(Fa+'moth_dark',seed=9,frame=8,grain='n',amp=.1)
    rg(Fa+'toad',seed=11,frame=16,grain='n',amp=.22,vol=.22,over={'green':'moss','tan':'moss'},lo=.16,hi=.84)
R['moss']=h('0d151a 142420 1c3428 284630 385a38 4c7042 6a8c50 90ac66')
if __name__=='__main__': campfire(); cauldron(); lamp(); well(); rest(); fauna()
