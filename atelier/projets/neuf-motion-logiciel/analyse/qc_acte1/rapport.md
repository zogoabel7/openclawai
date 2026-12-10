# Contrôle qualité : acte 1 (0 à 4 s), LTX-Video, graines 11 et 23

Grille : `cahier_des_charges.md`. Seuil : 9/10 sur chaque critère.
Méthode : 97 images extraites par variante (`s11/`, `s23/`), planches de 12 images numérotées (`planche_s*_NNN.png`), gros plans sur la main, le jus, le visage et l'entrée du citron (`zoom_*.png`), comparaison de l'image 96 à la clé k05 (`compare_k05_f096_k05-s11-s23.png`, `zoom_menton_k05-s11-s23_f096.png`).
Mesure : différence moyenne absolue (DMA, 0 à 255) entre images consécutives, globale et par zone (canette, lettrage, citron, haut de la canette, main, visage, buste).

## Mesures clés

| Mesure | s11 | s23 |
|---|---|---|
| DMA globale, images 0 à 49 | 0,0 à 0,4 (bruit seul) | 0,0 à 0,4 (bruit seul) |
| DMA buste gauche, moyenne sur 96 transitions | 0,28 | 0,21 |
| DMA visage/cou, images 0 à 48 | ≈ 0,12 | ≈ 0,15 |
| DMA canette / lettrage, moyenne | 0,32 / 0,29 (stable) | 0,33 / 0,30 (stable) |
| Citron : première apparition | image 50 | image 53 |
| Main : DMA 87→88→89→90 | 3,5 → 8,7 → **32,2** → 26,7 | 2,9 → 4,5 → 7,6 → 10,9 (rampe) |
| Main : DMA 92→93→94→95→96 | 4,3 → **17,1** → 3,8 → 8,5 (dents de scie) | 19,0 → 18,8 → 16,0 → 9,4 |
| Écart à k05 (DMA) aux images 93 et 96 | 10,3 et 6,4 | 12,1 et 7,9 |
| Écart à m3 à l'image 0 | 4,0 (bon) | 4,1 (bon) |

À 24 i/s, les images 0 à 49 correspondent à **2 secondes sans aucune vie** : la DMA y reste celle du bruit de compression, avec un motif périodique de 4 images (0,2 / 0,1 / 0,1 / 0,0) typique d'un plan figé que le modèle « recopie ».

## Variante s11 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 2/10 | 0 à 49 figé (diaporama) ; main qui surgit en 2 images (pic 32,2 à 88→89, ×9 la transition précédente) ; dents de scie 92→96 (4,3 / 17,1 / 3,8 / 8,5) ; citron qui s'efface en 3 images (88 à 90) |
| 2. Naturel du jeu | 1/10 | Aucune respiration, aucun mouvement d'épaule, de tête ni de veste sur 4 s (buste 0,28 de DMA moyenne). Exactement le reproche « il n'y a aucun autre mouvement » |
| 3. Anatomie | 2/10 | Main fantôme floue et sans doigts lisibles (88 à 90) ; main à moitié transparente sur la veste (95, 96 : la veste se voit à travers les doigts, bagues fantômes) ; la main ne saisit jamais la canette, elle flotte à droite ; menton coupé d'un trait vertical (92 à 96, zone menton à droite) |
| 4. Canette | 8/10 | Forme et position stables, lettrage étonnamment net et à l'endroit sur les 97 images ; mais les gouttes ne glissent pas (aucune variation mesurable) |
| 5. Physique | 4/10 | Filet de jus correct de 74 à 84 ; l'éclaboussure (86 à 96) est un maillage translucide qui grouille, pas des gouttes ; taches sombres « collées » sur le cou (80 à 96) ; citron qui se transforme en traînée (88 à 90) au lieu de sortir du cadre |
| 6. Continuité | 6/10 | Image 0 = m3 ; image 96 proche de k05 mais main transparente et éclaboussure différente (k05 : gouttes nettes, couronne) |
| 7. Rendu « vraie pub » | 5/10 | Lumière dorée juste ; main, jus et éclaboussure baveux, bruit IA sur le cou |

