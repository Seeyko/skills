"""Bande son : musique, bruitages, silences, mixage. Tout part d'échantillons enregistrés, posés au temps près.

    from sound import Mix
    m = Mix(20, bpm=120)          # durée en secondes
    m.groove(4, 12); m.boom(4.0); m.whoosh(7.5, .6); m.silence(3.4, 4.0)
    m.render('son.wav', lufs=-14)

Échantillons : sudo apt-get install sonic-pi-samples   (ou, sans droits : apt-get download sonic-pi-samples && dpkg -x *.deb dossier,
puis SAMPLES=dossier/usr/share/sonic-pi/samples). Besoin aussi de : pip install numpy scipy, et ffmpeg.
Les instants sont en secondes. g = volume (1 = normal), p = position de -1 (gauche) à 1 (droite)."""
import atexit, json, os, re, shutil, subprocess, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
SAMPLES = os.environ.get('SAMPLES', '/usr/share/sonic-pi/samples')
TMP = tempfile.mkdtemp(prefix='son-'); atexit.register(shutil.rmtree, TMP, True)
db = lambda x: 20 * np.log10(np.sqrt((np.asarray(x) ** 2).mean()) + 1e-6)


def accel(a, b, n, power=.6):
    """La même suite de durées que accel() dans engine.js, pour poser un coup par plan de rafale."""
    return [max(1, int(a * (b / a) ** ((i / (n - 1)) ** power) + .5)) for i in range(n)]


def times(path='times.js'):
    """Les instants partagés avec la page : times.js contient « const T = { "drop": 8, … }; », en JSON strict."""
    return json.loads(re.search(r'\{.*\}', open(path).read(), re.S).group())


def load(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: raise FileNotFoundError(f'{path} illisible. Pour les échantillons, règle la variable SAMPLES (voir l’en-tête). {r.stderr.decode()[:200]}')
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)


def filt(y, lo=None, hi=None, order=2):
    kind, f = ('bp', [lo, hi]) if lo and hi else ('hp', lo) if lo else ('lp', hi)
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), y, axis=0)


def moving_lowpass(y, points, order=4):
    """points = [(seconde, fréquence de coupure), …] : le son s'ouvre ou s'étouffe au fil du temps."""
    B, out, w = 2048, np.zeros((len(y) + 4096, 2)), np.hanning(4097)[:-1, None]
    fr = np.fft.rfftfreq(8192, 1 / SR); y = np.concatenate([np.zeros((B, 2)), y, np.zeros((2 * B, 2))]); out = np.zeros_like(y)
    for i in range(0, len(y) - 2 * B, B):
        fc = np.exp(np.interp((i) / SR, [a for a, _ in points], [np.log(b) for _, b in points]))
        s = np.fft.irfft(np.fft.rfft(y[i:i + 2 * B] * w, 8192, axis=0) / np.sqrt(1 + (fr / fc) ** (2 * order))[:, None], axis=0); n = min(8192, len(out) - i); out[i:i + n] += s[:n]
    return out[B:-2 * B]


