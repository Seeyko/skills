// Moteur d'image : chaque image est une fonction du temps. Rien ne dépend de l'horloge, donc tout se rejoue à l'identique.
// Une page définit film({...}) ; render.cjs demande les images une par une.
const TAU = Math.PI * 2;
let W, H, FPS, F, canvas, ctx;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const bezier = (x1, y1, x2, y2) => x => {
  if (x <= 0) return 0; if (x >= 1) return 1;
  let lo = 0, hi = 1, s = x;
  for (let i = 0; i < 22; i++) { const c = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3; if (c < x) lo = s; else hi = s; s = (lo + hi) / 2; }
  return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3;
};
const ease = {
  out: bezier(.16, 1, .3, 1),      // arrive vite, se pose : une apparition
  inOut: bezier(.76, 0, .24, 1),   // part et s'arrête net : un déplacement de caméra
  in: bezier(.7, 0, .84, 0),       // accélère : ce qui sort, ou la fin d'une montée
  soft: bezier(.45, 0, .15, 1),    // dérive lente
};
const spring = (t, hz = 2.2, damp = .55) => { if (t <= 0) return 0; const w = TAU * hz, d = w * Math.sqrt(1 - damp * damp); return 1 - Math.exp(-damp * w * t) * (Math.cos(d * t) + damp * w / d * Math.sin(d * t)); };
const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(rnd(i), rnd(i + 1), u) * 2 - 1; };
const layer = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const onLayer = draw => { const c = layer(), keep = ctx; ctx = c.getContext('2d', { willReadFrequently: true }); try { draw(); } finally { ctx = keep; } return c; };
const stamp = c => { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, 0, 0); ctx.restore(); };
const scoped = f => { ctx.save(); try { f(); } finally { ctx.restore(); } };

// ——— Images et vidéos : F.images = { nom: 'a.jpg' }, F.clips = { nom: { dir: 'clips/rue', n: 90, fps: 30, ext: 'jpg' } } (images 0001.jpg…)
// Au premier passage une image pas encore chargée est un carré vide, puis frame() la charge et redessine.
const store = new Map(), wanted = new Set();
function pic(url) { const i = store.get(url); if (!i) wanted.add(url); return i || (pic.blank ||= layer(1, 1)); }
const image = name => pic(F.images[name]);
const clip = (name, t, speed = 1) => { const c = F.clips[name], i = clamp(Math.floor(t * speed * c.fps), 0, c.n - 1); return pic(`${c.dir}/${String(i + 1).padStart(4, '0')}.${c.ext || 'jpg'}`); };
async function fetchWanted() {
  await Promise.all([...wanted].map(async u => { const i = new Image(); i.src = u; try { await i.decode(); } catch { throw new Error('image illisible : ' + u); } store.set(u, i); }));
  wanted.clear();
  if (store.size > 260) for (const k of [...store.keys()].slice(0, store.size - 200)) store.delete(k);
}
// Remplit un cadre. focus = le point de l'image à garder visible.
function cover(i, x = 0, y = 0, w = W, h = H, { focus = [.5, .5], zoom = 1 } = {}) {
  if (!i) return; const s = Math.max(w / i.width, h / i.height) * zoom, sw = w / s, sh = h / s;
  ctx.drawImage(i, clamp(focus[0] * i.width - sw / 2, 0, i.width - sw), clamp(focus[1] * i.height - sh / 2, 0, i.height - sh), sw, sh, x, y, w, h);
}
// Match cut : pose le point « at » de l'image (0 à 1) sur le point « to » de l'écran, avec un repère de largeur « span » (0 à 1) ramené à « px » pixels.
// Pour des visages : at = le milieu des yeux, span = la distance entre les yeux.
function pin(i, { at, span, to = [W / 2, H / 2], px }) { if (!i) return; const s = px / (span * i.width); ctx.drawImage(i, to[0] - at[0] * i.width * s, to[1] - at[1] * i.height * s, i.width * s, i.height * s); }

// ——— Rythme
// Durées de plans en images, qui raccourcissent : accel(13, 2, 18) → [13,12,11,…,2]
const accel = (from, to, n, power = .6) => Array.from({ length: n }, (_, i) => Math.max(1, Math.round(from * Math.pow(to / from, Math.pow(i / (n - 1), power)))));
// Où en est-on dans une rafale ? → [numéro du plan, avancée 0 à 1 dans ce plan]. lengths en images.
function burst(t, t0, lengths) { let f = (t - t0) * FPS + 1e-4; for (let i = 0; i < lengths.length; i++) { if (f < lengths[i]) return [i, clamp(f / lengths[i])]; f -= lengths[i]; } return [lengths.length - 1, 1]; }

