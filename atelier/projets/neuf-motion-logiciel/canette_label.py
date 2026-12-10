#!/usr/bin/env python3
"""
canette_label.py : recolle le lettrage net de la canette (pris dans les images clés)
sur un clip généré par un modèle vidéo IA (LTX-Video) qui le déforme.

Principe, image par image :
  1. Suivi de la canette : homographie image clé -> image du clip, estimée par ECC
     (findTransformECCWithMask) sur la zone canette (lettrage + gouttes + rebord),
     en excluant la main (peau) dans la clé et dans le clip. Propagation image à
     image puis recalage direct sur la clé (pas de dérive).
  2. Lissage temporel des 4 coins de la zone (filtre gaussien hors-ligne) :
     aucune vibration du lettrage.
  3. Entre deux ancres A et B : la géométrie glisse de la piste A vers la piste B,
     la texture de B est pré-alignée sur A (homographie clé B -> clé A), puis un
     fondu court au milieu de l'intervalle : pas de dédoublement, pas de saut.
  4. Correspondance couleur / luminosité locale (carte de gain basse fréquence).
  5. Masque d'occlusion : peau (doigts) + ongles + bagues du clip, jamais recouverts.
     Seule la zone du lettrage est remplacée, bords adoucis.

Exemples :
  python3 canette_label.py video_ia/ltx_test_out/ltx_k08_k10.mp4 \
      --ancre 0=cles/k08.png --ancre 40=cles/k10.png \
      -o video_ia/label_test/ltx_k08_k10_corrige.mp4 --debug

  # ancres lues dans une spec LTX (jobs[].conditions) :
  python3 canette_label.py video_ia/rendus/acte1_s11.mp4 \
      --spec video_ia/spec_acte1.json --job acte1 -o video_ia/rendus/acte1_s11_label.mp4

  # ancres en JSON : [{"frame": 0, "image": "cles/m3.png"}, ...]
  python3 canette_label.py clip.mp4 --ancres ancres.json -o sortie.mp4

  # vérifier les zones de lettrage des clés :
  python3 canette_label.py --zones-planche video_ia/label_test/zones.png

Les chemins d'images relatifs sont résolus depuis le dossier courant, puis depuis
le dossier de ce script. Les zones de lettrage par clé sont dans ZONES ci-dessous
(surcharge possible avec --zones fichier.json, même format).
"""
import argparse
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))

# Zone du lettrage dans chaque clé, en pixels d'une clé 864x1152 :
# haut-gauche, haut-droit, bas-droit, bas-gauche (sous le rebord -> sous « SABORES »).
TAILLE_CLE = (864, 1152)
ZONES = {
    "m3":   [[146, 322], [442, 322], [442, 775], [144, 775]],
    "k02":  [[146, 322], [442, 322], [442, 775], [144, 775]],
    "k03":  [[146, 322], [442, 322], [442, 775], [144, 775]],
    "k04":  [[146, 322], [442, 322], [442, 775], [144, 775]],
    "k05":  [[146, 322], [442, 322], [442, 775], [144, 775]],
    "k05b": [[220, 428], [442, 424], [443, 762], [218, 762]],
    # k05c, k05d, k10b, k10c : zone de la clé voisine (k05b / k10) transportée par
    # homographie ECC sur la canette (scores 0,88 à 0,99), contrôlée à l'œil
    # (video_ia/montage_test/zones_ajoutees.png).
    "k05c": [[207, 436], [421, 439], [420, 761], [200, 757]],
    "k05d": [[194, 440], [400, 454], [397, 759], [181, 752]],
    "k06":  [[176, 470], [366, 478], [372, 762], [160, 762]],
    "k08":  [[176, 470], [366, 478], [372, 762], [160, 762]],
    "k09":  [[176, 470], [366, 478], [372, 762], [160, 762]],
    "k10":  [[176, 470], [366, 478], [372, 762], [160, 762]],
    "k10b": [[176, 477], [365, 485], [372, 766], [160, 765]],
    "k10c": [[176, 484], [365, 493], [371, 770], [160, 769]],
    "k11":  [[174, 490], [366, 500], [370, 772], [156, 772]],
    "k14":  [[146, 466], [326, 470], [330, 742], [122, 742]],
    "k15":  [[174, 490], [366, 500], [370, 772], [156, 772]],
}


