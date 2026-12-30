"""Skilltree im Grimoire: Ranke mit 10 Stufen, Gabelung auf 5 und 10. Entwurf: python skilltree.py <zielordner>"""
from buch import *
import cairocffi as C
LEIT=dict(herbalism=h('08120e 0e2418 164026 22683a 35954c 5cc468 a4ea8c ecffd8'),brewing=h('180a08 341408 60260c 984412 d06c1c f29a38 fcca70 fff4cc'),wildcraft=h('06141a 0a2a34 104854 1a6e78 2c9c9c 58c8bc 9cecd8 e8fff4'),warding=h('0c0c22 181840 28286c 3e40a0 5c68d0 8a9cf0 bccafc f2f6ff'),bonding=h('1c0814 3c0e24 681a38 9c2c4c d04a64 f07c84 fcb4ac fff0e4'))
for k,v in LEIT.items(): R['L_'+k]=v
def ico(name,n=16):
    """Sinnbild als Lichtkarte: Form in 12-facher Größe zeichnen, mitteln."""
    Q=12; sf=C.ImageSurface(C.FORMAT_ARGB32,n*Q,n*Q); c=C.Context(sf); c.scale(n*Q/16.,n*Q/16.); c.set_line_cap(1); c.set_line_join(1)
    def sh(P,l=1.,zu_=True):
        c.new_path(); c.move_to(*P[0])
        for p in P[1:]: c.curve_to(*p) if len(p)==6 else c.line_to(*p)
        if zu_: c.close_path()
        c.set_source_rgba(l,l,l,1)
    F=lambda P,l=1.: (sh(P,l),c.fill()); ST=lambda P,w,l=1.: (sh(P,l,False),c.set_line_width(w),c.stroke()); K=lambda x,y,r,l=1.: (c.new_path(),c.arc(x,y,r,0,7),c.set_source_rgba(l,l,l,1),c.fill())
    plus=lambda x,y: (ST([(x-2,y),(x+2,y)],1.5,1),ST([(x,y-2),(x,y+2)],1.5,1))
    if name=='ernte':
        F([(8,14),(3,13,1.5,8,2.5,4),(7,5,8.5,9,8,14)],.62); F([(8,14),(8,10,10,8,14,8),(14.5,12,12,14,8,14)],.82); ST([(3.4,5.4),(6,9,7.4,11,8,14)],.7,.3); ST([(13,8.8),(10.4,10,9,12,8,14)],.7,.35); plus(12,3.6)
    elif name=='samen':
        F([(7,15),(1.5,13.5,2,7,7,4.6),(12,7,12.5,13.5,7,15)],.66); F([(6,13),(3.6,11.5,4,8.4,6.4,6.6),(6,9,6,11,6,13)],.95); plus(12.6,3.4)
    elif name=='herz':
        F([(8,15),(-1,9,1,2.6,5,3.2),(7,3.4,8,5,8,6),(8,5,9,3.4,11,3.2),(15,2.6,17,9,8,15)],.62); F([(4,8.6),(2.4,6,3.6,4.4,5.4,4.8),(5,6,4.6,7.4,4,8.6)],.98); ST([(8,14),(8,10,8,8,8,5.6)],1.,.22); ST([(8,10.6),(9.6,9.6,10.6,8.6,11.2,7.2)],.9,.22); F([(8,5.6),(6.6,3,8,1,10.6,.4),(11,3,10,5,8,5.6)],1.)
    elif name=='wurzel':
        ST([(8,.6),(8,3,8,4,8,6)],2.8,.9); ST([(8,5.4),(7,8,4.6,8.6,2.2,12.6)],1.8,.75); ST([(8,5.4),(8.4,9,7.4,11,8,15.2)],1.9,.85); ST([(8,5.4),(9.6,8,11.6,8.6,13.8,12.4)],1.8,.66); ST([(4.6,9.4),(4.8,11.4,5.2,12.6,5,14.4)],1.,.6); ST([(11.4,9.2),(11,11,11.4,12.6,11.2,14.4)],1.,.55); ST([(3,8.4),(1.8,8.6,1.4,9,1,9.4)],.9,.5); ST([(3.2,3.8),(12.8,3.8)],1.,.5)
    elif name=='wucherung':
        ST([(8,15.4),(7,12,2,11,2.6,6.8),(3.2,2.4,10,1.4,12.2,5),(14,8.6,9.6,12,7.4,9.4),(6,7.4,8,5.8,9.4,7)],1.5,.86)
        for x,y,a in((3.2,11.6,2.6),(1.8,6.4,3.6),(4.2,2.6,4.2),(9.6,1.6,5.2),(13.6,6,0),(11.8,10.8,.9)): X,Y=x+math.cos(a)*2.9,y+math.sin(a)*2.9; F([(x,y),(x+math.cos(a-.9)*2.2,y+math.sin(a-.9)*2.2,X,Y,X,Y),(X,Y,x+math.cos(a+.9)*2.2,y+math.sin(a+.9)*2.2,x,y)],.68)
    elif name=='hueterin':
        F([(.8,9.4),(4,4.4,12,4.4,15.2,9.4),(12,14.4,4,14.4,.8,9.4)],.70); K(8,9.4,3.5,.12); F([(8,12.2),(5.8,10.6,6.4,8,8,6.6),(9.6,8,10.2,10.6,8,12.2)],1.); ST([(8,4.8),(8,3,8,2,8,.8)],1.1,.9); ST([(3.8,4.6),(3.2,3.6),(2.8,2.8)],1.,.7); ST([(12.2,4.6),(12.8,3.6),(13.2,2.8)],1.,.7)
    elif name=='mondblut':
        K(7,6.6,6,.86); K(9.6,5.2,5,0.0); c.set_operator(C.OPERATOR_CLEAR); K(9.8,5.2,5); c.set_operator(C.OPERATOR_OVER); F([(11,15.4),(7.6,14.4,8.8,10.6,11,7.6),(13.2,10.6,14.4,14.4,11,15.4)],.62); F([(10.4,13.6),(9.4,12.6,9.8,11.4,10.6,10.2),(10.6,11.4,10.6,12.4,10.4,13.6)],1.)
    elif name=='kuppel':
        ST([(1.4,13.6),(1.4,.4,14.6,.4,14.6,13.6)],1.4,.9); ST([(.6,14.4),(15.4,14.4)],1.3,.7); K(8,10.6,2.7,.62); K(7.2,9.8,.9,1); ST([(8,8),(8,7,8.4,6,9.4,5.6)],1.,.8); F([(8,7.4),(5.6,7.6,4.8,6.2,4.6,5),(6.6,5,7.8,6,8,7.4)],.8)
    elif name=='kessel': F([(2,6),(14,6),(14.6,14.4,1.4,14.4,2,6)],.62); ST([(1.2,6),(14.8,6)],1.6,.95); ST([(5,4),(4,2.6,6,2,5,.6)],1.1,.8); ST([(9,4),(8,2.6,10,2,9,.6)],1.1,.8); K(5.4,9,1.2,.98)
    elif name=='pilz': F([(1,8.4),(1.4,1,14.6,1,15,8.4)],.66); F([(6,8.4),(10,8.4),(9.6,11,10.6,13,11,14.6),(5,14.6),(5.4,13,6.4,11,6,8.4)],.9); K(5,5.4,1.2,1); K(9.6,4.2,1.4,1); K(12,6.8,.8,1)
    elif name=='klinge': F([(8,.6),(10,3),(9.6,10.4),(6.4,10.4),(6,3)],.86); ST([(3.6,11),(12.4,11)],1.8,.66); ST([(8,11.4),(8,15)],1.9,.5); ST([(8,2.4),(8,9.6)],.6,.3)
    elif name=='pfote': K(8,11,3.6,.8); K(3.2,7.4,1.7,.9); K(6.4,4,1.8,.95); K(10,4,1.8,.9); K(13,7.4,1.7,.8)
    elif name=='sudbonus': F([(8,.8),(11,5,13.4,7.6,13.4,10.4),(13.4,13.6,11,15.4,8,15.4),(5,15.4,2.6,13.6,2.6,10.4),(2.6,7.6,5,5,8,.8)],.62); ST([(5,10.4),(5,12.2,6,13.2,7.4,13.4)],1.1,1); ST([(8,8),(8,12)],1.6,1); ST([(6,10),(10,10)],1.6,1)
    elif name=='zwilling':
        for x in(4.6,11.4): F([(x-1,3.6),(x-1,6.4),(x-3.8,9,x-3.8,14.6,x,14.6),(x+3.8,14.6,x+3.8,9,x+1,6.4),(x+1,3.6)],.62 if x<8 else .82); ST([(x-1.6,2.8),(x+1.6,2.8)],1.5,.95); K(x-1.2,11,1,.98)
        ST([(6.8,1.2),(9.2,1.2)],1,.8)
    elif name=='wirksam': F([(6.6,5),(6.6,7.4),(2,13,2.6,15,5,15),(11,15),(13.4,15,14,13,9.4,7.4),(9.4,5)],.62); ST([(5.8,4.6),(10.2,4.6)],1.5,.95); F([(8,7.6),(8.9,10.1),(11.3,10.4),(9.5,11.9),(10,14.2),(8,13),(6,14.2),(6.5,11.9),(4.7,10.4),(7.1,10.1)],1.); ST([(8,.4),(8,2.4)],1.1,.9); ST([(3,2.2),(4.4,3.6)],1.1,.8); ST([(13,2.2),(11.6,3.6)],1.1,.8)
    elif name=='kesselchor':
        F([(2,8),(14,8),(14.6,15.4,1.4,15.4,2,8)],.60); ST([(1.2,8),(14.8,8)],1.6,.95)
        for x,y in((3.4,4.6),(8,2.6),(12.4,4.6)): K(x,y,1.35,.9); ST([(x+1.1,y),(x+1.1,y-3)],.9,.8)
        K(5.4,11,1.1,.98)
    elif name=='geduldfeuer': F([(8,15),(3,15,2.4,10.6,5,7.6),(6.4,6,6.4,4,6,2.4),(9.4,4,10,6.4,9.8,8),(11,7.4,11.2,6.6,11.2,6),(14,10,13,15,8,15)],.62); F([(8,14.6),(5.8,14.4,5.8,11.4,8,9.4),(10.2,11.4,10.2,14.4,8,14.6)],1.); K(12.6,2.6,2,.9); c.set_operator(C.OPERATOR_CLEAR); K(13.6,2,1.7); c.set_operator(C.OPERATOR_OVER)
    elif name=='fluechtig':
        for i in range(8): a_=i*math.pi/4+.2; l_=7.4 if i%2 else 5.6; F([(8+math.cos(a_-.34)*2.6,8.4+math.sin(a_-.34)*2.6),(8+math.cos(a_)*l_,8.4+math.sin(a_)*l_),(8+math.cos(a_+.34)*2.6,8.4+math.sin(a_+.34)*2.6)],.66 if i%2 else .84)
        K(8,8.4,3.2,1.); K(8,8.4,1.4,.45)
    elif name=='nachklang':
        F([(5.4,9),(5.4,3.4,10.6,3.4,10.6,9),(12.4,11.6),(3.6,11.6)],.66); K(8,13,1.5,.95); ST([(8,2),(8,3.6)],1.2,.8); ST([(2.8,4.4),(1.2,6.6,1.2,8.6,2,10.4)],1.1,.75); ST([(13.2,4.4),(14.8,6.6,14.8,8.6,14,10.4)],1.1,.75); ST([(6.6,8.8),(6.6,6.4,7,5.8,7.6,5.4)],.9,1)
    elif name=='korbplus': F([(2.4,8),(13.6,8),(12.4,15),(3.6,15)],.60); ST([(1.6,8),(14.4,8)],1.6,.92); ST([(3.6,7.6),(4,1.4,12,1.4,12.4,7.6)],1.1,.7); ST([(5,10.4),(11,10.4)],.7,.3); ST([(4.8,12.8),(11.2,12.8)],.7,.3); plus(8,5)
    elif name=='sammlerin': F([(2,8.4),(14,8.4),(12.6,15.2),(3.4,15.2)],.58); ST([(1.4,8.4),(14.6,8.4)],1.6,.92); ST([(4.6,10.8),(11.4,10.8)],.7,.3); ST([(4.6,13),(11.4,13)],.7,.3); F([(2.8,7.6),(3,3.4,8.4,3.4,8.6,7.6)],.92); F([(8.6,7.6),(8.2,3.6,10.6,1.6,13.6,1.4),(13.8,4.6,12,7,10.6,7.6)],.74); K(5,5.6,.7,.3)
    elif name=='sucherin': F([(.8,8),(4,3,12,3,15.2,8),(12,13,4,13,.8,8)],.68); K(8,8,3.4,.12); K(8,8,2,1.); K(8.4,8,1,.12); ST([(3,3.2),(2,1.8)],1,.8); ST([(8,2),(8,.4)],1,.9); ST([(13,3.2),(14,1.8)],1,.8)
    elif name=='reich':
        for x,y,q in((5,11.4,.62),(10.6,11.8,.78),(7.8,7.4,.92)): K(x,y,3.2,q); K(x-1,y-1.1,.8,1)
        ST([(7.8,4.6),(8,2.4,9.4,1.2,11,.8)],1.1,.7); F([(8.2,3.4),(5.6,3.6,4,2.6,3,1),(5.8,.6,7.6,1.4,8.2,3.4)],.86)
    elif name=='mondpflueckerin':
        K(10,5,4.4,.92); c.set_operator(C.OPERATOR_CLEAR); K(12.2,3.8,3.9); c.set_operator(C.OPERATOR_OVER); F([(1.4,15),(1.4,11.6,4,10.4,5,11.6),(6.2,9.4,9.4,9.8,9.6,11.8),(12,10.6,14.6,12,14.6,15)],.60); ST([(4,11),(4,8)],1,.9); K(4,7.4,1,1); ST([(7.6,10.4),(7.6,8)],.9,.8)
    elif name=='seitenfinderin': F([(3.2,1),(10,1),(13,4),(13,15),(3.2,15)],.84); F([(10,1),(10,4),(13,4)],.45); ST([(5.2,6),(11,6)],.9,.25); ST([(5.2,8.4),(11,8.4)],.9,.25); ST([(5.2,10.8),(8.6,10.8)],.9,.25); K(11.4,12.2,2.4,1.); K(11.4,12.2,1.2,.3)
    elif name=='pfadfinderin': ST([(8,2),(8,15.4)],1.7,.55); F([(2.6,3),(11.4,3),(13.8,4.9),(11.4,6.8),(2.6,6.8)],.86); F([(13.4,8),(4.8,8),(2.4,9.8),(4.8,11.6),(13.4,11.6)],.66); ST([(4.6,4.9),(10.4,4.9)],.8,.35); ST([(6,9.8),(11.6,9.8)],.8,.3); ST([(4,15.2),(12,15.2)],1.2,.45)
    elif name=='hexenklinge': c.set_operator(C.OPERATOR_OVER); F([(4,9.6),(1.4,3,8,-1,14.4,3.4),(9.6,2.4,6,4.4,6.4,9)],.9); ST([(5.2,8.8),(8,11.4),(10.8,15)],2.2,.55); ST([(3.6,10.2),(7,8.2)],1.6,.78); ST([(4,6.6),(5,2.8,9,1.2,12.4,2.6)],.6,.4)
    elif name=='hexenruferin': ST([(3,15.2),(9.4,6.6)],1.9,.6); F([(11,.4),(12,3.4),(15,4.4),(12,5.4),(11,8.4),(10,5.4),(7,4.4),(10,3.4)],1.); K(4.6,4,1,.8); K(14,10,.9,.75); K(8,1.6,.7,.7)
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(n*Q,n*Q,4).astype(float)/255; al=a[...,3].reshape(n,Q,n,Q).mean((1,3)); l=a[...,0].reshape(n,Q,n,Q).mean((1,3)); return al,np.where(al>0,l/np.maximum(al,1e-6),0)
def itempfad(n):
    """Das Icon, das der Item-Datensatz benutzt (Dateinamen weichen teils ab)."""
    import re; f=ROOT/'data'/'items'/(n+'.tres'); return ROOT/re.search(r'path="res://(assets[^"]*png)"',f.read_text())[1]
