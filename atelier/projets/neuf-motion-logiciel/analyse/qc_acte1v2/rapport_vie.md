# Contrôle qualité : acte 1 v2 s23 + vie ajoutée en code (`acte1v2_s23_vie.mp4`)

Grille : `cahier_des_charges.md`, seuil 9/10 sur chaque critère. Script contrôlé : `vie_acte1.py` (lu pour comprendre le champ de déformation, non modifié).
Images : `s23vie/` (97 images, ignorées par git). Planches et gros plans : `vie_planche_pas4.png`, `vie_diff_x8.png` (différences image à image ×8), `vie_moins_base_x6.png` (vie − base ×6), `vie_compare_14_62_96.png` (expiré / inspiré / fin, avec lignes de repère), `vie_zoom_tete_014-058.png`, `vie_zoom_bordcanette_036/060.png`, `vie_zoom_tache_bordcanette_30-78.png`, `vie_zoom_gouttes_020-059.png`, `vie_zoom_jus_066-096.png`.
Mesures : DMA consécutive par zone, comparée à la base s23 ; flux optique avec CLAHE (correction de méthode signalée et appliquée) sur le déplacement vie − base et sur la vitesse image à image ; dérivée de la vitesse (accélération) pour repérer les à-coups.

## Mesures

| Zone | DMA consécutive, vie (base) | Déplacement max vie − base | Vitesse verticale max | Accélération max |
|---|---|---|---|---|
| Revers droit | 0,60 (0,12) | 4,5 px vers le haut (images 56 à 64) | 0,19 px/image | 0,07 px/image² (image 86) |
| Veste gauche | 0,66 (0,17) | 2,5 px latéral (transfert de poids, 48 à 56) | — | — |
| Veste bas droite | 0,57 (0,14) | 1,8 px latéral, 0,9 px vertical | 0,04 | 0,03 |
| Cou / menton | 1,81 (1,50, jus compris) | 2,5 px vers le haut (64) | 0,08 | 0,04 |
| Boucle d'oreille | 1,09 (0,18) | 3,3 px (0 et 72) | — | — |
| Lettrage | 0,39 (0,30) | 0 (canette non déformée) | — | — |
| Citron | 3,83 (3,76) | 0 | — | — |

- **Aucun pic, aucune saccade.** Les accélérations restent ≤ 0,07 px/image² ; la vitesse varie en sinusoïde lisse. Les différences ×8 ne montrent que les bords des revers, les gouttes et le citron : le mouvement est cohérent, sans zone qui ondule.
- **Pas d'effet gélatine visible.** Les arêtes droites des revers restent droites entre l'expiration (14) et l'inspiration (62). Le corps se déplace en bloc avec un léger étirement vertical (≈ 0,7 % entre les épaules et le bas du cadre), ce qui ressemble à une poitrine qui se soulève et pas à de la gelée.
- **Mais l'amplitude est faible.** 4,5 px au maximum sur 896 de haut, soit 0,5 % de la hauteur, environ 7 px en 1440. On le voit en comparant 14 et 62 côte à côte ; en lecture normale sur téléphone, c'est à la limite du perceptible. Une vraie respiration en gros plan de buste représente plutôt 1 à 1,5 % de la hauteur.
- **Creux de respiration presque immobile de 10 à 22** : vitesse des revers < 0,03 px/image. Comme le citron n'entre qu'à 35, le début du film (0 à 32), où rien d'autre ne bouge, reste le passage le plus statique.
- **Fin** : vitesse nulle à 96, écart à k04 = 4,9 (niveau de compression). Le raccord est bon, à condition que l'acte 2 reparte en mouvement (sinon arrêt visible à la coupe).
- **Netteté** : la veste est plus nette que dans la base (Laplacien 55 à 73 contre 52 à 58), à cause du réencodage (yuv444, crf 12, tune grain). Elle varie d'environ 30 % au fil du segment : aucun grouillement visible, mais il faudra un encodage identique pour tous les actes.