// ——— Texte
const font = (size, { family = F.font, weight = 500, italic = false } = {}) => `${italic ? 'italic ' : ''}${weight} ${size}px ${family}`;
function setFont(size, o = {}) { ctx.font = font(size, o); ctx.letterSpacing = (o.track ?? -.02) * size + 'px'; ctx.textBaseline = 'alphabetic'; }
const width = (s, size, o) => { ctx.save(); setFont(size, o); const w = ctx.measureText(s).width; ctx.restore(); return w; };
function text(s, x, y, size, o = {}) { scoped(() => { setFont(size, o); ctx.textAlign = o.align || 'center'; ctx.fillStyle = o.color || F.ink; ctx.globalAlpha *= o.alpha ?? 1; ctx.fillText(s, x, y); }); }
// Phrase centrée qui arrive mot par mot. *un ou plusieurs mots* = passage mis en valeur (options em). t0 = premier mot, step = écart entre deux mots, ou une liste d'instants.
function words(s, t, x, y, size, { t0 = 0, step = .12, em = {}, rise = .5, ...o } = {}) {
  let on = false; const list = s.split(' ').map(w => { if (w.startsWith('*')) on = true; const r = { s: w.replaceAll('*', ''), o: on ? { ...o, ...em } : o }; if (w.endsWith('*')) on = false; return r; });
  const gap = width('n n', size, o) - width('nn', size, o), ws = list.map(w => width(w.s, size, w.o)), total = ws.reduce((a, b) => a + b, 0) + gap * (list.length - 1);
  let cx = x - total / 2;
  list.forEach((w, i) => { const p = ease.out(seg(t, Array.isArray(step) ? step[i] : t0 + i * step, (Array.isArray(step) ? step[i] : t0 + i * step) + .45)); if (p > 0) text(w.s, cx, y + (1 - p) * rise * size, size, { ...w.o, align: 'left', alpha: clamp(p * 1.6) }); cx += ws[i] + gap; });
}
// Texte tapé : renvoie le début de la phrase à l'instant t
const typed = (s, t, t0, cps = 22) => s.slice(0, clamp(Math.floor((t - t0) * cps), 0, s.length));
// Compteur : monte vite puis freine. log = true quand l'échelle change (de 40 à 90 000)
const count = (t, a, b, from, to, log = false) => { const p = ease.out(seg(t, a, b)); return log ? from * Math.pow(to / from, p) : lerp(from, to, p); };
// Masque de texte ou de forme : draw() ne se voit qu'à l'intérieur de shape()
function mask(shape, draw) { stamp(onLayer(() => { shape(); ctx.globalCompositeOperation = 'source-in'; const c = onLayer(draw); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, 0, 0); })); }
// Surligneur derrière un texte, de gauche à droite
function marker(x, y, w, h, p, color) { scoped(() => { ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(x, y, w * ease.inOut(p), h, h * .12); ctx.fill(); }); }

