# Contrôle qualité : acte 2 v3 (dernière génération), LTX-Video, graines 7, 13 et 31

Grille : `cahier_des_charges.md`. Seuil : 9/10 sur chaque critère.
Réglages jugés : `video_ia/spec_acte2v3.json` (k04 0 / 1,0 ; k05 24 / 0,7 ; k05b 40 / 0,7 ; k05d 56 / 0,6 ; k06 72 / 0,7 ; k09 88 / 0,5 ; k10b 104 / 0,65 ; k11 120 / 1,0 ; guidance 3,5).
Méthode : 121 images par variante (`s7/`, `s13/`, `s31/`, f000 à f120), planches de 12 images (`planche_<graine>_NNN.png`, dernière `_108-120`), gros plans : citron (`zoom_citron_*`), entrée de la main (`zoom_main_entree_*`), reprise de la canette (`zoom_main_reprise_*`), visage (`zoom_visage_*`), yeux (`zoom_yeux_*`), couronne et gouttes de s7 (`zoom_couronne_s7_022-040.png`, `zoom_gouttes_s7_066-090.png`), raccord avec l'acte 1 (`raccord_acte1vie_s7_f000.png`). Mesures : `mesures_s7.json`, `mesures_s13.json`, `mesures_s31.json`.
DMA = différence moyenne absolue entre deux images (0 à 255).

## Mesures clés

