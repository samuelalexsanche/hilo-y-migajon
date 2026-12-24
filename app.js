/* Hilo y Migajón. Sin librerías: resortes, péndulos y agua hechos a mano. */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
const lim = (v, a, b) => Math.min(b, Math.max(a, v)), mez = (a, b, t) => a + (b - a) * t;
const NS = 'http://www.w3.org/2000/svg';
let velY = 0, ultY = scrollY;

/* solo trabaja lo que está en pantalla */
const vivos = new Set();
function escena(el, fn) { el.pinta = (t, dt, n = 1) => { while (n--) fn(t, dt); }; new IntersectionObserver(([e]) => e.isIntersecting ? vivos.add(el) : vivos.delete(el), { rootMargin: '80px' }).observe(el); }

/* ---------- profundidad: el puntero (o el aire, en el teléfono) mueve las capas ---------- */
let px = 0, py = 0, mx = 0, my = 0, raton = false;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { raton = true; mx = e.clientX / innerWidth * 2 - 1; my = e.clientY / innerHeight * 2 - 1; } }, { passive: true });
const muevePuntero = t => { if (!raton) { mx = Math.sin(t / 2600) * .55; my = Math.cos(t / 3400) * .4; } px += (mx - px) * .07; py += (my - py) * .07; };
$$('[data-vapor]').forEach(i => { i.outerHTML = '<svg class="vapor" viewBox="0 0 120 120" preserveAspectRatio="none" aria-hidden="true"><path d="M24 118C2 88 46 62 24 32S26 8 24 0"/><path d="M60 118C38 88 82 66 60 34S62 8 60 0"/><path d="M96 118C76 90 116 62 96 34S98 8 96 0"/></svg>'; });
const fondos = $$('.portada [data-prof]').map(el => ({ el, d: +el.dataset.prof })), palabras = $$('h1 img');
escena($('.portada'), t => {
  if (quieto) return;
  const y = Math.min(scrollY, innerHeight * 1.1);
  for (const f of fondos) f.el.style.translate = `${-px * f.d}px ${-py * f.d * .3 + y * (60 - f.d) / 110}px`;
  palabras.forEach((p, i) => p.style.transform = `translateY(${Math.sin(t / 900 + i * 1.1) * 4}px) rotateY(${px * 15}deg) rotateX(${-py * 11}deg) rotate(${Math.sin(t / 1300 + i * 2) * .7}deg)`);
});
if (!quieto) palabras.forEach((p, i) => p.animate([{ translate: '0 -70vh', rotate: (i % 2 ? 14 : -14) + 'deg' }, { translate: '0 0', rotate: '0deg', offset: .5, easing: 'cubic-bezier(.2,.6,.4,1)' }, { translate: '0 -26px', rotate: (i % 2 ? -2 : 2) + 'deg', offset: .7, easing: 'cubic-bezier(.6,0,.8,.5)' }, { translate: '0 0', rotate: '0deg' }], { duration: 900, delay: 90 + i * 130, easing: 'cubic-bezier(.5,0,.85,.5)', fill: 'backwards' }));

