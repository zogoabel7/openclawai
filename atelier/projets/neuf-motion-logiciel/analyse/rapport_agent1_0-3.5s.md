# Rapport VFX, agent 1 : tranche 0,00 à 3,50 s (images 0 à 105)

Vidéo analysée : `livrables/NEUF_pub_coca_10s_v1.mp4` (1080×1440, 30 i/s).
Méthode : extraction des 107 images (0 à 106) en PNG, puis mesures automatiques (différences régionales image par image après flou σ3 pour neutraliser le grain, variance du laplacien par zone, luminance, vitesse de caméra par corrélation de phase). J'ai aussi recalculé les images « propres » (sans caméra ni grain) avec `build_pub.py` importé en lecture seule, pour mesurer le fantôme : écart entre les deux déformations `warp(a)` et `warp(b)` pondéré par le fondu. Inspection visuelle : 14 planches-contact de 8 images, recadrages zoomés de la canette (images 0 à 72) et de la zone citron, menton et jet (images 56 à 105), sans sauter une seule image.
Coordonnées en % de l'image livrée (x = 0 % à gauche, y = 0 % en haut).
Images fautives : `analyse/fantomes/a1_tXXXX_*.png` (22 fichiers, choisis aux pics de chaque défaut).

---

## 1. Verdict rapide

| Mesure | Valeur | Lecture |
|---|---|---|
| Arrêts complets de la canette (vitesse ≈ 0) | images 0, 31, 50, 65, 71 | la canette fait un balancier, elle ne tourne pas |
| Saut à 2,40 s (image 71 → 72) | différence moyenne 5,9 contre 1,3 pour les images voisines, luminance +1,1 | coupe visible : toute l'image est régénérée |
| Pic de fantôme k02 → k03 | indice 200 à 2,70 s (image 81), centre (54 %, 1 %) | double citron, menton qui fond |
| Pic de fantôme k03 → k04 | indice 116 à 3,27 s (image 98), centre (43 %, 12 %) | éclaboussure en fondu |
| Vitesse de la caméra « flottante » | 0,1 à 0,7 px par image (environ 15 px en 3,5 s) | imperceptible, ne produit aucune vie |
| Gouttes de condensation entre clés (corrélation passe-haut) | 0,91 à 0,95 | motifs régénérés à chaque clé : les gouttes « bouillent » |
| Citron k02 → k03 | centre (82 %, 10 %) → (56 %, 8 %) : environ 225 px à 864 px de large, plus une rotation d'environ 60° | écart 7 à 8 fois trop grand pour DIS |

---

## 2. Tableau chronologique des défauts

Gravité : 1 = gêne un œil exercé, 2 = visible par le client, 3 = casse l'illusion vidéo.

