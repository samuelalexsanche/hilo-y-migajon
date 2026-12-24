"""Todas las piezas bordadas del sitio. Uso: python piezas.py [nombre ...]  (sin nombres, todas)"""
import sys, os
from multiprocessing import Pool
from bordadora import *
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
P = {}
def pieza(w, h, ancho=None):
    def d(f): P[f.__name__] = (f, w, h, ancho); return f
    return d
CORTEZA, HILO, MIGA = '#D08A3A', '#FFF6E6', '#F8E3B4'
# ---------- torta (capas vistas de frente) ----------
TW = 700
def pan(t, pts, base): 
    def dorado(s, c):
        v = np.clip((s.Y-base[0])/(base[1]-base[0]), 0, 1)[..., None]
        return c*(1-v) + hexa(base[2])*v
    return t.pieza(pts, '#C9792B', grosor=12, volumen=5, pint=dorado)
@pieza(TW, 260, 1000)
def pan_arriba(t):
    c = curva([(30,205),(48,120),(140,58),(250,34),(350,28),(450,34),(560,58),(652,120),(670,205),(640,226),(350,232),(60,226)])
    m = pan(t, c, (120, 235, '#EDBB6C'))
    for x0, x1, k in ((215,150,-1),(350,350,0),(485,550,1)):   # cortes de la telera
        t.relleno(np.r_[curva([(x0-11,52),(x0-9+k*20,110),(x1-7,176)],False), curva([(x1+7,176),(x0+9+k*20,110),(x0+11,50)],False)], '#F6D79A', 90+k*8, 2.6, 40, dentro=m, sombra=.3)
    t.puntadas(dentro_de(c, 13), HILO, 13, 8, 3.6, cerrar=True)
    for x, y in ((110,120),(255,75),(300,120),(410,95),(440,150),(590,120),(268,160),(125,175),(570,182),(395,60)):
        t.hebra((x-4,y-2),(x+4,y+2),'#FFF1CF',5)
@pieza(TW, 170, 1000)
def pan_abajo(t):
    c = curva([(44,40),(120,28),(350,24),(580,28),(656,40),(664,82),(610,132),(480,146),(220,146),(90,132),(36,82)])
    pan(t, c, (30, 140, '#B96A22'))
    t.pieza(curva([(52,42),(350,24),(648,42),(620,60),(350,66),(80,60)]), MIGA, grosor=4, sombra=.25)
    t.puntadas(curva([(62,92),(200,120),(350,126),(500,120),(638,92)], False), HILO, 13, 8, 3.6)
@pieza(TW, 130, 1000)
def lechuga(t):
    def orla(y, a, n, f): return [(26+i*(648/n), y + a*(1 if i % 2 else -1) + f(i)) for i in range(n+1)]
    c = np.r_[curva([(26,40),(350,26),(674,40)],False), curva(orla(88,17,22,lambda i: 5*np.sin(i))[::-1],False)]
    t.pieza(c, '#4E9A34', grosor=4)
    c2 = np.r_[curva([(40,30),(350,18),(660,30)],False), curva([(x,y-24) for x,y in orla(82,13,17,lambda i: 4*np.cos(i))][::-1],False)]
    m = t.pieza(c2, '#8CC63F', grosor=4)
    for i in range(12): x=70+i*51; t.puntadas(curva([(x,30),(x+7,48),(x+2,66)],False),'#D9F0A0',9,4,3,dentro=m)
@pieza(TW, 110, 1000)
def jitomate(t):
    for x, w in ((165,120),(535,122),(350,128)):
        c = curva([(x-w,50),(x-w*.6,30),(x,24),(x+w*.6,30),(x+w,50),(x+w*.7,78),(x,86),(x-w*.7,78)])
        t.pieza(c, '#D7261E', grosor=8, volumen=2)
        t.puntadas(curva([(x-w*.8,52),(x,42),(x+w*.8,52)],False),'#FFB59E',10,6,3)
        for k in (-.5,-.17,.17,.5): t.relleno(elipse(x+k*w,63,8,5),'#FFD98A',0,2.4)
def monton(sem, y0=46, y1=140):
    r = np.random.default_rng(sem); n=13
    a = [(34+i*632/n, y0+ r.uniform(-16,16) + 26*abs(i/n-.5)*2) for i in range(n+1)]
    b = [(26+i*648/n, y1+ r.uniform(-13,13)) for i in range(n+1)]
    return curva(a+b[::-1])
def puntos(sem, n, y0=52, y1=132, sep=30):
    r = np.random.default_rng(sem); L=[]
    for _ in range(4000):
        p=(r.uniform(56,644), r.uniform(y0,y1))
        if all(np.hypot(p[0]-q[0],(p[1]-q[1])*1.3)>sep for q in L): L.append(p)
        if len(L)==n: break
    return L, r