/* ---------- costura entre secciones ---------- */
const costuras = $$('[data-orilla]').map(s => {
  s.insertAdjacentHTML('afterbegin', '<i class="orilla"></i>');
  const id = 'c' + s.id, svg = document.createElementNS(NS, 'svg'); svg.setAttribute('class', 'costura'); svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = `<clipPath id="${id}"><rect x="-20" y="-30" height="110" width="0"/></clipPath><g clip-path="url(#${id})"><path class="hs"/><path class="h" stroke="${s.dataset.orilla}"/></g>
    <g class="aguja"><path d="M-30 9C-20 14-10 4 0 0" fill="none" stroke="${s.dataset.orilla}" stroke-width="3"/><path d="M0 2 74-15 2 9Z" fill="rgba(0,0,0,.25)" transform="translate(3 6)"/><path d="M-3-1C-3-5 2-6 6-6L76-17 6 5C1 6-3 3-3-1Z" fill="#E4EAF4"/><path d="M4-2 76-17 6 5Z" fill="#97A3BE"/><path d="M2-1 14-3.500" stroke="#3B4668" stroke-width="2.500" stroke-linecap="round"/></g>`;
  s.append(svg); return { s, svg, rect: $('rect', svg), aguja: $('.aguja', svg), p: 0 };
});
const ola = x => 22 + Math.sin(x / 210) * 4;
function trazaCosturas() {
  for (const c of costuras) { let d = `M-10 ${ola(-10)}`; for (let x = 20; x <= innerWidth + 30; x += 30) d += `L${x} ${ola(x).toFixed(1)}`; $$('path.h,path.hs', c.svg).forEach(p => p.setAttribute('d', d)); c.p = -1; }
}
function coseCosturas() {
  for (const c of costuras) {
    const y = c.s.getBoundingClientRect().top; if (y > innerHeight + 60 || y < -80) continue;
    const meta = quieto ? 1.2 : lim((innerHeight * .98 - y) / (innerHeight * .62), 0, 1) * 1.14;
    const p = c.p < 0 ? meta : c.p + (meta - c.p) * .16; if (Math.abs(p - c.p) < .0002) continue; c.p = p;
    const x = p * innerWidth; c.rect.setAttribute('width', x + 20);
    c.aguja.setAttribute('transform', `translate(${x} ${ola(x)}) rotate(${Math.sin(x / 27) * 9})`);
  }
}

/* ---------- tendedero ---------- */
const tend = $('.tendedero'), caminos = $$('.cuerda path');
const prendas = $$('.cuelga').map((el, i) => {
  const pin = +el.dataset.pin; for (const k of pin ? [-pin, pin] : [0]) { const im = new Image(60, 130); im.src = 'img/pinza.webp'; im.className = 'pinza'; im.alt = ''; im.style.left = 50 + k * 100 + '%'; im.style.top = el.dataset.top * 100 + '%'; el.append(im); }
  return { el, i, a: quieto ? 0 : (i % 2 ? -.26 : .26), w: 0, y: 0, vy: 0, toma: null };
});
let tw = 0, th = 0, viento = 0, filas = 1, bajo = 0;
function mideTend() {
  tw = tend.clientWidth; th = tend.clientHeight; const movil = tw <= 760;
  for (const p of prendas) { p.W = p.el.offsetWidth; p.H = p.el.offsetHeight; p.fx = +p.el.dataset.x; }
  /* en el teléfono hay dos cuerdas para que quepa todo */
  if (movil) prendas.forEach((p, j) => { p.fx = [.2, .52, .82, .235, .8, .55][j]; p.fila = j > 2 ? 1 : 0; }); else prendas.forEach(p => p.fila = 0);
  filas = movil ? 2 : 1; bajo = movil ? prendas[2].H * .98 + 26 : 0;
}
const altoCuerda = (fx, fila = 0) => (tw <= 760 ? 92 + fila * bajo : th * .16) + Math.sin(fx * Math.PI) * th * .035;
function pintaTend(t, dt) {
  viento = quieto ? 0 : Math.sin(t / 1700) * .5 + Math.sin(t / 730 + 1) * .25;
  const lineas = Array.from({ length: filas }, (_, f) => [[-20, altoCuerda(0, f) - 6]]);
  for (const p of prendas) { 
    if (p.toma) { p.w = (p.toma.a - p.a) * 14; p.a += (p.toma.a - p.a) * .35; p.vy += (p.toma.y - p.y) * 60 * dt; p.vy *= .8; }
    else { const g = 26 * (300 / Math.max(160, p.H)); p.w += (-g * Math.sin(p.a) - 1.5 * p.w + viento * (.75 + .3 * Math.sin(p.i * 2.1 + t / 900)) + velY * (p.i % 2 ? .055 : -.055)) * dt; p.a += p.w * dt; }
    p.vy += (-150 * p.y - 7 * p.vy + velY * 6) * dt; p.y += p.vy * dt; p.a = lim(p.a, -1.2, 1.2); p.y = lim(p.y, -26, 60);
    const x = p.fx * tw, y = altoCuerda(p.fx, p.fila) + p.y, top = p.el.dataset.top * p.H; lineas[p.fila].push([x, y]);
    p.el.style.transformOrigin = `50% ${top}px`; p.el.style.transform = `translate(${x - p.W / 2}px,${y - top}px) perspective(900px) rotate(${p.a}rad) rotateY(${quieto ? 0 : p.a * 1.5 + Math.sin(t / 1100 + p.i * 1.7) * .16}rad) skewX(${-p.w * 1.5}deg)`;
  }
  let d = ''; lineas.forEach((pts, f) => { pts.sort((a, b) => a[0] - b[0]).push([tw + 20, altoCuerda(1, f) - 6]);
    d += `M${pts[0]}`; for (let i = 1; i < pts.length; i++) { const [a, b] = pts[i - 1], [x, y] = pts[i]; d += `Q${(a + x) / 2} ${(b + y) / 2 + 9} ${x} ${y}`; } });
  caminos.forEach(c => c.setAttribute('d', d));
}
for (const p of prendas) {
  let x0, y0, movio;
  p.el.addEventListener('pointerdown', e => { if (quieto) return; x0 = e.clientX; y0 = e.clientY; movio = false; p.toma = { a: p.a, y: p.y, a0: p.a }; });
  addEventListener('pointermove', e => { if (!p.toma) return; const dx = e.clientX - x0; if (!movio && Math.abs(dx) > 6) { movio = true; } if (movio) { p.toma.a = lim(p.toma.a0 - dx / (p.H * .8), -1, 1); p.toma.y = lim((e.clientY - y0) * .35, -10, 50); } });
  const suelta = () => p.toma = null; addEventListener('pointerup', suelta); addEventListener('pointercancel', suelta);
  p.el.addEventListener('click', e => { if (movio) e.preventDefault(); }); p.el.addEventListener('dragstart', e => e.preventDefault());
  p.el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && !quieto) p.w += lim(-e.movementX * .12, -2.4, 2.4); });
}
escena(tend, pintaTend);

