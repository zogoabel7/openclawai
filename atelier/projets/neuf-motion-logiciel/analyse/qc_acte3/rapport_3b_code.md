# Contrôle qualité : macro 3b fabriqué en code (`macro_3b.py` → `video_ia/rendus/acte3b_code.mp4`)

Grille : `cahier_des_charges.md` (seuil 9 partout). 672×896, 41 images, 24 i/s, construit uniquement depuis `cles/k13.png`.
Images : `s0_3bcode/f000…f040` (ignoré par git). Planches `planche_s0_3bcode_*.png` ; gros plans en images consécutives : `zoom_gouttes_3bcode_02-21.png`, `zoom_gouttes_3bcode_22-40.png`, `zoom_goutteA_3bcode_14-27.png`, `zoom_goutteA_3bcode_28-40.png`, `zoom_fusion_3bcode_17-23.png`, `zoom_chemins_3bcode.png`, `zoom_lettrage_3bcode.png`. Mesures : `mesures_s0_3bcode.json`, `flux_s0_3bcode.json`, journal du script `video_ia/macro_test/journal_3b.json`.

## Verdict : REFUSÉ, mais proche (7/10 environ). Corrections simples, toutes dans `macro_3b.py`

C'est de loin le meilleur 3b : le lettrage est exact sur les 41 images, ce qu'aucune variante LTX n'a tenu. Il reste trois signatures d'« effet de code » visibles en mouvement : un grain qui fourmille beaucoup plus que les plans voisins, un voile laiteux au passage du reflet et des gouttes qui glissent comme des autocollants rigides, avec une fusion qui « saute ».