| Mesure (seuil) | s7 | s13 | s31 |
|---|---|---|---|
| Transitions > 3 × leurs voisines (globale, main, visage) | **aucune** | **aucune** | **aucune** |
| Images figées (DMA globale ≤ 0,5) | **aucune** | aucune | aucune |
| DMA globale minimale entre 56 et 104 | 1,1 (75) | 0,8 (83) | 0,9 (81) |
| Buste droit 48 à 88 (≥ 0,8) | 2,33 ✓ | 2,54 ✓ | 2,35 ✓ |
| Écart aux clés k04 / k05 / k05b / k05d | 4,1 / 7,9 / 8,5 / 10,4 | 4,2 / 10,9 / 9,5 / 13,2 | 4,1 / 8,2 / 7,7 / 10,4 |
| Écart aux clés k06 / k09 / k10b / k11 | 6,9 / 6,3 / 7,9 / 5,9 | 6,9 / 5,9 / 6,9 / 7,4 | 6,1 / 5,6 / 7,3 / 7,1 |
| Raccord avec la dernière image de `acte1v2_s23_vie` (DMA 0→1 de l'acte 2) | 4,5 (2,6) | 4,6 (4,4) | 4,5 (3,2) |
| Clignement | aucun | aucun | aucun |

Lecture : la poche figée de la v2 a disparu (la DMA globale ne descend plus sous 0,8, contre 0,2 en v2), la caméra et le corps bougent en continu du début à la fin, sans pic. Le buste passe le seuil, mais la DMA y mesure surtout le recul de caméra : **une respiration n'est pas visible à l'œil** (il n'y a pas de montée et descente du buste). Les écarts aux clés de 6 à 13 ne produisent aucun défaut visible (le modèle traverse les clés sans s'y arrêter, ce qui est voulu avec des forces de 0,5 à 0,7) : ce critère est donc informatif ici, pas éliminatoire.

## Variante s7 : REFUSÉ en l'état, **meilleure variante, livrable après réparations en code**

| Critère | Note brute | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 7/10 | Aucun pic ni arrêt. Défauts : main en flou de bougé informe 16 à 19 ; changement de prise en 2 images 55 → 57 (56 est une bouillie de doigts) ; 7 à 15 un peu vide (ni citron ni main, la caméra bouge à peine) |
| 2. Naturel du jeu | 6/10 | Bon : tête baissée yeux fermés 60 à 84, le sourire naît bouche fermée 84 à 90 puis s'ouvre 90 à 100 sans grimace, la tête se relève progressivement 96 à 120 en même temps que le sourire, yeux qui s'ouvrent 104 à 110, regard caméra 112 à 120, boucles d'oreilles qui suivent. Manque : aucun clignement, respiration invisible |
| 3. Anatomie | 6/10 | 20 à 54 main nette, bras et manchette reliés, bagues ; 57 à 120 prise frontale stable ; défauts 16 à 19 (main fondue, teinte violette) et 56 (doigts fondus) |
| 4. Canette | 6/10 | Une seule canette, silhouette juste sur les 121 images ; lettrage net 0 à 15 puis de plus en plus déformé (« ZERO AZÚCAR » illisible dès ≈ 40) : recollage obligatoire |
| 5. Physique | 4/10 | Citron qui se dissout en brume 2 à 6 au lieu de sortir par le haut ; couronne d'éclaboussure translucide qui jaillit du haut de la canette sans cause 24 à 40 ; gouttes translucides en l'air à droite 70 à 88 |
| 6. Continuité | 7/10 | Raccord avec l'acte 1 : 4,5 contre 2,6 pour la transition suivante (1,7 ×) : petit à-coup, localisé sur le filet de jus, le citron et le métal de la canette (zones 6,5) ; buste 3,5 |
| 7. Rendu « vraie pub » | 7/10 | Lumière dorée, netteté bonne de 20 à 120 ; flou 16 à 19 ; maillages d'éclaboussure 24 à 40 |

## Variante s13 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 6/10 | Aucun pic ; main 4 à 11 floue ; reprise 56 à 61 |
| 2. Naturel du jeu | 6/10 | Même jeu que s7 ; aucun clignement |
| 3. Anatomie | 3/10 | Doigt rose et tordu 12 à 15 ; **reprise 56 à 61 en bouillie jaune** (ongles qui fondent sur 6 images) |
| 4. Canette | 6/10 | Stable ; lettrage déformé |
| 5. Physique | 3/10 | Citron qui reste au-dessus jusqu'à 20 puis devient une bulle translucide 21 à 27 |
| 6. Continuité | 6/10 | Écart à k05d 13,2 |
| 7. Rendu | 5/10 | Bouillie 56 à 61, bulle 21 à 27 |

## Variante s31 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 7/10 | Aucun pic ; main 7 à 12 floue |
| 2. Naturel du jeu | 6/10 | Même jeu ; aucun clignement |
| 3. Anatomie | 5/10 | Paume fantôme 12 à 14 ; reprise 56 à 58 translucide |
| 4. Canette | 5/10 | Le citron tombe dans la canette et s'écrase sur le haut (9 à 16), mousse et couronne 15 à 30 par-dessus « Limón » : gêne le recollage |
| 5. Physique | 3/10 | Citron translucide qui fond 8 à 16 |
| 6. Continuité | 7/10 | Raccord 4,5 |
| 7. Rendu | 6/10 | Mousse 12 à 30 |

## Verdict
**REFUSÉ pour les trois en sortie brute** (aucun critère à 9). **Meilleure variante : s7**, parce que ses défauts sont courts, localisés et réparables en code, alors que ceux de s13 (main qui fond 6 images) et s31 (citron écrasé sur le lettrage) touchent des zones qu'on ne peut pas reconstruire proprement.
Après les réparations ci-dessous, s7 peut viser 9 sur tous les critères. Note visée par critère : fluidité 9, jeu 9 (avec respiration et clignement), anatomie 9, canette 9 (recollage), physique 9 (effacements), continuité 9 (raccord refait), rendu 9.

## Plages réutilisables
- **s7 20 à 54** : main nette qui tient la canette, recul continu.
- **s7 57 à 120** : prise frontale stable, sourire, relevé de tête, regard. Le cœur du jeu.
- **s7 7 à 15** : plaque propre sans citron ni main (sert à reboucher le fond).
- s31 16 à 35 : main la plus belle des trois (prise latérale), mais citron écrasé sur la canette : pas utilisable sans gros travail.
- **Montage entre variantes : non.** Les trois sont proches après 72, mais l'écart entre variantes à la même image reste supérieur à la DMA locale ; aucun gain par rapport à s7.

## Réparations en code pour livrer s7 (dans cet ordre)

### 1. Raccord avec l'acte 1, citron et jus (images 0 à 8)
- **Problème** : à-coup de 4,5 au raccord (filet de jus et citron décalés), puis citron qui se dissout en brume 2 à 6.
- **Réparation** : reprendre la méthode `matte_citron` de `vie_acte1.py`. Plaque de fond = moyenne des images 8 à 12 de s7 (pas de citron ni de main, caméra presque fixe : DMA 1,3 à 2,7), recalée image par image par ECC sur le fond et la veste. Images 0 à 6 : remplacer toute la zone au-dessus du rebord par la plaque, puis reposer le **citron et le filet de jus découpés dans la dernière image de `acte1v2_s23_vie`** (raccord exact). Le filet s'amincit et se coupe à l'image 2 ; 3 ou 4 dernières gouttes tombent dans la canette (2 à 5) ; le citron monte et sort par le haut du cadre de 1 à 6 (départ doux, accélération, rotation 3 à 5°).
- Image 0 de l'acte 2 = dernière image de l'acte 1 (une seule des deux dans le montage).

### 2. Entrée de la main (images 16 à 19)
- **Problème** : tache floue et violette.
- **Réparation** : découper la main nette de l'image 21 (matte par différence avec la plaque des images 12 à 14, manche comprise) ; la faire monter du bord bas droit le long de la trajectoire de 21 → 24, avec un départ dès l'image **13** (au lieu de 16) pour une entrée plus lente (13 à 20), un flou de bougé directionnel proportionnel à la vitesse (6 à 10 px au début, 0 à l'arrivée), et un fondu de raccord sur 20 et 21 seulement (pas de fondu sur la main entière). La manche doit rester continue jusqu'au bord du cadre.

### 3. Effacements (physique)
- **Couronne translucide 24 à 40** au-dessus de la canette : la remplacer par la plaque du fond recalée (médiane temporelle des images voisines alignées sur le cou et la veste) ; garder seulement 2 ou 3 vraies gouttes qui retombent (24 à 32), en code.
- **Gouttes translucides en l'air 70 à 88** à droite du visage et de la canette : même effacement.

### 4. Reprise de la canette (image 56)
- **Problème** : 56 est une bouillie de doigts entre la prise latérale (55) et la prise frontale (57).
- **Réparation** : remplacer 56 par l'image 57 recalée sur 55, avec un flou de bougé directionnel le long du flux 55 → 57 (une image floue cohérente se lit comme un geste rapide) ; vérifier 55 et 57 en gros plan après. Pas d'interpolation par fondu.

### 5. Respiration (méthode de `vie_acte1.py`), images 0 à 120
- **Phase** (d'après `video_ia/vie_test/respiration_fin_acte1.json`) : l'acte 1 finit en fin d'expiration ; inspiration **0 → 58** (B = 0,5 (1 − cos πu)), expiration **58 → 102**, nouvelle inspiration **102 → 120** (elle relève la tête en inspirant, c'est naturel) ; exporter la phase et la vitesse à 120 pour l'acte 3. Rampe douce de 8 à 12 images au départ pour le balancement et les micro-mouvements (amplitude nulle à 0 pour garder le raccord).
- **Adaptation indispensable** : dans l'acte 1 la caméra est fixe, ici elle recule (0 à 72) puis remonte (96 à 120). Les poids de `poids_statiques()` et le masque canette doivent suivre le cadre : estimer pour chaque image une similitude (échelle, translation) du buste par rapport à l'image 0 (ECC sur la veste hors canette et main) et déformer les cartes de poids et `centre_exp` avec. Multiplier les amplitudes par l'échelle du buste (≈ 1 à 0, ≈ 0,7 vers 72 : à mesurer sur la largeur des revers).
- **La main et la canette restent rigides ensemble** (aucune déformation sur leur masque, qui sert aussi au recollage) ; la respiration agit sur les revers, les épaules, le cou ; la tête suit avec 9 images de retard **seulement de 56 à 96** (de 96 à 120 la tête bouge déjà beaucoup, ne rien ajouter) ; boucle d'oreille : pendule 56 à 96.
- Amplitudes de départ : celles du JSON (A_v 5,5 px, A_exp 1 %, A_s 2,3 px, A_micro 0,55 px), à l'échelle du cadre.

### 6. Clignement (images 112 à 119)
- Yeux ouverts et stables à partir de 110 ; l'image 120 (k11, raccord vers l'acte 3) reste intacte.
- Fermeture 112 → 114 (3 images), fermé 115, réouverture 116 → 119 (4 images, plus lente).
- Méthode : déformation locale de la paupière supérieure vers le bord de la paupière inférieure (maillage sur les deux yeux, points suivis par flux optique), texture de paupière prise sur 104 à 106 (paupières mi-closes, même lumière, pose de tête proche) recalée et fondue sur 2 à 3 px de bord ; légère descente des sourcils (0,5 px) à la fermeture.

### 7. Lettrage (`canette_label.py`), images 0 à 120
- Rien ne bloque dans s7 : une seule canette, silhouette juste sur toute la durée.
- Suivi par homographie à 4 points sur chaque image (la canette recule et s'incline de 0 à 72, bouge légèrement de 96 à 120).
- **Masque des doigts** : prise latérale 20 à 55 (doigts sur le bord droit de la canette) ; prise frontale 57 à 120 (index et majeur devant « SABORES » et la pastille, ongles jaunes devant le bas du logo).
- Masque arrêté sous le rebord pendant 0 à 6 (jus et gouttes).

### 8. Gouttes de condensation
- Comme dans l'acte 1 : 3 ou 4 gouttes qui glissent sur la canette recollée, sous la zone du lettrage, en suivant l'homographie.

### Contrôle après réparations (obligatoire avant livraison)
Refaire la même mesure : aucun pic > 3 × voisines (globale, main, visage), raccord acte 1 → acte 2 ≤ DMA 0→1 locale, zone main 13 à 21 sans pic, planches 0 à 24, 50 à 60 et 108 à 120 relues image par image, clignement visible en lecture à 24 i/s.