/* ---------- torta: se arma al bajar y se abre al cambiar de guisado ---------- */
const secT = $('.tortas'), caja = $('.torta'), capas = $$('.capa'), sueltos = $$('.suelto').map(el => ({ el, v: el.dataset.v.split(',').map(Number), g: +el.dataset.g })), vaporT = $('.vapor', caja), guis = $('.guisado');
let abre = 1, vAbre = 0, forzada = 0, tk = 1;
const mideTorta = () => tk = caja.offsetWidth / 700;
function pintaTorta(t, dt) {
  const r = secT.getBoundingClientRect(), largo = r.height - innerHeight, p = largo > 80 ? lim(-r.top / largo, 0, 1) : 1;
  const meta = quieto ? .25 : t < forzada ? 1 : 1 - lim((p - .12) / .6, 0, 1);
  vAbre += ((meta - abre) * 170 - vAbre * 15) * dt; abre += vAbre * dt;
  if (vaporT) vaporT.style.opacity = lim(1 - abre * 2.2, 0, .9);
  sueltos.forEach((s, i) => { const k = .86 + .24 * abre, fl = quieto ? 0 : 1, pr = 14 + i * 9;
    s.el.style.transform = `translate(-50%,-50%) translate(${s.v[0] * k * 700 * tk - px * pr}px,${s.v[1] * k * 800 * tk + fl * Math.sin(t / 1000 + i * 1.8) * 12 - py * pr - (p - .4) * (50 + i * 34)}px) rotate(${s.g + fl * Math.sin(t / 1400 + i) * 9 + p * 50}deg)`; });
  capas.forEach((c, i) => { const s = +c.dataset.s, flot = quieto ? 0 : Math.sin(t / 900 + i * 1.3) * 5 * lim(abre, 0, 1);
    c.style.transform = `translateX(${quieto ? 0 : px * (i - 2) * 9 * abre}px) translateY(${(+c.dataset.y + s * abre + flot) * tk}px) rotate(${(i % 2 ? 1 : -1) * abre * (c.classList.contains('plato') ? 0 : 2.2)}deg) scaleY(${1 - lim(-abre, 0, .2) * .8})`; });
}
escena(secT, pintaTorta);
let turno = 0;
/* los otros guisados se bajan cuando la persona empieza a bajar */
addEventListener('scroll', () => $$('[name=guisado]').forEach(r => new Image().src = `img/${r.dataset.img}.webp`), { once: true, passive: true });
$$('[name=guisado]').forEach(r => { const im = { src: `img/${r.dataset.img}.webp` };
  r.addEventListener('change', async () => {
    const yo = ++turno, src = im.src; if (quieto) { guis.src = src; return; }
    forzada = performance.now() + 620; const o = { duration: 210, easing: 'cubic-bezier(.55,0,.8,.4)', fill: 'forwards' };
    await guis.animate([{ translate: '0 0', opacity: 1 }, { translate: '46% 0', opacity: 0 }], o).finished; if (yo !== turno) return;
    guis.src = src; await guis.decode().catch(() => {}); if (yo !== turno) return;
    guis.getAnimations().forEach(a => a.cancel()); guis.animate([{ translate: '-46% 0', opacity: 0 }, { translate: '0 0', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.23,1,.32,1)' });
  }); });

/* ---------- agua ---------- */
const secA = $('.aguas'), lz = $('canvas', secA), g = lz.getContext('2d'), flotan = $('.flotan'), N = 64;
const col = new Float32Array(N), vel = new Float32Array(N); let aw = 0, ah = 0, dpr = 1, base = 0;
let vieja = null, nueva = { c: '#9E1238', e: quieto ? 1 : 0 }, boyas = [];
function mideAgua() { aw = secA.clientWidth; ah = secA.clientHeight; dpr = Math.min(devicePixelRatio || 1, 1.75); lz.width = aw * dpr; lz.height = ah * dpr; base = ah * (aw <= 760 ? .33 : .40); boyas.forEach(tamBoya); }
const alt = x => { const f = lim(x / aw, 0, 1) * (N - 1), i = Math.min(N - 2, f | 0); return mez(col[i], col[i + 1], f - i); };
const salpica = (x, f) => { const c = Math.round(x / aw * (N - 1)); for (let i = -3; i <= 3; i++) if (vel[c + i] !== undefined) vel[c + i] += f * Math.cos(i * .45); };
const claro = (h, k) => '#' + [1, 3, 5].map(i => Math.round(mez(parseInt(h.slice(i, i + 2), 16), 255, k)).toString(16).padStart(2, '0')).join('');
function ola2(t, x, fase) { return quieto ? Math.sin(x / 130 + fase) * 7 : Math.sin(x / 150 + t / 900 + fase) * 8 + Math.sin(x / 67 - t / 1300 + fase) * 4; }
const oscuro = (h, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(h.slice(i, i + 2), 16) * (1 - k)).toString(16).padStart(2, '0')).join('');
function grad(c, dy) { const q = g.createLinearGradient(0, base + dy - 20, 0, ah); q.addColorStop(0, c[0]); q.addColorStop(.3, c[1]); q.addColorStop(1, c[2]); return q; }
/* burbujas y gotas de hilo */
let burb = [], gotas = [];
function pintaBurbujas(t, dt, w) {
  if (quieto) return; if (burb.length < (aw <= 760 ? 12 : 26) && Math.random() < dt * 5) burb.push({ x: Math.random() * aw, y: ah + 20, r: 5 + Math.random() * 15, v: 45 + Math.random() * 60, f: Math.random() * 6 });
  const co = w.o ? '#FFFDF6' : claro(w.c, .55); g.lineCap = 'round';
  burb = burb.filter(b => { b.y -= b.v * dt; const x = b.x + Math.sin(t / 700 + b.f) * 10, sup = base + alt(b.x) + 14; if (b.y < sup + b.r) { salpica(b.x, -b.r * 1.6); return false; }
    g.globalAlpha = .75 * lim((ah - b.y) / 90, 0, 1); g.strokeStyle = co; g.lineWidth = 2.6; g.setLineDash([b.r * .62, b.r * .43]); g.beginPath(); g.arc(x, b.y, b.r, t / 900 + b.f, t / 900 + b.f + 6.28); g.stroke(); g.globalAlpha *= .22; g.fillStyle = '#fff'; g.fill(); return true; });
  g.setLineDash([]); g.globalAlpha = 1; g.fillStyle = w.c;
  gotas = gotas.filter(o => { o.vy += 1500 * dt; o.x += o.vx * dt; o.y += o.vy * dt; g.beginPath(); g.arc(o.x, o.y, o.r, 0, 7); g.fill(); return o.y < base + 30 || o.vy < 0; });
}
const brinca = (x, n, f) => { if (!quieto) for (let i = 0; i < n; i++) gotas.push({ x: x + (Math.random() - .5) * 60, y: base, vx: (Math.random() - .5) * 340, vy: -f * (.45 + Math.random() * .75), r: 3 + Math.random() * 7 }); };
function llena(t, e, color, fase, dy) {
  g.beginPath(); g.moveTo(0, ah); for (let x = 0; x <= aw + 12; x += 12) g.lineTo(x, mez(ah + 30, base, e) + dy + alt(x) + ola2(t, x, fase)); g.lineTo(aw, ah); g.fillStyle = Array.isArray(color) ? grad(color, dy) : color; g.fill();
}
function pespunte(t, e, color, dy) {
  g.save(); g.setLineDash([15, 12]); g.lineCap = 'round'; g.lineWidth = 4.5; g.strokeStyle = color; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowOffsetY = 2.5 * dpr; g.shadowBlur = 1.5 * dpr;
  g.beginPath(); for (let x = -10; x <= aw + 12; x += 12) g.lineTo(x, mez(ah + 30, base, e) + dy + alt(x) + ola2(t, x, 0)); g.stroke(); g.restore();
}
function capaAgua(t, w) { llena(t, w.e, claro(w.c, .38), 2.2, -15); llena(t, w.e, [claro(w.c, .2), w.c, oscuro(w.c, .16)], 0, 0); g.globalAlpha = .3; llena(t * .7, w.e, oscuro(w.c, .22), 4, ah * .13); llena(t * .5, w.e, oscuro(w.c, .3), 1, ah * .3); g.globalAlpha = 1; pespunte(t, w.e, w.o ? '#1B2F78' : '#FFF6E6', 20); }
function pintaAgua(t, dt) {
  const n = 2; for (let k = 0; k < n; k++) { for (let i = 0; i < N; i++) vel[i] += ((-col[i] * 26) + ((col[i - 1] ?? col[i]) + (col[i + 1] ?? col[i]) - 2 * col[i]) * 330 - vel[i] * 1.5) * dt / n; for (let i = 0; i < N; i++) col[i] = lim(col[i] + vel[i] * dt / n, -70, 70); }
  nueva.e = Math.min(1, nueva.e + (1.004 - nueva.e) * dt * 3.4); if (nueva.e > .998) vieja = null;
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, aw, ah); if (vieja) capaAgua(t, vieja); capaAgua(t, nueva); if (!vieja && nueva.e > .97) pintaBurbujas(t, dt, nueva);
  for (const b of boyas) { const x = b.x * aw + (quieto ? 0 : Math.sin(t / 2300 + b.f) * 14), sup = mez(ah + 30, base, nueva.e) + alt(x) + ola2(t, x, 0);
    if (b.y === null) b.y = -b.T * (1.2 + b.f); const meta = sup - b.T * .60;
    if (quieto) b.y = meta; else if (b.y > meta - 4 || b.toco) { if (!b.toco) { b.toco = true; salpica(x, b.vy * .22); brinca(x, 9, 620); } b.vy += ((meta - b.y) * 34 - b.vy * 3.4) * dt; } else b.vy += 1900 * dt;
    b.y += b.vy * dt; const pend = (alt(x + 30) - alt(x - 30) + ola2(t, x + 30, 0) - ola2(t, x - 30, 0)) / 60;
    b.el.style.transform = `translate(${x - b.T / 2}px,${b.y}px) rotate(${b.g + pend * 50 + (quieto ? 0 : Math.sin(t / 1500 + b.f * 2) * 7)}deg)`; }
}
function tamBoya(b) { b.T = b.s * lim(aw * .17, 96, 250); b.el.style.width = b.T + 'px'; }
function echa(img) {
  boyas.forEach(b => { if (quieto) return b.el.remove(); const f = b.el; f.animate([{ translate: '0 0', opacity: 1 }, { translate: '0 60vh', opacity: 0 }], { duration: 520, easing: 'cubic-bezier(.5,0,.9,.5)' }).onfinish = () => f.remove(); });
  boyas = (aw <= 760 ? [[.2, .92, -14, .3], [.56, 1.12, 18, .9], [.88, .8, 60, 1.6]] : [[.1, .8, -16, .4], [.3, 1.08, 22, 1.3], [.53, .72, -40, .2], [.73, 1.2, 8, 1], [.93, .86, 48, 1.9]]).map(([x, s, gi, f]) => {
    const el = new Image(); el.alt = ''; el.src = `img/${img}.webp`; flotan.append(el); const b = { el, x, s, g: gi, f, y: null, vy: 0, toco: false }; tamBoya(b); el.style.transform = 'translateY(-400px)'; return b; });
}
escena(secA, pintaAgua);
$$('[name=sabor]').forEach(r => r.addEventListener('change', () => {
  vieja = { ...nueva, e: Math.max(nueva.e, .9) }; const o = r.dataset.t === 'o'; nueva = { c: r.dataset.c, o, e: quieto ? 1 : 0 };
  secA.style.backgroundColor = claro(r.dataset.c, .87); secA.style.setProperty('--sobre', o ? '#1B2F78' : '#FFF6E6'); $('.sabor').textContent = r.value; echa(r.dataset.img); if (quieto) pintaAgua(0, 0);
}));
secA.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !quieto) { const y = e.clientY - secA.getBoundingClientRect().top; if (Math.abs(y - base) < 90) salpica(e.clientX, lim(e.movementY * 5 + Math.abs(e.movementX) * 1.4, -70, 70)); } });
secA.addEventListener('pointerdown', e => { if (!quieto && !e.target.closest('button,label')) { salpica(e.clientX, 260); brinca(e.clientX, 12, 700); } });