@pieza(TW, 175, 1000)
def g_chicharron(t):
    t.pieza(monton(1), '#5F8F22', grosor=8, volumen=2)
    L, r = puntos(1, 30, 46, 128, 40)
    for x,y in L:
        a=[(x+r.uniform(15,25)*np.cos(g), y+r.uniform(11,17)*np.sin(g)) for g in np.linspace(0,2*np.pi,6,endpoint=False)]
        t.relleno(curva(a), r.choice(['#D9B25A','#C89B3C','#A9B23C']), r.uniform(0,180), 2.5, 22)
    for x,y in puntos(5,26,46,132,24)[0]: t.hebra((x-6,y),(x+6,y+r.uniform(-5,5)),'#B7DC58',4)
@pieza(TW, 175, 1000)
def g_tinga(t):
    t.pieza(monton(2), '#B8321A', grosor=8, volumen=2)
    r = np.random.default_rng(2)
    for i in range(150):
        x,y=r.uniform(46,640),r.uniform(42,136); g=r.normal(0,.5); l=r.uniform(18,34)
        q=curva([(x-l*np.cos(g),y-l*np.sin(g)),(x,y+r.uniform(-7,7)),(x+l*np.cos(g),y+l*np.sin(g))],False,4)
        t.puntadas(q, r.choice(['#E8622A','#F08A3C','#D94A1E','#F7B06A']), l*2, 1, r.uniform(4,6.5))
    for x,y in puntos(3,9,50,120,60)[0]: t.puntadas(elipse(x,y,17,9,r.uniform(0,90),30,20,240),'#FBE9F0',50,1,4.4)
@pieza(TW, 175, 1000)
def g_rajas(t):
    t.pieza(monton(3), '#F6EBCB', grosor=8, volumen=2)
    L, r = puntos(6, 21, 52, 126, 50)
    for x,y in L:
        g=r.uniform(-25,25); c=elipse(x,y,40,8.5,g); t.relleno(c, r.choice(['#2F6B2A','#3F8433','#25582A']), g, 2.5, 34)
    for x,y in puntos(9,34,46,132,26)[0]: t.relleno(elipse(x,y,7.5,6.5),'#F5B81F',40,2.3,14)
@pieza(TW, 175, 1000)
def g_picadillo(t):
    t.pieza(monton(4), '#6E3318', grosor=8, volumen=2)
    L, r = puntos(4, 95, 42, 136, 17)
    for x,y in L: t.nudo(x,y,r.choice(['#8F4A22','#A65E2E','#7A3B1A']),r.uniform(8,11))
    for i,(x,y) in enumerate(puntos(8,24,50,128,44)[0]):
        q=r.uniform(-.4,.4); s=11; c=[(x+s*1.3*np.cos(q+g),y+s*1.3*np.sin(q+g),1) for g in np.radians([45,135,225,315])]
        t.relleno(curva(c), ['#F2852B','#F6DB8C','#4E9A34'][i%3], np.degrees(q), 2.4, 20)
@pieza(TW, 175, 1000)
def g_mole(t):
    t.pieza(monton(5), '#3E1A10', grosor=10, volumen=4)
    L, r = puntos(7, 12, 56, 118, 78)
    for x,y in L: t.relleno(elipse(x,y,38,15,r.uniform(-16,16)), r.choice(['#5C2716','#6B3019']), r.uniform(-20,20), 2.6, 40)
    for x,y in puntos(12,52,46,134,25)[0]: g=r.uniform(0,3.1); t.hebra((x-3*np.cos(g),y-3*np.sin(g)),(x+3*np.cos(g),y+3*np.sin(g)),'#FFF0CF',5)
# ---------- pan dulce ----------
def concha(t, cob, hilo):
    c = curva([(60,215),(80,120),(150,60),(215,48),(285,62),(350,122),(370,212),(330,300),(215,335),(98,300)])
    t.pieza(c, '#C67F33', grosor=14, volumen=5)
    top = curva([(80,205),(98,128),(160,78),(215,68),(275,80),(332,130),(350,205),(316,276),(215,304),(114,276)])
    m = t.pieza(top, cob, grosor=9, volumen=3)
    for a in range(-3,4):
        t.puntadas(curva([(215+a*8,300),(215+a*26,215),(215+a*37,120),(215+a*33,60)],False), hilo, 13, 5, 4.6, dentro=m)
    t.puntadas(dentro_de(top,10), hilo, 10, 6, 3.6, cerrar=True)
@pieza(430, 380, 520)
def concha_rosa(t): concha(t, '#F07FA6', '#FFF0F4')
@pieza(430, 380, 520)
def concha_vainilla(t): concha(t, '#F7D77C', '#FFFBEA')
@pieza(480, 340, 560)
def cuernito(t):
    pts=[(40,262),(64,170),(136,92),(240,62),(344,92),(416,170),(440,262),(404,272),(352,214),(240,176),(128,214),(76,272)]
    c=curva(pts); t.pieza(c,'#C67F33',grosor=16,volumen=6)
    cx,cy=240,300
    for a0,a1,co in ((-172,-150,'#D9963F'),(-148,-126,'#E5A94F'),(-124,-101,'#D9963F'),(-99,-81,'#EDB860'),(-79,-56,'#D9963F'),(-54,-32,'#E5A94F'),(-30,-8,'#D9963F')):
        q=np.radians(np.linspace(a0,a1,12)); r=t.mascara(np.c_[np.r_[cx+330*np.cos(q),cx], np.r_[cy+330*np.sin(q),cy]],0)
        t.relleno(np.minimum(r,t.mascara(dentro_de(c,9),0)), co, 0, 2.8, 60, centro=(cx,cy+30,150), sombra=.3)
    t.puntadas(dentro_de(c,5),'#8A4F16',11,7,3.2,cerrar=True)
