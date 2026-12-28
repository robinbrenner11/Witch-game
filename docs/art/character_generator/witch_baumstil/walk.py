"""Erzeugt witch_idle und witch_walk_* (Aufruf: python walk.py). Jeder Bereich der Hexe hat eine eigene
Bewegung: Hüfte schwingt, Ärmel gehen gegengleich, Haare und Saum kommen etwas später nach."""
from pathlib import Path
import canvas, still
from canvas import *
from still import HEM
from math import sin,cos,pi
canvas.RAMP['dress']=still.RAMP['dress']
sm=lambda y,a,b:(lambda t:t*t*(3-2*t))(min(max((y-a)/(b-a),0),1))
_shape,_fold=R.shape,R.fold
class Q(R):                                   # wie R, verschiebt aber alle Punkte mit der Bewegung des Bereichs
    def __init__(s,kind,w=None): super().__init__(kind); s.w=w or (lambda x,y:(x,y))
    def shape(s,p,l): _shape(s,[s.w(*q) for q in p],l)
    def fold(s,p,*a): _fold(s,[s.w(*q) for q in p],*a)
def bob(k): return [0,0,-1,-1][k%4] if k is not None else 0
def moves(k,view):
    if k is None: idf=lambda x,y:(x,y); return dict(up=idf,hair=idf,sl=idf,sr=idf,sk=idf,far=idf)
    p=2*pi*k/8; b=bob(k); s=sin(p); c=cos(p)
    fall=lambda y:b*(1-sm(y,36,56))
    if view!='side':
        d=1 if view=='front' else -1
        return dict(
          up=lambda x,y:(x,y+b),
          hair=lambda x,y:(x-1.1*sin(p-.8)*sm(y,14,31), y+b),
          sl=lambda x,y:(x-.5*s*sm(y,24,35), y+b-1.0*s*d*sm(y,22,34)),
          sr=lambda x,y:(x-.5*s*sm(y,24,35), y+b+1.0*s*d*sm(y,22,34)),
          sk=lambda x,y:(x+.8*s*sm(y,30,37)*(1-sm(y,40,52))-1.0*sin(p-1.0)*sm(y,46,62), y+fall(y)))
    return dict(
          up=lambda x,y:(x,y+b),
          hair=lambda x,y:(x-(1.0+.7*sin(2*p-.9))*sm(y,13,31), y+b-.5*sm(y,20,31)),
          sl=lambda x,y:(x+2.6*c*sm(y,22,34), y+b-.5*abs(c)*sm(y,26,34)),
          far=lambda x,y:(x-2.6*c*sm(y,22,34), y+b),
          sk=lambda x,y:(x+sm(y,38,62)*((1.5*cos(2*p)+.3) if x>16 else (.9*sin(2*p-.6)-.3)), y+fall(y)),
          )
def P(img,L,w=lambda x,y:(x,y)):
    for x,y,c in L:
        X,Y=w(x+.5,y+.5); X,Y=int(X),int(Y)
        if 0<=X<W and 0<=Y<H: img[Y,X]=(*hx(PAL[c])[0],255)
def paint(view,k):
    m=moves(k,view); order=[]
    # still.py legt die Bereiche in fester Reihenfolge an; so bekommt jeder seine Bewegung
    seq={'front':['hair','up','up','up','hair','sk','sl','sr'],'back':['up','hair','sk','sl','sr']}[view]
    it=iter(seq); still.R=lambda kind:Q(kind,m[next(it)])
    b=bob(k)
    def PP(img,L):
        for e in L:
            x,y,c=e
            if y>=59: w=m['sk']
            elif y>=33 and x<=11: w=m['sl']
            elif y>=33 and x>=23: w=m['sr']
            elif (x<=12 and y<33 and y>13) or (view=='back' and y<35) or (x>=23 and y>13): w=m['hair']
            else: w=m['up']
            P(img,[e],w)
    still.P=PP; still.put=lambda img,rows,pal,ox,oy:put(img,rows,pal,ox,oy+b)
    f=getattr(still,view)
    src=f()
    if k is not None: knee_foot(src,view,k,m)
    return src