/* ---------- el pan cae sobre el mantel una sola vez ---------- */
if (!quieto) new IntersectionObserver(([e], o) => { if (!e.isIntersecting) return; o.disconnect();
  $$('.mantel img').forEach((im, i) => im.animate([{ translate: '0 -120px', scale: 1.12, opacity: 0 }, { translate: '0 0', scale: 1, opacity: 1, offset: .5, easing: 'ease-out' }, { translate: '0 -18px', offset: .72, easing: 'ease-in' }, { translate: '0 0' }], { duration: 620, delay: i * 85, easing: 'cubic-bezier(.5,0,.9,.6)', fill: 'backwards' }));
}, { threshold: .25 }).observe($('.mantel'));

/* ---------- perchero ---------- */
$('.ropa').insertAdjacentHTML('afterbegin', '<div class="ventana" aria-hidden="true"><i></i><i></i><i></i><i></i></div>');
$$('.perchero li').forEach(li => { const s = $('img', li).cloneNode(); s.alt = ''; s.className = 'prenda-sombra'; li.append(s); });
const ventana = $('.ventana'), per = $('.perchero'), ganchos = $$('li', per).map((el, i) => ({ el, s: $('.prenda-sombra', el), a: 0, w: 0, i })); let perT = 0, perX = 0, perV = 0, tira = null, inercia = 0;
escena(per, (t, dt) => {
  let ac = 0; if (t !== perT) { perT = t; if (!tira && Math.abs(inercia) > .3) { per.scrollLeft -= inercia; inercia *= .945; }   // una vez por cuadro
    const v = per.scrollLeft - perX; perX = per.scrollLeft; ac = lim(v - perV, -60, 60); perV = v; }
  if (quieto) return;
  for (const h of ganchos) { h.w += (-32 * Math.sin(h.a) - 1.9 * h.w + Math.sin(t / 1500 + h.i) * .22) * dt + ac * (.022 + h.i % 3 * .005) + velY * .03 * dt * (h.i % 2 ? 1 : -1); h.a = lim(h.a + h.w * dt, -.6, .6); h.el.style.transform = `perspective(1000px) rotate(${h.a}rad) rotateY(${h.a * 1.7 + Math.sin(t / 1300 + h.i * 1.9) * .2 + px * .16}rad)`; h.s.style.transform = `translate(${34 - px * 16 - h.a * 50}px,${30 - py * 8}px)`; }
  ventana.style.translate = `${px * -26}px 0`;
});
per.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button) return; tira = { x: e.clientX }; inercia = 0; per.classList.add('jala'); });
addEventListener('pointermove', e => { if (!tira) return; const d = e.clientX - tira.x; tira.x = e.clientX; per.scrollLeft -= d; inercia = mez(inercia, d, .5); });
addEventListener('pointerup', () => { tira = null; per.classList.remove('jala'); });

