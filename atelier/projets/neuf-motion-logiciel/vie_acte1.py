#!/usr/bin/env python3
"""
vie_acte1.py : ajoute la vie EN CODE à l'acte 1 v2 (graine 23), dont le corps est figé.

Entrée  : video_ia/rendus/acte1v2_s23.mp4 (672×896, 97 images, 24 i/s)
Sortie  : video_ia/rendus/acte1v2_s23_vie.mp4 (libx264, crf 12, yuv444p, 24 i/s)

Ce qui est ajouté :
  1. Respiration (cycle ≈ 4,25 s : inspiration 2,4 s, plus lente que l'expiration 1,8 s ;
     les images 0 à 32 sont en pleine inspiration) : le buste se soulève (7 px aux revers,
     ≈ 1 px en bas du cadre, étirement ≤ 1,2 %), la cage thoracique s'élargit de 1 %,
     transfert de poids latéral, micro-mouvements ; les ombres des revers se creusent
     (2,5 %) et le haut des épaules s'éclaire (1 %) à l'inspiration.
  2. Tête : menton et mâchoire suivent avec 9 images de retard (3,5 px, roulis 0,8°),
     la lèvre inférieure s'entrouvre de 0,6 px au début de l'expiration ; la boucle
     d'oreille se balance comme un pendule (retard). Phase et vitesse du souffle à
     l'image 96 : video_ia/vie_test/respiration_fin_acte1.json (pour l'acte 2).
  3. La canette reste FIXE (pixels d'origine, aucune interpolation : compatible avec
     canette_label.py) ; le fond derrière elle est rebouché pour que le tissu puisse
     glisser derrière ses bords sans trou. Citron et filet de jus : matte par différence
     avec la plaque des images 0 à 29 (corps figé, sans citron), recomposés sans
     déformation par-dessus le corps animé.
  4. Toute déformation revient exactement à zéro à l'image 96 (raccord k04), avec une
     vitesse nulle (fin d'expiration naturelle), sans arrêt brusque.
  5. Gouttes de condensation : 4 vraies gouttes de la canette (bas de canette, sous la
     zone du lettrage recollée ensuite par canette_label.py) glissent vers le bas avec
     une légère accélération et laissent une traînée humide qui s'efface ; à l'image 96
     la canette est revenue à l'identique (gouttes sorties par le rebord, traînées sèches).

Lancer (depuis ce dossier) :
  python3 vie_acte1.py                       # rendu final
  python3 vie_acte1.py --debug               # + masques et champ dans video_ia/vie_test/
  python3 vie_acte1.py -o x.mp4 --crf 0      # sortie et qualité au choix
Mesures et planches : video_ia/vie_test/mesure2.py, mesure.py, planche.py, gouttes_zoom.py.
"""
import argparse
import os
import subprocess
import sys

import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
ENTREE = os.path.join(ICI, 'video_ia/rendus/acte1v2_s23.mp4')
SORTIE = os.path.join(ICI, 'video_ia/rendus/acte1v2_s23_vie.mp4')
TEST = os.path.join(ICI, 'video_ia/vie_test')
MASQUE_CANETTE = os.path.join(TEST, 'm_can_fill.npy')   # produit par --masque-canette

N_IMG = 97
DERNIERE = 96
H, W = 896, 672

