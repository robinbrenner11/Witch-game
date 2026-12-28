"""Aktionen der Hexe (witch_pour/harvest/drink/snap_<richtung>): Körper wie im Stand, der rechte Arm nimmt Posen ein.
Orb-Startpunkt beim Ausgießen (Frame 3) wie in docs/ASSETS.md. Aufruf: python actions.py"""
import math
import walk, still, canvas
from walk import *
OUT=Path(__file__).resolve().parents[4]/'assets'/'characters'
G=lambda c:(*hx(c)[0],255)
def body(view,dy=0,tilt=0):
    fall=lambda y:dy*(1-sm(y,36,56)); up=lambda x,y:(x+tilt*(1-sm(y,8,24)),y+dy); far=lambda x,y:(x+200,y)
    m=dict(up=up,hair=lambda x,y:(x+tilt*(1-sm(y,8,30)),y+dy),sl=lambda x,y:(x,y+dy),sr=far,far=lambda x,y:(x,y+dy),sk=lambda x,y:(x,y+fall(y)))
    if view=='side': m['sl']=far
    a,b,c=walk.moves,walk.bob,walk.knee_foot; walk.moves=lambda k,v:m; walk.bob=lambda k:dy; walk.knee_foot=lambda *q:None
    try: return side(None) if view=='side' else paint(view,None)
    finally: walk.moves,walk.bob,walk.knee_foot=a,b,c
def arm(sh,hand,view,flask=False,openhand=False):
    (x0,y0),(x2,y2)=sh,hand; lift=y2<y0+6; ex,ey=(x0+x2)/2+(1.2 if view!='side' else .2),(y0+y2)/2+(3.4 if not lift else 4.2)
    L=math.dist((ex,ey),(x2,y2)) or 1; ux,uy=(x2-ex)/L,(y2-ey)/L; wx,wy=x2-ux*2.6,y2-uy*2.6; nx,ny=-uy,ux
    a=R('dress'); w0,w1,w2=1.9,2.1,2.9; droop=2.6 if abs(ux)>.35 or lift else 1.0
    a.shape([(x0-w0,y0-.4),(x0+w0*.6,y0-1.6),(ex+w1,ey-1.6),(wx+nx*w2*(-1 if ny>0 else 1),wy+ny*w2*(-1 if ny>0 else 1)),(wx-ux*.6,wy+droop+1.4),(ex-w1*.4,ey+w1+droop*.7),(x0-w0,y0+4.5)],.44 if view!='back' else .38)
    a.lin(min(x0,x2)-2,min(y0,y2)-2,max(x0,x2)+3,max(y0,y2)+5,[(0,.86,.8),(.5,.52,.6),(1,.14,.9)])
    a.fold([(x0-.4,y0+.6),(ex-.4,ey-.6),(wx,wy-1)],.80,.5,.9,.8); a.fold([(x0,y0+3),(ex,ey+1.6),(wx-ux,wy+droop*.7)],.14,.4,1.0,.9)
    img,_=compose([a]); put_=lambda x,y,c:img.__setitem__((int(y),int(x)),G(c)) if 0<=int(x)<W and 0<=int(y)<H else None
    for t in np.linspace(-1,1,9):                         # Goldsaum quer über das Ärmelende
        X,Y=wx+nx*t*2.4,wy+ny*t*2.4+(droop*.5 if t*ny>0 else 0); put_(X,Y,['9c6834','d9a441','f4cc78','d9a441','9c6834'][int((t+1)*2.2)%5])
    hxs=[(0,0,'181224'),(ux,uy,'0e0a14'),(ux+nx*.9,uy+ny*.9,'181224'),(ux-nx*.9,uy-ny*.9,'0e0a14'),(ux*2,uy*2,'0e0a14'),(ux*2+nx,uy*2+ny,'0e0a14'),(ux*2-nx,uy*2-ny,'0e0a14')]
    for dx,dy,c in hxs: put_(x2+dx-ux,y2+dy-uy,c)
    sp=1.5 if openhand else .9
    for q,c in((1,'e458b1'),(-1,'c2307a'),(0,'c2307a')): put_(x2+ux*2+nx*q*sp,y2+uy*2+ny*q*sp,c)
    if flask:
        fx,fy=int(x2+(0 if view=='side' else 0)),int(y2-3)
        for j,row in enumerate(['.w.','.o.','bBb','BCB','bBb']):
            for i,ch in enumerate(row):
                if ch!='.': put_(fx+i-1,fy-3+j,{'w':'9c6834','o':'d9a441','b':'283470','B':'4256a4','C':'d0e0fc'}[ch])
    return img
