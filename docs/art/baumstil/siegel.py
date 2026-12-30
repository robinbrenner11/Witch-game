"""Hexensiegel als Zeichen der Hexenstärke: das Emblem vom Einband, das mit der Stärke erwacht.
Sechs Stufen (Zeilen) mit je 12 Bildern (Spalten) à 164x164. Die Scheibe selbst ist 98 breit, der Rest ist Platz für Ringe und Leuchten.
1 stumpf · 2 der Stein erwacht · 3 Runen und acht Spitzen · 4 Magie dringt in die Scheibe · 5 Umlaufringe, Mondsicheln, Lichthof · 6 alles glüht.
Stufe 1-3 stehen still, ab 4 läuft eine nahtlose Schleife. Der Lichthof besteht aus harten Stufen (feste Deckkraft je Band), kein weicher Verlauf.
Aufruf: python docs/art/baumstil/siegel.py [vorschau.png]   schreibt assets/ui/grimoire/seal.png"""
import sys
from buch_export import *
R['patina']=h('140e14 2a1e20 453229 64492f 86643a a8834a c8a566 e4cc94'); N=164; C_=82; F=12; TAU=2*math.pi
R['ritual']=h('1c0c2a 34123e 561650 82206a b02c7c d8509c f48cc8 ffe0f2'); R['glut']=h('5e2440 9c3c50 d07848 f0a850 fccc78 ffe6ac fff6dc ffffff')
RUNEN=['#.#/#.#/###/.#./.#.','.#./###/.#./#.#/#.#','#../##./#.#/##./#..','###/.#./.#./.#./###','#.#/.#./.#./.#./#.#','.#./#.#/###/#.#/.#.','##./#.#/##./#.#/#.#','..#/.##/#.#/.##/..#']
HOF=[('ffb4e0',.92),('ff8fd0',.74),('f06cb8',.54),('e458b1',.34),('d85098',.17)]                # Lichthof von innen nach außen
def ueber(u,o):
    """o (mit Deckkraft) über u legen"""
    a,b=o[...,3:]/255.,u[...,3:]/255.; k=a+b*(1-a); c=(o[...,:3]*a+u[...,:3]*b*(1-a))/np.maximum(k,1e-4); return np.concatenate([np.round(c),np.round(k*255)],-1).astype(np.uint8)
def funke(a,x,y,s,licht='fff6dc',rand='d9a441'):
    for i in range(-s,s+1):
        for u,v in((i,0),(0,i)):
            if 0<=y+v<N and 0<=x+u<N: a[y+v,x+u]=(*hx(licht if i==0 else rand),255)
def bahn(th,ra,rb,t0,t1):
    p=np.linspace(t0,t1,900); return C_+np.cos(p)*ra*math.cos(th)-np.sin(p)*rb*math.sin(th),C_+np.cos(p)*ra*math.sin(th)+np.sin(p)*rb*math.cos(th)
def bogenmaske(th,ra,rb,t0,t1,br):
    m=np.ones((N,N),bool); x,y=bahn(th,ra,rb,t0,t1); m[np.clip(y,0,N-1).astype(int),np.clip(x,0,N-1).astype(int)]=False; return edt(m)<br
