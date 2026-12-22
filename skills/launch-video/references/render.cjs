// node render.cjs film.html stills 0.5,2.1,7.4 planche.jpg      une planche des instants demandés
// node render.cjs film.html film sortie.mp4 [son.wav] [--fps 15] la vidéo (--fps bas = maquette rapide)
// node render.cjs film.html again 3.0-4.5 sortie.mp4 [son.wav]   refait seulement ce passage, puis réencode
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const [html, mode, a1, ...rest] = process.argv.slice(2), root = path.dirname(path.resolve(html)), name = path.basename(html);
const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const plain = rest.filter((x, i) => !x.startsWith('--') && !(rest[i - 1] || '').startsWith('--'));
const TYPES = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', css: 'text/css', jpg: 'image/jpeg', png: 'image/png', webp: 'image/webp', svg: 'image/svg+xml', woff2: 'font/woff2' };
const server = http.createServer((q, r) => fs.readFile(path.join(root, decodeURIComponent(q.url.split('?')[0])), (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPES[q.url.split('.').pop()] || 'application/octet-stream' }); r.end(d); })).listen(0);
(async () => {
  const browser = await chromium.launch(), errors = new Set();
  const open = async () => { const p = await browser.newPage(); p.on('pageerror', e => errors.add(e.message)); p.on('console', m => m.type() === 'error' && errors.add(m.text())); await p.goto(`http://localhost:${server.address().port}/${name}`); const info = await p.evaluate(() => ready()); return { p, info }; };
  const shoot = async (p, i, f) => fs.writeFileSync(f, Buffer.from((await p.evaluate(i => frame(i), i)).split(',')[1], 'base64'));
  const first = await open(), { fps, duration } = first.info, dir = path.join(root, '.frames');
  try {
    if (mode === 'stills') {
      const tmp = fs.mkdtempSync('/tmp/stills-'), list = a1.split(',').map(Number), cols = Math.min(4, list.length);
      for (const [k, t] of list.entries()) await shoot(first.p, Math.round(t * fps), path.join(tmp, String(k).padStart(3, '0') + '.jpg'));
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(tmp, '%03d.jpg'), '-vf', `scale=${opt('width', cols > 2 ? 640 : 960)}:-2,tile=${cols}x${Math.ceil(list.length / cols)}:padding=6`, '-frames:v', '1', '-q:v', '3', plain[0] || 'planche.jpg']);
    } else {
      fs.mkdirSync(dir, { recursive: true });
      const out = mode === 'again' ? plain[0] : a1, sound = mode === 'again' ? plain[1] : plain[0], [from, to] = mode === 'again' ? a1.split('-').map(Number) : [0, duration];
      const wantFps = mode === 'again' ? fps : +opt('fps', fps), step = Math.max(1, Math.round(fps / wantFps)), total = Math.round(duration * fps);
      if (mode === 'film') for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
      const list = Array.from({ length: Math.ceil(total / step) }, (_, k) => k).filter(k => k * step / fps >= from - 1e-6 && k * step / fps < to);
      let next = 0; const t0 = Date.now(), pages = [first, ...await Promise.all(Array.from({ length: Math.min(4, require('os').cpus().length) - 1 }, open))];
      await Promise.all(pages.map(async ({ p }) => { while (next < list.length) { const k = list[next++]; await shoot(p, k * step, path.join(dir, String(k).padStart(5, '0') + '.jpg')); if (next % 150 === 0) console.log(`${next}/${list.length} images, ${Math.round((Date.now() - t0) / 1000)} s`); } }));
      const have = fs.readdirSync(dir).length; if (have !== Math.ceil(total / step)) throw new Error(`${have} images au lieu de ${Math.ceil(total / step)}`);
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps / step), '-i', path.join(dir, '%05d.jpg'), ...(sound ? ['-i', sound] : []), '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '19', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', ...(sound ? ['-c:a', 'aac', '-b:a', '256k', '-shortest'] : []), '-movflags', '+faststart', out]);
      console.log(out, 'coupes :', first.info.cuts.map(x => x.toFixed(2)).join(' '));
    }
  } finally { await browser.close(); server.close(); }
  if (errors.size) { console.error('ERREURS', [...errors].join('\n')); process.exitCode = 1; }
})().catch(e => { console.error(e.message); process.exit(1); });
