# Contrôle qualité : acte 3 (fin de la pub), LTX-Video, graines 23 et 7

Grille : `cahier_des_charges.md`. Seuil : 9/10 sur chaque critère. Réglages : `video_ia/spec_acte3.json`.
Méthode : toutes les images extraites (`s23_3a/`, `s7_3a/`, `s23_3b/`, `s7_3b/`, `s23_3c/`, `s7_3c/`, f000…, ignorés par git), planches de 12 images (`planche_<variante>_NNN.png`), gros plans visage, yeux, bouche et dents, main, canette, lettrage, gouttes (`zoom_*.png`), comparaison aux clés (`compare_cles.png`, `cles_acte3.png`).
Mesures : DMA (différence moyenne absolue 0 à 255) entre images consécutives, globale et par zone fixe (`mesures_*.json`) ; flux optique Farneback médian par zone en px/image et divergence (zoom) (`flux_*.json`) ; écart à chaque clé, image par image ; détection automatique des pics (> 2 × la moyenne des 4 voisines) et des arrêts (< 0,4 ×).

## Résumé

| Plan | Variante | Fluidité | Jeu (vie) | Anatomie | Canette | Physique | Continuité | Rendu | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 3a | s23 | 4 | 5 | 5 | 4 | 6 | 7 | 6 | REFUSÉ |
| 3a | s7 | 5 | 4 | 5 | 5 | 6 | 7 | 6 | REFUSÉ |
| 3b | s23 | 5 | 3 (plan figé) | s.o. | 5 | 3 | 6 | 6 | REFUSÉ |
| 3b | s7 | 4 | 4 | s.o. | **1** | 3 | 5 | 4 | REFUSÉ |
| 3c | s23 | 7 | 6 | 7 | 5 | 7 | 6 | 7 | REFUSÉ |
| 3c | s7 | 5 | 5 | 6 | **1** | 4 | 6 | 4 | REFUSÉ |

Aucune variante n'est validée. Meilleure matière : **3a s23** (seul vrai rire), **3b s23 0 à 23**, **3c s23 0 à 36**.

## Mesures clés

| Mesure | s23_3a | s7_3a | s23_3b | s7_3b | s23_3c | s7_3c |
|---|---|---|---|---|---|---|
| Écart à la clé de départ (image 0) | k11 4,2 | k11 4,2 | k13 5,3 | k13 5,9 | k15 3,7 | k15 3,7 |
| Écart à k14 (image 32) | 7,0 (min. à 32) | 7,8 (min. à 33) | | | | |
| Écart final à la clé | k11 28 / k14 21,6 | k14 27,3 | k13 19,3 | k13 21,5 | k15 39,0 | k15 35,0 |
| DMA globale (min. à max.) | 2,7 à 9,3 | 2,7 à 10,0 | 0,4 à 2,9 | 1,3 à 5,5 | 1,8 à 10,2 | 1,8 à 9,4 |
| Flux main / canette | 0,1 (6→7) puis **8,5 px/i** (8→9) : départ sec | dents de scie 2,2 / 4,5 / 4,8 / 4,2 / 2,3 / 5,5 / 5,4 / 1,8 (5→13) | ≤ 0,5 px/i partout | | cloche propre 0,4 → 7,2 → 0,5 (0 à 32) | 10,4 px/i (22→23), flou |
| Flux tête | figée 36→41 (0,1 à 0,4) puis 2,7 (42→43) | arrêt 0,1 (8→9) entre 2,9 et 2,5 | | | 0,0 de 37 à 47 | |
| Épaule gauche (flux) | ≈ 0 sauf 42-51 (≤ 1,1) | ≈ 0 (sauf 1 à 4) | | | ≈ 0 après 10 | ≤ 0,8 |
| Zoom (divergence) | | | ≈ 0 : **aucune poussée** | négatif : **recul** au lieu de poussée | ≈ 0 : travelling latéral (canette +86 px, tête +45 px) | |
| Couleur moyenne RVB (début) | 192/119/11 | 192/119/11 | **176/125/9** | 177/126/9 | 193/117/11 | 194/117/11 → **184/111/11** à la fin |

## Plan 3a (57 images, k11 à 0, k14 à 32)

### s23_3a : REFUSÉ