# ---------------------------------------------------------------- réglages du jeu
P = dict(
    creux=-6.0,          # début de l'inspiration (avant l'image 0 : 0 à 32 en pleine inspiration)
    pic=52.0,            # sommet de l'inspiration (inspiration 58 images = 2,4 s)
    fin=96.0,            # fin d'expiration = image 96 (raccord k04) ; expiration 44 images = 1,8 s
    A_v=5.5,             # montée verticale du haut du buste (px)
    A_exp=0.010,         # expansion horizontale de la cage thoracique (1 %)
    A_exp_v=0.0080,      # expansion verticale (étirement total ≤ 1,2 %, pas de gélatine)
    centre_exp=(336.0, 535.0),
    w_v_bas=0.6,         # le bas du cadre monte aussi (60 %) : le buste se soulève en bloc
    ombre=0.025,         # les ombres des revers se creusent à l'inspiration (± 1,25 %)
    lum_epaules=0.010,   # le haut des épaules s'éclaire de 1 % à l'inspiration
    levre=0.6,           # la lèvre inférieure s'entrouvre au début de l'expiration (px)
    A_s=2.3,             # transfert de poids latéral (px au niveau des épaules)
    A_micro=0.55,        # micro-mouvements de posture (px), jamais tout à fait immobile
    A_micro_tete=1.1,     # micro-mouvements de la tête (px)
    A_tilt=0.9,          # inclinaison des épaules (px aux bords)
    periode_sway=96.0,   # balancement lent (images)
    phase_sway=None,     # calculée : passage à zéro au sommet du souffle (image 52)
    retard_tete=9,       # ≈ 0,4 s
    A_tete_v=3.5,        # le menton monte (px)
    A_tete_h=1.0,        # la tête suit le balancement (px)
    rot_tete=0.8,        # roulis de la tête (degrés)
    pivot_tete=(240.0, -130.0),
    rot_boucle=1.8,      # balancement de la boucle d'oreille (degrés)
    pivot_boucle=(63.0, -6.0),
    retard_boucle=5,
)