@pieza(440, 360, 520)
def oreja(t):
    m=[(220,300),(150,282),(74,232),(48,150),(82,84),(150,66),(206,104),(220,150)]
    c=curva(espejo(m,220)); t.pieza(c,'#D79543',grosor=12,volumen=4)
    for k in (-1,1):
        th=np.linspace(0,2*np.pi*2.35,150); R=92-th*5.6
        q=np.c_[220+k*(88+R*.82*np.cos(th+2.3)), 170+R*np.sin(th+2.3)]
        t.puntadas(q,'#8F4F14',15,5,5)
    t.puntadas(dentro_de(c,10),'#FFE7B8',10,7,3.6,cerrar=True)
    for x,y in puntos(21,26,80,270,34)[0]:
        X=60+(x-56)*.54
        if t.a[int(y*K),int(X*K)]>.9: t.hebra((X-2,y),(X+2,y+1),'#FFFDF4',4.6)
@pieza(520, 360, 600)
def marranito(t):
    c=curva([(40,196),(38,168),(62,158),(84,122),(128,96),(200,84),(280,78),(370,86),(436,122),(462,180),(450,232),(444,312,1),(386,312,1),(372,270),(290,280),(212,274),(202,312,1),(144,312,1),(136,266),(96,244),(62,226),(42,218)])
    t.pieza(c,'#A9602A',grosor=16,volumen=5)
    t.puntadas(dentro_de(c,11),'#FBE3B4',12,7,3.8,cerrar=True)
    t.puntadas(curva([(458,150),(484,136),(494,158),(476,170),(470,148),(500,126)],False),'#7A3B12',40,.5,7)
    o=curva([(124,108),(150,58),(170,54),(190,84),(196,124),(166,150),(138,140)]); t.pieza(o,'#C67A3C',grosor=8,volumen=2); t.puntadas(dentro_de(o,8),'#FBE3B4',8,6,3,cerrar=True)
    t.relleno(elipse(106,154,8.5),'#2B1206',0,2.2); t.hebra((103,150),(105,150),'#FFFFFF',3.4)
    t.nudo(52,184,'#5B2A0C',7); t.nudo(52,202,'#5B2A0C',7)
    t.puntadas(curva([(72,218),(92,222),(108,212)],False),'#5B2A0C',50,1,5)
    for x,y in ((250,140),(300,122),(350,146),(300,176),(402,182),(240,196),(350,214)):
        for g in (0,60,120): r=np.radians(g); t.hebra((x-9*np.cos(r),y-9*np.sin(r)),(x+9*np.cos(r),y+9*np.sin(r)),'#FBE3B4',3.6)
@pieza(520, 300, 600)
def bolillo(t):
    c=curva([(28,162),(74,126),(130,82),(260,56),(390,82),(446,126),(492,162),(446,196),(390,232),(260,250),(130,232),(74,196)])
    t.pieza(c,'#CE8736',grosor=20,volumen=7)
    g=curva([(118,158),(190,116),(270,104),(350,120),(404,152),(340,166),(260,158),(180,170)])
    t.relleno(g,'#F9E0A8',8,2.8,46,sombra=.5)
    q=curva([(110,160),(190,142),(270,132),(350,142),(410,154)],False)
    for i in range(6,len(q)-3,6): t.hebra(q[i]+(-7,-27),q[i]+(7,27),'#C21F3A',5.4)
    t.puntadas(dentro_de(c,12),HILO,13,8,3.8,cerrar=True)
# ---------- ropa ----------
@pieza(520, 520, 620)
def playera(t):
    m=[(260,96),(222,92),(196,70,1),(150,84),(104,110),(40,206,1),(110,252,1),(142,214,1),(142,470,1),(260,476)]
    c=curva(espejo(m,260)); 
    def rayas(s,q):
        b=((s.Y%62)<26)[...,None]; return np.where(b,hexa('#D7261E'),q)
    me=t.pieza(c,'#FFF9EC','punto',pint=rayas,grosor=6)
    cu=curva([(192,72,1),(222,106),(260,116),(298,106),(328,72,1),(312,66,1),(290,88),(260,95),(230,88),(208,66,1)]); t.pieza(cu,'#1E3F99',grosor=4)
    for q in ([(52,196),(118,240)],[(468,196),(402,240)],[(152,456),(260,462),(368,456)]): t.puntadas(curva(q,False),'#1E3F99',10,6,3.4)
    t.relleno(elipse(316,190,25,21),'#F2B01E',30,2.6); t.nudo(316,190,'#A65A22',14)
    for g in range(0,360,45): r=np.radians(g); t.hebra((316+17*np.cos(r),190+15*np.sin(r)),(316+30*np.cos(r),190+27*np.sin(r)),'#F2B01E',6)
