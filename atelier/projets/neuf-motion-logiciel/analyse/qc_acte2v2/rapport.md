# Contrôle qualité : acte 2 v2 (≈ 3,3 à 8,3 s), LTX-Video, graines 23, 7 et 42

Grille : `cahier_des_charges.md`. Seuil : 9/10 sur chaque critère.
Réglages jugés : `video_ia/spec_acte2v2.json` (k04 à 0 force 1,0 ; k05b 32 / 0,75 ; k06 56 / 0,7 ; k09 80 / 0,55 ; k10 96 / 0,6 ; k10b 104 / 0,7 ; k10c 112 / 0,6 ; k11 120 / 1,0 ; guidance 3,5 ; prompt chronologique et négatif du rapport v1).
Méthode : 121 images par variante (`s23/`, `s7/`, `s42/`, f000 à f120), planches de 12 images (`planche_<graine>_NNN.png`, la dernière `_109-120`), gros plans : entrée de la main (`zoom_main_entree_*_002-017.png`), reprise de la canette (`zoom_main_reprise_*_032-048.png`), visage yeux fermés (`zoom_visage_*_056-088.png`), relevé de tête (`zoom_visage_*_088-120.png`), clés (`cles.png`). Données brutes : `mesures.json`.
DMA = différence moyenne absolue entre deux images (0 à 255), globale et par zone fixe du cadre.

## Mesures clés

