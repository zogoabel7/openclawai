#!/usr/bin/env python3
"""
macro_3b.py : plan 3b (macro de la canette jaune) fabriqué EN CODE à partir de cles/k13.png.

Pourquoi : LTX déforme le lettrage du macro après ≈ 1 s (analyse/qc_acte3/rapport.md, 3b).
Ici, chaque pixel du lettrage vient de k13 : il reste exact sur toutes les images.

Entrée  : cles/k13.png (864×1152)
Sortie  : video_ia/rendus/acte3b_code.mp4 (672×896, 41 images, 24 i/s, libx264 crf 12, yuv444p)

Ce qui est fait (tout en coordonnées de la SOURCE, puis une seule réduction par image) :
  1. Étalonnage : teinte et chroma du jaune ajustées sur la canette des plans acte3c_s23 (image 0)
     et acte2v2_s7 (image 120), mesurées sur la face éclairée de la canette (voir ETALONNAGE).
  2. Caméra : poussée 100 → 106 % (vitesse en cloche : départ déjà lancé, accélération puis
     décélération douces), dérive latérale de 6 px source (≈ 5 px de sortie) et légère montée.
     On rogne puis on réduit (rognage ≥ 790 px de large pour 672 en sortie : jamais d'agrandissement),
     rééchantillonnage sous-pixel continu (pas d'arrondi au pixel : pas de vibration).
  3. Reflet : trait spéculaire fin (mode « screen », lobe large très faible) qui balaie la canette
     en 1,5 s, position x = centre + R·sin θ (géométrie du cylindre) ; il agit surtout sur le relief
     (gouttes, arêtes), peu sur le fond plat, pour ne pas voiler le noir des lettres.
  4. Gouttes : 3 vraies gouttes de k13 (A, B, C ; relief copié, pas dessiné) glissent vers le bas
     sous le lettrage : départ lent, accélération, deux hésitations chacune (à-coups), étirement,
     flou de bougé ; point brillant qui suit la lumière (±3 px) ; chemin essuyé étroit, rendu à la
     luminance locale (gain), micro-gouttes absorbées en ≈ 2 images ; filet d'eau qui sèche en
     10 images ; A absorbe D (coalescence en 6 images : D remonte et rétrécit sous A, A s'étale).
  5. Respiration de mise au point 0 → 0,3 px → 0 (images 24 à 40, après le reflet sur le lettrage).
     PAS de grain : il sera posé uniformément sur tout le montage final (GRAIN = 0).

Lancer (depuis ce dossier) :
  python3 macro_3b.py            # rendu final
  python3 macro_3b.py --debug    # + images PNG et journal dans video_ia/macro_test/out/
Vérification : python3 video_ia/macro_test/verif_3b.py
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'cles', 'k13.png')
SORTIE = os.path.join(ICI, 'video_ia', 'rendus', 'acte3b_code.mp4')
TEST = os.path.join(ICI, 'video_ia', 'macro_test', 'out')

N = 41          # images
FPS = 24
WO, HO = 672, 896
SS = 2          # suréchantillonnage de la réduction (anti-crénelage)

# Étalonnage mesuré (Lab, pixels jaunes de la canette, moitié la plus éclairée) :
#   acte3c_s23 #0 : L 183, teinte 79,7°, chroma 73,2 ; acte2v2_s7 #120 : L 187, 80,4°, 74,6
#   k13           : L 193, teinte 82,7°, chroma 76,9  → k13 est un peu plus citron et plus clair.
ETALONNAGE = dict(rot_teinte_deg=-2.65, chroma=0.962, gain_L=0.958)

# ---------------------------------------------------------------- caméra
ROGNE0 = 0.97                  # « 100 % » = 97 % de la source (marge pour la dérive)
ZOOM_FIN = 1.06
C0 = np.array([432.0, 576.0])  # centre du rognage au départ (source)
DERIVE = np.array([6.0, -12.0])  # dérive totale du centre (source) : latérale + légère montée


def lisse(a, b, x):
    """smoothstep (C1) de a à b."""
    t = np.clip((np.asarray(x, dtype=np.float64) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def progression_poussee():
    """Vitesse en cloche, jamais nulle au départ (le plan est déjà « en vie » à la coupe)."""
    u = (np.arange(N) - 0.5) / (N - 1)
    v = 0.30 + 0.70 * np.sin(np.pi * np.clip(u, 0, 1)) ** 2
    v[0] = 0.0
    p = np.cumsum(v)
    return p / p[-1]


PROG = progression_poussee()
# la dérive suit une courbe décalée (pas les mêmes arrêts que la poussée)
PROG_DERIVE = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, N) ** 0.85)


def camera(t):
    s = 1.0 + (ZOOM_FIN - 1.0) * PROG[t]
    c = C0 + DERIVE * PROG_DERIVE[t]
    w = 864 * ROGNE0 / s
    h = 1152 * ROGNE0 / s
    return s, c, w, h


# ---------------------------------------------------------------- étalonnage
def etalonner(img):
    f = img.astype(np.float32) / 255.0
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2Lab)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ph = np.radians(ETALONNAGE['rot_teinte_deg'])
    k = ETALONNAGE['chroma']
    a2 = k * (a * np.cos(ph) - b * np.sin(ph))
    b2 = k * (a * np.sin(ph) + b * np.cos(ph))
    lab = np.dstack([L * ETALONNAGE['gain_L'], a2, b2]).astype(np.float32)
    out = cv2.cvtColor(lab, cv2.COLOR_Lab2BGR)
    return np.clip(out * 255.0, 0, 255)


# ---------------------------------------------------------------- gouttes
# Vraies gouttes de k13 (coordonnées source), toutes SOUS « ZERO AZÚCAR » (bas des lettres y ≈ 590) :
#   x, y = centre ; rx, ry = demi-axes ; t0 = départ ; vmax = vitesse finale (px source / image) ;
#   rampe = images pour atteindre vmax ; fusion = nom d'une goutte absorbée plus bas.
GOUTTES = [
    dict(nom='A', x=522.0, y=676.0, rx=23.0, ry=31.0, t0=4, vmax=6.0, rampe=16, fusion='D', hesit=((9, .65), (24, .5), (33, .4))),
    dict(nom='D', x=518.0, y=776.0, rx=17.0, ry=20.0, t0=999, vmax=0.0, rampe=1),   # absorbée
    dict(nom='B', x=709.0, y=882.0, rx=21.0, ry=35.0, t0=13, vmax=6.0, rampe=14, hesit=((7, .65), (19, .55)),
         seche=1e6),   # B prolonge son filet d'origine (qui, lui, ne sèche pas dans k13)
    dict(nom='C', x=495.0, y=989.0, rx=15.0, ry=26.0, t0=20, vmax=4.5, rampe=14, hesit=((6, .65), (15, .55))),
    # E (626, 663) retirée : presque immobile, elle chargeait la lecture du plan
]
FUSION = 6.0        # images : D est aspirée dans A (coalescence), A gonfle et s'étale
SECHE = 10          # images pour que le filet d'eau sèche après le passage de la goutte
Y_MAX = 1140.0      # bas de la source


class Goutte:
    def __init__(self, src, propre, d):
        self.__dict__.update(d)
        self.absorbee = False
        R = int(np.ceil(max(self.rx, self.ry))) + 8
        self.R = R
        xi, yi = int(round(self.x)), int(round(self.y))
        self.xi, self.yi = xi, yi
        patch = src[yi - R:yi + R + 1, xi - R:xi + R + 1]
        fond = propre[yi - R:yi + R + 1, xi - R:xi + R + 1]
        self.relief = (patch - fond).astype(np.float32)          # vrai relief de la goutte
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        ell = np.hypot(xx / (self.rx + 3), yy / (self.ry + 3))
        diff = np.abs(self.relief).max(2)
        m = ((diff > 14) & (ell < 1.0)).astype(np.uint8)
        n, lab = cv2.connectedComponents(m)
        if n > 1:
            # composante qui contient le centre (ou la plus proche)
            idx = lab[R, R]
            if idx == 0:
                cnt = np.bincount(lab[ell < 0.5].ravel(), minlength=n)
                cnt[0] = 0
                idx = int(cnt.argmax())
            m = (lab == idx).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        mm = np.zeros_like(m)
        cv2.drawContours(mm, cnts, -1, 1, -1)                       # trous bouchés
        mm = cv2.dilate(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        self.alpha = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 1.2)
        # point brillant (reflet spéculaire) séparé du corps : il glissera avec la lumière
        lum = patch.mean(2)
        sp = ((lum > max(200.0, np.percentile(lum[mm > 0], 96))) & (mm > 0)).astype(np.uint8)
        sp = cv2.dilate(sp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        msp = cv2.GaussianBlur(sp.astype(np.float32), (0, 0), 0.8)[..., None]
        hors = cv2.GaussianBlur(self.relief * (1 - msp), (0, 0), 2.5)
        poids = cv2.GaussianBlur(1 - msp, (0, 0), 2.5)[..., None]
        corps_sous = hors / np.maximum(poids, 1e-3)
        self.corps = self.relief * (1 - msp) + corps_sous * msp
        self.brillant = (self.relief - corps_sous) * msp
        ell_l = (np.hypot(xx / (self.rx + 5), yy / (self.ry + 5)) < 1.0).astype(np.uint8)
        self.empreinte = cv2.GaussianBlur(cv2.dilate(mm | ell_l, cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32), (0, 0), 1.5)
        # demi-largeur réelle (pour le chemin essuyé)
        cols = np.where(mm.any(0))[0]
        self.demi_l = 0.5 * (cols.max() - cols.min() + 1) if len(cols) else self.rx
        # cinématique (intégrée image par image, avec sous-pas)
        self.pos = []
        self.vit = []
        self.echelle = []

    def preparer(self, autres):
        y, v, ech = self.y, 0.0, 1.0
        cible = autres.get(self.__dict__.get('fusion'))
        self.t_fusion = None
        bonus = 0.0
        for t in range(N):
            if t > self.t0:
                for _ in range(8):
                    tt = t - 1 + (_ + 0.5) / 8
                    u = tt - self.t0
                    b = bonus * lisse(self.t_fusion, self.t_fusion + 4, tt) if self.t_fusion is not None else 0.0
                    vv = 0.25 + (self.vmax - 0.25) * lisse(0, self.rampe, u) + b
                    # à-coups : une vraie goutte de condensation hésite (accroche) puis repart
                    for uh, amp in self.__dict__.get('hesit', ()):
                        vv *= 1 - amp * np.exp(-((u - uh) / 1.5) ** 2)
                    v = vv if u > 0 else 0.0
                    y += v / 8
                    if cible is not None and self.t_fusion is None and \
                            y + self.ry * ech >= cible.y - cible.ry * 0.6:
                        self.t_fusion = tt
                        cible.absorbee = True
                        cible.t_abs = tt
                        bonus = 0.8      # la masse augmente : la goutte repart un peu plus vite
            if self.t_fusion is not None:
                ech = 1.0 + 0.18 * lisse(self.t_fusion, self.t_fusion + FUSION, t)
            self.pos.append(y)
            self.vit.append(v if t > self.t0 else 0.0)
            self.echelle.append(ech)


def surface_propre(src):
    """Surface de la canette sans gouttes (ce que laisse une goutte qui essuie son chemin)."""
    u8 = np.clip(src, 0, 255).astype(np.uint8)
    m = cv2.medianBlur(u8, 41)
    m = cv2.medianBlur(m, 21)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3.0)


def texture_metal(shape):
    """Fin pointillé de la surface (mesuré sur k13 hors gouttes : écart type ≈ 3 niveaux à 1 px),
    fixe dans la source (il suit la caméra), pour que le chemin essuyé ne paraisse pas flou."""
    rng = np.random.default_rng(11)
    n = rng.standard_normal(shape[:2]).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.8)
    n *= 2.0 / n.std()
    return n[..., None]


def appliquer_gouttes(img, propre, propre_tex, gouttes, t):
    res = img.copy()
    H, W = res.shape[:2]
    for g in gouttes:
        if g.nom == 'D':
            continue
        if t <= g.t0:
            continue
        yt = g.pos[t]
        # ---- 1. chemin essuyé (place d'origine comprise) : surface lisse
        y_haut = g.y - g.ry * 0.7
        y_bas = yt
        lg = g.demi_l * 0.38
        R = g.R
        oy0, ox0 = g.yi - R, g.xi - R
        y0 = int(max(0, min(y_haut - g.ry - 4, oy0)))
        y1 = int(min(H, max(y_bas + 4, oy0 + 2 * R + 1)))
        x0 = int(min(g.x - g.demi_l - 10, ox0))
        x1 = int(max(g.x + g.demi_l + 10, ox0 + 2 * R + 1))
        YY, XX = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        # le bord du chemin ondule un peu (vrai chemin de goutte, pas une règle)
        ond = 1.0 + 0.10 * np.sin(YY / 23.0 + g.x) + 0.06 * np.sin(YY / 9.0 + 2 * g.x)
        sx = 1 - lisse(lg * ond - 1.5, lg * ond + 1.5, np.abs(XX - g.x))
        # le chemin avance 6 px devant le centre : les micro-gouttes absorbées s'effacent en ≈ 2 images
        sy = lisse(y_haut - 3, y_haut + 3, YY) * (1 - lisse(y_bas, y_bas + 6, YY))
        a = (sx * sy).astype(np.float32)
        # place d'origine (forme exacte de la goutte, élargie)
        emp = np.zeros_like(a)
        sl_y = slice(oy0 - y0, oy0 - y0 + 2 * R + 1)
        sl_x = slice(ox0 - x0, ox0 - x0 + 2 * R + 1)
        emp[sl_y, sl_x] = g.empreinte
        a = np.maximum(a, emp * lisse(g.t0, g.t0 + 2, t))
        zone = res[y0:y1, x0:x1]
        fond = propre_tex[y0:y1, x0:x1]
        # ---- 2. filet d'eau qui sèche : fin, bords un peu sombres, centre brillant
        vit = max(g.vit[t], 0.3)
        # temps écoulé depuis le passage de la goutte à la hauteur y
        tpass = np.interp(YY, np.array(g.pos) + 1e-3 * np.arange(N), np.arange(N, dtype=np.float32),
                          left=float(g.t0))
        age = np.clip(t - tpass, 0, None)
        frais = 1 - lisse(0, g.__dict__.get('seche', SECHE), age)
        lf = g.demi_l * 0.30 * (0.55 + 0.45 * frais)
        dxf = np.abs(XX - g.x - 1.5 * np.sin(YY / 31.0 + g.x))
        coeur = np.exp(-(dxf / max(lf.mean(), 1.0)) ** 2 * 1.0)
        bords = np.exp(-((dxf - lf) / 1.4) ** 2)
        film = fond * (1 - 0.05 * coeur[..., None] * frais[..., None] * sy[..., None])
        film = film + ((14.0 * np.exp(-(dxf / 1.6) ** 2) - 9.0 * bords) * frais * sy)[..., None]
        res[y0:y1, x0:x1] = zone * (1 - a[..., None]) + film * a[..., None]
    # goutte D absorbée : sa place d'origine est essuyée dès la fusion (son relief est reposé
    # par-dessus et aspiré vers A, voir 3.)
    for g in gouttes:
        if g.nom != 'D':
            continue
        A = [x for x in gouttes if x.__dict__.get('fusion') == 'D'][0]
        if A.t_fusion is None or t < A.t_fusion:
            continue
        R = g.R
        y0, x0 = g.yi - R, g.xi - R
        e = g.empreinte[..., None]
        z = res[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1]
        res[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1] = z * (1 - e) + propre_tex[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1] * e
    # ---- 3. les gouttes elles-mêmes (relief réel), par-dessus
    for g in sorted(gouttes, key=lambda g: g.nom != 'D'):     # D (absorbée) sous A
        if g.nom == 'D':
            A = [x for x in gouttes if x.__dict__.get('fusion') == 'D'][0]
            if A.t_fusion is not None and t >= A.t_fusion:
                # aspirée dans A en FUSION images : elle remonte vers le centre de A en rétrécissant,
                # sous A (qui gonfle et s'étale), et ne s'efface qu'à la fin
                k = float(lisse(A.t_fusion, A.t_fusion + FUSION, t))
                if k >= 1:
                    continue
                yt = g.y + (A.pos[t] - g.y) * 0.7 * k
                xt = g.x + (A.x - g.x) * k
                poser(res, propre, g, xt, yt, 1.0 - 0.45 * k, 0.0, 1 - lisse(0.5, 1.0, k), t=t)
            continue
        if t <= g.t0:
            continue
        etal = 1.0
        if g.__dict__.get('fusion') and g.t_fusion is not None:
            kf = float(lisse(g.t_fusion, g.t_fusion + FUSION, t))
            etal = 1.0 + 0.15 * np.sin(np.pi * kf)          # étalement au contact
        poser(res, propre, g, g.x, g.pos[t], g.echelle[t], g.vit[t], 1.0, etal=etal, t=t)
    return res


def poser(res, propre, g, xc, yc, ech, v, opac, etal=1.0, t=0):
    """Pose le relief réel de la goutte en (xc, yc), étiré selon la vitesse, flou de bougé."""
    H, W = res.shape[:2]
    R = g.R
    n2 = 2 * R + 1
    P = R + 24                       # marge pour l'étirement et le flou
    n = 2 * P + 1
    et = 1.0 + min(0.045 * v, 0.28)  # étirement vertical avec la vitesse
    sxs = ech / np.sqrt(et) * etal
    sys_ = ech * et
    ix, iy = int(np.floor(xc)), int(np.floor(yc))
    fx, fy = xc - ix, yc - iy
    # transformation : centre du sprite (R, R) → (P + fx, P + fy) ; étirement vers le haut (traîne)
    decal = -0.25 * (sys_ - 1.0) * g.ry
    M = np.float32([[sxs, 0, P + fx - sxs * R], [0, sys_, P + fy + decal - sys_ * R]])
    rel = cv2.warpAffine(g.corps, M, (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    # le point brillant suit la lumière qui balaie (±3 px source), à partir de sa position d'origine
    dxs = 3.0 * (np.sin(angle_reflet(t)) - np.sin(angle_reflet(g.t0)))
    Ms = M.copy()
    Ms[0, 2] += dxs * sxs
    rel = rel + cv2.warpAffine(g.brillant, Ms, (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    al = cv2.warpAffine(g.alpha, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    # flou de bougé (obturateur 180° : la moitié du déplacement par image)
    lb = 0.5 * v
    if lb > 0.6:
        k = int(np.ceil(lb)) * 2 + 1
        ker = np.zeros((k, 1), np.float32)
        c = k // 2
        for i in range(k):
            d = abs(i - c)
            ker[i, 0] = np.clip(lb / 2 + 0.5 - d, 0, 1)
        ker /= ker.sum()
        rel = cv2.filter2D(rel * al[..., None], -1, ker)
        al = cv2.filter2D(al, -1, ker)
        rel = rel / np.maximum(al[..., None], 1e-3)
    y0, x0 = iy - P, ix - P
    ya, yb = max(0, y0), min(H, y0 + n)
    xa, xb = max(0, x0), min(W, x0 + n)
    if yb <= ya or xb <= xa:
        return
    rel = rel[ya - y0:yb - y0, xa - x0:xb - x0]
    al = (al[ya - y0:yb - y0, xa - x0:xb - x0] * opac)[..., None]
    fond = propre[ya:yb, xa:xb]
    res[ya:yb, xa:xb] = res[ya:yb, xa:xb] * (1 - al) + (fond + rel) * al


# ---------------------------------------------------------------- reflet qui balaie
T_REFLET = (3.0, 39.0)      # 36 images = 1,5 s
X_AXE, R_CYL = 410.0, 720.0


def angle_reflet(t):
    u = (t - T_REFLET[0]) / (T_REFLET[1] - T_REFLET[0])
    ue = np.clip(u * 0.55 + 0.45 * (0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))), 0, 1)
    return float(np.radians(-62 + 120 * ue))


def reflet(img, t, detail_lum):
    """Trait spéculaire fin (pas un voile) : surtout sur le relief (gouttes, arêtes)."""
    if t < T_REFLET[0] - 2 or t > T_REFLET[1] + 2:
        return img
    th = angle_reflet(t)
    H, W = img.shape[:2]
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    yn = (yy - 520.0) / 576.0
    xc = X_AXE + R_CYL * np.sin(th) + 26.0 * yn ** 2 - 10.0 * yn     # légère courbure
    sig = 30.0 * np.cos(th) + 6.0
    d = xx - xc
    bande = np.exp(-0.5 * (d / sig) ** 2) + 0.06 * np.exp(-0.5 * (d / (3.2 * sig)) ** 2)
    env = lisse(T_REFLET[0] - 2, T_REFLET[0] + 6, t) * (1 - lisse(T_REFLET[1] - 6, T_REFLET[1] + 2, t))
    force = 0.10 * env * (0.55 + 0.45 * np.cos(th))
    # un peu plus faible en haut et en bas (lumière de studio en bande verticale)
    vert = 0.80 + 0.20 * np.exp(-0.5 * (yn / 0.9) ** 2)
    k = (force * bande * vert).astype(np.float32)
    k3 = k[..., None] * (0.35 + 2.6 * detail_lum[..., None])     # gouttes et arêtes s'allument, fond plat peu
    teinte = np.array([200.0, 238.0, 255.0], np.float32) / 255.0  # BGR : blanc chaud
    f = img / 255.0
    out = 1 - (1 - f) * (1 - np.clip(k3, 0, 0.45) * teinte)
    return out * 255.0


# ---------------------------------------------------------------- rendu caméra + optique
def rendre(img, t):
    s, c, w, h = camera(t)
    sc = (WO * SS) / w
    M = np.float32([[sc, 0, -(c[0] - w / 2) * sc], [0, sc, -(c[1] - h / 2) * sc]])
    big = cv2.warpAffine(img, M, (WO * SS, HO * SS), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(big, (WO, HO), interpolation=cv2.INTER_AREA)


def flou_mise_au_point(t):
    # 0,3 px, après le passage du reflet sur le lettrage (maximum vers 32)
    return FLOU_MAX * float(np.sin(np.pi * np.clip((t - 24) / 16.0, 0, 1)) ** 2)


FLOU_MAX = 0.3
GRAIN = 0.0   # pas de grain ici : le même grain sera posé sur tout le montage final


def optique(fr, t, rng):
    sg = flou_mise_au_point(t)
    if sg > 0.01:
        b = cv2.GaussianBlur(fr, (0, 0), sg)
        fr = b
    # grain (désactivé par défaut, GRAIN = 0) : luminance surtout, un peu plus dans les tons moyens
    lum = fr.mean(2, keepdims=True) / 255.0
    poids = 0.45 + 2.2 * lum * (1 - lum)
    n = rng.standard_normal((HO, WO, 1)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.55)[..., None] / 0.42
    nc = rng.standard_normal((HO, WO, 3)).astype(np.float32)
    nc = cv2.GaussianBlur(nc, (0, 0), 0.7) / 0.35
    fr = fr + GRAIN * (2.6 * n + 0.6 * nc) * poids
    return np.clip(fr, 0, 255)


ENCODAGE = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-bf', '0', '-tune', 'grain',
            '-pix_fmt', 'yuv444p', '-r', '24']


def main():
    debug = '--debug' in sys.argv
    brut = cv2.imread(SRC).astype(np.float32)
    assert brut.shape[:2] == (1152, 864), brut.shape
    src = etalonner(brut)
    propre = surface_propre(src)
    # gain local : la médiane est plus claire que la vraie surface (ombres des micro-gouttes)
    # (borné à 0,95..1 : près des grosses gouttes, leurs ombres feraient une tache sombre)
    gain = cv2.GaussianBlur(src, (0, 0), 25) / np.maximum(cv2.GaussianBlur(propre, (0, 0), 25), 1)
    propre_tex = propre * np.clip(gain, 0.95, 1.0) + texture_metal(src.shape)
    gouttes = [Goutte(src, propre, d) for d in GOUTTES]
    par_nom = {g.nom: g for g in gouttes}
    for g in gouttes:
        g.preparer(par_nom)

    if debug:
        os.makedirs(os.path.join(TEST, 'frames'), exist_ok=True)
        os.makedirs(os.path.join(TEST, 'sans_effet'), exist_ok=True)
    rng = np.random.default_rng(3)
    journal = []
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{WO}x{HO}',
         '-r', str(FPS), '-i', '-'] + ENCODAGE + [SORTIE], stdin=subprocess.PIPE)
    for t in range(N):
        im = appliquer_gouttes(src, propre, propre_tex, gouttes, t)
        # relief lumineux de l'image COURANTE (les reflets des gouttes suivent les gouttes)
        lum = im.mean(2)
        det = np.clip((lum - cv2.GaussianBlur(lum, (0, 0), 6)) / 60.0, 0, 1)
        im = reflet(im, t, det)
        fr = rendre(np.clip(im, 0, 255), t)
        fr = optique(fr, t, rng)
        u8 = np.clip(fr + 0.5, 0, 255).astype(np.uint8)
        p.stdin.write(np.ascontiguousarray(u8).tobytes())
        s, c, w, h = camera(t)
        journal.append(dict(t=t, zoom=round(float(s), 5), cx=round(float(c[0]), 3), cy=round(float(c[1]), 3),
                            rognage_l=round(float(w), 2), flou=round(flou_mise_au_point(t), 3),
                            gouttes={g.nom: dict(y=round(float(g.pos[t]), 2), v=round(float(g.vit[t]), 2))
                                     for g in gouttes if g.nom != 'D'}))
        if debug:
            cv2.imwrite(os.path.join(TEST, 'frames', f'f{t:03d}.png'), u8)
            ref = rendre(src, t)        # même caméra, sans gouttes ni reflet ni flou ni grain
            cv2.imwrite(os.path.join(TEST, 'sans_effet', f'f{t:03d}.png'), np.clip(ref + .5, 0, 255).astype(np.uint8))
    p.stdin.close()
    if p.wait():
        sys.exit('ffmpeg a échoué')
    os.makedirs(TEST, exist_ok=True)
    with open(os.path.join(os.path.dirname(TEST), 'journal_3b.json'), 'w') as fh:
        json.dump(dict(fusion_A_D=[g.t_fusion for g in gouttes if g.nom == 'A'][0], images=journal), fh, indent=1)
    print('écrit', SORTIE)


if __name__ == '__main__':
    main()
