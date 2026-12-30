"""Schräges Laufen und Schweben. Erzeugt
  witch_idle_diag.png      2 Bilder: schräg vorn, schräg hinten (nach rechts, links wird gespiegelt)
  witch_walk_diag_down/up  8 Bilder wie die anderen Laufanimationen
  witch_float_<ansicht>    8 Bilder: 0-1 abheben, 2-5 schweben (Schleife), 6-7 landen
Aufruf nach walk.py: python bewegung.py"""
from walk import *
import walk, schraeg
OUT=Path(__file__).resolve().parents[4]/'assets'/'characters'
def gang(k,hinten=False):
    """Bewegung der Bereiche beim schrägen Gehen: halb Seitenansicht (Haar und Saum ziehen nach), halb Vorderansicht (Hüfte)."""
    p=2*pi*k/8; b=bob(k); s,c=sin(p),cos(p); d=-1 if hinten else 1; fall=lambda y:b*(1-sm(y,36,56))
    return dict(up=lambda x,y:(x,y+b),
        hair=lambda x,y:(x-(.6+.8*sin(p-.9))*sm(y,13,31),y+b-.3*sm(y,20,31)),
        sl=lambda x,y:(x+1.5*c*sm(y,22,34),y+b-.7*s*d*sm(y,22,34)),
        sr=lambda x,y:(x-1.3*c*sm(y,22,34),y+b+.7*s*d*sm(y,22,34)),
        sk=lambda x,y:(x+.6*s*sm(y,30,37)*(1-sm(y,40,52))+sm(y,42,62)*((1.0*cos(p-.4)) if x>17 else (.8*sin(p-1.0)-.3)),y+fall(y)))
def knie(img,k,hinten):
    if hinten: return img
    m=gang(k); s=sin(2*pi*k/8); knee_foot(img,'schraeg',k,m)
    if abs(s)>.6:                                        # Schuhspitze schaut schräg vor
        fx=20 if s>0 else 15
        for i,c in enumerate('1oG1'): img[62,fx+i]=(*hx(PAL[c])[0],255)
        for i in(1,2): img[63,fx+i]=(*hx('0e0a14')[0],255)
    return img
def flug(t,hoch,ansicht):
    """t: Schwingung 0..1, hoch: 0 am Boden, 1 schwebt. Haar und Saum hängen nach und wehen in zwei Wellen."""
    p=2*pi*t; zug={'side':1.,'diag':.75,'front':0,'back':0}[ansicht]
    def welle(y,ph,a,b): return sin(p-ph-(y-a)*.12)*sm(y,a,b)
    def hair(x,y): 
        q=sm(y,12,32); return x-hoch*(3.4*zug*q+.9*welle(y,.6,14,32))+(hoch*.8*(1-zug)*q*(1 if x>17 else -1)*(.6+.4*sin(p))),y-hoch*(3.0*q*(.6+.4*zug)+.5*q*sin(p-.8))
    def sk(x,y):
        q=sm(y,40,63); u=(x-16.5)/12.; return x-hoch*(3.0*zug*q+1.1*welle(y,1.2,42,62))-hoch*u*(1.9 if zug==0 else 1.0)*q,y-hoch*q*(1.2+1.5*max(0,(u if zug else abs(u)))+.6*sin(p-1.0+u*1.5))
    arm=lambda s:lambda x,y:(x+hoch*s*(1.1+.3*sin(p))*sm(y,22,34)*(1 if zug==0 else .4)-hoch*zug*1.6*sm(y,22,34),y-hoch*(1.3+.4*sin(p-.5))*sm(y,22,34))
    ident=lambda x,y:(x,y); return dict(up=ident,hair=hair,sl=arm(-1),sr=arm(1),far=arm(1),sk=sk)
def hocke(tief):
    """Vor dem Abheben und beim Landen: etwas in die Knie, der Saum breitet sich aus."""
    dy=lambda y:tief*(1-sm(y,36,58)); b=lambda x,y:(x,y+dy(y)); return dict(up=b,hair=lambda x,y:(x+(x-16)*.05*tief*sm(y,18,32),y+dy(y)-.5*tief*sm(y,22,32)),sl=lambda x,y:(x-.5*tief*sm(y,24,34),y+dy(y)-.6*tief*sm(y,24,34)),sr=lambda x,y:(x+.5*tief*sm(y,24,34),y+dy(y)-.6*tief*sm(y,24,34)),far=b,sk=lambda x,y:(x+(x-16.5)*.05*tief*sm(y,48,63),y+dy(y)))
def bild(ansicht,m):
    if ansicht=='diag_down': return schraeg.vorn(m)
    if ansicht=='diag_up': return schraeg.hinten(m)
    a,b=walk.moves,walk.bob; walk.moves=lambda k,v:m; walk.bob=lambda k:0
    try: return side(None) if ansicht=='side' else paint(ansicht,None)
    finally: walk.moves,walk.bob=a,b
if __name__=='__main__':
    s=lambda F,n:Image.fromarray(sheet(F),'RGBA').save(OUT/(n+'.png'))
    s([schraeg.vorn(),schraeg.hinten()],'witch_idle_diag')
    s([knie(schraeg.vorn(gang(k)),k,False) for k in range(8)],'witch_walk_diag_down'); s([schraeg.hinten(gang(k,True)) for k in range(8)],'witch_walk_diag_up')
    for n,a,z in(('down','front','front'),('up','back','back'),('side','side','side'),('diag_down','diag_down','diag'),('diag_up','diag_up','diag')):
        s([bild(a,hocke(1.6)),bild(a,flug(.0,.55,z))]+[bild(a,flug(i/4,1.,z)) for i in range(4)]+[bild(a,flug(.5,.45,z)),bild(a,hocke(1.2))],'witch_float_'+n)