// ——— Caméra et mouvement
function camera(cx, cy, zoom = 1, rot = 0) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(W / 2, H / 2); ctx.rotate(rot); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy); }
const screen = () => ctx.setTransform(1, 0, 0, 1, 0, 0);
// Secousse qui s'éteint. À appeler avant de dessiner.
function shake(t, t0, px = 14, d = .35) { const u = t - t0; if (u < 0 || u > d) return; const k = px * (1 - u / d) ** 2; ctx.translate(noise(u * 40) * k, noise(u * 40 + 99) * k); }
// Mouvement de main : keys = [[t, x, y], …], vitesse en cloche et trajet un peu courbe
function hand(t, keys, bow = .12) {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) { const [t1, x1, y1] = keys[i], [t0, x0, y0] = keys[i - 1]; if (t < t1) { const p = seg(t, t0, t1), e = p ** 3 * (10 - 15 * p + 6 * p * p), b = Math.sin(Math.PI * e) * bow; return [x0 + (x1 - x0) * e - (y1 - y0) * b, y0 + (y1 - y0) * e + (x1 - x0) * b]; } }
  return keys.at(-1).slice(1);
}
const press = (t, tc) => clamp(1 - Math.abs(t - tc) / .09);
function cursor(x, y, down = 0, s = 1) { scoped(() => { ctx.translate(x, y); ctx.scale(s * (1 - .15 * down), s * (1 - .15 * down)); ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 5; ctx.beginPath(); for (const [a, b] of [[0, 0], [0, 33], [8.6, 25.6], [14.4, 38.6], [21, 35.6], [15.4, 23.2], [26, 22.6]]) ctx.lineTo(a, b); ctx.closePath(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.shadowColor = 'transparent'; ctx.lineWidth = 2.2; ctx.lineJoin = 'round'; ctx.strokeStyle = '#111'; ctx.stroke(); }); }
// Reflet qui passe sur une forme. shape() dessine la forme, p va de 0 à 1.
function sweep(shape, p, { color = 'rgba(255,255,255,.85)', size = .16, angle = .35 } = {}) {
  if (p <= 0 || p >= 1) return;
  const x = lerp(-size, 1 + size, p) * W;
  stamp(onLayer(() => { shape(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-in'; const dx = Math.cos(angle) * size * W, dy = Math.sin(angle) * size * W, g = ctx.createLinearGradient(x - dx, H / 2 - dy, x + dx, H / 2 + dy); g.addColorStop(0, 'transparent'); g.addColorStop(.5, color); g.addColorStop(1, 'transparent'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }));
}
function glow(x, y, r, color, a = 1) { scoped(() => { ctx.globalAlpha *= a; ctx.globalCompositeOperation = 'lighter'; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, color); g.addColorStop(1, 'transparent'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }); }

// ——— Effets sur l'image déjà dessinée. À appeler en fin de plan, toujours dosés par une valeur de 0 à 1 qui varie.
const copy = () => { const c = layer(); c.getContext('2d').drawImage(ctx.canvas, 0, 0); return c; };
const pixels = f => { const d = ctx.getImageData(0, 0, W, H); f(d.data, d); ctx.putImageData(d, 0, 0); };
const fx = {
  // Flou de zoom : on plonge vers (x, y)
  zoomBlur(a, x = W / 2, y = H / 2, n = 14) { if (a <= 0) return; const c = copy(); scoped(() => { screen(); for (let i = 1; i <= n; i++) { const s = 1 + a * i / n; ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(c, x - x * s, y - y * s, W * s, H * s); } }); },
  // Fouetté : bavure dans une direction. dx, dy en pixels.
  whip(dx, dy = 0, n = 20) { if (Math.hypot(dx, dy) < 2) return; const c = copy(); scoped(() => { screen(); for (let i = 1; i <= n; i++) { const u = i / n - .5; ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(c, dx * u, dy * u); } }); },
  // Couleurs fausses qui redeviennent vraies : stops = ['#120030', '#ff3c00', …] du noir au blanc
  gradientMap(stops, a = 1) { if (a <= 0) return; const l = layer(256, 1), g = l.getContext('2d'), q = g.createLinearGradient(0, 0, 256, 0); stops.forEach((c, i) => q.addColorStop(i / (stops.length - 1), c)); g.fillStyle = q; g.fillRect(0, 0, 256, 1); const T = g.getImageData(0, 0, 256, 1).data; pixels(d => { for (let i = 0; i < d.length; i += 4) { const v = (d[i] * 77 + d[i + 1] * 150 + d[i + 2] * 29 >> 8) * 4; for (let k = 0; k < 3; k++) d[i + k] += (T[v + k] - d[i + k]) * a; } }); },
  gray(a = 1) { fx.gradientMap(['#000', '#fff'], a); },
  invert(a = 1) { scoped(() => { screen(); ctx.globalCompositeOperation = 'difference'; ctx.globalAlpha = a; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); }); },
  // Trame d'imprimerie : des points dont la taille suit la lumière
  halftone(cell = 10, ink = '#111', paper = '#f2efe8') { const w = Math.ceil(W / cell), h = Math.ceil(H / cell), s = layer(w, h), g = s.getContext('2d'); g.drawImage(ctx.canvas, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; scoped(() => { screen(); ctx.fillStyle = paper; ctx.fillRect(0, 0, W, H); ctx.fillStyle = ink; ctx.beginPath(); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, v = 1 - (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11) / 255, r = cell * .72 * Math.sqrt(v); if (r > .4) { const px = (x + (y % 2) * .5) * cell, py = (y + .5) * cell; ctx.moveTo(px + r, py); ctx.arc(px, py, r, 0, TAU); } } ctx.fill(); }); },
  // Étirement de pixels : tout ce qui est à droite de x devient la colonne x, tirée
  stretch(x, vertical = false) { const c = copy(); scoped(() => { screen(); if (vertical) ctx.drawImage(c, 0, x, W, 1, 0, x, W, H - x); else ctx.drawImage(c, x, 0, 1, H, x, 0, W - x, H); }); },
  // Blocs déplacés, façon vidéo mal décodée (datamosh). seed change à chaque image.
  blocks(a, seed = 0, size = 64) { if (a <= 0) return; const c = copy(); scoped(() => { screen(); for (let y = 0, k = 0; y < H; y += size) for (let x = 0; x < W; x += size, k++) if (rnd(k + seed * 97) < a * .55) { const dx = (rnd(k * 3 + seed) - .5) * a * 5 * size, dy = (rnd(k * 7 + seed) - .5) * a * size; ctx.drawImage(c, x + dx, y + dy, size, size, x, y, size, size); } }); },
  rgbSplit(px) { if (Math.abs(px) < 1) return; const c = copy(); const one = (col, dx) => { const l = layer(), g = l.getContext('2d'); g.drawImage(c, dx, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, W, H); return l; }; scoped(() => { screen(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'lighter'; ctx.drawImage(one('#f00', -px), 0, 0); ctx.drawImage(one('#0f0', 0), 0, 0); ctx.drawImage(one('#00f', px), 0, 0); }); },
  // Écran filmé : lignes, grille, coins sombres
  screenLook(a = 1, pitch = 4) { scoped(() => { screen(); ctx.globalAlpha = .22 * a; ctx.fillStyle = '#000'; for (let y = 0; y < H; y += pitch) ctx.fillRect(0, y, W, pitch / 2); }); fx.vignette(.6 * a); },
  vignette(a = .4) { scoped(() => { screen(); const g = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .62); g.addColorStop(0, 'transparent'); g.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }); },
  // Grain de pellicule : unifie des plans venus de sources différentes
  grain(a = .08, seed = 0) { if (!fx.g) { fx.g = layer(512, 512); const g = fx.g.getContext('2d'), d = g.createImageData(512, 512); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = rnd(i * .37) * 255; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); } scoped(() => { screen(); ctx.globalAlpha = a; ctx.globalCompositeOperation = 'overlay'; const ox = -Math.floor(rnd(seed) * 512), oy = -Math.floor(rnd(seed + 9) * 512); for (let y = oy; y < H; y += 512) for (let x = ox; x < W; x += 512) ctx.drawImage(fx.g, x, y); }); },
  flash(a, color = '#fff') { if (a <= 0) return; scoped(() => { screen(); ctx.globalAlpha = a; ctx.fillStyle = color; ctx.fillRect(0, 0, W, H); }); },
};
// Encre qui se répand depuis (x, y) : à passer à mask() comme forme
function inkShape(p, x = W / 2, y = H / 2, seed = 1) { const R = Math.hypot(W, H) * .75 * ease.in(p) + p * 60; ctx.fillStyle = '#000'; ctx.beginPath(); for (let i = 0; i <= 180; i++) { const a = i / 180 * TAU, k = i % 180, r = R * (1 + .2 * noise(Math.cos(a) * 2 + seed * 9 + 5) + .12 * noise(Math.sin(a) * 6 + seed * 5 + 7) + .05 * noise(k * .9 + seed)); ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } ctx.fill(); }

// ——— Montage : F.shots = [{ at, draw(t, p) }], t = temps depuis le début du plan, p = avancée 0 à 1. F.blur = [[début, fin, nombre d'instants]]
function film(o) { F = { w: 1920, h: 1080, fps: 30, font: 'Inter', ink: '#fff', bg: '#000', images: {}, clips: {}, blur: [], shutter: .5, fonts: [], ...o }; W = F.w; H = F.h; FPS = F.fps; canvas = layer(); ctx = canvas.getContext('2d', { willReadFrequently: true }); document.body.append(canvas); }
function drawAt(T) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; ctx.fillStyle = F.bg; ctx.fillRect(0, 0, W, H);
  let k = 0; while (k + 1 < F.shots.length && F.shots[k + 1].at <= T + 1e-6) k++;
  const s = F.shots[k], end = F.shots[k + 1]?.at ?? F.duration;
  scoped(() => s.draw(T - s.at, clamp((T - s.at) / (end - s.at)), T));
  if (F.over) scoped(() => F.over(T));
}
async function ready() { for (const f of F.fonts) await document.fonts.load(f); await document.fonts.ready; return { duration: F.duration, fps: FPS, w: W, h: H, cuts: F.shots.map(s => s.at) }; }
async function frame(i, quality = .95) {
  const t = i / FPS, b = F.blur.find(q => t >= q[0] - 1e-6 && t < q[1] - 1e-6), n = b ? b[2] : 1, sub = k => t + k / n * F.shutter / FPS;
  for (let tries = 0; tries < 4; tries++) { for (let k = 0; k < n; k++) drawAt(sub(k)); if (!wanted.size) break; await fetchWanted(); }
  if (n > 1) { const sum = new Float32Array(W * H * 4); for (let k = 0; k < n; k++) { drawAt(sub(k)); const d = ctx.getImageData(0, 0, W, H).data; for (let j = 0; j < d.length; j++) sum[j] += d[j]; } const out = ctx.createImageData(W, H); for (let j = 0; j < sum.length; j++) out.data[j] = sum[j] / n; ctx.putImageData(out, 0, 0); }
  return canvas.toDataURL('image/jpeg', quality);
}
