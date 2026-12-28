"""Icons (16x16), Buch-Icons, Kessel im Brau-Fenster. Eigene Vorlagen (Pflanzen, Digitalis) bekommen nur weichere Umrisse."""
from stil import *
I='items/'
def save(im,n): im.save(I+n+'.png')
def potion(n,r,shape='round',spark=None,cork='wood'):
    im=Img(16,16); cy=10.4; rx,ry=(5.4,4.8) if shape=='round' else (4.6,4.9) if shape=='dia' else (3.2,6.2)
    top=4 if shape!='tall' else 3
    for y in range(16):
        for x in range(16):
            nx,ny=(x+.5-8)/rx,(y+.5-cy)/ry; e=nx*nx+ny*ny if shape=='round' else (abs(nx)+abs(ny))*.86 if shape=='dia' else max(abs(nx),abs(ny)**3)
            neck=abs(x+.5-8)<=1.6 and top<=y<=cy-ry+2
            if e<=1:
                liq=y>cy-ry*.35; v=.62-.26*nx-.20*ny*.5+(.12 if y==int(cy-ry*.35)+1 else 0); 
                if e>.72: v=.20 if nx>-.1 or ny>.2 else .50
                im.p(x,y,ramp(r,v) if liq else ramp('slateg',.44-.18*nx-(.2 if e>.72 and nx>0 else 0)))
            elif neck: im.p(x,y,ramp('slateg',.66-.20*(x-6)))
    for x in range(6,10): im.p(x,top,ramp('gold',.80-.12*(x-6)))
    for y in(top-3,top-2,top-1):
        for x in(7,8): y>=0 and im.p(x,y,ramp(cork,.74-.2*(x-7)-.08*(y-top+3)))
    im.p(5 if shape!='tall' else 6,int(cy)-1,ramp(r,.99)); im.p(5 if shape!='tall' else 6,int(cy),ramp(r,.92)); im.p(10,int(cy)+2,ramp(r,.7))
    if spark:
        for x,y in spark: im.p(x,y,ramp(r,.96)); im.p(x+1,y,ramp(r,.6))
    save(im,'potion_'+n)
R['slateg']=h('12162a 1e2440 303a5c 485678 687a98 90a2b8 bccad4 eef6f8')
R['sludge']=h('140f12 281a18 402a22 5c3e2e 7a563c 987252 b89470 d8bc98'); R['ember']=R['flame']; R['dusk']=h('0e0c20 1c1840 2e2662 443a86 625aa6 8a84c4 b8b4e0 e8e6fa'); R['thorn']=h('10160e 20300e 384e14 567020 789434 a0b852 c8d880 eef4bc')
R['moonl']=h('1c2440 34406c 5668a0 8498c8 b0c0e0 d4e0f0 f0f6fc ffffff')
def potions():
    for n,r,s,k in(('cleansing_mist','moonl','round',[(2,3),(12,2)]),('dusk','dusk','round',None),('ember_bomb','flame','round',[(3,3),(12,4)]),('endless_night','dusk','dia',[(3,4),(12,3)]),('growth','green','round',None),('liquid_moonlight','moonl','tall',[(3,5),(12,4)]),
        ('mending','red','round',None),('mending_strong','red','dia',[(3,3),(12,4)]),('moon_harvest','thorn','round',[(3,4),(12,3)]),('sludge','sludge','round',None),('thorn_mist','thorn','round',None),('will_o_wisp','moonl','dia',[(12,2),(3,5)]),('will_o_wisp_bright','green','dia',[(12,2),(3,4),(13,6)])): potion(n,r,s,k)
def pouch(n,r,emblem):
    im=Img(16,16); nn=fbm(16,16,3,7)
    for y in range(16):
        for x in range(16):
            nx,ny=(x+.5-8)/6.2,(y+.5-10.2)/5.4; e=abs(nx)**2.3+abs(ny)**2.3
            if e<=1: v=.62-.26*nx-.18*ny+(nn[y,x]-.5)*.3; im.p(x,y,ramp('thatchb',.16 if e>.8 and (nx>0 or ny>.3) else v))
    for x in range(5,12): im.p(x,4,ramp(r,.75-.08*(x-5))); im.p(x,5,ramp(r,.45-.05*(x-5)))
    for x,y,v in((4,2,.6),(5,1,.8),(6,2,.7),(7,1,.85),(8,2,.62),(9,1,.7),(10,2,.5),(11,1,.45),(5,3,.6),(6,3,.65),(7,3,.55),(8,3,.5),(9,3,.45),(10,3,.35),(5,2,.7),(7,2,.6),(9,2,.5)): im.p(x,y,ramp('thatchb',v))
    im.p(12,5,ramp(r,.7)); im.p(12,6,ramp(r,.6)); im.p(13,7,ramp(r,.5))
    for j,row in enumerate(emblem):
        for i,ch in enumerate(row):
            if ch!='.': c,v=EM[ch]; im.p(6+i-1,8+j-1,ramp(c,v))
    save(im,'seed_'+n)
