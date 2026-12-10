#!/usr/bin/env python3
"""
montage_pub.py : MONTAGE FINAL de la pub Coca-Cola Zero Limón (verticale 3:4, 24 i/s).

Entrées : les plans LTX (et le macro fait en code) listés dans PLANS ci-dessous.
Sorties : livrables/NEUF_pub_coca_10s_v2.mp4 (1080×1440, libx264 crf 16, yuv420p, 24 i/s, faststart)
          video_ia/montage_test/NEUF_pub_coca_travail.mp4 (540×720, numéros d'image et plan incrustés)
          video_ia/montage_test/controle.json, courbe_dma.png, raccord_*.png, label_*.png

Chaîne, image par image :
  1. Lettrage : canette_label.py (clés aux images imposées par les specs LTX) recolle le
     lettrage net sur chaque plan avec la femme. Le lettrage recollé reçoit le MÊME flou de
     bougé que le plan : vitesse de la canette mesurée par flux optique (images t-1 → t+1)
     dans la zone de l'étiquette, flou directionnel de longueur obturateur × vitesse
     (obturateur 180° = 0,5 image). Résultat mis en cache dans video_ia/montage_test/out/.
  2. Raccords (RACCORD de chaque plan = comment il s'enchaîne au précédent) :
     - "meme_cle" : le plan entrant commence sur la clé qui termine le précédent (k04, k11) :
       sa première image est retirée (jamais d'image doublée, aucune coupe).
     - "plongee" : fin du plan précédent = plongée en zoom qui accélère vers l'endroit exact
       de l'étiquette que montre le macro (repéré par corrélation multi-échelle), avec un vrai
       flou de mouvement radial (obturateur), puis coupe au pic du flou sur le macro, dont la
       poussée continue en décélérant pendant que le flou retombe. Aucun fondu, aucune image
       mélangée entre deux plans : ce n'est qu'un mouvement de caméra de chaque côté de la coupe.
     - "coupe_mouvement" : coupe franche ; le macro se termine en accélérant légèrement sa
       poussée, le plan entrant démarre en mouvement (poussée qui continue dans la même
       direction et se pose en décélérant) : la coupe tombe sur le mouvement, sans fondu.
  3. Étalonnage commun (Lab, moyenne + écart type par canal, une correction CONSTANTE par plan,
     donc aucun scintillement) : chaque plan est calé sur le précédent à l'endroit du raccord
     (mêmes clés de part et d'autre), le macro est calé canette contre canette (face de
     l'étiquette du plan précédent, sans lettres ni doigts), le dernier plan sur la même pose
     (k15 ≈ k11). Les mesures avant / après sont écrites dans controle.json.
  4. Caméra : léger rapprochement continu sur tout le montage (CAMERA), ancré haut-centre
     pour ne pas couper le crâne. Un seul rééchantillonnage par image : source 672×896 →
     1080×1440 en Lanczos, puis netteté légère sans halo (accentuation bornée par les
     minimum / maximum locaux), vignette légère, grain fin UNIQUE sur tout le montage
     (graine fixe, dépend de la luminance, aucun grain hérité : le macro n'en a pas).
  5. Contrôle automatique sur la vidéo finale décodée : différence moyenne absolue entre
     images consécutives (pics isolés > 3× la moyenne de leurs 4 voisines, passages figés),
     courbe, et planches numérotées autour de chaque raccord.

Brancher les plans définitifs : modifier seulement PLANS (fichier, plage, label) ; tout le reste
(raccords, étalonnage, cibles de plongée, cache du lettrage) se recalcule.
  - plage = (première, dernière) image UTILE du fichier source (incluse). Pour un plan qui
    commence sur la clé de fin du précédent, laisser la plage commencer à 0 : le raccord
    "meme_cle" retire lui-même l'image doublée.
  - label = (spec, job) : les ancres sont lues dans la spec LTX (clés et images imposées).
    None = pas de recollage (macro fait en code).

Lancer (depuis ce dossier) :
  python3 montage_pub.py                 # rendu complet + contrôle
  python3 montage_pub.py --controle-seul # recontrôle la vidéo finale existante
  python3 montage_pub.py --sans-cache    # recalcule le lettrage de tous les plans
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import canette_label as cl  # noqa: E402

# =============================================================================== PARAMÈTRES
# Plans dans l'ordre. Pour brancher un plan définitif : changer "fichier", "plage", "label".
PLANS = [
    dict(nom="acte1", fichier="video_ia/rendus/acte1v2_s23_vie.mp4", plage=(0, 96),
         label=("video_ia/spec_acte1v2.json", "acte1v2"),
         raccord=None, couleur="racine"),
    # définitif : acte2v3_s7 / s13 / s31 -> label=("video_ia/spec_acte2v3.json", "acte2v3")
    dict(nom="acte2", fichier="video_ia/rendus/acte2v3_s7.mp4", plage=(0, 120),
         label=("video_ia/spec_acte2v3.json", "acte2v3"),
         raccord="meme_cle", couleur="chaine"),
    # définitif : acte3av2_* -> label=("video_ia/spec_acte3v2.json", "acte3av2")
    dict(nom="acte3a", fichier="video_ia/rendus/acte3av2_s23.mp4", plage=(0, 48),
         label=("video_ia/spec_acte3v2.json", "acte3av2"),
         raccord="meme_cle", couleur="chaine"),
    dict(nom="macro", fichier="video_ia/rendus/acte3b_code.mp4", plage=(0, 40),
         label=None,
         raccord="plongee", couleur="canette", ancre_zoom=(0.5, 0.5)),
    # définitif : acte3cv2_* -> label=("video_ia/spec_acte3v2.json", "acte3cv2")
    dict(nom="acte3c", fichier="video_ia/rendus/acte3cv2_s23.mp4", plage=(0, 48),
         label=("video_ia/spec_acte3v2.json", "acte3cv2"),
         raccord="coupe_mouvement", couleur=("acte3a", 0)),
]

SORTIE = "livrables/NEUF_pub_coca_10s_v2.mp4"
TRAVAIL = "video_ia/montage_test/NEUF_pub_coca_travail.mp4"
DOSSIER_TEST = "video_ia/montage_test"
DOSSIER_LOURD = "video_ia/montage_test/out"
FPS = 24
TAILLE = (1080, 1440)

# Lettrage : flou de bougé du lettrage recollé = obturateur × vitesse de la canette.
LABEL = dict(obturateur=0.5, vitesse_min=0.6, lissage=2.5, fondu=8, nettete=0.5, seuil=0.55)

# Caméra continue : rapprochement total sur tout le montage, ancré (x, y) en fraction du cadre.
CAMERA = dict(rapprochement=1.035, ancre=(0.5, 0.28))

# Plongée (fin du plan avant le macro) et reprise du macro.
PLONGEE = dict(images=8, zoom_fin=3.0, expo_zoom=2.6, expo_centre=1.6, obturateur=0.5,
               v_cible=0.58, redresse=1.0, relance=0.5, tau_macro=2.0, zoom_macro_max=1.09)
# Coupe sur le mouvement (fin du macro -> plan suivant).
COUPE = dict(images_avant=5, zoom_avant=1.045, images_apres=12, zoom_apres=1.07, obturateur=0.5)

ETALONNAGE = dict(ratio_min=0.9, ratio_max=1.1)
FINITION = dict(nettete=0.45, nettete_sigma=1.0, vignette=0.13, grain=3.6, grain_sigma=0.55,
                grain_chroma=0.2, graine=2026)

CONTROLE = dict(pic=3.0, fige=0.3, fige_rel=0.25, demi_planche=5)


# ================================================================================ OUTILS
def chemin(p):
    return p if os.path.isabs(p) else os.path.join(ICI, p)


def lit_video(p):
    cap = cv2.VideoCapture(p)
    ims = []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        ims.append(im)
    cap.release()
    if not ims:
        sys.exit(f"Vidéo illisible : {p}")
    return ims


class Encodeur:
    def __init__(self, p, taille, args):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        w, h = taille
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"] + args + [p]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def ecrit(self, im):
        self.p.stdin.write(np.ascontiguousarray(im).tobytes())

    def ferme(self):
        self.p.stdin.close()
        if self.p.wait() != 0:
            sys.exit("ffmpeg a échoué")


def dma(a, b):
    return float(np.abs(a.astype(np.float32) - b.astype(np.float32)).mean())


def log(*a):
    print(*a, flush=True)


# ===================================================================== 1. LETTRAGE (+ flou)
def noyau_ligne(vx, vy, longueur):
    L = max(int(np.ceil(longueur)) | 1, 3)
    k = np.zeros((L, L), np.float32)
    c = (L - 1) / 2
    n = max(int(np.ceil(longueur * 4)), 8)
    d = np.array([vx, vy]) / (np.hypot(vx, vy) + 1e-9)
    for s in np.linspace(-longueur / 2, longueur / 2, n):
        x, y = c + s * d[0], c + s * d[1]
        x0, y0 = int(np.floor(x)), int(np.floor(y))
        fx, fy = x - x0, y - y0
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                          (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            if 0 <= x0 + dx < L and 0 <= y0 + dy < L:
                k[y0 + dy, x0 + dx] += w
    return k / k.sum()


def label_plan(plan, images, sans_cache):
    """Recolle le lettrage (canette_label.corrige) avec un flou de bougé qui suit le plan.
    Renvoie (images corrigées, infos par image : masque étiquette, centre, vitesse, flou)."""
    spec, job = plan["label"]
    ancres = []
    d = json.load(open(chemin(spec)))
    j = next((j for j in d.get("jobs", [d]) if j.get("name") == job), None)
    if j is None:
        sys.exit(f"Job {job} introuvable dans {spec}")
    for c in j["conditions"]:
        ancres.append((int(c["frame"]), c["image"]))
    src = chemin(plan["fichier"])
    st = os.stat(src)
    cle = json.dumps([plan["fichier"], st.st_size, int(st.st_mtime), ancres,
                      {os.path.basename(p): cl.ZONES.get(os.path.splitext(os.path.basename(p))[0]) for _, p in ancres},
                      LABEL, "v2"], sort_keys=True)
    h = hashlib.sha1(cle.encode()).hexdigest()[:10]
    base = os.path.join(chemin(DOSSIER_LOURD), f"label_{plan['nom']}_{h}")
    if not sans_cache and os.path.exists(base + ".mp4") and os.path.exists(base + ".npz"):
        log(f"[{plan['nom']}] lettrage : cache {os.path.basename(base)}")
        ims = lit_video(base + ".mp4")
        z = np.load(base + ".npz", allow_pickle=True)
        info = json.loads(str(z["info"]))
        masques = np.unpackbits(z["masques"], axis=1)[:, :images[0].shape[0] * images[0].shape[1]]
        masques = masques.reshape(len(ims), *images[0].shape[:2]).astype(bool)
        for i, m in zip(info, masques):
            i["masque"] = m
        return ims, info

    log(f"[{plan['nom']}] lettrage : {len(ancres)} ancres {ancres}")
    index = {id(im): t for t, im in enumerate(images)}
    gris_r = [cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None, fx=0.5, fy=0.5,
                         interpolation=cv2.INTER_AREA) for im in images]
    info = [None] * len(images)
    compose_orig = cl.compose

    def compose_flou(image, patch, alpha_zone, occ, larg, nettete):
        t = index[id(image)]
        zone = alpha_zone > 0.3
        ys, xs = np.where(zone)
        vx = vy = 0.0
        if len(xs) > 200:
            x0, x1, y0, y1 = xs.min() // 2, xs.max() // 2 + 1, ys.min() // 2, ys.max() // 2 + 1
            a, b = max(t - 1, 0), min(t + 1, len(images) - 1)
            if b > a:
                f = cv2.calcOpticalFlowFarneback(gris_r[a], gris_r[b], None, 0.5, 3, 21, 3, 5, 1.1, 0)
                m = cv2.resize(zone.astype(np.uint8), None, fx=0.5, fy=0.5,
                               interpolation=cv2.INTER_NEAREST)[y0:y1, x0:x1] > 0
                m &= cv2.resize(occ, None, fx=0.5, fy=0.5)[y0:y1, x0:x1] < 128
                if m.sum() > 50:
                    fv = f[y0:y1, x0:x1][m]
                    vx, vy = (np.median(fv, axis=0) * 2.0 / (b - a)).tolist()  # px / image, pleine taille
        v = float(np.hypot(vx, vy))
        lg = LABEL["obturateur"] * v
        p = patch
        if v >= LABEL["vitesse_min"] and lg > 0.75:
            p = cv2.filter2D(patch.astype(np.float32), -1, noyau_ligne(vx, vy, lg),
                             borderType=cv2.BORDER_REFLECT)
        out, a_fin = compose_orig(image, p, alpha_zone, occ, larg, nettete)
        mz = (alpha_zone > 0.5) & (occ < 128)
        yy, xx = np.where(mz)
        # géométrie de l'étiquette (sans tenir compte des doigts) : centre, axe, demi-longueurs
        geo = None
        if len(xs) > 200:
            pts = np.stack([xs, ys], 1).astype(np.float64)
            c = pts.mean(0)
            vp, vec = np.linalg.eigh(np.cov((pts - c).T))
            e = vec[:, 1] if vec[1, 1] >= 0 else -vec[:, 1]  # grand axe, orienté vers le bas
            geo = [float(c[0]), float(c[1]), float(e[0]), float(e[1]),
                   float(np.sqrt(3 * vp[1])), float(np.sqrt(3 * vp[0]))]
        info[t] = dict(vitesse=[round(vx, 2), round(vy, 2)], flou=round(lg if lg > 0.75 else 0.0, 2),
                       centre=[float(xx.mean()), float(yy.mean())] if len(xx) else None,
                       zone=geo, masque=mz)
        return out, a_fin

    cl.compose = compose_flou
    lignes = []
    try:
        sortie, debug, _ = cl.corrige(images, ancres, cl.ZONES, LABEL["lissage"], LABEL["fondu"],
                                      LABEL["nettete"], lambda s: (lignes.append(s), log("   ", s)),
                                      LABEL["seuil"])
    finally:
        cl.compose = compose_orig
    for t, (_, _, _, sc) in enumerate(debug):
        info[t]["score"] = round(float(sc), 3)
    # cache
    os.makedirs(chemin(DOSSIER_LOURD), exist_ok=True)
    e = Encodeur(base + ".mp4", (images[0].shape[1], images[0].shape[0]),
                 ["-c:v", "libx264rgb", "-crf", "0", "-preset", "ultrafast"])
    for im in sortie:
        e.ecrit(im)
    e.ferme()
    masques = np.packbits(np.array([i["masque"].reshape(-1) for i in info]), axis=1)
    info_j = [{k: v for k, v in i.items() if k != "masque"} for i in info]
    np.savez_compressed(base + ".npz", masques=masques, info=json.dumps(info_j))
    planche_label(plan, images, sortie, info)
    return sortie, info


def planche_label(plan, avant, apres, info):
    """Contrôle du recollage : canette avant / après sur 8 images du plan."""
    n = len(avant)
    idx = sorted(set(np.linspace(0, n - 1, 8).round().astype(int).tolist()))
    cs = [i["centre"] for i in info if i and i["centre"]]
    if not cs:
        return
    tiles = []
    for t in idx:
        c = info[t]["centre"] or cs[0]
        x0 = int(np.clip(c[0] - 120, 0, avant[t].shape[1] - 240))
        y0 = int(np.clip(c[1] - 160, 0, avant[t].shape[0] - 320))
        a = avant[t][y0:y0 + 320, x0:x0 + 240]
        b = apres[t][y0:y0 + 320, x0:x0 + 240].copy()
        txt = f"{t} v={np.hypot(*info[t]['vitesse']):.1f} f={info[t]['flou']} s={info[t].get('score', 0):.2f}"
        cv2.putText(b, txt, (4, 14), 0, 0.42, (0, 0, 0), 3)
        cv2.putText(b, txt, (4, 14), 0, 0.42, (255, 255, 255), 1)
        tiles.append(np.vstack([a, b]))
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
    p = os.path.join(chemin(DOSSIER_TEST), f"label_{plan['nom']}.png")
    cv2.imwrite(p, np.vstack(rows))
    log(f"    planche lettrage : {p} (rangée du haut : clip brut, du bas : recollé)")


# =========================================================================== 3. ÉTALONNAGE
def lab(im):
    return cv2.cvtColor(im.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)


def stats(im, masque=None):
    L = lab(im).reshape(-1, 3)
    if masque is not None:
        L = L[masque.reshape(-1)]
    return L.mean(0), L.std(0)


def applique_corr(im, corr):
    if corr is None:
        return im
    r, o = corr
    x = lab(im) * r + o
    out = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_Lab2BGR)
    return np.clip(out * 255.0, 0, 255)


def corr_depuis(ms, ss, mt, st):
    r = np.clip(st / np.maximum(ss, 1e-3), ETALONNAGE["ratio_min"], ETALONNAGE["ratio_max"])
    return r.astype(np.float32), (mt - r * ms).astype(np.float32)


def masque_canette_sans_texte(im, masque):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    return masque & (g > 90)


def calcule_etalonnage(P):
    rapport = {}
    for k, p in enumerate(P):
        ims = p["images"]
        mode = p["couleur"]
        if mode == "racine":
            p["corr"] = None
            rapport[p["nom"]] = dict(mode="racine (référence)")
            continue
        prev = P[k - 1]
        if mode == "chaine":
            src = ims[p["debut"]]
            tgt = applique_corr(prev["images"][prev["fin"]], prev["corr"]).astype(np.uint8)
            ms, ss = stats(src)
            mt, st = stats(tgt)
            desc = f"image {p['debut']} calée sur {prev['nom']} image {prev['fin']} (même clé)"
        elif mode == "canette":
            ref = prev["images"][prev["fin_utile"]]
            mref = prev["info"][prev["fin_utile"]]["masque"] if prev.get("info") else None
            if mref is None:
                sys.exit("étalonnage canette : le plan précédent n'a pas de masque d'étiquette")
            tgt = applique_corr(ref, prev["corr"]).astype(np.uint8)
            mt, st = stats(tgt, masque_canette_sans_texte(ref, cv2.erode(mref.astype(np.uint8), cl.ellipse(4)) > 0))
            src = ims[p["debut"]]
            g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
            ms, ss = stats(src, g > 90)
            ss = st = np.ones(3)  # cadrages trop différents pour comparer les contrastes : moyenne seule
            desc = f"canette (sans lettres, moyenne Lab) calée sur l'étiquette de {prev['nom']} image {prev['fin_utile']}"
        else:
            nom_ref, i_ref = mode
            q = next(x for x in P if x["nom"] == nom_ref)
            tgt = applique_corr(q["images"][i_ref], q["corr"]).astype(np.uint8)
            src = ims[p["debut"]]
            ms, ss = stats(src)
            mt, st = stats(tgt)
            desc = f"image {p['debut']} calée sur {nom_ref} image {i_ref} (même pose)"
        p["corr"] = corr_depuis(ms, ss, mt, st)
        r, o = p["corr"]
        rapport[p["nom"]] = dict(mode=desc, gain_Lab=np.round(r, 3).tolist(),
                                 decalage_Lab=np.round(o, 2).tolist(),
                                 avant=dict(moy=np.round(ms, 2).tolist(), ecart=np.round(ss, 2).tolist()),
                                 cible=dict(moy=np.round(mt, 2).tolist(), ecart=np.round(st, 2).tolist()))
        log(f"[{p['nom']}] étalonnage : {desc} ; gain {np.round(r, 3)} décalage {np.round(o, 2)}")
    return rapport


# ============================================================================ 2. RACCORDS
def cible_plongee(info_fin):
    """Point de l'étiquette (plan avant le macro) qui correspond au centre du macro, et
    inclinaison de la canette. Le macro (k13) montre « ca-Co » au-dessus de « ZERO AZÚCAR » :
    centre du macro = axe de la canette, à PLONGEE["v_cible"] de la hauteur de la zone
    d'étiquette (0 = sous le rebord, 1 = sous « SABORES »). Géométrie issue du suivi du
    lettrage (canette_label), indépendante des doigts."""
    geo = info_fin.get("zone") if info_fin else None
    if not geo:
        sys.exit("plongée : pas de géométrie d'étiquette sur la dernière image du plan")
    cx, cy, ex, ey, demi_l, _ = geo
    v = PLONGEE["v_cible"]
    cible = [cx + (2 * v - 1) * demi_l * ex, cy + (2 * v - 1) * demi_l * ey]
    inclinaison = float(np.degrees(np.arctan2(ex, ey)))  # > 0 : bas de la canette vers la droite
    return cible, inclinaison


def construit_timeline(P):
    """Liste des images du montage : (indice plan, image source, caméra)."""
    for p in P:
        p["debut_utile"], p["fin_utile"] = p["debut"], p["fin"]
    for k, p in enumerate(P):
        if p["raccord"] != "meme_cle":
            continue
        # les deux plans partagent la clé : on ne garde qu'une des deux images « clé ».
        # On retire celle qui donne le raccord le plus doux (DMA la plus faible à la jonction).
        prev = P[k - 1]
        a, b = prev["images"], p["images"]
        d_ret_entrant = dma(a[prev["fin"]], b[p["debut"] + 1])   # ... a[fin] | b[deb+1] ...
        d_ret_sortant = dma(a[prev["fin"] - 1], b[p["debut"]])   # ... a[fin-1] | b[deb] ...
        if d_ret_entrant <= d_ret_sortant:
            p["debut_utile"] = p["debut"] + 1
            p["image_retiree"] = f"{p['nom']} {p['debut']}"
        else:
            prev["fin_utile"] = prev["fin"] - 1
            p["image_retiree"] = f"{prev['nom']} {prev['fin']}"
        p["dma_options"] = dict(retire_entrant=round(d_ret_entrant, 2), retire_sortant=round(d_ret_sortant, 2))
        log(f"[{p['nom']}] raccord même clé : DMA jonction {p['dma_options']} -> image retirée : {p['image_retiree']}")
    tl = []
    for k, p in enumerate(P):
        for i in range(p["debut_utile"], p["fin_utile"] + 1):
            tl.append(dict(plan=k, src=i, zoom=1.0, centre=None, flou=0.0))
    return tl


def ease_out(u):
    return 1 - (1 - u) ** 2


def camera(P, tl):
    n = len(tl)
    W, H = P[0]["images"][0].shape[1], P[0]["images"][0].shape[0]
    C0 = np.array([W / 2, H / 2])
    infos = {}
    # rapprochement continu (log-linéaire : vitesse constante)
    for t, f in enumerate(tl):
        f["zg"] = float(np.exp(np.log(CAMERA["rapprochement"]) * t / max(n - 1, 1)))
        f["zt"], f["rot"] = 1.0, 0.0
    debuts = [t for t in range(n) if t == 0 or tl[t]["plan"] != tl[t - 1]["plan"]]
    for t0 in debuts[1:]:
        k = tl[t0]["plan"]
        p, prev = P[k], P[k - 1]
        nom = f"{prev['nom']}->{p['nom']}"
        if p["raccord"] == "plongee":
            ni = PLONGEE["images"]
            cible, incl = cible_plongee(prev["info"][prev["fin_utile"]] if prev.get("info") else None)
            infos[nom] = dict(type="plongee", cible=np.round(cible, 1).tolist(),
                              inclinaison_canette_deg=round(incl, 1), image_coupe=t0,
                              images_plongee=[t0 - ni, t0 - 1])
            log(f"    plongée {nom} : cible {np.round(cible, 1)}, canette inclinée de {incl:.1f}°")
            lz = np.log(PLONGEE["zoom_fin"])
            v_fin = 0.0
            for i in range(ni):
                t = t0 - ni + i
                u, u0 = (i + 1) / ni, i / ni
                tl[t]["zt"] = float(np.exp(lz * u ** PLONGEE["expo_zoom"]))
                tl[t]["cible"] = (cible, float(u ** PLONGEE["expo_centre"]))
                tl[t]["rot"] = incl * u ** PLONGEE["expo_centre"] * PLONGEE["redresse"]
                v_fin = lz * (u ** PLONGEE["expo_zoom"] - u0 ** PLONGEE["expo_zoom"])  # d(log z) par image
                tl[t]["flou"] = PLONGEE["obturateur"] * v_fin
            # reprise du macro : la poussée continue et décélère, le flou retombe
            v0 = PLONGEE["relance"] * v_fin
            lzm, lmax = 0.0, np.log(PLONGEE["zoom_macro_max"])
            i = 0
            while t0 + i < n and tl[t0 + i]["plan"] == k:
                v = v0 * np.exp(-i / PLONGEE["tau_macro"])
                v = min(v, lmax - lzm)
                lzm += v
                tl[t0 + i]["zt"] = float(np.exp(lzm))
                tl[t0 + i]["flou"] = PLONGEE["obturateur"] * v if v > 0.003 else 0.0
                i += 1
        elif p["raccord"] == "coupe_mouvement":
            na, za = COUPE["images_avant"], np.log(COUPE["zoom_avant"])
            for i in range(na):
                t = t0 - na + i
                u0, u1 = i / na, (i + 1) / na
                tl[t]["zt"] = float(tl[t]["zt"] * np.exp(za * u1 ** 2))
                tl[t]["flou"] = max(tl[t]["flou"], COUPE["obturateur"] * za * (u1 ** 2 - u0 ** 2))
            nb, zb = COUPE["images_apres"], np.log(COUPE["zoom_apres"])
            i = 0
            while t0 + i < n and tl[t0 + i]["plan"] == k:
                u0, u1 = min(i / nb, 1.0), min((i + 1) / nb, 1.0)
                tl[t0 + i]["zt"] = float(np.exp(zb * ease_out(u1)))  # se pose puis reste
                tl[t0 + i]["flou"] = COUPE["obturateur"] * zb * (ease_out(u1) - ease_out(u0))
                i += 1
            infos[nom] = dict(type="coupe_mouvement", image_coupe=t0)
        elif p["raccord"] == "meme_cle":
            infos[nom] = dict(type="meme_cle", image_raccord=t0, image_retiree=p.get("image_retiree"),
                              dma_options=p.get("dma_options"))
    # vue finale de chaque image (centre, zoom, rotation), toujours dans la source
    for f in tl:
        p = P[f["plan"]]
        z = f["zg"] * f["zt"]
        A = np.array(p.get("ancre_zoom", CAMERA["ancre"])) * [W, H]
        c = A + (C0 - A) / z
        if "cible" in f:
            cible, e = f["cible"]
            c = (1 - e) * c + e * np.array(cible)
        th = np.radians(f["rot"])
        # rotation limitée à ce que le cadre permet (jamais de bord vide)
        for _ in range(60):
            bw = W / z * abs(np.cos(th)) + H / z * abs(np.sin(th))
            bh = W / z * abs(np.sin(th)) + H / z * abs(np.cos(th))
            if bw <= W and bh <= H:
                break
            th *= 0.9
        c = np.array([np.clip(c[0], bw / 2, W - bw / 2), np.clip(c[1], bh / 2, H - bh / 2)])
        f["zoom"], f["centre"], f["rot"] = float(z), c.tolist(), float(np.degrees(th))
    return infos


# ========================================================================= 4. RENDU FINAL
def matrice(W, H, c, z, rot):
    """Source -> sortie : le point c de la source va au centre de la sortie, zoom z, rotation
    rot (degrés, sens qui redresse une canette dont le bas part vers la droite)."""
    OW, OH = TAILLE
    S = OW * z / W
    th = np.radians(rot)
    a, b = S * np.cos(th), S * np.sin(th)
    return np.array([[a, -b, OW / 2 - a * c[0] + b * c[1]],
                     [b, a, OH / 2 - b * c[0] - a * c[1]]], np.float32)


def rend_vue(src, c, z, flou, rot=0.0):
    """Rééchantillonnage Lanczos unique ; flou radial = moyenne d'échelles réparties sur
    l'ouverture de l'obturateur (flou de mouvement d'un zoom, pas des copies décalées)."""
    H, W = src.shape[:2]
    OW, OH = TAILLE
    demi_diag = 0.5 * np.hypot(OW, OH)
    nb = int(np.clip(np.ceil(flou * demi_diag / 1.0), 1, 64))
    if nb <= 1:
        return cv2.warpAffine(src, matrice(W, H, c, z, rot), TAILLE, flags=cv2.INTER_LANCZOS4,
                              borderMode=cv2.BORDER_REFLECT)
    acc = np.zeros((OH, OW, 3), np.float32)
    for s in np.linspace(-0.5, 0.5, nb):
        acc += cv2.warpAffine(src, matrice(W, H, c, z * np.exp(flou * s), rot), TAILLE,
                              flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return acc / nb


class Finition:
    def __init__(self):
        OW, OH = TAILLE
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
        r = np.hypot((xx - OW / 2) / (OW / 2), (yy - OH / 2) / (OH / 2)) / np.sqrt(2)
        x = np.clip((r - 0.35) / (1.0 - 0.35), 0, 1)
        self.vig = (1 - FINITION["vignette"] * x * x * (3 - 2 * x))[..., None].astype(np.float32)
        self.rng = np.random.default_rng(FINITION["graine"])
        self.k3 = np.ones((3, 3), np.uint8)

    def __call__(self, im):
        im = np.clip(im, 0, 255).astype(np.float32)
        # netteté sans halo : accentuation bornée par les extrêmes locaux 3×3
        fl = cv2.GaussianBlur(im, (0, 0), FINITION["nettete_sigma"])
        sh = im + FINITION["nettete"] * (im - fl)
        sh = np.minimum(np.maximum(sh, cv2.erode(im, self.k3)), cv2.dilate(im, self.k3))
        sh *= self.vig
        # grain fin unique (luminance + un peu de chroma), plus fort dans les tons moyens
        OW, OH = TAILLE
        g = self.rng.standard_normal((OH, OW)).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), FINITION["grain_sigma"])
        g /= g.std() + 1e-6
        gc = cv2.GaussianBlur(self.rng.standard_normal((OH, OW, 3)).astype(np.float32), (0, 0),
                              FINITION["grain_sigma"] * 1.6)
        gc /= gc.std() + 1e-6
        Y = (sh @ np.array([0.114, 0.587, 0.299], np.float32)) / 255.0
        amp = FINITION["grain"] * (0.35 + 0.65 * 4 * Y * (1 - Y))
        sh = sh + amp[..., None] * (g[..., None] + FINITION["grain_chroma"] * gc)
        return np.clip(sh + 0.5, 0, 255).astype(np.uint8)