def lisse(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def souffle(t):
    """0 = expiré (image d'origine), 1 = inspiré. Montée cosinus lente, descente plus rapide."""
    c, p, f = P['creux'], P['pic'], P['fin']
    te = f - p                      # durée de l'expiration
    if t >= p:
        u = min((t - p) / te, 1.0)
        return 0.5 * (1 + np.cos(np.pi * u))
    if t >= c:
        u = (t - c) / (p - c)
        return 0.5 * (1 - np.cos(np.pi * u))
    # expiration précédente (même durée), on la prend en cours de route à l'image 0
    u = 1.0 - (c - t) / te
    return 0.5 * (1 + np.cos(np.pi * u)) if u > 0 else 1.0


def balance(t):
    """Transfert de poids lent, nul et à vitesse nulle à l'image 96."""
    v = DERNIERE - t
    # déphasé pour que ses arrêts ne tombent jamais sur ceux de la respiration (14, 62, 96)
    ph = P['phase_sway']
    if ph is None:   # zéro (vitesse max) au sommet de l'inspiration, extrêmes loin des arrêts
        ph = np.pi - 2 * np.pi * (DERNIERE - P['pic']) / P['periode_sway']
    return np.sin(2 * np.pi * v / P['periode_sway'] + ph) * lisse(0.0, 22.0, v)


def fin_douce(t, debut=78.0):
    return 1.0 - lisse(debut, DERNIERE, t)


def micro(t, graine):
    """Micro-mouvement lisse (somme de sinusoïdes lentes), nul et immobile à l'image 96."""
    rng = np.random.RandomState(graine)
    per = (41.0, 57.0, 77.0)
    ph = rng.uniform(0, 2 * np.pi, 3)
    am = (0.5, 0.35, 0.25)
    v = sum(a * np.sin(2 * np.pi * t / p + f) for a, p, f in zip(am, per, ph))
    return v * fin_douce(t, 72.0)


def courbes(t):
    k = P['retard_tete']
    return dict(
        mx=micro(t, 1), my=micro(t, 2), hx=micro(t, 3), hy=micro(t, 4),
        B=souffle(t),
        S=balance(t),
        Bt=souffle(t - k) * fin_douce(t),
        St=balance(t - k) * fin_douce(t),
        Sb=balance(t - k - P['retard_boucle']) * fin_douce(t, 74.0),
        L=lisse(P['pic'] - 2, P['pic'] + 6, t) * (1 - lisse(P['pic'] + 18, P['pic'] + 32, t)),
    )


# ---------------------------------------------------------------- champ de déplacement
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def poids_statiques():
    w = {}
    # montée verticale : 1 au-dessus de la ligne des épaules, w_v_bas en bas du cadre (linéaire :
    # étirement constant, aucune zone qui « gondole »)
    b = P['w_v_bas']
    w['v'] = b + (1 - b) * np.clip((H - YY) / (H - 250.0), 0, 1)
    # expansion de la cage thoracique : tout le buste sous le cou
    w['exp'] = lisse(170.0, 300.0, YY)
    # lèvre inférieure (bord visible en haut du cadre, vers x 313-363, y 0-8)
    w['levre'] = (1 - lisse(14.0, 30.0, np.hypot((XX - 338.0) / 1.6, YY - 2.0)))
    # transfert de poids : pivot aux hanches
    w['s'] = 0.3 + 0.7 * lisse(H, 220.0, YY)
    # inclinaison des épaules : zone des épaules
    w['tilt'] = lisse(120.0, 260.0, YY) * (1 - lisse(330.0, 600.0, YY))
    # tête (visage, mâchoire) : 1 en haut, 0 au milieu du cou
    w['tete'] = 1 - lisse(45.0, 215.0, YY)
    # boucle d'oreille (anneau doré autour de (63, 30))
    r = np.hypot(XX - 63.0, YY - 30.0)
    w['boucle'] = 1 - lisse(34.0, 52.0, r)
    return w


def rotation(theta_deg, piv):
    a = np.deg2rad(theta_deg)
    dx0, dy0 = XX - piv[0], YY - piv[1]
    ca, sa = np.cos(a), np.sin(a)
    return ca * dx0 - sa * dy0 - dx0, sa * dx0 + ca * dy0 - dy0


def champ(t, w):
    c = courbes(t)
    B, S = c['B'], c['S']
    cx = W / 2.0
    # corps
    ex, ey = P['centre_exp']
    dx = P['A_exp'] * B * (XX - ex) * w['exp'] + (P['A_s'] * S + P['A_micro'] * c['mx']) * w['s']
    # au-dessus des revers (y < 300) l'expansion ne fait plus que soulever : le cou suit le buste
    dy = (-P['A_v'] * B * w['v'] + P['A_exp_v'] * B * (np.maximum(YY, 300.0) - ey)
          + P['A_tilt'] * S * (XX - cx) / cx * w['tilt'] + P['A_micro'] * c['my'] * w['s'])
    # tête : suit le buste avec retard, + roulis
    rx, ry = rotation(P['rot_tete'] * c['St'], P['pivot_tete'])
    hx = P['A_tete_h'] * c['St'] + 0.5 * P['A_s'] * c['St'] + rx + P['A_micro_tete'] * c['hx']
    hy = -P['A_tete_v'] * c['Bt'] + ry + P['A_micro_tete'] * c['hy']
    wt = w['tete']
    dx = wt * hx + (1 - wt) * dx
    dy = wt * hy + (1 - wt) * dy
    # boucle d'oreille : pendule accroché au lobe, en plus du mouvement de la tête
    bx, by = rotation(P['rot_boucle'] * c['Sb'], P['pivot_boucle'])
    dx = dx + w['boucle'] * bx
    dy = dy + w['boucle'] * by
    # lèvre inférieure qui s'entrouvre (descend) au début de l'expiration
    dy = dy + P['levre'] * c['L'] * w['levre']
    return dx.astype(np.float32), dy.astype(np.float32)


# ---------------------------------------------------------------- lecture / écriture
def lire(chemin):
    cap = cv2.VideoCapture(chemin)
    im = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        im.append(f)
    return im


# Encodage UNIQUE des masters des trois actes (même netteté à chaque coupe) :
#   libx264, preset slow, crf 12, sans images B (-bf 0 : pas de scintillement alterné du tissu),
#   tune grain (le grain n'est pas lissé d'une image à l'autre), yuv444p, 24 i/s.
# La livraison finale (téléphone, yuv420p) se fait au montage, en un seul réencodage.
ENCODAGE = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-bf', '0', '-tune', 'grain',
            '-pix_fmt', 'yuv444p', '-r', '24']


def ecrire(images, chemin, crf=12):
    enc = list(ENCODAGE)
    enc[enc.index('-crf') + 1] = str(crf)
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
         '-r', '24', '-i', '-'] + enc + [chemin], stdin=subprocess.PIPE)
    for f in images:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit('ffmpeg a échoué')