# ----------------------------------------------------------------------------- outils
def trouve_fichier(p):
    for c in (p, os.path.join(ICI, p)):
        if os.path.exists(c):
            return c
    sys.exit(f"Fichier introuvable : {p}")


def lit_video(chemin):
    cap = cv2.VideoCapture(chemin)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    images = []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        images.append(im)
    cap.release()
    if not images:
        sys.exit(f"Vidéo illisible : {chemin}")
    return images, fps


def ecrit_video(chemin, images, fps, crf=12):
    h, w = images[0].shape[:2]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{w}x{h}", "-r", f"{fps:.6g}", "-i", "-",
           "-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", chemin]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for im in images:
        p.stdin.write(np.ascontiguousarray(im).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg a échoué")


def gris(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)


def transforme_points(H, pts):
    p = cv2.perspectiveTransform(np.asarray(pts, np.float32).reshape(-1, 1, 2), H)
    return p.reshape(-1, 2)


def masque_quad(quad, shape):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillConvexPoly(m, np.round(np.asarray(quad)).astype(np.int32), 255)
    return m


def etire_quad(quad, haut, bas, cote=0.0):
    """Agrandit la zone vers le haut / le bas / les côtés (fractions de sa hauteur / largeur)."""
    q = np.asarray(quad, np.float32)
    hg, hd, bd, bg = q
    vg, vd = bg - hg, bd - hd
    hg2, hd2 = hg - haut * vg, hd - haut * vd
    bg2, bd2 = bg + bas * vg, bd + bas * vd
    out = np.array([hg2, hd2, bd2, bg2], np.float32)
    if cote:
        c = out.mean(0)
        out[:, 0] = c[0] + (out[:, 0] - c[0]) * (1 + cote)
    return out


def ellipse(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


# ---------------------------------------------------------------- peau, ongles, bagues
def carte_peau(im, zone_masque, largeur_canette):
    """Peau (doigts) : en Lab, b-a faible (brun) alors que canette / blazer / ongles
    sont très jaunes (b-a élevé). On ne garde que les morceaux qui touchent le bord
    de la zone (les doigts viennent de l'extérieur de la canette) : la pastille
    rouge Coca-Cola, isolée au milieu de l'étiquette, n'est jamais prise pour un doigt."""
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2Lab).astype(np.int16)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ba = b - a
    peau = ((ba < 20) & (a > 147) & (L > 25)).astype(np.uint8)
    peau = cv2.morphologyEx(peau, cv2.MORPH_OPEN, ellipse(largeur_canette * 0.02))
    # composantes qui touchent l'extérieur de la zone
    exterieur = cv2.dilate(255 - zone_masque, ellipse(2)) > 0
    n, lab_cc = cv2.connectedComponents(peau)
    garde = np.zeros(n, bool)
    if n > 1:
        touche = np.unique(lab_cc[(peau > 0) & exterieur])
        garde[touche] = True
    garde[0] = False
    return garde[lab_cc].astype(np.uint8) * 255, L, ba


def carte_occultation(im, zone_masque, largeur_canette, ref_ba=None):
    """Tout ce qui passe devant la canette dans l'image : doigts + ongles + bagues."""
    peau, L, ba = carte_peau(im, zone_masque, largeur_canette)
    if peau.max() == 0:
        return peau
    dans = zone_masque > 0
    # ongles jaunes : plus clairs et plus « purs » que la canette, collés à un doigt
    ref = dans & (cv2.dilate(peau, ellipse(largeur_canette * 0.03)) == 0)
    if ref.sum() < 50:
        ref = dans
    # les ongles jaunes ont presque la couleur des reflets de la canette : on prend
    # large (tout ce qui est clair et très jaune au bout des doigts), quitte à laisser
    # un peu de canette du clip autour, plutôt que de rogner un ongle.
    medL = np.percentile(L[ref], 50) if ref.any() else 160
    med_ba = np.median(ba[ref]) if ref.any() else 50
    pres_doigt = cv2.dilate(peau, ellipse(largeur_canette * 0.11)) > 0
    ongle = ((L > medL + 5) & (ba > med_ba + 12)) | (L > max(medL + 45, 235))
    ongle = (ongle & pres_doigt).astype(np.uint8)
    ongle = cv2.morphologyEx(ongle, cv2.MORPH_OPEN, ellipse(largeur_canette * 0.015))
    # garder les morceaux d'ongle qui touchent un doigt
    n, cc = cv2.connectedComponents(ongle)
    if n > 1:
        voisin = cv2.dilate(peau, ellipse(3)) > 0
        ok = np.zeros(n, bool)
        ok[np.unique(cc[(ongle > 0) & voisin])] = True
        ok[0] = False
        ongle = ok[cc].astype(np.uint8) * 255
    # bagues (or brillant / reflets clairs peu saturés) au contact des doigts
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    bague = ((hsv[..., 1] < 150) & (hsv[..., 2] > 150)).astype(np.uint8)
    bague &= (cv2.dilate(peau, ellipse(largeur_canette * 0.05)) > 0).astype(np.uint8)
    occ = np.maximum(np.maximum(peau, ongle), bague * 255)
    # fermer les petits trous entre doigt et ongle, marge de sécurité
    occ = cv2.morphologyEx(occ, cv2.MORPH_CLOSE, ellipse(largeur_canette * 0.015))
    # boucher les petits trous (reflet au centre d'un ongle, etc.)
    inv = (occ == 0).astype(np.uint8)
    n, cc, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    petit = (largeur_canette * 0.07) ** 2
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < petit and x > 0 and y > 0 and x + w < occ.shape[1] and y + h < occ.shape[0]:
            occ[cc == i] = 255
    occ = cv2.dilate(occ, ellipse(largeur_canette * 0.015))
    return occ


def carte_texte(g, largeur_canette):
    """Lettrage et pastille : traits nettement plus sombres que leur voisinage.
    Exclus du recalage clé <-> clip (le clip les déforme) : on se cale sur la
    silhouette, le rebord, l'ombrage et les gouttes."""
    k = int(largeur_canette * 0.18) | 1
    k = max(k, 5)
    fond = cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    fond = cv2.GaussianBlur(fond, (0, 0), k / 4)
    t = (g < 0.62 * fond).astype(np.uint8) * 255
    return cv2.dilate(t, ellipse(max(largeur_canette * 0.012, 1)))


# ------------------------------------------------------------------------- recalage
CRIT = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)