@pieza(480, 600, 580)
def vestido(t):
    m=[(240,120),(206,112),(188,58,1),(158,58,1),(148,150),(168,236,1),(120,360),(56,528,1),(150,548),(240,552)]
    c=curva(espejo(m,240)); me=t.pieza(c,'#E3207B','manta',grosor=6)
    t.pieza(curva([(166,226,1),(240,236),(314,226,1),(318,252,1),(240,262),(162,252,1)]),'#F2B01E',grosor=3)
    r=np.random.default_rng(3)
    for x,y in ((206,316),(282,340),(156,392),(236,410),(330,410),(124,478),(200,488),(286,488),(368,490),(214,176),(270,182)):
        co=r.choice(['#FFF9EC','#F2B01E','#5BC2B0']); 
        for g in range(5): 
            a=np.radians(g*72+r.uniform(0,30)); t.relleno(elipse(x+9*np.cos(a),y+9*np.sin(a),8,5,np.degrees(a)),co,np.degrees(a),2.2,30,sombra=.2)
        t.nudo(x,y,'#1E3F99',6)
    t.puntadas(curva([(68,512),(150,530),(240,534),(330,530),(412,512)],False),'#FFF9EC',12,7,3.6)
    t.puntadas(curva([(166,80),(160,150),(176,220)],False),'#FFF9EC',9,6,3); t.puntadas(curva([(314,80),(320,150),(304,220)],False),'#FFF9EC',9,6,3)
