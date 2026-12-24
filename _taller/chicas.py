"""Versiones a menor ancho (-m) de la portada para celular."""
import os
from PIL import Image

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
ANCHOS = dict(t_ropa=560, t_pan=560, t_tortas=760, torta=460, playera=330, concha_rosa=260, vestido=320, pantalon=280, calcetines=250, azoteas=1050, cerros=760)
for n, w in ANCHOS.items():
    i = Image.open(f'{S}/{n}.webp')
    i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(f'{S}/{n}-m.webp', quality=78, method=6, alpha_quality=80)
print('total portada celular', sum(os.path.getsize(f'{S}/{n}-m.webp') for n in ANCHOS))