| Critère | Note | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 4/10 | Plan quasi figé 0 à 6, puis départ sans accélération de la main et de la canette (0,1 → 5,8 → 8,5 px/i, 6→9), mouvement rapide avec flou de bougé 7 à 16, freinage brusque 16→18 (4,0 → 1,2 → 0,3). Tête figée 36 à 41 puis coup de tête 42 à 45 (2,7 à 2,9 px/i) avec flou 44 à 48. Pas de pic global > 2 × (pas de coupe ni de fondu). |
| 2. Naturel du jeu | 5/10 | Seule variante qui rit vraiment : la bouche s'ouvre 37 à 44, la tête part en arrière 42 à 50. Mais c'est un grand éclat de rire bouche grande ouverte (44 à 48) et non le « petit rire » demandé ; il se termine tête renversée, de trois quarts, yeux fermés (48 à 56) ; épaules immobiles (flux ≈ 0) ; aucun clignement net (yeux plissés en permanence) ; la canette ne se rapproche pas (elle recule : −19 px x, −23 px y). |
| 3. Anatomie | 5/10 | Main propre (4 doigts devant, ongles jaunes, bagues) mais bagues brouillées 8 à 10 (flou). **Dérive d'identité 48 à 56** : visage plus large, **tache grise sur le sourcil gauche 50 à 56**, **boucles d'oreilles devenues des disques pleins** 50 à 56, langue en avant 52 à 56. Haut du crâne coupé par le cadre 46 à 56. |
| 4. Canette | 4/10 | Forme stable. « ZERO AZÚCAR » lisible 0 à 6 seulement, puis brouillé (« ZERO AZÚLAO », lettres qui changent) de 8 à 56 ; « Limón » et « SABORES » illisibles partout. |
| 5. Physique | 6/10 | Gouttes en suspension de k11 (à gauche de la canette) qui s'effacent 0 à 3 au lieu de tomber ; boucles d'oreilles qui suivent bien le rire 39 à 47. |
| 6. Continuité | 7/10 | Image 0 = k11 (4,2) ; k14 atteinte à 32 (7,0). Aucune clé après 32 : 24 images libres qui dérivent (écart à k14 jusqu'à 21,7). |
| 7. Rendu « vraie pub » | 6/10 | Lumière dorée et netteté bonnes 17 à 40 ; flou de bougé 7 à 16 et 44 à 48 ; tache grise et cadrage qui coupe la tête en fin de plan. |

### s7_3a : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 5/10 | Pas de coupe ni de fondu, mais une tête qui s'arrête net 8→9 (0,1 px/i entre 2,9 et 2,5) ; main en dents de scie 5 à 13 ; flou de bougé du visage 40. |
| 2. Naturel du jeu | 4/10 | **Contresens** : au lieu de rire, le sourire s'éteint 5 à 14 (bouche fermée, yeux fermés, tête baissée) puis revient 15 à 20 : aller-retour d'expression, pas de rire. Ensuite bon sourire 18 à 39 (k14), puis tête penchée sur le côté, yeux fermés, de 40 à 56 (joli, mais pose tenue). Épaules immobiles, pas de clignement net (yeux fermés environ 60 % du plan). |
| 3. Anatomie | 5/10 | **Bouche en bouillie 6 à 12** (dents fondues dans la lèvre, langue indistincte) ; visage différent de k11 pendant 8 à 12 ; main stable 16 à 56, bagues correctes. |
| 4. Canette | 5/10 | Lettrage un peu plus stable que s23 mais « ZERO AZÚCAR » devient « ZERO AZÚCID » 12 à 56 ; Limón et SABORES illisibles. Canette rigide. |
| 5. Physique | 6/10 | Mêmes gouttes de k11 qui s'effacent 0 à 3. |
| 6. Continuité | 7/10 | k11 4,2 à 0 ; k14 7,8 à 33. |
| 7. Rendu | 6/10 | Correct 16 à 39 ; flou 6 à 12 et 40. |

## Plan 3b (41 images, macro k13 à 0)

### s23_3b : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 5/10 | Aucune saccade, mais **plan quasi figé** : flux ≤ 0,5 px/i, divergence ≈ 0 : **aucune poussée de caméra** ; scintillement léger 8 à 10, 18 à 20, 24 à 28 (pic sur « ZERO AZÚCAR » 19→20 : 4,2 contre 2,0 autour). |
| 2. Vie du plan | 3/10 | Les gouttes ne glissent pas ; aucun reflet qui balaie. |
| 4. Canette (lettrage) | 5/10 | Net et exact 0 à 23 (Coca-Cola, ZERO AZÚCAR avec accent). Puis le « c » de « Coca » se déforme 24 à 40, l'encre bave dans les gouttes 30 à 40, **l'accent du Ú s'efface 34 à 40 (« AZUCAR »)**. Inacceptable sans recollage. |
| 5. Physique | 3/10 | La grosse goutte de droite reste immobile 40 images ; les gouttes de gauche fondent en traînées brunes sales (10, 20, 30 à 40) au lieu de glisser. |
| 6. Continuité | 6/10 | Image 0 = k13 (5,3), écart qui dérive jusqu'à 19,3. **Couleur plus orangée et plus sombre que 3a et 3c** (R 176 contre 192, comme k13) : il faut l'étalonner. Le cadrage de k13 ne montre ni SABORES ni Limón (choix de la clé, déjà validé). |
| 7. Rendu | 6/10 | Très belle matière 0 à 20 ; traînées brunes 20 à 40. |

### s7_3b : REFUSÉ (défaut rédhibitoire)

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 4/10 | Dents de scie (globale 4,7 / 4,5 / 4,5 / 4,0 / 2,4 / 2,2 / 3,5 / 4,2…), arrêt 14→15 (1,3 contre 4,5 autour) ; la caméra **recule** (divergence négative) au lieu d'avancer. |
| 2. Vie du plan | 4/10 | Mouvement, mais c'est la texture qui bouge, pas les gouttes. |
| 4. Canette (lettrage) | **1/10** | **Le A d'AZÚCAR fond en goutte d'encre noire à partir de 14** (« ZERO ▲ZÚCAR » de 14 à 40). |
| 5. Physique | 3/10 | Les grosses gouttes disparaissent ; la surface devient un film mouillé flou 15 à 40. |
| 6. Continuité | 5/10 | Écart à k13 jusqu'à 21,5 ; même couleur orangée que s23. |
| 7. Rendu | 4/10 | Texture qui grouille, bruit d'IA. |

## Plan 3c (49 images, k15 à 0)

### s23_3c : REFUSÉ (le plus proche du but)

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 7/10 | **Meilleure courbe de vitesse des six variantes** : cloche régulière 0 à 32 (DMA 1,8 → 10,2 → 2,2, flux 0,4 → 7,2 → 0,5), aucun pic ni arrêt. Mais c'est un **travelling latéral** (canette +86 px, tête +45 px vers la droite) et non la lente poussée demandée ; tête immobile en position 37 à 47 (flux 0,0), seuls les yeux et la bouche bougent. |
| 2. Naturel du jeu | 6/10 | Clignement lent et crédible 6 à 12 ; le sourire s'élargit 12 à 28 (lèvres fermées → dents) : bon. Mais épaules et buste presque immobiles (≤ 0,7 px/i) ; **elle baisse les yeux et les ferme 38 à 48** : le plan final ne finit pas en regard caméra. |
| 3. Anatomie | 7/10 | Main stable (4 doigts, ongles jaunes, bagues visibles à 0 et 48), dents correctes, visage stable ; traits un peu allongés 40 à 48. |
| 4. Canette | 5/10 | Rigide, translation douce ; lettrage brouillé dès 8 (« ZERO AZÚCAD », Limón illisible). Recollage possible (voir plus bas). |
| 5. Physique | 7/10 | Gouttes en suspension de k15 qui s'effacent 0 à 10 ; rien d'aberrant ensuite. |
| 6. Continuité | 6/10 | Image 0 = k15 (3,7). Écart final 39 : le sujet glisse vers la droite et **envahit la zone droite propre de k15** prévue pour le texte ; vignette sombre qui apparaît en bas à gauche à partir de 12. |
| 7. Rendu | 7/10 | Lumière dorée, netteté bonnes ; vignette parasite. |

### s7_3c : REFUSÉ (défaut rédhibitoire)

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 5/10 | Dents de scie 0 à 16, arrêt de bouche 4→5 ; la canette monte vite 19 à 25 (10,4 px/i) avec flou de bougé 22 à 24. |
| 2. Naturel du jeu | 5/10 | Regard caméra tenu, clignement 20 à 24 ; mais **la canette masque la bouche 36 à 48** : le sourire disparaît du plan final. |
| 3. Anatomie | 6/10 | Main correcte ; un bouton de veste surgit à partir de 24. |
| 4. Canette | **1/10** | **Canette froissée, cabossée, lettrage qui fond en reflets argentés 36 à 48** ; flou 22 à 25. |
| 5. Physique | 4/10 | Métal qui se déforme. |
| 6. Continuité | 6/10 | k15 à 0 ; image qui s'assombrit (R 194 → 184). |
| 7. Rendu | 4/10 | Canette abîmée en gros plan sur le plan final. |

## Plages réutilisables (matière, pas plan final)
- **s23_3a 17 à 45** (29 images, 1,2 s) : sourire stable puis naissance du rire, vitesse régulière, identité intacte (s'arrêter avant le flou de 46 et la dérive de 48). Lettrage à recoller.
- s7_3a 16 à 39 : grand sourire conforme à k14, regard vivant, main stable (pas de rire).
- **s23_3b 0 à 23** (1 s) : macro net, lettrage exact, matière superbe, mais presque immobile : la poussée de caméra et les gouttes qui glissent sont à faire en code.
- s7_3b 0 à 13 : lettrage exact (avant la fonte du A), avec un léger mouvement, mais en dents de scie.
- **s23_3c 0 à 36** (1,5 s) : clignement, sourire qui s'élargit, regard caméra, courbe de vitesse propre. Meilleur candidat de plan final.
- s7_3c 0 à 18 : regard caméra, à peine de mouvement.
- **Rien de récupérable** : s23_3a 46 à 56, s7_3a 5 à 14, s23_3b 24 à 40, s7_3b 14 à 40, s23_3c 38 à 48 (yeux baissés) en plan final, s7_3c 19 à 48.

## Recollage du lettrage (`canette_label.py`) : ce qui bloque
1. s23_3a 7 à 16 et 44 à 48, s7_3c 22 à 25 : forte vitesse et flou de bougé ; un lettrage net sur une canette floue se verrait : appliquer le même flou directionnel (vecteur de flux de la canette) au lettrage recollé.
2. s7_3c 36 à 48 : canette déformée et cabossée : **aucun recollage possible**.
3. Partout : l'index et le majeur passent devant SABORES et la pastille rouge : masque des doigts image par image obligatoire.
4. s23_3c : translation douce de 86 px et légère rotation : suivi par homographie à 4 points, sans difficulté.
5. 3b : pas de recollage prévu, donc les variantes sont refusées telles quelles. Remarque : s23_3b est quasi fixe (flux ≤ 0,5 px/i) ; si l'utilisateur l'accepte, poser le calque des lettres noires de k13 serait trivial et réparerait 24 à 40.

## Causes probables
1. **3a : une seule clé (k14 à 32, force 0,6) et 24 images libres à la fin** : le modèle pousse le « laugh » jusqu'à l'éclat, renverse la tête et fait dériver l'identité (48 à 56). Le prompt « head tilts back » est pris au pied de la lettre.
2. **3a s7 : « smile grows into a laugh »** sans ordre temporel : la graine 7 fait l'inverse (le sourire retombe puis revient).
3. **3b : une clé de départ seule, 41 images, et un prompt qui demande des gouttes qui « merge and slide »** : le modèle fait fondre les gouttes, et parfois les lettres avec elles (A de s7, c et Ú de s23). LTX ne sait pas tenir un lettrage en macro au-delà de ≈ 1 s.
4. **3c : pas de clé de fin** : dérive du cadrage (travelling latéral s23) ou geste non demandé (s7 lève la canette devant la bouche : « holds the can near her face » interprété comme « porte la canette à la bouche »).
5. Gouttes en suspension présentes dans k11 et k15 : elles disparaissent en 3 à 10 images (pop).

## Corrections pour la génération suivante

### 3a (graine 23 en priorité, puis 7 ; 49 images, 24 i/s, 40 étapes, guidance 3,5)
| Image | Clé | Force |
|---|---|---|
| 0 | k11 | 1,0 |
| 24 | k14 | 0,55 |
| 48 | k15 | 0,8 (retour à une pose de face, regard caméra : empêche le renversement de tête et la dérive) |

Retirer les gouttes en suspension de k11 et k15 avant de les envoyer (retouche) ou les accepter comme plaques à effacer en code.

Prompt :
> High-end beverage commercial, real 35mm photograph in motion, vertical shot, one continuous take with no cuts, locked-off camera. A Black woman with very short cropped hair, gold hoop earrings and an oversized mustard-yellow blazer holds a cold yellow Coca-Cola Zero Azucar Limon can in her right hand, yellow nail polish and thick gold rings, against a seamless warm yellow studio wall. She looks into the lens with a wide smile. First she breathes in, her shoulders rise slightly. Then a short, soft, genuine laugh escapes her: her lips part a little more, her cheeks lift, her shoulders bounce lightly twice, her head tilts back only a few degrees and comes straight forward again, her gold hoops swing. Her eyes stay open, she blinks once and looks back into the lens. At the same time she brings the can slightly closer to the camera, her forearm and blazer sleeve moving with it. The can stays rigid, upright and sharp. Warm golden key light, crisp focus, natural real-time motion, subtle film grain.

Négatif à ajouter : `head thrown back, eyes closed, wide open mouth, tongue, screaming, cropped head, out of frame, grey makeup, flat disc earrings, motion blur, smile fading, sad, neutral face`.

### 3b : ne plus le confier à LTX seul
- **Recommandé, en code** : partir de k13 (864×1152, plus défini que la vidéo) : poussée lente 100 → 106 % sur 41 images avec accélération douce, léger balayage de reflet (dégradé additif qui traverse la canette en 1,5 s), 3 ou 4 gouttes qui glissent avec gravité (sprites avec traînée humide, accélération 0 → 6 px/i, fusion), « respiration » de mise au point très légère (flou 0 → 0,6 px → 0). Le lettrage reste celui de k13, donc exact. Ou Blender (canette 3D, gouttes en particules) si Colab est disponible.
- À défaut, LTX : 33 images (pas 41), k13 à 0 (1,0) et k13 à 32 (0,7) pour ancrer le lettrage, poussée faite en code. Graine 23. Prompt : `Extreme macro of a cold yellow Coca-Cola can, the printed black logo and the words ZERO AZÚCAR stay perfectly fixed, printed on the metal, never moving. Only a few water droplets slide straight down with gravity, leaving thin wet trails, a soft light glint passes across the metal. Static camera. Warm golden studio light, photorealistic macro, crisp focus.` Négatif : `melting letters, dripping ink, letters turning into drops, missing accent, distorted logo, brown streaks, dirty smears, blurry film of water, camera pull back`.
- Dans tous les cas : **étalonner 3b sur 3a et 3c** (R +16, G −6, ou correspondance d'histogramme sur k11), même grain.

### 3c (graine 23 ; 49 images)
| Image | Clé | Force |
|---|---|---|
| 0 | k15 | 1,0 |
| 48 | k15 | 0,75 (même pose : l'animation reste entre les deux, regard caméra à la fin, cadrage tenu) |

Prompt : remplacer « She holds the can near her face » par « She holds the can steady at chest height, beside her face, never in front of her mouth » ; remplacer « Very slow camera push-in » par « Locked-off camera, no pan » (la poussée se fait en code, 100 → 104 %) ; ajouter : « She blinks once, then her eyes come back to the lens and stay there until the end. »
Négatif à ajouter : `camera pan, lateral drift, can covering mouth, can in front of face, crushed can, dented can, crumpled metal, eyes looking down, eyes closed at the end, vignette`.
Si la nouvelle génération n'est pas meilleure : utiliser **s23_3c 0 à 36** + poussée lente en code + recollage du lettrage, en compensant la dérive latérale par un recadrage qui suit le visage (marge disponible si la sortie finale est recadrée).

### À faire en code (quelle que soit la variante)
- Recollage du lettrage 3a et 3c avec homographie, masque des doigts et flou directionnel identique à celui de la canette.
- Effacer la tache grise du sourcil (s23_3a 50 à 56) si cette plage est jamais utilisée (déconseillé).
- Respiration de secours (épaules et buste, 2 à 4 px, période ≈ 3,5 s) : les épaules ne bougent dans aucune variante.
- Étalonnage commun 3a / 3b / 3c, grain unifié.
- Contrôle automatique avant livraison : pas de pic de DMA > 2 × la moyenne des 4 voisines, pas de flux qui passe de < 0,3 à > 3 px/i en une image (départ sec), écart à la dernière clé ≤ 8.
- **Ne pas** lisser les départs secs par interpolation (RIFE ou fondu) : recréerait des dédoublements.