R['thatchb']=h('2a1c1a 463028 64483a 84644c a48462 c0a47e d8c4a0 f0e4c8')
EM={'r':('red',.62),'R':('red',.82),'g':('leaf',.62),'l':('lila',.75),'L':('lila',.95),'o':('flame',.62),'O':('flame',.85),'b':('wood',.5),'B':('wood',.75),'m':('mag',.62),'M':('mag',.85),'w':('bone',.95),'d':('dusk',.45),'D':('dusk',.65)}
def seeds():
    pouch('blood_rose','red',['.RR..','RrRr.','rRrr.','.rrg.','..g..','.gg..']); pouch('ghost_fern','lila',['..w..','.LwL.','L.w.L','.LwL.','..l..','..l..']); pouch('lantern_berry','flame',['..g..','.OO..','OwOo.','OOoo.','.oo..','.....'])
    pouch('mandrake','leaf',['.g.g.','..g..','.BBb.','BbBb.','.Bb..','.b.b.']); pouch('moon_chalice','mag',['M.w.M','.MwM.','.mwm.','..m..','..O..','.gOg.']); pouch('nightshade','dusk',['..g..','.DDd.','DwDd.','DDdd.','.dd..','..r..'])
def crops():
    for n in('blood_rose','ghost_fern','lantern_berry','mandrake','moon_chalice','nightshade'): soften(I+f'crop_{n}.png')
def finds():
    A=lambda n:np.array(Image.open(ASSETS/n).convert('RGBA'))
    def paste(src,box,n,dx=0,dy=0):
        im=Img(16,16); s=src[box[1]:box[3],box[0]:box[2]]
        for y in range(min(16,s.shape[0])):
            for x in range(min(16,s.shape[1])):
                if s[y,x,3]: im.p(x+dx,y+dy,tuple(s[y,x]))
        save(im,n)
    E='environment/forage/'; paste(A(E+'forage_feather.png'),(0,0,16,16),'forage_feather'); paste(A(E+'forage_crystal.png'),(2,3,18,19),'forage_crystal'); paste(A(E+'forage_bloom_bud.png'),(2,0,18,16),'bloom_bud')
    im=Img(16,16); from natur import cap; cap(im,None,8,14,6,'red',1,stem=5); save(im,'forage_mushroom')
    im=Img(16,16); g=rng(2)
    for x,y in((5,6),(10,5),(3,10),(8,9),(12,9),(6,13),(10,13)):
        for dy in range(-2,3):
            for dx in range(-2,3):
                e=(dx*dx+dy*dy)/5.2
                if e<=1: im.p(x+dx,y+dy,ramp('berryi',.56-.13*dx-.14*dy-(.2 if e>.7 and dx+dy>1 else 0)))
        im.p(x-1,y-1,ramp('berryi',.98))
    for x,y in((7,2),(8,1),(9,2),(6,3),(10,2),(11,1)): im.p(x,y,ramp('leaf',.7))
    save(im,'forage_berries')
    im=Img(16,16)
    for _ in range(170):
        a=g.random()*6.28; d=math.sqrt(g.random()); x,y=8+math.cos(a)*d*6.6,9+math.sin(a)*d*5; im.p(x,y,ramp('green',.50-.05*(x-8)-.06*(y-9)+g.normal(0,.08)))
    for x,y in((4,6),(7,4),(10,5),(12,8),(6,8),(9,7)): im.p(x,y,ramp('green',.97)); im.p(x,y+1,ramp('green',.7))
    save(im,'forage_moss')
    im=Img(16,16)                                                       # Mondwasser: bauchiges Fläschchen mit Mond
    for y in range(16):
        for x in range(16):
            nx,ny=(x+.5-8)/6,(y+.5-9.6)/5.6; e=nx*nx+ny*ny
            if e<=1: im.p(x,y,ramp('water',(.22 if nx>0 or ny>.2 else .60) if e>.74 else .62-.22*nx-.1*ny+(.1 if (x+y*2)%7==0 else 0)))
    for x in range(6,10): im.p(x,3,ramp('gold',.8-.1*(x-6))); im.p(x,4,ramp('slateg',.6-.1*(x-6))); 7<=x<=8 and (im.p(x,2,ramp('wood',.7)),im.p(x,1,ramp('wood',.8)))
    for dx,dy in((1,-3),(0,-2),(-1,-1),(-1,0),(-1,1),(0,2),(1,3),(0,-1),(0,0),(0,1)): im.p(8+dx,10+dy,ramp('bone',.95))
    im.p(5,7,ramp('water',.99)); save(im,'moon_water')
    im=Img(16,16); im.a=A(E+'forage_swamp_light.png')[3:19,3:19].copy(); im.a[15:]=0; save(im,'swamp_light')
    im=Img(16,16); n=fbm(16,16,1.8,4,sy=7)
    for y in range(1,15):
        for x in range(3,13):
            q=(x-7.5+.8*math.sin(y*.5))/4.4
            if abs(q)<=1 and not(y in(1,14) and (x*3)%5<2): im.p(x,y,ramp('bark',.60-.30*q+(n[y,x]-.5)*.8-(.25 if abs(q)>.86 else 0)))
    for y in(4,5,6): im.p(5,y,ramp('leaf',.65))
    for t in range(16): im.p(3+t*.64,9+math.sin(t*.5),ramp('gold',.62)) if t<15 else None
    save(im,'willow_bark')