def knee_foot(img,view,k,m):
    s=sin(2*pi*k/8)
    lit=lambda x,y,d:img.__setitem__((y,x),(*shift(tuple(img[y,x,:3]),d),255)) if img[y,x,3] else None
    R_=canvas.RAMP['dress']
    def shift(c,d): return R_[min(max(R_.index(c)+d,0),len(R_)-1)] if c in R_ else c
    x0=14 if s>0 else 18            # das Knie, das gerade nach vorn kommt, fängt Licht
    n=2 if abs(s)>.9 else 1 if abs(s)>.5 else 0
    if view=='back': n=min(n,1)
    for y in range(43,54):
        r=1.6 if 45<=y<=50 else .8
        for x in range(x0-2,x0+4):
            if abs(x+.0-x0-.5)<=r and n: lit(x,y,n if abs(x-x0-.5)<1 and 45<=y<=49 else 1)
    if abs(s)>.6 and view=='front':  # Schuhspitze schaut kurz unter dem Saum hervor
        fx=12 if s>0 else 18
        for i,c in enumerate('1oG1'): img[62,fx+i]=(*hx(PAL[c])[0],255)
        for i in (1,2): img[63,fx+i]=(*hx('0e0a14')[0],255)
def side(k=None):
    m=moves(k,'side'); b=bob(k); c=cos(2*pi*(k or 0)/8)
    fa=Q('dress',m['far']); fa.shape([(16,21),(18.4,21.6),(19.6,25),(20.6,29),(22,33.6),(19.4,34.8),(16.6,34),(16,28)],.16); fa.fold([(18.4,23),(19.6,28),(21.2,33.4)],.34,.4,.9,.9)
    sk=Q('dress',m['sk']); sk.shape([(12.2,31),(18.6,31),(20.4,35),(20.4,40),(19.8,46),(20.6,52),(22,57),(24.6,62.9),(14,63),(2.4,62.9),(6.2,59.4),(9.4,54.5),(11.2,49),(11.6,43),(10.4,37)],.40)
    sk.lin(8,42,23,45,[(0,.66,.9),(.4,.50,.7),(.75,.30,.8),(1,.14,.9)]); sk.rad(12.6,37,3.6,.80,.7,1.2)
    for f in [([(17.6,38),(16.8,47),(14.4,55),(9,63)],.10,.5,2.6,.95),([(13,41),(12.4,49),(9.6,56),(4.4,62.6)],.74,.5,1.6,.95),([(14.6,42),(13.8,50),(11.2,57),(6.4,63)],.30,.4,1.3,.9),
              ([(18.8,40),(18.2,49),(17,56),(14.4,63)],.56,.5,2.0,.9),([(19.2,46),(19.4,53),(20.2,58),(21,63)],.18,.4,1.6,.9),([(19.8,48),(20.6,55),(23,62)],.46,.3,1.0,.9)]: sk.fold(*f)
    sk.lin(0,55,0,63,[(0,0,0),(1,.02,.45)])
    bo=Q('dress',m['up']); bo.shape([(14,19),(17,19.4),(19.4,20.4),(20.6,22.6),(19.8,25.2),(18.4,28),(18.6,31),(20,34.8),(15.5,36.6),(10.8,35.6),(12.2,31),(13.2,27),(13.2,22)],.46)
    bo.lin(12,25,21,27,[(0,.62,.9),(.5,.48,.6),(1,.20,.9)]); bo.rad(18.6,21.8,1.8,.84,.85); bo.fold([(20,25),(17,28.6),(13,31)],.2,.5,.9,.8)
    nk=Q('skin',m['up']); nk.shape([(15.4,12),(17.8,12.6),(17.6,15.8),(19,17.6),(19.8,19.8),(18.2,21),(15.6,20.6),(14,19),(14.4,16.6)],.6); nk.lin(14,16,20,20,[(0,.45,.7),(1,.75,.7)]); nk.rad(17,13.8,1.9,0,.9,.7)
    sl=Q('dress',m['sl']); sl.shape([(14.4,20.6),(16.6,20.8),(17.6,24),(17.8,28.4),(19.4,33.6),(17.4,35.4),(13,35.4),(10.6,34),(12.2,29),(13.4,24.4)],.46)
    sl.lin(11,28,19,30,[(0,.80,.9),(.45,.56,.7),(1,.18,.9)]); sl.fold([(15.2,22.4),(14,28),(12.4,33.8)],.88,.4,1.2,.9); sl.fold([(16,24),(15.6,29.4),(15,34.4)],.20,.4,1.3,.95); sl.fold([(16.8,26),(17.2,30),(17.8,34)],.56,.3,1.0,.9)
    fc=Q('skin',m['up']); fc.shape([(15,6.2),(18,5.8),(20,7),(20.2,9),(20.9,10.2),(20.1,11),(20,12.2),(18.8,13.6),(16.8,13.4),(15,11.6)],.7)
    hf=Q('hair',m['hair']); hf.shape([(15.6,1.9),(19.2,2.6),(20.6,5.2),(19.6,6.6),(17.4,6.8),(16.4,9),(16.2,13),(15.6,17),(14.8,22),(14,27),(12.2,30.6),(9.6,31.4),(7.8,29.2),(8.4,25),(7.8,20.6),(9,16),(8.8,11),(10,6),(12.6,2.9)],.36)
    hf.lin(8,6,18,10,[(0,.62,.8),(.55,.40,.6),(1,.14,.9)])
    for f in [([(16,2.4),(12.4,4.8),(10.6,8.6),(10.2,12)],.90,.6,.9,.95),([(9.8,12.4),(10.4,17),(9,21)],.78,.4,1.0,.9),([(9.2,21),(10,25),(9.4,29.4)],.90,.5,.9,.9),
              ([(16.8,3.2),(13.6,6),(12.2,11),(12,17),(10.8,23),(10.8,29.6)],.06,.4,.9,.95),([(17.6,3),(15.2,6),(13.8,11),(13.6,17),(12.6,23),(12.2,29)],.66,.4,.9,.9),
              ([(18,4),(15.8,7.4),(15,12),(14.8,17),(13.8,23)],.10,.3,.8,.9),([(17.4,2.6),(19.4,3.8),(19.8,5.4)],.50,.4,.6,.9)]: hf.fold(*f)
    img,_=compose([fa,sk,bo,nk,sl,fc,hf])
    up=m['up']; ha=m['hair']; S=m['sl']
    P(img,[(18,7,'e'),(19,7,'d'),(17,8,'c'),(18,8,'0'),(19,8,'0'),(17,9,'c'),(18,9,'M'),(19,9,'P'),(20,9,'d'),(17,10,'c'),(18,10,'d'),(19,10,'e'),(20,10,'e'),
           (17,11,'b'),(18,11,'d'),(19,11,'l'),(17,12,'b'),(18,12,'c'),(19,12,'d'),(18,13,'b')],up)
    P(img,[(16,4,'o'),(17,4,'G'),(18,5,'Y'),(19,5,'W'),(20,4,'G'),(19,6,'M')],up)
    P(img,[(16,11,'Y'),(16,12,'o'),(16,13,'m')],up)
    P(img,[(16,17,'o'),(17,17,'G'),(18,17,'Y'),(18,18,'M'),(18,19,'m'),(16,19,'G'),(19,20,'M'),(20,21,'m')],up)
    P(img,[(9,14,'Y'),(12,9,'G'),(11,19,'G'),(8,23,'Y'),(13,25,'o'),(10,28,'G')],ha)
    if k is not None and c<.3: P(img,[(17,33,'o'),(18,33,'G'),(19,32,'o')],up)
    if k is not None and c<-.3: P(img,[(18,34,'g'),(19,34,'o'),(20,34,'g'),(21,33,'o'),(18,35,'0'),(19,35,'0'),(20,35,'0'),(19,36,'m')],m['far'])
    P(img,[(10,33,'o'),(11,34,'G'),(12,34,'Y'),(13,35,'G'),(14,35,'o'),(15,35,'G'),(16,35,'o'),(17,34,'G'),(18,33,'g')],S)
    P(img,[(14,36,'1'),(15,36,'0'),(16,36,'0'),(17,35,'0'),(14,37,'0'),(15,37,'0'),(16,37,'m'),(15,38,'M')],S)
    P(img,[(5,61,'o'),(8,61,'G'),(11,61,'g'),(16,61,'g'),(19,61,'o'),(22,61,'g'),(9,59,'m'),(20,59,'v')],m['sk'])
    if k is not None and cos(4*pi*k/8)>.6:     # Schuhspitze beim Aufsetzen
        for i,ch in enumerate('1oG1'): img[62,24+i]=(*hx(PAL[ch])[0],255)
    return img
def sheet(fr): return np.concatenate(fr,1)
if __name__=='__main__':
    out=Path(__file__).resolve().parents[4]/'assets'/'characters'
    sheets={'witch_idle':[paint('front',None),paint('back',None),side()],
            'witch_walk_down':[paint('front',k) for k in range(8)],
            'witch_walk_up':[paint('back',k) for k in range(8)],
            'witch_walk_side':[side(k) for k in range(8)]}
    for name,frames in sheets.items(): Image.fromarray(sheet(frames),'RGBA').save(out/f'{name}.png')
