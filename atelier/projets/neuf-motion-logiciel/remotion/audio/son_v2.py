"""Bande-son v2 : vraie musique + bruitages ElevenLabs (audio/el/), calés image par image.
Usage : python3 son_v2.py sortie.wav
"""
import os, sys, subprocess
import numpy as np

SR = 48000
FPS = 24
N = int(612 / FPS * SR)
ICI = os.path.dirname(os.path.abspath(__file__))


def charge(chemin, ss=0.0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', chemin, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    b = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def el(nom):
    return charge(os.path.join(ICI, 'el', nom + '.mp3'))


def s(f):
    return int(round(f / FPS * SR))


def pose(piste, son, f, g=1.0, pan=0.0):
    i = s(f)
    if i >= len(piste):
        return
    n = min(len(son), len(piste) - i)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    piste[i:i + n, 0] += son[:n, 0] * g * l * 1.414
    piste[i:i + n, 1] += son[:n, 1] * g * r * 1.414


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def fondu(x, a=0.005, b=0.02):
    x = x.copy()
    na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x


def coupe(x, a, b):
    return fondu(x[int(a * SR):int(b * SR)])


def reechantillonne(x, n):
    t = np.linspace(0, len(x) - 1, n)
    return np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


# ---------- sources ----------
musique = norm(el('musique'))
pub = (charge(os.path.join(ICI, '../../../../../livrables/NEUF_coca_citron_FR_8s_v1.mp4')))
rms = lambda x: np.sqrt(np.mean(x ** 2))
pub = pub * (rms(musique) / rms(pub)) * 1.8
clic = norm(el('clic'))
clavier = norm(el('clavier'))
whoosh = norm(coupe(el('whoosh'), 0.35, 1.6))
impact = norm(el('impact'))
lame = norm(coupe(el('lame'), 0.45, 2.0))
chute = norm(coupe(el('chute'), 1.45, 3.0))
feutre = norm(el('feutre'))
crissement = norm(coupe(el('crissement'), 1.0, 2.6))
ping = norm(el('ping'))
rembob = el('rembobine')
clunk = norm(coupe(rembob, 2.45, 3.0))

# frappes du clavier, isolées une par une (pics de l'enveloppe)
env = np.abs(clavier[:, 0])
h = SR // 100
e = np.array([env[i:i + h].mean() for i in range(0, len(env) - h, h)])
pics = [i for i in range(1, len(e) - 1) if e[i] > 0.35 * e.max() and e[i] >= e[i - 1] and e[i] >= e[i + 1]]
touches = [fondu(clavier[p * h - SR // 200: p * h + SR // 12]) for p in pics[:6]] or [clavier[:SR // 10]]

mus = np.zeros((N, 2), np.float32)
sfx = np.zeros((N, 2), np.float32)
amb = np.zeros((N, 2), np.float32)  # son de la pub

# ---------- 1. accroche (0–30) : la pub vit, puis rembobinage réel du son de la pub ----------
t0 = 100 / FPS
pose(amb, fondu(pub[int(t0 * SR): int(t0 * SR) + s(14)], 0.002, 0.01), 0, 0.9)
# rembobinage : le son de la pub de 4,45 s à 0 s, à l'envers, comprimé en 13 images (montée de hauteur)
seg = pub[: int((107 / FPS) * SR)][::-1]
pose(amb, fondu(reechantillonne(seg, s(13)), 0.005, 0.01), 12, 0.55)
pose(sfx, clic, 11, 0.6)
pose(sfx, whoosh, 25, 0.5)  # l'image se replie
pose(sfx, impact, 36.5, 0.95)  # le logo s'écrase

# ---------- musique : entre en plein sur l'impact du logo (temps fort à l'image 37) ----------
# les temps du fichier tombent à k*0.5 s - 0.01 ; on démarre le fichier à 0 pile sur l'image 37
deb = s(37)
dur_m = s(502) - deb
m1 = musique[: dur_m].copy()
pose(mus, fondu(m1, 0.003, 0.05), 37)
# reprise au logo (502) sur un début de mesure
m2 = musique[s(37) + 2 * SR: s(37) + 2 * SR + (N - s(502))].copy()
m2[-int(0.9 * SR):] *= np.linspace(1, 0, int(0.9 * SR))[:, None] ** 2
pose(mus, fondu(m2, 0.003, 0.05), 502)

# ---------- 2. fente + dessin du logiciel ----------
pose(sfx, lame, 43.5, 0.75)
pose(sfx, whoosh, 47, 0.55)
pose(sfx, fondu(feutre[: s(34)], 0.05, 0.25), 50, 0.28)

# ---------- 3. montage : chaque geste a son son ----------
for p in [93, 120, 125, 156, 188, 198, 233, 244]:
    pose(sfx, clic, p, 0.75, pan=0.15)
for p, r in {93: 101, 125: 137, 188: 196, 198: 202, 233: 237}.items():
    pose(sfx, clic, r, 0.45, pan=0.15)
for i, f in enumerate(np.linspace(216, 227, 8)):  # frappe « VRAI ZÉRO… »
    pose(sfx, touches[i % len(touches)], f, 0.7, pan=-0.1)
for f in [89, 101, 110, 119, 151, 185, 207, 214, 232, 243]:  # mouvements de caméra
    pose(sfx, whoosh, f - 2, 0.22)
pose(sfx, ping, 245, 0.35)  # rendu lancé

# ---------- 4. plongée + pub plein écran ----------
pose(sfx, whoosh, 246, 0.7)
pose(amb, fondu(pub[: s(406 - 262)], 0.01, 0.08), 262, 1.0)
# baisse de la musique sous la pub
g = np.ones(N)
a, b = s(258), s(266)
g[a:b] = np.linspace(1, 0.22, b - a)
g[b:s(404)] = 0.22
c, d = s(404), s(410)
g[c:d] = np.linspace(0.22, 0.0, d - c)
g[d:s(502)] = 0.0
mus *= g[:, None].astype(np.float32)

# ---------- 5. révélation : on recule, la tête de lecture rembobine TOUTE la vidéo ----------
pose(sfx, impact, 405.5, 0.55)  # recul : la pub devient un calque
pose(sfx, crissement, 414, 0.35)
# le vrai son de la vidéo (0–405), joué à l'envers en accéléré
avant = (mus + sfx * 0.8 + amb)[: s(405)][::-1]
pose(sfx, fondu(reechantillonne(avant, s(28)), 0.01, 0.02), 418, 0.32)
pose(sfx, clunk, 446, 0.8)
pose(sfx, whoosh, 488, 0.5)
pose(sfx, whoosh, 496, 0.7)

# ---------- 6. logo ----------
L0 = 502
pose(sfx, impact, L0 + 7.5, 0.5)  # F s'arrête
pose(sfx, chute, L0 + 25.5, 0.9)  # F tombe
for f in [39, 52]:  # sauts de N et E
    pose(sfx, whoosh, L0 + f, 0.3, pan=0.3)
pose(sfx, lame, L0 + 57.5, 0.6)  # la barre
pose(sfx, impact, L0 + 60.5, 0.8)
pose(sfx, ping, L0 + 61, 0.5)
for f in [564, 567, 570, 572]:  # lignes du message
    pose(sfx, clic, f, 0.3)

st = mus * 0.62 + sfx * 0.8 + amb * 1.0
st /= np.max(np.abs(st)) / 0.9
out = sys.argv[1] if len(sys.argv) > 1 else 'son_v2.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-af', 'acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11,volume=3.5dB,alimiter=limit=0.84:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', out], input=st.astype(np.float32).tobytes(), check=True)
print('ok', out)
