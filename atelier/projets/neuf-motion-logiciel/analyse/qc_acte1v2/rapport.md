# Contrôle qualité : acte 1 v2 (0 à 4 s), LTX-Video, graines 23 et 42

Grille : `cahier_des_charges.md`, seuil 9/10 sur chaque critère.
Réglages contrôlés (`video_ia/spec_acte1v2.json`) : m3 à 0 (force 1,0), k02 à 48 (0,6), k03 à 72 (0,7), k04 à 96 (1,0), guidance 3,5, 40 étapes, 97 images, sans la main.
Méthode : 97 images par variante (`s23/`, `s42/`, ignorées par git), planches de 12 images numérotées (`planche_s*_NNN.png`), gros plans sur l'entrée du citron (`zoom_citron_entree_*`), le jus (`zoom_jus_*`) et le visage (`zoom_visage_*`). Mesures : DMA (différence moyenne absolue, 0 à 255) entre images consécutives, globale et par zone, plus le flux optique (Farneback, déplacement médian en pixels par image) sur la veste, le cou et la canette.

## Mesures clés

| Mesure | s23 | s42 | Objectif |
|---|---|---|---|
| DMA buste (bord gauche de la veste), moyenne | 0,17 | 0,19 | ≥ 0,8 |
| Flux optique veste gauche, images 0 à 47 | 0,006 px/image | 0,006 px/image | ≥ 0,1 environ (respiration visible) |
| Flux optique veste droite, 0 à 47 / 48 à 95 | 0,008 / 0,011 | 0,009 / 0,013 | idem |
| Flux optique cou, 0 à 47 | 0,001 | 0,003 | idem |
| DMA globale, images 0 à 32 | 0,0 à 0,4 (bruit seul) | 0,0 à 0,4 (bruit seul) | pas de plan figé |
| Pic isolé (> 3 × voisinage) | aucun | aucun | aucun |
| Citron : première apparition / rampe | image 35 (bord droit), DMA 0,7 → 13,5 sur 33 à 48 puis décroissance douce | image 32, 1,9 → 14,2 sur 32 à 49, décroissance douce | entrée progressive |
| Canette / lettrage, DMA max | 0,63 / 0,67 | 1,28 (84→85) / 1,73 (73→74) | stable |
| Décalage canette image 0 → 96 | 0,58 px vertical | 0,55 px vertical | ≈ 0 |
| Écart à m3 (image 0) / à k04 (image 96) | 4,0 / 4,8 | 4,2 / 4,7 | ≈ 4 (niveau de compression) |

**Conclusion des mesures** : le corps ne bouge pas du tout. Sur 96 images, la veste se déplace de moins de 1 px au total ; les 0,17 à 0,19 de DMA sont du bruit de compression. Les images 0 à 32 (1,4 s) sont une photo fixe, puis seul le citron bouge. La caméra n'avance pas (« drifts closer » ignoré). En revanche, plus aucun saut : les mouvements du citron et du jus suivent une rampe continue (accélération puis ralenti), sans pic.

## Variante s23 : REFUSÉ (meilleure des deux)

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 6/10 | Aucun pic, citron en rampe douce de 33 à 80. Mais 0 à 32 figé (1,4 s de diaporama) et petit motif périodique de 4 images dans les zones immobiles |
| 2. Naturel du jeu | 1/10 | Aucune respiration, épaules, veste, menton ou boucle d'oreille qui bouge sur 4 s (flux 0,001 à 0,011 px/image). Défaut n° 1 de l'utilisateur toujours présent |
| 3. Anatomie | 8/10 | Rien ne se déforme (visage, cou, boucle d'oreille stables), mais c'est parce que rien ne bouge |
| 4. Canette | 8/10 | Forme et position fixes, lettrage net et stable (DMA ≤ 0,67) ; gouttes de condensation immobiles (elles devaient glisser) |
| 5. Physique | 7/10 | Citron rigide, il ne se déforme pas ; filet de jus continu de 67 à 96 qui tombe sur le rebord ; gouttes distinctes à l'impact (85 à 94). Restes : le citron entre à l'horizontale par le bord droit au lieu de descendre ; quelques gouttes figées sur le cou (91 à 94) ; le citron verse sans être pressé ni incliné davantage |
| 6. Continuité | 8/10 | Image 0 = m3, image 96 = k04 (écarts au niveau de la compression), identité stable |
| 7. Rendu « vraie pub » | 7/10 | Lumière dorée juste, jus net ; mais l'absence totale de vie rend l'ensemble « photo animée » |

## Variante s42 : REFUSÉ

| Critère | Note | Justification |
|---|---|---|
| 1. Fluidité | 6/10 | Comme s23 ; citron entré un peu plus tôt (32), sans pic |
| 2. Naturel du jeu | 1/10 | Identique : corps figé |
| 3. Anatomie | 8/10 | Rien ne se déforme |
| 4. Canette | 7/10 | Scintillement du lettrage 73→74 (DMA 1,73) et de la canette 84→85 (1,28) ; éclaboussures parasites au bas de la canette (90, 91) |
| 5. Physique | 6/10 | Citron qui s'incline mieux (67 à 76) mais filet plus irrégulier, gouttes collées sur le cou (88 à 96) |
| 6. Continuité | 8/10 | m3 → k04 respectés |
| 7. Rendu « vraie pub » | 7/10 | Comme s23, jus un peu plus brouillon |

## Plages réutilisables
- **s23, images 33 à 96** : très bonne couche « citron + jus » (entrée sans apparition brutale, filet continu, impact net), utilisable telle quelle dans un composite, ou comme fond si la vie du corps est ajoutée en code (voir plus bas).
- s23, image 96 : raccord propre sur k04 pour l'acte 2.
- s42 : rien de mieux que s23 ; à garder en secours pour les images 64 à 80 (inclinaison du citron plus vivante).
- Recollage du lettrage (`canette_label.py`) : aucun obstacle dans s23. La canette reste fixe (0,6 px de dérive), le jus touche le rebord supérieur sans passer devant « Limón ». Arrêter le masque sous le rebord. Dans s42, prévoir de masquer aussi le bas de la canette (90, 91).

## Pourquoi le corps ne bouge toujours pas
Les quatre clés (m3, k02, k03, k04) montrent **exactement le même buste, au pixel près**. Ma correction précédente demandait une clé intermédiaire avec une pose réellement différente (« m3b » : épaules relevées, tête inclinée) ; elle n'a pas été appliquée. Avec la même pose au début, au milieu et à la fin, LTX recopie le buste, quel que soit le prompt (la guidance 3,5 et les mots « never stops moving » n'y changent rien). Le négatif « frozen, static » ne suffit pas non plus.

