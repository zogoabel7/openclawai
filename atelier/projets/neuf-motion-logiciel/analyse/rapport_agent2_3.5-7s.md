# Rapport VFX, agent 2 : tranche 3,50 s à 7,00 s (images 105 à 210)

Vidéo analysée : `livrables/NEUF_pub_coca_10s_v1.mp4` (1080×1440, 30 i/s). Les 106 images ont été extraites et regardées une par une, en planches de 8 puis en recadrages du visage, de la main et des bagues (24 par planche). Les images fautives sont dans `analyse/fantomes/a2_t*.png`.

Clés utilisées par `build_pub.py` dans la tranche : K04 (3,50), K05 (4,00), K05b (4,25), K05c (4,33), K05d (4,42), K06 (4,50), K08 (5,50), K09 (6,20), K10 (7,00). Chaque image intermédiaire vaut `warp(A, flux, u)·(1-u) + warp(B, flux inverse, 1-u)·u`, avec u linéaire en temps.

---

## 1. Mesures automatiques (résumé)

Le flux optique est mesuré avec DIS entre images consécutives, en pixels pour une image de 1080 de large. Le « fantôme » est l'écart moyen entre les deux images déformées que le script mélange (0-255), pondéré par la visibilité du mélange. Les zones (x/y) sont exprimées en % de l'image.

| Passage | Flux médian (px/image) | Flux p95 | Fantôme max (zone la plus touchée) | Erreur aller-retour du flux p95 | Amplitude max du flux entre les 2 clés |
|---|---|---|---|---|---|
| K04→K05 (3,50-4,00) | 0,7-0,9 | 10 → 5 | **20/255 sur la main**, 15 sur le haut du visage | **122 px** (aucune correspondance) | 165 px (19 % de la largeur) |
| K05→K05b (4,00-4,25) | **10-13** | 18-21 | **20/255 sur la canette** (4,10 s) | 29 px | 127 px |
| K05b→K05c (4,25-4,33) | 9-15 | 17-27 | 7/255 | 19 px | 59 px |
| K05c→K05d (4,33-4,42) | 12 | 28-31 | 10/255 visage et main | 52 px | 82 px |
| K05d→K06 (4,42-4,50) | **15** | 33 | 13/255 main et canette | 39 px | 75 px |
| K06→K08 (4,50-5,50) | **0,21-0,46** | 2,3-2,9 | 3-5/255 visage | 3 px | **8 px (1 %)** |
| K08→K09 (5,50-6,20) | 0,55-0,73 | 2,4-3,0 | 4/255 visage | 3 px | 14 px |
| K09→K10 (6,20-7,00) | 0,61-0,86 | 2,3-2,8 | 5/255 bouche et yeux | 4 px | 15 px |

Ce que disent les chiffres :
- **Vitesse en dents de scie.** De 4,03 à 4,50 s, le flux médian vaut 10 à 15 px par image. De 4,53 à 7,00 s, il retombe à 0,2-0,8 px par image, soit **50 à 70 fois moins**. Le grain seul explique à peu près le même écart de pixels (1,4-2,6). Pendant 2,5 s, l'image est donc pratiquement une photo fixe. **C'est la cause principale du verdict « diaporama ».**
- **À-coups aux clés.** La vitesse est multipliée par 14 à 4,00 s (0,8 → 11 px) et divisée par 70 à 4,50 s (15 → 0,21 px).
- **Le visage « pompe ».** Sa netteté (variance du laplacien, grain filtré) vaut 16-17 sur les clés et descend à 13,4-13,9 au milieu de chaque segment, à 5,8 s et à 6,5 s. Le visage devient donc flou puis net à chaque clé, sur un cycle de 0,7-1 s.
- **Canette brouillée.** À 4,10-4,17 s, sa netteté chute de 60 à 32 (dédoublement).
- **Main brouillée.** À 4,37-4,43 s, sa netteté tombe de 31 à 13,5 (main fondue).
- **Gouttes en l'air** (zone x 45-98 %, y 0-60 %) : 73 sont détectées à 4,50 s, 23 à 7,00 s. Elles **s'effacent en fondu au lieu de tomber**.
- **Reflets des bagues.** Pas de scintillement image à image après 4,50 s (variation de 0,1 à 3,7 %). Mais les reflets ne bougent pas du tout, ce qui trahit une matière figée. Ils sautent de ×6 à 4,50 s (changement de prise).
- **Timing des clés.** K05b (4,25 s = image 127,5) et K05d (4,42 s = image 132,6) **ne sont jamais affichées nettes** : elles tombent entre deux images. On ne voit que des mélanges.
- **Couleur et lumière** stables (L du mur entre 147 et 152) : pas de défaut de ce côté.

