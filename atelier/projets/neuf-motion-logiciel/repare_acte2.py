#!/usr/bin/env python3
"""
repare_acte2.py : réparations EN CODE de l'acte 2 v3, graine 7 (video_ia/rendus/acte2v3_s7.mp4,
121 images, image 0 = k04 = dernière image de l'acte 1 « vie », image 120 = k11).

Points du contrôle qualité (analyse/qc_acte2v3/rapport.md › « Réparations en code ») :
  1. Images 0 à 8 : raccord avec la fin de l'acte 1 (image 0 = dernière image de
     acte1v2_s23_vie, puis retour progressif vers s7 recalé), fond au-dessus du rebord rebouché
     par la plaque des images 8 à 12 recalée, citron et filet découpés dans la dernière image de
     l'acte 1 : le filet s'amincit et se coupe à 2, dernières gouttes 2 à 5, le citron monte et
     sort par le haut de 1 à 6 (départ doux, accélération, rotation, flou de bougé).
  2. Entrée de la main 13 à 21 : la main nette de l'image 21 (matte par différence avec la
     plaque 12 à 14) monte du bord bas droit, flou de bougé proportionnel à la vitesse,
     fondu de raccord sur 20 et 21 seulement.
  3. Effacements : couronne translucide 24 à 40 et gouttes en l'air 70 à 88 (fond des images
     voisines recalé) ; 2 ou 3 vraies gouttes qui retombent 24 à 32.
  4. Image 56 = image 57 recalée vers 55 (mi-chemin du flux), flou de bougé le long du flux.
  5. Respiration 0 à 120 dans la continuité de l'acte 1 (inspiration 0-58, expiration 58-102,
     inspiration 102-120), cartes de poids qui suivent le buste (similitude estimée par ECC),
     amplitudes × échelle du buste, main + canette rigides, tête et boucles 56 à 96.
     État exporté : video_ia/vie_test/respiration_fin_acte2.json
  6. Clignement 112 à 119 (fermeture 112-114, fermé 115, réouverture 116-119), 120 intacte.
  8. 2 ou 3 gouttes de condensation qui glissent sur la canette, sous la zone du lettrage.
Le point 7 (lettrage) est fait ensuite par canette_label.py : la canette reste rigide.

Lancer (depuis ce dossier) : python3 repare_acte2.py [--debug]
Caches (masques rembg, suivis) : video_ia/a2_test/cache/ (recalculés s'ils manquent).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

import vie_acte1 as V
from vie_acte1 import lisse, ENCODAGE

ICI = os.path.dirname(os.path.abspath(__file__))
ENTREE = os.path.join(ICI, 'video_ia/rendus/acte2v3_s7.mp4')
ACTE1 = os.path.join(ICI, 'video_ia/rendus/acte1v2_s23_vie.mp4')
SORTIE = os.path.join(ICI, 'video_ia/rendus/acte2v3_s7_repare.mp4')
TEST = os.path.join(ICI, 'video_ia/a2_test')
CACHE = os.path.join(TEST, 'cache')
JSON1 = os.path.join(ICI, 'video_ia/vie_test/respiration_fin_acte1.json')
JSON2 = os.path.join(ICI, 'video_ia/vie_test/respiration_fin_acte2.json')
H, W = 896, 672
N = 121
YY, XX = V.YY, V.XX
CRIT = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 150, 1e-6)


def gris(im, flou=1.5):
    return cv2.GaussianBlur(cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
                            .astype(np.float32), (0, 0), flou)


def ecc_affine(ref, mov, masque=None, flou=1.5, mode=cv2.MOTION_AFFINE, Winit=None):
    """W tel que mov recalé = warpAffine(mov, W, WARP_INVERSE_MAP) ≈ ref (W : ref -> mov)."""
    Wm = np.eye(2, 3, dtype=np.float32) if Winit is None else Winit.astype(np.float32).copy()
    try:
        _, Wm = cv2.findTransformECC(gris(ref, flou), gris(mov, flou), Wm, mode, CRIT,
                                     None if masque is None else masque.astype(np.uint8), 5)
    except cv2.error:
        pass
    return Wm


def recale(im, Wm, interp=cv2.INTER_CUBIC):
    """Image mov ramenée dans le repère ref (W : ref -> mov)."""
    return cv2.warpAffine(im, Wm, (W, H), flags=interp | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE)


def flou_bouge(rgba, dx, dy, n=9):
    """Flou de bougé directionnel (moyenne de n copies décalées le long de (dx, dy))."""
    L = np.hypot(dx, dy)
    if L < 0.6:
        return rgba
    acc = np.zeros_like(rgba)
    for s in np.linspace(-0.5, 0.5, n):
        M = np.float32([[1, 0, s * dx], [0, 1, s * dy]])
        acc += cv2.warpAffine(rgba, M, (rgba.shape[1], rgba.shape[0]), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT)
    return acc / n


def pose(fond, rgba_premul):
    """Compose un calque prémultiplié (BGR*a, a) sur le fond."""
    a = rgba_premul[..., 3:4]
    return fond * (1 - a) + rgba_premul[..., :3]


# ================================================================ 1. raccord, citron, filet (0-8)
def calque(img, a):
    """Calque prémultiplié float32 (B, G, R, a)."""
    a = a.astype(np.float32)
    return np.dstack([img.astype(np.float32) * a[..., None], a])


def transforme_calque(c, dx=0.0, dy=0.0, rot=0.0, centre=(0.0, 0.0), sx=1.0, cx_s=0.0):
    M = cv2.getRotationMatrix2D(centre, rot, 1.0)
    M[0, 2] += dx
    M[1, 2] += dy
    if sx != 1.0:
        S = np.float32([[sx, 0, (1 - sx) * cx_s], [0, 1, 0], [0, 0, 1]])
        M = (np.vstack([M, [0, 0, 1]]) @ S)[:2]
    return cv2.warpAffine(c, M.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT)


def goutte_jus(c_filet, x, y, rx=4.0, ry=7.0):
    """Une goutte découpée dans le filet de jus (vraie texture), centrée sur (x, y)."""
    e = np.hypot((XX - x) / rx, (YY - y) / ry)
    m = (1 - lisse(0.7, 1.15, e)).astype(np.float32)
    return c_filet * m[..., None]


def reparer_debut(img, debug=False):
    """Images 0 à 8 : raccord avec la fin de l'acte 1, citron qui sort, filet coupé."""
    A1 = V.lire(ACTE1)[-1].astype(np.float32)
    a1_src = V.lire(V.ENTREE)
    pl1 = np.median(np.stack([f.astype(np.float32) for f in a1_src[:30]]), 0)
    can1 = np.load(V.MASQUE_CANETTE).astype(bool)
    a = V.matte_citron(a1_src[96], pl1, can1)
    # calques (repère de l'acte 1)
    zone_filet = ((np.abs(XX - 304) <= 20) & (YY >= 99) & (YY <= 216)).astype(np.float32)
    zone_citron = ((YY < 136) & ~((np.abs(XX - 304) <= 20) & (YY >= 99))).astype(np.float32)
    zone_citron = cv2.GaussianBlur(zone_citron, (0, 0), 1.0)
    zone_filet = cv2.GaussianBlur(zone_filet, (0, 0), 1.0) * (1 - zone_citron)
    # pas de mur dans le calque du citron (jaune-orangé saturé : Lab b > 190)
    lab1 = cv2.cvtColor(A1.astype(np.uint8), cv2.COLOR_BGR2Lab).astype(np.float32)
    zone_citron = zone_citron * (1 - lisse(182.0, 194.0, lab1[..., 2]))
    a_cit, a_fil = a * zone_citron, a * zone_filet
    # le citron est plein : on bouche les trous de la matte (taches sombres de la pulpe)
    plein = cv2.morphologyEx((a_cit > 0.5).astype(np.uint8), cv2.MORPH_CLOSE,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    inv = (1 - plein).astype(np.uint8)
    cv2.floodFill(inv, np.zeros((H + 2, W + 2), np.uint8), (5, 200), 0)
    clair = cv2.cvtColor(A1.astype(np.uint8), cv2.COLOR_BGR2GRAY) > 110     # pas la peau sombre
    plein = cv2.GaussianBlur((((plein | inv) * zone_citron > 0.5) & clair).astype(np.float32), (0, 0), 0.8)
    plein *= zone_citron
    a_cit = np.maximum(a_cit, cv2.erode(plein, np.ones((3, 3), np.uint8)))
    a_ecl = np.clip(a - a_cit - a_fil, 0, 1)
    C_cit, C_fil, C_ecl = calque(A1, a_cit), calque(A1, a_fil), calque(A1, a_ecl)
    # axe du filet, ligne par ligne
    cx_filet = np.full(H, 306.0)
    for y in range(96, 217):
        r = a_fil[y]
        if r.sum() > 0.5:
            cx_filet[y] = float((r * np.arange(W)).sum() / r.sum())
    # zone rebouchée par la plaque : tout ce qui est au-dessus du rebord, hors canette
    R0 = ((YY < 262) & ~cv2.dilate(can1.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool))
    R0 = cv2.GaussianBlur(R0.astype(np.float32), (0, 0), 1.5)
    # fond de l'acte 1 sans citron ni jus : au-dessus du rebord, la plaque de l'acte 1 (corps au
    # repos, déformation nulle à l'image 96)
    A1bg = A1 * (1 - R0[..., None]) + pl1 * R0[..., None]
    m_ecc = np.ones((H, W), np.uint8)
    m_ecc[0:265, 140:W] = 0                              # citron, filet, brume
    out = {}
    plaques = [img[k] for k in range(8, 13)]
    for t in range(0, 9):
        f = img[t].astype(np.float32)
        Wt = ecc_affine(f, A1, m_ecc)                    # repère t -> repère acte 1
        A1t = recale(A1bg, Wt)
        Rt = recale(R0, Wt, cv2.INTER_LINEAR)
        acc = np.zeros_like(f)
        for p in plaques:
            acc += recale(p.astype(np.float32), ecc_affine(f, p, m_ecc))
        plaque_t = acc / len(plaques)
        k = 1.0 if t <= 6 else (0.5 if t == 7 else 0.0)
        fix = f * (1 - Rt[..., None] * k) + plaque_t * (Rt[..., None] * k)
        w = 1 - lisse(0.0, 8.0, float(t))                # retour progressif vers s7
        base = (1 - w) * fix + w * A1t
        # ---- citron : monte et sort par le haut (départ doux, accélération, rotation)
        u = t / 6.0
        d = 125.0 * u * u
        v = 125.0 * (u * u - ((t - 1) / 6.0) ** 2) if t >= 1 else 0.0
        if t <= 6:
            c = transforme_calque(C_cit, dx=6.0 * u * u, dy=-d, rot=-4.5 * u * u, centre=(390.0, 45.0))
            c = flou_bouge(c, 0.0, 0.5 * v)
            base = pose(base, recale(c, Wt, cv2.INTER_LINEAR))
        # ---- filet : aminci à 1, coupé à 2 ; dernières gouttes 2 à 5 ; éclaboussure qui retombe
        if t == 1:
            c = transforme_calque(C_fil, dy=-2.0, sx=0.6, cx_s=306.0) * 0.9
            base = pose(base, recale(c, Wt, cv2.INTER_LINEAR))
        gouttes = {2: [(300, 158), (306, 118), (296, 100)],
                   3: [(306, 162), (296, 132), (303, 104)],
                   4: [(306, 204), (296, 170), (303, 138)],
                   5: [(296, 210), (303, 180)]}
        if t in gouttes:
            for (x, y) in gouttes[t]:
                # texture prise sur le filet à la même hauteur (si possible), déplacée en (x, y)
                ys = int(np.clip(y, 104, 206))
                xs = cx_filet[ys]
                g = goutte_jus(C_fil, xs, float(ys))
                g = transforme_calque(g, dx=x - xs, dy=y - ys)
                g = flou_bouge(g, 0.0, 8.0)
                g *= (1 - lisse(212.0, 222.0, YY))[..., None]    # elle entre dans la canette
                base = pose(base, recale(g, Wt, cv2.INTER_LINEAR))
        if 1 <= t <= 3:
            op = {1: 0.8, 2: 0.45, 3: 0.15}[t]
            c = transforme_calque(C_ecl, dy=1.5 * t * t) * op
            base = pose(base, recale(c, Wt, cv2.INTER_LINEAR))
        if t == 0:
            base = A1.copy()                             # image 0 = fin exacte de l'acte 1
        out[t] = np.clip(base, 0, 255)
        if debug:
            print('début', t, 'écart à s7 %.2f' % np.abs(out[t] - f).mean(), flush=True)
    return out