R['berryi']=h('0c0e24 161c44 283470 4256a4 6a86d0 9cb8ec d0e0fc ffffff')
def book():
    B='ui/book_icons/'
    for n,(x,y) in dict(watchman=(12,2),wren=(12,1),mother_moss=(12,20),gnarl=(13,20),ugo=(12,32)).items():
        s=np.array(Image.open(ASSETS/f'characters/npcs/{n}.png').convert('RGBA')); im=Img(16,16); im.a=s[y:y+16,x:x+16].copy(); im.save(B+n+'.png')
    b=np.array(Image.open(ASSETS/'characters/enemies/beetle.png').convert('RGBA')); g=np.array(Image.open(ASSETS/'characters/enemies/beetle_glow.png').convert('RGBA'))
    for j,n in enumerate(('blight_beetle','blight_beetle_horned')):
        im=Img(16,16); s=b[34*j:34*j+34,:28].copy(); q=g[34*j:34*j+34,:28]; s[q[...,3]>0]=q[q[...,3]>0]; im.a=s[(12 if j==0 else 9):(28 if j==0 else 25),6:22].copy(); im.save(B+n+'.png')
    a=np.array(Image.open(ASSETS/'characters/enemies/bloom_heart.png').convert('RGBA'))[:,:88].copy(); q=np.array(Image.open(ASSETS/'characters/enemies/bloom_heart_glow.png').convert('RGBA'))[:,88*3:88*4]; a[q[...,3]>0]=q[q[...,3]>0]
    im=Img(16,16); P=Image.fromarray(a,'RGBA').crop((20,12,68,60)); s=np.array(P)
    for y in range(16):
        for x in range(16):
            c=s[y*3:y*3+3,x*3:x*3+3].reshape(-1,4); c=c[c[:,3]>0]
            if len(c)>=5: im.p(x,y,tuple(c[np.argsort(c[:,:3].sum(1))[len(c)*2//3]]))
    im.save(B+'bloom_heart.png')
def soften(n):
    """Kleine Anpassung an Robins eigenen Vorlagen: harter schwarzer Außenumriss wird zum dunklen Ton der Nachbarfarbe."""
    a=from_alt(n); al=a[...,3]>0; p=np.pad(al,1); L=(a[...,0]*.3+a[...,1]*.59+a[...,2]*.11); o=a.copy(); H_,W_=al.shape
    for y,x in zip(*np.where(al&(L<34))):
        if p[y,x+1]&p[y+2,x+1]&p[y+1,x]&p[y+1,x+2]: continue
        N_=[a[j,i,:3].astype(float) for j in range(max(0,y-1),min(H_,y+2)) for i in range(max(0,x-1),min(W_,x+2)) if al[j,i] and L[j,i]>=34]
        if N_: c=np.mean(N_,0)*(.44 if not p[y,x+1] or not p[y+1,x] else .30); o[y,x,:3]=np.clip(c+np.array([4,2,9]),0,255)
    put(o,n)
def own():
    for n in('blood_rose','ghost_fern','lantern_berry','mandrake','moon_chalice','nightshade'): soften(f'plants/{n}_stages.png')
    for n in('idle','attack'): soften(f'items/digitalis/digitalis_{n}.png')
def sickle():
    """Sichel-Form im Spiel: Robins Stab, dazu die helle Klinge aus dem Buchbild. 3 Bilder: ruhig, Hieb, Ausholen."""
    st=np.array(Image.open(ASSETS/'items/digitalis/digitalis_idle.png').convert('RGBA')); w=st.shape[1]//4; st=st[:,:w]; H_=st.shape[0]; ys,xs=np.where(st[...,3]>0)
    top=ys.min(); hx_=int(np.median(xs[ys>H_-8])); O=Img(44*3,H_+6)
    for f in range(3):
        im=Img(44,H_+6)
        for y in range(H_):
            for x in range(w):
                if st[y,x,3]: im.p(x-hx_+16,y+6,tuple(st[y,x]))
        for q in np.linspace(0,1,260):                                # Klinge: Bogen, der zur Spitze hin schmaler wird
            an=math.radians(-100+128*q); cx,cy=18+20*math.cos(an),26.5+18.5*math.sin(an); w_=6.4*(1-q)**.62*(.72+.28*min(1,q*6))
            for j in np.arange(0,w_+.01,.4):
                x,y=cx-math.cos(an)*j,cy-math.sin(an)*j; v=.92-.34*q-(.16 if j<.7 else 0)+(.14 if f==1 else 0)
                im.p(x,y,ramp('mag',(.62,.9,.98)[f]) if j>w_-1.05 and q<.97 else ramp('bone',min(1,v)))
        for x,y,v in((14,8,.5),(15,7,.8),(16,7,.95),(17,8,.7),(15,8,.9),(16,8,.75),(15,9,.6),(16,9,.5)): im.p(x,y,ramp('gold',v))
        im.p(15,8,ramp('mag',.95)); im.p(16,8,ramp('mag',.7)); O.over(im,44*f,0)
    p=ASSETS/'items/digitalis/digitalis_sickle.png'; O.pil().save(p); print('sichel',O.pil().size,'Fuß x=16')
def ui():
    for n,r in(('brew_cauldron','green'),('brew_cauldron_ready','mag')):
        im=Img(56,36); nn=fbm(56,36,5,5); old=from_alt(f'ui/{n}.png')
        for y in range(36):
            for x in range(56):
                nx,ny=(x+.5-28)/26,(y+.5-15)/17.5; e=abs(nx)**2.3+abs(ny)**2.3
                if e<=1 and y>7: nz=math.sqrt(1-e); im.p(x,y,ramp('iron',.10+.60*max(0,-.5*nx-.45*ny+.45*nz)+(nn[y,x]-.5)*.22+(.16 if nx>.8 else 0)))
                nx,ny=(x+.5-28)/27.4,(y+.5-7.4)/6.6; e=nx*nx+ny*ny
                if e<=1: im.p(x,y,ramp('iron',.80 if ny<-.4 or nx<-.8 else .36))
                nx,ny=(x+.5-28)/24,(y+.5-7.4)/4.6; e=nx*nx+ny*ny
                if e<=1: im.p(x,y,ramp(r,.62-.2*nx-.2*ny+(nn[y,x]-.5)*.7))
        for x in(10,28,45): limb(im,[(x,29),(x+(x-28)*.06,35)],4,2.6,'iron',2)
        for x,y,q in((17,7,2),(34,9,1.6),(40,5,1.2),(24,5,1.3)):
            for dy in range(-2,3):
                for dx in range(-2,3):
                    if dx*dx+dy*dy<=q*q+.3: im.p(x+dx,y+dy,ramp(r,.95 if dx+dy<=0 else .72))
        for dx,dy in((1,-5),(0,-4),(-1,-3),(-2,-2),(-2,-1),(-2,0),(-2,1),(-2,2),(-1,3),(0,4),(1,5),(-1,-2),(-1,-1),(-1,0),(-1,1),(-1,2),(0,-3),(0,3)): im.p(28+dx,22+dy,ramp('gold',.74-.05*dy))
        im.save(f'ui/{n}.png')
if __name__=='__main__': potions(); seeds(); crops(); finds(); book(); own(); sickle(); ui()