def itemicon(n):
    a=np.array(Image.open(itempfad(n)).convert('RGBA')).astype(float)[:16,:16]; al=(a[...,3]>0)*1.; l=(a[...,0]*.35+a[...,1]*.5+a[...,2]*.15)/255; m=al>0; l=(l-l[m].min())/(l[m].max()-l[m].min()+1e-6); return al,.22+.78*l
def bildmale(b,cx,cy,karte,r,art='hell'):
    al,l=karte; n=al.shape[0]; x0,y0=int(cx-n/2),int(cy-n/2)
    for j in range(n):
        for i in range(n):
            if al[j,i]<.42: continue
            v=.40+.60*l[j,i]-.10*(j/n)+(.06 if i<n*.4 else 0)
            if art=='tusche':                                  # Umriss mit Schraffur auf Pergament
                rand=any(not(0<=j+q<n and 0<=i+p<n) or al[j+q,i+p]<.42 for p,q in((1,0),(-1,0),(0,1),(0,-1)))
                if rand or (i+j)%3==0: b.a[y0+j,x0+i]=(*hx('6a5058' if not rand else '4e3446'),255)
            elif art=='welk': b.a[y0+j,x0+i]=ramp('grey',.30+v*.10)
            elif art=='halb': b.a[y0+j,x0+i]=ramp(r,v*.66)
            else: b.a[y0+j,x0+i]=ramp(r,v)
