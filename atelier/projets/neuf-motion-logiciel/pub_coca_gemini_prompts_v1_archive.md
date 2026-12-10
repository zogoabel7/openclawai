# Pub Coca-Cola 10 s : images à générer avec Gemini (prompts en anglais)

Règles : une image par prompt, format vertical 3:4 (si Gemini sort un autre format, me le dire avant de continuer), pas de texte dans l'image.
Fichiers à joindre à CHAQUE prompt : `NEUF_coca_reference_sans_texte.png` (REF) ; à partir de l'étape 1, aussi M1 et M2 (issus de l'étape 0) ; à partir de K02, aussi l'image précédente acceptée.
Nommer les fichiers : `m1.png`, `m2.png`, `k02.png` ... `k14.png`, et me les envoyer dans l'ordre.

---

## ÉTAPE 0 : corriger les flous (AVANT tout le reste)

Les flous à corriger : visage, cou, boucles d'oreilles et blazer hors focus (ça empêche de lire le sourire), zones baveuses ou lissées, halo flou autour de la canette, bandes de couleur dans le jaune, manque de netteté.
Ce qui reste doux : le mur jaune sans couture (dégradé lisse, avec grain).

### M1 : la femme nette, sans canette (joindre : REF + `chatgpt_plate_propre.png`)
```
Use the second attached image (the clean plate, no can) as the exact base. Output a VERTICAL PORTRAIT image, 3:4, same framing, same size and same composition. Do not move, resize, crop or re-pose anything.
TASK: make the woman fully SHARP and in focus. Currently her face, neck, ears, gold earrings, shoulders and yellow blazer are out of focus. Re-render them tack-sharp, as shot at f/11 with a deep depth of field: visible eyelashes, eyebrows, lip texture, natural skin pores and fine highlights on the cheekbones, crisp short hair edge, crisp gold hoop earrings with their reflections, visible fabric weave and lapel stitching on the blazer.
PRESERVE EXACTLY: her face identity (eye shape, eyelids closed, nose, lips relaxed and closed, jawline), her deep warm brown skin tone, head position and angle, the position of both gold earrings, the blazer shape and lapels, the warm golden hard light from the upper left and its shadows.
KEEP SOFT: only the seamless yellow wall behind her stays a smooth gradient (it is a studio backdrop, no texture, no blotches), with fine even film grain.
REMOVE: any smudged, smeared or plastic-looking areas, blotchy patches, colour banding in the yellow gradient, halos and ghosting.
No can, no hand, no lemon, no droplets, no text, no logo, no watermark. Photorealistic editorial fashion photography, not an illustration, not CGI, not over-smoothed, no beauty-retouch look.
```

### M2 : la scène complète nette (joindre : REF + `m1.png` accepté)
```
Use the FIRST attached image (the reference scene) as the exact base for the composition, and the second attached image (the sharp woman) as the exact look of the woman. Output a VERTICAL PORTRAIT image, 3:4, same framing and size as the first image. Do not move, resize or re-pose any element.
TASK: reproduce the first image exactly, but with the woman fully SHARP exactly as in the second image (same sharpness, same face, same skin). The face, neck, earrings and blazer must be tack-sharp, deep depth of field (f/11): the woman, the can, the hand, the lemon and the droplets are all in focus. Only the seamless yellow wall stays a smooth gradient.
KEEP IDENTICAL: the position of the can (x 17%-44%, top rim at y 38%, bottom at y 86% of the image), the hand with four gold rings and short yellow nails (x 33%-66%, y 57%-87%), the lemon half centred at x 83%, y 13% with its juice thread, the arrangement and size of the water droplets, the printed Coca-Cola Zero Azúcar Limón design on the can exactly as in the first image, the colour grading.
REMOVE: any blur, smudge, halo, ghosting, colour banding or smeared area (especially around the can edges, the hand and the neck).
No text added, no extra logo, no watermark. Photorealistic editorial advertising photograph.
```

Vérifier sur M1 et M2 : même visage, yeux fermés, canette et citron à la même place, aucune zone baveuse. Sinon refaire avant de continuer.

---

## BIBLE (à coller au début de chaque prompt de l'étape 1)