class Mix:
    def __init__(self, duration, bpm=120, seed=1):
        self.d, self.n, self.bpm, self.beat = duration, int(duration * SR), bpm, 60 / bpm
        self.rng = np.random.default_rng(seed)
        self.bus = {k: np.zeros((self.n + 6 * SR, 2)) for k in ('drums', 'bass', 'music', 'low', 'fx', 'voice', 'room')}   # room = ce qui part dans la grande salle
        self.kicks, self.cuts, self.voices, self.filters, self._c = [], [], [], [], {}
        self.small, self.hall = self._ir(.45, 6000, 2500, .01), self._ir(2.8, 4000, 900, .03)

    # ——— outils
    def _ir(self, d, f0, f1, pre):
        n = int(d * SR); t = np.arange(n) / SR; h = self.rng.standard_normal((n, 2)) * np.exp(-t * 6.9 / d)[:, None]; k = np.exp(-t * 5 / d)[:, None]
        h = filt(filt(h, None, f0) * k + filt(h, None, f1) * (1 - k), 90); h[:int(pre * SR)] = 0; return h / np.sqrt((h ** 2).sum(0))
    def _rev(self, x, h): return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
    def sample(self, name, semi=0, length=None, release=.01, reverse=False):
        """Un échantillon, transposé de semi demi-tons (il s'allonge quand il descend). name = nom sonic-pi ou chemin de fichier."""
        if (name, semi) not in self._c:
            y = load(name if os.path.exists(name) else f'{SAMPLES}/{name}.flac'); y = y / np.abs(y).max(); y = y[int(np.argmax(np.abs(y).max(1) > .02)):]   # sans le vide du début, l'attaque tombe sur t
            if semi: x = np.arange(0, len(y) - 1, 2 ** (semi / 12)); i = x.astype(int); f = (x - i)[:, None]; y = y[i] * (1 - f) + y[i + 1] * f
            self._c[name, semi] = y
        y = self._c[name, semi].copy()
        if reverse: y = y[::-1].copy()
        if length: y = y[:int(length * SR)]
        r = min(len(y), int(release * SR)); y[-r:] *= np.linspace(1, 0, r)[:, None]; return y
    def put(self, bus, y, t, g=1, p=0):
        y = np.asarray(y); y = y if y.ndim == 2 else np.stack([y, y], 1); i = int(round(t * SR)); x = self.bus[bus]
        if i < 0: y, i = y[-i:], 0
        n = min(len(y), len(x) - i)
        if n > 0: x[i:i + n] += y[:n] * g * np.array([np.sqrt(1 - p), np.sqrt(1 + p)])
    def at(self, bar, step=0): return (bar * 16 + step) * self.beat / 4   # mesure et double-croche → secondes
    def _air(self, n):
        x = np.cumsum(self.rng.standard_normal((n, 2)), 0); x -= x.mean(0); x = filt(x, 60); return x / np.abs(x).max()

    # ——— impacts
    def boom(self, t, g=1, semi=0, d=2.4, bright=2600):
        """Le grand choc : attaque sèche + corps grave + queue de grondement."""
        c = self.sample('misc_cineboom', semi); k = int(1.66 * SR / 2 ** (semi / 12)); c = c[k:k + int(d * SR)]   # la première partie de cet échantillon est une montée, pas un choc
        c = c * np.minimum(1, np.arange(len(c)) / SR / .02)[:, None] * np.linspace(1, 0, len(c))[:, None] ** 1.3; z = np.zeros((int(d * SR), 2)); z[:len(c)] += .55 * c
        for name, s, v in (('bd_boom', semi - 3, .8), ('drum_heavy_kick', -1, .5), ('perc_impact1', semi - 2, .35)): y = self.sample(name, s)[:len(z)]; z[:len(y)] += v * y
        z = filt(z / np.abs(z).max(), None, bright); self.put('low', z, t, .95 * g); self.put('room', filt(z, 180), t, .3 * g)
    def hit(self, t, g=1, semi=0, p=0, name='perc_impact2', d=.35):
        """Coup court et mat, pour les petites arrivées et les rafales. Changer name et semi à chaque fois."""
        y = filt(self.sample(name, semi, d, .06), 45, 5000); self.put('fx', y, t, .6 * g, p); self.put('room', y, t, .1 * g, p)
    def subdrop(self, t, d=1.6, g=1, f0=75, f1=30):
        """Basse qui tombe : se pose sous un choc ou à l'entrée du drop."""
        x = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-x * 3.2 / d); y = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-x * 2.4 / d) * np.minimum(1, x / .008) * np.minimum(1, (d - x) / .1); self.put('low', y, t, .5 * g)
    def braam(self, t, d=2.5, note=29, g=1):
        """Cuivre synthétique grave et saturé : une fois par film, pas plus."""
        x = np.arange(int(d * SR)) / SR; y = np.zeros((len(x), 2))
        for o, v in ((0, 1), (12, .6), (19, .25), (24, .25)):
            f = 440 * 2 ** ((note + o - 69) / 12)
            for c in (0, 1): ph = f * x * (1 + (c - .5) * .004); y[:, c] += v * (2 * (ph % 1) - 1)
        e = np.minimum(1, x / .06) * np.exp(-x * 1.6 / d) * np.minimum(1, (d - x) / .3); y = moving_lowpass(np.tanh(y * 1.4) * e[:, None], [(0, 300), (.18, 1900), (d, 220)]); self.put('low', y, t, .3 * g); self.put('room', y, t, .16 * g)

    # ——— air et montées
    def whoosh(self, t, d=.8, g=1, bright=2200, pan=(-.7, .7), semi=0):
        """Passage d'air. t = l'instant du PASSAGE (la coupe), pas le début : le son commence avant."""
        n = int(d * SR); pk = .58; u = np.linspace(0, 1, n); e = np.where(u < pk, (u / pk) ** 2.4, np.exp(-(u - pk) / (1 - pk) * 4.5))
        y = moving_lowpass(self._air(n) * 6, [(0, 160), (pk * d * .7, 420), (pk * d, bright), (d, 220)], 3); y = y / np.abs(y).max() * e[:, None]; p = np.linspace(*pan, n); y *= np.stack([np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)], 1) * 1.4
        self.put('fx', y, t - pk * d, .5 * g); self.put('room', y, t - pk * d, .12 * g)
        w = self.sample('ambi_dark_woosh', semi); k = int(np.argmax(np.convolve(np.abs(w).mean(1), np.ones(2400) / 2400, 'same'))); a = max(0, k - int(pk * d * SR)); w = w[a:k + int((1 - pk) * d * 1.6 * SR)]; w = w * np.minimum(1, np.arange(len(w)) / (.05 * SR))[:, None] * np.minimum(1, np.arange(len(w))[::-1] / (.12 * SR))[:, None]; self.put('fx', filt(w, None, 1500), t - (k - a) / SR, .4 * g)
    def riser(self, t_end, d=3, g=1, bright=4500):
        """Montée qui finit pile à t_end : souffle qui s'ouvre + cymbale à l'envers + grave qui grimpe."""
        n = int(d * SR); u = np.linspace(0, 1, n); y = moving_lowpass(self._air(n) * 5, [(0, 140), (d * .6, 700), (d, bright)], 3); self.put('fx', y / np.abs(y).max() * (u ** 2.2)[:, None], t_end - d, .34 * g)
        c = self.sample('drum_cymbal_soft', -9)[:n][::-1]; self.put('fx', filt(c, 150, bright) * np.linspace(0, 1, len(c))[:, None] ** 1.6, t_end - len(c) / SR, .4 * g)
        f = 45 * 2 ** (u * 1.0); self.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * u ** 2 * np.minimum(1, (1 - u) * d / .01), t_end - d, .16 * g)
    def suck(self, t_end, d=.6, g=1):
        """Aspiration : un choc joué à l'envers, coupé net à t_end. À coller contre un silence."""
        y = self.sample('perc_impact1', -4)[:int(d * SR)][::-1]; self.put('fx', filt(y, 60, 3500) * np.linspace(0, 1, len(y))[:, None] ** 1.5, t_end - len(y) / SR, .6 * g)

    # ——— gestes et matières
    def click(self, t, g=1, p=0, release=.085):
        """Bouton mécanique : enfoncement puis ressort."""
        for name, s, a, b, dt, v, d in (('elec_flip', -3, 90, 5000, 0, .5, None), ('elec_tick', -7, 300, 4200, .003, .35, None), ('perc_snap2', -2, 200, 4500, 0, .24, .05), ('elec_tick', -11, 250, 3000, release, .2, None)): self.put('fx', filt(self.sample(name, s, d, .01), a, b), t + dt, v * g, p)
    def key(self, t, g=1, p=0):
        """Une touche de clavier, chaque fois un peu différente."""
        s = int(self.rng.integers(-9, -4)); v = self.rng.uniform(.7, 1) * g; self.put('fx', filt(self.sample('elec_tick', s), 250, 3600), t, .26 * v, p); self.put('fx', filt(self.sample('bd_zum', s + 8, .05, .03), 150, 900), t, .16 * v, p)
    def typing(self, t, s, cps=22, g=1, p=0):
        """Une frappe par lettre, à la vitesse de typed() dans engine.js, avec de légers écarts."""
        for i, c in enumerate(s): self.key(t + (i + 1) / cps + self.rng.uniform(-.006, .006), g * (1.2 if c == ' ' else 1), p)
    def ticks(self, t0, t1, n=24, g=1, slow=True):
        """Compteur : des crans serrés qui s'espacent quand le nombre freine."""
        for i in range(n): u = i / (n - 1); self.key(t0 + (t1 - t0) * ((1 - (1 - u) ** .45) if slow else u), g * (.6 + .5 * u), .3 * np.sin(i))
    def drop_in(self, t, g=1, p=0):
        """Un objet mou se pose : carte, fenêtre, photo."""
        s = int(self.rng.integers(-11, -7)); self.put('fx', filt(self.sample('tabla_ghe2', s, .2, .12), 70, 1200), t, .4 * g, p); self.put('fx', filt(self.sample('perc_snap2', -7, .06, .04), 200, 2800), t, .16 * g, p)
    def paper(self, t, d=.25, g=1, p=0):
        """Une feuille : craquements irréguliers dans un souffle mat."""
        n = int(d * SR); u = np.linspace(0, 1, n); x = self.rng.standard_normal(n); b = np.interp(np.arange(n), np.arange(n // 400 + 2) * 400, self.rng.random(n // 400 + 2) ** 2.2); self.put('fx', filt(x * b, 500, 5200, 1) * np.sin(np.pi * u ** .6) ** 1.5 + .5 * filt(x, 180, 900, 1) * np.sin(np.pi * u) ** 2, t, .22 * g, p)
    def pen(self, t, d=.8, strokes=5, g=1, p=.2):
        """Un stylo ou un surligneur : le frottement suit les traits."""
        n = int(d * SR); u = np.arange(n) / SR; v = np.abs(np.sin(np.pi * strokes * u / d)) ** .7 * np.minimum(1, np.minimum(u / .02, (d - u) / .05)); self.put('fx', filt(self.rng.standard_normal(n), 900, 4200, 1) * v, t, .17 * g, p); self.put('fx', filt(self.rng.standard_normal(n), 120, 500, 1) * v, t, .1 * g, p)
    def glitch(self, t, d=.2, g=1):
        """Un fragment haché et répété, pour une rafale ou une image cassée."""
        q = int(self.rng.integers(1, 6)); y = filt(self.sample(f'glitch_perc{q}', -3, d / 4, .004), 90, 4500)
        for i in range(4): self.put('fx', y, t + i * d / 4, .45 * g * (1 - .15 * i), .4 * (-1) ** i)
    def hiss(self, t0, t1, g=1):
        """Souffle de bande sous une archive ou un écran filmé."""
        y = filt(self.sample('vinyl_hiss'), 200, 6500); n = int((t1 - t0) * SR); y = np.tile(y, (n // len(y) + 1, 1))[:n]; w = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.08 * SR)); self.put('fx', y * w[:, None], t0, .06 * g)
    def drone(self, t0, t1, g=1, semi=-7, bright=600):
        """Nappe sombre pour tenir un début calme."""
        y = self.sample('ambi_haunted_hum', semi); n = int((t1 - t0) * SR); L = len(y); f = int(.5 * SR); w = np.minimum(1, np.minimum(np.arange(L), np.arange(L)[::-1]) / f)[:, None]; z = np.zeros((n + L, 2))
        for i in range(0, n, L - f): z[i:i + L] += (y * w)[:len(z) - i]
        z = z[:n] * np.minimum(1, np.minimum(np.arange(n) / (1.2 * SR), np.arange(n)[::-1] / (.05 * SR)))[:, None]; self.put('music', filt(z, 35, bright), t0, .3 * g)

    # ——— musique : une grille de mesures à quatre temps
    def kick(self, t, g=1):
        self.put('drums', filt(self.sample('bd_haus'), 28), t, .62 * g); self.put('drums', filt(self.sample('bd_808', 2), None, 140), t, .34 * g); self.put('drums', filt(self.sample('drum_bass_hard'), 900, 5000), t, .12 * g); self.kicks.append((t, g))
    def clap(self, t, g=1):
        for name, s, a, b, dt, v, p in (('sn_dub', 0, 170, 7500, 0, .34, 0), ('perc_snap', 0, 700, 6500, .004, .2, .12), ('drum_snare_soft', -3, 150, 3500, -.003, .26, -.1)): self.put('drums', filt(self.sample(name, s), a, b), t + dt, v * g, p)
    def hat(self, t, g=1, p=.2, d=.045): self.put('drums', filt(self.sample('drum_cymbal_closed', -2, d, d * .8), 4500, 9500), t, .15 * g, p)
    def groove(self, t0, t1, style='half', g=1, hats=True, claps=True):
        """style : 'half' (lourd, demi-temps), 'drive' (grosse caisse à chaque temps), 'break' (syncopé). t0 et t1 en secondes, sur un début de mesure."""
        bar = 4 * self.beat; K = dict(half=([0, 10], [0, 7, 10]), drive=([0, 4, 8, 12],) * 2, **{'break': ([0, 3, 10], [0, 7, 10, 13])})[style]; C = [8] if style == 'half' else [4, 12]
        for b in range(int(round((t1 - t0) / bar))):
            q = lambda s: t0 + b * bar + s * self.beat / 4 + (.017 if s % 2 else 0)
            for s in K[b % 2]: self.kick(q(s), g * (1 if s in (0, 10) or style == 'drive' else .72))
            for s in C if claps else []: self.clap(q(s), g)
            for s in range(16) if hats else []:
                if s % 4 == 2: self.hat(q(s), .95 * g, .25, .07)
                elif self.rng.random() < .45: self.hat(q(s), self.rng.uniform(.25, .5) * g, -.2)
            for s, name, semi, v, p in ((3, 'elec_wood', -5, .1, -.5), (6, 'tabla_ghe2', -4, .16, .45), (9, 'perc_snap2', -3, .13, -.35), (14, 'tabla_ke2', -5, .12, -.5)):   # percussions sèches de bois et de peau
                if (b * 7 + s * 3) % 5: self.put('drums', filt(self.sample(name, semi, .22, .08), 110, 4200), q(s), v * g, p)
    def bass(self, t, d, midi=29, g=1, slide=None):
        """Note de basse tenue, sinus saturé. slide = note où elle glisse à la fin."""
        n = int(d * SR); x = np.arange(n) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); f = np.full(n, hz(midi))
        if slide: f = f + (hz(slide) - f) * np.clip((x - (d - .14)) / .12, 0, 1) ** 1.5
        ph = 2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-x * 55))) / SR; y = np.tanh((np.sin(ph) + .16 * np.sin(2 * ph + .4) * np.exp(-x * 2)) * 2.2); e = np.minimum(1, x / .006) * np.minimum(1, (d - x) / .03); self.put('bass', np.stack([y * .86 + .17 * np.sin(3 * ph * (1 + c * .0012)) for c in (-1, 1)], 1) * e[:, None], t, .32 * g)
    def bassline(self, t0, t1, roots=(29, 29, 25, 27), g=1):
        """Une fondamentale par mesure, avec des trous : le silence entre deux notes fait le rebond."""
        bar = 4 * self.beat; q = self.beat / 4
        for b in range(int(round((t1 - t0) / bar))):
            r = roots[b % len(roots)] + (12 if roots[b % len(roots)] < 27 else 0)
            for s, l in ((0, 5.4), (7, 2.5), (10, 4.6)): self.bass(t0 + b * bar + s * q, l * q, r, g)
    def chords(self, notes, g=1, points=None, sf2='/usr/share/sounds/sf2/FluidR3_GM.sf2', program=4):
        """notes = [(instant, durée, midi, force 0-127), …], jouées par fluidsynth (apt : fluidsynth fluid-soundfont-gm ; pip : mido). Rester sous le midi 65 et filtrer : points = [(seconde, coupure)]."""
        import mido; m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.Message('program_change', program=program)); ev = []
        for t, d, n, v in notes: ev += [(t, 1, mido.Message('note_on', note=n, velocity=v)), (t + d, 0, mido.Message('note_off', note=n))]
        a = 0
        for t, _, e in sorted(ev, key=lambda q: q[:2]): k = round(t * 1920); e.time = k - a; a = k; tr.append(e)
        m.save(TMP + '/c.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.6', '-r', str(SR), '-F', TMP + '/c.wav', sf2, TMP + '/c.mid'], check=True, capture_output=True)
        y = load(TMP + '/c.wav'); y = np.tanh(y / np.abs(y).max() * 1.8); self.put('music', moving_lowpass(filt(y, 110), points or [(0, 900)]), 0, .4 * g)
    def track(self, path, t=0, start=0, g=1, length=None):
        """Un morceau existant (licence vérifiée ou généré). start = où commencer dans le fichier."""
        y = load(path)[int(start * SR):]; y = y[:int(length * SR)] if length else y; self.put('music', y / np.abs(y).max(), t, g)
    def voice(self, path, t=0, g=1):
        """Voix off : la musique et les effets baissent dessous toute seule."""
        y = filt(load(path), 80); y = y / np.abs(y).max(); self.put('voice', y, t, .8 * g); e = np.convolve(np.abs(y).max(1), np.ones(SR // 10) / (SR // 10), 'same')[::480] > .02; self.voices.append((t, e))

    # ——— forme d'ensemble
    def silence(self, t0, t1):
        """Coupe TOUT entre t0 et t1, réverbération comprise. À placer juste avant un grand choc."""
        self.cuts.append((t0, t1))
    def muffle(self, points):
        """Étouffe puis ouvre la musique et la batterie : [(0, 300), (6, 300), (8, 16000)]"""
        self.filters = points
    def render(self, out, lufs=-14, stems=False):
        n = self.n; N = len(self.bus['low']); t = np.arange(N) / SR; pump = np.ones(N)
        for k, g in self.kicks: i = int(k * SR); x = np.arange(int(.26 * SR)) / SR; j = min(len(x), N - i); pump[i:i + j] = np.minimum(pump[i:i + j], 1 - .72 * min(1, g) * (1 - x[:j] / .26) ** 1.6)
        duck = np.ones(N)
        for t0, e in self.voices: duck = np.minimum(duck, 1 - .6 * np.interp(t - t0, np.arange(len(e)) * .01, np.convolve(e, np.ones(25) / 25, 'same'), 0, 0))
        b = self.bus; dr = np.tanh(b['drums'] * 1.5) * .72 + b['drums'] * .2; dr = dr + self._rev(dr, self.small) * .1; mu = (b['music'] + self._rev(b['music'], self.hall) * .14) * pump[:, None]
        if self.filters: dr, mu = moving_lowpass(dr, self.filters), moving_lowpass(mu, self.filters)
        parts = dict(drums=dr * duck[:, None], bass=filt(b['bass'], 30) * (pump * duck)[:, None], music=mu * duck[:, None], low=b['low'] * .9, fx=(np.tanh(filt(b['fx'], 32) * 1.25) * .85 + self._rev(filt(b['room'], 120), self.hall) * .5) * (.5 + .5 * duck)[:, None], voice=b['voice'])
        gate = np.ones(N)
        for a, z in self.cuts: gate *= np.interp(t, [a, a + .012, z - .003, z], [1, 0, 0, 1])   # sortie en 12 ms, retour en 3 ms : pas de claquement
        x = filt(sum(parts.values()), 26) * gate[:, None]; x = x[:n] * np.interp(t[:n], [0, .01, self.d - .25, self.d], [0, 1, 1, 0])[:, None]; x = x / np.abs(x).max() * .9
        wav = lambda name, y: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', name], input=y.astype('<f4').tobytes(), check=True)
        raw = TMP + '/raw.wav'; wav(raw, x); level = lambda f: float(subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1].split('I:')[1].split('LUFS')[0]); gain = lufs - level(raw)
        for _ in range(3):   # gain fixe + limiteur : une normalisation automatique remonterait les silences et tuerait les chocs
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={gain}dB,aresample=192000,alimiter=limit=0.79:attack=3:release=70:level=false,aresample=48000', '-c:a', 'pcm_s16le', out], check=True); gain += (lufs - level(out)) * .9
        if stems: [wav(out.replace('.wav', f'-{k}.wav'), v[:n] * .9 / max(1, np.abs(v).max())) for k, v in parts.items()]
        print(out, f'{level(out):.1f} LUFS')
        for a, z in self.cuts: print(f'  silence {a:.2f}-{z:.2f} : avant {db(x[max(0, int((a - .3) * SR)):int(a * SR)]):.0f} dB, dedans {db(x[int((a + .02) * SR):int((z - .01) * SR)]):.0f}, après {db(x[int(z * SR):int((z + .3) * SR)]):.0f}')
