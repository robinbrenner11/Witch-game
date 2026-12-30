"""Malwerkzeug: Gemalt wird je Bereich (Haar, Haut, Kleid) nur das Licht in 16-facher Größe,
dann auf 32×64 gemittelt und auf eine Farbreihe aus der Palette gelegt. Braucht cairocffi, numpy, Pillow."""
import cairocffi as C, numpy as np, sys
from PIL import Image
S=16; W,H=32,64
hx=lambda s:[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in s.split()]
RAMP={
 'dress':hx('0e0a14 1e0f22 2b1633 42173f 5c1e4e 7c2458 9c2c62 c2307a e85a8c'),
 'hair': hx('0e0a14 181224 20141e 2e1a1c 3c1e22 58302c 74463a 9c6834'),
 'skin': hx('3c1e22 58302c 6b3f33 8a5240 a6644a c88a5c'),
}
class R:
    def __init__(s,kind):
        s.kind=kind; s.sf=C.ImageSurface(C.FORMAT_ARGB32,W*S,H*S); s.c=C.Context(s.sf); s.c.scale(S,S)
    def shape(s,pts,l):            # geschlossene weiche Form (Catmull-Rom)
        path(s.c,pts,True); s.c.set_source_rgba(l,l,l,1); s.c.fill()
    def lin(s,x0,y0,x1,y1,stops,a=1):   # Lichtverlauf nur innerhalb der Form
        g=C.LinearGradient(x0,y0,x1,y1)
        for t,l,al in stops: g.add_color_stop_rgba(t,l,l,l,al*a)
        s.c.set_operator(C.OPERATOR_ATOP); s.c.set_source(g); s.c.paint(); s.c.set_operator(C.OPERATOR_OVER)
    def rad(s,x,y,r,l,a,sy=1):
        g=C.RadialGradient(0,0,0,0,0,r); g.add_color_stop_rgba(0,l,l,l,a); g.add_color_stop_rgba(1,l,l,l,0)
        s.c.save(); s.c.translate(x,y); s.c.scale(1,sy); s.c.set_operator(C.OPERATOR_ATOP); s.c.set_source(g); s.c.paint(); s.c.restore(); s.c.set_operator(C.OPERATOR_OVER)
    def fold(s,pts,l,w0,w1,a=1,atop=True):   # Falte/Strähne, wird entlang des Wegs dicker oder dünner
        if atop: s.c.set_operator(C.OPERATOR_ATOP)
        P=spline(pts); n=len(P); L=[];Q=[]
        for i,(x,y) in enumerate(P):
            t=i/(n-1); w=(w0+(w1-w0)*t)/2; a0=P[max(i-1,0)];a1=P[min(i+1,n-1)]
            dx,dy=a1[0]-a0[0],a1[1]-a0[1]; d=(dx*dx+dy*dy)**.5 or 1
            L.append((x-dy/d*w,y+dx/d*w)); Q.append((x+dy/d*w,y-dx/d*w))
        s.c.new_path()
        for p in L+Q[::-1]: s.c.line_to(*p)
        s.c.close_path(); s.c.set_source_rgba(l,l,l,a); s.c.fill(); s.c.set_operator(C.OPERATOR_OVER)
    def get(s):
        a=np.frombuffer(s.sf.get_data(),np.uint8).reshape(H*S,W*S,4).astype(float)/255
        al=a[...,3].reshape(H,S,W,S).mean((1,3)); l=a[...,0].reshape(H,S,W,S).mean((1,3))
        return al,np.where(al>0,l/np.maximum(al,1e-6),0)
def spline(P,closed=False,k=14):
    n=len(P);o=[]
    for i in range(n if closed else n-1):
        g=(lambda j:P[j%n]) if closed else (lambda j:P[min(max(j,0),n-1)])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for q in range(k):
            t=q/k; o.append(tuple(.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t**3) for m in(0,1)))
    if not closed:o.append(P[-1])
    return o
def path(c,P,closed):
    c.new_path()
    for p in spline(P,closed): c.line_to(*p)
    if closed:c.close_path()
def compose(layers,rim=True):
    img=np.zeros((H,W,4),np.uint8); own=-np.ones((H,W),int); lt=np.zeros((H,W))
    for i,r in enumerate(layers):
        al,l=r.get(); m=al>=.5; own[m]=i; lt[m]=l[m]
    solid=own>=0; pad=np.pad(solid,1)
    pad[H,:]=True
    n,s,w,e=pad[:-2,1:-1],pad[2:,1:-1],pad[1:-1,:-2],pad[1:-1,2:]
    if rim:
        lt=lt-np.where(solid&(~e|~s),.30,0)-np.where(solid&e&s&(~w|~n),.10,0)
    for y in range(H):
        for x in range(W):
            if own[y,x]<0: continue
            p=RAMP[layers[own[y,x]].kind]; k=int(np.clip(lt[y,x],0,.999)*len(p)); img[y,x]=(*p[k],255)
    return img,own
def put(img,rows,pal,ox,oy):
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch in pal: img[oy+j,ox+i]=(*hx(pal[ch])[0],255)
PAL={'0':'0e0a14','1':'181224','2':'2b1633','a':'3c1e22','b':'58302c','c':'5f3029','d':'74402f','e':'8c5238','f':'a86c48','L':'962c48','l':'c0284c',
 'g':'6e4628','o':'9c6834','G':'d9a441','Y':'f4cc78','W':'fff6dc','m':'c2307a','M':'e458b1','P':'ffd2ec','v':'5c1e4e','V':'9a3cc8','n':'84245e','h':'3a1a24'}
def show(img,name,k=12,bg=(38,46,44)):
    im=Image.fromarray(img,'RGBA'); b=Image.new('RGBA',im.size,(*bg,255)); b.alpha_composite(im); b.resize((im.width*k,im.height*k),0).save(name)