| Mesure (seuil) | s23 | s7 | s42 |
|---|---|---|---|
| Transitions > 3 × la moyenne de leurs 4 voisines | **aucune** | **aucune** | **aucune** |
| Buste droit, moyenne 48 à 88 (≥ 0,8) | 0,60 ✗ | 0,74 ✗ | 1,07 ✓ (faussé : particules d'éclaboussure) |
| Plage quasi figée (DMA globale ≤ 0,5) | 58 à 95 (≈ 1,5 s) | 65 à 95 (≈ 1,25 s) | 82 à 95 (≈ 0,5 s) |
| Écart à k04 (0) | 4,6 | 4,6 | 4,6 |
| Écart à k05b (32) (≤ 6) | 12,6 ✗ | 8,5 ✗ | 10,5 ✗ |
| Écart à k06 (56) | 5,9 | 6,1 | 6,8 |
| Écart à k09 (80) / k10 (96) | 5,0 / 5,2 | 4,9 / 5,1 | 5,0 / 5,1 |
| Écart à k10b (104) / k10c (112) (≤ 6) | 9,7 / 9,8 ✗ | 8,8 / 9,5 ✗ | 7,5 / 10,6 ✗ |
| Écart à k11 (120) | 5,8 | 5,6 | 5,7 |
| Raccord avec la dernière image de `acte1v2_s23` | 4,7 | 4,8 | 4,7 |

Lecture : **gros progrès sur la v1** : plus aucune coupe, plus aucun fondu enchaîné, la caméra recule et remonte en continu (DMA globale 5 à 9 de 0 à 52, décroissance régulière jusqu'à 56, rampe régulière 96 → 101). Restent trois défauts de fond, communs aux trois graines : la **main qui entre en bouillie** (≈ 6 images), une **poche figée** autour de k09-k10, et **aucun clignement ni respiration**.

## Variante s7 : REFUSÉ (meilleure des trois)

| Critère | Note | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 6/10 | Aucun pic. Mais main en flou de bougé informe 3 à 8 ; quasi-arrêt 65 à 95 (DMA globale 0,2 à 0,5) puis reprise 96 → 98 (1,2 → 3,6) : le mouvement « s'arrête et repart » |
| 2. Naturel du jeu | 5/10 | Bons points : sourire bouche fermée qui naît 64 à 80, dents qui apparaissent 84 à 88 sans grimace ; relevé de tête progressif 96 à 120, les boucles d'oreilles suivent ; regard caméra à 116-120. Mais : aucun clignement sur 121 images, yeux qui s'ouvrent sans « réveil » (100 à 112, paupières qui glissent), aucune respiration (buste 0,74), sourire dents figé de 88 à 120 (32 images identiques de bouche) |
| 3. Anatomie | 6/10 | Main fondue 3 à 8 (doigts soudés, teinte violette) ; 9 à 30 main nette, bras relié, manchette et bouton visibles ; reprise de la canette 36 à 46 (passage de la prise latérale de k05b à la prise frontale de k06) : doigts qui se recomposent, ongle jaune étiré à 38-40 ; 48 à 120 main stable, bagues épaisses |
| 4. Canette | 6/10 | Forme stable, aucune canette double ni vide ; lettrage déformé (« ZERO AZÚCAR » illisible 12 à 120) mais recollable ; la canette s'incline de 32 à 56 |
| 5. Physique | 5/10 | Citron qui se dissout dans l'éclaboussure 5 à 8 au lieu de sortir du cadre ; gouttes suspendues 48 à 62 |
| 6. Continuité | 8/10 | Raccord acte 1 v2 à 4,7 (de l'ordre d'une transition normale : 0→1 = 8,2) ; identité stable ; k05b, k10b, k10c approchées seulement (8,5 à 9,5) mais sans dommage visible |
| 7. Rendu « vraie pub » | 7/10 | Lumière dorée, netteté bonne de 12 à 120 ; flou baveux 3 à 8 |

## Variante s23 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 5/10 | Aucun pic ; main en bouillie 5 à 11 ; plage figée la plus longue (58 à 95) |
| 2. Naturel du jeu | 4/10 | Corps figé 1,5 s (buste 0,60) ; même relevé de tête que s7 ; aucun clignement |
| 3. Anatomie | 5/10 | Main en tache 5 à 11, doigts translucides 12 à 16 ; reprise 36 à 41 avec doigts fondus (39 : traînée jaune) |
| 4. Canette | 5/10 | Stable mais rebord écrasé 18 à 30 |
| 5. Physique | 3/10 | Citron transformé en maillage translucide 8 à 17 |
| 6. Continuité | 7/10 | Écart à k05b 12,6 : la prise de main de k05b n'est jamais atteinte |
| 7. Rendu | 6/10 | Bavures 5 à 17 |

## Variante s42 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 5/10 | Aucun pic ; main en bouillie 6 à 10 ; un peu plus de vie 56 à 80 (DMA ≈ 2) mais due aux particules |
| 2. Naturel du jeu | 5/10 | Comme s7, avec un buste un peu moins figé ; aucun clignement |
| 3. Anatomie | 4/10 | Main nette dès 11 (la plus propre à l'entrée) mais canette et main dédoublées en transparence 39 à 42 |
| 4. Canette | 3/10 | Le citron reste jusqu'à 29 puis **fond dans le haut de la canette** 27 à 31 ; canette fantôme 40 à 41 |
| 5. Physique | 2/10 | Citron qui se liquéfie, débris d'éclaboussure qui grouillent en bas à gauche 60 à 71 |
| 6. Continuité | 7/10 | Écart k05b 10,5 |
| 7. Rendu | 5/10 | Fantômes 37 à 47, particules 60 à 71 |

## Verdict
**REFUSÉ pour les trois** (aucune n'atteint 9 sur tous les critères). **Meilleure variante : s7.** Elle est proche d'un plan exploitable après traitement en code, sauf l'entrée de la main et la poche figée.

## Plages réutilisables
- **s7 9 à 64** : recul de caméra continu, main nette et reliée au bras, reprise de canette lisible (à surveiller 38-40). Meilleure matière de l'acte.
- **s7 64 à 120** : naissance du sourire et relevé de tête, réutilisable si on accepte la poche lente 65 à 95 (ou si on la raccourcit, voir plus bas).
- s42 11 à 26 : entrée de main la plus nette (mais citron encore présent : inutilisable en dehors de ce passage).
- s23 et s42 56 à 120 : quasi identiques à s7 (les clés dominent), sans avantage.
- **À jeter partout** : 0 à 8 (s7), 0 à 16 (s23), 0 à 10 et 27 à 47 (s42).

## Montage entre variantes
**Déconseillé.** L'écart entre variantes à la même image n'est jamais inférieur à 4,4 (minimum vers 80 et 92-96), soit 10 fois la DMA locale de la zone calme (0,3 à 0,5) : une couture se verrait comme un saut. Aucun gain non plus : les trois sont presque identiques après 56, et s7 est la meilleure avant.
Seul montage interne raisonnable : **raccourcir la poche figée de s7** en retirant des images une sur trois entre 66 et 94 (≈ 10 images), ce qui ramène la vitesse du visage au niveau de ses voisines sans saut (DMA par image 0,3 → ≈ 0,5). La pub perd ≈ 0,4 s : à compenser ailleurs ou à accepter.

## Recollage du lettrage (`canette_label.py`)
Rien ne l'empêche dans s7 : une seule canette, silhouette correcte sur les 121 images. Il faut : un suivi par homographie à 4 points (la canette s'incline et recule de 0 à 56, puis bouge légèrement 96 à 120) ; un masque des doigts (prise latérale 9 à 36, puis index et majeur devant « SABORES » et la pastille dès 44) ; et arrêter le masque sous le rebord tant que le jus passe (0 à 8).

## Causes probables
1. **Entrée de la main en 6 images** : k04 (pas de main) à 0 et k05b (main qui tient) à 32, mais le modèle fait apparaître la main d'un coup au début ; sans clé intermédiaire (k05, main qui arrive), il la « jette » en flou.
2. **Changement de prise k05b → k06 en 24 images** (prise latérale → prise frontale) sans intermédiaire de prise : doigts qui se recomposent 36 à 46.
3. **Poche figée** : k06 (56), k09 (80) et k10 (96) ont le même cadrage et le même buste ; même à 0,55 et 0,6, le modèle n'a rien à interpoler et se repose sur le visage.
4. **k10, k10b, k10c, k11 en 24 images** : le sourire dents de k10 arrive trop tôt (88) et reste figé jusqu'à 120 ; k10b et k10c ne sont qu'approchées (≈ 9).
5. Clignement : le prompt le demande, mais aucune clé ne le porte ; LTX ne l'invente pas sous de fortes contraintes.

## Corrections pour la génération suivante
Aucune nouvelle image à demander : toutes les clés citées existent et sont validées (k05 v2 validée, MEMOIRE l. 703).

| Image | Clé | Force | Rôle |
|---|---|---|---|
| 0 | k04 | 1,0 | raccord acte 1 |
| 24 | **k05** | 0,7 | la main arrive (1 s au lieu de 6 images) |
| 40 | k05b | 0,7 | elle tient la canette |
| 56 | k05d | 0,6 | recul, prise encore latérale |
| 72 | k06 | 0,7 | prise frontale, tête baissée (16 images pour changer de prise) |
| 88 | k09 | 0,5 | sourire yeux fermés |
| 104 | k10b | 0,65 | tête relevée, yeux ouverts, sourire dents |
| 120 | k11 | 1,0 | fin |

- k10 et k10c retirés : le sourire dents naît **pendant** le relevé de tête (88 → 104) au lieu d'être figé 32 images ; la poche k06/k09/k10 disparaît.
- Graines : **7** (garder), plus 2 nouvelles (13 et 31) ; guidance 3,5 ; 40 étapes.
- Ajouter au prompt, à la place de la phrase sur la main : « at the very start her right hand, attached to her arm in the blazer sleeve, slowly rises from the bottom right edge over one full second, fully sharp and opaque, and closes around the can ; the halved lemon lifts out of frame at the top before the hand arrives ». Ajouter en fin de phrase sur le regard : « she blinks once, softly, right after opening her eyes ».
- Négatif à ajouter : `motion blur on hand, smeared hand, purple smear, lemon merging into can, liquid lemon, particles, debris`.
- Critères d'acceptation automatiques inchangés (pas de pic > 3×, buste ≥ 0,8 sur 56 à 88, écart aux clés ≤ 6) + aucune image entre 0 et 32 où la zone main dépasse 3 fois sa moyenne sur 8 images (flou d'entrée).

### Plan B si l'entrée de la main reste en bouillie
Faire l'entrée de la main à la fin de l'acte 1 (k04 → k05, la main y a 48 images d'après le rapport de l'acte 1) et commencer l'acte 2 sur **k05 à 0 (1,0)**, puis k05b 24, k05d 48, k06 64, k09 88, k10b 104, k11 120 (mêmes forces). L'acte 2 ne contient plus aucune apparition, seulement des mouvements.

### À faire en code
- **Clignement** : si le rendu suivant n'en a toujours pas, poser un clignement en code vers 108-112 (fermeture 3 images, réouverture 4 images) en déformant les paupières à partir des images 56-60 (yeux fermés de la même actrice), recalées sur le visage par suivi de points.
- **Respiration** : déformation douce du buste et des revers (2 à 4 px, période ≈ 3,5 s) sur 48 à 100, hors canette et hors main.
- **Lettrage** : `canette_label.py` avec homographie et masque des doigts (voir plus haut).
- **Gouttes** : effacer les gouttes suspendues 48 à 62, poser des gouttes qui tombent et 2 ou 3 gouttes de condensation qui glissent.
- **Raccord** : à la jonction avec `acte1v2_s23`, ne garder qu'une des deux images « k04 » (la dernière de l'acte 1 ou f000 de l'acte 2), sinon micro-arrêt.