---

## 2. Tableau chronologique des défauts

Gravité : 1 = visible à l'œil exercé, 2 = visible par le client, 3 = casse l'illusion de vidéo.

| Temps (s) | Image n° | Défaut | Zone (x / y en %) | Grav. | Cause probable |
|---|---|---|---|---|---|
| 3,53 – 3,97 | 106-119 | **La main apparaît en fondu enchaîné**, transparente : on voit le blazer à travers les doigts. Elle ne fait aucun trajet, ne vient de nulle part et n'est reliée à aucun bras. Pic à 3,73-3,77 (u = 0,5). | 52-80 / 45-88 | 3 | La main existe dans K05 et pas dans K04 : le flux n'a rien à suivre (erreur aller-retour de 122 px) et le mélange devient un fondu. |
| 3,57 – 3,90 | 107-117 | **Le citron et le jet de jus se dissolvent sur place** au lieu de sortir du cadre. Un citron semi-transparent reste « collé » en haut à droite. | 42-75 / 0-25 | 3 | Le citron n'est que dans K04 : même cause. Il n'existe aucune clé où il sort du cadre. |
| 3,50 – 4,00 | 105-120 | La couronne d'éclaboussure change de forme par fondu, sans trajectoire. Les gouttes du cou apparaissent et disparaissent. | 15-60 / 5-30 | 2 | Les gouttes ne se correspondent pas d'une clé à l'autre : le flux de 165 px part au hasard. |
| 3,50 – 4,00 | 105-120 | La canette flotte sans personne pour la tenir. À 4,00 s, la main est à côté sans la toucher. | 15-80 / 25-91 | 2 | Contenu des clés (K04 et K05 : canette en lévitation). |
| 4,00 → 4,03 | 120→121 | **À-coup de démarrage** : la vitesse passe de 0,8 à 11 px par image d'une image à l'autre (×14). | toute l'image | 3 | Interpolation linéaire par segment, sans continuité de vitesse ni accélération. |
| 4,03 – 4,23 | 121-127 | **Zoom arrière fabriqué par le flux, avec dédoublements.** « Limón » est écrit deux fois. Le rebord de la canette est double. L'ongle de l'index est dédoublé. Le revers du blazer a un double contour, le menton aussi. Pic à 4,10. | Limón 30-40 / 25-30 ; rebord 18-50 / 27-33 ; ongle 55-60 / 37-40 ; revers 2-10 / 28-35 ; menton 40-55 / 2-8 | 3 | Le changement d'échelle (canette de 66 % à 50 % de la hauteur) a été demandé à Gemini au lieu d'être fait en code. Un mouvement de caméra n'a rien à faire dans un morphing. |
| 4,03 – 4,20 | 121-126 | La couronne d'éclaboussure fond puis se reforme, plus petite. | 15-60 / 10-30 | 2 | Aucune correspondance entre les éclaboussures des deux clés. |
| 4,25 – 4,42 | 127-133 | **Stroboscope** : 2 à 3 images par segment, et les clés K05b et K05d ne sont jamais montrées nettes. La tête tourne par saccades. | visage 25-55 / 0-20 | 2 | Clés trop serrées par rapport à la cadence, et posées hors de la grille de 1/30 s. |
| 4,37 | 131 | **Joue « déchirée »** (cassure du contour). Boucle d'oreille gauche dédoublée, boucle droite translucide. | joue 45-50 / 0-5 ; boucle G 5-12 / 3-12 ; boucle D 42-48 / 12-18 | 3 | Grand mouvement de la tête (82 px) entre K05c et K05d : le flux se replie sur lui-même. |
| 4,40 | 132 | Majeur transparent : le blazer se voit à travers. | 55-62 / 55-65 | 2 | Occlusion main/blazer non résolue par le flux. |
| 4,43 | 133 | Doigts fondus, bague étirée en ruban, canette visible à travers les phalanges. | 45-62 / 50-80 | 3 | Changement de prise (côté → face) sans clé intermédiaire. |
| 4,47 | 134 | **Pire image de la tranche** : main entière fantôme. Doigts en double, ongles qui bavent comme de la cire, bagues fondues, canette visible à travers la main. | 40-62 / 48-88 | 3 | Même cause : passage de la main posée sur le côté (K05d) à la main posée sur la face (K06) en 2,4 images. |
| 4,42 – 4,50 | 133-135 | **Saut de cadrage et de pose** : la tête pivote d'environ 20°, le visage entier apparaît, le visage glisse de 15 % vers la gauche, la main change de prise, le tout en 0,08 s. On croit à une coupe de montage ratée. | toute l'image | 3 | K06 vient d'une autre conversation Gemini (cadrage « C3 ») : aucune continuité avec K05d. |
| 4,37 – 4,50 | 131-135 | **Continuité** : la boucle d'oreille gauche passe d'un gros anneau unique à un double anneau empilé. Les gouttes sur le cou disparaissent. | boucle 3-12 / 3-15 ; cou 10-45 / 15-25 | 2 | Dérive de Gemini entre les générations (identité des accessoires non verrouillée). |
| 4,50 | 135 | **Arrêt brutal** : la vitesse est divisée par 70 (15 → 0,21 px par image). Le corps en plein mouvement se fige net. | toute l'image | 3 | Clé suivante à 1 s de distance et presque identique (8 px de flux en tout). |
| 4,53 – 5,50 | 136-165 | **Pose figée pendant 1 s.** Tête, épaules, main et canette immobiles. Seule bouge la caméra flottante, qui déplace toute l'image en bloc, comme une photo sous verre. | toute l'image | 3 | K06 et K08 sont quasi identiques : aucune respiration, aucun micro-mouvement. |
| 4,53 – 7,00 | 136-210 | **Gouttes suspendues immobiles, puis effacées en fondu** (73 → 23 détectées). La traînée près de la canette s'évapore vers 6,6-6,9 s sans tomber. | 38-98 / 0-60 | 2 | Gemini en met moins à chaque clé, et le mélange les fait pâlir. Aucune physique. |
| 4,53 – 7,00 | toutes | **Netteté du visage qui pompe** : 17 sur la clé, 13,4 à mi-segment, puis 17 à nouveau. Elle trahit le rythme des clés. | visage 8-50 / 0-25 | 1 | Le mélange de deux images légèrement décalées crée un flou à u = 0,5. |
| 5,50 – 6,20 | 165-186 | Le sourire « pousse » par fondu, sans le moindre mouvement de la tête, des épaules ni du cou. Les joues montent seules, comme un masque. | bouche 30-45 / 6-14 | 2 | 14 px de flux en tout sur 0,7 s, linéaire. |
| 6,33 – 6,67 | 190-200 | **Dents fantômes** : les dents apparaissent en fondu à travers les lèvres fermées. Les paupières s'ouvrent par fondu (cils dédoublés à 6,43-6,60). | dents 30-45 / 8-12 ; yeux 25-50 / 0-4 | 3 | Changement de topologie (lèvres qui s'entrouvrent, yeux qui s'ouvrent) sans aucune clé intermédiaire. |
| 4,50 – 7,00 | toutes | Cadrage : yeux collés au bord haut et haut de la tête coupé. L'ouverture des yeux, moment émotionnel clé, se joue à moitié hors champ. | 20-50 / 0-4 | 2 | Composition de K06 à K10. |
| 3,50 – 7,00 | toutes | Le grain change à chaque image alors que la matière en dessous reste figée : on lit « photo + filtre » et non pellicule. Le vignettage est fixe. | toute l'image | 2 | Le grain est la seule chose qui « vit ». |

