# Bande-son de la vidéo complète : tout est synthétisé (aucun échantillon), calé image par image sur la timeline (24 i/s).
# Tempo 120 BPM = un temps toutes les 12 images. Tonalité : la mineur.
import numpy as np, subprocess, sys, os
SR = 48000
FPS = 24
DUR = 24.0
N = int(SR * DUR)
rng = np.random.default_rng(9)
L = np.zeros(N); R = np.zeros(N)
t_ = lambda n: np.arange(int(n)) / SR
def at(f): return f / FPS
def put(t, x, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    x = x[: N - i] * g
    L[i:i + len(x)] += x * np.sqrt(0.5 * (1 - pan)) * 1.414
    R[i:i + len(x)] += x * np.sqrt(0.5 * (1 + pan)) * 1.414
def env(n, a=0.002, d=0.2):
    tt = t_(n); return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / d)
def noise(n): return rng.standard_normal(int(n))
def lp(x, k):  # passe-bas simple (moyenne glissante exponentielle)
    y = np.empty_like(x); a = k; s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def bp(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x))
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- générateurs ----------
def kick(g=1.0):
    n = int(0.35 * SR); tt = t_(n)
    f = 46 + 110 * np.exp(-tt / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt / 0.16) * g + 0.25 * bp(noise(n), 1500, 6000) * np.exp(-tt / 0.004)
def hat(d=0.03):
    n = int(0.12 * SR); return bp(noise(n), 7000, 16000) * env(n, 0.0005, d)
def clap():
    n = int(0.25 * SR); tt = t_(n); x = bp(noise(n), 900, 5000)
    e = np.exp(-tt / 0.06) + 0.6 * np.exp(-np.maximum(0, tt - 0.012) / 0.01) * (tt > 0.012)
    return x * e
def sub(m, d):
    n = int(d * SR); tt = t_(n); return np.sin(2 * np.pi * NOTE(m) * tt) * np.minimum(1, tt / 0.01) * np.exp(-tt / (d * 0.6))
def pluck(m, d=0.35):
    n = int(d * SR); tt = t_(n); f = NOTE(m)
    x = sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.5 for k in range(1, 6))
    return x * env(n, 0.002, d * 0.35)
def click(g=1.0):  # clic de souris (deux transitoires : appui)
    n = int(0.03 * SR); x = bp(noise(n), 2000, 9000) * env(n, 0.0002, 0.0025)
    y = np.zeros(int(0.06 * SR)); y[:n] += x; y[int(0.004 * SR):int(0.004 * SR) + n] += 0.5 * x
    return y * g
def key(g=1.0):  # touche de clavier
    n = int(0.05 * SR); return (bp(noise(n), 1200, 7000) * env(n, 0.0003, 0.006) + 0.3 * np.sin(2 * np.pi * 180 * t_(n)) * env(n, 0.001, 0.01)) * g
def whoosh(d=0.35, f0=400, f1=3000, g=1.0):
    n = int(d * SR); tt = t_(n); x = noise(n)
    out = np.zeros(n); seg_ = 1024
    for i in range(0, n, seg_):
        u = i / n; fc = f0 * (f1 / f0) ** u
        out[i:i + seg_] = bp(x[i:i + seg_ + 0], fc * 0.6, fc * 1.6)[: len(out[i:i + seg_])]
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5
    return lp(out, 0.5) * e * g
def impact(g=1.0):
    n = int(0.9 * SR); tt = t_(n)
    body = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-tt / 0.05)) / SR) * np.exp(-tt / 0.32)
    crack = bp(noise(n), 300, 4000) * np.exp(-tt / 0.03)
    return (body + 0.5 * crack) * g
def ting(m, d=1.2, g=1.0):
    n = int(d * SR); tt = t_(n); f = NOTE(m)
    x = np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / 0.15) + 0.2 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt / 0.06)
    return x * env(n, 0.001, d * 0.35) * g
def blip(m, g=1.0, d=0.06):
    n = int(d * SR); tt = t_(n); return np.sin(2 * np.pi * NOTE(m) * tt) * env(n, 0.001, d * 0.3) * g