def _boite(masque, marge, shape):
    ys, xs = np.where(masque > 0)
    if len(xs) == 0:
        return 0, 0, shape[1], shape[0]
    return (max(int(xs.min()) - marge, 0), max(int(ys.min()) - marge, 0),
            min(int(xs.max()) + marge + 1, shape[1]), min(int(ys.max()) + marge + 1, shape[0]))


def ecc(gabarit, entree, m_gabarit, m_entree, H0, flou=5):
    """Homographie H (coords gabarit -> coords entrée). Renvoie (H, score) ou (H0, -1).
    Calcul sur des recadrages autour de la canette (beaucoup plus rapide)."""
    H0 = np.asarray(H0, np.float64)
    marge = 24
    x0, y0, x1, y1 = _boite(m_gabarit, marge, gabarit.shape)
    coins = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], np.float32)
    w = transforme_points(H0, coins)
    shape = entree.shape
    u0 = int(max(np.floor(w[:, 0].min()) - 2 * marge, 0)); v0 = int(max(np.floor(w[:, 1].min()) - 2 * marge, 0))
    u1 = int(min(np.ceil(w[:, 0].max()) + 2 * marge, shape[1])); v1 = int(min(np.ceil(w[:, 1].max()) + 2 * marge, shape[0]))
    if u1 - u0 < 16 or v1 - v0 < 16:
        return H0, -1.0
    Tg = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float64)
    Te = np.array([[1, 0, u0], [0, 1, v0], [0, 0, 1]], np.float64)
    Hc0 = np.linalg.inv(Te) @ H0 @ Tg
    Hc0 /= Hc0[2, 2]
    g = np.ascontiguousarray(gabarit[y0:y1, x0:x1])
    mg = np.ascontiguousarray(m_gabarit[y0:y1, x0:x1])
    e = np.ascontiguousarray(entree[v0:v1, u0:u1])
    me = np.ascontiguousarray(m_entree[v0:v1, u0:u1])
    try:
        s, Hc = cv2.findTransformECCWithMask(g, e, mg, me, Hc0.astype(np.float32),
                                             cv2.MOTION_HOMOGRAPHY, CRIT, flou)
    except cv2.error:
        return H0, -1.0
    H = Te @ Hc.astype(np.float64) @ np.linalg.inv(Tg)
    return H / H[2, 2], float(s)


