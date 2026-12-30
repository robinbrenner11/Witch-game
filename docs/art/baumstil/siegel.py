"""Hexensiegel als Zeichen der Hexenstärke, sechs Stufen je 120x120: das Emblem vom Einband, das mit der Stärke erwacht.
Der Mondkranz füllt sich, der Stern wächst, der Stein beginnt zu leuchten. Nur harte Pixel, keine Halbtransparenz.
Aufruf: python docs/art/baumstil/siegel.py   schreibt assets/ui/grimoire/seal.png (6 Bilder nebeneinander)"""
from buch_export import *
R['patina']=h('140e14 2a1e20 453229 64492f 86643a a8834a c8a566 e4cc94'); N=120; C_=60
def siegel(st):
    b=Bild(N,N); X,Y=b.x+.5-C_,b.y+.5-C_; D=np.hypot(X,Y); an=np.arctan2(Y,X); g=rng(3); mt='patina' if st<2 else 'messing'; hell=(.40,.46,.52,.55,.58,.60)[st]
    if st>=4:                                                  # Strahlenkranz hinter dem Siegel: Gold, abwechselnd lang und kurz
        for n,l,br,o in((16,55 if st<5 else 58,.16,0),):
            q=np.abs((an-o+math.pi/n)%(2*math.pi/n)-math.pi/n); lg=np.where((np.round((an-o)/(2*math.pi/n)).astype(int)%2)==0,l,l-6); m=(np.sin(q)*D<(lg-D)*br)&(D<lg)&(D>44); b.relief(m,mt,2.4,1.1,.60,.9)
    b.relief((D<49),mt,3,1.1,hell,.9,.12,5); m=(D<45); leder(b,m,'nacht',7); b.dunkel(m&(D>43),(.5,.45,.55)); b.relief(np.abs(D-31)<1.5,mt,1.5,1,hell,.9)
    if st>=2:                                                  # Zeichen im Kranz: feine Striche zwischen den Monden
        for i in range(8):
            a=-math.pi/2+(i+.5)*math.pi/4
            for k,(u,v) in enumerate(((-2,0),(0,-2),(0,2),(2,0),(0,0))):
                x,y=C_+math.cos(a)*(38+u)-math.sin(a)*v,C_+math.sin(a)*(38+u)+math.cos(a)*v; b.a[int(y),int(x)]=(*ramp('mag' if st>=4 else mt,.62 if st<5 else .88)[:3],255)
    voll=(0,2,4,6,8,8)[st]; ordn=[4,0,3,5,2,6,1,7]             # Mondkranz: Neumond oben, Vollmond unten; der volle Mond erwacht zuerst
    for i in range(8):
        a=-math.pi/2+i*math.pi/4; x,y=C_+math.cos(a)*38,C_+math.sin(a)*38; q=np.hypot(b.x+.5-x,b.y+.5-y); s=b.x+.5-x; ph=math.cos(i*math.pi/4); wach=i in ordn[:voll]
        b.set(q<6.2,mt,.44 if not wach else .74); b.set(q<5.2,'nacht',.06); l=(q<4.4)&((s>ph*4.4) if i<4 else (s<-ph*4.4)) if i not in(0,4) else ((q<4.4) if i==4 else (np.abs(q-3.6)<.7)); b.set(l,'bone' if wach else 'nacht',(.92-.05*s if st<5 else .99) if wach else .40)
    for n_,off,l_,br,ab in((4,math.pi/4,21,.40,2),(4,0,28.5,.46,0)):     # Stern: erst vier Spitzen, ab Stufe 3 acht
        if st<ab: continue
        q=(an-off+math.pi/n_)%(2*math.pi/n_)-math.pi/n_; quer=np.abs(np.sin(q))*D; lg=np.cos(q)*D; s=(quer<(l_-lg)*br)&(lg<l_)&(lg>0); b.relief(s,mt,5,1.2,hell+(.0 if off else .06),1.0); b.dunkel(s&(quer<.6),(.72,.66,.6))
    b.relief(D<12.5,mt,4,1.2,hell+.04,1.0); r=9
    if st==0: edel(b,C_,C_,r,'nacht'); 
    else: 
        edel(b,C_,C_,r,'mag')
        if st<3: m=D<r; b.dunkel(m,(.55,.50,.62) if st==1 else (.80,.74,.84))
        if st>=4: b.set(D<4.4,'mag',.86); b.set(D<2.6,'bone',.99)
    if st>=3:                                                  # feiner Außenring mit vier Dornen
        b.relief((np.abs(D-52.4)<1.0)&(np.abs(np.sin(an*4))>.12) if st<4 else np.zeros_like(m),mt,1,1,.6,.8)
        for k in range(4): x,y=C_+math.cos(k*math.pi/2)*(52.4),C_+math.sin(k*math.pi/2)*52.4; q=np.abs(b.x+.5-x)+np.abs(b.y+.5-y); b.relief(q<4.6,mt,2.4,1.1,.62,.9); (st>=3) and edel(b,x,y,1.9,'mag')
    if st==5:                                                  # hartes Pixel-Leuchten: Magenta-Saum am Stern, Funken
        al=b.a[...,3]>0; k=(edt(~al)<=1.01)&~al; b.a[k]=(*hx('c2307a'),255); k2=(edt(~al)<=2.3)&~al&~k&((b.x+b.y)%2==0); b.a[k2]=(*hx('ff8fd0'),255)
        for i in range(8):
            a=math.pi/8+i*math.pi/4
            for d,f in((16.5,'ff8fd0'),(18,'c2307a'),(19.5,'c2307a')): b.a[int(C_+math.sin(a)*d),int(C_+math.cos(a)*d)]=(*hx(f),255)
        for x,y,s in((9,14,3),(108,10,3),(112,104,3),(12,108,2),(60,2,2)):
            for i in range(-s,s+1):
                for u,v in((i,0),(0,i)): 0<=y+v<N and 0<=x+u<N and b.a.__setitem__((y+v,x+u),(*hx('fff2cc' if i==0 else 'ffb566' if abs(i)<s else 'd9a441'),255))
    al=b.a[...,3]>0; k=(edt(~al)<1.01)&~al
    if st<5: b.a[k]=(*hx('1a0e21'),255)
    if st==0: ri=(np.abs(fbm(N,N,20,4)-.5)<.012)&(D<49)&(D>13); b.dunkel(ri,(.55,.5,.55)); b.dunkel((fbm(N,N,9,8)>.62)&al&(D>45),(.72,.80,.76))
    return b.a
if __name__=='__main__': spar(np.concatenate([siegel(i) for i in range(6)],1),'seal')
