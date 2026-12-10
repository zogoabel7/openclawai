# Rapport VFX, agent 3 : tranche 7,00 s à 10,00 s (images 210 à 299)

Vidéo analysée : `livrables/NEUF_pub_coca_10s_v1.mp4` (1080×1440, 30 i/s). Script : `build_pub.py`.
Méthode : les 90 images ont été extraites en PNG, puis mesurées une à une (flux optique DIS entre images successives, résidu après recalage, netteté laplacienne par zone, carte de fantôme recalculée à partir du script, c'est-à-dire l'écart entre les deux images déformées qui sont fondues, Lab moyen, mur). Ensuite, inspection visuelle sur 9 planches-contact de 10 images, avec recadrages zoomés sur la canette, les bagues, le visage, les fondus du macro et la fin.
Images fautives copiées dans `analyse/fantomes/a3_tXXXX_*.png` (78 images).

Toutes les positions sont en % de l'image (x de gauche à droite, y de haut en bas). Pour les défauts, il s'agit de l'image de sortie. Pour les clés, du cadre de l'image clé en 864×1152.

---

## 1. Ce que fait réellement le script sur cette tranche

| Plage | Méthode | Constat chiffré |
|---|---|---|
| 7,00 → 7,70 | Flux DIS + fondu 50/50 linéaire k10 → k10b → k10c → k11 | Vitesse constante dans chaque segment, aucun lissage. La canette est quasi immobile (≤ 1 px/image), alors que la tête glisse d'un bloc (+3 ; +5 px/image) pendant 21 images. |
| 7,70 → 8,10 | Idem k11 → k14 (0,40 s, un seul segment) | Jusqu'à **27 % de l'image en fantôme** (écart > 12 niveaux) à 7,90 s. La netteté tombe de 19,9 à 12,2. |
| 8,10 | Bascule de `seq_keys` vers `seq_end` | **Arrêt total d'une image** (flux 5,3 → 1,07 px), puis redémarrage. |
| 8,10 → 8,57 | Zoom numérique sur k14 (×1 → ×4,2, courbe u^2,2), flou radial à 7 copies, fondu vers k13 de 8,44 à 8,56 | Agrandissement réel jusqu'à **×5,3** (zone source de 205 px étalée sur 1080 px). Vitesse jusqu'à 104 px/image (moyenne), 262 px au 99,5e centile. |
| 8,57 → 9,00 | k13 tenue, zoom de +6 % | 2,4 px/image, image quasi figée pendant 13 images. |
| 9,00 → 9,70 | Recul numérique sur k15 (×4,37 → ×1, `eout`), fondu k13 → k15 de 9,00 à 9,12 | Départ à pleine vitesse : **2,5 → 95 px/image en une image**. |
| 9,70 → 10,00 | k15 fixe, seulement caméra flottante et grain | Flux < 1,1 px/image pendant 11 images (dès 9,63 s) : **photo**. |

---

## 2. Tableau chronologique des défauts

Gravité : 1 = visible à l'arrêt sur image, 2 = visible en lecture par un œil attentif, 3 = saute aux yeux en lecture normale.