Images copiées dans `analyse/fantomes/` :
`a2_t0357_main_apparait_en_transparence`, `a2_t0367_main_fantome_citron_qui_fond`, `a2_t0373_main_semi_transparente_pic_fantome`, `a2_t0377_citron_et_jet_dissous_sur_place`, `a2_t0403_saut_vitesse_x14_debut_zoom_arriere`, `a2_t0410_texte_limon_double_ongle_double_revers_double`, `a2_t0417_rebord_canette_double_eclaboussure_fondue`, `a2_t0427_gouttes_cou_apparaissent_tete_tourne`, `a2_t0437_joue_dechiree_boucle_oreille_doublee`, `a2_t0440_majeur_transparent`, `a2_t0443_doigts_fondus_bague_etiree`, `a2_t0447_main_fondue_fantome_majeur`, `a2_t0450_arret_brutal_vitesse_div70_boucle_double`, `a2_t0500_pose_figee_gouttes_suspendues`, `a2_t0583_pose_figee_sourire_en_fondu`, `a2_t0643_dents_fantomes_a_travers_levres`, `a2_t0660_dents_et_yeux_en_fondu`, `a2_t0677_gouttes_qui_disparaissent_au_lieu_de_tomber` (tous en `.png`).

---

## 3. Diagnostic de fond

