"""Rahmen, Plätze und Knöpfe aller Fenster in einer Handschrift: dunkles Leder, Goldkante, kleiner Magenta-Stein in den Ecken
(passend zum Einband des Grimoires). Alles in 1× gemalt; *_2x ist genau verdoppelt. Aufruf: python docs/art/baumstil/ui_familie.py"""
from stil import *
U=ASSETS/'ui'
R['nacht']=h('0e0a14 151022 1c1530 261c42 342654 46346c 5e4a88 8472ac'); R['gold2']=h('2a1a1c 54321f 8a5a2c b47e38 d9a441 f0c870 fce6a8 fffbe8')
def f(im,x,y,r,v): im.p(x,y,ramp(r,v))
def rahmen(n=15,fuell=.17,ecke=True):
    im=Img(n,n); m=n-1
    for y in range(n):
        for x in range(n):
            d=min(x,y,m-x,m-y); hell=(x<=y and x<=m-y) or (y<=x and y<=m-x) if d in(1,2) else False
            if d==0: f(im,x,y,'nacht',.02)
            elif d==1: f(im,x,y,'gold2',.60 if hell else .36)
            elif d==2: f(im,x,y,'nacht',.02)
            elif d==3: f(im,x,y,'nacht',.42 if hell else .28)
            else: f(im,x,y,'nacht',fuell)
    for sx in(0,1):
        for sy in(0,1):
            X=lambda i:m-i if sx else i; Y=lambda i:m-i if sy else i; im.p(X(0),Y(0),(0,0,0,0))
            if not ecke: continue
            for a,b,v in((1,1,.74),(2,1,.80),(3,1,.66),(1,2,.70),(1,3,.58),(3,3,.44),(3,2,.55),(2,3,.50),(4,1,.86),(1,4,.72),(4,2,.40),(2,4,.36)): f(im,X(a),Y(b),'gold2',v-.12*(sx+sy)/2)
            f(im,X(2),Y(2),'mag',.70 if not(sx or sy) else .58)
    return im
def platz(n,gewaehlt=False,gold=False):
    im=Img(n,n); m=n-1
    for y in range(n):
        for x in range(n):
            d=min(x,y,m-x,m-y); ol=(x<m-y)
            if d==0: f(im,x,y,'nacht',.02) if not gewaehlt else f(im,x,y,'gold2',.72 if ol else .50)
            elif d==1: f(im,x,y,'nacht',.30 if ol else .58) if not(gewaehlt or gold) else f(im,x,y,'gold2',.40 if ol else .62) if gold else f(im,x,y,'gold2',.30 if ol else .42)
            elif d==2 : f(im,x,y,'nacht',.06 if ol else .16)
            else: q=math.hypot((x-m/2)/(n*.55),(y-m/2)/(n*.55)); f(im,x,y,'nacht',(.40 if gewaehlt else .30 if gold else .22)-.16*q)
    for a in(0,m):
        for b in(0,m): im.p(a,b,(0,0,0,0)) if not gewaehlt else f(im,a,b,'gold2',.92)
    if gewaehlt:
        for a,b in((0,1),(1,0),(0,2),(2,0)): 
            for sx in(0,1):
                for sy in(0,1): f(im,m-a if sx else a,m-b if sy else b,'gold2',.86)
    return im
def knopf(v,rand,tief=False):
    im=Img(16,12)
    for y in range(12):
        for x in range(16):
            d=min(x,y,15-x,11-y); ol=x+y<13
            if d==0: f(im,x,y,'nacht',.02)
            elif d==1: f(im,x,y,rand,(.58 if ol!=tief else .36))
            elif d==2: f(im,x,y,'red',v+(.10 if (y==2)!=tief else 0)-(.08 if y==9 else 0)) if rand=='gold2' else f(im,x,y,'nacht',.26)
            else: f(im,x,y,'red',v-.02*(y-3)) if rand=='gold2' else f(im,x,y,'nacht',.24)
    for a in(0,15):
        for b in(0,11): im.p(a,b,(0,0,0,0))
    return im
def plakette():
    """Dunkles Schild hinter Meldungen und Tastenhinweisen, 12×12, Rand 4."""
    im=Img(12,12)
    for y in range(12):
        for x in range(12):
            d=min(x,y,11-x,11-y)
            if (x in(0,11)) and (y in(0,11)): continue
            c=ramp('nacht',.04 if d==0 else .14); im.p(x,y,(*c[:3],215 if d else 235))
    for x in range(3,9): im.p(x,11,(*ramp('gold2',.42)[:3],255))
    return im
def doppelt(im): o=Img(im.w*2,im.h*2); o.a=im.a.repeat(2,0).repeat(2,1); return o
def sp(im,n): im.pil().save(U/(n+'.png'))
if __name__=='__main__':
    sp(rahmen(),'brew_panel'); sp(doppelt(rahmen()),'panel'); sp(plakette(),'plate')
    sp(doppelt(platz(20)),'hotbar_slot'); sp(doppelt(platz(20,True)),'hotbar_slot_selected'); sp(platz(20),'brew_slot'); sp(platz(24,gold=True),'brew_slot_result')
    sp(knopf(.34,'gold2'),'brew_button'); sp(knopf(.24,'gold2',True),'brew_button_pressed'); sp(knopf(.2,'nacht'),'brew_button_disabled')
