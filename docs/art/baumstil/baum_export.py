"""Skilltree fürs Spiel: Knoten je Zustand, Pfade, Ranken je Disziplin, Aufblühen, versiegelnde Ranken.
Aufruf: python docs/art/baumstil/baum_export.py   schreibt assets/ui/grimoire/tree/*.png"""
from buch_export import *
import skilltree as S
B_=Z/'tree'; B_.mkdir(exist_ok=True); sp=lambda a,n: Image.fromarray(a,'RGBA').save(B_/(n+'.png'))
G='sudbonus korbplus ernte samen'.split()
# je Disziplin die Stufen 1-4 und 6-9: (Sinnbild, Rang) oder Item-Icon
LV=dict(herbalism=[('ernte',1),'crop_moon_chalice',('samen',1),'crop_blood_rose',('ernte',2),'crop_nightshade',('samen',2),'crop_ghost_fern'],
 brewing=['crop_mandrake',('sudbonus',1),'potion_will_o_wisp','crop_moon_chalice',('sudbonus',2),'potion_moon_harvest',('sudbonus',3),'crop_lantern_berry'],
 wildcraft=[('korbplus',1),'crop_lantern_berry',('korbplus',2),'wild_herb',('korbplus',3),'crop_mandrake',('korbplus',4),'crop_moon_chalice'],
 warding=['potion_mending','potion_ember_bomb','potion_thorn_mist','bitterbloom_petal','potion_cleansing_mist','potion_dusk','bloom_bud','potion_mending_strong'])
PF=dict(herbalism_wildheart='herz',herbalism_rootwise='wurzel',herbalism_overgrowth='wucherung',herbalism_seedkeeper='hueterin',herbalism_moonblood='mondblut',herbalism_nightshade_tamer='kuppel',
 brewing_twin_brew='zwilling',brewing_potent='wirksam',brewing_cauldron_chorus='kesselchor',brewing_patient_fire='geduldfeuer',brewing_volatile='fluechtig',brewing_lingering='nachklang',
 wildcraft_forager='sammlerin',wildcraft_seeker='sucherin',wildcraft_bountiful='reich',wildcraft_moonpicker='mondpflueckerin',wildcraft_pagefinder='seitenfinderin',wildcraft_pathfinder='pfadfinderin',
 warding_hexblade='hexenklinge',warding_hexcaster='hexenruferin')
RANKE=dict(herbalism='leaf',brewing='autumn',wildcraft='teal',warding='lila')
def karte(x):
    if isinstance(x,tuple):
        al,l=S.ico(x[0]); al,l=al.copy(),l.copy()
        if x[1]>1:                                        # Rang als kleine Punkte unten rechts
            for k in range(x[1]): i=15-k*3; al[13:16,i-1 if i>0 else 0:i+1]=0; al[14:16,i-1:i+1]=1; l[14:16,i-1:i+1]=1
        return al,l
    return S.itemicon(x)
def stufen():
    for d,L in LV.items():
        A=np.zeros((8*48,4*48,4),np.uint8)
        for j,x in enumerate(L):
            ka=karte(x)
            for i,z in enumerate(('zu','naechste','erreicht','geschenk')): A[j*48:j*48+48,i*48:i*48+48]=frei(lambda b:S.knoten(b,24,24,10.5,ka,z,'L_'+d),48,48)
        sp(A,d+'_levels')