def thud(g=1.0, f=70):
    n = int(0.3 * SR); tt = t_(n); return (np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-tt / 0.02)) / SR) * np.exp(-tt / 0.08) + 0.3 * bp(noise(n), 200, 2000) * np.exp(-tt / 0.02)) * g
def boing(up=True, g=1.0, d=0.22):
    n = int(d * SR); tt = t_(n); f = 300 * (2.2 if up else 0.5) ** (tt / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * g
def screech(g=1.0, d=0.18):
    n = int(d * SR); tt = t_(n); f = 2400 - 900 * tt / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(n), 2500, 6000) * 0.5) * env(n, 0.003, d * 0.5) * g
def riser(d, g=1.0):
    n = int(d * SR); tt = t_(n); u = tt / d
    x = bp(noise(n), 500, 9000) * u ** 2.5 + 0.4 * np.sin(2 * np.pi * np.cumsum(200 * 4 ** u) / SR) * u ** 2
    return x * g
def womp(g=1.0, d=0.45):
    n = int(d * SR); tt = t_(n); f = NOTE(52) * 0.75 ** (tt / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(n, 0.02, d * 0.5) * g

# ---------- musique (sous tout sauf la pub) ----------
def musique():
    # grille : temps = 12 images. Progression la mineur : A F C G (une mesure = 4 temps = 48 images)
    racines = [45, 41, 48, 43]
    motif = [69, 72, 76, 72, 74, 72, 67, 69]
    for b in range(48):
        f = b * 12
        if 226 <= f < 384: continue  # la pub a son propre son
        dens = 1.0
        if f < 24:  # accroche : juste une pulsation
            if b % 2 == 0: put(at(f), kick(0.7), 0.5)
            continue
        put(at(f), kick(), 0.55)
        if b % 2 == 1: put(at(f), clap(), 0.18, 0.1)
        for h in (0, 6): put(at(f + h), hat(0.02 if h else 0.04), 0.08 if h else 0.05, 0.3)
        m = racines[(b // 4) % 4]
        put(at(f), sub(m - 12 + 12, 0.48), 0.16)
        if 92 <= f < 226 or f >= 452:  # le motif entre quand on monte
            put(at(f), pluck(motif[b % 8] - 12, 0.3), 0.07, -0.25 + 0.5 * ((b % 4) / 3))
            put(at(f + 6), pluck(motif[(b + 3) % 8] - 12, 0.25), 0.045, 0.3)

def sons():
    # accroche + logo
    put(at(0), blip(81, 0.5, 0.08), 0.12)
    put(at(19), whoosh(0.28, 300, 2500), 0.35)
    put(at(25), whoosh(0.3, 3000, 400), 0.3)
    put(at(32), impact(), 0.42)
    put(at(37), whoosh(0.08, 2000, 8000), 0.3, 0.2)
    put(at(39), ting(81, 1.4), 0.16); put(at(39), click(1.5), 0.4)
    put(at(43), whoosh(0.7, 200, 1800), 0.32)
    # le logiciel se dessine : cascade de petits blips montants
    for i in range(22):
        f = 48 + i * 2 + (i % 3 == 0)
        put(at(f), blip(69 + [0, 3, 7, 12, 15, 19][i % 6] + (i // 6) * 0, 1.0, 0.05), 0.035, -0.8 + 1.6 * rng.random())
        put(at(f), key(0.6), 0.05, -0.6 + 1.2 * rng.random())
    # montage : fouettés de caméra, clics, frappe
    for f in (96, 105, 114, 159, 177, 200, 212):
        put(at(f), whoosh(0.16, 800, 5000), 0.2, 0.2)
    for f in (102, 118, 124, 143, 164, 174, 184, 189, 205, 218):
        put(at(f), click(), 0.45, 0.1)
    put(at(110), thud(0.8, 90), 0.35)  # dépôt dans la timeline
    put(at(111), blip(76, 1, 0.08), 0.08)
    for f in (159, 160, 161, 209, 212, 213):  # raccourcis clavier
        put(at(f), key(), 0.35, -0.1)
    for f in (190, 192, 193, 196):
        put(at(f), key(1.1), 0.4, -0.1)
    for i in range(8): put(at(199 + i), blip(72 + i * 2, 1, 0.04), 0.05, 0.3)  # calques qui arrivent
    put(at(211), blip(84, 1, 0.08), 0.1)  # sablier
    # rendu + plongée
    put(at(219), ting(76, 0.9), 0.1)
    put(at(224), riser(20 / 24), 0.22)
    put(at(243), whoosh(0.25, 4000, 600), 0.25)
    # recul vers l'écran 16:9 + texte
    put(at(388), whoosh(0.45, 2500, 300), 0.33)
    put(at(404), thud(0.7, 110), 0.3); put(at(410), thud(0.7, 95), 0.3)
    for i in range(10): put(at(428 + i * 1.4), blip(88 - i * 2, 1, 0.04), 0.04, -0.6 + 1.2 * rng.random())
    put(at(440), riser(12 / 24), 0.2)
    # logo (L = f - 452)
    o = 452
    put(at(o), whoosh(0.32, 600, 4000), 0.4)
    put(at(o + 8), screech(), 0.22); put(at(o + 8), thud(0.9, 60), 0.4)
    for j in range(3): put(at(o + 9 + j), thud(0.5, 140 + 30 * j), 0.25, 0.2)
    for j, f in enumerate((12, 15, 18)): put(at(o + f), blip(64 - j, 1, 0.07), 0.07, 0.4)
    put(at(o + 20), boing(False, 1, 0.25), 0.12, 0.4)
    put(at(o + 26), thud(1, 55), 0.5, 0.4); put(at(o + 26), impact(0.5), 0.2, 0.4)
    put(at(o + 35), womp(), 0.16, -0.2)
    put(at(o + 39), boing(True), 0.14, -0.2); put(at(o + 40), boing(True), 0.12, -0.4)
    put(at(o + 46), thud(0.6, 120), 0.3, 0.5); put(at(o + 48), thud(0.6, 110), 0.3, 0.6)
    put(at(o + 52), blip(76, 1, 0.12), 0.14, 0.4); put(at(o + 52), pluck(81, 0.4), 0.12, 0.4)
    put(at(o + 52), boing(True, 1, 0.18), 0.1, 0.4); put(at(o + 53), boing(True, 1, 0.18), 0.08, 0.5)
    put(at(o + 58), thud(0.5, 140), 0.2); put(at(o + 59), thud(0.5, 130), 0.2, -0.3)
    put(at(o + 57), whoosh(0.12, 2000, 9000), 0.3)
    put(at(o + 61), impact(0.8), 0.32); put(at(o + 61), ting(81, 1.8), 0.18); put(at(o + 61), ting(76, 1.8), 0.1)
    # message final
    put(at(516), whoosh(0.2, 600, 2500), 0.15)
    put(at(526), ting(69, 1.6), 0.12); put(at(526), ting(76, 1.6), 0.08)

def pub():
    # son de la pub citron (rendu final 8 s) : le viewer la joue dès l'image 219 (source n = f - 198)
    src = os.path.join(os.path.dirname(__file__), '../../../../../livrables/NEUF_coca_citron_FR_8s_v1.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    s0 = int(at(219 - 198) * SR); d0 = int(at(219) * SR); d1 = int(at(390) * SR)
    n = d1 - d0; seg_ = a[s0:s0 + n].copy(); n = len(seg_)
    g = np.ones(n)
    k = int(at(244 - 219) * SR); g[:k] = np.linspace(0.15, 1, k) ** 2  # monte pendant la plongée
    k2 = int(0.25 * SR); g[-k2:] *= np.linspace(1, 0.3, k2)
    L[d0:d0 + n] += seg_[:, 0] * g * 0.9; R[d0:d0 + n] += seg_[:, 1] * g * 0.9

musique(); sons(); pub()
st = np.stack([L, R], 1)
st /= max(1e-9, np.abs(st).max()) / 0.9
out = sys.argv[1] if len(sys.argv) > 1 else 'son.wav'
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR), out], input=st.astype(np.float32).tobytes())
print('ok', out)
