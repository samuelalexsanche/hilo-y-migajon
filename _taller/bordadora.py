"""Máquina de bordar: convierte figuras en parches de fieltro, tela e hilo (numpy + scipy + Pillow)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, shift as nshift
K = 2
RNG = np.random.default_rng(7)
def hexa(c): c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)]) / 255.
def curva(pts, cerrada=True, n=14):
    """Curva suave por los puntos; un punto (x, y, 1) es esquina."""
    P = [np.array(p[:2], float) for p in pts]; E = [len(p) > 2 for p in pts]; N = len(P); out = []
    for i in range(N if cerrada else N - 1):
        a, b = P[i], P[(i+1) % N]
        ant = a if (E[i] or (not cerrada and i == 0)) else P[i-1]
        sig = b if (E[(i+1) % N] or (not cerrada and i == N-2)) else P[(i+2) % N]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        m0, m1 = (b-ant)/2, (sig-a)/2
        out.append((2*t**3-3*t**2+1)*a + (t**3-2*t**2+t)*m0 + (-2*t**3+3*t**2)*b + (t**3-t**2)*m1)
    if not cerrada: out.append(P[-1][None])
    return np.concatenate(out)
def elipse(cx, cy, rx, ry=None, g=0, n=90, a0=0, a1=360):
    ry = ry or rx; t = np.radians(np.linspace(a0, a1, n, endpoint=(a1-a0) < 360)); g = np.radians(g)
    x, y = rx*np.cos(t), ry*np.sin(t)
    return np.c_[cx+x*np.cos(g)-y*np.sin(g), cy+x*np.sin(g)+y*np.cos(g)]
def espejo(pts, cx): return pts + [((2*cx-p[0]),) + tuple(p[1:]) for p in reversed(pts) if abs(p[0]-cx) > .5]
class Tela:
    def __init__(s, w, h):
        s.memo = {}; s.ox = s.oy = 0; s.w, s.h = w, h; s.W, s.H = w*K, h*K
        s.rgb = np.zeros((s.H, s.W, 3), 'float32'); s.a = np.zeros((s.H, s.W), 'float32')
        s.Y, s.X = (np.mgrid[0:s.H, 0:s.W] / K).astype('float32')
    def ruido(s, sy, sx=None):
        k = (sy, sx or sy)
        if k not in s.memo:
            n = gf(RNG.standard_normal((s.H, s.W), dtype=np.float32), (k[0]*K, k[1]*K), truncate=3); s.memo[k] = n / (n.std()+1e-9)
        a, b = RNG.integers(0, s.H), RNG.integers(0, s.W); return np.roll(s.memo[k], (a, b), (0, 1))
    def mascara(s, pts, pelusa=.5, menos=None, dentro=None):
        im = Image.new('L', (s.W, s.H)); ImageDraw.Draw(im).polygon([tuple(p) for p in (np.asarray(pts, float)-(s.ox, s.oy))*K], fill=255)
        m = np.asarray(im)/255.
        if menos is not None: m = m*(1-menos)
        if dentro is not None: m = m*dentro
        m = gf(m, .9*K)
        return np.clip((m + s.ruido(.8)*.05*pelusa - .5)*3.2 + .5, 0, 1)
    def textura(s, tipo):
        """Devuelve (relieve, brillo) según la tela."""
        X, Y = s.X, s.Y
        if tipo == 'fieltro':
            f = s.ruido(.4, 1.6)*.7 + s.ruido(1.6, .4)*.7 + s.ruido(.6)
            return f*.075, 1 + f*.016 + s.ruido(5)*.022
        if tipo == 'manta':
            a, b = np.sin(X*np.pi/1.7), np.sin(Y*np.pi/1.7); q = np.sign(a*b)
            r = np.where(q > 0, np.abs(a), np.abs(b)); return r*.5, .93 + r*.10 + s.ruido(.5, 8)*.015 + s.ruido(8, .5)*.015
        if tipo == 'mezclilla':
            d = (X + Y*1.0) / 3.0; f = np.abs(np.sin(d*np.pi)); sl = s.ruido(9, .4)
            return f*.35, .88 + f*.2 + sl*.05 + s.ruido(18)*.05
        if tipo == 'punto':
            c = 7.; u = (X % c)/c - .5; v = (Y + np.abs(u)*c*1.1) % 5 / 5
            f = np.sin(v*np.pi) * np.clip(1.15-np.abs(np.abs(u)-.25)*3, 0, 1); return f*1.1, .80 + f*.28
        if tipo == 'pana':
            f = np.abs(np.sin(X*np.pi/7)); return f*1.3, .84 + f*.2 + s.ruido(1)*.02
    def capa(s, m, rgb, sombra=.38, alto=3):
        if sombra:
            sh = gf(nshift(m, (alto*K, alto*.55*K), order=0), alto*.85*K)
            s.rgb *= (1 - sombra*sh*(1-m))[..., None]
        s.rgb[...] = s.rgb*(1-m[..., None]) + rgb*m[..., None]; s.a[...] = np.maximum(s.a, m)
    def vista(s, pts, mg=24):
        """Recuadro alrededor de la figura: comparte memoria con el lienzo y se calcula mucho más rápido."""
        p = np.asarray(pts, float); x0, y0 = np.floor(p.min(0)-mg).astype(int); x1, y1 = np.ceil(p.max(0)+mg).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1); q = (slice(y0*K, y1*K), slice(x0*K, x1*K))
        v = object.__new__(Tela); v.memo = {}; v.ox, v.oy = x0, y0; v.w, v.h = x1-x0, y1-y0; v.W, v.H = v.w*K, v.h*K
        v.rgb, v.a, v.X, v.Y = s.rgb[q], s.a[q], s.X[q], s.Y[q]; return v, q
    def en_recuadro(s, fn, pts, k):
        if isinstance(pts, np.ndarray) and pts.shape == s.a.shape or hasattr(s, 'chica'): return None
        v, q = s.vista(pts); v.chica = True
        for n in ('dentro', 'menos'):
            if k.get(n) is not None: k[n] = k[n][q]
        m = getattr(v, fn)(pts, **k); t = np.zeros_like(s.a)
        if m is not None: t[q] = m
        return t
    def luz(s, h):
        gy, gx = np.gradient(gf(h, .5)); n = np.sqrt(gx**2+gy**2+1)
        return ((gx*.45 + gy*.62 + .64)/n) / .64      # luz desde arriba a la izquierda, plano = 1
    def pieza(s, pts, color, tela='fieltro', grosor=5, sombra=.38, alto=3, pint=None, menos=None, dentro=None, volumen=0):
        z = s.en_recuadro('pieza', pts, dict(color=color, tela=tela, grosor=grosor, sombra=sombra, alto=alto, pint=pint, menos=menos, dentro=dentro, volumen=volumen))
        if z is not None: return z
        m = pts if isinstance(pts, np.ndarray) and pts.shape == s.a.shape else s.mascara(pts, menos=menos, dentro=dentro)
        d = edt(m > .5); t = grosor*K
        h = t*.55*np.sqrt(1-(1-np.clip(d/t, 0, 1))**2)
        if volumen:   # panza suave, calculada en chico para que sea rápida
            q = gf(np.sqrt(np.clip(d[::8, ::8]/(d.max()+1), 0, 1)), 1.7*K)
            h = h + volumen*K*8*np.asarray(Image.fromarray(q.astype('float32')).resize((s.W, s.H), Image.BICUBIC))
        r, b = s.textura(tela); L = np.clip(s.luz(h + r*K), .45, 1.5)
        c = hexa(color)[None, None] * np.ones((s.H, s.W, 1))
        if pint is not None: c = pint(s, c)
        L = 1 + (L-1)*.62
        s.capa(m, np.clip(c*(L*b)[..., None] + np.clip(L-1.1, 0, 1)[..., None]*.12, 0, 1), sombra, alto); return m
    def relleno(s, pts, color, ang=20, p=2.6, largo=26, centro=None, sombra=.4, alto=1.6, dentro=None, var=.07):
        """Bordado de relleno: hilos paralelos (o radiales) con brillo."""
        z = s.en_recuadro('relleno', pts, dict(color=color, ang=ang, p=p, largo=largo, centro=centro, sombra=sombra, alto=alto, dentro=dentro, var=var))
        if z is not None: return z
        m = pts if isinstance(pts, np.ndarray) and pts.shape == s.a.shape else s.mascara(pts, .3, dentro=dentro)
        if centro:
            dx, dy = s.X-centro[0], s.Y-centro[1]; rr = np.hypot(dx, dy); u = np.arctan2(dy, dx)*centro[2]; v = rr
        else:
            g = np.radians(ang); u = -s.X*np.sin(g)+s.Y*np.cos(g); v = s.X*np.cos(g)+s.Y*np.sin(g)
        u = u + s.ruido(7)*.25 + 4000; i = np.floor(u/p).astype(int); f = u/p - i
        R = np.random.default_rng(3).random(9000); r1 = R[i % 9000]; r2 = R[(i*7+13) % 9000]
        per = np.sin(np.clip(f, 0, 1)*np.pi)**.6
        j = ((v + r2*largo) % largo)/largo; jun = 1 - .22*np.exp(-((j-.5)*largo/.9)**2)
        d = edt(m > .5); dom = np.sqrt(np.clip(d/(7*K), 0, 1))
        L = (.55 + .5*per) * jun * (1 + (r1-.5)*2*var) * (.80+.24*dom)
        sheen = per * np.exp(-((j-.22)*3.2)**2) * .13
        s.capa(m, np.clip(hexa(color)*L[..., None] + sheen[..., None], 0, 1), sombra, alto)
    def puntadas(s, linea, color, largo=11, hueco=6, ancho=3.4, dentro=None, cerrar=False, jit=.5):
        """Pespunte: cada puntada es un hilo con volumen, sombra y torsión."""
        q = np.asarray(linea, float)
        if cerrar: q = np.r_[q, q[:1]]
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        paso = largo+hueco; n = max(1, round(L[-1]/paso)); paso = L[-1]/n
        for k in range(n):
            a, b = k*paso + hueco/2 + RNG.normal()*jit, (k+1)*paso - hueco/2 + RNG.normal()*jit
            A = np.array([np.interp(a, L, q[:, 0]), np.interp(a, L, q[:, 1])]) + RNG.normal(size=2)*jit*.5
            B = np.array([np.interp(b, L, q[:, 0]), np.interp(b, L, q[:, 1])]) + RNG.normal(size=2)*jit*.5
            s.hebra(A, B, color, ancho, dentro)
    def hebra(s, A, B, color, w=3.4, dentro=None):
        A, B = np.asarray(A, float), np.asarray(B, float); mg = w+7
        x0, x1 = int(max(0, (min(A[0], B[0])-mg)*K)), int(min(s.W, (max(A[0], B[0])+mg)*K))
        y0, y1 = int(max(0, (min(A[1], B[1])-mg)*K)), int(min(s.H, (max(A[1], B[1])+mg)*K))
        if x1 <= x0 or y1 <= y0: return
        X, Y = s.X[y0:y1, x0:x1], s.Y[y0:y1, x0:x1]; D = B-A; l2 = D@D+1e-6; l = l2**.5
        def dist(ox, oy, r):
            t = np.clip(((X-A[0]-ox)*D[0]+(Y-A[1]-oy)*D[1])/l2, 0, 1)
            return np.hypot(X-A[0]-ox-t*D[0], Y-A[1]-oy-t*D[1])/r, t
        reg = s.rgb[y0:y1, x0:x1]
        hoyo = np.clip(1.25-dist(0, 0, w*.72)[0], 0, 1); sh = np.clip(1.6-dist(w*.28, w*.5, w*.62)[0], 0, 1)
        z = 1 if dentro is None else dentro[y0:y1, x0:x1]
        reg *= (1-.30*hoyo*z)[..., None]; reg *= (1-.34*np.clip(sh, 0, 1)*z)[..., None]
        d, t = dist(0, 0, w*.5*(1)); m = np.clip((1-d)*w*.5*K+.5, 0, 1)
        if dentro is not None: m = m*dentro[y0:y1, x0:x1]
        lado = ((X-A[0])*-D[1]+(Y-A[1])*D[0])/l/(w*.5)
        if D[0] < 0 or (abs(D[0]) < 1e-6 and D[1] < 0): lado = -lado
        tor = np.sin((t*l/w*1.5 + lado*.55)*np.pi*1.25)
        br = .98 - .26*np.clip(d, 0, 1)**2 - lado*.13 + tor*.09 - .16*np.abs(t*2-1)**6
        c = np.clip(hexa(color)*br[..., None] + (np.exp(-((lado+.35)*2.6)**2)*.10)[..., None], 0, 1)
        s.rgb[y0:y1, x0:x1] = reg*(1-m[..., None]) + c*m[..., None]
        s.a[y0:y1, x0:x1] = np.maximum(s.a[y0:y1, x0:x1], m)
    def nudo(s, x, y, color, r=4, dentro=None):
        for g in (0, 60, 120):
            g = np.radians(g + RNG.uniform(-20, 20)); v = np.array([np.cos(g), np.sin(g)])*r*.55
            s.hebra((x, y)-v, (x, y)+v, color, r*1.05, dentro)
    def recorte(s):
        """Parche dentro del cual quedó todo (para bordar encima sin salirse)."""
        return s.a.copy()
    def guarda(s, ruta, ancho=None, q=86, sombra=True, vuelta=False):
        a = s.a; rgb = s.rgb
        if sombra:
            sh = .30*gf(nshift(a, (5*K, 3*K), order=0), 5*K) + .22*gf(nshift(a, (1.5*K, 1*K), order=0), 1.3*K)
            sh = np.clip(sh, 0, .6)*(1-a); t = a+sh
            rgb = (rgb*a[..., None] + np.array([.07, .06, .16])*sh[..., None])/np.maximum(t, 1e-4)[..., None]; a = t
        im = Image.fromarray((np.dstack([rgb, a]).clip(0, 1)*255).astype('uint8'), 'RGBA')
        w = ancho or s.w; im = im.resize((w, round(s.h*w/s.w)), Image.LANCZOS)
        if ruta: im.save(ruta, quality=q, method=6, alpha_quality=85) if ruta.endswith('webp') else im.save(ruta)
        return im
def dentro_de(pts, k):
    """Contorno metido k unidades (para el pespunte de orilla)."""
    p = np.asarray(pts, float); q = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .05]]
    # remuestreo parejo para normales estables
    c = np.r_[q, q[:1]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; n = int(L[-1]/4); t = np.linspace(0, L[-1], n, endpoint=False)
    q = np.c_[np.interp(t, L, c[:, 0]), np.interp(t, L, c[:, 1])]
    tg = np.roll(q, -1, 0)-np.roll(q, 1, 0); tg /= np.hypot(*tg.T)[:, None]+1e-9
    ar = np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]); sg = 1 if ar > 0 else -1
    r = q + k*sg*np.c_[-tg[:, 1], tg[:, 0]]
    # quita los puntos que quedaron demasiado cerca del borde (esquinas cóncavas)
    from scipy.spatial import cKDTree
    d, _ = cKDTree(q).query(r); r = r[d > k*.86]
    return gfp(r)
def gfp(r):
    e = np.r_[r[-3:], r, r[:3]]; w = np.array([1, 2, 3, 2, 1])/9
    return np.c_[np.convolve(e[:, 0], w, 'same'), np.convolve(e[:, 1], w, 'same')][3:-3]