| Temps (s) | Images | Défaut | Zone (x / y %) | Grav. | Cause probable |
|---|---|---|---|---|---|
| 0,00 à 0,37 | 0 à 11 | Bord gauche de la canette replié en miroir : traînées de pixels étirés horizontalement, la peau brune du cou est aspirée dans la tôle, « AZÚCAR » coupé en « AZÚCA » | 15 à 20 / 25 à 78 | 3 | Rotation cylindrique : `arcsin(s)+phi` replié au-delà de ±90°. Il n'existe pas de face arrière, donc le code recopie le bord en miroir sur environ 7 % de la largeur de la canette à phi = -32° |
| 0,00 à 0,20 | 0 à 6 | Couvercle « cassé » : une marche apparaît entre le couvercle, qui reste fixe (hors de la plage Y0-Y1), et le haut du corps déformé | 15 à 22 / 22 à 27 | 2 | Zone de remap limitée à Y0 = 298 et Y1 = 1032 : l'épaule et le couvercle ne tournent pas |
| 0,00 | 0 | La vidéo démarre sur une canette immobile (vitesse nulle), puis accélère | canette | 2 | `track()` avec un smoothstep par segment, qui démarre à vitesse 0 |
| 0,40 à 0,60 | 12 à 18 | Vitesse maximale d'environ 2,6° par image sans aucun flou de bouge : l'étiquette glisse, nette, sur un tube figé | 16 à 52 / 25 à 92 | 1 | Pas de flou de mouvement dans `spin()` |
| 0,70 à 1,30 | 21 à 39 | Bord droit étiré : le code-barres se répète en bandes, la fin de « Cola » est doublée et étirée | 46 à 52 / 25 à 80 | 3 | Même repli en miroir, de l'autre côté (phi = +20°) |
| 1,03 | 31 | Arrêt net, puis départ en sens inverse | toute la canette | 3 | Point de passage de `track` : vitesse 0 à 1,0 s |
| 1,67 | 50 | Deuxième arrêt net et deuxième inversion | canette | 3 | idem (1,65 s) |
| 2,17 / 2,37 | 65 / 71 | Troisième et quatrième arrêts (balancier amorti -32 → 20 → -6 → 1,5 → 0°) : ça se lit comme un objet qui hésite, pas comme un « spin » publicitaire | canette | 2 | Courbe d'animation en aller-retour au lieu d'une rotation d'au moins 360° avec décélération |
| 0,00 à 2,40 | 0 à 71 | Le reflet spéculaire et l'ombre propre de la canette tournent avec l'étiquette, comme si la lumière tournait avec l'objet ; la silhouette, le couvercle et le fond ne bougent pas | canette | 2 | Déformation 2D d'une photo : la lumière est « cuite » dans la texture |
| 0,00 à 2,40 | 0 à 71 | La canette ne projette aucune ombre et ne crée aucun reflet sur le blazer pendant la rotation. Le menton (seul élément humain) reste parfaitement figé pendant 2,4 s : pas de respiration, pas de micro-mouvement de tête | 0 à 55 / 0 à 18 | 2 | Une seule photo (m3) utilisée comme fond pendant 72 images |
| 1,97 à 2,10 | 59 à 63 | Le citron surgit du coin du cadre en sprite plat. Sa rotation de 25° se fait dans le plan de l'image (rotation 2D), il entre à environ 45 à 60 px par image sans aucun flou de bouge : effet stroboscopique | 80 à 100 / 0 à 14 | 2 | Sprite `warpAffine`, ease-out cubique qui part à vitesse maximale |
| 2,10 à 2,37 | 63 à 71 | Le citron freine et s'immobilise en l'air, sans gravité, sans ombre sur le mur ; le masque flouté (σ 3) laisse un liseré mou | 69 à 97 / 0 à 17 | 2 | `eout()` amène la vitesse à 0 ; découpe par différence de couleur |
| 2,40 | 72 | **Saut** : passage de m3 à k02. Tout se régénère d'un coup (texture du blazer, gouttes de la canette, contour du menton, contour du citron) ; le pédoncule du citron apparaît d'un coup en (98 %, 8 %) | image entière, surtout la canette | 3 | k02 est une autre génération que m3 (pas la même plaque) et la coupe est sèche, sans raccord |
| 2,40 | 72 | Accélération brutale : le citron arrivait à vitesse 0 (fin de l'ease-out) et repart aussitôt à vitesse constante | citron | 2 | Interpolation linéaire en `u` entre les clés, sans continuité de vitesse avec le sprite |
| 2,43 à 2,97 | 73 à 89 | **Double citron** : le citron de k02 s'efface sur place à droite pendant que celui de k03 se matérialise en fondu près du menton. Aucun déplacement n'est visible, c'est un fondu enchaîné. Pic à 2,70 s (image 81) | 46 à 97 / 0 à 17 | 3 | Écart entre clés trop grand : environ 225 px de translation, environ 60° de bascule, changement d'occlusion. DIS échoue et il ne reste que le mélange |
| 2,50 à 2,83 | 75 à 85 | **Le menton fond** : la peau se transforme en pulpe de citron, la ligne de la mâchoire se dédouble, des lambeaux de peau sont étirés vers la droite. À 2,77 et 2,80 s, la pulpe et la texture de peau sont superposées dans le même citron | 40 à 62 / 0 à 12 | 3 | Le flux associe les pixels du citron à ceux du menton (couleurs proches, grand déplacement) |
| 2,47 à 2,90 | 74 à 87 | Une troisième forme fantôme, déchirée (trou en forme de citron), traverse le mur | 55 à 72 / 3 à 13 | 2 | Restes du warp de k02 et de k03 que le flux ne recolle pas |
| 2,50 à 3,00 | 75 à 90 | Le jet de jus apparaît en fondu sur toute sa hauteur au lieu de tomber depuis le citron : on ne voit ni la première goutte ni la colonne qui s'allonge | 40 à 45 / 10 à 26 | 3 | Contenu nouveau, absent de k02 : le flux ne peut rien inventer |
| 3,00 | 90 → 91 | Rupture de vitesse à 3,00 s : la zone du citron passe de 1,28 à 0,88 et celle du menton de 3,03 à 2,60 (changement brusque de cadence) | 40 à 65 / 0 à 15 | 2 | Interpolation linéaire par segment |
| 3,03 à 3,47 | 91 à 104 | **Éclaboussure en fondu** : la couronne et les gouttes « poussent » en transparence, sans trajectoire. Les gouttes sont semi-transparentes à 3,2 et 3,3 s, puis surgissent d'un coup vers 3,4 et 3,47 s | 28 à 62 / 12 à 27 | 3 | Contenu nouveau (k04), fondu pur. Pic à 3,27 s |
| 3,07 à 3,37 | 92 à 101 | Bord du citron doublé (deux écorces décalées) | 46 à 67 / 0 à 12 | 2 | Petit écart de position et d'échelle entre k03 et k04, mal suivi |
| 3,00 à 3,50 | 90 à 105 | **Jet figé** : la colonne de jus garde la même forme, seule son opacité change. Un liquide qui ne coule pas trahit immédiatement l'image fixe | 40 à 46 / 10 à 26 | 3 | Deux photos d'un jet ; aucun mouvement interne possible par flux optique |
| 3,20 à 3,47 | 96 à 104 | Menton assombri et légèrement flou sous les gouttes, contour flottant | 25 à 45 / 0 à 12 | 1 | Mélange de deux mentons légèrement différents |
| 0,00 à 3,50 | toutes | Gouttes de condensation qui « bouillent » à chaque fondu (motif différent sur chaque clé) | 16 à 52 / 25 à 92 | 1 à 2 | Chaque clé IA régénère les gouttes |
| 0,00 à 3,50 | toutes | Caméra flottante imperceptible (0,1 à 0,7 px par image) et sans parallaxe : la canette « en lévitation » et le mur bougent ensemble, comme sur une photo à plat | image entière | 2 | `camera()` : amplitudes de 2 à 5 px sur une seule image plate |
| 0,00 à 3,50 | toutes | Grain uniforme (σ ≈ 3,7) posé sur une micro-texture IA figée ; l'accentuation (USM 0,45) durcit aussi les contours fantômes | image entière | 1 | `finish()` |

---

## 3. Images clés manquantes

### 3.1 Espacement maximal recommandé
- **Liquide et éclaboussures : 0,10 s au maximum (3 images)**, et même ainsi, le flux optique ne fera jamais couler un jet. Mesure : entre k03 et k04 (0,5 s, déplacement du citron d'environ 30 px seulement), le fantôme atteint déjà 116, parce que du contenu apparaît. C'est l'apparition, et non la distance, qui casse.
- **Objet rigide qui se déplace (citron) : 0,10 à 0,13 s**, avec un déplacement d'au plus 30 à 35 px à 864 px de large (environ 4 % de la largeur) et une rotation d'au plus 15° entre deux clés. Au-delà, DIS (preset medium) perd le suivi : à 225 px et 60° en 0,6 s, on obtient un fondu pur (fantôme 200).
- **Personne et décor quasi immobiles : 0,25 à 0,5 s** suffisent, à condition que les clés partagent exactement la même plaque.
- **Condition absolue, plus importante que l'espacement** : toutes les clés de ce passage doivent être construites sur la même plaque (femme, mur, blazer, canette identiques au pixel près), et seuls le citron et le jus changent. Sinon, chaque clé ajoutée crée un « saut » de texture comme celui de 2,40 s. L'idéal : générer chaque clé par retouche de zone limitée (inpainting) à partir de la clé précédente, jamais par régénération complète.

### 3.2 Liste des clés à insérer (position dans le cadre 864×1152, quasi identique en %)
Repères fixes à conserver sur toutes : menton en haut à gauche (x 0 à 44 %, y 0 à 10 %), boucle d'oreille dorée (x 2 à 8 %, y 0 à 5 %), canette verticale (x 16 à 52 %, y 26 à 90 %, ouverture vers x 33 à 45 %, y 26 %), mur jaune, blazer jaune, aucune main dans cette tranche.

| Nom | Temps | Entre | Ce que l'image doit montrer |
|---|---|---|---|
| **C1** | 1,95 s | m3 et k02 | Uniquement si on garde l'IA pour l'entrée du citron (sinon, sprite 3D, voir section 4). Demi-citron entrant par le coin haut droit, centre (100 %, -4 %), un tiers visible, face coupée tournée vers la caméra et inclinée de 30° dans le sens horaire, flou de bouge orienté vers le bas et la gauche. Plaque identique à m3. |
| **C2** | 2,15 s | m3 et k02 | Citron centre (89 %, 5 %), face coupée inclinée de 12°, léger flou de bouge, petite ombre portée floue sur le mur en (86 %, 15 %). |
| **K2a** | 2,52 s | k02 et k03 | Citron centre (76 %, 9 %), bascule de 15° : la face coupée commence à regarder vers le bas et la gauche (vers la canette). Le bord inférieur de la pulpe porte une goutte de jus qui se forme (point brillant en (70 %, 15 %)). Aucun jet. Le citron reste entièrement à droite de la mâchoire (x > 60 %). |
| **K2b** | 2,64 s | k02 et k03 | Citron centre (70 %, 9 %), bascule de 30°. Deux gouttes détachées en chute, en (55 %, 15 %) et (51 %, 19 %), légèrement allongées verticalement. Toujours aucun contact avec le menton. |
| **K2c** | 2,76 s | k02 et k03 | Citron centre (63 %, 8 %), bascule de 45°. Un filet de jus continu part du bord de la pulpe en (50 %, 12 %) et descend jusqu'à environ y 19 %, sans encore toucher la canette ; il passe devant le blazer, devant le cou, jamais devant le menton. |
| **K2d** | 2,88 s | k02 et k03 | Citron centre (58 %, 8 %), bascule de 55° (presque la pose de k03). Le filet atteint le haut de la canette en (43 %, 26 %), sans éclaboussure : seulement un petit renflement à l'impact. |
| **K3a** | 3,12 s | k03 et k04 | Même citron que k03 (centre (56 à 57 %, 7 %)). Le jet touche l'ouverture ; première micro-couronne haute d'environ 2 % de l'image, 4 à 6 gouttelettes qui remontent jusqu'à y 22 %, entre x 38 et 50 %. |
| **K3b** | 3,25 s | k03 et k04 | Couronne à mi-hauteur : gouttes jusqu'à y 18 %, réparties entre x 32 et 56 %, deux ou trois gouttes qui retombent déjà sur le côté droit de la canette. Citron centre (58 %, 6 %). |
| **K3c** | 3,38 s | k03 et k04 | Couronne à environ 85 % de celle de k04 : gouttes jusqu'à y 13 %, entre x 28 et 60 %, les plus hautes commencent à redescendre (pour que k04 ne soit pas un sommet figé). Citron centre (59 %, 6 %) comme k04. |

Pour que le jet paraisse filmé, il faut aussi **deux variantes du jet par clé** (même position, ondulations internes différentes) en alternance, ou mieux, un vrai rendu de liquide (section 4) : un jet qui ne change de forme qu'à chaque clé reste figé.

Question à poser à l'utilisateur avant de générer : le citron reste-t-il « magique » (il flotte et se vide seul) ou doit-il être pressé par sa main (ongles jaunes et bagues, comme sur k05) ? Une main qui presse rend le jus logique, enchaîne avec k05 et ajoute de l'humain. En revanche, il faudrait alors refaire toute cette série avec la main présente.

---

## 4. Défauts de méthode (indépendants des clés) et recommandations

1. **Rotation de la canette (0 à 2,4 s)** : la déformation cylindrique d'une seule photo ne peut pas faire tourner une canette. Il n'existe pas de face arrière (d'où le miroir aux bords), le reflet tourne avec l'étiquette, le couvercle ne suit pas et la courbe fait un aller-retour avec quatre arrêts.
   → **Blender, sans hésiter.** Cylindre de canette sleek 33 cl, étiquette dépliée en texture à 360° (reconstituer le dos : code-barres, tableau nutritionnel, à générer à plat puis à vérifier), métal brossé et couvercle modélisés, gouttes en particules ou en carte de déplacement fixée à l'étiquette, éclairage HDRI chaud qui reproduit la lumière de m3 (le reflet reste fixe pendant que l'étiquette tourne), flou de mouvement activé. Animation : 1,25 à 1,5 tour avec une décélération continue jusqu'à la pose de k02, sans aller-retour. Rendu en passe RGBA, plus une ombre et un reflet coloré sur le blazer, composité sur `cles/A_plate_propre.png` (plaque sans canette, déjà disponible). Les clés suivantes (k02 et après) doivent ensuite utiliser la canette rendue dans la même pose, pour qu'elle ne change plus jamais.
2. **Entrée du citron (1,85 à 2,4 s)** : sprite plat, rotation 2D, ease-out qui s'arrête en l'air, pas de flou ni d'ombre, coupure sèche vers k02.
   → Citron en 3D dans Blender, ou au minimum un sprite avec une rotation 3D simulée (changement d'ellipse de la face coupée), un flou de bouge directionnel proportionnel à la vitesse, une ombre douce sur le mur et une trajectoire en arc. **Surtout, ne pas freiner jusqu'à 0 à 2,4 s** : la vitesse doit continuer vers K2a.
3. **Raccord m3 → k02 (2,4 s)** : deux générations différentes, donc tout scintille au raccord.
   → Une seule plaque pour toute la tranche (plaque, puis canette 3D, puis citron, puis jus en calques). Si on garde des clés IA, les générer par retouche de la seule zone du citron et du jus, puis recoller le reste depuis la plaque avec un masque.
4. **Interpolation linéaire par segment** : la vitesse change brutalement à chaque clé (2,4, 3,0 et 3,5 s).
   → Retimer avec une courbe continue sur l'ensemble des clés (spline de Catmull-Rom ou monotone sur `u` global), ou aligner les temps des clés sur une vraie trajectoire physique (chute du jus : accélération de 9,8 m/s², à l'échelle d'une canette de 11,5 cm, soit une hauteur de 16 % en environ 0,12 s).
5. **Liquide (jet et éclaboussure)** : le flux optique ne crée pas de matière, il ne fait que fondre deux photos.
   → Trois options, du meilleur au plus simple : (a) simulation de fluide dans Blender (Mantaflow ou FLIP Fluids) composée sur la plaque ; (b) modèle vidéo à partir d'images (Kling, Veo, Runway, en mode première et dernière image k03 puis k04, ou k02 puis k04) pour cette seconde seulement, puis recomposition sur la plaque fixe pour éviter qu'il déforme la canette ; (c) éléments de stock filmés (jets et splashs sur fond noir, en mode screen) teintés au jaune citron.
6. **Caméra flottante** : 0,1 à 0,7 px par image, donc inexistante à l'écran, et sans parallaxe.
   → Une vraie intention de caméra : léger travelling avant de 3 à 5 % sur 3,5 s plus une respiration à la main d'environ 4 à 8 px à 0,5 à 1 Hz, appliquée **par calque** (mur 0,6×, femme 0,8×, canette et citron 1×), pour obtenir une parallaxe 2,5D. Idéalement, utiliser une trajectoire de caméra issue d'un vrai suivi de plan tourné à la main.
7. **Grain et netteté** : un grain gaussien uniforme sur une micro-texture figée renforce l'effet « photo bruitée ». Le USM à 0,45 durcit les contours fantômes.
   → Grain de pellicule scanné (dépendant de la luminance, plus fort dans les tons moyens), accentuation réduite à 0,2, appliquée avant le grain, et flou de bouge réel sur tout ce qui bouge.
8. **Humain figé** : pendant 3,5 s, le seul élément humain (le menton) ne bouge jamais. C'est le signal numéro un du « diaporama ».
   → Respiration (épaules et revers du blazer : déplacement vertical de 0,3 à 0,5 % sur un cycle de 3 à 4 s) et micro-mouvement de tête, à obtenir via la plaque animée par un modèle image vers vidéo (plan fixe, mouvement minimal) ou par une déformation douce limitée au haut du buste. Remarque en dehors du mouvement : le cadrage au menton ne montre aucun visage, alors que la règle 5 de l'atelier en demande un.

---

## 5. Note de la tranche 0 à 3,5 s : **2 / 10**

Points forts : la matière des images clés est belle (canette perlée, lumière chaude, couleur comme environnement), le grain est bien dosé et rien ne se déchire en dehors des transitions. Points faibles : la rotation est un balancier à quatre arrêts avec des bords en miroir, le citron s'arrête en l'air puis fait un saut, la seconde 2,4 à 3,0 est un fondu enchaîné à double citron dans lequel le menton fond, et le jus et l'éclaboussure apparaissent en transparence au lieu de couler. C'est exactement le « diaporama » que décrit le client.
Pour un 9/10 : canette en 3D (Blender), plaque unique, citron et liquide simulés ou générés en vidéo, puis composés, 7 clés intermédiaires si l'on reste en interpolation (K2a à K2d, K3a à K3c, avec C1 et C2 en option), courbe de temps continue et vraie caméra avec parallaxe.