def pfade():
    for p,ic in PF.items():
        d=p.split('_')[0]
        for g_,rad,n in((64,14.5,20),(92,21,28)):
            A=np.zeros((g_,g_*4,4),np.uint8); ka=S.ico(ic,n)
            for i,z in enumerate(('zu','waehlbar','gewaehlt','aus')): A[:,i*g_:i*g_+g_]=frei(lambda b:S.knoten(b,g_//2,g_//2,rad,ka,z,'L_'+d),g_,g_)
            sp(A,'path_'+p+('_big' if g_>64 else ''))
def bluehen():
    A=np.zeros((64,64*4,4),np.uint8); ka=S.ico('herz',20)
    for i,q in enumerate((.35,.7,1.15,1.3)): A[:,i*64:i*64+64]=frei(lambda b:S._knoten(b,32,32,14.5,ka,'gewaehlt','L_herbalism',q),64,64)
    y,x=np.mgrid[0:64,0:64]; m=np.hypot(x+.5-32,y+.5-32)<16.4
    for i in range(4): A[:,i*64:i*64+64][m]=0
    sp(A,'bloom')
def fork():
    A=np.zeros((20,40,4),np.uint8)
    for i,r in enumerate(('perg','bark')): A[:,i*20:i*20+20]=frei(lambda b:b.relief(np.hypot(b.x+.5-10,b.y+.5-10)<7,r,4,1.1,.5,.9),20,20)
    sp(A,'fork')
X0=156; Y=lambda l:300-(l-1)*25; X=lambda l:X0+(0 if l==5 else (11 if l%2 else -11)*(1 if l<5 else .8))
MI=dict(a=(66,178),b=(246,178)); OB=dict(a=[(42,96),(98,84)],b=[(214,84),(270,96)]); AST=dict(a=[(X0-1,206),(128,200),(96,196),(66,178)],b=[(X0+1,206),(184,200),(216,196),(246,178)])
# Ausschnitte im Seitenbild 320x340; dieselben Zahlen stehen in scripts/ui/grimoire/skill_tree.gd
RE=dict(trunk=(92,70,220,340),side_a=(44,162,172,226),side_b=(140,162,268,226),top_a1=(28,72,96,186),top_a2=(52,66,118,186),top_b1=(196,66,262,186),top_b2=(218,72,286,186),foot=(92,306,220,338))
def versiegelt():
    """Ast, den die Bitterblüte geschlossen hält: dunkle Knospe zwischen Dornen, 48x48."""
    def f(b):
        for k in range(6):
            a=k*1.047+.3; P=[(24+math.cos(a)*5,24+math.sin(a)*5),(24+math.cos(a+.7)*12,24+math.sin(a+.7)*12),(24+math.cos(a+1.5)*15,24+math.sin(a+1.5)*15)]; S.ranke(b,P,3,1.2,'gruen',k+3,2,1.,'moos_welk')
        D=np.hypot(b.x+.5-24,(b.y+.5-24)/1.15); an=np.arctan2(b.y+.5-24,b.x+.5-24); m=D<8.4; b.relief(m,'mag',7,1.1,.34,.8); b.dunkel(m&(np.abs(np.sin(an*1.5+D*.22))<.14),(.5,.4,.5)); b.set((D<8.6)&(b.y>28),'moos_welk',.52)
    sp(frei(f,48,48),'sealed')
def stummel():
    """Ausgerissene Seite: Rest am Falz mit Fasern an der Risskante, 46x318, je Seite."""
    for s in 'lr':
        def f(b):
            riss=30+4*np.sin(b.y*.09)+3*np.sin(b.y*.31+1)+(fbm(46,318,3,8)-.5)*8; u=(b.x if s=='r' else 45-b.x); m=(u<riss)&(b.y>1)&(b.y<316); sch=(u<riss+5)&~m&(b.y>3)&(b.y<316); b.dunkel(sch,(.80,.73,.70)); n=fbm(46,318,22,6)
            b.set(m,'perg',.86+(n-.5)*.16-.34*np.clip(1-u/18,0,1)**1.4); b.set(m&(u>riss-2.4),'perg',.99); b.set(m&(np.abs(u-riss+3)<.6),'perg',.62)
        Image.fromarray(frei(f,46,318),'RGBA').save(Z/f'stub_{s}.png')
def ranken():
    P=[(X0-6,326),(X0+4,316)]+[(X(l),Y(l)) for l in range(1,10)]+[(X0,Y(9)-15)]
    def fuss(b,r):
        for s in(-1,1):
            for k in range(3): S.ranke(b,[(X0-4+s*2,322),(X0-4+s*(12+k*9),326+k*2),(X0-4+s*(20+k*14),325+k*3)],4-k,1,'gruen',40+k+s,0,1.,r)
    def teil(n,fn): a=frei(fn,320,340); x0,y0,x1,y1=RE[n.split('/')[0]]; rest=a.copy(); rest[y0:y1,x0:x1]=0; al=rest[...,3]>0; al.any() and print('abgeschnitten',n,al.sum()); sp(a[y0:y1,x0:x1],n.replace('/','_'))
    def oben(s,i): (mx,my),(ox,oy)=MI[s],OB[s][i]; return [(mx,my),(mx+(ox-mx)*.35,146),(ox,oy+22),(ox,oy)],int(ox)+3
    for d,r in RANKE.items():
        teil('trunk/'+d,lambda b:(S.ranke(b,P,8.5,2.6,'gruen',11,24,1.,r),fuss(b,r)))
        for s in 'ab':
            teil(f'side_{s}/{d}',lambda b:S.ranke(b,AST[s],4.4,3.2,'gruen',int(MI[s][0]),6,1.,r))
            for i in(0,1): q,sd=oben(s,i); teil(f'top_{s}{i+1}/{d}',lambda b:S.ranke(b,q,3,2,'gruen',sd,5,1.,r))
    for art,na in(('skizze','sketch'),('welk','wilted')):
        if na=='sketch': teil('trunk/sketch',lambda b:S.ranke(b,P,8.5,2.6,'skizze',11))
        for s in 'ab':
            teil(f'side_{s}/{na}',lambda b:S.ranke(b,AST[s],4.4,3.2,art,int(MI[s][0]),6))
            for i in(0,1): q,sd=oben(s,i); teil(f'top_{s}{i+1}/{na}',lambda b:S.ranke(b,q,3,2,art,sd,5))
def siegel():
    """Überwucherte Seiten: dicke Dornenranken wachsen vom Rand herein, die Mitte bleibt für den Text frei. 298x326 je Seite."""
    for nr,(seite,sd) in enumerate((('l',3),('r',8))):
        def f(b):
            g=rng(sd); E=[]
            for i in range(13):
                rand=i%4; u=.06+.88*((i*.381966+sd*.17)%1)
                x,y,a=((u*298,-4,1.57),(302,u*326,3.14),(u*298,330,-1.57),(-4,u*326,0))[rand]; p=[(x,y)]; l=26+g.random()*20
                for k in range(3+int(g.random()*2)): a+=g.normal(0,.55); x+=math.cos(a)*l; y+=math.sin(a)*l; p.append((float(np.clip(x,4,293)),float(np.clip(y,4,321))))
                E.append(p)
            for i,p in enumerate(E): S.ranke(b,p,7.5-i%3*1.6,1.6,'gruen',sd*20+i,7,1.,'moos_welk')
            for i,p in enumerate(E):
                for q in p[1:]:
                    if g.random()<.55:
                        cx,cy=q
                        for n,l,v in((6,9,.44),(5,6,.70)):
                            an=np.arctan2(b.y+.5-cy,b.x+.5-cx); D=np.hypot(b.x+.5-cx,b.y+.5-cy); w=np.abs((an+n)%(2*math.pi/n)-math.pi/n); m=D<l*(1-.5*(w/(math.pi/n))**1.4); b.dunkel((edt(~m)<1.01)&~m,(.4,.3,.36)); b.set(m,'mag',v+.02*(l-D)-.10*(b.y-cy)/l)
                        edel(b,cx,cy,2.4,'gold')
            for p in E:                                   # Dornen
                Q=kurve(p,60)
                for j in range(5,len(Q)-3,7): dx,dy=Q[j+1]-Q[j-1]; a=math.atan2(dy,dx)+(1.57 if j%2 else -1.57); [b.a.__setitem__((int(np.clip(Q[j][1]+math.sin(a)*t,0,325)),int(np.clip(Q[j][0]+math.cos(a)*t,0,297))),ramp('bark',.72-.06*t)) for t in np.arange(1,6,.6)]
        a=frei(f,298,326); a[:4]=0; a[:,:4]=0; Image.fromarray(a,'RGBA').save(Z/f'sealed_{seite}.png')
R['moos_welk']=h('0d0c18 1a1828 26283a 34384a 46505a 5c6a66 7c8a78 a4ac90')
if __name__=='__main__':
    for n in sys.argv[1:] or ['stufen','pfade','bluehen','fork','versiegelt','stummel','ranken','siegel']: print(n); globals()[n]()