def deplacement_raisonnable(H, H_ref, quad, max_px):
    a = transforme_points(H, quad)
    b = transforme_points(H_ref, quad)
    return np.abs(a - b).max() < max_px


class Cle:
    def __init__(self, chemin, nom, quad_cle, taille_clip):
        w, h = taille_clip
        im = cv2.imread(trouve_fichier(chemin))
        if im is None:
            sys.exit(f"Image clé illisible : {chemin}")
        sx, sy = w / im.shape[1], h / im.shape[0]
        self.nom = nom
        self.im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        self.g = gris(self.im)
        q = np.asarray(quad_cle, np.float32).copy()
        q[:, 0] *= sx * im.shape[1] / TAILLE_CLE[0]
        q[:, 1] *= sy * im.shape[0] / TAILLE_CLE[1]
        self.quad = q
        self.largeur = float(np.linalg.norm(q[1] - q[0]))
        self.zone = masque_quad(q, self.im.shape)
        # zone de suivi : lettrage + rebord du haut + haut du corps (gouttes)
        self.quad_suivi = etire_quad(q, 0.10, 0.30, 0.02)
        zs = masque_quad(self.quad_suivi, self.im.shape)
        self.occ = carte_occultation(self.im, zs, self.largeur)
        self.m_suivi = cv2.bitwise_and(zs, 255 - self.occ)
        # pour le recalage clé <-> clip : zone élargie (silhouette) sans le lettrage
        zl = masque_quad(etire_quad(q, 0.10, 0.30, 0.12), self.im.shape)
        self.m_cle = cv2.bitwise_and(cv2.bitwise_and(zl, 255 - self.occ), 255 - carte_texte(self.g, self.largeur))
        # source valide pour le collage : zone sans la main de la clé
        self.source = cv2.bitwise_and(self.zone, 255 - self.occ)


def piste(cle, images, debut, ancre, fin, log):
    """Homographies clé -> image pour les images [debut, fin], en partant de l'ancre."""
    n_im = len(images)
    gs = [None] * n_im
    H = {}
    larg = cle.largeur
    shape = images[0].shape

    def g(i):
        if gs[i] is None:
            gs[i] = gris(images[i])
        return gs[i]

    def m_entree(i):
        zs = masque_quad(etire_quad(transforme_points(H_guess[i], cle.quad), 0.25, 0.45, 0.15), shape)
        occ = carte_occultation(images[i], masque_quad(transforme_points(H_guess[i], cle.quad_suivi), shape), larg)
        return cv2.bitwise_and(cv2.bitwise_and(zs, 255 - occ), 255 - carte_texte(g(i), larg))

    H_guess = {}
    # ancre : recalage direct (l'image du clip est censée être une copie de la clé)
    H_guess[ancre] = np.eye(3)
    H0, s = ecc(cle.g, g(ancre), cle.m_cle, m_entree(ancre), np.eye(3))
    if s < 0.5 or not deplacement_raisonnable(H0, np.eye(3), cle.quad, larg * 0.5):
        H0 = np.eye(3)
    H[ancre] = H0
    log(f"  {cle.nom} @ {ancre} : score ancre {s:.3f}")
    for sens, stop in ((1, fin), (-1, debut)):
        i = ancre
        while i != stop:
            j = i + sens
            # 1) mouvement image -> image sur la zone canette
            zi = masque_quad(etire_quad(transforme_points(H[i], cle.quad), 0.10, 0.30, 0.02), shape)
            occ_i = carte_occultation(images[i], zi, larg)
            mi = cv2.bitwise_and(zi, 255 - occ_i)
            F, sf = ecc(g(i), g(j), mi, np.full(shape[:2], 255, np.uint8), np.eye(3))
            if sf < 0.6 or not deplacement_raisonnable(F @ H[i], H[i], cle.quad, larg * 0.25):
                F = np.eye(3)
            H_guess[j] = F @ H[i]
            # 2) recalage direct sur la clé (corrige la dérive)
            Hj, sj = ecc(cle.g, g(j), cle.m_cle, m_entree(j), H_guess[j])
            if sj < 0.45 or not deplacement_raisonnable(Hj, H_guess[j], cle.quad, larg * 0.08):
                Hj = H_guess[j]
            H[j] = Hj
            i = j
    return H