## Corrections

### Option 1, recommandée : la vie du corps en code, le reste vient de s23
Le plan est fixe, la canette sera recollée et le citron et le jus sont bons. Il suffit d'animer le buste :
1. Prendre s23 comme base.
2. Déformation douce du buste et du cou, hors canette et hors citron/jus, par maillage :
   - respiration : étirement vertical de 0,6 à 1 % du buste autour de la ligne des épaules, période ≈ 3,6 s (sinusoïde, départ à mi-course pour ne pas commencer immobile) ;
   - épaules : montée de 2 à 3 px en phase avec l'inspiration ;
   - menton : rotation de 0,4 à 0,6° avec un retard d'environ 0,3 s sur la respiration ;
   - boucle d'oreille : balancement pendulaire de 1 à 2 px, déphasé.
3. Canette recollée par-dessus (déjà prévu), donc parfaitement fixe.
4. Poussée de caméra en code sur le composite final : 100 → 103 % sur 4 s, en courbe douce. Faire l'agrandissement vers 1080×1440 avant la poussée pour éviter la bouillie.
5. Raccord avec l'acte 2 : la déformation doit revenir à zéro à l'image 96 (k04 exacte), ou bien l'acte 2 reprend la même sinusoïde.
6. À contrôler : flux optique veste ≥ 0,1 px/image, sans pic, et pas de cisaillement visible au bord de la canette ni sous le filet de jus.

### Option 2 : nouvelle génération (si l'on veut une vraie respiration IA)
- **Clé intermédiaire obligatoire avec une autre pose** : fabriquer m3b à partir de m3 (même lumière et même cadrage ; épaules relevées de 4 à 6 px, menton incliné de 2 à 3° vers la gauche, revers de veste plus ouvert, boucle d'oreille déplacée), à l'image **40**, force **0,5**. Puis k02 à 56 force 0,6, k03 à 72 force 0,7, k04 à 96 force 1,0 (toutes en multiples de 8).
- Ou bien un passage « plaque de respiration » seul : m3 à 0 uniquement, sans aucune autre clé et sans citron dans le prompt, 97 images, guidance 3,0, graines 23, 42 et 101. Garder la plaque si le flux de la veste est ≥ 0,1 px/image, puis composer la couche citron et jus de s23 par-dessus (masque du citron et du filet).
- Prompt de la plaque (anglais) :
  > Vertical close-up, real 35mm footage, one continuous take. A Black woman in an oversized mustard-yellow blazer stands in front of a seamless warm yellow studio wall, a yellow soda can held still in front of her chest. She takes slow, deep, visible breaths: her chest and shoulders rise and fall clearly with each breath, the blazer lapels open and fold, the fabric creases shift, her chin lifts and tilts slightly to the left then returns, her gold hoop earring swings gently. Constant gentle motion in every frame, no pause. Warm golden key light, crisp focus, subtle film grain.
- Négatif : ajouter `photograph, frozen frame, motionless body, mannequin`.
- Supprimer « The camera drifts very slowly closer » du prompt (non respecté) : la poussée se fait en code.
- Faire entrer le citron plus tôt (vers l'image 16) pour réduire le temps mort, et décrire une descente verticale (« lowers vertically from above the top right corner ») si l'on veut qu'il descende plutôt qu'il glisse depuis le bord droit.

### Gouttes de condensation
Toujours immobiles dans les deux variantes : à faire en code sur la couche de la canette recollée (4 à 6 gouttes, trajet vertical avec légère accélération, traînée humide).