/* ---------- pedido ---------- */
const PRECIO = { torta: 90, agua: 40, pan: null }, pedido = new Map(), ficha = $('.ficha');
const nombre = l => l.tipo === 'torta' ? `Torta de ${l.n.toLowerCase()}` : l.tipo === 'agua' ? `Agua de ${l.n.toLowerCase()}` : l.n;
function agrega(tipo, n, img) {
  const k = tipo + n, l = pedido.get(k) || { tipo, n, c: 0 }; l.c++; pedido.set(k, l); pintaPedido(); vuela(img);
}
function vuela(img) {
  if (quieto || !img) return; const a = img.getBoundingClientRect(), b = ficha.getBoundingClientRect(), c = img.cloneNode(), T = Math.min(a.width, 260), e = T / a.width; c.className = 'vuela'; c.removeAttribute('style'); c.style.width = T + 'px'; document.body.append(c);
  const x0 = a.left + (a.width - T) / 2, y0 = a.top + a.height * (1 - e) / 2, bx = innerWidth - 90, by = innerHeight - 50, x1 = bx - T / 2, y1 = by - a.height * e / 2, xm = mez(x0, x1, .45), ym = Math.min(y0, y1) - 130;
  const q = u => [(1 - u) ** 2 * x0 + 2 * u * (1 - u) * xm + u * u * x1, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * ym + u * u * y1];
  c.animate(Array.from({ length: 13 }, (_, i) => { const u = i / 12, [x, y] = q(u); return { transform: `translate(${x}px,${y}px) rotate(${u * 40}deg) scale(${1 - u * .78})`, opacity: u > .9 ? 0 : 1 }; }), { duration: 680, easing: 'cubic-bezier(.45,.05,.55,.95)' }).onfinish = () => { c.remove(); ficha.animate([{ scale: 1 }, { scale: 1.09 }, { scale: 1 }], { duration: 260, easing: 'ease-out' }); };
}
function cuenta() { let total = 0, piezas = 0, pan = false; for (const l of pedido.values()) { piezas += l.c; if (PRECIO[l.tipo]) total += PRECIO[l.tipo] * l.c; else pan = true; } return { total, piezas, pan }; }
function pintaPedido(foco) {
  const { total, piezas, pan } = cuenta(), ul = $('.lineas'); ul.replaceChildren(...[...pedido].map(([k, l]) => {
    const li = document.createElement('li'), t = nombre(l);
    li.innerHTML = `<span></span><span class="cuantos"><button type="button" data-d="-1">−</button><b></b><button type="button" data-d="1">+</button></span><span></span>`;
    li.children[0].textContent = t; $('b', li).textContent = l.c; li.lastChild.innerHTML = PRECIO[l.tipo] ? `$${PRECIO[l.tipo] * l.c}` : '<small>En el local</small>';
    $$('button', li).forEach(b => { b.dataset.k = k; b.setAttribute('aria-label', (b.dataset.d > 0 ? 'Agregar otra pieza: ' : 'Quitar una pieza: ') + t); }); return li; }));
  $('.vacio').hidden = piezas > 0; $('.total').hidden = !piezas; $('.total strong').textContent = '$' + total; $('.total-nota').hidden = !pan; $('#copiar').hidden = !piezas; $('#copiar').textContent = 'Copiar mi pedido';
  ficha.hidden = !piezas; $('span', ficha).textContent = `Ver pedido (${piezas})`; $('strong', ficha).textContent = total ? '$' + total : '';
  if (foco) ($(`[data-k="${CSS.escape(foco[0])}"][data-d="${foco[1]}"]`) || $('.lineas button') || $('.vacio a')).focus({ preventScroll: true });
}
$('.lineas').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const l = pedido.get(b.dataset.k); l.c += +b.dataset.d; if (l.c < 1) pedido.delete(b.dataset.k); pintaPedido([b.dataset.k, b.dataset.d]); });
$('#agregar-torta').addEventListener('click', () => agrega('torta', $('[name=guisado]:checked').value, guis));
$('#agregar-agua').addEventListener('click', () => agrega('agua', $('[name=sabor]:checked').value, boyas[1]?.el));
$$('[data-pan]').forEach(b => b.addEventListener('click', () => agrega('pan', b.dataset.pan, $('img', b))));
$('#copiar').addEventListener('click', async e => {
  const { total, pan } = cuenta(), txt = ['Mi pedido en Hilo y Migajón:', ...[...pedido.values()].map(l => `${l.c} x ${nombre(l)}${PRECIO[l.tipo] ? ` ($${PRECIO[l.tipo] * l.c})` : ''}`), `Total: $${total}${pan ? ' más el pan' : ''}`].join('\n');
  try { await navigator.clipboard.writeText(txt); e.target.textContent = 'Pedido copiado'; } catch { e.target.textContent = 'No se pudo copiar. Toma una captura'; }
});
new IntersectionObserver(([e]) => ficha.classList.toggle('fuera', e.isIntersecting), { threshold: .12 }).observe($('.cierre'));