def siegel(st,t=0):
    b=Bild(N,N); X,Y=b.x+.5-C_,b.y+.5-C_; D=np.hypot(X,Y); an=np.arctan2(Y,X); mt='patina' if st<2 else 'messing'; hell=(.38,.46,.52,.55,.60,.66)[st]; ph=TAU*t/F; puls=math.sin(ph)
    # Umlaufringe wie an einem Astrolabium: die hintere Hälfte liegt unter der Scheibe, die vordere darüber
    BA=[(math.radians(38),66,25),(math.radians(-38),66,25)] if st>=4 else []; rm='glut' if st==5 else 'messing'
    for th,ra,rb in BA: b.relief(bogenmaske(th,ra,rb,math.pi,TAU,1.05),rm,1,1,.46,.8)
    b.relief(D<49,mt,3,1.1,hell,.9,.12,5); m=D<45; leder(b,m,'nacht',7)
    if st>=3:                                                  # Magie füllt die Scheibe von innen: Spiralnebel in harten Farbstufen
        weit,kraft=((30,.34),(45,.50),(45,.72))[st-3]; k=D<weit; arm=np.sin(an*3+D*.17-ph)*.10+np.sin(an*5-D*.11+ph)*.05
        v=kraft*(1.12-D/weit*(.80 if st<5 else .62))+arm*(1.0 if st<5 else 1.25)+(fbm(N,N,5,31)-.5)*.16+.06; b.set(k,'ritual',np.clip(v,0,.97))
        g=rng(12)
        for i in range((10,22,34)[st-3]):                      # Sternenstaub, funkelt versetzt
            r,a=14+g.random()*(weit-17),g.random()*TAU; x,y=int(C_+math.cos(a)*r),int(C_+math.sin(a)*r); w=math.sin(ph+g.random()*TAU)
            if w>-.2: b.a[y,x]=(*hx('ffe0f2' if w>.5 else 'f48cc8'),255)
    b.dunkel(m&(D>43),(.5,.45,.55)); b.relief(np.abs(D-31)<1.5,mt,1.5,1,hell,.9)
    if st>=2:                                                  # Runen zwischen den Monden
        for i in range(8):
            a=-math.pi/2+(i+.5)*math.pi/4; x0,y0=round(C_+math.cos(a)*38-1.5),round(C_+math.sin(a)*38-2.5); w=math.sin(ph-i*TAU/8)
            fa={2:'b47e38',3:'f08cc0' if w>.3 else 'c2307a',4:'ffe0f2' if w>.1 else 'ff8fd0',5:'ffffff' if w>-.3 else 'ffd0ec'}[st]
            for j,ro in enumerate(RUNEN[i].split('/')):
                for q,c in enumerate(ro):
                    if c=='#': b.a[y0+j,x0+q]=(*hx(fa),255)
                    elif st>=4: b.a[y0+j,x0+q]=(*(b.a[y0+j,x0+q,:3]*.72).astype(int),255)
    voll=(0,2,4,6,8,8)[st]; ordn=[4,0,3,5,2,6,1,7]             # Mondkranz: Neumond oben, Vollmond unten; der volle Mond erwacht zuerst
    for i in range(8):
        a=-math.pi/2+i*math.pi/4; x,y=C_+math.cos(a)*38,C_+math.sin(a)*38; q=np.hypot(b.x+.5-x,b.y+.5-y); s=b.x+.5-x; p=math.cos(i*math.pi/4); wach=i in ordn[:voll]
        b.set(q<6.2,mt,.44 if not wach else .74 if st<5 else .92); b.set(q<5.2,'nacht',.06); l=(q<4.4)&((s>p*4.4) if i<4 else (s<-p*4.4)) if i not in(0,4) else ((q<4.4) if i==4 else (np.abs(q-3.6)<.7)); b.set(l,'bone' if wach else 'nacht',(.92-.05*s if st<5 else .99) if wach else .40)
    gross=st>=4                                                # Stern: erst vier Spitzen, ab Stufe 3 acht, ab 5 größer
    for n_,off,l_,br,ab in((4,math.pi/4,27 if gross else 21,.34 if gross else .40,2),(4,0,(28.5,28.5,28.5,29.5,34,36)[st],.46 if not gross else .40,0)):
        if st<ab: continue
        q_=(an-off+math.pi/n_)%(TAU/n_)-math.pi/n_; quer=np.abs(np.sin(q_))*D; lg=np.cos(q_)*D; s=(quer<(l_-lg)*br)&(lg<l_)&(lg>0); b.relief(s,'messing' if st>1 else mt,5,1.2,hell+(.0 if off else .06),1.0); b.dunkel(s&(quer<.6),(.72,.66,.6))
        if st==5: b.set(s&(quer<.6)&(lg>14),'glut',.95)        # auf der letzten Stufe glüht der Grat
    for i,(th,ra,rb) in enumerate(BA):
        b.relief(bogenmaske(th,ra,rb,0,math.pi,1.05),rm,1,1,.66 if st<5 else .80,.8)
        for k in range(3):                                     # drei kleine Gestirne je Ring; nach einer Schleife steht jedes auf dem Platz des nächsten
            p=(k+(t/F if i==0 else -t/F))*TAU/3+i*.5; x,y=bahn(th,ra,rb,p,p); x,y=x[0],y[0]; vorn=math.sin(p)>0
            if vorn or math.hypot(x-C_,y-C_)>50: q=np.hypot(b.x+.5-x,b.y+.5-y); b.relief(q<3.1,'messing' if st<5 else 'glut',2,1.2,.66,1.); b.set(q<1.3,'mag' if st<5 else 'bone',.9 if st<5 else .99)
    b.relief(D<12.5,mt,4,1.2,hell+.04,1.0); r=9
    if st==0: edel(b,C_,C_,r,'nacht')
    else:
        edel(b,C_,C_,r,'mag'); m=D<r
        if st<3: b.dunkel(m,(.55,.50,.62) if st==1 else (.86,.80,.90))
        else:
            z=(3.0,4.6,6.4)[st-3]+puls*.8; b.set(D<z+1.6,'mag',.86); b.set(D<z,'bone',.99)
            if st>=4: 
                lang=(17,26)[st-4]+(1 if puls>0 else 0)         # Lichtkreuz aus dem Stein, innen zwei Pixel breit
                for i in range(1,lang):
                    for w in((0,1) if i<lang*.6 else (0,)):
                        for u,v in((i,-w),(-i-1,-w),(-w,i),(-w,-i-1)): b.a[C_+v,C_+u]=(*hx('ffffff' if i<lang*.6 else 'ffe0f2'),255)
    if st==3:                                                  # unterbrochener Außenring mit vier Steinen
        b.relief((np.abs(D-54)<1.1)&(np.abs(np.sin(an*4))>.14),mt,1,1,.6,.8)
        for k in range(8):
            r_=54; x,y=C_+math.cos(k*math.pi/4)*r_,C_+math.sin(k*math.pi/4)*r_; q=np.abs(b.x+.5-x)+np.abs(b.y+.5-y)
            if k%2==0: b.relief(q<6,mt,2.6,1.1,.62,.9); edel(b,x,y,2.4,'mag')
            else: b.relief(np.hypot(b.x+.5-x,b.y+.5-y)<2.2,mt,2,1.1,.6,.9)
    if st>=4:                                                  # vier Mondsicheln, Hörner nach außen, dazwischen Dornen
        for k in range(4):
            a=k*math.pi/2; cx,cy=C_+math.cos(a)*56,C_+math.sin(a)*56; q=np.hypot(b.x+.5-cx,b.y+.5-cy); q2=np.hypot(b.x+.5-cx-math.cos(a)*3.8,b.y+.5-cy-math.sin(a)*3.8); b.relief((q<8.6)&(q2>6.6),'messing' if st<5 else 'glut',2.6,1.2,.66,1.0); x,y=cx+math.cos(a)*3,cy+math.sin(a)*3; edel(b,x,y,2.9,'mag'); b.set(np.hypot(b.x+.5-x,b.y+.5-y)<1.2,'bone',.99)
    if st==0: al=b.a[...,3]>0; b.dunkel((np.abs(fbm(N,N,20,4)-.5)<.012)&(D<49)&(D>13),(.55,.5,.55)); b.dunkel((fbm(N,N,9,8)>.62)&al&(D>45),(.72,.80,.76))
    al=b.a[...,3]>0; k=(edt(~al)<1.01)&~al; b.a[k]=(*hx('1a0e21' if st<4 else '54143c' if st==4 else 'c2307a'),255); o=b.a
    if st>=3:                                                  # Lichthof: harte Bänder rund um die Form, atmet mit
        d=edt(o[...,3]==0); g=np.zeros((N,N,4),np.uint8); atem=puls*(.8,1.4,2.0)[st-3]
        RAD={3:(None,None,57,60,63),4:(None,60,65,70,75),5:(59,64,69,74,79)}[st]; welle=np.round(1.2*np.sin(an*8+ph))*(st>3)
        for (c,al_),ra in list(zip(HOF,RAD))[::-1]:
            if ra: g[D<np.minimum(ra+welle+atem,81.5)]=(*hx(c),round(al_*255))
        if st>=4:                                              # feine Strahlen aus der Mitte, werden nach außen spitz
            for i in range(24):
                a=(i+.5)*TAU/24; q=(an-a+math.pi)%TAU-math.pi; l=((72,64) if st==4 else (81.5,74))[i%2]+2*math.sin(ph+i*2.1); s=(np.abs(q)<1)&(np.abs(np.sin(q))*D<np.clip((l-D)*.10,0,(1.3,2.2)[st-4])+.35)&(D<min(l,81.5))&(D>46); g[s]=(*hx('ffe0f2' if st==5 else 'ffb4e0'),(190,235)[st-4])
        saum=(d>0)&(d<=(1.01,1.5,2.3)[st-3]); g[saum]=(*hx('ffe0f2' if st>3 else 'ff9fd8'),(170,215,240)[st-3]); o=ueber(g,o)
        P=[(20,30,3),(142,24,4),(146,136,3),(18,136,4),(30,14,2),(8,60,2),(155,60,2),(154,108,2),(128,152,2),(118,8,2),(36,152,2)][:(3,7,11)[st-3]]
        for i,(x,y,s) in enumerate(P):                         # Funken gehen versetzt an und aus
            w=math.sin(ph+i*2.4); s_=s+1 if w>.7 else s if w>.1 else s-1 if w>-.4 else 0
            if s_: funke(o,x,y,s_,'fff6dc','d9a441' if i%2 else 'e458b1')
    return o
if __name__=='__main__':
    A=np.concatenate([np.concatenate([siegel(s,t if s>=3 else 0) for t in range(F)],1) for s in range(6)],0); spar(A,'seal')
    if len(sys.argv)>1:
        P=Image.new('RGBA',(N*3,N*2),(239,228,204,255))
        for s in range(6): P.alpha_composite(Image.fromarray(A[s*N:s*N+N,3*N:4*N]),(s%3*N,s//3*N))
        P.resize((N*9,N*6),0).save(sys.argv[1])
