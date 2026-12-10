# Contrôle qualité : acte 2 (≈ 3,3 à 8,3 s), LTX-Video, graines 11 et 23

Grille : `cahier_des_charges.md`. Seuil : 9/10 sur chaque critère.
Méthode : 121 images extraites par variante (`s11/`, `s23/`, numérotées f000 à f120), planches de 12 images (`planche_s*_NNN.png`), gros plans visage, yeux, main, canette (`zoom_*.png`), fondu de s11 (`zoom_fondu_s11_016-032.png`), relevé de tête de s11 (`zoom_transition_s11_088-105.png`), canette vide de s23 (`zoom_main_canette_s23_086-103.png`), comparaison aux clés (`compare_cles.png`, `cles_acte2.png`, `cles_autres.png`).
Mesure : différence moyenne absolue (DMA, 0 à 255) entre images consécutives, globale et par zone fixe du cadre (visage, yeux, bouche, main, canette, buste droit). Données brutes : `mesures.json`.

## Mesures clés

| Mesure | s11 | s23 |
|---|---|---|
| Saut principal n° 1 | fondu enchaîné 17→29 puis **coupe 29→30** (DMA globale 16,9 ; main 33,3) | **coupe 23→24** (DMA globale 32,1 ; main 54,4) |
| Saut principal n° 2 | relevé de tête très rapide 91→100 (globale 4,8 → 12,3 → 9,2 ; bouche 20 à 44) | **coupe 102→103** (DMA globale 32,1 ; visage 64,3) |
| Buste droit, images 31 à 88 (respiration, veste) | **0,16** de moyenne (bruit) | **0,12** (bruit) |
| Globale, images 31 à 62 | 0,26 (plan figé) | 0,25 (plan figé) |
| Bouche pendant le sourire | rampe propre 62→74 (2,8 → 10,1 → 3,1) | dents de scie 69→77 (5,7 / 5,7 / 9,5 / 4,6 / 4,2 / 4,6 / 7,4 / 3,4) puis arrêt net (0,9 à 77→78) |
| Yeux, 51 à 66 | 0,8 à 1,8 | alternance 0,9 / 3,9 / 3,1 / 3,8 / 2,5 / 4,5 … (scintillement, aucun vrai mouvement : yeux fermés tout du long) |
| Canette, 88 à 92 | 4,4 → 10,0 → 9,1 | 10,7 → 18,9 → 23,6 → 22,6 (le lettrage disparaît) |
| Canette, 104 à 120 | 17,6 de moyenne (dérive continue, lettrage brouillé) | 16,3 de moyenne (idem) |
| Écart à k05b (image 22) | 16,5 (clé ignorée) | 25,8 (clé ignorée) |
| Écart à k06 (image 28) | 19,5 (atteinte seulement à 30) | 4,7 |
| Écart à k08 / k09 / k10 | 4,0 / 4,0 / 4,1 | 3,8 / 3,7 / 4,3 |
| Écart à k11 (105) / k14 (120) | 8,0 / 7,8 | 10,5 / 6,9 |

Lecture : les clés k06, k08, k09, k10 sont respectées à la lettre (écart ≈ 4) et **c'est précisément le problème** : elles montrent le même cadrage et le même buste, le modèle les recopie et n'anime que la bouche. Les deux changements de cadrage (k05b → k06 en 6 images, k10 → k11 en 17 images) sont impossibles à faire en mouvement continu : s11 les résout par un fondu enchaîné, s23 par des coupes franches.

## Images 0 à 16 (conditionnement acte1_s11, jugé à part)
Déjà refusé à l'acte 1 et reconduit tel quel : citron et filet de jus 0 à 7, main qui surgit en flou de bougé 8 à 11 (buste droit 26,5 à 8→9), main translucide aux bagues fantômes 12 à 17. À refaire avec l'acte 1 ; rien de récupérable.

## Variante s11 : REFUSÉ

