"""Décortiquer une vidéo de référence, ou contrôler la sienne avec le même outil.

    python analyze.py sheet video.mp4            planche : vignettes, coupes, spectrogramme alignés (10 s par ligne)
    python analyze.py sheet video.mp4 6 9        la même, zoomée sur 6 à 9 s, 10 vignettes par seconde
    python analyze.py report video.mp4           durées des plans, silences, chocs, tempo, niveau (marche aussi sur un son seul)
    python analyze.py check video.mp4            défauts : image figée ou noire, saut, flashs dangereux, niveau

Besoin de : ffmpeg, pip install numpy scipy pillow"""
import subprocess, sys
import numpy as np
from scipy.signal import stft, butter, sosfilt


def run(a): return subprocess.run(a, capture_output=True)
def info(f):
    r = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'csv=p=0', f]).stdout.decode().split(); w, h, q = r[0].split(',')[:3]; a, b = q.split('/'); return int(w), int(h), int(a) / int(b), float(r[1])
def video(f, w, h, fps=None, ss=None, d=None):
    r = run(['ffmpeg', '-v', 'error', *(['-ss', str(ss)] if ss is not None else []), '-i', f, *(['-t', str(d)] if d else []), '-vf', (f'fps={fps},' if fps else '') + f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']); return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)
def audio(f, sr=44100): return np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']).stdout, np.float32), sr
def cuts(f):
    V = video(f, 64, 36).astype(np.int16); d = np.r_[0, np.abs(np.diff(V, axis=0)).mean((1, 2, 3))]; b = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); return V, d, [i for i in range(1, len(d)) if d[i] > 12 and d[i] > 3.2 * b[i] + 4]


def sheet(f, t0=None, t1=None):
    from PIL import Image, ImageDraw
    w, h, fps, D = info(f); zoom = t0 is not None; t0, t1 = float(t0 or 0), float(t1 or D); row = 1. if zoom else 10.; W, tw = 1900, 190; th = int(tw * h / w); per = row / 10
    y, sr = audio(f); fr, ts, Z = stft(y, sr, nperseg=2048, noverlap=2048 - 220); S = 20 * np.log10(abs(Z) + 1e-6); e = np.geomspace(35, 14000, 91); I = np.array([S[(fr >= a) & (fr < max(b, a + 22))].max(0) for a, b in zip(e[:-1], e[1:])])[::-1]
    c = [i / fps for i in cuts(f)[2]]; rows = int(np.ceil((t1 - t0) / row)); H = th + 126; im = Image.new('RGB', (W, H * rows), '#111'); dr = ImageDraw.Draw(im); V = video(f, tw, th, 1 / per, t0, t1 - t0)
    for r in range(rows):
        a = t0 + r * row
        for k in range(10):
            if r * 10 + k < len(V): im.paste(Image.fromarray(V[r * 10 + k]), (k * tw, r * H)); dr.text((k * tw + 3, r * H + th + 2), f'{a + k * per:.1f}', fill='#fff')
        m = I[:, (ts >= a) & (ts < min(a + row, t1))]
        if m.shape[1] < 4: continue
        g = np.clip((m + 75) / 60, 0, 1); im.paste(Image.fromarray((np.stack([g ** .8, g ** 1.6, .35 * g + .1], -1) * 255).astype(np.uint8)).resize((max(1, int(W * (min(a + row, t1) - a) / row)), 108), Image.BILINEAR), (0, r * H + th + 18))
        for q in c:
            if a <= q < a + row: x = int((q - a) / row * W); dr.line([x, r * H + th + 12, x, r * H + H], fill='#4cf', width=2)
    out = f.rsplit('.', 1)[0] + ('-zoom' if zoom else '') + '-planche.jpg'; im.save(out, quality=88); print(out)


def tempo(y, sr):
    o = 0
    for lo, hi in ((35, 120), (120, 600), (2000, 9000)):
        s = sosfilt(butter(3, [lo, hi], 'bp', fs=sr, output='sos'), y); k = sr // 200; e = np.sqrt((s[:len(s) // k * k].reshape(-1, k) ** 2).mean(1)); d = np.maximum(0, np.diff(np.log(e + 1e-3))); o = o + (d - d.mean()) / (d.std() + 1e-9)
    F = np.abs(np.fft.rfft(o * np.hanning(len(o)), 2 ** 18)); b = np.fft.rfftfreq(2 ** 18, 1 / 200) * 60; X = np.arange(70, 175, .25); return X[np.argmax([sum(F[np.argmin(abs(b - x * k))] for k in (1, 2, 4)) for x in X])]
def loud(f):
    r = run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr.decode().split('Summary')[-1]; g = lambda k: float(r.split(k)[1].split()[0]); return g('I:'), g('LRA:'), g('Peak:')
def sound(y, sr):
    h = sr // 20; k = len(y) // h; L = 20 * np.log10(np.sqrt((y[:k * h].reshape(-1, h) ** 2).mean(1)) + 1e-5); s, i = [], 0
    while i < k:
        j = i
        while j < k and L[j] < -42: j += 1
        if j - i >= 4: s.append((round(i / 20, 2), round((j - i) / 20, 2)))
        i = max(j, i + 1)
    J = [(i / 20, round(L[i] - L[i - 6:i].mean())) for i in range(6, k) if L[i] - L[i - 6:i].mean() > 12 and L[i] > -26]; return s, [q for n, q in enumerate(J) if n == 0 or q[0] - J[n - 1][0] > .2]


def report(f):
    if not run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', '-of', 'csv=p=0', f]).stdout.strip(): return report_sound(f)
    w, h, fps, D = info(f); V, d, c = cuts(f); l = np.diff(np.r_[0, c, len(V)]); print(f'{w}x{h}, {D:.1f} s, {fps:.2f} images/s, {len(l)} plans, durée médiane {np.median(l) / fps:.2f} s')
    print('plans (début:durée en images)', ' '.join(f'{a / fps:.1f}:{b}' for a, b in zip(np.r_[0, c], l))); report_sound(f)


def report_sound(f):
    y, sr = audio(f)
    if len(y): s, j = sound(y, sr); i, r, p = loud(f); print(f'niveau {i} LUFS, écart {r} LU, crête {p} dBTP\ntempo probable {tempo(y, sr)} (ou la moitié, ou le double)\nsilences (début, durée) {s}\nchocs (instant, saut en dB) {j}')


def check(f):
    w, h, fps, D = info(f); V, d, c = cuts(f); L = (V / 255.) ** 2.2 @ [.2126, .7152, .0722]; m = L.mean((1, 2)); ko = []
    run_ = 0
    for i in range(1, len(d) + 1):
        if i < len(d) and d[i] < .02: run_ += 1
        else:
            if run_ > .7 * fps: ko.append(f'image figée {(i - run_) / fps:.2f}-{i / fps:.2f} s (voulu ?)')
            run_ = 0
    for i in range(1, len(m) - 1):
        if m[i] < .002 and min(m[i - 1], m[i + 1]) > .02: ko.append(f'image noire isolée à {i / fps:.2f} s')
        if d[i] > 20 and d[i + 1] > 20 and i > 1 and np.abs(V[i + 1] - V[i - 1]).mean() < 4: ko.append(f'image étrangère isolée à {i / fps:.2f} s (voulu ?)')
    # flash = la luminance d'un quart de l'image change de 10 % puis revient (règle WCAG 2.3.1 : trois par seconde au plus)
    ref, way = L[0].copy(), np.zeros(L[0].shape); flips = []
    for i in range(1, len(L)):
        dl = L[i] - ref; hit = (np.abs(dl) >= .1) & (np.minimum(L[i], ref) < .8); s = np.sign(dl); turn = hit & (s != way); ref = np.where(hit | ((way != 0) & (s == way)), L[i], ref); way = np.where(hit, s, way)
        if turn.mean() > .25: flips.append(i / fps)
    bad = [t for k, t in enumerate(flips) if k >= 6 and t - flips[k - 6] <= 1]
    if bad: ko.append(f'plus de trois flashs par seconde vers {", ".join(str(x) for x in sorted({int(b) for b in bad}))} s : rapprocher la luminosité des plans')
    y, sr = audio(f)
    if not len(y): ko.append('pas de son')
    else:
        i, r, p = loud(f); s, j = sound(y, sr); print(f'niveau {i} LUFS (viser -14 à -12), écart {r} LU (viser 6 à 12), crête {p} dBTP (rester sous -1)'); print('chocs', j); print('silences', s)
        if p > -.9: ko.append('crête trop haute')
        if not [1 for t, q in j if any(abs(a + b - t) < .15 for a, b in s)]: ko.append('aucun grand choc précédé d’un silence')
        n = len(y) / sr
        if abs(n - D) > .15: ko.append(f'son {n:.2f} s, image {D:.2f} s')
    print('À VOIR :' if ko else 'rien à signaler', *ko, sep='\n  ')


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    dict(sheet=sheet, report=report, check=check)[sys.argv[1]](*sys.argv[2:])