def incruste(im, lignes):
    for k, s in enumerate(lignes):
        y = 22 + 22 * k
        cv2.putText(im, s, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(im, s, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    return im


# ============================================================================ 5. CONTRÔLE
def controle(P_noms, coupes, infos_raccords, rapport_couleur):
    out = chemin(SORTIE)
    log(f"contrôle : {out}")
    cap = cv2.VideoCapture(out)
    petites, pleines = [], []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        petites.append(cv2.resize(im, (540, 720), interpolation=cv2.INTER_AREA))
    n = len(petites)
    d = np.array([dma(petites[i], petites[i + 1]) for i in range(n - 1)])
    pics, figes = [], []
    # transition i = image i -> i+1 ; les coupes voulues ne servent pas de voisines
    est_coupe = [(i + 1) in coupes for i in range(len(d))]
    for i in range(len(d)):
        v = [d[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(d) and not est_coupe[j]]
        m = float(np.mean(v)) if v else float(d[i])
        if d[i] > CONTROLE["pic"] * m:
            pics.append(dict(transition=f"{i}->{i + 1}", temps=round((i + 1) / FPS, 3), dma=round(float(d[i]), 2),
                             voisines=round(m, 2), ratio=round(float(d[i] / m), 2),
                             coupe_voulue=est_coupe[i]))
        if d[i] < CONTROLE["fige"] or (not est_coupe[i] and d[i] < CONTROLE["fige_rel"] * m):
            figes.append(dict(transition=f"{i}->{i + 1}", temps=round((i + 1) / FPS, 3),
                              dma=round(float(d[i]), 2), voisines=round(m, 2)))
    # courbe
    Wc, Hc = 1400, 360
    img = np.full((Hc, Wc, 3), 255, np.uint8)
    mx = max(d.max(), 1)
    for x in range(0, n, FPS):
        X = int(40 + x * (Wc - 60) / n)
        cv2.line(img, (X, 10), (X, Hc - 30), (225, 225, 225), 1)
        cv2.putText(img, f"{x // FPS}s", (X - 8, Hc - 10), 0, 0.4, (90, 90, 90), 1)
    for c in coupes:
        X = int(40 + c * (Wc - 60) / n)
        cv2.line(img, (X, 10), (X, Hc - 30), (60, 60, 230), 1)
    pts = [(int(40 + (i + 0.5) * (Wc - 60) / n), int(Hc - 30 - d[i] / mx * (Hc - 50))) for i in range(len(d))]
    cv2.polylines(img, [np.array(pts, np.int32)], False, (40, 40, 40), 1, cv2.LINE_AA)
    for pk in pics:
        i = int(pk["transition"].split("->")[0])
        cv2.circle(img, pts[i], 4, (0, 0, 255) if not pk["coupe_voulue"] else (0, 160, 255), 1)
    cv2.putText(img, "DMA entre images consecutives (rouge : raccords)", (40, 20), 0, 0.5, (0, 0, 0), 1)
    cv2.imwrite(os.path.join(chemin(DOSSIER_TEST), "courbe_dma.png"), img)
    # planches autour de chaque raccord
    cap = cv2.VideoCapture(out)
    full = []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        full.append(im)
    planches = []
    for nom, r in infos_raccords.items():
        t0 = r.get("image_coupe", r.get("image_raccord"))
        a = CONTROLE["demi_planche"]
        idx = [t for t in range(t0 - a - (3 if r["type"] == "plongee" else 0), t0 + a) if 0 <= t < n]
        tiles = []
        for t in idx:
            im = cv2.resize(full[t], (270, 360), interpolation=cv2.INTER_AREA)
            s = f"#{t} {t / FPS:.2f}s"
            if t == t0:
                cv2.rectangle(im, (0, 0), (269, 359), (0, 0, 255), 3)
            incruste(im, [s, f"d={d[t - 1]:.1f}" if t > 0 else ""])
            tiles.append(im)
        while len(tiles) % 7:
            tiles.append(np.zeros_like(tiles[0]))
        p = os.path.join(chemin(DOSSIER_TEST), f"raccord_{nom.replace('->', '_')}.png")
        cv2.imwrite(p, np.vstack([np.hstack(tiles[i:i + 7]) for i in range(0, len(tiles), 7)]))
        planches.append(p)
    res = dict(images=n, duree_s=round(n / FPS, 3), dma=np.round(d, 2).tolist(),
               dma_moyenne=round(float(d.mean()), 2), pics=pics, figes=figes,
               pics_hors_coupes=[p for p in pics if not p["coupe_voulue"]],
               raccords=infos_raccords, etalonnage=rapport_couleur, planches=planches, plans=P_noms)
    json.dump(res, open(os.path.join(chemin(DOSSIER_TEST), "controle.json"), "w"), ensure_ascii=False, indent=1)
    log(f"  {n} images ({n / FPS:.2f} s), DMA moyenne {d.mean():.2f}")
    log(f"  pics > {CONTROLE['pic']}× voisines : {len(pics)} (dont hors coupes voulues : {len(res['pics_hors_coupes'])})")
    for pk in pics:
        log("   ", pk)
    log(f"  passages figés : {len(figes)}")
    for f in figes:
        log("   ", f)
    log("  planches :", *planches)
    return res


# =================================================================================== MAIN
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--sans-cache", action="store_true")
    ap.add_argument("--controle-seul", action="store_true")
    args = ap.parse_args()
    os.makedirs(chemin(DOSSIER_LOURD), exist_ok=True)

    P = []
    for p in PLANS:
        q = dict(p)
        ims = lit_video(chemin(p["fichier"]))
        q["debut"], q["fin"] = p["plage"]
        if not (0 <= q["debut"] <= q["fin"] < len(ims)):
            sys.exit(f"plage {p['plage']} hors de {p['fichier']} ({len(ims)} images)")
        log(f"[{p['nom']}] {p['fichier']} : {len(ims)} images, plage {p['plage']}")
        if p["label"]:
            ims, q["info"] = label_plan(q, ims, args.sans_cache)
            sc = [i["score"] for i in q["info"][q["debut"]:q["fin"] + 1]]
            fl = [i["flou"] for i in q["info"][q["debut"]:q["fin"] + 1]]
            faibles = [q["debut"] + j for j, s in enumerate(sc) if s < LABEL["seuil"] + 0.1]
            q["label_bilan"] = dict(score_min=min(sc), score_moyen=round(float(np.mean(sc)), 3),
                                    images_douteuses=faibles, flou_max_px=max(fl))
            log(f"    lettrage : score min {min(sc):.2f} moyen {np.mean(sc):.2f}, flou de bougé max {max(fl):.1f} px,"
                f" images douteuses {faibles}")
        q["images"] = ims
        P.append(q)

    tl = construit_timeline(P)
    coupes = [t for t in range(1, len(tl)) if tl[t]["plan"] != tl[t - 1]["plan"]]
    rapport_couleur = calcule_etalonnage(P)
    infos = camera(P, tl)
    noms = []
    for k, p in enumerate(P):
        ts = [t for t in range(len(tl)) if tl[t]["plan"] == k]
        noms.append(dict(nom=p["nom"], fichier=p["fichier"], plage=list(p["plage"]),
                         images_montage=[ts[0], ts[-1]], temps_s=[round(ts[0] / FPS, 2), round((ts[-1] + 1) / FPS, 2)],
                         lettrage=p.get("label_bilan")))

    if not args.controle_seul:
        log(f"rendu : {len(tl)} images ({len(tl) / FPS:.2f} s) -> {SORTIE}")
        enc = Encodeur(chemin(SORTIE), TAILLE, ["-c:v", "libx264", "-preset", "slow", "-crf", "16",
                                               "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart"])
        trav = Encodeur(chemin(TRAVAIL), (540, 720), ["-c:v", "libx264", "-preset", "medium", "-crf", "20",
                                                     "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        fin = Finition()
        cache_corr = {}
        for t, f in enumerate(tl):
            p = P[f["plan"]]
            key = (f["plan"], f["src"])
            if key not in cache_corr:
                cache_corr = {key: applique_corr(p["images"][f["src"]], p["corr"]).astype(np.float32)}
            src = cache_corr[key]
            im = fin(rend_vue(src, f["centre"], f["zoom"], f["flou"], f["rot"]))
            enc.ecrit(im)
            petit = cv2.resize(im, (540, 720), interpolation=cv2.INTER_AREA)
            incruste(petit, [f"#{t}  {t / FPS:5.2f}s", f"{p['nom']} img {f['src']}",
                             f"zoom {f['zoom']:.3f} rot {f['rot']:.1f}" + (f"  flou {f['flou']:.3f}" if f["flou"] else "")])
            trav.ecrit(petit)
            if t % 24 == 0:
                log(f"  {t}/{len(tl)}")
        enc.ferme()
        trav.ferme()
        log("écrit :", chemin(SORTIE), "et", chemin(TRAVAIL))
    controle(noms, coupes, infos, rapport_couleur)


if __name__ == "__main__":
    main()