@pieza(420, 620, 500)
def pantalon(t):
    m=[(210,62),(120,56,1),(100,170),(76,560,1),(120,568),(182,562,1),(206,250),(210,214)]
    c=curva(espejo(m,210)); t.pieza(c,'#33589F','mezclilla',grosor=6)
    N='#F2A52B'
    t.puntadas(curva([(112,94),(210,100),(308,94)],False),N,10,5,3.4)
    t.puntadas(curva([(210,104),(210,205)],False),N,10,5,3.4); t.puntadas(curva([(226,104),(224,160),(210,184)],False),N,10,5,3)
    for k in (0,1):
        f=lambda L:[((420-x) if k else x,y) for x,y in L]
        t.puntadas(curva(f([(112,150),(150,146),(168,106)]),False),N,9,5,3.2)
        t.puntadas(curva(f([(112,180),(92,400),(88,548)]),False),N,11,6,3.2)
        t.puntadas(curva(f([(86,542),(130,550),(176,544)]),False),N,10,5,3.4)
        x,y=f([(140,76)])[0]; t.pieza(curva([(x-6,54,1),(x+6,54,1),(x+6,104,1),(x-6,104,1)]),'#2A4A8A','mezclilla',grosor=2)
    t.relleno(elipse(210,80,10),'#D9963F',0,2.4)
    r=curva([(108,330,1),(170,326,1),(174,392,1),(104,396,1)]); t.pieza(r,'#D7261E',grosor=4,pint=lambda s,q:np.where((((s.X//9)+(s.Y//9))%2>0)[...,None],hexa('#FFF6E6'),q)); t.puntadas(dentro_de(r,3),N,9,5,3.4,cerrar=True)
@pieza(560, 520, 640)
def sudadera(t):
    m=[(280,104),(226,96),(186,92),(126,120),(76,240),(44,414,1),(108,430,1),(150,280,1),(152,462,1),(280,470)]
    c=curva(espejo(m,280)); t.pieza(c,'#1F9E8F',grosor=9,volumen=1.5)
    h=curva([(206,104),(212,62),(280,38),(348,62),(354,104),(320,136),(280,152),(240,136)]); t.pieza(h,'#178275',grosor=9)
    t.pieza(curva([(234,96),(280,64),(326,96),(306,124),(280,134),(254,124)]),'#0F5E55',grosor=4)
    b=curva([(196,330,1),(364,330,1),(388,408,1),(172,408,1)]); t.pieza(b,'#25AD9D',grosor=5); t.puntadas(dentro_de(b,8),'#FFF6E6',10,6,3.2,cerrar=True)
    for k in (-1,1): t.puntadas(curva([(280+k*20,140),(280+k*24,180),(280+k*20,222)],False),'#FFF6E6',90,1,6); t.nudo(280+k*20,226,'#FFF6E6',10)
    for q in ([(56,398),(108,412)],[(504,398),(452,412)],[(160,446),(280,454),(400,446)]): t.puntadas(curva(q,False),'#FFF6E6',10,6,3.4)
@pieza(460, 460, 540)
def falda(t):
    c=curva([(140,70,1),(230,78),(320,70,1),(372,220),(424,392,1),(330,416),(230,422),(130,416),(36,392,1),(88,220)])
    def cuadros(s,q):
        a=(s.X%54<27).astype(float)+(s.Y%54<27).astype(float); return q*(1-.5*a[...,None])+hexa('#F6C32C')*.5*a[...,None]
    t.pieza(c,'#FFF9EC','manta',grosor=6,pint=cuadros)
    t.pieza(curva([(136,64,1),(230,72),(324,64,1),(330,98,1),(230,108),(130,98,1)]),'#D7261E',grosor=4)
    for i in range(5): x=150+i*40; t.puntadas(curva([(x+2,112),(230+(x-230)*1.7,300)],False),'#D7261E',9,7,3)
    t.puntadas(curva([(48,374),(130,398),(230,404),(330,398),(412,374)],False),'#D7261E',12,7,3.8)
@pieza(380, 480, 440)
def calcetines(t):
    for dx,dy,co in ((70,10,'#B51E3C'),(0,0,'#F2B01E')):
        c=curva([(84+dx,60+dy,1),(172+dx,56+dy,1),(176+dx,240+dy),(196+dx,300+dy),(256+dx,344+dy),(262+dx,398+dy),(210+dx,418+dy),(140+dx,390+dy),(92+dx,330+dy),(82+dx,240+dy)])
        t.pieza(c,co,'punto',grosor=8); 
        t.pieza(curva([(80+dx,54+dy,1),(176+dx,50+dy,1),(178+dx,92+dy,1),(80+dx,96+dy,1)]),'#FFF9EC','pana',grosor=4)
        for k in range(3): t.puntadas(curva([(86+dx,130+k*34+dy),(130+dx,136+k*34+dy),(174+dx,128+k*34+dy)],False),'#FFF9EC',11,5,5)
        t.relleno(curva([(214+dx,322+dy),(256+dx,344+dy),(262+dx,398+dy),(214+dx,416+dy)]),'#1E3F99',60,2.6,30)
# ---------- cosas del agua ----------
@pieza(300, 300, 340)
def a_jamaica(t):
    for g in range(5):
        a=np.radians(g*72-90); c=elipse(150+58*np.cos(a),150+58*np.sin(a),66,44,g*72-90); t.pieza(c,['#C2143F','#D92152'][g%2],grosor=8,volumen=2)
        for k in (-.28,0,.28): t.puntadas([(150+28*np.cos(a+k),150+28*np.sin(a+k)),(150+104*np.cos(a+k*.8),150+104*np.sin(a+k*.8))],'#FF8FA8',12,5,3)
    t.relleno(elipse(150,150,25),'#6B0B24',0,2.5,30,centro=(150,150,30))
    t.puntadas([(150,150),(198,112)],'#F8D34A',60,1,7)
    for x,y in ((198,112),(206,120),(192,102),(206,106)): t.nudo(x,y,'#F8D34A',8)
@pieza(300, 300, 340)
def a_horchata(t):
    for k,(x,g) in enumerate(((118,-24),(166,-10))):
        r=np.radians(g); u=np.array([np.sin(r),-np.cos(r)]); v=np.array([u[1],-u[0]]); C=np.array([x,150.])
        q=[tuple(C+u*l+v*w)+(1,) for l,w in ((112,-21),(112,21),(-112,21),(-112,-21))]
        t.pieza(curva(q),'#A8592A',grosor=12,volumen=3)
        for w in (-9,0,9): t.puntadas([C+u*100+v*w,C-u*100+v*w],'#6E3315' if w else '#D9925A',16,6,3.4)
    for x,y,g in ((226,96,30),(246,150,80),(222,206,-30),(64,232,20),(258,222,60),(60,70,-50)): t.relleno(elipse(x,y,17,7.5,g),'#FFFBEF',g,2.3,40)
@pieza(300, 300, 340)
def a_tamarindo(t):
    q=curva([(56,206),(84,120),(140,140),(168,82),(232,96),(252,58)],False); 
    c=curva([(38,214),(46,150),(82,98),(118,96),(146,104),(166,62),(204,52),(234,60),(262,40),(272,66),(254,112),(222,136),(196,142),(178,176),(146,188),(112,178),(92,214),(62,240)])
    t.pieza(c,'#8A5226',grosor=14,volumen=6); t.puntadas(dentro_de(c,9),'#E6B273',10,7,3.4,cerrar=True)
    for x,y in ((86,146),(134,142),(182,104),(226,86)): t.relleno(elipse(x,y,17,14),'#5A2C10',30,2.4,30)
    for x,y in ((206,220),(246,200),(230,250)): t.relleno(elipse(x,y,17,13,20),'#4A220C',20,2.4,30)
def citrico(t, cas, blanco, pulpa, n=8, hilo='#FFFFFF'):
    t.pieza(elipse(150,150,118),cas,grosor=7,volumen=1); t.pieza(elipse(150,150,103),blanco,grosor=3,sombra=.15)
    for i in range(n):
        g=(i+.5)*2*np.pi/n; d=np.pi/n*.80
        a=np.linspace(g-d,g+d,14); q=np.r_[[(150+16*np.cos(g),150+16*np.sin(g))],np.c_[150+90*np.cos(a),150+90*np.sin(a)]]
        t.relleno(q,pulpa[i%len(pulpa)],0,2.5,28,centro=(150,150,62),sombra=.25)
@pieza(300, 300, 340)
def a_limon(t):
    citrico(t,'#3F8A24','#F4FBD9',['#A5D32F','#B7DE45'])
    for a in np.radians([20,110,200,250,330]): t.nudo(150+52*np.cos(a),150+52*np.sin(a),'#33413A',7)
@pieza(300, 300, 340)
def a_pepino(t):
    t.pieza(elipse(150,150,118),'#2F6B2A',grosor=7,volumen=1); m=t.pieza(elipse(150,150,103),'#D6EFA6',grosor=5)
    t.puntadas(elipse(150,150,84),'#8CC63F',13,7,3.6,cerrar=True); t.pieza(elipse(150,150,58),'#E9F7C9',grosor=4,sombra=.15)
    for i in range(9): g=i*2*np.pi/9; t.relleno(elipse(150+40*np.cos(g),150+40*np.sin(g),14,6.5,np.degrees(g)),'#FFFDF0',np.degrees(g),2.3,40)
    t.puntadas(elipse(150,150,110),'#7FB24E',8,12,4,cerrar=True)
@pieza(300, 300, 340)
def a_pina(t):
    c=curva([(150,34,1),(58,226,1),(104,256),(150,264),(196,256),(242,226,1)]); m=t.pieza(c,'#F6C32C',grosor=7,volumen=1.5)
    t.relleno(curva([(58,226,1),(104,256),(150,264),(196,256),(242,226,1),(250,246,1),(200,278),(150,286),(100,278),(50,246,1)]),'#A8692A',0,2.6,20)
    for k in (-.34,-.12,.12,.34): t.puntadas([(150+k*30,74),(150+k*230,246)],'#FFF0A8',12,7,4,dentro=m)
    for x,y in ((150,128),(126,180),(176,180),(150,222),(104,226),(198,226)): t.relleno(elipse(x,y,7,10),'#E09A14',90,2.3)
@pieza(320, 260, 360)
def a_sandia(t):
    t.pieza(curva(elipse(160,64,136,150,0,24,0,180).tolist()+[]) if False else np.r_[elipse(160,64,136,150,0,60,0,180)],'#2F7A35',grosor=7,volumen=1)
    t.pieza(np.r_[elipse(160,64,120,133,0,60,0,180)],'#EAF6C8',grosor=3,sombra=.15); m=t.pieza(np.r_[elipse(160,64,108,120,0,60,0,180)],'#EF3F4F',grosor=6)
    for x,y in ((104,98),(142,92),(182,96),(218,100),(122,132),(162,128),(200,134),(144,160),(178,160)): t.relleno(elipse(x,y,5,9),'#2B0F14',90,2.2)
    t.puntadas(np.r_[elipse(160,64,128,141,0,60,4,176)],'#8CC63F',9,9,4)
@pieza(300, 300, 340)
def a_maracuya(t):
    t.pieza(elipse(150,150,118,112),'#6A2350',grosor=10,volumen=2); t.pieza(elipse(150,150,98,93),'#FBE7C6',grosor=4,sombra=.2)
    t.relleno(elipse(150,150,82,77),'#F5A81C',25,2.8,24)
    for i,(R,n) in enumerate(((62,11),(38,7),(12,3))):
        for k in range(n): g=k*2*np.pi/n+i; x,y=150+R*np.cos(g),150+R*np.sin(g); t.relleno(elipse(x,y,9.5,6.5,np.degrees(g)),'#2A1410',np.degrees(g),2.2)
    t.puntadas(elipse(150,150,108,103),'#C67BA6',9,7,3.4,cerrar=True)
# ---------- escenario ----------
R4 = lambda x,y,w,h: curva([(x,y,1),(x+w,y,1),(x+w,y+h,1),(x,y+h,1)])
@pieza(1500, 330, 1900)
def cerros(t):
    for pts,co,hi in (([(-20,190),(140,120),(330,70),(520,130),(700,60),(900,120),(1100,50),(1300,110),(1520,80)],'#8CC7BE','#D6F0E6'),([(-20,250),(200,190),(430,230),(640,170),(860,225),(1080,165),(1290,215),(1520,170)],'#6FB39B','#CDEBC4')):
        q=curva(pts,False); t.pieza(np.r_[q,[(1520,360),(-20,360)]],co,grosor=6); t.puntadas(q+(0,13),hi,14,10,3.4)
@pieza(1500, 460, 2100)
def azoteas(t):
    P5='#1B2F78'
    casas=[(-10,230,190,'#F3A6B8'),(172,170,170,'#F7D98A'),(332,262,200,'#9FC7E8'),(524,206,176,'#F2B48C'),(690,276,170,'#C9B3E0'),(850,190,190,'#F7C3CF'),(1030,250,186,'#F6E0A0'),(1206,176,160,'#A7D7C5'),(1356,240,170,'#F3A98F')]
    # iglesia al fondo
    t.pieza(R4(436,120,74,220),'#FBEBCB',grosor=5); t.pieza(curva([(430,124,1),(436,78),(473,52),(510,78),(516,124,1)]),'#E58A2C',grosor=7,volumen=2)
    t.puntadas([(473,18),(473,54)],P5,60,1,5); t.puntadas([(461,30),(485,30)],P5,40,1,5); t.pieza(np.r_[elipse(473,168,15,18,0,30,180,360),[(488,204),(458,204)]],P5,grosor=2)
    for i,(x,y,w,co) in enumerate(casas):
        r=R4(x,y,w,280); t.pieza(r,co,['fieltro','manta'][i%2],grosor=5,sombra=.5,alto=5)
        t.pieza(R4(x-5,y-8,w+10,20),['#D7261E','#1E3F99','#F2B01E','#1F9E8F'][i%4],grosor=4); t.puntadas([(x+4,y+2),(x+w-4,y+2)],HILO,11,8,3)
        for k in range(2):
            vx=x+w*(.2+.42*k); vy=y+48; t.pieza(R4(vx,vy,w*.2,46),'#FFF6E6',grosor=3); t.pieza(R4(vx+5,vy+5,w*.2-10,36),['#3A5FA8','#F2C14A'][(i+k)%2],grosor=2,sombra=.2); t.puntadas([(vx+w*.1,vy+5),(vx+w*.1,vy+40)],HILO,30,1,3)
            t.puntadas([(vx-4,vy+52),(vx+w*.2+4,vy+52)],'#8A3B12',50,1,6)
            for m in range(4): t.nudo(vx+3+m*w*.055,vy+45,['#E3207B','#D7261E','#4E9A34'][m%3],7)
        if i in (0,3,5,8):   # tinaco
            tx=x+w*.62; t.pieza(curva([(tx,y-8,1),(tx,y-52),(tx+10,y-64),(tx+24,y-70),(tx+38,y-64),(tx+48,y-52),(tx+48,y-8,1)]),'#33406B',grosor=8,volumen=2)
            for m in (0,1): t.puntadas([(tx+3,y-24-m*16),(tx+45,y-24-m*16)],'#8FA0D0',50,1,4)
        if i in (1,6):   # antena
            ax=x+w*.7; t.puntadas([(ax,y-8),(ax,y-74)],P5,90,1,5)
            for m,l in enumerate((26,20,14)): t.puntadas([(ax-l,y-70+m*13),(ax+l,y-70+m*13)],P5,80,1,4)
        if i in (2,4,7):   # macetas
            for m in range(2):
                mx=x+w*.24+m*46
                for g in (-60,-25,10,45): q=np.radians(g-90+15); t.relleno(elipse(mx+20*np.cos(q),y-30+20*np.sin(q),19,7,np.degrees(q)),['#4E9A34','#3F8433'][m],np.degrees(q),2.4)
                t.pieza(curva([(mx-14,y-30,1),(mx+14,y-30,1),(mx+10,y-8,1),(mx-10,y-8,1)]),'#C4602E',grosor=4)
@pieza(420, 420, 420)
def sol(t):
    for i in range(16):
        a=i*np.pi/8; u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); C=np.array([210,210]); L=190 if i%2==0 else 164
        t.pieza(np.array([C+u*100+v*20,C+u*L,C+u*100-v*20]),['#F2B01E','#F08A2C'][i%2],grosor=5)
    t.pieza(elipse(210,210,112),'#F7C32E',grosor=14,volumen=4); t.puntadas(elipse(210,210,98),'#D9731A',12,8,4,cerrar=True)
@pieza(480, 260, 480)
def nube(t):
    c=curva([(60,210),(28,170),(62,124),(110,118),(134,66),(204,40),(268,66),(292,102),(352,86),(400,122),(412,150),(452,176),(424,214),(240,222)]); t.pieza(c,'#FFFDF8',grosor=16,volumen=6); t.puntadas(dentro_de(c,14),'#9CCFE6',13,9,3.8,cerrar=True)
@pieza(860, 190, 1100)
def plato(t):
    t.pieza(curva([(200,120),(430,112),(660,120),(610,166),(430,176),(250,166)]),'#C8D6EE',grosor=10)
    c=elipse(430,84,412,66); t.pieza(c,'#1E3F99',grosor=8,volumen=1); m=t.pieza(elipse(430,80,392,56),'#F4F8FF',grosor=8); t.pieza(elipse(430,86,290,34),'#DCE6F7',grosor=6,sombra=.1)
    r=np.random.default_rng(4)
    for _ in range(70): a=r.uniform(0,6.28); k=r.uniform(.76,.95); t.nudo(430+392*k*np.cos(a),80+56*k*np.sin(a),'#3E62B5',r.uniform(2.5,4.5),dentro=m)
@pieza(300, 200, 330)
def i_chile(t):
    c=curva([(66,70),(110,56),(180,74),(240,122),(276,170),(214,152),(146,132),(86,118)]); t.pieza(c,'#3F8F2F',grosor=14,volumen=5); t.puntadas(curva([(96,82),(160,94),(222,134)],False),'#C6E88A',12,8,4)
    t.puntadas(curva([(68,88),(46,72),(36,42)],False),'#2B5E22',60,1,10)
@pieza(260, 260, 300)
def i_cebolla(t):
    m=np.clip(t.mascara(elipse(130,130,108))-t.mascara(elipse(130,130,78)),0,1); t.pieza(m,'#C064A0',grosor=9,volumen=2)
    m=np.clip(t.mascara(elipse(130,130,92))-t.mascara(elipse(130,130,76)),0,1); t.pieza(m,'#F9E6F2',grosor=5,sombra=.2)
    m=np.clip(t.mascara(elipse(130,130,58))-t.mascara(elipse(130,130,36)),0,1); t.pieza(m,'#F3D3E6',grosor=7,volumen=1); t.puntadas(elipse(130,130,100),'#F6CFE4',10,8,3.4,cerrar=True)
@pieza(260, 260, 300)
def i_cilantro(t):
    t.puntadas(curva([(130,240),(136,180),(128,120)],False),'#3F8433',130,1,8); t.puntadas(curva([(134,190),(90,160)],False),'#3F8433',90,1,6); t.puntadas(curva([(134,176),(180,150)],False),'#3F8433',90,1,6)
    for x,y,s,co in ((130,80,1.15,'#4E9A34'),(72,138,.9,'#5FAF3C'),(192,132,.9,'#5FAF3C')):
        t.pieza(curva([(x,y+44*s),(x-26*s,y+30*s),(x-50*s,y+20*s),(x-36*s,y),(x-42*s,y-26*s),(x-18*s,y-24*s),(x,y-50*s),(x+18*s,y-24*s),(x+42*s,y-26*s),(x+36*s,y),(x+50*s,y+20*s),(x+26*s,y+30*s)]),co,grosor=6,volumen=1)
        for g in (-50,0,50): q=np.radians(g-90); t.puntadas([(x,y+30*s),(x+44*s*np.cos(q),y+10*s+44*s*np.sin(q))],'#CDEB9A',9,6,2.8)
def papel(t,co,dib):
    m=t.mascara(curva([(20,16,1),(200,16,1),(200,196,1),(180,216,1),(160,196,1),(140,216,1),(120,196,1),(100,216,1),(80,196,1),(60,216,1),(40,196,1),(20,216,1)]),.2)
    h=lambda *a: t.mascara(elipse(*a),.2)
    if dib==0:   # concha
        for g in (-40,-20,0,20,40): q=np.radians(g-90); m=m*(1-h(110+54*np.cos(q),146+54*np.sin(q),30,6,g-90))
    else:        # flor
        for g in range(8): q=np.radians(g*45); m=m*(1-h(110+36*np.cos(q),108+36*np.sin(q),20,8,g*45))
        m=m*(1-h(110,108,9,9))
    for x in (42,178):
        for y in (50,108,166): m=m*(1-h(x,y,7,10))
    for x in (76,110,144): m=m*(1-h(x,178,8,6))*(1-h(x,38,9,5))
    t.pieza(m,co,grosor=2.5)
def _pp(n,co,d):
    def f(t): papel(t,co,d)
    f.__name__=n; pieza(220,236,240)(f)
for n,co,d in (('pp1','#E3207B',0),('pp2','#F2B01E',1),('pp3','#1E3F99',0),('pp4','#D7261E',1),('pp5','#FFF6E6',0)): _pp(n,co,d)
# ---------- pinza de ropa ----------
@pieza(60, 130, 60)
def pinza(t):
    for x in (18,34): t.pieza(curva([(x-7,12,1),(x+7,12,1),(x+8,60),(x+5,118,1),(x-5,118,1),(x-8,60)]),'#E0B06A',grosor=5)
    t.puntadas([(10,56),(44,56)],'#7C8794',40,1,7)
# ---------- título ----------
FU = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'titulo.ttf')
def palabra(txt, color, hilo, tela='fieltro', tam=300):
    f = ImageFont.truetype(FU, tam*K); x0,y0,x1,y1 = f.getbbox(txt); mg=26
    w,h = (x1-x0)//K+2*mg, (y1-y0)//K+2*mg; t=Tela(w,h)
    im=Image.new('L',(t.W,t.H)); ImageDraw.Draw(im).text((mg*K-x0,mg*K-y0),txt,font=f,fill=255); m=gf(np.asarray(im)/255.,.7*K); m=np.clip((m-.5)*3+.5,0,1)
    t.pieza(m,color,tela,grosor=6,alto=4)
    # pespunte siguiendo la curva de nivel interior
    d=gf(edt(m>.5)/K,1.2*K); import contourpy
    for q in contourpy.contour_generator(z=d).lines(8.5):
        q=q/K
        if len(q)>60: t.puntadas(gfp(q[::3]),hilo,11,7,3.3)
    return t
def titulo(n):
    a={'t_ropa':('Ropa,','#E3207B','#FFF6E6','fieltro'),'t_pan':('pan y','#F2B01E','#8A3B12','fieltro'),'t_tortas':('tortas','#D7261E','#FFF6E6','fieltro')}[n]
    t=palabra(*a); t.guarda(f'{SAL}/{n}.webp',round(t.w*1.25)); return n
def hacer(n):
    import zlib, bordadora; bordadora.RNG=np.random.default_rng(zlib.crc32(n.encode())); 
    globals()['RNG']=bordadora.RNG
    if n.startswith('t_'): return titulo(n)
    f,w,h,an=P[n]; t=Tela(w,h); f(t); t.guarda(f'{SAL}/{n}.webp',an); return n
if __name__ == '__main__':
    todo = sys.argv[1:] or list(P)+['t_ropa','t_pan','t_tortas']
    with Pool(min(6, len(todo))) as p:
        for n in p.imap_unordered(hacer, todo): print(n, end=' ', flush=True)
