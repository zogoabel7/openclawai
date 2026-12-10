#!/usr/bin/env python3
"""verif_3b.py : contrôle de video_ia/rendus/acte3b_code.mp4 (planches, gros plans, courbes, mesures).

Lancer depuis le dossier du projet, après `python3 macro_3b.py --debug` :
  python3 video_ia/macro_test/verif_3b.py
Sorties dans video_ia/macro_test/ (planches, zooms, courbes, mesures_3b.json).
"""
import json
import os
import subprocess

import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(ICI, '..', '..'))
VID = os.path.join(PROJ, 'video_ia', 'rendus', 'acte3b_code.mp4')
SANS = os.path.join(ICI, 'out', 'sans_effet')
J = json.load(open(os.path.join(ICI, 'journal_3b.json')))
W, H = 672, 896


def lire():
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', VID, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    return a


def etiquette(im, txt, pos=(6, 22), sc=0.6):
    cv2.putText(im, txt, pos, 0, sc, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, txt, pos, 0, sc, (255, 255, 255), 1, cv2.LINE_AA)


def planches(F):
    for d in range(0, len(F), 12):
        tu = []
        for i in range(d, d + 12):
            if i < len(F):
                v = cv2.resize(F[i], (224, 299), interpolation=cv2.INTER_AREA)
            else:
                v = np.zeros((299, 224, 3), np.uint8)
            if i < len(F):
                etiquette(v, f'{i:02d}')
            tu.append(v)
        rows = [np.hstack(tu[r * 6:(r + 1) * 6]) for r in range(2)]
        cv2.imwrite(os.path.join(ICI, f'planche_3b_{d:03d}.png'), np.vstack(rows))


def src2out(t, x, y):
    r = J['images'][t]
    s = W / r['rognage_l']
    return (x - (r['cx'] - r['rognage_l'] / 2)) * s, (y - (r['cy'] - r['rognage_l'] * 4 / 3 / 2)) * s