La tranche a deux maladies opposées :
1. **3,5-4,5 s : trop de mouvement, pas assez de clés.** Une main apparaît, un citron disparaît, la caméra recule, la tête pivote et la main change de prise : cinq actions en une seconde, et l'interpolation n'a aucune image intermédiaire pour aucune d'elles. Chaque apparition ou disparition devient un fondu, et chaque grand déplacement devient un fantôme.
2. **4,5-7,0 s : pas de mouvement du tout.** Les quatre clés sont quasi identiques (8 à 15 px de différence sur une seconde). Seuls la bouche et les yeux changent, par fondu. Le reste est une photo qui flotte.

Le temps est mal réparti : la partie qui bouge a 1 s, la partie figée en a 2,5. **Il faut redistribuer : 1,3 s pour l'action (prise de la canette) et 2,2 s de « vie » (sourire et regard), avec un corps qui bouge en continu.**

---

## 4. Images clés manquantes

### Espacement maximal recommandé
- **Règle physique.** Entre deux clés voisines, aucun élément ne doit bouger de plus de **3 % de la largeur** (environ 30 px en 1080), et **rien ne doit apparaître ni disparaître** : pas de main qui entre, de dents, d'œil qui s'ouvre ni de goutte. Au-delà, le flux DIS échoue : erreur aller-retour > 20 px, ce qu'on mesure dès que l'amplitude dépasse environ 60 px.
- **Traduction en temps :**
  - action rapide (main, prise, citron, éclaboussure) : **une clé toutes les 0,10 à 0,13 s (3-4 images)** ;
  - tête, sourire, regard : **une clé toutes les 0,20 à 0,25 s (6-7 images)** ;
  - pose « calme » : **au plus 0,33 s**, mais avec un vrai déplacement (respiration, balancement).
- **Changements de topologie** (lèvres qui s'entrouvrent, paupières qui s'ouvrent, doigts qui passent devant la canette) : une clé **au début, au milieu et à la fin** du changement.
- Toutes les clés doivent tomber **sur la grille de 1/30 s** (3,500 ; 3,633 ; 3,767…), sinon elles ne sont jamais affichées nettes.

### Recalage proposé de la tranche (clés existantes déplacées)
K04 3,50 · K05 4,00 · K05b 4,23 · K05c 4,33 · K05d 4,43 · **K06 déplacée à 4,83** · K08 5,50 · K09 6,20 · K10 7,00.