def blass(b,vor,k=.34):
    t=vor[...,:3].astype(float); b.a[...,:3]=(b.a[...,:3]*(1-k)+t*k).astype(np.uint8)
def knoten(b,cx,cy,rad,karte,zustand,r,einzeln=True):
    if zustand=='aus' and einzeln: vor=b.a.copy(); _knoten(b,cx,cy,rad,karte,zustand,r); blass(b,vor); return
    _knoten(b,cx,cy,rad+(1.5 if zustand=='naechste' else 0),karte,zustand,r)
def _knoten(b,cx,cy,rad,karte,zustand,r,blueh=1.):
    """Zustände: zu, naechste, erreicht, geschenk, waehlbar, gewaehlt, aus"""
    D=np.hypot(b.x+.5-cx,b.y+.5-cy); an=np.arctan2(b.y+.5-cy,b.x+.5-cx); g=rng(int(cx*7+cy))
    if zustand=='gewaehlt':                                     # aufgeblüht
        for lage,(n,l,o,v) in enumerate(((8,rad+10*blueh,0,.44),(8,rad+7*blueh,math.pi/8,.62))):
            q=np.abs((an-o+math.pi/n)%(2*math.pi/n)-math.pi/n); m=(D<l*(1-.50*(q/(math.pi/n))**2.2))&(D>rad-3); k=(edt(~m)<1.01)&~m; b.dunkel(k,(.35,.24,.30)) if lage==0 else b.dunkel(k&(D>rad),(.7,.55,.65)); b.set(m,'seide',v+.26*(D-rad)/10-.24*(q/(math.pi/n))+(np.sin(an-2.4)*-.0)-.14*np.clip((b.y-cy)/l,-1,1)); b.set(m&(q<.05),'seide',v-.14)
    if zustand=='waehlbar':                                     # Knospe, die gerade aufgeht: Goldschein und Kelchblätter
        for rr,k in((rad+12,.10),(rad+8,.22)): m=(D<rr+1.2*np.sin(an*10)); t=b.a[m,:3].astype(float); b.a[m,:3]=(t*(1-k)+np.array([244,190,90])*k).astype(np.uint8)
        for i in range(12):
            a=i*math.pi/6; L=(4 if i%2 else 7)
            for t in range(L): X,Y=cx+math.cos(a)*(rad+5+t),cy+math.sin(a)*(rad+5+t); b.a[int(Y),int(X)]=(*hx('d9a441' if t<L-2 else '9c6834'),255)
        n=6; q=np.abs((an-.3+math.pi/n)%(2*math.pi/n)-math.pi/n); m=(D<(rad+5)*(1-.24*(q/(math.pi/n))**2))&(D>rad-2); b.dunkel((edt(~m)<1.01)&~m,(.4,.28,.34)); b.set(m,'seide',.44+.2*(D-rad)/5-.2*q)
    if zustand=='aus':                                          # verwelkt: hängende Blätter
        n=7; q=np.abs((an+math.pi/n)%(2*math.pi/n)-math.pi/n); m=(D<(rad+3+3*np.sin(an))*(1-.4*(q/(math.pi/n))**2))&(D>rad-2); b.dunkel((edt(~m)<1.01)&~m,(.6,.54,.56)); b.set(m,'grey',.74-.2*q+.10*np.clip(-(b.y-cy)/rad,-1,1))
    if zustand=='geschenk':
        for rr,k in((rad+9,.26),(rad+6,.42),(rad+4,.72)): m=(D<rr+.9*np.sin(an*12)); t=b.a[m,:3].astype(float); b.a[m,:3]=(t*(1-k)+np.array([255,196,92])*k).astype(np.uint8)
        b.a[np.abs(D-rad-4)<.75]=(*hx('c07a28'),255); b.a[np.abs(D-rad-3)<.6]=(*hx('fff2cc'),255)
    if zustand=='zu':
        b.dunkel(D<rad,(.93,.89,.86)); w=(fbm(b.w,b.h,7,int(cx))-.5)*1.4; ring=(np.abs(D+w-rad)<.62)&((an*rad/2.6).astype(int)%2==0); b.a[ring]=(*hx('6a5058'),255); bildmale(b,cx,cy,karte,r,'tusche'); return
    m=D<rad; b.dunkel(np.roll(np.roll(D<rad+1.6,2,0),1,1)&~(D<rad+1.6),(.62,.54,.58)); grund=r if zustand!='aus' else 'grey'
    b.set(D<rad+1.7,'grey' if zustand=='aus' else 'messing',(.56 if zustand=='aus' else .60)-.34*((b.x-cx)+(b.y-cy))/(2*rad)+(.0)); b.set(m,grund,(.42 if zustand=='aus' else .03)+.16*np.clip(1-D/rad,0,1)); b.set((np.abs(D-rad+.6)<.6),grund,.10 if zustand!='aus' else .34)
    if zustand in('erreicht','geschenk','gewaehlt','waehlbar'):   # Schein um das Sinnbild
        al=karte[0]; n_=al.shape[0]; s=np.zeros((b.h,b.w)); x0,y0=int(cx-n_/2),int(cy-n_/2); s[y0:y0+n_,x0:x0+n_]=al; s=gf(s,1.7); b.set(m&(s>.16),r,.10+.30*s)
    bildmale(b,cx,cy,karte,r,{'aus':'welk','naechste':'halb'}.get(zustand,'hell'))
    if zustand=='naechste':                                      # eigener Außenring mit vier Spitzen: hier geht es weiter
        b.a[np.abs(D-rad-4)<.8]=(*ramp(r,.42)[:3],255)
        for i in range(4):
            a=i*math.pi/2
            for t in range(4):
                for j in range(-(3-t)//2,(3-t)//2+1): X,Y=cx+math.cos(a)*(rad+4+t)-math.sin(a)*j,cy+math.sin(a)*(rad+4+t)+math.cos(a)*j; b.a[int(Y),int(X)]=(*ramp(r,.42)[:3],255)
    if zustand=='geschenk':                                      # kleine Schleife und Funken
        X,Y=int(cx+rad*.80),int(cy-rad*.86); Z=['.MMM...MMM.','MmmmM.MmmmM','MmmmmGmmmmM','.mmmGGGmmm.','..mmmGmmm..','.mmm.m.mmm.','.mm.....mm.']; b.dunkel(np.hypot((b.x-X)/6.5,(b.y-Y)/4.5)<1,(.45,.30,.38))
        for j,ro in enumerate(Z):
            for i,c in enumerate(ro):
                if c!='.': b.a[Y-3+j,X-5+i]=ramp('seide',.84) if c=='M' else ramp('messing',.8) if c=='G' else ramp('seide',.56)
        for dx,dy in((-rad-5,-rad+1),(rad+7,rad-6),(-rad-2,rad+2)):
            for p,q,c in((0,0,'fff2cc'),(1,0,'d9a441'),(-1,0,'d9a441'),(0,1,'d9a441'),(0,-1,'d9a441')): b.a[int(cy+dy+q),int(cx+dx+p)]=(*hx(c),255)
def kurve(P,n=60):
    P=[np.array(p,float) for p in P]; o=[]
    for i in range(len(P)-1):
        a,p,q,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for t in np.linspace(0,1,n//(len(P)-1)+2,endpoint=False): o.append(.5*(2*p+(q-a)*t+(2*a-5*p+4*q-d)*t*t+(3*p-a-3*q+d)*t**3))
    return o+[P[-1]]
def ranke(b,P,w0,w1,art,seed,*q,**k):
    _ranke(b,P,w0,w1,art,seed,*q,**k)
def _ranke(b,P,w0,w1,art,seed,blaetter=9,bis=1.,r='leaf'):
    """Ranke: gewachsen (grün, mit Tuschekante), welk, oder nur vorgezeichnet."""
    K_=kurve(P,120); g=rng(seed); N=len(K_); n=int(N*bis)
    if bis<1 or art=='skizze':
        for i in range(0 if art=='skizze' else n,N):
            if (i//3)%2==0: x,y=K_[i]; b.a[int(y),int(x)]=(*hx('92745a'),255)
    if art=='skizze' or n<4: return
    im=Img(b.w,b.h); limb(im,[tuple(p) for p in K_[:n]],w0,w1 if bis==1 else max(w1,2),'grey' if art=='welk' else r,seed=seed,streak=4,hi=.70 if art=='welk' else .80)
    k=0
    for i in range(6,n-3,max(5,n//max(1,blaetter))):
        x,y=K_[i]; q=K_[min(i+2,N-1)]; a=math.atan2(q[1]-y,q[0]-x)+(1.15 if k%2 else -1.15)+g.normal(0,.2)+(.5 if art=='welk' else 0); k+=1; l=6+g.random()*4; v=.44+.16*g.random()
        for t in np.arange(1.5,l,.5):
            z=t/l; ww=2.5*math.sin(math.pi*z**.8); X,Y=x+math.cos(a)*t,y+math.sin(a)*t+(z*z*3 if art=='welk' else 0)
            for j in np.arange(-ww,ww+.01,.5): im.p(X-math.sin(a)*j,Y+math.cos(a)*j,ramp('grey' if art=='welk' else r,(v+.20*(j<0)-.18*(abs(j)<.4))*(.95 if art!='welk' else .9)))
        if art!='welk' and k%4==2:                               # Kringel
            for t in range(26): z=t/26; rr=5*(1-z); im.p(x+math.cos(a+z*8)*rr+math.cos(a)*7,y+math.sin(a+z*8)*rr+math.sin(a)*7,ramp(r,.56))
    a=im.a; al=a[...,3]>0; ka=(edt(~al)<1.01)&~al; b.dunkel(np.roll(np.roll(al,3,0),2,1)&~al,(.86,.79,.77)); b.a[ka]=(*hx('4e3a40' if art=='welk' else '14202a'),255); b.a[al]=a[al]
def knopf(b,x,y,t,an=True):
    w=breite(t)+16; m=(b.x>=x)&(b.x<x+w)&(b.y>=y)&(b.y<y+19); b.relief(m,'messing',2,1,.56,.9); m2=(b.x>=x+2)&(b.x<x+w-2)&(b.y>=y+2)&(b.y<y+17); b.set(m2,'bord',.48-.14*((b.y-y)/19.)+(.14*(b.y==y+2))); text(b,x+8,y+2,t,'f0c870'); return w
def balken(b,x,y,w,q,r):
    m=(b.x>=x)&(b.x<x+w)&(b.y>=y)&(b.y<y+7); b.a[m]=(*hx('4e3446'),255); i=(b.x>x)&(b.x<x+w-1)&(b.y>y)&(b.y<y+6); b.set(i,'perg',.42); f=i&(b.x<x+1+(w-2)*q); b.set(f,r,.70-.09*(b.y-y)); b.set(f&(b.y==y+1),r,.90)
STUFEN=[('ernte',None),(None,'seed_moon_chalice'),('samen',None),(None,'crop_blood_rose'),('knospe',None),('ernte',None),(None,'crop_nightshade'),('samen',None),(None,'crop_ghost_fern')]
def baum(b,stufe,wahl,wachstum,geschenke=(),ton='L_herbalism',schwebe=None):
    X0=156; Y=lambda l:300-(l-1)*25; X=lambda l:X0+(0 if l==5 else (11 if l%2 else -11)*(1 if l<5 else .8)); r=ton
    P=[(X0-6,326),(X0+4,316)]+[(X(l),Y(l)) for l in range(1,10)]+[(X0,Y(9)-15)]
    L5,R5=(66,178),(246,178); oben={'a':[(42,96),(98,84)],'b':[(214,84),(270,96)]}; AST={'a':[(X0-1,206),(128,200),(96,196),L5],'b':[(X0+1,206),(184,200),(216,196),R5]}
    aus='b' if wahl=='a' else 'a' if wahl=='b' else None
    IK=dict(a=('herz','wucherung','hueterin'),b=('wurzel','mondblut','kuppel')); vor=b.a.copy()
    for s in sorted('ab',key=lambda q:q!=aus):
        mitte=L5 if s=='a' else R5
        for (ox,oy) in oben[s]: ranke(b,[mitte,(mitte[0]+(ox-mitte[0])*.35,146),(ox,oy+22),(ox,oy)],3,2,'welk' if s==aus else 'skizze',int(ox)+3,5)
        ranke(b,AST[s],4.4,3.2,'welk' if s==aus else ('gruen' if wahl==s else ('gruen' if stufe>=5 else 'skizze')),int(mitte[0]),6)
        if s==aus:
            knoten(b,*mitte,14.5,ico(IK[s][0],20),'aus',r,False)
            for (ox,oy),ic in zip(oben[s],IK[s][1:]): knoten(b,ox,oy,13.5,ico(ic,18),'aus',r,False)
            blass(b,vor)
    ges=len(P)-1; ranke(b,P,8.5,2.6,'gruen',11,24,min(1,(1+stufe+wachstum)/ges+.012))
    for s in(-1,1):                                                # Wurzelfuß
        for k in range(3): ranke(b,[(X0-4+s*2,322),(X0-4+s*(12+k*9),326+k*2),(X0-4+s*(20+k*14),325+k*3)],4-k,1,'gruen',40+k+s,0)
    for l in range(1,10):
        ik=STUFEN[l-1]; ka=ico(ik[0]) if ik[0] and ik[0]!='knospe' else itemicon(ik[1]) if ik[1] else None
        if l==5: 
            D=np.hypot(b.x+.5-X0,b.y+.5-Y(5)); m=D<6.5; b.relief(m,'bark' if stufe>=5 else 'perg',4,1.1,.5,.9); continue
        z='geschenk' if l in geschenke else 'erreicht' if l<=stufe else 'naechste' if l==stufe+1 else 'zu'; knoten(b,X(l),Y(l),10.5,ka,z,r)
        t=str(l); s=1 if X(l)>X0 else -1; text(b,int(X(l)+s*(24 if z in('naechste','geschenk') else 19)-(breite(t) if s<0 else 0)),int(Y(l)-9),t,'zahl' if l<=stufe else 'sepia')
    text(b,X0-breite('5')//2+0,Y(5)-9,'5','f0c870' if stufe>=5 else 'sepia')
    for s,(m,ic,na) in dict(a=(L5,'herz','Wildherz'),b=(R5,'wurzel','Wurzelweise')).items():
        z='gewaehlt' if wahl==s else 'aus' if wahl else 'waehlbar' if stufe>=5 else 'zu'; z!='aus' and knoten(b,*m,14.5,ico(ic,20),z,r); text(b,int(m[0]-breite(na)/2),m[1]+(28 if z!='zu' else 18),na,'spiel' if wahl==s else 'sepia' if wahl else 'text')
    for s,L in dict(a=('wucherung','hueterin'),b=('mondblut','kuppel')).items():
        for (ox,oy),ic in zip(oben[s],L): s!=aus and knoten(b,ox,oy,13.5,ico(ic,18),'zu',r)
    if schwebe: 
        cx,cy,rr=schwebe; D=np.abs(np.hypot(b.x+.5-cx,b.y+.5-cy)-rr)<.8; b.a[D]=(*hx('c2307a'),255)
def kopf(b,stufe,xp,bis,von):
    text(b,30,26,'Kräuterkunde','titel'); t=f'Stufe {stufe}'; text(b,288-breite(t),26,t,'text'); zierlinie(b,30,44,258); balken(b,30,51,150,(xp-von)/(bis-von),'L_herbalism'); t=f'{xp} / {bis}'; text(b,288-breite(t),46,t,'sepia')
def gewachsen(var):
    b=buch(var,'herbalism'); kopf(b,6,742,980,620); baum(b,6,'a',.5,(4,),schwebe=(42,96,17)); x=334
    text(b,x,26,'Hexenpfad','titel'); t='Stufe 10'; text(b,582-breite(t),26,t,'zahl'); zierlinie(b,x,44,248)
    knoten(b,x+24,78,21,ico('wucherung',28),'zu','L_herbalism'); text(b,x+56,60,'Wucherung','text'); text(b,x+56,76,'wächst aus Wildherz','sepia')
    y=text(b,x,112,'Wachstum breitet sich aus.','text',246); text(b,x,y+3,'+15 %','spiel'); text(b,x+52,y+3,'Extra-Ernte','text'); y+=22; text(b,x,y,'Schließt Samenhüterin aus.','sepia'); y+=15; text(b,x,y,'Noch 4 Stufen.','sepia')
    y+=24; zierlinie(b,x,y,248); y+=8; text(b,x,y,'Als Nächstes','titel'); t='Stufe 7'; text(b,582-breite(t),y,t,'zahl'); knoten(b,x+17,y+35,11,itemicon('crop_nightshade'),'naechste','L_herbalism'); text(b,x+42,y+27,'3× Nachtschattensamen','text')
    y+=57; zierlinie(b,x,y,248); y+=8; text(b,x,y,'Geschenk wartet','titel'); t='Stufe 4'; text(b,582-breite(t),y,t,'zahl'); knoten(b,x+17,y+35,11,itemicon('crop_blood_rose'),'geschenk','L_herbalism'); text(b,x+42,y+27,'3× Blutrosensamen','text'); knopf(b,x+182,y+45,'Nehmen')
    return b
def wahlmoment(var):
    b=buch(var,'herbalism'); kopf(b,5,512,620,500); baum(b,5,None,.1,(),schwebe=(66,178,22)); x=334
    text(b,x,26,'Wähle deinen Pfad','titel'); t='Stufe 5'; text(b,582-breite(t),26,t,'zahl'); zierlinie(b,x,44,248)
    knoten(b,x+26,86,21,ico('herz',28),'gewaehlt','L_herbalism'); text(b,x+66,66,'Wildherz','spiel'); text(b,x+66,82,'Deine Beete geben','text'); text(b,x+66,96,'mehr.','text')
    y=126; text(b,x,y,'+15 %','spiel'); text(b,x+52,y,'Extra-Ernte','text'); y+=24; text(b,x,y,'Danach auf Stufe 10','sepia'); y+=30
    for i,(ic,na) in enumerate((('wucherung','Wucherung'),('hueterin','Samenhüterin'))): knoten(b,x+13+i*124,y,11.5,ico(ic),'zu','L_herbalism'); text(b,x+30+i*124,y-9,na,'text')
    y+=26; zierlinie(b,x,y,248); y+=8; knoten(b,x+16,y+18,11.5,ico('wurzel'),'aus','L_herbalism'); text(b,x+40,y+2,'Wurzelweise verwelkt.','text'); text(b,x+40,y+17,'Ändern kostet am Lesepult.','sepia')
    y+=46; w=knopf(b,x+30,y,'Wirklich wählen?'); text(b,x+30+w+10,y+2,'Esc','sepia'); return b
if __name__=='__main__':
    Z=Path(sys.argv[1]); gewachsen('nacht').pil().save(Z/'baum_gewachsen.png'); wahlmoment('nacht').pil().save(Z/'baum_wahl.png')
    b=Bild(640,118); b.a[:]=(*hx('e6d6b8'),255); R_='L_herbalism'
    for i,(z,t) in enumerate((('zu','gesperrt'),('naechste','nächste'),('erreicht','erreicht'),('geschenk','Geschenk'),('waehlbar','wählbar'),('gewaehlt','gewählt'),('aus','verwelkt'))): cx=46+i*91; knoten(b,cx,34,14.5 if i>3 else 11,ico('herz',20) if i>3 else ico('ernte'),z,R_); text(b,cx-breite(t)//2,62,t,'text')
    b.pil().crop((0,0,640,84)).save(Z/'zustaende.png')
    b=Bild(640,60); b.a[:]=(*hx('e6d6b8'),255)
    for i,(k,ic,t) in enumerate((('herbalism','ernte','Kräuter'),('brewing','kessel','Brauen'),('wildcraft','pilz','Wildkunde'),('warding','klinge','Bannkunst'),('bonding','pfote','Bindung'))): knoten(b,28+i*126,28,12,ico(ic),'erreicht','L_'+k); text(b,46+i*126,20,t,'text')
    b.pil().save(Z/'leitfarben.png')