## Variante s23 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 3/10 | Même figement 0 à 52 ; la main ne fait pas de pic isolé (rampe de 85 à 96) mais elle bouge en continu sans se poser (DMA 16 à 19 jusqu'à 95) |
| 2. Naturel du jeu | 1/10 | Identique à s11 : aucune vie sur le buste, le cou, la veste |
| 3. Anatomie | 1/10 | Main fondue de 85 à 96 : moignon flou qui entre par le bas (85 à 88), doigts fusionnés et dédoublés (89 à 95), main translucide à 96 ; ne saisit pas la canette ; trait vertical sur le menton (94, 96) |
| 4. Canette | 8/10 | Comme s11 : stable et lisible, gouttes immobiles |
| 5. Physique | 5/10 | Meilleur filet de jus des deux (72 à 84 : continu, épais, il tombe bien sur le haut de la canette) ; éclaboussure finale aussi en maillage translucide ; citron qui s'efface 88 à 92 |
| 6. Continuité | 4/10 | Image 96 éloignée de k05 (main fantôme à la place de la main nette aux bagues) |
| 7. Rendu « vraie pub » | 4/10 | Main en bouillie sur le dernier tiers de seconde |

## Ce qui est récupérable (montage)
- **Rien n'est livrable en l'état** (deux REFUSÉ, critère 2 à 1/10 pour les deux).
- Pièces réutilisables comme matière (pas comme plan final) : **s23 images 50 à 84** (entrée du citron puis filet de jus, la meilleure physique), ou s11 50 à 84 en secours. Aucune image de main (85 à 96) n'est récupérable dans les deux variantes. Les images 0 à 49 sont une photo fixe : elles n'apportent rien de plus que m3.
- Pour le recollage du lettrage (`canette_label.py`) : rien ne l'empêche. La canette ne bouge pas, ne tourne pas, ne se déforme pas (DMA lettrage ≈ 0,3) ; le jus tombe au-dessus du rebord sans passer devant « Limón » ; la main reste à droite de la canette sans recouvrir le texte. Attention seulement : l'éclaboussure de 86 à 96 touche le rebord supérieur ; le masque doit s'arrêter sous le rebord.

## Causes probables
1. **Clés trop proches de l'immobilité** : m3 (image 0) et k02 (image 58) montrent le même buste dans la même pose ; avec une force de 1,0 puis 0,9, le modèle n'a aucune raison de bouger le corps et recopie la photo pendant 2 s.
2. **Main absente de k02, k03, k04 et présente dans k05** : la main doit apparaître en 12 images (84 à 96) ; le modèle la fait surgir (s11) ou la fait fondre en mouvement (s23). Même chose pour le citron, présent dans k04 et absent de k05 : il doit disparaître en 12 images, d'où la traînée 88 à 90.
3. **Positions des clés non alignées sur la compression temporelle de LTX (8 images par latent)** : 58 et 84 tombent au milieu d'un bloc latent ; 72 et 96 sont alignées. Les clés au milieu d'un bloc sont appliquées de façon floue, ce qui favorise les fondus.
4. **k05 elle-même montre une main qui ne saisit pas** (elle flotte à côté de la canette) : le modèle ne peut pas produire une saisie que la clé finale ne contient pas.
5. Éclaboussures et gouttes : LTX à 672×896 ne sait pas faire de gouttes nettes isolées ; il produit un maillage translucide.

## Corrections pour la prochaine génération