**Mieux encore (fortement recommandé) :** régénérer K05b, K05c et K05d **au même cadrage que K05** (canette à 66 % de la hauteur), puis faire le recul de caméra **en code** (mise à l'échelle 1 → 0,78 avec ease-in-out entre 4,0 et 4,8 s). Le flux ne gère alors que le geste, sans le zoom, et le texte « Limón » cesse de se dédoubler.

### Liste des clés à ajouter (14 images)
Les positions sont en % de l'image finale (x depuis la gauche, y depuis le haut). Pour toutes : même mur, même blazer, même lumière, même visage que M1, mêmes bagues et mêmes ongles jaunes, une seule canette, aucun texte ajouté. Boucles d'oreilles : **gros anneau doré unique** de chaque côté, à verrouiller partout (K06-K10 ont un double anneau à gauche, à corriger aussi).

| # | Nom | Temps | Entre | Ce que l'image doit montrer |
|---|---|---|---|---|
| 1 | K04a | 3,633 | K04 → K05 | Canette identique à K04 (x 15-52 %, rebord y 25 %, fond y 91 %). **Le citron remonte et sort** : x 58-92 %, y -8 à 6 % (à moitié coupé par le bord haut), tourné de 15°, 2-3 dernières gouttes de jus qui tombent vers x 45 %, y 12-22 %. **La couronne d'éclaboussure commence** : 5 % de haut au-dessus du rebord (y 20-25 %), x 18-48 %. **Main** : seuls les bouts des doigts entrent par le bas à droite, x 72-92 %, y 88-100 %, doigts détendus, légèrement pliés, deux ongles jaunes visibles. Menton et cou en haut (y 0-10 %), immobiles. |
| 2 | K04b | 3,767 | K04 → K05 | Citron hors cadre, plus de jet. Couronne d'éclaboussure à son maximum de hauteur (rebord → y 12 %, x 15-60 %), une dizaine de gouttes nettes détachées vers x 55-70 %, y 5-20 %. **Main** à mi-chemin, qui monte en diagonale vers la canette : x 62-90 %, y 62-100 %, poignet et manche du blazer visibles en bas à droite (y 92-100 %), doigts mi-ouverts orientés vers la gauche, index tendu en tête, bagues visibles sur 3 doigts. Léger flou de bougé sur les doigts (2 % de traînée vers le bas à droite). |
| 3 | K04c | 3,900 | K04 → K05 | **Main** presque arrivée : x 55-82 %, y 50-92 %, doigts ouverts en « C » à 3 % du bord droit de la canette (index à x 54 %, y 48 %). Couronne qui retombe : hauteur réduite d'un tiers (y 16-27 %), gouttes déplacées de 3 % vers le bas par rapport à K04b. Canette inchangée. |
| 4 | K05a | 4,100 | K05 → K05b | Le bout de l'index et du majeur **touche** le bord droit de la canette (x 50 %, y 48-62 %), les autres doigts encore dans le vide. La canette se soulève de 1 % sous l'effet de la prise. Éclaboussure retombée sous forme de gouttes posées sur le rebord. Si le recul est fait en code : même cadrage que K05. Sinon : canette à 61 % de la hauteur (rebord y 28 %, fond y 89 %, x 18-50 %), lèvres fermées qui apparaissent au bord haut (y 0-3 %). |
| 5 | K05a2 | 4,167 | K05 → K05b | Quatre doigts refermés sur le bord droit de la canette, ongle de l'index à x 48 %, y 47 %, bagues à x 56-62 %. Si le recul n'est pas fait en code : canette à 55 % de la hauteur (rebord y 31 %, fond y 86 %, x 22-50 %), lèvres à y 2-6 %, menton à y 10 %. Tête droite, bouche neutre. |
| 6 | K05e | 4,533 | K05d → K06 (recalée à 4,83) | **Début du changement de prise** : le poignet tourne, l'index et le majeur glissent du bord droit vers la face de la canette (ongles à x 40-45 %, y 60-68 %), l'annulaire et l'auriculaire restent sur le bord (x 47 %). **Tête** : premier tiers de la rotation vers l'épaule gauche de l'image, centre du visage à x 40 %, menton à y 16 %, yeux fermés (cils à y 0-2 %), lèvres fermées. Épaules immobiles. |
| 7 | K05f | 4,633 | K05d → K06 | Trois doigts sur la face de la canette (ongles à x 34-42 %, y 58-80 %), l'auriculaire arrive, bagues à x 50-58 %. Tête aux deux tiers de la rotation : centre du visage à x 35 %, menton à y 19 %, nez visible à y 7 %, yeux fermés (y 2-4 %). Épaule droite de la femme (côté gauche de l'image) abaissée de 1 %. |
| 8 | K05g | 4,733 | K05d → K06 | Prise de face presque finale, comme K06 mais les doigts écartés de 1 % (ils se serrent ensuite) et la canette 1 % plus bas. Tête à 90 % de la pose de K06, menton à y 21 %, petite inspiration (revers du blazer +0,5 %). |
| 9 | K07 | 5,167 | K06 (4,83) → K08 | Sourire 20 %, lèvres fermées. **La tête se relève de 1,5 %** (menton à y 20,5 %) et tourne de 2° vers la caméra, cils qui frémissent (yeux toujours fermés). Canette remontée de 1 %, doigts serrés (plis des phalanges plus marqués). Gouttes en l'air descendues de 3-4 % par rapport à K06 (ou supprimées si les gouttes passent en code, voir § 5). |
| 10 | K08a | 5,733 | K08 → K09 | Sourire 42 %. **Les yeux commencent à s'ouvrir** : fente de 1 mm, iris pas encore visible. Tête tournée de 3° de plus vers la caméra, menton à y 20 %. Épaule droite de la femme (côté gauche de l'image) relâchée de 1 %, poitrine en inspiration (+0,5 %). |
| 11 | K08b | 5,967 | K08 → K09 | Sourire 50 %, pommettes levées. Yeux à moitié ouverts, iris visible sous la paupière, regard posé sur la canette. Tête inclinée de 4° vers la canette, cou légèrement allongé. Canette inclinée de 2° vers la femme. |
| 12 | K09a | 6,400 | K09 → K10 | **Les lèvres s'entrouvrent** : 1 % d'espace sombre, dents **pas encore visibles**. Sourire 62 %. Yeux ouverts à 60 %, regard qui remonte entre la canette et l'objectif. La tête commence à se relever (menton y 21 % → 20 %). |
| 13 | K09b | 6,600 | K09 → K10 | Bord des incisives supérieures visible (environ 30 % de la hauteur des dents de K10, soit environ 0,6 % de l'image), sourire 70 %. Yeux ouverts à 85 %, regard juste sous l'objectif. Tête tournée de 2° vers la caméra. Épaules qui montent de 0,5 % (début de rire). |
| 14 | K09c | 6,800 | K09 → K10 | Dents visibles à 70 %, sourire 75 %. Yeux grands ouverts, regard dans l'objectif. Épaules +1 %, et la canette monte de 1 % avec la main. Petit plissement du coin des yeux. |

**Total : 14 nouvelles images clés dans ma tranche** (3 entre K04 et K05, 2 entre K05 et K05b, 3 pour le changement de prise, 1 entre K06 et K08, 2 entre K08 et K09, 3 entre K09 et K10), plus K05b, K05c et K05d à régénérer au cadrage de K05 si le recul passe en code. Il faut aussi corriger les boucles d'oreilles de K06 à K10, et remonter le cadrage de K06 à K10 de 4-5 % (les yeux ne doivent pas toucher le bord haut).

---

## 5. Défauts de méthode et recommandations techniques

**Défauts**
1. **Interpolation linéaire par segment.** La vitesse est constante dans un segment et casse à chaque clé (×14 à 4,00 s, ÷70 à 4,50 s). Un corps réel accélère et décélère, et ses membres n'arrivent pas tous en même temps.
2. **Le mélange `warp(A)·(1-u) + warp(B)·u` reste un fondu enchaîné.** Dès que le flux est faux (apparition, occlusion, rotation), on voit deux images superposées. C'est inévitable pour la main de K05, le citron, les dents et les yeux.
3. **Mouvement de caméra demandé à l'IA** (K05 → K05b → K06 changent d'échelle et de cadrage). Gemini ne garde ni l'échelle ni la position, ce qui oblige le flux à « zoomer » des textures et dédouble le texte.
4. **Aucune respiration ni micro-mouvement** : entre 4,5 et 7 s, le corps est un bloc. La caméra flottante (sinusoïdes de 2-5 px) déplace l'image **entière**, sans parallaxe entre la femme et le mur : c'est ce qui donne l'impression d'une « photo sous verre ».
5. **Gouttes et éclaboussure dessinées dans chaque clé** : elles ne peuvent ni correspondre ni tomber.
6. **Grain** : seul élément vivant sur une matière figée. Il souligne l'immobilité au lieu de la masquer.
7. **Clés hors de la grille de 1/30 s** (4,25 et 4,42) : jamais affichées nettes.

