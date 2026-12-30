"""Titelbild aus den Spielgrafiken: Baumhaus rechts, Hexe links auf dem Weg, dazwischen dunkel für das Menü. 640x360."""
from stil import *
from PIL import Image
W,H=640,360
A=lambda n:Image.open(ASSETS/n).convert('RGBA')
def main():
    g=rng(8); sky=np.zeros((H,W,4),np.uint8); n=fbm(W,H,46,3); S=h('0e0a14 110d1e 151228 1b1834 221e42 2b2650')
    for y in range(H):
        for x in range(W):
            d=math.hypot(x-92,(y-62)*1.1); v=.10+.62*max(0,1-d/250)+.22*(y/230)+(n[y,x]-.5)*.55; sky[y,x]=S[int(min(max(v,0),.999)*6)]
    im=Image.fromarray(sky,'RGBA').copy(); px=im.load()
    for _ in range(150):
        x,y=int(g.integers(W)),int(g.integers(200)); px[x,y]=ramp('lila',.55+.4*g.random())
        if g.random()<.08: [px.__setitem__((min(max(x+dx,0),W-1),min(max(y+dy,0),H-1)),ramp('lila',.45)) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
    for y in range(34,90):                                                     # Mondsichel
        for x in range(64,122):
            if math.hypot(x-92,y-62)<=20 and math.hypot(x-101,y-57)>18.5: px[x,y]=ramp('bone',.98-.012*(x-72)-.004*(y-42)-(.14 if (x*7+y*3)%11==0 else 0))
    lay=Image.new('RGBA',(W,H)); emit=Image.new('RGBA',(W,H)); K=[]                # Boden, Bepflanzung, Figuren (nach Fußpunkt sortiert)
    ground=[A(f'environment/ground/ground_grass_{i}.png') for i in range(1,7)]; y0=246
    for y in range(y0,H,32):
        for x in range(0,W,32): lay.paste(ground[int(g.integers(6))],(x,y))
    edge=np.array(lay); q=fbm(W,1,9,5)[0]
    for x in range(W): edge[:y0+int(12*q[x]),x]=0
    lay=Image.fromarray(edge,'RGBA')
    path=[A(f'environment/ground/ground_path_{i}.png') for i in range(1,6)]; P=Image.new('RGBA',(W,H))
    for y in range(0,H,32):
        for x in range(0,W,32): P.paste(path[int(g.integers(5))],(x,y))
    pp=np.array(P); a=np.array(lay); nn=fbm(W,H,7,9)
    for y in range(y0+34,H):
        for x in range(W):
            m=318+9*math.sin(x*.016+.6)+(4 if x<90 else 0); w=15+(nn[y,x]-.5)*14
            if abs(y-m)<w and x<560: a[y,x]=pp[y,x]
    lay=Image.fromarray(a,'RGBA')
    def add(n,x,foot,fr=1,k=0,flip=False,glow=True):
        def cut(s): w=s.width//fr; s=s.crop((w*k,0,w*k+w,s.height)); return s.transpose(0) if flip else s
        s=cut(A(n)); gl=n.replace('.png','_glow.png'); K.append((foot,x-s.width//2,s,cut(A(gl)) if glow and (ASSETS/gl).exists() else None))
    F='environment/flora/'
    for i,x in enumerate((-6,34,92,131,186,250,281,338,402,436)): add(F+'tree_fir.png',x,258+(i*7)%17,6,0,i%2==0)
    add('environment/shelter/hollow_tree_ground.png',548,352); K[-1]=(263,*K[-1][1:2],K[-1][2],None); tree_ground=K[-1]
    add('environment/shelter/hollow_tree.png',548,333)
    for n,x,f in(('bush_2',28,286),('bush_1',150,283),('bush_berries',236,281),('bush_2',330,284),('bush_1',400,290),('bush_2',12,356),('bush_berries',404,352),('bush_2',622,354)): add(F+n+'.png',x,f)
    for n,fr,x,f in(('flowers_moon',1,60,298),('flowers_blood',1,120,297),('flowers_lilac',1,196,298),('flowers_moon',1,292,299),('flowers_ember',1,372,302),('bush_lavender',4,60,356),('bush_lavender',4,150,357),('flowers_moon',1,206,355),('flowers_blood',1,262,357),('bush_lavender',4,318,358),('flowers_moon',1,366,355),('flowers_ember',1,460,356),('fern_1',4,104,354),('mushroom_moon',3,238,350),('mushroom_ember',3,440,346),('mushroom_moon',3,176,292)): add(F+n+'.png',x,f,fr,0)
    for x,f in((40,306),(268,304),(430,322)): add('environment/props/lantern_post.png',x,f)
    add('characters/witch_idle.png' if (ASSETS/'characters/witch_idle.png').exists() else 'characters/witch_walk_side.png',104,324,1,0)
    w=A('characters/witch_idle.png'); fr=w.width//32; K.pop(); add('characters/witch_walk_side.png',104,326,A('characters/witch_walk_side.png').width//32,0)
    add('characters/familiar/cat_idle_side.png',136,328,A('characters/familiar/cat_idle_side.png').width//32,0,True)
    for foot,x,s,gl in sorted(K,key=lambda k:k[0]):
        y=foot-s.height if s is not tree_ground[2] else 345-s.height+8
        lay.alpha_composite(s,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
        e=np.array(emit); full=Image.new('RGBA',(W,H)); full.alpha_composite(s,(max(x,0),max(y,0)),(max(-x,0),max(-y,0))); m=np.array(full)[...,3]>0; e[m]=0; emit=Image.fromarray(e,'RGBA')
        if gl: emit.alpha_composite(gl,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
    al=np.array(lay).astype(float); yy,xx=np.mgrid[0:H,0:W]; L=np.ones((H,W,3))*np.array([.44,.43,.62]); nz=fbm(W,H,4,12)
    back=np.clip((yy-262)/40,0,1)[...,None]; L*=.72+.28*back
    L+=(np.clip(1-np.hypot(xx-92,yy-62)/330,0,1)**1.5*.30)[...,None]*np.array([.75,.75,1.1])
    for x,y,r,k in((40,274,120,1.25),(268,272,120,1.2),(430,290,120,1.2),(104,300,60,.35),(556,262,150,1.05),(548,190,150,.34)):
        d=np.clip(1-np.hypot(xx-x,(yy-y)*1.15)/r+(nz-.5)*.05,0,1); L+=(np.floor(d*7)/7*k)[...,None]*np.array([1.25,.86,.46])      # harte Stufen, kein Verlauf
    rgb=np.clip(al[...,:3]*np.minimum(L,1.25),0,255); o=np.array(im).astype(float); m=al[...,3:]/255; o[...,:3]=o[...,:3]*(1-m)+rgb*m; o[...,3]=255
    e=np.array(emit); mm=e[...,3]>0; o[mm]=e[mm]; o[mm,3]=255
    d=np.clip(1-np.maximum(np.abs(xx-320)/230,np.abs(yy-190)/190),0,1); o[...,:3]*=(1-.26*np.floor(np.clip(d*2.2,0,1)*5)/5)[...,None]   # Mitte ruhiger fürs Menü
    Image.fromarray(o.astype(np.uint8),'RGBA').convert('RGB').save(ASSETS/'ui/title_background.png'); Image.fromarray(e,'RGBA').save(ASSETS/'ui/title_background_glow.png')
if __name__=='__main__': main()