### Découpage
Ne plus tout demander en un seul passage de 97 images. Deux générations, raccordées sur une image commune :
- **A (images 0 à 56, ≈ 2,3 s)** : respiration + entrée du citron. Clés : m3 à 0 (force 1,0) ; une nouvelle clé **m3b à 32** (même cadrage, épaules relevées de 1 à 2 %, tête inclinée de 2 à 3°, revers de veste décalé : pose réellement différente) force **0,6** ; k02 à **56** (au lieu de 58) force **0,8**.
- **B (images 0 à 96, ≈ 4 s, dont on garde la fin)** : versement du jus puis main. Clés : k02 à 0 (force 1,0) ; k03 à **24** force 0,75 ; k04 à **48** force 0,75 ; une nouvelle clé **k04b à 72** (main qui entre par le bas à droite, poignet et manche jaune visibles, doigts à 3 cm de la canette, citron toujours en place) force 0,75 ; **k05 refaite à 96** (main qui **entoure** la canette, doigts devant le bas de la canette mais sous « SABORES », citron toujours présent ou sorti par le haut avant 72) force 1,0.
- Toutes les positions sur des multiples de 8 (0, 24, 32, 48, 56, 72, 96).
- La main dispose ainsi de 48 images (2 s) au lieu de 12 pour entrer.

### Prompt (anglais)
Prompt A :
> High-end beverage commercial, real 35mm photograph in motion, vertical close-up. A yellow Coca-Cola Zero Azucar Limon can stands perfectly still and upright in front of the chest of a Black woman in an oversized mustard-yellow blazer, seamless warm yellow studio wall. She is alive and breathing deeply and slowly: her chest visibly rises and falls, her shoulders lift and settle, the blazer lapels shift and fold with each breath, her chin tilts slightly to the left and back, her gold hoop earring sways gently. From the first frame to the last she never stops moving. After one second, a fresh halved lemon slowly descends from the top right corner into frame, solid and rigid, rotating slightly. Warm golden key light, soft shadows, crisp focus, natural real-time motion, subtle film grain.

Prompt B :
> High-end beverage commercial, real 35mm photograph in motion, vertical close-up. A yellow Coca-Cola Zero Azucar Limon can stands perfectly still in front of the chest of a Black woman in an oversized mustard-yellow blazer, warm yellow studio wall. A rigid halved lemon above the can tilts and a single thin continuous stream of lemon juice pours straight down onto the top rim of the can, splashing into distinct round droplets that fall with gravity. She keeps breathing, her shoulders rise and fall. Midway, her right hand, attached to her arm in the yellow blazer sleeve, slowly rises from the bottom right edge of the frame, fully opaque and sharp, five fingers with yellow nail polish and gold rings, and gently closes around the lower half of the can and holds it. Smooth continuous motion, constant speed, warm golden light, crisp focus, subtle film grain.

Négatif à ajouter : `frozen pose, still image, slideshow, static body, translucent hand, transparent fingers, ghost hand, motion smear, melting fingers, mesh splash, foggy spray, stains on skin, lemon dissolving`.

### Réglages
- Forces : clés intermédiaires 0,6 à 0,8 (pas 0,9) ; 1,0 seulement aux deux bouts.
- 97 images par génération (8k+1), 40 étapes, guidance 3,0 → **3,5** pour mieux suivre le prompt de mouvement.
- Graines : garder 23 pour le jus (meilleur filet), tester 3 nouvelles graines par génération (par ex. 7, 42, 101) ; juger d'abord la DMA du buste sur 0 à 48 (objectif ≥ 0,8 sans pic) avant de regarder le reste.

### À faire en code plutôt qu'en IA
- **Lettrage** : `canette_label.py` (prévu), masque sous le rebord supérieur.
- **Éclaboussure et gouttes sur le métal** : en code ou en composite (vraie séquence de gouttes sur fond neutre, ou gouttes nettes de k05 animées par particules avec gravité), posées par-dessus le rebord. Le modèle ne sait pas faire de gouttes nettes à cette définition.
- **Gouttes qui glissent sur la canette** : quelques gouttes animées en code (trajet vertical, légère accélération) sur la couche de la canette recollée.
- Si la respiration reste trop faible après régénération : déformation douce du buste en code (amplitude 2 à 4 px, période ≈ 3,5 s) en dernier recours, uniquement hors canette.
- **Vérifier k05 avant de générer** : main qui tient vraiment la canette, cinq doigts, manche reliée au poignet.