const etiq = $('.etiqueta');
if (!quieto) escena($('.cierre'), t => { etiq.style.transform = `perspective(1300px) rotateY(${px * 5}deg) rotateX(${-py * 4}deg) rotate(${Math.sin(t / 1900) * .35}deg)`; });

/* ---------- ciclo ---------- */
function mide() { mideTend(); mideTorta(); mideAgua(); trazaCosturas(); if (quieto) fijo(); }
function fijo() { pintaTend(0, 0); pintaTorta(0, 1 / 60); mide.listo = 1; abre = .25; pintaTorta(0, 0); pintaAgua(0, 0); coseCosturas(); }
let antes = 0;
function ciclo(t) {
  const paso = Math.min(.1, (t - antes) / 1000 || .016), n = Math.ceil(paso / .02), dt = paso / n; antes = t; const dy = scrollY - ultY; ultY = scrollY; velY = mez(velY, lim(dy, -70, 70), .3); muevePuntero(t);
  for (const el of vivos) el.pinta(t, dt, n); coseCosturas(); requestAnimationFrame(ciclo);
}
let anchoAntes = 0; const alCambiar = () => { if (innerWidth <= 760 && innerWidth === anchoAntes) return; anchoAntes = innerWidth; mide(); };
mideAgua(); alCambiar();
/* la fruta se baja hasta que el agua está cerca */
new IntersectionObserver(([e], o) => { if (e.isIntersecting) { o.disconnect(); if (!boyas.length) echa('a_jamaica'); if (quieto) pintaAgua(0, 0); } }, { rootMargin: '700px' }).observe(secA); addEventListener('load', mide); addEventListener('resize', alCambiar);
if (quieto) { addEventListener('scroll', coseCosturas, { passive: true }); } else requestAnimationFrame(ciclo);