| Temps (s) | Image(s) | Défaut | Zone (x %, y %) | Grav. | Cause probable |
|---|---|---|---|---|---|
| 7,00 → 7,70 | 210-231 | La tête glisse en diagonale à vitesse constante (+3 ; +5 px/image), alors que la canette et la main restent figées (≤ 1 px/image). On dirait un visage découpé qui coulisse sur un corps immobile. | visage 30-75 / 0-25 | 2 | Les clés k10 → k11 changent surtout la tête, et l'interpolation est linéaire. Aucun mouvement secondaire (épaules, respiration, poignet). |
| 7,03 → 7,17 | 211-215 | Bord supérieur de la canette **dédoublé** (deuxième cerclage gris translucide). Les gouttes en l'air (haut-gauche) s'effacent en fondu au lieu de tomber. | 24-30 / 35-40 ; gouttes 3-8 / 15-30 | 2 | k10 et k10b ne placent pas le haut de la canette au même endroit. Les gouttes n'ont pas de correspondance, d'où le fondu. |
| 7,13 → 7,20 | 214-216 | Ongles et phalanges légèrement doublés, bagues molles. | 40-55 / 45-70 | 1 | Fondu de deux déformations imparfaites. |
| 7,23 | 217 | Changement de vitesse à la clé k10b (pic de flux au 99,5e centile à 31 px à l'image 218). | ensemble | 1 | Interpolation linéaire par segment : vitesse discontinue à chaque clé. |
| **7,27 → 7,43** | 218-223 | **Canette fantôme** : un deuxième haut de canette translucide flotte sur le revers gauche. Le revers et le cou « fondent », avec une découpe en escalier au bord du cou. Pic de fantôme de 111 niveaux à 7,33 s, 12,5 % de l'image touchée. | 14-30 / 20-50 | **3** | k10b et k10c : la canette et le revers ont bougé de plusieurs dizaines de px sans cohérence de forme. Le DIS n'apparie pas, le fondu montre les deux. |
| 7,50 → 7,63 | 225-229 | Cerclage de la canette doublé, éclaboussure translucide au-dessus de la canette, gouttes qui apparaissent par transparence (k11 a des gouttes à gauche, k10c n'en a pas). Pic de 146 niveaux à 7,57 s. | 25-35 / 34-40 ; gouttes 2-10 / 15-35 | **3** | Clés incohérentes (gouttes, cerclage). |
| 7,70 → 7,73 | 231-232 | **À-coup** : la canette passe de (+0,3 ; +1,2) à (−3,9 ; −2,7) px/image en une image, et la main de (+0,2 ; +0,8) à (−5,6 ; −2,6). Le mouvement s'inverse d'un coup. | 15-60 / 35-85 | **3** | Pas d'adoucissement au passage d'une clé, les segments sont indépendants. |
| **7,77 → 8,03** | 233-241 | **Bagues fondues** : anneaux dorés translucides qui flottent au-dessus des doigts, métal « liquide ». Haut de canette doublé avec une flaque translucide. Gouttes qui apparaissent à droite par fondu. Visage mou (netteté 12 contre 19). Jusqu'à 27 % de l'image en fantôme (7,90 s). | bagues 40-58 / 42-72 ; canette 20-40 / 33-40 ; visage 30-70 / 5-30 | **3** | k11 → k14 en un seul segment de 0,40 s avec **changement de cadrage** (recul : le visage passe de 30 % à 28 % de largeur), déplacement de la canette (−6 % en x), **jeu de bagues différent** et expression différente (sourire → éclat de rire). Le flux optique ne peut pas inventer une bouche qui s'ouvre ni des bagues qui changent. |
| 8,10 | 243 | **Dérive d'identité** sur k14 : visage plus rond et plus large, crâne plus large, sourcils et implantation différents, créoles plus petites. On a l'impression d'une autre femme. | visage 35-65 / 3-30 | 2 | k14 générée sans référence stricte du visage k11. |
| **8,10 → 8,13** | 243-244 | **Arrêt d'une image** : flux de 1,07 px contre 5,3 avant. Le mouvement meurt, puis le zoom repart. | toute l'image | **3** | Raccord `seq_keys` → `seq_end` : k14 posée à s = 1 et la croissance u^2,2 vaut ≈ 0 au départ. |
| 8,13 → 8,43 | 245-253 | Zoom numérique ×1,3 → ×2,6 : le visage devient bouillie (netteté du visage de 7,7 à 3,4). Le flou radial à 7 copies crée des **échos en escalier** (bouche et dents répétées sur 248-250). Pas de parallaxe : mur, blazer et visage grossissent exactement ensemble, comme un « Ken Burns ». | visage 20-70 / 0-35, tout le cadre | **3** | Agrandissement d'une image de 864 px. Flou par 7 superpositions au lieu d'un vrai flou de mouvement. Aucune vraie caméra. |
| **8,47 → 8,53** | 254-256 | **Double lettrage** « Coca-Cola » et « ZERO AZÚCAR », doigts fantômes à travers la canette, pastille rouge « SABORES » qui s'efface, mention « Limón » qui disparaît. **Saut colorimétrique** : a* passe de 146 à 137, la scène orangée devient jaune citron. | lettrage 0-100 / 0-55 ; main 45-100 / 50-100 | **3** | Fondu de 120 ms entre k14 agrandie et k13 alors que le recalage n'est qu'une translation et une échelle : il reste **≈ 6-7° de rotation et 58 px de décalage** (ECC mesuré). k13 n'a ni pastille rouge ni « Limón » (étiquette différente) et un étalonnage différent. |
| **8,57** | 257 | **Saut de netteté** (laplacien de 6 à 30 en une image) et **arrêt sec** de la plongée (74 → 2,5 px/image). On voit clairement le passage d'une image floue à une autre photo. | toute l'image | **3** | Le fondu se termine sur k13 native, nette, alors que l'image d'avant est un agrandissement ×4,7. Aucune décélération. |
| 8,60 → 8,97 | 258-269 | **Macro figé** : 2,4 px/image de dérive, aucune goutte ne coule, aucune lumière ne glisse, aucune mise au point ne bouge. Photo tenue 0,43 s. | toute l'image | 2 | k13 seule. Le +6 % de zoom ne suffit pas. |
| 8,60 → 9,00 | 258-269 | Incohérence produit : la canette macro est plus droite, plus jaune, sans pastille rouge ni « Limón ». Gouttes en motif différent. | — | 2 | k13 générée séparément. |
| **9,00** | 270 | **Saut de flou** : netteté de 28 à 6,5 en une image, puis le recul démarre. | toute l'image | **3** | `blur` passe de ≈ 0 à 0,04, et la courbe `eout` part de sa vitesse maximale. |
| **9,03 → 9,10** | 271-273 | Accélération instantanée (2,5 → 95 px/image). **Double lettrage** « ZERO AZÚCAR / AZÚCAR ». Pastille rouge qui apparaît par transparence. **Main fantôme** à travers la canette (272). Retour brutal de la teinte (a* 137 → 143). | lettrage 0-100 / 0-60 ; main 50-100 / 55-100 | **3** | Fondu k13 → k15 de 120 ms avec ≈ 4-6° de rotation et 22 px de décalage résiduels. Départ sans adoucissement. |
| 9,13 → 9,50 | 274-285 | Recul en zoom numérique (×2,7 → ×1,3) : visage et main mous, « bouillie » sous un grain net (le grain révèle l'agrandissement). Pas de parallaxe. Le mur s'éclaircit puis s'assombrit (L de 133 à 122, variation lente de 12 niveaux). | toute l'image ; visage 25-70 / 0-30 | 2 | Agrandissement de k15 en 864 px. Le vignettage et la réflexion des bords changent avec le zoom. |
| 9,10 → 9,60 | 273-288 | L'expression saute de l'éclat de rire (k14, bouche ouverte) à un sourire fermé (k15) sans transition visible : le rire « disparaît » pendant le macro. Acceptable comme raccord masqué, mais le visage k15 révélé au recul est encore une autre variante (visage plus étroit). | visage 25-65 / 0-30 | 1 | k15 générée indépendamment. |
| **9,63 → 9,97** | 289-299 | **Pose figée finale** : flux < 1,1 px/image, seulement la caméra flottante et le grain. Aucun clignement, aucune respiration, aucun mouvement de créole. Effet diaporama assumé sur 0,37 s. | toute l'image | **3** | `return IMG['k15'].copy()`, aucune clé après 9,7 s. |

Synthèse : 78 images fautives sur 90 (87 %), dont environ 40 de gravité 3.

---

## 3. Images clés manquantes

Principe : avec du flux optique sur des photos IA indépendantes, **l'espacement maximal recommandé est de 0,10 s (3 images) pour tout ce qui bouge vite** (main, canette, bouche) et de **0,15 s en phase lente**. Il ne faut **jamais dépasser 0,20 s**. Mais le nombre de clés ne suffit pas : il faut des clés **cohérentes**, c'est-à-dire la même canette, le même jeu de bagues, le même revers et le même visage. Chaque nouvelle clé doit être générée **en partant de la clé voisine comme image de référence** (édition, et non génération libre), avec un écart de pose de quelques % seulement.

Coordonnées actuelles des clés existantes (cadre de la clé) :
- **k11 (7,70)** : canette de x 18-44 % / y 40-86 %. Tête centrée vers x 45 %, y 13 % (haut du crâne à 0 %), visage d'environ 30 % de large. Grand sourire avec les dents, regard caméra.
- **k14 (8,10)** : canette de x 12-38 % / y 38-81 %. Tête vers x 45 %, y 20 % (haut du crâne à ≈ 3 %), visage d'environ 28 % de large. **Éclat de rire bouche ouverte**, yeux plissés. Gouttes à droite de la canette.
- **k15 (9,60-9,70)** : canette de x 16-44 % / y 40-84 %. Tête vers x 42 %, y 20 %. Sourire lèvres presque fermées, regard caméra.

### A. 7,00 → 7,70 (k10 → k11) : 3 clés à ajouter, 2 à régénérer
- **Régénérer k10b et k10c** à partir de k10, en gardant **exactement** le même revers, la même canette (cerclage au même endroit à ± 1 %) et les mêmes gouttes. Ce sont elles qui créent la canette fantôme de 7,27-7,43.
- **7,12 s** (entre k10 et k10b) : la tête commence à se redresser. Tête à 4 % à droite de k10, menton relevé de 2°. Épaule droite (côté canette) relevée de 1 %. Canette **remontée de 1 %** et pivotée de 2° vers la caméra (pour que la canette vive aussi). Sourire identique à k10.
- **7,35 s** (entre k10b et k10c) : tête à mi-chemin entre k10b et k10c, regard qui arrive vers l'objectif. Canette de x 20-45 % / y 41-87 %. Gouttes en l'air décalées de 3 % vers le bas par rapport à k10b (elles **tombent**, elles ne s'effacent pas).
- **7,58 s** (entre k10c et k11) : tête presque centrée (x 43 %), sourire qui s'élargit (dents du haut entièrement visibles). Canette inclinée de 3° vers la caméra, main identique à k11 (même nombre et même position de bagues).

### B. 7,70 → 8,10 (k11 → k14, le rire) : 3 clés à ajouter, k14 à régénérer
C'est la transition la plus critique : une expression qui change et un cadrage qui recule en 0,40 s, sans aucune clé intermédiaire.
- **Régénérer k14** avec k11 comme référence d'identité (même visage étroit, mêmes créoles, mêmes bagues : **figer un jeu de bagues unique** pour toute la pub, par exemple 2 bagues à l'index, 2 au majeur, 1 à l'annulaire). Garder le recul de cadrage seulement s'il est voulu. Sinon, rester à 30 % de largeur de visage.
- **7,80 s** : début du rire. Bouche qui s'entrouvre (écart des lèvres de 1,5 % de la hauteur), dents du bas visibles, joues qui montent, yeux qui commencent à se plisser. Tête inclinée de 2° vers l'arrière (menton +1 %). Canette de x 16-42 % / y 39-85 % (−2 % en x). Épaules relevées de 0,5 %. Caméra : visage à 29,5 % de largeur.
- **7,90 s** : rire en montée. Bouche ouverte à 3 % de la hauteur, tête basculée de 4° vers l'arrière et de 2° vers l'épaule gauche, yeux mi-clos. Canette de x 14-40 % / y 38-83 % et inclinée de 4° vers l'objectif (étiquette toujours lisible). Main fermée sur la canette, jointures visibles. Visage à 29 %.
- **8,00 s** : sommet du rire. Bouche ouverte à 4-5 %, yeux plissés, tête qui revient vers la caméra (bascule de 2°). Canette de x 12-38 % / y 38-81 % (pose k14). Les gouttes d'éclaboussure **naissent ici**, au bord droit du haut de la canette (x 38-42 % / y 33-38 %). Elles ne doivent pas apparaître par fondu. Visage à 28,5 %.

### C. 8,10 → 8,57 : la plongée vers le macro (de vraies étapes de caméra plutôt qu'un zoom numérique)
Le zoom numérique est **incompatible avec le 9/10** : ×5,3 d'agrandissement sur une source en 864 px, aucune parallaxe, aucun changement de profondeur de champ. Il faut de vraies valeurs de plan :
- **8,20 s, plan rapproché poitrine** : la canette occupe x 15-50 % / y 30-90 %. Visage coupé au nez (bouche riante et menton en haut, y 0-20 %), net à moitié (profondeur de champ qui commence à le flouter). Main à x 40-70 %. Mise au point sur l'étiquette.
- **8,32 s, gros plan canette** : canette de x 5-80 % / y 10-100 %. Le logo « Coca-Cola » fait 70 % de la largeur. Les doigts aux ongles jaunes entrent à droite (x 60-100 % / y 45-95 %). Bouche et menton flous en haut à droite (x 50-90 % / y 0-10 %). Mur jaune visible à gauche seulement sur 5 %.
- **8,45 s, très gros plan** : « ca-Col » sur toute la largeur. « ZERO AZÚCAR » à y 45 %, **pastille rouge « SABORES » à y 70 %** (comme sur la canette du plan large). Gouttes au premier plan. L'ongle jaune de l'index, flou, entre par le bord droit (x 85-100 % / y 60-90 %).
- **8,57 s, k13 à régénérer** pour coller à l'étiquette réelle : même typographie, même inclinaison que la canette de k14 (≈ 6-7° : c'est l'écart mesuré par ECC), même teinte orangée (a* ≈ 146, et non 137), pastille rouge visible en bas du cadre.
- Raccord : **couper au pic du flou de mouvement** (1 à 2 images), et non par un fondu de 120 ms. Ajouter une **décélération réelle** à l'arrivée (léger dépassement de 2-3 %, puis retour) au lieu de l'arrêt sec de 8,57.

### D. 8,57 → 9,00 : faire vivre le macro (2 clés, ou de la 3D)
- **8,75 s** : même cadre que k13, mais **une goutte coule** sur 10 % de hauteur (de x 70 % / y 55 % à y 65 %). Reflet spéculaire vertical déplacé de 15 % vers la droite. Mise au point passée du lettrage aux gouttes du premier plan.
- **8,95 s** : canette tournée de 6-8° sur son axe (le « C » de « Coca » sort à gauche, le lettrage glisse de 8 % vers la gauche). La goutte a atteint y 75 %. Le reflet a encore avancé de 15 %.

### E. 9,00 → 9,60 : le recul vers k15 (3 clés réelles)
- **9,10 s, très gros plan** symétrique de 8,45, mais la canette pivote dans l'autre sens. Lettrage net. Doigts qui rentrent par la droite (x 70-100 % / y 55-100 %).
- **9,25 s, gros plan** : canette de x 10-75 % / y 15-100 %. Menton et sourire **en train de se refermer** visibles en haut (x 40-80 % / y 0-12 %). Créole gauche visible.
- **9,42 s, plan rapproché poitrine** : canette de x 14-50 % / y 32-92 %. Visage entier dans le haut du cadre (tête à x 42 % / y 15 %), sourire qui passe de l'éclat de rire au sourire fermé (lèvres entrouvertes, dents à peine visibles). Regard caméra.
- **9,60 s : k15**, avec la même identité que k11 (régénérer k15 avec la référence k11).
- Décollage du macro : **départ adouci sur 3 à 4 images** (et non 95 px dès la première image), le flou de mouvement montant progressivement.

### F. 9,60 → 10,00 : la fin figée (3 clés)
- **9,75 s** : tête inclinée de 2° vers l'épaule gauche, sourire qui s'élargit d'un cran (dents du haut visibles). Canette remontée de 1,5 % et tournée de 3° vers l'objectif. Créoles qui oscillent de 1 %.
- **9,85 s** : **clignement** (paupières fermées à 80 %) avec un petit hochement de tête (menton −1 %).
- **10,00 s** : yeux grands ouverts, regard franc dans l'objectif, sourire maximal, canette tendue vers la caméra (+3 % de taille, soit une avancée vers la caméra). Épaules relâchées. Caméra en lente avancée (+2 % de cadrage depuis 9,60 s).

### Total des images à ajouter dans la tranche
| Bloc | Nouvelles clés | Clés à régénérer |
|---|---|---|
| A. 7,0-7,7 | 3 | 2 (k10b, k10c) |
| B. 7,7-8,1 | 3 | 1 (k14) |
| C. Plongée | 3 | 1 (k13) |
| D. Macro | 2 | 0 |
| E. Recul | 3 | 1 (k15) |
| F. Fin | 3 | 0 |
| **Total** | **17 nouvelles** | **5 régénérées** |

Cela donne 21 clés au lieu de 8 sur 3 s, soit un espacement moyen de 0,14 s et un maximum de 0,17 s (dans le macro).

---

## 4. Défauts de méthode et recommandations techniques

1. **Fondu 50/50 de deux images déformées (DIS)** : c'est la source de tous les fantômes. Le DIS n'a ni masque d'occlusion ni contrôle de cohérence aller-retour. Pour l'interpolation, il faudrait au minimum **RIFE ou FILM** (gestion des occlusions, synthèse plutôt que fondu), plus un masque de cohérence aller-retour qui choisit une seule source par pixel au lieu de mélanger.
2. **Interpolation linéaire par segment** : vitesse constante, puis rupture à chaque clé (à-coups à 7,23, 7,70 et 8,10). Il faut une **courbe de temps globale** (Catmull-Rom ou Hermite sur toute la suite de clés) qui assure la continuité de la vitesse aux clés.
3. **Zoom numérique ×5,3** : impossible à rendre net. Toute poussée au-delà de ×1,3 exige soit de vraies clés à chaque valeur de plan (section 3C/3E), soit une source native en très haute définition (générer en 4K ou plus, avec un recadrage réel).
4. **Fondus de 120 ms entre images mal recalées** : le recalage par template matching ne corrige ni la rotation (6-7° restants) ni la perspective. Si un fondu est conservé, il faut un **recalage par homographie** (ECC complet, ou points SIFT/ORB sur le lettrage). Mieux : une **coupe sur le pic de flou de mouvement**.
5. **Flou radial à 7 copies** : il produit des échos en escalier (lettrage et dents répétés). Il faut au moins 32 échantillons, ou un vrai flou de mouvement par vecteurs.
6. **Courbes d'animation de la plongée et du recul** : arrivée sans décélération (arrêt sec à 8,57), départ sans accélération (95 px/image dès 9,03). Il faut des courbes avec adoucissement aux deux extrémités, et un léger dépassement à l'arrivée.
7. **Pose tenue** (8,57-9,00 et 9,63-10,00) : une image fixe et une caméra flottante ne font pas une vidéo. Il faut au minimum de la micro-vie : goutte, reflet, clignement, créoles, respiration.
8. **Caméra flottante 2D** : une transformation affine d'une image plate, sans parallaxe, se lit comme une photo qui bouge. Elle est en plus identique sur le plan large et sur le macro, alors qu'en réalité un tremblé sur un macro est proportionnellement bien plus fort. Il faut **séparer les calques** (mur, buste, canette et main) et les décaler en profondeur (parallaxe 2,5D), ou utiliser une vraie caméra 3D.
9. **Grain et netteté** : le grain net posé sur une image agrandie et molle trahit l'agrandissement. L'accentuation (+0,45) amplifie les halos d'interpolation. Il faut appliquer le grain **avant** l'agrandissement final, adapter l'accentuation à la netteté locale, et ne pas accentuer les zones en fantôme.
10. **Étalonnage** : k13 est plus jaune citron (a* 137 contre 146). Il faut un **étalonnage commun** de toutes les clés (transfert de couleur par histogramme ou LUT sur une clé de référence) avant tout assemblage.
11. **Cohérence des clés** (identité, bagues, étiquette, gouttes) : c'est la cause n° 1 du fantôme. Il faut générer chaque nouvelle clé **par édition de la précédente** (image de référence et petit changement décrit en %), et non par un nouveau tirage.

### Blender et autres techniques
- **Macro (8,40 → 9,10) en 3D Blender : fortement recommandé.** Une canette 3D (cylindre, texture d'étiquette reconstruite à partir de la canette du plan large, avec « Limón », pastille rouge et « ZERO AZÚCAR ») et des gouttes de condensation (système de particules, matériau verre). Une vraie caméra macro avec profondeur de champ, un travelling avant avec parallaxe, une mise au point qui glisse, une goutte qui coule, un reflet de studio qui balaie la canette. La transition se cache dans le flou de mouvement à 8,40 et 9,10. On obtient un macro **parfaitement net, cohérent avec la marque et vivant**, ce qu'aucune photo IA agrandie ne donnera.
- **Personnage (7,0-8,4 et 9,1-10,0)** : la vraie solution pour atteindre 9/10 est un **modèle image vers vidéo avec image de début et image de fin** (Kling, Veo, Runway ou Seedance ; la génération vidéo ElevenLabs est disponible ici, mais **après devis et accord explicite de l'utilisateur** sur les crédits). On fournit k11 en début et k14 en fin, puis k15 et la nouvelle clé de 10,00 s. Ces modèles génèrent le rire, le clignement et la respiration, que le flux optique ne saura jamais inventer. Les clés de la section 3 servent alors d'images de début et de fin par plans de 0,3 à 0,5 s, et de garde-fou d'identité.
- **Si l'on reste en flux optique** : RIFE/FILM, 21 clés cohérentes, courbe de temps globale, calques en 2,5D pour la parallaxe. On peut viser 6/10, pas 9/10.

---

## 5. Note de la tranche 7-10 s

**2,5 / 10.**
- Points forts : les clés elles-mêmes sont de belles photos (lumière, matière, couleur en environnement). Le macro k13 est superbe à l'arrêt. L'idée de mise en scène (rire, plongée dans le produit, recul, pose finale) est la bonne structure de pub.
- Points faibles : 87 % des images de la tranche sont fautives. Canette fantôme sur le revers (7,27-7,43), bagues fondues (7,77-8,03), arrêt d'une image à 8,10, zoom numérique en bouillie, double lettrage et saut de couleur aux deux fondus du macro, sauts de netteté à 8,57 et 9,00, macro figé, fin figée. Le client a raison : c'est un diaporama de photos reliées par des fondus déformés, pas une prise de vue.
- Pour un 9/10 : macro en 3D Blender, plans du personnage en image vers vidéo (début et fin), 17 clés de plus, 5 clés régénérées pour la cohérence (identité, bagues, étiquette, étalonnage), courbes d'animation adoucies, aucun zoom numérique au-delà de ×1,3.