def lisse_coins(coins, sigma):
    """coins : (N, 4, 2). Filtre gaussien temporel ; bords en miroir impair (garde la vitesse aux extrémités)."""
    if sigma <= 0 or len(coins) < 3:
        return coins
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.pad(coins, ((r, r), (0, 0), (0, 0)), mode="reflect", reflect_type="odd")
    out = np.zeros_like(coins)
    for t in range(len(coins)):
        out[t] = np.tensordot(k, pad[t:t + 2 * r + 1], axes=(0, 0))
    return out


def H_depuis_coins(quad, coins):
    return cv2.getPerspectiveTransform(np.asarray(quad, np.float32), np.asarray(coins, np.float32))


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------------- composition
def flou_masque(img, poids, sigma):
    """Moyenne locale pondérée (ignore les pixels de poids nul)."""
    num = cv2.GaussianBlur(img * poids[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(poids, (0, 0), sigma)[..., None]
    return num / np.maximum(den, 1e-4), den[..., 0]


def compose(image, patch, alpha_zone, occ, larg, nettete):
    """Recolle patch (déjà aligné) dans image, avec gain couleur local et sans la main."""
    f = image.astype(np.float32)
    p = patch.astype(np.float32)
    if nettete > 0:
        p = cv2.GaussianBlur(p, (0, 0), nettete)
    valide = ((alpha_zone > 0.5) & (occ < 128)).astype(np.float32)
    sig = max(larg * 0.22, 4)
    mf, den = flou_masque(f, valide, sig)
    mp, _ = flou_masque(p, valide, sig)
    gain = np.clip(mf / np.maximum(mp, 1.0), 0.55, 1.8)
    p = np.clip(p * gain, 0, 255)
    # alpha : zone adoucie, sans la main (adoucie aussi)
    occ_s = cv2.GaussianBlur(occ.astype(np.float32) / 255.0, (0, 0), max(larg * 0.012, 1))
    a = alpha_zone * (1 - np.clip(occ_s * 1.6, 0, 1))
    a = a[..., None]
    return np.clip(p * a + f * (1 - a), 0, 255).astype(np.uint8), a[..., 0]


def corrige(images, ancres, zones, sigma, fondu, nettete, log, seuil=0.55):
    n = len(images)
    h, w = images[0].shape[:2]
    cles = []
    for idx, chemin in ancres:
        nom = os.path.splitext(os.path.basename(chemin))[0]
        if nom not in zones:
            sys.exit(f"Pas de zone de lettrage pour la clé « {nom} » : ajoute-la dans ZONES ou --zones.")
        cles.append((idx, Cle(chemin, nom, zones[nom], (w, h))))
    cles.sort(key=lambda x: x[0])
    idxs = [c[0] for c in cles]

    # pistes : chaque clé couvre [ancre précédente, ancre suivante]
    pistes = []
    for k, (idx, cle) in enumerate(cles):
        deb = idxs[k - 1] if k > 0 else 0
        fin = idxs[k + 1] if k + 1 < len(cles) else n - 1
        log(f"suivi {cle.nom} : images {deb}..{fin}")
        pistes.append(piste(cle, images, deb, idx, fin, log))

    # homographie clé B -> clé A pour chaque intervalle (aligne les deux textures)
    G = {}
    for k in range(len(cles) - 1):
        A, B = cles[k][1], cles[k + 1][1]
        # init : correspondance des quads de zone
        G0 = cv2.getPerspectiveTransform(A.quad, B.quad)  # A -> B
        Gab, s = ecc(A.g, B.g, A.m_suivi, B.m_suivi, G0)
        if s < 0.5 or not deplacement_raisonnable(Gab, G0, A.quad, A.largeur * 0.2):
            Gab = G0
        G[k] = Gab
        log(f"alignement {A.nom} -> {B.nom} : score {s:.3f}")

    # géométrie combinée par image, exprimée dans le repère de la clé « A » de l'intervalle
    plan = []  # (k_A, poids géométrie, poids texture)
    for t in range(n):
        if t <= idxs[0]:
            plan.append((0, 0.0, 0.0))
            continue
        if t >= idxs[-1]:
            plan.append((len(cles) - 1, 0.0, 0.0))
            continue
        k = max(i for i in range(len(idxs)) if idxs[i] <= t)
        a, b = idxs[k], idxs[k + 1]
        x = (t - a) / (b - a)
        wg = smoothstep(x)
        mil, demi = (a + b) / 2, max(fondu, 1) / 2
        wt = smoothstep((t - (mil - demi)) / (2 * demi))
        plan.append((k, wg, wt))

    # coins de la zone de chaque clé « A » en coordonnées image, puis lissage sur
    # une représentation commune : les coins de la zone propre à chaque piste.
    # Pour lisser sans saut aux ancres, on lisse séparément chaque piste puis on mélange.
    coins_pistes = []
    for k, (idx, cle) in enumerate(cles):
        ts = sorted(pistes[k].keys())
        c = np.array([transforme_points(pistes[k][t], cle.quad) for t in ts])
        c = lisse_coins(c, sigma)
        coins_pistes.append(dict(zip(ts, c)))

    sortie, debug, scores, prep = [], [], [], []
    for t in range(n):
        k, wg, wt = plan[t]
        A = cles[k][1]
        cA = coins_pistes[k][t]
        if wg > 0 or wt > 0:
            B = cles[k + 1][1]
            Gab = G[k]
            # piste B exprimée dans le repère de A : coins de A.quad passés par H_B(t)·G_ab
            HB = H_depuis_coins(B.quad, coins_pistes[k + 1][t])
            cB = transforme_points(HB @ Gab, A.quad)
            coins = (1 - wg) * cA + wg * cB
            HA = H_depuis_coins(A.quad, coins)
            HBt = HA @ np.linalg.inv(Gab)
        else:
            HA = H_depuis_coins(A.quad, cA)
            B, HBt = None, None

        pa = cv2.warpPerspective(A.im, HA, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        sa = cv2.warpPerspective(A.source, HA, (w, h), flags=cv2.INTER_LINEAR)
        za = cv2.warpPerspective(A.zone, HA, (w, h), flags=cv2.INTER_LINEAR)
        if B is not None and wt > 0:
            pb = cv2.warpPerspective(B.im, HBt, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            sb = cv2.warpPerspective(B.source, HBt, (w, h), flags=cv2.INTER_LINEAR)
            patch = (pa.astype(np.float32) * (1 - wt) + pb.astype(np.float32) * wt)
            # pixels valides : là où la clé utilisée est valide (si une seule l'est, on la prend)
            sa_f, sb_f = sa.astype(np.float32) / 255, sb.astype(np.float32) / 255
            wa, wb = (1 - wt) * sa_f, wt * sb_f
            tot = wa + wb
            patch = np.where(tot[..., None] > 1e-3,
                             (pa * wa[..., None] + pb * wb[..., None]) / np.maximum(tot, 1e-3)[..., None],
                             patch)
            src = np.maximum(sa_f, sb_f) * ((1 - wt) * (sa_f > 0.5) + wt * (sb_f > 0.5) > 0.3)
            src = np.maximum(src, (1 - wt) * sa_f + wt * sb_f)
        else:
            patch = pa.astype(np.float32)
            src = sa.astype(np.float32) / 255
        larg = A.largeur * np.sqrt(abs(np.linalg.det(HA[:2, :2])) + 1e-9)
        # zone adoucie (érodée puis floutée) * source valide
        zone = cv2.erode(za, ellipse(max(larg * 0.015, 1)))
        zone_f = cv2.GaussianBlur(zone.astype(np.float32) / 255, (0, 0), max(larg * 0.02, 1))
        src_f = cv2.GaussianBlur(np.clip(src, 0, 1).astype(np.float32), (0, 0), max(larg * 0.012, 1))
        alpha = zone_f * src_f
        occ = carte_occultation(images[t], cv2.dilate(za, ellipse(larg * 0.05)), larg)
        # contrôle qualité : le lettrage collé ressemble-t-il (en basse fréquence) au clip ?
        g_p = gris(np.clip(patch, 0, 255).astype(np.uint8))
        g_c = gris(images[t])
        txt = cv2.bitwise_or(carte_texte(g_p, larg), carte_texte(g_c, larg))
        m = ((zone > 0) & (occ == 0) & (txt == 0)).astype(np.uint8) * 255
        g_p = cv2.GaussianBlur(g_p, (0, 0), 2)
        g_c = cv2.GaussianBlur(g_c, (0, 0), 2)
        try:
            score = float(cv2.computeECC(g_p, g_c, m)) if m.sum() > 255 * 200 else 0.0
        except cv2.error:
            score = 0.0
        scores.append(score)
        prep.append((np.clip(patch, 0, 255).astype(np.uint8), alpha, occ, larg))

    # confiance : si le suivi décroche (score bas), on efface progressivement le collage
    sc = np.array(scores)
    conf = np.clip((sc - seuil) / 0.15, 0, 1)
    if len(conf) >= 3:
        conf = lisse_coins(conf.reshape(-1, 1, 1), 1.5).reshape(-1)
        conf = np.minimum(conf, np.clip((sc - seuil) / 0.15, 0, 1) + 0.25)
    faibles = [t for t in range(n) if sc[t] < seuil + 0.1]
    log("score de recalage par image : min %.3f (image %d), moyenne %.3f" % (sc.min(), int(sc.argmin()), sc.mean()))
    if faibles:
        log("ATTENTION, recalage douteux (collage atténué) aux images : " + ", ".join(map(str, faibles)))
    for t in range(n):
        patch, alpha, occ, larg = prep[t]
        out, a = compose(images[t], patch, alpha * conf[t], occ, larg, nettete)
        sortie.append(out)
        debug.append((alpha, occ, a, sc[t]))
    return sortie, debug, [c[0] for c in cles]


# ------------------------------------------------------------------------------ debug
def planche(images, sortie, debug, indices, chemin, zoom_quad=None):
    h, w = images[0].shape[:2]
    lignes = []
    for t in indices:
        av, ap = images[t], sortie[t]
        a = debug[t][2]
        occ = debug[t][1]
        vis = ap.copy()
        vis[occ > 0] = (0.5 * vis[occ > 0] + 0.5 * np.array([255, 0, 255])).astype(np.uint8)
        contour = (a > 0.05).astype(np.uint8)
        cs, _ = cv2.findContours(contour, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(vis, cs, -1, (0, 255, 0), 1)
        if zoom_quad is not None:
            x0, y0, x1, y1 = zoom_quad
            crop = lambda im: cv2.resize(im[y0:y1, x0:x1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            tiles = [crop(av), crop(ap), crop(vis)]
        else:
            tiles = [av, ap, vis]
        row = np.hstack(tiles)
        txt = f"image {t}  score {debug[t][3]:.2f}"
        cv2.putText(row, txt, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3)
        cv2.putText(row, txt, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
        lignes.append(row)
    cv2.imwrite(chemin, np.vstack(lignes))


def zones_planche(zones, chemin, dossier_cles):
    tiles = []
    for nom, q in zones.items():
        p = os.path.join(dossier_cles, nom + ".png")
        if not os.path.exists(p):
            continue
        im = cv2.imread(p)
        sx, sy = im.shape[1] / TAILLE_CLE[0], im.shape[0] / TAILLE_CLE[1]
        qq = (np.asarray(q, np.float32) * [sx, sy]).astype(np.int32)
        cv2.polylines(im, [qq], True, (255, 0, 255), 3)
        cv2.putText(im, nom, (20, im.shape[0] - 40), 0, 2, (0, 0, 0), 5)
        tiles.append(cv2.resize(im, (288, 384)))
    while len(tiles) % 5:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]
    cv2.imwrite(chemin, np.vstack(rows))


# ------------------------------------------------------------------------------- main
def lit_ancres(args):
    ancres = []
    for a in args.ancre or []:
        if "=" not in a:
            sys.exit(f"--ancre attend IMAGE=CHEMIN, reçu : {a}")
        i, p = a.split("=", 1)
        ancres.append((int(i), p))
    if args.ancres:
        d = json.load(open(args.ancres))
        if isinstance(d, dict):
            d = d.get("ancres", d.get("conditions", []))
        for e in d:
            if isinstance(e, dict):
                ancres.append((int(e["frame"]), e["image"]))
            else:
                ancres.append((int(e[0]), e[1]))
    if args.spec:
        d = json.load(open(args.spec))
        jobs = d.get("jobs", [d])
        job = next((j for j in jobs if args.job in (None, j.get("name"))), None)
        if job is None:
            sys.exit(f"Job « {args.job} » introuvable dans {args.spec}")
        for c in job.get("conditions", []):
            ancres.append((int(c["frame"]), c["image"]))
    if not ancres:
        sys.exit("Aucune ancre : utilise --ancre 0=cles/k08.png (répétable), --ancres ou --spec.")
    return ancres


def main():
    ap = argparse.ArgumentParser(description="Recolle le lettrage net de la canette sur un clip IA.")
    ap.add_argument("video", nargs="?", help="clip mp4 généré")
    ap.add_argument("-o", "--sortie", help="mp4 corrigé (défaut : <clip>_label.mp4)")
    ap.add_argument("--ancre", action="append", help="IMAGE=CHEMIN_CLE, ex. 0=cles/k08.png (répétable)")
    ap.add_argument("--ancres", help="JSON : [{\"frame\":0,\"image\":\"cles/m3.png\"}, ...]")
    ap.add_argument("--spec", help="spec LTX (jobs[].conditions) pour lire les ancres")
    ap.add_argument("--job", help="nom du job dans la spec")
    ap.add_argument("--zones", help="JSON de zones {\"zones\": {nom: [[x,y]x4]}} (pixels clé 864x1152)")
    ap.add_argument("--lissage", type=float, default=2.5, help="sigma du lissage temporel (images)")
    ap.add_argument("--fondu", type=int, default=8, help="durée du fondu de texture entre deux clés (images)")
    ap.add_argument("--nettete", type=float, default=0.5, help="flou appliqué au lettrage collé pour coller au grain du clip (px)")
    ap.add_argument("--seuil", type=float, default=0.55, help="score de recalage sous lequel le collage s'efface")
    ap.add_argument("--crf", type=int, default=12)
    ap.add_argument("--debug", action="store_true", help="écrit une planche avant/après")
    ap.add_argument("--debug-dir", help="dossier des planches (défaut : à côté de la sortie)")
    ap.add_argument("--debug-images", help="indices d'images pour la planche, ex. 0,10,20,30,40")
    ap.add_argument("--zones-planche", help="écrit une planche des zones de lettrage des clés et quitte")
    args = ap.parse_args()

    zones = dict(ZONES)
    if args.zones:
        d = json.load(open(args.zones))
        zones.update(d.get("zones", d))

    if args.zones_planche:
        zones_planche(zones, args.zones_planche, os.path.join(ICI, "cles"))
        print("planche des zones :", args.zones_planche)
        return
    if not args.video:
        ap.error("clip manquant")

    ancres = lit_ancres(args)
    images, fps = lit_video(args.video)
    n = len(images)
    for i, _ in ancres:
        if not 0 <= i < n:
            sys.exit(f"Ancre {i} hors du clip ({n} images)")
    sortie_path = args.sortie or os.path.splitext(args.video)[0] + "_label.mp4"
    print(f"{args.video} : {n} images {images[0].shape[1]}x{images[0].shape[0]} à {fps:g} i/s")
    sortie, debug, idxs = corrige(images, ancres, zones, args.lissage, args.fondu, args.nettete, print, args.seuil)
    ecrit_video(sortie_path, sortie, fps, args.crf)
    print("écrit :", sortie_path)

    if args.debug:
        dd = args.debug_dir or os.path.dirname(os.path.abspath(sortie_path))
        os.makedirs(dd, exist_ok=True)
        base = os.path.splitext(os.path.basename(sortie_path))[0]
        if args.debug_images:
            ind = [int(x) for x in args.debug_images.split(",")]
        else:
            ind = sorted(set([0, n - 1] + idxs + [int(round(x)) for x in np.linspace(0, n - 1, 7)]))
        ind = [i for i in ind if 0 <= i < n]
        # cadrage sur la canette (zone de la première clé, agrandie)
        h, w = images[0].shape[:2]
        alpha_tot = np.zeros((h, w), np.float32)
        for i in ind:
            alpha_tot = np.maximum(alpha_tot, debug[i][0])
        ys, xs = np.where(alpha_tot > 0.05)
        if len(xs):
            mx, my = int(0.15 * (xs.max() - xs.min())), int(0.12 * (ys.max() - ys.min()))
            zq = (max(xs.min() - mx, 0), max(ys.min() - my, 0), min(xs.max() + mx, w), min(ys.max() + my, h))
        else:
            zq = None
        for j in range(0, len(ind), 4):
            p = os.path.join(dd, f"{base}_planche_{j // 4 + 1}.png")
            planche(images, sortie, debug, ind[j:j + 4], p, zq)
            print("planche :", p)


if __name__ == "__main__":
    main()