```
Photorealistic editorial advertising photograph, vertical portrait 3:4, exactly the same framing as the reference images. Positions below are percentages of image width (x, from the left) and height (y, from the top).
SUBJECT: the same young Black woman as in the reference images, exact same face identity, same deep warm brown skin tone, same close-cropped hair, same two gold hoop earrings, same yellow oversized blazer.
SET: seamless saturated yellow studio wall (smooth gradient, #F2B100 to #D38A02), warm golden hard light from the upper left, soft vignette, fine film grain, same colour grading in every frame.
FOCUS: deep depth of field (f/11): the woman, the can, the hand, the lemon and the droplets are all tack-sharp. No motion blur anywhere. Only the wall stays smooth.
PRODUCT: slim yellow Coca-Cola Zero Azúcar Limón can with condensation droplets, printed design exactly as in the reference; held by the hand with four gold rings and short yellow nails.
REFERENCE LAYOUT (scene M2): face centred at x 33%, y 17%; can x 17%-44%, rim at y 38%, bottom at y 86%; hand x 33%-66%, y 57%-87%; lemon half centred at x 83%, y 13%, width 23%.
SMILE SCALE: 0% = lips closed and relaxed. 15% = lip corners raised barely. 35% = clear closed-lip smile start, cheeks lift. 55% = full closed-lip smile. 75% = lips parted, upper teeth just visible. 100% = wide open smile, teeth visible, cheeks high, eye corners crinkled.
FORBIDDEN: any text, caption, watermark or extra logo; cartoon, CGI, plastic skin; extra or missing fingers; changing the face identity, the framing or the colours; landscape format; blur.
```

---

## ÉTAPE 1 : les 13 images (K01 = M1, déjà faite)

Pour chacune, joindre REF + M1 + M2 + l'image précédente acceptée, coller la BIBLE puis le texte du plan.

| Image | Temps | Ce qui change |
|---|---|---|
| K01 | 0,0 s | = M1 (femme seule, yeux fermés) |
| K02 | 0,8 s | tête relevée de 2° |
| K03 | 1,6 s | canette entre par le bas |
| K04 | 2,1 s | canette à 72 %, inclinée |
| K05 | 2,6 s | canette à 54 % |
| K06 | 3,1 s | canette dépasse (34 %), citron entre |
| K07 | 3,6 s | canette posée, citron descend |
| K08 | 4,2 s | citron en place, jus, sourire 15 % |
| K09 | 4,9 s | IMPACT : gerbe de gouttes, sourire 35 % |
| K10 | 5,6 s | sourire 55 %, yeux mi-ouverts |
| K11 | 6,4 s | sourire 75 %, regard caméra |
| K12 | 7,4 s | sourire 100 %, canette vers la caméra |
| K13 | 8,6 s | sourire 90 %, gouttes qui retombent |
| K14 | 10,0 s | pose finale, sourire 80 %, zone texte libre |

