"""Unterschlupf innen (assets/environment/shelter/shelter_*)."""
from stil import *
S='environment/shelter/shelter_'
R['berryglass']=h('10142a 1a2444 2a3a64 405a88 5c82a8 84aec8 b8d8e0 f0fcff')
def room():
    src=from_alt(S+'room.png'); H_,W_=src.shape[:2]; a=regrain(src,seed=3,grain='v',amp=.24,vol=.05,lo=.10,hi=.74,over={'blue':'berryglass'})
    n=fbm(W_,H_,16,5,sy=3); n2=fbm(W_,H_,3.4,8,sy=1.4); g=rng(2); L=(src[...,0]*.3+src[...,1]*.59+src[...,2]*.11)/255
    for y in range(H_):
        for x in range(W_):
            if not src[y,x,3]: continue
            nx,ny=(x-160)/128.,(y-153)/72.
            if nx*nx+ny*ny<=1 and family(src[y,x])in('wood','red'):       # Boden: Baumscheibe mit Jahresringen
                d=math.sqrt(nx*nx+ny*ny)+(n[y,x]-.5)*.05; ring=.5+.5*math.sin(d*62); v=.46+.15*ring+(n2[y,x]-.5)*.30-.12*d-.05*nx
                if abs(math.sin(math.atan2(ny,nx)*4.5+d*3))<.035*(.4+d): v-=.20
                if L[y,x]<.14: v=.08
                a[y,x]=ramp('wood',v)
    im=Img(W_,H_); im.a=a
    for i in range(26):                                                      # Wurzelranken und Moos an der Balkenkante
        x=36+g.random()*250; y=22+6*math.sin(x*.05)+g.random()*4; l=5+g.random()*16
        for t in range(int(l)):
            X=x+1.2*math.sin(t*.4+i)
            if im.has(X,y+t): im.p(X,y+t,ramp('leaf',.62-.4*t/l)); (t%3==1) and im.p(X+(1 if t%2 else -1),y+t,ramp('leaf',.70-.4*t/l))
    im.save(S+'room.png')
def rest():
    rg(S+'armchair',seed=4,grain='n',amp=.14,vol=.24,hi=.72,over={'blue':'lila'}); rg(S+'books',seed=5,amp=.10,hi=.86); rg(S+'broom',seed=6,grain='v',amp=.22,vol=.2,over={'tan':'gold'})
    a=rg(S+'candles',seed=7,frame=16,grain='n',amp=.10,vol=.14,hi=.94,over={'gold':'flame','flame':'flame'}); glow_from(a,S+'candles_glow.png')
    rg(S+'chest',seed=8,frame=32,amp=.22,vol=.22,hi=.84); rg(S+'doormat',seed=9,grain='n',amp=.26,over={'tan':'wood','gold':'wood'}); rg(S+'firewood',seed=10,grain='n',amp=.2,vol=.26,hi=.92)
    a=rg(S+'jar',seed=11,frame=16,grain='n',amp=.08,vol=.2,over={'blue':'water'},hi=.9); glow_from(a,S+'jar_glow.png')
    rg(S+'rug',seed=12,grain='n',amp=.20,vol=.08,hi=.76); rg(S+'shelf',seed=13,amp=.16,vol=.18,hi=.88,over={'blue':'berryglass'})
    a=rg(S+'stove',seed=14,frame=32,grain='n',amp=.14,vol=.24,over={'blue':'iron','gold':'flame','dark':'iron','wood':'iron'}); glow_from(a,S+'stove_glow.png')
if __name__=='__main__': room(); rest()