def merge(b,a,behind=False):
    o=b.copy(); m=(a[...,3]>0)&((b[...,3]==0) if behind else True); o[m]=a[m]; return o
def spark(img,x,y,big):
    for dx,dy,c in(((0,0,'fff6dc'),(1,0,'f48cc8'),(-1,0,'f48cc8'),(0,1,'f48cc8'),(0,-1,'f48cc8'),(2,0,'c2307a'),(-2,0,'c2307a'),(0,2,'c2307a'),(0,-2,'c2307a')) if big==2 else ((0,0,'ffd2ec'),(1,0,'e458b1'),(-1,0,'e458b1'),(0,1,'e458b1'),(0,-1,'e458b1')) if big else ((0,0,'e458b1'),)):
        X,Y=int(x+dx),int(y+dy)
        if 0<=X<W and 0<=Y<H: img[Y,X]=G(c)
A={ # Richtung: [(dy, Hand, Funken, Fläschchen, offene Hand, Kopfneigung)]
 'pour':dict(front=[(0,(26,33),0),(1,(27,32),1),(1,(27,31),2),(1,(27,31),1),(0,(27,34),0)],back=[(0,(26,28),0),(0,(27,23),1),(0,(27,21),2),(0,(27,23),1),(0,(27,30),0)],side=[(0,(23,29),0),(1,(26,28),1),(1,(27,27),2),(1,(26,28),1),(0,(23,31),0)]),
 'harvest':dict(front=[(2,(27,42),0),(4,(27,45),0),(2,(27,40),0),(-1,(27,30),0,0,1)],back=[(2,(27,42),0),(4,(27,45),0),(2,(27,40),0),(-1,(27,30),0,0,1)],side=[(2,(24,41),0),(4,(25,45),0),(2,(24,39),0),(-1,(25,29),0,0,1)]),
 'drink':dict(front=[(0,(22,28),0,1),(0,(19,16),0,1),(-1,(19,14),0,1),(0,(23,23),0,1),(0,(26,31),0,1)],back=[(0,(26,25),0),(0,(25,16),0),(-1,(25,15),0),(0,(27,24),0),(0,(27,31),0)],side=[(0,(22,28),0,1),(0,(23,16),0,1),(-1,(23,14),0,1),(0,(24,23),0,1),(0,(24,30),0,1)]),
 'snap':dict(front=[(0,(27,20),0),(0,(28,17),2),(0,(28,18),1),(0,(27,32),0)],back=[(0,(27,20),0),(0,(28,17),2),(0,(28,18),1),(0,(27,32),0)],side=[(0,(24,20),0),(0,(25,17),2),(0,(25,18),1),(0,(24,32),0)])}
if __name__=='__main__':
    for act,V in A.items():
        for view,F in V.items():
            out=[]
            for i,f in enumerate(F):
                dy,hand,sp,fl,op=(*f,0,0)[:5]; tilt=-1 if act=='drink' and i==2 and view=='side' else 0
                b=body(view,dy,tilt); sh=(16.6,22+dy) if view=='side' else (22.4,21.6+dy); a=arm(sh,hand,view,fl,op); im=merge(b,a,view=='back')
                if sp:
                    ux=1; S=[(hand[0]+2,hand[1]-3,sp),(hand[0]+4 if hand[0]<27 else hand[0]+1,hand[1]-6,1 if sp==2 else 0)]+([(hand[0]-1,hand[1]-5,0)] if sp==1 else [(hand[0]+3,hand[1]+1,1)])
                    for x,y,s in S: spark(im,min(x,29),y,s)
                out.append(im)
            Image.fromarray(np.concatenate(out,1),'RGBA').save(OUT/f"witch_{act}_{dict(front='down',back='up',side='side')[view]}.png")