**K02 (0,8 s)**
```
[BIBLE]
Start from the sharp woman of image M1, no can, no hand, no lemon. Change ONLY: her head is raised by 2 degrees and turned 2 degrees toward her left (the right side of the image), eyes still closed, lips closed and relaxed (smile 0%), shoulders 0.5% of the image height higher as if she just inhaled. Add 4 tiny round water droplets drifting near her neck at (22%, 45%), (28%, 50%), (18%, 38%) and (40%, 48%), each about 0.6% of the image width. Nothing else changes.
```
**K03 (1,6 s)**
```
[BIBLE]
Same woman, head and expression as the previous image (eyes closed, smile 0%). The hand with the can enters from the bottom: only the top 10% of the can is visible, its upper rim at y 90%, x 18%-44%, upright. Add 10 sharp round droplets rising around the can rim between y 78% and y 92%. No lemon yet. Nothing else changes.
```
**K04 (2,1 s)**
```
[BIBLE]
Same woman as before (eyes closed, smile 0%, head raised 2 degrees). The can has risen: upper rim at y 72%, tilted 7 degrees counter-clockwise (the top of the can leans to the left), x 17%-43%. The fingertips of the hand with gold rings and yellow nails appear at x 40%-52%, y 88%-100%. 14 sharp droplets sprayed between y 55% and y 85%. No lemon yet. No motion blur.
```
**K05 (2,6 s)**
```
[BIBLE]
Same woman (eyes closed, smile 0%). The can: upper rim at y 54%, tilted 3 degrees counter-clockwise, x 17%-44%. The hand is visible at x 33%-60%, y 72%-100%, cut by the bottom edge. 18 droplets trailing below the can between y 85% and y 100% and around it. No lemon yet. No motion blur.
```
**K06 (3,1 s)**
```
[BIBLE]
Same woman (eyes closed, smile 0%). The can overshoots its final position: upper rim at y 34% (4% higher than the reference), tilted 4 degrees clockwise, x 17%-44%. The hand is fully visible at x 33%-66%, y 53%-83%. The lemon half enters from the top: centred at x 88%, y 2%, rotated 30 degrees clockwise relative to the reference, half of it outside the top edge. 20 droplets around the can and under the lemon. No motion blur.
```
**K07 (3,6 s)**
```
[BIBLE]
Same woman, her lips begin to relax (smile 0%, eyes closed). The can settles at its reference position (upper rim at y 38%, upright, 0 degrees). The lemon descends: centred at x 86%, y 8%, rotated 20 degrees clockwise relative to the reference. 22 droplets in the air around the can and the lemon. No juice thread yet. No motion blur.
```
**K08 (4,2 s)**
```
[BIBLE]
The can and the hand are exactly as in the reference scene M2. The lemon is at its reference position (x 83%, y 13%, no rotation) and a thin juice thread starts to flow from its lower edge: 10% of the image height long, with 3 round beads falling. The woman's lip corners rise barely (smile 15%), eyes still closed, head tilted 1 degree. 20 droplets in the air.
```
**K09 (4,9 s) : l'impact**
```
[BIBLE]
Impact moment. Can, hand and lemon exactly as in M2. A burst of 40 sharp droplets radiates outward from the can's upper right at (44%, 45%), sizes from 0.5% to 2.5% of the image width, spreading across x 20%-75%, y 25%-65%. A soft bright specular flare on the can's top rim. The woman's smile starts (smile 35%), her eyelids begin to open to a thin slit (20% open), head tilted 2 degrees toward the can. Keep the area x 55%-95%, y 40%-95% free of droplets (smooth yellow wall).
```
**K10 (5,6 s)**
```
[BIBLE]
Can slightly higher, upper rim at y 37%. Droplets spread and slower: 28 in the air, none in the area x 55%-95%, y 40%-95%. The woman: full closed-lip smile (smile 55%), eyes half open, looking down at the can, head tilted 2 degrees toward the can. Lemon and juice as in M2.
```
**K11 (6,4 s)**
```
[BIBLE]
The woman: smile 75%, lips parted, upper teeth just visible, eyes fully open and now looking straight at the camera lens, head tilted 3 degrees. Can upper rim at y 37%. 24 droplets in the air, none in the area x 55%-95%, y 40%-95%. Lemon and juice as in M2.
```
**K12 (7,4 s)**
```
[BIBLE]
The woman: wide open smile (smile 100%), teeth visible, cheeks high, eye corners crinkled, eyes looking at the camera lens, head tilted 4 degrees toward her right (the left of the image). The can is raised slightly toward the camera: 3% larger than in M2, upper rim at y 36%. 25 droplets suspended, none in the area x 55%-95%, y 40%-95%. Lemon at x 83%, y 13%.
```
**K13 (8,6 s)**
```
[BIBLE]
The woman: warm laughing smile (smile 90%), eyes at the camera lens, head tilted 2 degrees. The can is 5% larger than in M2, upper rim at y 35%. 18 slower droplets, some falling. Lemon at x 82%, y 12%, juice thread 12% of the image height. Area x 55%-95%, y 40%-95% stays free.
```
**K14 (10,0 s) : pose finale**
```
[BIBLE]
Final hold, the scene M2 with a live smile: the woman smile 80%, eyes at the camera lens, head tilted 1 degree. The can upper rim at y 37%, 2% larger than in M2. 14 droplets in the air. The area x 55%-95%, y 40%-95% is a clean smooth yellow wall with no droplet, no object (it will receive text later).
```

---

## Contrôle de chaque image avant de continuer
1. Même visage que M1 (yeux, nez, mâchoire, teint). 2. Aucun flou, aucune zone baveuse. 3. Canette : logo identique à REF, 4 bagues, ongles jaunes. 4. Positions respectées (au pourcentage près). 5. Aucun texte. 6. Format 3:4.
Si une image rate, ne pas enchaîner : me l'envoyer, je corrige le prompt suivant.