# ---------------------------------------------------------------- masques
def masque_canette(img):
    """Silhouette de la canette (rembg isnet sur l'image 0), trous bouchés ligne par ligne."""
    from PIL import Image
    from rembg import new_session, remove
    s = new_session('isnet-general-use')
    box = (70, 200, 385, 850)
    m = np.array(remove(Image.fromarray(img[:, :, ::-1]).crop(box), session=s, only_mask=True))
    M = np.zeros((H, W), bool)
    M[box[1]:box[3], box[0]:box[2]] = m > 127
    F = np.zeros_like(M)
    for y in range(H):
        xs = np.where(M[y])[0]
        if len(xs):
            F[y, xs.min():xs.max() + 1] = True
    for x in range(W):
        ys = np.where(F[:, x])[0]
        if len(ys):
            F[ys.min():ys.max() + 1, x] = True
    F = cv2.morphologyEx(F.astype(np.uint8), cv2.MORPH_OPEN,
                         cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    return F


def matte_citron(f, plaque, can):
    """Citron, filet et gouttes de jus : différence avec la plaque (corps figé, sans citron)."""
    d = np.abs(f.astype(np.float32) - plaque).max(2)
    d = cv2.GaussianBlur(d, (0, 0), 1.0)
    a = np.clip((d - 7.0) / 12.0, 0, 1)
    # le citron et le jus ÉCLAIRCISSENT toujours ce qu'ils couvrent ; un pixel sombre qui s'est
    # assombri est une dérive de la peau (lèvre, menton) : il doit suivre le corps, pas le citron
    Lf0 = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    Lp0 = cv2.cvtColor(np.clip(plaque, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    peau = (1 - lisse(105.0, 125.0, Lf0)) * (1 - lisse(0.0, 6.0, Lf0 - Lp0)) * (1 - lisse(110.0, 130.0, Lp0))
    a *= 1 - peau
    # un pixel couleur du mur (jaune-orangé saturé) n'est jamais du citron : c'est le contour du
    # menton qui a dérivé dans la source (sinon un ancien contour reste figé à côté du citron)
    labf = cv2.cvtColor(f, cv2.COLOR_BGR2Lab).astype(np.float32)
    a *= 1 - lisse(184.0, 196.0, labf[..., 2]) * lisse(132.0, 138.0, labf[..., 1])
    # le citron et le jus n'existent que dans le haut du cadre (jusqu'au rebord de la canette)
    a *= 1 - lisse(250.0, 290.0, YY)
    # on ignore les petits bruits isolés de compression
    # On ne garde que ce qui est vraiment citron ou jus : les grandes taches (citron, filet) et
    # les petites taches CLAIRES qui éclaircissent l'image (gouttes de jus). Les petits écarts de
    # la source sur la lèvre, le menton ou la boucle d'oreille (dérive IA de 1 px) sont exclus :
    # recollés sans déformation, ils dédoublaient les contours.
    core = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    Lf = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    Lp = cv2.cvtColor(np.clip(plaque, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    idx = lab.reshape(-1)
    cnt = np.bincount(idx, minlength=n).astype(np.float32) + 1e-6
    lum = np.bincount(idx, Lf.reshape(-1), minlength=n) / cnt
    gain = np.bincount(idx, (Lf - Lp).reshape(-1), minlength=n) / cnt
    cy = np.bincount(idx, YY.reshape(-1), minlength=n) / cnt
    cx = np.bincount(idx, XX.reshape(-1), minlength=n) / cnt
    aire = st[:, cv2.CC_STAT_AREA]
    # gouttes de jus : seulement sous le citron (impact et éclaboussures, y > 110)
    garde = (aire >= 150) | ((aire >= 3) & (lum > 125) & (gain > 20) & (cy > 110))
    garde[0] = False
    keep = garde[lab].astype(np.uint8)
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    a *= keep
    # léger épaississement + adoucissement : aucun liseré du citron d'origine
    # (halo réduit au strict nécessaire : au-delà, l'ancien contour du menton restait figé)
    a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    return np.clip(a, 0, 1)


# ---------------------------------------------------------------- gouttes de condensation
Y_SORTIE = 797.0   # rebord inférieur argenté : la goutte passe dessous et disparaît
# Vraies gouttes du bas de la canette (sous « SABORES », hors zone recollée par
# canette_label.py) : centre, demi-largeur, demi-hauteur, départ, accélération, vitesse initiale.
# A suit le chemin humide laissé par B (comme sur une vraie canette).
GOUTTES = [
    dict(nom='B', x=246.0, y=710.0, rx=6.5, ry=8.5, t0=8, acc=0.08, v0=0.20),
    # C dérive de 6 px vers la gauche pour contourner la petite goutte fixe (212, 687)
    dict(nom='C', x=209.0, y=622.0, rx=6.0, ry=7.5, t0=22, acc=0.12, v0=0.25, derive=-6.0),
    dict(nom='A', x=253.0, y=646.0, rx=5.5, ry=7.5, t0=40, acc=0.16, v0=0.25),
    dict(nom='D', x=195.0, y=681.0, rx=5.5, ry=7.5, t0=56, acc=0.20, v0=0.30),
]
SECHAGE_FIN = 94   # toutes les traînées sont sèches à l'image 94 (image 96 = source)
SECHAGE = 12       # durée du séchage d'une traînée (images)


class Goutte:
    def __init__(self, f0, d):
        self.__dict__.update(d)
        g = f0.astype(np.float32)
        R = int(np.ceil(max(self.rx, self.ry))) + 6
        self.R = R
        xi, yi = int(round(self.x)), int(round(self.y))
        self.xi, self.yi = xi, yi
        patch = g[yi - R:yi + R + 1, xi - R:xi + R + 1]
        self.detail = patch - cv2.GaussianBlur(patch, (0, 0), 4)     # relief de la vraie goutte
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        e = np.hypot(xx / self.rx, yy / self.ry)
        self.alpha0 = (1 - lisse(0.8, 1.2, e)).astype(np.float32)
        self.derive = d.get('derive', 0.0)
        # place d'origine rebouchée par une COPIE DE TEXTURE voisine (pas un disque lisse) :
        # lumière locale (Telea très flou) + relief d'une zone voisine sans goutte
        P2 = R + 10
        zone = np.clip(g[yi - P2:yi + P2 + 1, xi - P2:xi + P2 + 1], 0, 255).astype(np.uint8)
        trou = np.zeros(zone.shape[:2], np.uint8)
        cv2.ellipse(trou, (P2, P2), (int(self.rx + 2), int(self.ry + 2)), 0, 0, 360, 1, -1)
        base = cv2.inpaint(zone, trou, 5, cv2.INPAINT_TELEA).astype(np.float32)
        base = cv2.GaussianBlur(base, (0, 0), 4)[10:-10, 10:-10]
        hp = g - cv2.GaussianBlur(g, (0, 0), 4)
        # texture voisine dont le relief ressemble à celui qui entoure la goutte (ni plus lisse,
        # ni une autre grosse goutte) : sinon la place vide se voit comme un disque lisse
        anneau = (self.alpha0 < 0.05) & (np.hypot(xx / self.rx, yy / self.ry) < 2.0)
        e_ref = float(np.abs(hp[yi - R:yi + R + 1, xi - R:xi + R + 1]).mean(2)[anneau].mean())
        meilleur = None
        for ox, oy in [(-2 * R, 0), (2 * R, 0), (-2 * R, -R), (2 * R, -R), (0, -2 * R),
                       (-2 * R, R), (2 * R, R), (-R, -2 * R), (R, -2 * R), (-R, 2 * R), (R, 2 * R)]:
            dz = hp[yi + oy - R:yi + oy + R + 1, xi + ox - R:xi + ox + R + 1]
            a_ = np.abs(dz).mean(2)
            e = float((a_ * self.alpha0).sum() / self.alpha0.sum())
            cout = abs(e - e_ref) + 0.3 * max(0.0, float((a_ * self.alpha0).max()) - 3 * e_ref)
            if meilleur is None or cout < meilleur[0]:
                meilleur = (cout, dz)
        self.propre = base + meilleur[1]
        # sortie par le rebord, puis séchage de la traînée (10 à 12 images)
        a, v0, dist = self.acc, self.v0, Y_SORTIE + self.ry - self.y
        self.t_sortie = self.t0 + (-v0 + np.sqrt(v0 * v0 + 2 * a * dist)) / a
        self.t_sec = min(self.t_sortie + 4, SECHAGE_FIN - SECHAGE)

    def x_de_y(self, y):
        return self.x + self.derive * lisse(self.y, self.y + 70.0, y)

    def y_t(self, t):
        u = max(t - self.t0, 0.0)
        return self.y + self.v0 * u + 0.5 * self.acc * u * u

    def v_t(self, t):
        return 0.0 if t < self.t0 else self.v0 + self.acc * (t - self.t0)


def surface_lisse(img, y0, y1, x0, x1, pad=10):
    """Surface de la canette sans micro-gouttes (film d'eau) autour d'une zone."""
    Y0, Y1, X0, X1 = max(0, y0 - pad), min(H, y1 + pad), max(0, x0 - pad), min(W, x1 + pad)
    z = np.clip(img[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)
    z = cv2.GaussianBlur(cv2.medianBlur(z, 5).astype(np.float32), (0, 0), 1.5)
    return z[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]


def appliquer_gouttes(out, gouttes, t, lisse_can):
    res = out.astype(np.float32)
    for gt in gouttes:
        if t < gt.t0:
            continue
        yt = gt.y_t(t)
        sec = 1 - lisse(gt.t_sec, gt.t_sec + SECHAGE, t)
        R = gt.R
        # ---- 1. la place d'origine se vide (rebouchée), elle sèche avec la traînée
        oy, ox = gt.yi - R, gt.xi - R
        ao = gt.alpha0 * sec        # effacée dès la première image du glissement
        ao = (ao * lisse_can[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1])[..., None]
        res[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1] = \
            res[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1] * (1 - ao) + gt.propre * ao
        # ---- 2. traînée humide : bande lisse un peu plus sombre, liseré brillant d'un côté
        y_haut, y_bas = gt.y, min(yt, Y_SORTIE + 4)
        if y_bas > y_haut + 1 and sec > 0:
            lg = gt.rx * 0.55
            y0_, y1_ = int(y_haut - gt.ry), int(min(H - 1, y_bas + 2))
            x0_ = int(min(gt.x, gt.x + gt.derive) - lg - 4)
            x1_ = int(max(gt.x, gt.x + gt.derive) + lg + 5)
            Xz, Yz = XX[y0_:y1_, x0_:x1_], YY[y0_:y1_, x0_:x1_]
            xc = gt.x_de_y(Yz)
            sx = 1 - lisse(lg * 0.55, lg + 1.2, np.abs(Xz - xc))
            sy = lisse(y_haut - gt.ry * 0.6, y_haut, Yz) * (1 - lisse(y_bas - 3, y_bas + 1, Yz))
            frais = 0.55 + 0.45 * lisse(y_haut, y_bas, Yz)          # plus mouillé près de la goutte
            a = sx * sy * frais * sec * lisse_can[y0_:y1_, x0_:x1_]
            film = surface_lisse(res, y0_, y1_, x0_, x1_) * 0.95
            lis = np.exp(-((Xz - (xc - lg * 0.6)) ** 2) / (2 * 0.7 ** 2)) * 14.0   # reflet du film
            film = film + (lis * sy * frais)[..., None]
            res[y0_:y1_, x0_:x1_] = res[y0_:y1_, x0_:x1_] * (1 - a[..., None]) + film * a[..., None]
        # ---- 3. la goutte : vrai relief copié, étiré vers le bas quand elle prend de la vitesse
        if yt > Y_SORTIE + gt.ry:
            continue
        v = gt.v_t(t)
        et = 1.0 + min(v * 0.07, 0.35)
        # étirement vertical autour du haut de la goutte + position sous-pixel
        iy = int(np.floor(yt))
        fy = yt - iy
        xt = gt.x_de_y(yt)
        fx = xt - gt.xi
        M = np.float32([[1, 0, fx], [0, et, (1 - et) * (R - gt.ry) + fy]])
        n = 2 * R + 1
        det = cv2.warpAffine(gt.detail, M, (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.warpAffine(gt.alpha0, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        y0_, x0_ = iy - R, gt.xi - R
        if abs(fx) > R / 2:
            continue
        if y0_ + n > H:
            continue
        sortie = 1 - lisse(Y_SORTIE - gt.ry * 0.5, Y_SORTIE + gt.ry, yt)
        al = (al * sortie * lisse_can[y0_:y0_ + n, x0_:x0_ + n])[..., None]
        fond = surface_lisse(res, y0_, y0_ + n, x0_, x0_ + n)
        res[y0_:y0_ + n, x0_:x0_ + n] = res[y0_:y0_ + n, x0_:x0_ + n] * (1 - al) + (fond + det) * al
    return np.clip(res, 0, 255)


# ---------------------------------------------------------------- raccord avec l'acte 2
def exporter_respiration():
    """État du souffle à l'image 96, pour que l'acte 2 reparte en inspiration sans arrêt."""
    import json
    t = float(DERNIERE)
    d = dict(
        acte='acte1v2_s23_vie', image=DERNIERE, fps=24,
        souffle_B=float(souffle(t)),
        vitesse_B_par_image=float(souffle(t) - souffle(t - 1)),
        phase='fin d’expiration (repos) : déformation nulle = clé k04',
        suite_conseillee=dict(
            debut_inspiration_image_acte2=0,
            duree_inspiration_images=P['pic'] - P['creux'],
            duree_expiration_images=P['fin'] - P['pic'],
            forme='B = 0,5·(1 − cos(π·u)) en inspiration, 0,5·(1 + cos(π·u)) en expiration',
            note='départ de l’inspiration dès l’image 0 de l’acte 2 ; le balancement et les '
                 'micro-mouvements repartent de zéro avec une rampe douce de 8 à 12 images',
        ),
        amplitudes={k: P[k] for k in ('A_v', 'A_exp', 'A_exp_v', 'centre_exp', 'w_v_bas', 'A_s',
                                       'A_tilt', 'A_micro', 'A_tete_v', 'rot_tete', 'retard_tete',
                                       'rot_boucle', 'ombre', 'lum_epaules')},
        tete_B_image96=float(courbes(t)['Bt']),  # tête amortie aussi : 0 à l'image 96
        encodage=' '.join(ENCODAGE),
    )
    chemin = os.path.join(TEST, 'respiration_fin_acte1.json')
    with open(chemin, 'w') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)
    print('écrit :', chemin)


# ---------------------------------------------------------------- rendu
def rendre(debug=False, crf=12):
    src = lire(ENTREE)
    assert len(src) == N_IMG, len(src)
    os.makedirs(TEST, exist_ok=True)
    if os.path.exists(MASQUE_CANETTE):
        can = np.load(MASQUE_CANETTE).astype(bool)
        can = cv2.morphologyEx(can.astype(np.uint8), cv2.MORPH_OPEN,
                               cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    else:
        can = masque_canette(src[0])
        np.save(MASQUE_CANETTE, can)
    # alpha de la canette : silhouette rétrécie de 1 px, fondu de 2 px
    a_can = cv2.erode(can.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    a_can = cv2.GaussianBlur(a_can, (0, 0), 1.0)[..., None]
    lisse_can = cv2.erode(can.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    lisse_can = cv2.GaussianBlur(lisse_can, (0, 0), 2.0)

    # plaque : corps figé des images 0 à 29 (avant le citron)
    plaque = np.median(np.stack([f.astype(np.float32) for f in src[:30]]), 0)
    # fond derrière la canette : chaque pixel caché prend la valeur du pixel visible le plus
    # proche DANS LA MÊME IMAGE (prolongement net du tissu ou de l'ombre, pas de flou) ; seuls
    # 1 à 7 px de cette bande se découvrent quand le buste bouge.
    trou = cv2.dilate(can.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    _, lab = cv2.distanceTransformWithLabels(trou, cv2.DIST_L2, 5,
                                             labelType=cv2.DIST_LABEL_PIXEL)
    ys_, xs_ = np.where(trou == 0)
    idx = np.zeros(lab.max() + 1, np.int64)
    idx[lab[trou == 0]] = ys_ * W + xs_
    proche = idx[lab].reshape(-1)                       # pixel visible le plus proche
    rep = cv2.dilate(can.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    rep = cv2.GaussianBlur(rep.astype(np.float32), (0, 0), 0.7)[..., None]

    # plis qui vivent : ombres des revers et du creux sous l'épaule (tissu en demi-teinte,
    # pas la peau sombre), haut des épaules qui monte vers la lumière
    Lp = cv2.cvtColor(np.clip(plaque, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    Ls = cv2.GaussianBlur(Lp, (0, 0), 3.0)            # sans le grain du tissu
    ombre = np.clip((cv2.GaussianBlur(Ls, (0, 0), 25) - Ls) / 16.0, 0, 1)
    ombre *= lisse(70.0, 110.0, Lp) * lisse(200.0, 260.0, YY)
    ombre *= 1 - cv2.dilate(can.astype(np.uint8), np.ones((15, 15), np.uint8))
    ombre = cv2.GaussianBlur(ombre, (0, 0), 2.0)
    epaules = np.exp(-(((XX - 560) / 130) ** 2 + ((YY - 290) / 45) ** 2)) + \
        np.exp(-(((XX - 30) / 80) ** 2 + ((YY - 215) / 45) ** 2))
    if debug:
        cv2.imwrite(os.path.join(TEST, 'dbg_ombres.png'), (ombre * 255).astype(np.uint8))

    w = poids_statiques()

    # gouttes
    gouttes = [Goutte(src[0], d) for d in GOUTTES]

    out_all = []
    for t, f in enumerate(src):
        ff = f.astype(np.float32)
        a_lem = matte_citron(f, plaque, can)[..., None]
        corps = ff * (1 - a_lem) + plaque * a_lem          # corps sans citron
        sous_can = corps.reshape(-1, 3)[proche].reshape(H, W, 3)
        corps = corps * (1 - rep) + sous_can * rep         # corps sans canette
        dx, dy = champ(float(t), w)
        mx_, my_ = XX - dx, YY - dy
        # bord du cadre : on prolonge la dernière ligne (pas de miroir : il dédoublait la lèvre)
        warped = cv2.remap(corps, mx_, my_, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        # lumière des plis (masques déformés avec le corps), nulle quand le souffle est nul
        B = souffle(float(t))
        g = 1.0 - P['ombre'] * B * cv2.remap(ombre, mx_, my_, cv2.INTER_LINEAR) \
            + P['lum_epaules'] * B * cv2.remap(epaules.astype(np.float32), mx_, my_, cv2.INTER_LINEAR)
        warped = warped * g[..., None]
        # on n'ajoute que la variation due au mouvement : déplacement nul = image source exacte ;
        # canette, citron et jus gardent leurs pixels d'origine
        out = ff + (warped - corps) * (1 - a_can) * (1 - a_lem)
        out = appliquer_gouttes(out, gouttes, t, lisse_can)
        out_all.append(np.clip(out + 0.5, 0, 255).astype(np.uint8))
        if debug and t in (0, 40, 62, 80, 96):
            cv2.imwrite(os.path.join(TEST, f'dbg_matte_{t:03d}.png'), (a_lem[..., 0] * 255).astype(np.uint8))
            mag = np.hypot(dx, dy)
            cv2.imwrite(os.path.join(TEST, f'dbg_champ_{t:03d}.png'),
                        np.clip(mag / 5.0 * 255, 0, 255).astype(np.uint8))
    # raccord : l'image 96 doit être l'image source (déformation nulle)
    ecart = np.abs(out_all[DERNIERE].astype(int) - src[DERNIERE].astype(int)).mean()
    print(f'écart image 96 / source : {ecart:.3f}')
    ecrire(out_all, SORTIE, crf)
    print('écrit :', SORTIE)
    exporter_respiration()
    if debug:
        with open(os.path.join(TEST, 'gouttes.txt'), 'w') as fh:
            for gt in gouttes:
                fh.write(f'{gt.nom} x={gt.x} y={gt.y} t0={gt.t0} sortie={gt.t_sortie:.1f} sec={gt.t_sec:.1f}\n')
        for t in range(N_IMG):
            c = courbes(float(t))
            print(t, ' '.join(f'{k}={v:+.2f}' for k, v in c.items()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--debug', action='store_true')
    ap.add_argument('-o', '--sortie', default=SORTIE)
    ap.add_argument('--crf', type=int, default=12)
    a = ap.parse_args()
    SORTIE = a.sortie
    rendre(a.debug, a.crf)