| Critère | Note | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 1/10 | Fondu enchaîné 17 à 29 (deux plans superposés), coupe 29→30 ; plan figé 31 à 62 (globale 0,26) ; relevé de tête en 10 images (91 à 100, pic 12,3) : coup de fouet ; dérive continue 104 à 120 qui accélère à la fin (116→119 : 7,6 → 9,6) |
| 2. Naturel du jeu | 2/10 | Seul point honnête : le sourire qui naît 62 à 74 (lèvres qui s'entrouvrent, dents qui apparaissent, sans grimace). Mais : aucune respiration ni épaule ni veste de 31 à 90 (buste 0,16), aucun clignement de tout le plan, le « réveil » se réduit à un glissement de visage 92 à 100 ; yeux plissés 98 à 101 puis rire figé bouche ouverte 102 à 120 (même expression 18 images : mécanique) |
| 3. Anatomie | 3/10 | Deux mains et deux canettes superposées 18 à 29 ; boucle d'oreille gauche qui fond 95 à 97 ; doigts et bagues qui glissent et se recomposent 104 à 112. Positif : main propre et stable 30 à 90 (4 doigts devant, pouce caché, ongles jaunes, bagues épaisses) |
| 4. Canette | 2/10 | Double canette translucide 18 à 29 ; « ZERO AZÚCAR » illisible et changeant 105 à 120 ; canette stable et lisible 30 à 90 |
| 5. Physique | 4/10 | Gouttes figées en l'air 30 à 90 (elles ne tombent pas pendant 2,5 s) ; gouttes de condensation immobiles |
| 6. Continuité | 2/10 | k05b ignorée ; raccord avec l'acte 1 par un fondu ; visage légèrement différent après 100 (crâne et implantation de k11) |
| 7. Rendu « vraie pub » | 5/10 | Lumière dorée et netteté bonnes 30 à 90 ; fondu délavé 18 à 29 ; flou baveux 94 à 99 |

## Variante s23 : REFUSÉ

| Critère | Note | Justification (numéros d'image) |
|---|---|---|
| 1. Fluidité | 1/10 | Coupe franche 23→24 ; plan figé 26 à 87 (globale 0,30) ; scintillement en dents de scie sur le visage 51 à 77 ; coupe franche 102→103 ; dérive 104 à 120 |
| 2. Naturel du jeu | 1/10 | Aucun relevé de tête (il est remplacé par une coupe), aucun clignement, aucune respiration (buste 0,12) ; sourire qui s'ouvre par à-coups 69 à 77 puis se fige net 77 à 98 |
| 3. Anatomie | 4/10 | Main propre 24 à 87 ; 88 à 102 la main tient une canette vide et une colonne jaune fantôme pousse sous la canette ; 103 à 110 doigts qui se recomposent |
| 4. Canette | 1/10 | Lettrage qui s'efface 88 à 91 puis **canette sans logo** 92 à 102 (seule la pastille rouge reste), silhouette prolongée vers le bas ; lettrage brouillé 104 à 120 |
| 5. Physique | 4/10 | Gouttes figées en l'air 24 à 87 |
| 6. Continuité | 1/10 | k05b ignorée (écart 25,8) ; deux coupes non voulues |
| 7. Rendu « vraie pub » | 4/10 | Bon 24 à 87 ; canette vide et fantôme 90 à 102 inacceptables |

## Plages réutilisables (matière, pas plan final)
- **s23 26 à 68** : plan fixe tête baissée, yeux fermés, main et canette nettes, aucun scintillement de bouche (avant 69). Meilleure « plaque » propre pour animer en code (respiration, lettrage).
- **s11 31 à 90** : même plaque, avec en plus la **naissance du sourire 62 à 76**, la seule action d'actrice crédible des deux variantes (rampe régulière, pas de grimace).
- s11 100 à 104 : regard caméra et sourire, utilisable seulement en image fixe de référence.
- **Rien de récupérable** : 0 à 29 (s11), 0 à 23 et 88 à 120 (s23), 91 à 120 (s11) en mouvement.

## Recollage du lettrage (`canette_label.py`) : ce qui bloque
1. s11 18 à 29 : deux canettes superposées en transparence, aucun recollage possible.
2. s23 88 à 102 : canette sans lettrage et silhouette fausse (colonne qui la prolonge vers le bas) ; on pourrait coller le lettrage, mais la forme elle-même est fausse.
3. s11 et s23 104 à 120 : la canette translate et tourne légèrement à chaque image (DMA 16 à 18) : il faut un suivi par homographie à 4 points par image, pas un placement fixe.
4. Partout de 30 à 90 : l'index et le majeur passent devant « SABORES » et la pastille : le masque doit gérer l'occlusion des doigts (masque de main par image), sinon le lettrage passera devant les doigts.

## Causes probables
1. **Clés intermédiaires déjà validées non utilisées** : k05c et k05d (entre k05b et k06) et k10b, k10c (entre k10 et k11) existent dans `cles/` (MEMOIRE, l. 717 à 723) mais `spec_acte2.json` ne les contient pas. Résultat : k05b → k06 en 6 images (recul de caméra + changement de prise de main) et k10 → k11 en 17 images (relevé de tête + recadrage) ; le modèle fond (s11) ou coupe (s23).
2. **Quatre clés quasi identiques à force 0,85 à 0,9** (k06, k08, k09, k10, même cadrage, même buste) : le modèle recopie la photo pendant 2,5 s et n'anime que la bouche. C'est exactement le reproche « elle sourit juste ».
3. **k11 → k14 en 15 images** avec un nouveau recadrage (canette recentrée, rire plus ouvert) : dérive continue et lettrage brouillé 104 à 120.
4. **Positions hors grille latente** (22, 28, 52, 69, 105 ; seules 88 et 120 sont des multiples de 8) : clés appliquées de façon floue, d'où les fondus.
5. Conditionnement vidéo sur un acte 1 refusé (main fondue) : le défaut est injecté dès l'image 8.
6. Le prompt demande en une phrase réveil, respiration, regard, sourire, clignement, inclinaison : sans ordre temporel ni minutage, le modèle garde l'expression de la clé la plus proche.

## Corrections pour la génération suivante
Aucune nouvelle image clé à demander à l'utilisateur : toutes celles ci-dessous existent et sont validées.

### Découpage recommandé (une génération, 121 images, 24 i/s, 672×896)
| Image | Clé | Force | Rôle |
|---|---|---|---|
| 0 | dernière image de l'acte 1 refait (ou k05b si l'acte 1 finit sur k05b) | 1,0 | raccord (image fixe, plus de conditionnement par 17 images d'une vidéo refusée) |
| 16 | k05c | 0,7 | début du recul |
| 32 | k05d | 0,7 | fin du recul, la prise de main change |
| 48 | k06 | 0,8 | tête baissée, yeux fermés |
| 72 | k09 | 0,55 | sourire yeux fermés (force basse : laisse respirer le corps) |
| 88 | k10 | 0,6 | sourire dents, regard encore bas |
| 104 | k10b | 0,75 | tête relevée, regard caméra |
| 112 | k10c | 0,6 | |
| 120 | k11 | 1,0 | fin de l'acte 2 |

- **k08 retiré** (doublon de k06/k09) ; **k14 sorti de l'acte 2** (début de l'acte 3, ou léger rapprochement fait en code à partir de k11).
- Toutes les positions sur des multiples de 8. Écart minimal 8 images seulement entre les deux intermédiaires de fin, conçus pour ça.
- Réglages : 40 étapes, guidance **3,5**, graines **23** (meilleure stabilité de main) + **7** et **42** ; juger d'abord trois chiffres avant de regarder le reste : aucun pic de DMA globale > 3 × la moyenne de ses voisines (coupe ou fondu), buste droit ≥ 0,8 de moyenne sur 48 à 88, écart aux clés ≤ 6.
- **Plan B si un fondu ou une coupe persiste** : deux générations raccordées sur la même image k06. 2a : 57 images, k05b 0 (1,0) → k05c 16 (0,7) → k05d 32 (0,7) → k06 56 (1,0). 2b : 73 images, k06 0 (1,0) → k09 24 (0,55) → k10 40 (0,6) → k10b 56 (0,75) → k11 72 (1,0). Montage : 2a 0 à 55 + 2b 0 à 64 = 120 images, l'image k06 n'étant montrée qu'une fois.

### Prompt (anglais)
> High-end beverage commercial, real 35mm photograph in motion, vertical medium close-up, one continuous take with no cuts. A Black woman with very short cropped hair, gold hoop earrings and an oversized mustard-yellow blazer holds a cold yellow Coca-Cola Zero Azucar Limon can in her right hand, yellow nail polish and thick gold rings, fingers firmly wrapped around the can, against a seamless warm yellow studio wall. The camera slowly and steadily pulls back and tilts up from the can to her face at a constant speed. Her head is bowed, eyes closed, calm. She breathes in slowly and deeply: her chest rises, her shoulders lift and settle, the blazer lapels fold and shift. A soft closed-mouth smile grows at the corners of her lips. Then she gently lifts her chin, her gold hoops swing with the movement, she opens her eyes, blinks once naturally and looks straight into the lens, and her smile widens into a genuine joyful smile with relaxed cheeks and natural teeth. Her body keeps moving subtly the whole time, small weight shift, slight head tilt. The can stays rigid, upright and sharp in her hand. Warm golden key light, soft shadows, crisp focus, natural real-time motion, subtle film grain.

Négatif (à ajouter au négatif actuel) : `cross-dissolve, double exposure, transparent can, ghost can, two cans, blank can, missing logo, jump cut, scene change, frozen body, static shoulders, suspended droplets, floating water drops, smeared earrings, exaggerated grin, frozen smile`.
Retirer du prompt les gouttes de jus qui éclaboussent (elles restent figées en l'air 30 à 90) : les gouttes se font en code.

### À faire en code
- **Lettrage** : `canette_label.py` avec suivi par homographie (4 coins de la canette par image) et **masque des doigts** (index et majeur devant « SABORES » et la pastille).
- **Gouttes** : effacer les gouttes figées en l'air si elles reviennent (retouche de la plaque) et poser en code des gouttes qui tombent avec gravité, plus 2 ou 3 gouttes de condensation qui glissent sur la canette recollée.
- **Respiration de secours** : si le buste reste < 0,8 de DMA, déformation douce du buste et des revers (2 à 4 px, période ≈ 3,5 s, hors canette et hors main).
- **Contrôle automatique avant livraison** : rejeter tout rendu où une transition dépasse 3 fois la moyenne de ses 4 voisines (coupe), ou où l'écart à une clé reste > 10 sur ± 4 images autour de sa position (clé ignorée ou fondu).
- **Ne pas** lisser les coupes par interpolation (RIFE ou fondu) : cela recrée les dédoublements de la v1.