**Recommandations concrètes**
1. **Passer à une vraie génération vidéo pour les gestes** (la prise de la canette, de 3,5 à 4,8 s). Un modèle image-vers-vidéo avec image de début et image de fin (Kling, Veo, Runway, Luma) sait faire entrer une main, refermer des doigts et tourner une tête. DIS ne le pourra jamais. Les clés Gemini servent alors de première et dernière image par tranches de 0,5 à 1 s, et on garde le meilleur rendu.
2. **Si on reste sur l'interpolation :**
   - remplacer DIS + fondu par **RIFE ou FILM** (gestion des occlusions), appliqué **récursivement** entre clés rapprochées ;
   - remplacer le u linéaire par une **courbe de temps continue sur toutes les clés** (Catmull-Rom ou Hermite sur le temps, vitesse continue aux clés) ;
   - ajouter un **décalage par zone** : la main arrive 2-3 images avant la tête, la tête 2 images avant le sourire (chevauchement d'action, « overlap » au sens de l'animation).
3. **Caméra en code et en couches.** Détourer la femme (masque de segmentation) et la séparer du mur. Faire le recul (4,0-4,8 s) et la flottaison en 2,5D, avec une parallaxe de 1-2 % entre la femme et le mur. Le recul se fait par mise à l'échelle en code, jamais par génération.
4. **Respiration et micro-mouvements en code.** Appliquer une déformation par maillage locale :
   - cage thoracique et revers : ±0,5 % à 0,25 Hz ;
   - tête : balancement de 0,3-0,6° à 0,4 Hz plus un léger bruit de Perlin ;
   - épaules : décalage d'une demi-période par rapport à la respiration ;
   - main : micro-tremblement de 1-2 px.
   Tout cela par-dessus l'interpolation, pour que rien ne soit jamais immobile.
