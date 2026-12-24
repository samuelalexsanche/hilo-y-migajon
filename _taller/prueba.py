from bordadora import *
import sys
# prueba: concha
t=Tela(420,400)
c=elipse(210,200,170,160); t.pieza(c,'#C98436',volumen=5)
top=elipse(210,190,146,134); m=t.pieza(top,'#F08BA8',volumen=3)
for a in (-52,-26,0,26,52):
    x=210+a*2.3; t.puntadas(curva([(210+a*.3,312),(210+a*1.2,230),(x,78)],False),'#FFF3EA',12,5,4,dentro=m)
t.puntadas(dentro_de(c,11),'#7A4312',11,7,3,cerrar=True)
f=ImageFont.truetype
im=Image.new('RGBA',(900,420),'#A9D8C8'); a=t.guarda(None); im.alpha_composite(a,(0,0))
u=Tela(420,400); r=curva([(60,60,1),(360,60,1),(360,340,1),(60,340,1)]); u.pieza(r,'#2C4F96','mezclilla'); u.puntadas(dentro_de(r,14),'#F2A52B',12,6,3.4,cerrar=True); u.relleno(elipse(210,200,80,70),'#D7261E',30); 
for i in range(8): u.nudo(130+i*22,310,'#FFF3EA',5)
im.alpha_composite(u.guarda(None),(440,0)); im.save(sys.argv[1])
