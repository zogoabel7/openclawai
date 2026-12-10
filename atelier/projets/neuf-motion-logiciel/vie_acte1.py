#!/usr/bin/env python3
"""
vie_acte1.py : ajoute la vie EN CODE à l'acte 1 v2 (graine 23), dont le corps est figé.

Entrée  : video_ia/rendus/acte1v2_s23.mp4 (672×896, 97 images, 24 i/s)
Sortie  : video_ia/rendus/acte1v2_s23_vie.mp4 (libx264, crf 12, yuv444p, 24 i/s)

Ce qui est ajouté :
  1. Respiration (cycle ≈ 3,4 s, inspiration 2,0 s plus lente que l'expiration 1,4 s,
     départ en cours d'expiration pour ne pas commencer immobile) : montée du haut du buste
     (3,6 px aux épaules) + expansion de la cage thoracique (0,7 %), soit ≈ 5 px aux revers ;
     transfert de poids (balancement latéral lent, déphasé pour que ses arrêts ne tombent
     jamais sur ceux du souffle) ; micro-mouvements de posture lisses.
  2. Tête : le menton et la mâchoire suivent la respiration avec ≈ 0,3 s de retard et
     pivotent d'environ 0,5° ; la boucle d'oreille se balance comme un pendule (retard).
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
    A_exp_v=0.0085,      # expansion verticale (étirement total ≤ 1,2 %, pas de gélatine)
    centre_exp=(336.0, 535.0),
    w_v_bas=0.6,         # le bas du cadre monte aussi (60 %) : le buste se soulève en bloc
    ombre=0.025,         # les ombres des revers se creusent à l'inspiration (± 1,25 %)
    lum_epaules=0.010,   # le haut des épaules s'éclaire de 1 % à l'inspiration
    levre=0.6,           # la lèvre inférieure s'entrouvre au début de l'expiration (px)
    A_s=2.3,             # transfert de poids latéral (px au niveau des épaules)
    A_micro=0.55,        # micro-mouvements de posture (px), jamais tout à fait immobile
    A_micro_tete=0.7,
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
    w['tete'] = 1 - lisse(70.0, 165.0, YY)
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


def ecrire(images, chemin, crf=12):
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
         '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
         # sans images B + réglage grain : pas de scintillement alterné du tissu à l'encodage
         '-bf', '0', '-tune', 'grain',
         '-pix_fmt', 'yuv444p', '-r', '24', chemin], stdin=subprocess.PIPE)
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
    # le citron et le jus n'existent que dans le haut du cadre (jusqu'au rebord de la canette)
    a *= 1 - lisse(250.0, 290.0, YY)
    # on ignore les petits bruits isolés de compression
    core = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    garde = np.zeros(n, bool)
    garde[1:] = st[1:, cv2.CC_STAT_AREA] >= 4
    keep = garde[lab].astype(np.uint8)
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    a *= keep
    # léger épaississement + adoucissement : aucun liseré du citron d'origine
    a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    return np.clip(a, 0, 1)


# ---------------------------------------------------------------- gouttes de condensation
Y_SORTIE = 797.0   # rebord inférieur argenté : la goutte passe dessous et disparaît
# Vraies gouttes du bas de la canette (sous « SABORES », hors zone recollée par
# canette_label.py) : centre, demi-largeur, demi-hauteur, départ, accélération, vitesse initiale.
# A suit le chemin humide laissé par B (comme sur une vraie canette).
GOUTTES = [
    dict(nom='B', x=246.0, y=710.0, rx=6.5, ry=8.5, t0=8, acc=0.08, v0=0.20),
    dict(nom='C', x=209.0, y=622.0, rx=6.0, ry=7.5, t0=22, acc=0.12, v0=0.25),
    dict(nom='A', x=253.0, y=646.0, rx=5.5, ry=7.5, t0=40, acc=0.16, v0=0.25),
    dict(nom='D', x=195.0, y=681.0, rx=5.5, ry=7.5, t0=56, acc=0.20, v0=0.30),
]
SECHAGE_FIN = 94   # toutes les traînées sont sèches à l'image 94 (image 96 = source)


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
        # place d'origine rebouchée (la canette est fixe dans la source)
        P2 = R + 10
        zone = np.clip(g[yi - P2:yi + P2 + 1, xi - P2:xi + P2 + 1], 0, 255).astype(np.uint8)
        trou = np.zeros(zone.shape[:2], np.uint8)
        cv2.ellipse(trou, (P2, P2), (int(self.rx + 2), int(self.ry + 2)), 0, 0, 360, 1, -1)
        self.propre = cv2.inpaint(zone, trou, 5, cv2.INPAINT_TELEA).astype(np.float32)[10:-10, 10:-10]
        # sortie par le rebord, puis séchage de la traînée
        a, v0, dist = self.acc, self.v0, Y_SORTIE + self.ry - self.y
        self.t_sortie = self.t0 + (-v0 + np.sqrt(v0 * v0 + 2 * a * dist)) / a
        self.t_sec = min(self.t_sortie + 6, SECHAGE_FIN - 16)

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
        sec = 1 - lisse(gt.t_sec, gt.t_sec + 16, t)
        R = gt.R
        # ---- 1. la place d'origine se vide (rebouchée), elle sèche avec la traînée
        oy, ox = gt.yi - R, gt.xi - R
        ao = gt.alpha0 * lisse(gt.t0, gt.t0 + 2.0, t) * sec
        ao = (ao * lisse_can[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1])[..., None]
        res[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1] = \
            res[oy:oy + 2 * R + 1, ox:ox + 2 * R + 1] * (1 - ao) + gt.propre * ao
        # ---- 2. traînée humide : bande lisse un peu plus sombre, liseré brillant d'un côté
        y_haut, y_bas = gt.y, min(yt, Y_SORTIE + 4)
        if y_bas > y_haut + 1 and sec > 0:
            lg = gt.rx * 0.55
            y0_, y1_ = int(y_haut - gt.ry), int(min(H - 1, y_bas + 2))
            x0_, x1_ = int(gt.x - lg - 4), int(gt.x + lg + 5)
            Xz, Yz = XX[y0_:y1_, x0_:x1_], YY[y0_:y1_, x0_:x1_]
            sx = 1 - lisse(lg * 0.55, lg + 1.2, np.abs(Xz - gt.x))
            sy = lisse(y_haut - gt.ry * 0.6, y_haut, Yz) * (1 - lisse(y_bas - 3, y_bas + 1, Yz))
            frais = 0.55 + 0.45 * lisse(y_haut, y_bas, Yz)          # plus mouillé près de la goutte
            a = sx * sy * frais * sec * lisse_can[y0_:y1_, x0_:x1_]
            film = surface_lisse(res, y0_, y1_, x0_, x1_) * 0.95
            lis = np.exp(-((Xz - (gt.x - lg * 0.6)) ** 2) / (2 * 0.7 ** 2)) * 14.0   # reflet du film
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
        M = np.float32([[1, 0, 0], [0, et, (1 - et) * (R - gt.ry) + fy]])
        n = 2 * R + 1
        det = cv2.warpAffine(gt.detail, M, (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.warpAffine(gt.alpha0, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        y0_, x0_ = iy - R, gt.xi - R
        if y0_ + n > H:
            continue
        sortie = 1 - lisse(Y_SORTIE - gt.ry * 0.5, Y_SORTIE + gt.ry, yt)
        al = (al * sortie * lisse_can[y0_:y0_ + n, x0_:x0_ + n])[..., None]
        fond = surface_lisse(res, y0_, y0_ + n, x0_, x0_ + n)
        res[y0_:y0_ + n, x0_:x0_ + n] = res[y0_:y0_ + n, x0_:x0_ + n] * (1 - al) + (fond + det) * al
    return np.clip(res, 0, 255)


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
    # alpha de la canette : silhouette + 1 px, bord adouci (aucun liseré de veste)
    a_can = cv2.dilate(can.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    a_can = cv2.GaussianBlur(a_can, (0, 0), 0.8)
    a_can = np.maximum(a_can, can.astype(np.float32))[..., None]
    lisse_can = cv2.erode(can.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    lisse_can = cv2.GaussianBlur(lisse_can, (0, 0), 2.0)

    # plaque : corps figé des images 0 à 29 (avant le citron)
    plaque = np.median(np.stack([f.astype(np.float32) for f in src[:30]]), 0)
    # fond derrière la canette rebouché (le tissu peut glisser derrière ses bords)
    trou = cv2.dilate(can.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    sous_can = cv2.inpaint(np.clip(plaque, 0, 255).astype(np.uint8), trou, 6,
                           cv2.INPAINT_TELEA).astype(np.float32)
    rep = cv2.dilate(can.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    rep = cv2.GaussianBlur(rep.astype(np.float32), (0, 0), 0.7)[..., None]

    w = poids_statiques()

    # gouttes
    gouttes = [Goutte(src[0], d) for d in GOUTTES]

    out_all = []
    for t, f in enumerate(src):
        ff = f.astype(np.float32)
        a_lem = matte_citron(f, plaque, can)[..., None]
        corps = ff * (1 - a_lem) + plaque * a_lem          # corps sans citron
        corps = corps * (1 - rep) + sous_can * rep         # corps sans canette
        dx, dy = champ(float(t), w)
        warped = cv2.remap(corps, XX - dx, YY - dy, cv2.INTER_LANCZOS4,
                           borderMode=cv2.BORDER_REFLECT)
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