| Critère | Note | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 9/10 | Poussée en cloche impeccable : divergence 0,7 → 2,2 ‰ → 0,7 ‰ par image, sans pic ni arrêt ; flux ≤ 0,9 px/i. Aucune coupe, aucun fondu. Seule réserve : la goutte A passe à vitesse constante (8,2 px source par image) de 24 à 40, trop régulière. |
| 2. Crédibilité d'une vraie prise macro | 6/10 | En 1,7 s, cinq effets se superposent : poussée, dérive, reflet, respiration de mise au point et 4 gouttes. Ça se lit comme du motion design. Les gouttes sont des sprites rigides : même forme et même point brillant de 4 à 40, à peine étirées. |
| 4. Lettrage | 8/10 | **Exact sur toutes les images** (Coca-Cola, ZERO AZÚCAR avec accent, aucune lettre qui bouge). Mais il s'adoucit et grisaille de 16 à 24. Netteté (laplacien après un flou de 1 px pour neutraliser le grain) : 93 à 14, **67 à 20**, 81 à 24, puis 95. Noirs des lettres (3e centile) : 10 à 0, **25 à 20**, 10 à 30. La respiration de mise au point (maximum à 20) coïncide avec le maximum du voile du reflet (luminance moyenne +7 de 14 à 26). |
| 5. Physique des gouttes | 6/10 | Départ progressif bon (A : 0,3 → 7 px/i de 5 à 20). Mais : **fusion A+D qui saute entre 20 et 21** (D disparaît en 2 images, A grossit seulement de 10 %, sans gonflement ni étalement) ; les micro-gouttes sur le trajet de A disparaissent d'un coup (14 à 16) ; **chemin essuyé plus clair et lisse**, deux fois plus large que la traîne, lisible comme une bande pâle de 25 à 40 ; aucun arrêt-redémarrage (une vraie goutte de condensation avance par à-coups) ; le point brillant de A ne bouge pas quand le reflet passe. Bon point : le filet de B qui s'allonge derrière elle est crédible. |
| 6. Continuité avec 3a et 3c | 7/10 | Teinte de la canette proche (≈ 78° contre 76° en 3a s23, même chroma ≈ 68), donc l'étalonnage est bon. Mais **le grain est 8 à 16 fois plus fort que dans les plans voisins** : écart type de la différence entre deux images successives dans une zone lisse = **5,8** (3b code) contre 0,69 (3b LTX) et 0,36 (3c s23). Au montage, le macro « grouille » entre deux plans propres. |
| 7. Rendu « vraie pub » | 6/10 | Matière superbe de 0 à 12 et de 30 à 40. Défauts : fourmillement du grain partout, voile laiteux de 14 à 28 (le lobe large du reflet éclaircit toute la canette au lieu d'un trait spéculaire), bande pâle du chemin de 25 à 40. |

Défauts admis par l'agent, confirmés : pop de la fusion 20-21, voile sur ZERO 16-22, lettrage plus doux 17-24, chemin essuyé clair 25-40.
Défaut non annoncé, le plus gênant au montage : **le grain**.

## Corrections précises (`macro_3b.py`)

1. **Grain** (`optique`) : `fr + (2.6 * n + 0.6 * nc) * poids` → `fr + (0.55 * n + 0.12 * nc) * poids`, cible : écart type de la différence entre deux images ≤ 0,8 dans une zone lisse. Mieux encore : ne pas mettre de grain ici et appliquer le **même grain sur tout le montage** à l'assemblage final.
2. **Reflet** (`reflet`) pour un trait spéculaire, pas un voile :
   - lobe large `0.30 * exp(-0.5*(d/(3.2*sig))**2)` → `0.06 * …` ;
   - largeur `sig = 62.0*cos(th) + 8.0` → `30.0*cos(th) + 6.0` ;
   - `force = 0.13 * …` → `0.10 * …` ;
   - effet concentré sur le relief : `k3 = k[...,None] * (1.0 + 2.2*det)` → `k[...,None] * (0.35 + 2.6*det[...,None])` (les gouttes et les arêtes s'allument, le fond plat beaucoup moins) ;
   - `np.clip(k3, 0, 0.6)` → `0.45`.
3. **Respiration de mise au point** (`flou_mise_au_point`) : amplitude 0,6 → **0,3 px**, et la décaler hors du passage du reflet : fenêtre `(t - 8)/24` → `(t - 24)/16` (maximum vers 32). Ou la supprimer : la poussée suffit à faire « vivant ».
4. **Fusion A+D** : `lisse(A.t_fusion, A.t_fusion + 2.0, t)` → `+ 6.0` (D aspirée en 6 images) ; échelle `1.0 + 0.10 * lisse(t_fusion, t_fusion + 3, t)` → `1.0 + 0.18 * lisse(t_fusion, t_fusion + 6, t)` ; et pendant ces 6 images, élargir A de 15 % (multiplier `sxs` par `1 + 0.15*sin(pi*k)`) pour un étalement au contact. Solution plus sûre : `fusion=None` pour A, et D reste en place (A passe à côté en x = 522, D à 518 : décaler D ou A de 30 px).
5. **Vitesse par à-coups** (`Goutte.preparer`) : moduler `vv` avec deux hésitations, par exemple `vv *= 1 - 0.65*exp(-((u - 9)/1.5)**2) - 0.55*exp(-((u - 24)/1.5)**2)` pour A (décalages différents pour B et C), et `vmax` A 7,0 → 6,0 pour éviter le plateau constant de 8,2.
6. **Chemin essuyé** (`appliquer_gouttes`) :
   - largeur `lg = g.demi_l * 0.55` → `0.38` ;
   - rendre la surface essuyée à la luminance locale : `propre` est une médiane, plus claire que la surface (les ombres des micro-gouttes disparaissent). Appliquer un gain local `propre_tex *= blur(src, 25) / blur(propre, 25)` (≈ 0,96 à 0,98) ;
   - `SECHE = 18` → `10`, et un cœur du filet un peu plus brillant (`10.0 *` → `14.0 *`) : on doit lire une traînée d'eau fine, pas une bande pâle.
7. **Micro-gouttes absorbées** : au lieu de les effacer d'un coup par le chemin, faire monter l'alpha du chemin en 2 images devant la goutte (`sy` avec `y_bas + 6` et une rampe de 6 px).
8. **Point brillant des gouttes** : décaler le reflet spéculaire de chaque goutte de quelques pixels en x selon `th` du reflet (±3 px source), pour qu'il suive la lumière qui balaie.
9. Optionnel : réduire à 3 gouttes en mouvement (supprimer E, presque immobile à 1,8 px/i) pour alléger la lecture.

Après correction, contrôles à refaire : écart type temporel du grain ≤ 0,8 ; netteté de ZERO AZÚCAR ≥ 85 % de celle de l'image 0 sur toutes les images ; 3e centile des lettres ≤ 14 ; aucune goutte qui apparaît ou disparaît en moins de 5 images ; image par image de 16 à 24 et de 25 à 40.
