#!/usr/bin/env python3
"""
vie_acte1.py : ajoute la vie EN CODE à l'acte 1 v2 (graine 23), dont le corps est figé.

Entrée  : video_ia/rendus/acte1v2_s23.mp4 (672×896, 97 images, 24 i/s)
Sortie  : video_ia/rendus/acte1v2_s23_vie.mp4 (libx264, crf 12, yuv444p, 24 i/s)

Ce qui est ajouté :
  1. Respiration (cycle ≈ 3,4 s, inspiration 2,0 s plus lente que l'expiration 1,4 s,
     départ à mi-expiration pour ne pas commencer immobile) : étirement vertical doux du
     buste (≈ 0,6 % de la hauteur du torse, ≈ 4 px aux épaules et aux revers), légère
     ouverture latérale de la poitrine, transfert de poids (balancement latéral lent et
     inclinaison des épaules).
  2. Tête : le menton et la mâchoire suivent la respiration avec ≈ 0,3 s de retard et
     pivotent d'environ 0,5° ; la boucle d'oreille se balance comme un pendule (retard).
  3. La canette reste FIXE (pixels d'origine, aucune interpolation : compatible avec
     canette_label.py) ; le fond derrière elle est rebouché pour que le tissu puisse
     glisser derrière ses bords sans trou. Citron et filet de jus : matte par différence
     avec la plaque des images 0 à 29 (corps figé, sans citron), recomposés sans
     déformation par-dessus le corps animé.
  4. Toute déformation revient exactement à zéro à l'image 96 (raccord k04), avec une
     vitesse nulle (fin d'expiration naturelle), sans arrêt brusque.
  5. Gouttes de condensation : 5 vraies gouttes de la canette (bas de canette, sous la
     zone du lettrage recollée ensuite par canette_label.py) glissent vers le bas avec
     une légère accélération et laissent une traînée humide qui s'efface ; à l'image 96
     la canette est revenue à l'identique (gouttes sorties par le rebord, traînées sèches).

Lancer (depuis ce dossier) :
  python3 vie_acte1.py                       # rendu final
  python3 vie_acte1.py --debug               # + masques et champ dans video_ia/vie_test/
  python3 vie_acte1.py --mesure              # mesures avant/après (flux optique)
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
    creux=14.0,          # fin d'expiration (respiration au repos) avant l'inspiration
    pic=62.0,            # sommet de l'inspiration
    fin=96.0,            # fin d'expiration = image 96 (raccord k04)
    A_v=4.0,             # montée verticale du haut du buste (px)
    A_h=1.3,             # ouverture latérale de la poitrine (px, de chaque côté)
    A_s=1.6,             # transfert de poids latéral (px au niveau des épaules)
    A_tilt=0.9,          # inclinaison des épaules (px aux bords)
    periode_sway=110.0,  # balancement lent (images)
    retard_tete=7,       # ≈ 0,3 s
    A_tete_v=2.6,        # le menton monte (px)
    A_tete_h=1.0,        # la tête suit le balancement (px)
    rot_tete=0.5,        # roulis de la tête (degrés)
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
    return np.sin(2 * np.pi * v / P['periode_sway']) * lisse(0.0, 22.0, v)


def fin_douce(t, debut=78.0):
    return 1.0 - lisse(debut, DERNIERE, t)


def courbes(t):
    k = P['retard_tete']
    return dict(
        B=souffle(t),
        S=balance(t),
        Bt=souffle(t - k) * fin_douce(t),
        St=balance(t - k) * fin_douce(t),
        Sb=balance(t - k - P['retard_boucle']) * fin_douce(t, 74.0),
    )


# ---------------------------------------------------------------- champ de déplacement
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def poids_statiques():
    w = {}
    # montée verticale : 1 au-dessus de la ligne des épaules, 0,25 en bas du cadre
    w['v'] = 0.25 + 0.75 * lisse(H, 250.0, YY)
    # ouverture de la poitrine : bosse entre les épaules et le bas de la poitrine
    w['h'] = lisse(150.0, 330.0, YY) * (1 - lisse(560.0, 860.0, YY))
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
    dx = P['A_h'] * B * (XX - cx) / cx * w['h'] + P['A_s'] * S * w['s']
    dy = -P['A_v'] * B * w['v'] + P['A_tilt'] * S * (XX - cx) / cx * w['tilt']
    # tête : suit le buste avec retard, + roulis
    rx, ry = rotation(P['rot_tete'] * c['St'], P['pivot_tete'])
    hx = P['A_tete_h'] * c['St'] + 0.5 * P['A_s'] * c['St'] + rx
    hy = -P['A_tete_v'] * c['Bt'] + ry
    wt = w['tete']
    dx = wt * hx + (1 - wt) * dx
    dy = wt * hy + (1 - wt) * dy
    # boucle d'oreille : pendule accroché au lobe, en plus du mouvement de la tête
    bx, by = rotation(P['rot_boucle'] * c['Sb'], P['pivot_boucle'])
    dx = dx + w['boucle'] * bx
    dy = dy + w['boucle'] * by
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


def ecrire(images, chemin):
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
         '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12',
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
# (x, y) d'une vraie goutte de l'image 0 dans le bas de la canette (sous « SABORES »),
# image de départ, accélération (px/image²), vitesse initiale (px/image).
Y_SORTIE = 796.0
GOUTTE_R = 5   # rebord inférieur argenté : la goutte y disparaît (passe dessous)


def choisir_gouttes(f0, can):
    """Repère les gouttes les plus nettes (reflet clair + bord sombre) dans le bas de la canette."""
    g = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hp = g - cv2.GaussianBlur(g, (0, 0), 6)
    zone = np.zeros((H, W), bool)
    zone[618:705, 135:330] = True
    zone &= cv2.erode(can.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    sc = cv2.GaussianBlur(np.abs(hp), (0, 0), 2.5) * zone
    pts = []
    for _ in range(40):
        y, x = np.unravel_index(np.argmax(sc), sc.shape)
        if sc[y, x] <= 0:
            break
        pts.append((int(x), int(y), float(sc[y, x])))
        cv2.circle(sc, (int(x), int(y)), 22, 0, -1)
    return pts


class Goutte:
    def __init__(self, f0, x, y, t0, acc, v0, r=6):
        self.x, self.y0, self.t0, self.acc, self.v0, self.r = x, float(y), t0, acc, v0, r
        g = f0.astype(np.float32)
        R = r * 2 + 4
        self.R = R
        patch = g[y - R:y + R + 1, x - R:x + R + 1].copy()
        self.base = cv2.GaussianBlur(patch, (0, 0), 5)
        self.detail = patch - self.base               # relief de la vraie goutte
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        # goutte un peu allongée vers le bas quand elle glisse
        self.yy, self.xx = yy, xx
        # surface propre à la place d'origine (goutte rebouchée), canette fixe dans la source
        zone = np.clip(g[y - R - 8:y + R + 9, x - R - 8:x + R + 9], 0, 255).astype(np.uint8)
        trou = np.zeros(zone.shape[:2], np.uint8)
        cv2.circle(trou, (R + 8, R + 8), r + 3, 1, -1)
        propre = cv2.inpaint(zone, trou, 4, cv2.INPAINT_TELEA).astype(np.float32)
        propre = cv2.GaussianBlur(propre, (0, 0), 1.0)
        self.propre = propre[8:-8, 8:-8]

    def position(self, t):
        u = t - self.t0
        if u < 0:
            return self.y0
        return self.y0 + self.v0 * u + 0.5 * self.acc * u * u

    def alpha(self, etire):
        e = np.hypot(self.xx / self.r, self.yy / (self.r * etire))
        return 1 - lisse(0.75, 1.15, e)


def appliquer_gouttes(out, gouttes, t, can, lisse_can):
    """Efface la goutte d'origine (traînée), dessine la goutte déplacée."""
    res = out.astype(np.float32)
    for gt in gouttes:
        if t < gt.t0:
            continue
        yt = gt.position(t)
        sec = 1 - lisse(gt.t_sec, gt.t_sec + 18, t)       # séchage de la traînée
        # ---- la place d'origine est vide (la goutte est partie) : surface propre rebouchée
        R = gt.R
        oy0, ox0 = int(gt.y0) - R, gt.x - R
        ao = (gt.alpha(1.0) * 1.15).clip(0, 1) * sec
        ao = (ao * lisse_can[oy0:oy0 + 2 * R + 1, ox0:ox0 + 2 * R + 1])[..., None]
        res[oy0:oy0 + 2 * R + 1, ox0:ox0 + 2 * R + 1] = \
            res[oy0:oy0 + 2 * R + 1, ox0:ox0 + 2 * R + 1] * (1 - ao) + (gt.propre + 3.0) * ao
        # ---- traînée humide : du point de départ à la position actuelle, plus claire et lisse,
        # elle sèche progressivement (et entièrement avant l'image 96)
        y_haut = gt.y0 - gt.r * 0.6
        y_bas = min(yt, Y_SORTIE)
        if y_bas > y_haut + 1:
            larg = gt.r * 0.55
            m = (np.abs(XX - gt.x) < larg + 2) & (YY >= y_haut - 3) & (YY <= y_bas + 3)
            ys, xs = np.where(m)
            if len(ys):
                y0_, y1_, x0_, x1_ = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                sx = 1 - lisse(larg * 0.6, larg + 1.5, np.abs(XX[y0_:y1_, x0_:x1_] - gt.x))
                sy = lisse(y_haut - 3, y_haut + 2, YY[y0_:y1_, x0_:x1_]) * \
                    (1 - lisse(y_bas - 2, y_bas + 2, YY[y0_:y1_, x0_:x1_]))
                # traînée plus fraîche près de la goutte, plus sèche en haut
                frais = 0.55 + 0.45 * lisse(y_haut, y_bas, YY[y0_:y1_, x0_:x1_])
                a = (sx * sy * frais * sec * lisse_can[y0_:y1_, x0_:x1_])[..., None]
                lisse_zone = gt_surface(res, y0_, y1_, x0_, x1_)
                mouille = lisse_zone * 0.97 + 4.0     # film d'eau : légèrement plus brillant
                res[y0_:y1_, x0_:x1_] = res[y0_:y1_, x0_:x1_] * (1 - a) + mouille * a
        # ---- la goutte elle-même
        if yt > Y_SORTIE + gt.r:
            continue
        v = 0.0 if t < gt.t0 else gt.v0 + gt.acc * (t - gt.t0)
        etire = 1.0 + min(v * 0.08, 0.5)
        A = gt.alpha(etire)
        # elle passe sous le rebord argenté
        sortie = 1 - lisse(Y_SORTIE - gt.r, Y_SORTIE + gt.r, yt)
        apparait = 1.0
        iy = int(np.floor(yt))
        fy = yt - iy
        R = gt.R
        y0_, y1_ = iy - R, iy + R + 1
        x0_, x1_ = gt.x - R, gt.x + R + 1
        if y1_ + 1 > H:
            continue
        # décalage sous-pixel de la goutte (relief + alpha)
        Mt = np.float32([[1, 0, 0], [0, 1, fy]])
        det = cv2.warpAffine(gt.detail, Mt, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REPLICATE)
        al = cv2.warpAffine(A.astype(np.float32), Mt, (2 * R + 1, 2 * R + 1),
                            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = (al * sortie * apparait * lisse_can[y0_:y1_, x0_:x1_])[..., None]
        fond = gt_surface(res, y0_, y1_, x0_, x1_)
        res[y0_:y1_, x0_:x1_] = res[y0_:y1_, x0_:x1_] * (1 - al) + (fond + det) * al
    return np.clip(res, 0, 255)


def gt_surface(img, y0, y1, x0, x1, pad=12):
    """Surface de la canette sans micro-gouttes autour d'une zone (flou médian + gaussien)."""
    Y0, Y1, X0, X1 = max(0, y0 - pad), min(H, y1 + pad), max(0, x0 - pad), min(W, x1 + pad)
    z = np.clip(img[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)
    z = cv2.medianBlur(z, 7)
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 2.5)
    return z[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]


# ---------------------------------------------------------------- rendu
def rendre(debug=False):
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
    # vraies gouttes du bas de la canette (repérées par choisir_gouttes, colonnes séparées)
    plan = [  # (x, y, départ, accélération px/image², vitesse initiale px/image)
        (207, 626, 6, 0.10, 0.25),
        (251, 650, 18, 0.14, 0.20),
        (163, 648, 32, 0.12, 0.30),
        (193, 685, 48, 0.16, 0.20),
    ]
    gouttes = []
    for x, y, t0, acc, v0 in plan:
        gt = Goutte(src[0], x, y, t0, acc, v0, r=GOUTTE_R)
        # instant où elle sort par le rebord, puis la traînée sèche (sèche avant l'image 94)
        u = (-v0 + np.sqrt(v0 * v0 + 2 * acc * (Y_SORTIE + gt.r - y))) / acc
        gt.t_sec = min(t0 + u + 4, 76.0)
        gouttes.append(gt)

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
        out = appliquer_gouttes(out, gouttes, t, can, lisse_can)
        out_all.append(np.clip(out + 0.5, 0, 255).astype(np.uint8))
        if debug and t in (0, 40, 62, 80, 96):
            cv2.imwrite(os.path.join(TEST, f'dbg_matte_{t:03d}.png'), (a_lem[..., 0] * 255).astype(np.uint8))
            mag = np.hypot(dx, dy)
            cv2.imwrite(os.path.join(TEST, f'dbg_champ_{t:03d}.png'),
                        np.clip(mag / 5.0 * 255, 0, 255).astype(np.uint8))
    # raccord : l'image 96 doit être l'image source (déformation nulle)
    ecart = np.abs(out_all[DERNIERE].astype(int) - src[DERNIERE].astype(int)).mean()
    print(f'écart image 96 / source : {ecart:.3f}')
    ecrire(out_all, SORTIE)
    print('écrit :', SORTIE)
    if debug:
        with open(os.path.join(TEST, 'gouttes.txt'), 'w') as fh:
            for gt in gouttes:
                fh.write(f'x={gt.x} y0={gt.y0} t0={gt.t0} acc={gt.acc} v0={gt.v0} sec={gt.t_sec:.1f}\n')
        for t in range(N_IMG):
            c = courbes(float(t))
            print(t, ' '.join(f'{k}={v:+.2f}' for k, v in c.items()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--debug', action='store_true')
    a = ap.parse_args()
    rendre(a.debug)
