# Cahier des charges : pub Coca-Cola Zero Limón (10 s), exigences de l'utilisateur

Source : les messages de l'utilisateur, CLAUDE.md et MEMOIRE.md. Le contrôle qualité juge CHAQUE segment avec ce document, sans indulgence.
L'utilisateur a noté la v1 1,5/10 (« C'est moche », « diaporama, pas une vraie vidéo »). La marque NEUF vise 9/10 : en dessous de 9, c'est refusé.

## Exigences absolues de l'utilisateur (citées)
1. « La vidéo totalement bien faite, sans plus aucune saccade et avec des mouvements naturels, plus aucun saut d'images, une continuité et un rendu digne d'une vraie pub. »
2. « Le jeu d'actrice doit lui aussi être irréprochable. »
3. Sur l'essai LTX : « la femme sourit juste, il n'y a aucun autre mouvement pour rendre la scène naturelle ». Il faut donc de la vie : respiration visible, épaules et buste qui bougent, poids du corps qui se déplace, tête qui s'incline légèrement, clignements, regard qui vit, boucles d'oreilles qui suivent le mouvement, veste qui réagit.
4. « Sur la canette, le nom ainsi que les écrits et le logo sont totalement déformés et illisibles. » Le lettrage « Coca-Cola », « ZERO AZÚCAR », « Limón », « SABORES » et la pastille rouge doivent être nets, à l'endroit, lisibles et identiques d'une image à l'autre.
5. Auparavant : « il faut fluidifier les mouvements de la tête, de la main, des épaules et de son corps » ; « c'est comme si ce n'était pas sa main, son vêtement reste immobile » (la main doit appartenir au bras, et la manche doit bouger avec).

## Défauts qui ont tué la v1 (à ne plus jamais voir)
- Dédoublements et fantômes (deux bords de canette, deux citrons, deux têtes, lettrage doublé en fondu).
- Parties qui fondent (main, bagues, menton qui devient pulpe, doigts qui se mélangent).
- Vitesse en dents de scie (accélère, freine, repart) et poses figées entre deux mouvements.
- Canette qui « tangue » ou se tord, reflets qui glissent sur le métal.
- Couleur ou lettrage qui change d'un plan à l'autre (le macro doit avoir SABORES et Limón comme le reste).
- Zoom numérique qui transforme l'image en bouillie.
- Identité qui dérive : visage, coupe courte, boucles d'oreilles dorées, bagues, ongles jaunes, veste jaune oversize.

## Critères de contrôle par segment (note sur 10 pour chacun)
1. Fluidité : aucune saccade, aucun saut, aucun arrêt brusque, vitesse continue (mesurer la différence entre images consécutives : pas de pic isolé).
2. Naturel du jeu : micro-mouvements vivants (respiration, épaules, inclinaison de la tête, clignements, regard), aucune partie figée en plastique, aucune expression grimaçante, sourire crédible.
3. Anatomie : mains à 5 doigts, bagues et ongles stables, bras relié à la main, pas de déformation du visage, dents correctes.
4. Canette : forme stable, lettrage lisible et à l'endroit, logo correct, gouttes cohérentes.
5. Physique : jus de citron et éclaboussures crédibles (gravité, gouttes qui tombent), citron solide qui ne se déforme pas.
6. Continuité : la première image du segment colle à la dernière du précédent (pose, lumière, couleur), aucun changement d'identité.
7. Rendu « vraie pub » : lumière dorée de studio, netteté, pas de flou baveux, pas d'artefact de compression ou de bruit IA (texture qui grouille).

## Verdict attendu
- VALIDÉ seulement si tous les critères sont ≥ 9.
- Sinon REFUSÉ, avec : la liste précise des défauts (numéro d'image et zone), la cause probable, et la correction proposée (prompt, force des clés, graine, découpage, traitement en code).

## Charte
- Couleurs NEUF : crème #F3EDE2, encre #141210, Klein #2B3BFF, lavande #8f97f0 (la pub Coca garde son univers jaune ; règle 60/30/10).
- Pas de rendu générique, « IA » ou template. Grain, matière, vraie photo.
- Format : vertical 3:4, sortie finale 1080×1440.