def zoom_seq(F, nom, cx, cy, ts, w=110, h=150, sc=2, src=True):
    tu = []
    for t in ts:
        x, y = src2out(t, cx, cy) if src else (cx, cy)
        x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
        x0 = min(max(x0, 0), W - w)
        y0 = min(max(y0, 0), H - h)
        c = cv2.resize(F[t][y0:y0 + h, x0:x0 + w], None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
        etiquette(c, f'{t:02d}', sc=0.5)
        tu.append(c)
    per = 10
    rows = []
    for r in range(0, len(tu), per):
        row = tu[r:r + per]
        while len(row) < per:
            row.append(np.zeros_like(tu[0]))
        rows.append(np.hstack(row))
    cv2.imwrite(os.path.join(ICI, f'zoom_{nom}.png'), np.vstack(rows))


def courbe(nom, series, titre, ymin=None, ymax=None):
    Wc, Hc, m = 900, 360, 50
    im = np.full((Hc, Wc, 3), 255, np.uint8)
    allv = np.concatenate([np.asarray(v, float) for _, v, _ in series])
    lo = min(allv) if ymin is None else ymin
    hi = max(allv) if ymax is None else ymax
    hi = hi if hi > lo else lo + 1
    n = max(len(v) for _, v, _ in series)
    X = lambda i: int(m + i * (Wc - 2 * m) / max(n - 1, 1))
    Y = lambda v: int(Hc - m - (v - lo) / (hi - lo) * (Hc - 2 * m))
    cv2.line(im, (m, Hc - m), (Wc - m, Hc - m), (0, 0, 0), 1)
    cv2.line(im, (m, m), (m, Hc - m), (0, 0, 0), 1)
    for i in range(0, n, 5):
        cv2.putText(im, str(i), (X(i) - 6, Hc - m + 18), 0, 0.4, (0, 0, 0), 1)
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        cv2.putText(im, f'{v:.3g}', (2, Y(v) + 4), 0, 0.35, (0, 0, 0), 1)
    for j, (lab, v, col) in enumerate(series):
        pts = np.array([[X(i), Y(x)] for i, x in enumerate(v)], np.int32)
        cv2.polylines(im, [pts], False, col, 2, cv2.LINE_AA)
        for p in pts:
            cv2.circle(im, tuple(p), 2, col, -1)
        cv2.putText(im, lab, (m + 10 + 260 * j, 20), 0, 0.5, col, 1, cv2.LINE_AA)
    cv2.putText(im, titre, (m, Hc - 8), 0, 0.45, (60, 60, 60), 1, cv2.LINE_AA)
    cv2.imwrite(os.path.join(ICI, f'courbe_{nom}.png'), im)


def pics(v):
    v = np.asarray(v, float)
    out = []
    for i in range(len(v)):
        vois = [v[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(v)]
        mv = np.mean(vois)
        if mv > 1e-6 and (v[i] > 2 * mv or v[i] < 0.4 * mv):
            out.append((i, round(float(v[i]), 4), round(float(mv), 4)))
    return out


def main():
    F = lire()
    print('images', len(F))
    planches(F)
    G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in F]
    # ---- 1. caméra : prévue (journal) et mesurée (ECC affine sur la moitié haute : lettrage, sans gouttes mobiles)
    zoom = [r['zoom'] for r in J['images']]
    vz = [0.0] + [zoom[i] - zoom[i - 1] for i in range(1, len(zoom))]
    mes_s, mes_tx = [0.0], [0.0]
    for i in range(1, len(G)):
        a = cv2.GaussianBlur(G[i - 1][40:470, 40:630], (0, 0), 1.5)
        b = cv2.GaussianBlur(G[i][40:470, 40:630], (0, 0), 1.5)
        M = np.eye(2, 3, dtype=np.float32)
        _, M = cv2.findTransformECC(a, b, M, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-7), None, 5)
        mes_s.append(float((M[0, 0] + M[1, 1]) / 2 - 1))
        mes_tx.append(float(M[0, 2]))
    courbe('vitesse_poussee', [('prevue (dzoom/image)', vz, (200, 60, 30)),
                               ('mesuree ECC (dzoom/image)', mes_s, (30, 140, 30))],
           'vitesse de la poussee par image (0 a 40) : cloche attendue, aucun pic')
    # vitesse d'un point du bord (px de sortie / image) : coin haut gauche du lettrage
    # ---- 2. DMA consécutive globale + zones
    dma = [0.0] + [float(np.abs(F[i].astype(np.float32) - F[i - 1]).mean()) for i in range(1, len(F))]
    dma_haut = [0.0] + [float(np.abs(G[i][40:470] - G[i - 1][40:470]).mean()) for i in range(1, len(F))]
    courbe('dma', [('DMA globale', dma, (200, 60, 30)), ('DMA lettrage', dma_haut, (30, 30, 200))],
           'difference moyenne absolue entre images consecutives')
    # ---- 3. lettrage : identité avec la source (même caméra, sans effets) et netteté
    ncc, nett, nett_ref = [], [], []
    for t in range(len(F)):
        ref = cv2.cvtColor(cv2.imread(os.path.join(SANS, f'f{t:03d}.png')), cv2.COLOR_BGR2GRAY).astype(np.float32)
        x, y = src2out(t, 110, 520)
        x2, y2 = src2out(t, 760, 590)
        zone = (slice(int(y), int(y2)), slice(int(x), int(x2)))         # ZERO AZÚCAR
        a = cv2.GaussianBlur(G[t][zone], (0, 0), 1.0)
        b = cv2.GaussianBlur(ref[zone], (0, 0), 1.0)
        a, b = a - a.mean(), b - b.mean()
        ncc.append(float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())))
        lap = lambda im: float(cv2.Laplacian(cv2.GaussianBlur(im, (0, 0), 0.8), cv2.CV_32F).var())
        nett.append(lap(G[t][zone]))
        nett_ref.append(lap(ref[zone]))
    courbe('lettrage', [('correlation ZERO AZUCAR vs source', ncc, (30, 30, 200))],
           'correlation du lettrage avec k13 (meme camera, sans effets)', 0.9, 1.0)
    # ---- 4. gros plans
    pile = []
    for t in (0, 8, 16, 20, 24, 32, 40):           # ZERO AZÚCAR, empilé (flou max. à 20)
        x, y = src2out(t, 100, 515)
        x2, y2 = src2out(t, 770, 600)
        c = cv2.resize(F[t][int(y):int(y2), int(x):int(x2)], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
        c = cv2.resize(c, (820, 104))
        etiquette(c, f'{t:02d}', sc=0.5)
        pile.append(c)
    cv2.imwrite(os.path.join(ICI, 'zoom_lettrage_ZERO_AZUCAR.png'), np.vstack(pile))
    tu = []
    for t in (0, 20, 40):                           # Coca-Cola (haut du cadre)
        x, y = src2out(t, 0, 20)
        x2, y2 = src2out(t, 864, 470)
        c = F[t][max(0, int(y)):int(y2), max(0, int(x)):int(x2)]
        c = cv2.resize(c, (440, 300))
        etiquette(c, f'{t:02d}', sc=0.5)
        tu.append(c)
    cv2.imwrite(os.path.join(ICI, 'zoom_lettrage_Coca.png'), np.hstack(tu))
    for nom, x, ys in [('goutte_A', 522, None), ('goutte_B', 709, None), ('goutte_C', 495, None)]:
        g = [r['gouttes'][nom[-1]] for r in J['images']]
        ts = list(range(0, 41))
        # cadre fixe dans la source qui suit la caméra, centré au milieu de la course
        y_mid = (g[0]['y'] + g[-1]['y']) / 2
        hh = int(max(140, (g[-1]['y'] - g[0]['y']) * 0.85 + 110))
        zoom_seq(F, nom, x, y_mid, ts, w=110, h=min(hh, 330), sc=2 if hh <= 200 else 1)
    zoom_seq(F, 'fusion_A_D', 520, 760, list(range(19, 31)), w=120, h=200, sc=2)
    # ---- 5. couleur : canette (pixels jaunes, moitié éclairée), comme pour les plans de référence
    def lab_eclaire(img):
        h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(int)
        m = (h[:, 2] > 110) & (h[:, 1] > 110) & (h[:, 0] >= 12) & (h[:, 0] <= 32)
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).reshape(-1, 3)[m].astype(float)
        sel = lab[lab[:, 0] >= np.median(lab[:, 0])]
        mu = sel.mean(0)
        return dict(L=round(mu[0], 1), teinte=round(float(np.degrees(np.arctan2(mu[2] - 128, mu[1] - 128))), 1),
                    chroma=round(float(np.hypot(mu[1] - 128, mu[2] - 128)), 1),
                    RVB_moyen_image=[round(float(x), 1) for x in img.reshape(-1, 3).mean(0)[::-1]])
    coul = {f'acte3b_code_{t}': lab_eclaire(F[t]) for t in (0, 20, 40)}
    coul['k13_brut'] = lab_eclaire(cv2.imread(os.path.join(PROJ, 'cles', 'k13.png')))
    for n in ('ref_3c_f0', 'ref_2v2_f120'):
        im = cv2.imread(os.path.join(ICI, 'out', n + '.png'))
        coul[n + '_canette'] = lab_eclaire(im[370:750, 120:235])
    # ---- 6. seuils du contrôle qualité (rapport_3b_code.md)
    #  a) grain : écart type de la différence entre deux images successives, zones les plus lisses
    g0 = G[0]
    blocs = []
    for y in range(40, H - 72, 32):
        for x in range(20, W - 52, 32):
            blocs.append((float(g0[y:y + 32, x:x + 32].std()), y, x))
    blocs.sort()
    lisses = blocs[:6]
    # différence brute (inclut le glissement de la texture dû à la caméra) et différence compensée
    # (image précédente recalée par la transformation exacte de la caméra, journal) = scintillement réel
    def aff(t):
        r = J['images'][t]
        sc = W / r['rognage_l']
        return np.array([[sc, 0, -(r['cx'] - r['rognage_l'] / 2) * sc],
                         [0, sc, -(r['cy'] - r['rognage_l'] * 4 / 3 / 2) * sc], [0, 0, 1]])
    grain, grain_brut = [], []
    for i in range(1, len(G)):
        M = (aff(i) @ np.linalg.inv(aff(i - 1)))[:2].astype(np.float32)
        prec = cv2.warpAffine(G[i - 1], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        d = [float((G[i][y:y + 32, x:x + 32] - prec[y:y + 32, x:x + 32]).std()) for _, y, x in lisses]
        db = [float((G[i][y:y + 32, x:x + 32] - G[i - 1][y:y + 32, x:x + 32]).std()) for _, y, x in lisses]
        grain.append(float(np.median(d)))
        grain_brut.append(float(np.median(db)))
    #  b) netteté ZERO AZÚCAR (laplacien après flou de 1 px) relative à l'image 0 ; c) noirs des lettres (3e centile)
    nett1, noirs = [], []
    for t in range(len(F)):
        x, y = src2out(t, 110, 520)
        x2, y2 = src2out(t, 760, 590)
        z = G[t][int(y):int(y2), int(x):int(x2)]
        nett1.append(float(cv2.Laplacian(cv2.GaussianBlur(z, (0, 0), 1.0), cv2.CV_32F).var()))
        noirs.append(float(np.percentile(z, 3)))
    nett1 = [v / nett1[0] for v in nett1]
    seuils = dict(grain_max=round(max(grain), 3), grain_brut_max=round(max(grain_brut), 3),
                  blocs_lisses=[(y, x) for _, y, x in lisses], grain_ok=max(grain) <= 0.8,
                  nettete_min=round(min(nett1), 3), nettete_image_min=int(np.argmin(nett1)),
                  nettete_ok=min(nett1) >= 0.85,
                  noirs_max=round(max(noirs), 1), noirs_image_max=int(np.argmax(noirs)), noirs_ok=max(noirs) <= 14)
    courbe('seuils_qc', [('nettete / image 0', nett1, (30, 30, 200)), ('noirs/14', [v / 14 for v in noirs], (30, 140, 30)),
                         ('grain/0,8', [0.0] + [v / 0.8 for v in grain], (200, 60, 30))],
           'seuils : nettete >= 0,85 ; noirs/14 <= 1 ; grain/0,8 <= 1', 0.0, 1.2)
    res = dict(images=len(F), seuils=seuils, grain=[round(v, 3) for v in grain],
               nettete_rel=[round(v, 3) for v in nett1], noirs=[round(v, 1) for v in noirs], pics_vitesse_prevue=pics(vz[1:]), pics_vitesse_mesuree=pics(mes_s[1:]),
               vitesse_mesuree=[round(x, 5) for x in mes_s], vitesse_prevue=[round(x, 5) for x in vz],
               derive_x_mesuree=[round(x, 3) for x in mes_tx],
               pics_dma=pics(dma[1:]), dma=[round(x, 2) for x in dma],
               lettrage_correlation_min=round(min(ncc), 4), lettrage_correlation=[round(x, 4) for x in ncc],
               nettete_lettrage_rapport=[round(a / b, 3) for a, b in zip(nett, nett_ref)],
               couleur=coul)
    json.dump(res, open(os.path.join(ICI, 'mesures_3b.json'), 'w'), indent=1)
    print('SEUILS', res['seuils'])
    for k in ('pics_vitesse_prevue', 'pics_vitesse_mesuree', 'pics_dma', 'lettrage_correlation_min'):
        print(k, res[k])
    print('netteté (rapport à la source) min', min(res['nettete_lettrage_rapport']), 'images',
          [i for i, x in enumerate(res['nettete_lettrage_rapport']) if x < 0.85])
    print('vitesse mesurée', res['vitesse_mesuree'])
    print('dérive x mesurée', res['derive_x_mesuree'])
    print('dma', res['dma'])
    for k, v in coul.items():
        print(k, v)


if __name__ == '__main__':
    main()