5. **Gouttes, éclaboussure et condensation hors des clés.** Il faut les retirer des images Gemini (clés propres) et les ajouter :
   - soit dans **Blender** (système de particules ou FLIP fluids pour la couronne d'éclaboussure, ralenti ×4 avec gravité, rendu avec passe de réfraction sur fond jaune, puis composité) ;
   - soit avec de **vraies séquences d'éclaboussures sur fond noir** (banque d'images), en mode « écran ».
   Les gouttes tombent alors, tournent, accrochent la lumière et sortent du cadre au lieu de s'évaporer.
6. **Canette dans Blender.** Modèle 3D d'une canette slim de 330 ml, texture de l'étiquette réelle, condensation en carte de normales, reflets HDRI jaunes. Elle est ensuite suivie et collée sur la main (suivi plan dans Blender ou Mocha). On gagne un texte qui ne se dédouble jamais, une rotation réelle (avant 2,4 s aussi) et des reflets qui bougent avec la caméra.
7. **Grain** : garder un grain qui change à chaque image, mais réduire son amplitude (5,5 → 3,5). Ajouter un très léger flou de bougé directionnel, calculé à partir du flux, sur les éléments rapides (main entre 3,6 et 3,9 s, tête entre 4,4 et 4,8 s). Un 180° d'obturateur à 30 i/s donne environ 50 % du déplacement en flou.
8. **Contrôle qualité automatique** à chaque rendu : rejeter tout segment où l'erreur aller-retour du flux dépasse 20 px au p95, où l'amplitude dépasse 3 % de la largeur entre clés, ou où le flux médian change de plus de ×2 d'une image à l'autre.

---

## 6. Note de la tranche

**2/10.**
- 3,5-4,5 s (1/10) : main fantôme qui apparaît en fondu, citron qui fond, texte dédoublé, main fondue à 4,47 s, saut de pose ressenti comme une coupe ratée.
- 4,5-7,0 s (3/10) : les images sont belles une par une, mais c'est une photo figée pendant 2,5 s, avec des dents et des yeux qui apparaissent en fondu et des gouttes qui s'évaporent.

Le client a raison : c'est un diaporama de belles photos reliées par des fondus déformés. Pour atteindre 9/10, il faut les 14 clés ci-dessus, la caméra et les gouttes faites en code ou dans Blender, et une génération vidéo pour le changement de prise.