## Défauts constatés (image, zone)
1. **Tache au bord gauche de la canette** (x ≈ 95 à 108, y ≈ 270 à 283), images 30 à 90, max à 50 (écart local de 20 niveaux). En gros plan : une traînée orangée floue dans l'ombre du cou, là où le fond a été rebouché derrière la canette. Invisible à taille réelle sur téléphone, visible en 1080×1440 sur grand écran.
2. **Gouttes** : disque clair laissé à la position de départ d'une goutte (23 à 41) ; goutte C qui passe sur une goutte fixe (52 à 55) ; traînées verticales fines visibles de 50 à 56. Crédible en mouvement, mais pas encore « macro pub ».
3. **Mâchoire peu mobile de 20 à 36** (confirmé) et aucun autre signe de vie au visage (lèvres immobiles, pas de déglutition). Le roulis de 0,5° se voit à peine.
4. **Mouvement purement 2D** : les plis et les ombres de la veste ne changent pas avec la respiration ; seul leur emplacement bouge. C'est la limite d'une déformation en code.
5. **Hérités de la base s23 (non traités)** : le citron entre à l'horizontale par le bord droit au lieu de descendre ; quelques gouttes figées sur le cou (91 à 94) ; 1,4 s sans citron.

## Notes /10

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 8 | Aucun pic ni à-coup (accélérations ≤ 0,07) ; reste un quasi-arrêt de 10 à 22 dans la partie où rien d'autre ne bouge |
| 2. Naturel du jeu | 6 | Respiration crédible et sans gélatine, transfert de poids et boucle d'oreille justes, mais trop discrète (0,5 % de hauteur), creux trop long au début, visage peu vivant, plis de veste figés |
| 3. Anatomie | 9 | Rien ne se déforme ; le cou s'étire d'environ 1 px, invisible |
| 4. Canette | 8 | Fixe, lettrage intact et compatible avec `canette_label.py` ; tache au bord gauche (30 à 90), disque et croisement de gouttes (23 à 41, 52 à 55) |
| 5. Physique | 7 | Jus et gouttes de la base inchangés ; entrée horizontale du citron, gouttes figées sur le cou |
| 6. Continuité | 9 | Image 0 = m3, image 96 = k04, identité stable |
| 7. Rendu « vraie pub » | 7 | Lumière juste ; netteté qui fluctue, défauts de bord de canette et de gouttes en gros plan |

## Verdict : REFUSÉ (net progrès : le naturel passe de 1 à 6)
La méthode est la bonne : aucune gélatine, aucune saccade, raccords exacts. Ce qui manque est surtout une question de réglage (amplitude, phase) et de finitions (tache, gouttes). Les critères 5 et 7 sont en partie limités par la base IA.

## Corrections (dans `vie_acte1.py`, à appliquer puis recontrôler)
1. **Amplitude ×1,5** : `A_v` 3,6 → 5,5 ; `A_exp` 0,007 → 0,010 ; `A_tete_v` 2,6 → 3,5 ; `rot_tete` 0,5 → 0,8. Objectif : 7 à 8 px aux revers en 672×896 (≈ 1 % de la hauteur). Recontrôler les arêtes des revers : au-delà de 1,2 % d'étirement, risque de gélatine.
2. **Phase** : pas de creux au début. Mettre `creux` vers −6 pour que les images 0 à 32 soient en pleine inspiration (vitesse maximale là où rien d'autre ne bouge). Cycle de 3,6 à 4 s, pour un rythme plus posé. Garder la fin à vitesse nulle à 96, mais transmettre la courbe (phase, amplitude) au script de l'acte 2 pour qu'il reparte en inspiration dès sa première image.
3. **Plis qui vivent** : moduler la luminance des ombres des revers et du creux sous l'épaule (masque fixe des ombres, ±1,5 % en phase avec la respiration) et éclaircir de 1 % le haut des épaules à l'inspiration (elles montent vers la lumière). Un indice de volume que la déformation 2D seule ne donne pas.
4. **Visage** : retard de la tête 7 → 9 images, petite ouverture des lèvres (0,5 px sur la lèvre inférieure) au début de l'expiration ; déplacer le début du mouvement de mâchoire pour couvrir 20 à 36.
5. **Bord gauche de la canette** : reboucher avec les pixels de la même image décalés selon le champ (pas un remplissage flou), et rétrécir de 1 px le masque de la canette avec un fondu de 2 px ; vérifier en 1080×1440.
6. **Gouttes** : effacer la goutte d'origine à sa position de départ dès l'image où elle commence à glisser (copie de la texture voisine, pas un disque), décaler la trajectoire de C d'environ 6 px pour éviter la goutte fixe, faire s'estomper les traînées en 10 à 12 images.
7. **Encodage** : mêmes réglages pour les trois actes (yuv444 ou yuv420 partout, même crf, même tune), sinon la netteté sautera aux coupes.
8. **Base IA** (si l'on regénère un jour) : citron qui descend verticalement depuis le haut et entre vers l'image 16 ; sinon accepter ces points et les compenser au montage (coupe sur l'impact du jus).
