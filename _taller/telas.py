"""Mosaicos de tela sin costura (gris claro, se multiplican por el color) y torta armada de la portada."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
R=np.random.default_rng(5); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','img')
n=lambda a,b,w=360: (lambda q:q/q.std())(gf(R.standard_normal((w,w)),(a,b),mode='wrap'))
def sombra(t,f): a=((1-np.clip(t,0,1))*255).round().astype('uint8'); Image.fromarray(np.dstack([np.zeros((360,360,3),'uint8'),a]),'RGBA').save(S+f,quality=60,method=6,alpha_quality=70)
Y,X=np.mgrid[0:360,0:360]
a,b=np.sin(X*np.pi/3),np.sin(Y*np.pi/3); r=np.where(np.sign(a*b)>0,abs(a),abs(b))
t=.915+r*.055+n(.6,14)*.012+n(14,.6)*.012+n(30,30)*.008
sombra(t,'/tela.webp')
d=abs(np.sin((X+Y)*np.pi/6)); t=.80+d*.13+n(12,.7)*.03+n(26,26)*.02
sombra(t,'/mezclilla.webp')
im=Image.new('RGBA',(700,510))
for f,y in (('pan_abajo',340),('g_tinga',250),('jitomate',226),('lechuga',172),('pan_arriba',-10)):
    p=Image.open(f'{S}/{f}.webp').convert('RGBA'); p=p.resize((700,round(p.height*.7)),Image.LANCZOS); l=Image.new('RGBA',im.size); l.paste(p,(0,y)); im=Image.alpha_composite(im,l)
im.save(S+'/torta.webp',quality=88)
