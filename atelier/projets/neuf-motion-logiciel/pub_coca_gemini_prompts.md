# Pub Coca-Cola 10 s (v2, caméra continue) : images à générer avec Gemini (prompts en anglais)

Règles : une image par prompt, format vertical 3:4 (si Gemini sort un autre format, me le dire avant de continuer), pas de texte dans l'image.
Fichiers à joindre à CHAQUE prompt : `NEUF_coca_reference_sans_texte.png` (REF) ; à partir de l'étape 1, aussi M1, M2 et M3 (issus de l'étape 0) ; à partir de K02, aussi l'image précédente acceptée.
Nommer les fichiers : `m1.png`, `m2.png`, `m3.png`, `k02.png` ... `k15.png`, et me les envoyer dans l'ordre.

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

### M3 : la canette en gros plan, seule (joindre : REF + `m2.png` accepté)
```
Use the attached scene M2 as the exact reference for the can design, the woman and the colours. Output a VERTICAL PORTRAIT image, 3:4.
TASK: a close-up of the slim yellow Coca-Cola Zero Azúcar Limón can floating alone in the air, with NO hand and NO lemon. The can is perfectly upright (0 degrees), the front label facing the camera straight on, its printed design exactly as in M2. The can is centred at x 38%, y 55% of the image, 27% of the image width x 80% of the image height: upper rim at y 15%, bottom at y 95%, 
Make the can fill 80% of the image height (upper rim at y 15%, bottom at y 95%) with proportions identical to M2, centred horizontally at x 38%.
Behind the can: the seamless yellow wall and the yellow blazer; at the very top edge only the woman's chin and neck are visible (chin at y 7%), sharp, same skin and same gold earring as M2. No mouth, no eyes visible.
Everything tack-sharp (f/11), condensation droplets on the can crisp, fine film grain, same colour grading and same warm light from the upper left. No text added, no extra logo, no watermark, photorealistic.
```
Vérifier : la canette est droite, l'étiquette bien de face (je m'en sers pour la faire tourner en code), le design identique à REF.

---

Vérifier sur M1, M2 et M3 : même visage, yeux fermés, canette et citron à la même place, aucune zone baveuse. Sinon refaire avant de continuer.

---

## BIBLE (à coller au début de chaque prompt de l'étape 1)

```
Photorealistic editorial advertising photograph, vertical portrait 3:4. Positions are percentages of THIS image's width (x, from the left) and height (y, from the top).
SUBJECT: the same young Black woman as in the reference images, exact same face identity, same deep warm brown skin tone, same close-cropped hair, same gold hoop earrings, same yellow oversized blazer.
SET: seamless saturated yellow studio wall (smooth gradient, #F2B100 to #D38A02), warm golden hard light from the upper left, fine film grain, same colour grading in every frame.
FOCUS: deep depth of field (f/11): everything is tack-sharp except the smooth wall. No motion blur.
PRODUCT: one single slim yellow Coca-Cola Zero Azúcar Limón can with crisp condensation droplets, printed design exactly as in the references. ONE can only.
CAMERA: the camera moves continuously along one axis toward or away from the can, always aimed at the can. It never rotates or tilts. Camera distance is defined by the can's height as a percentage of the image height: C0 = macro on the label, C1 = 80%, C2 = 66%, C3 = 58%, C4 = 48% (the wide shot of M2). The closer the camera, the less of the woman is visible (see each frame).
SMILE SCALE: 0% lips closed and relaxed; 15% lip corners barely raised; 35% clear closed-lip smile start; 55% full closed-lip smile; 75% lips parted, upper teeth just visible; 100% wide open smile, teeth visible, cheeks high, eye corners crinkled.
FORBIDDEN: any text, caption, watermark or extra logo; a second can; cartoon, CGI, plastic skin; extra or missing fingers; changing the face identity or the colours; landscape format; blur.
```

---

## ÉTAPE 1 : la caméra recule en continu (14 images)

Chaque prompt : joindre REF + M1 + M2 + M3 + l'image précédente acceptée, coller la BIBLE, puis le texte du plan.
La caméra part du gros plan sur la canette (la canette tourne : c'est moi qui fais ce début en code avec M3, de 0 à 2,4 s), puis recule jusqu'au plan large où elle sourit. Elle se rapproche ensuite des gouttes, et finit au plan large.
Marquées (option) : je peux les calculer sans image si tu veux en faire moins.

| Image | Temps | Caméra | Ce qui se passe |
|---|---|---|---|
| M3 / spin | 0 à 2,4 s | C1 | La canette tourne seule (code) |
| K02 | 2,4 s | C1 | Le citron entre par le coin haut droit |
| K03 | 3,0 s | C1,5 | Le citron verse un filet de jus sur la canette |
| K04 | 3,5 s | C2 | Le jus éclabousse le haut de la canette |
| K05 | 4,0 s | C2 | Pic de l'éclaboussure, les doigts arrivent par la droite |
| K06 | 4,5 s | C3 | La main saisit la canette, sa bouche apparaît (sourire 0 %) |
| K07 (option) | 5,0 s | C3 | La main serre la canette, sourire 15 % |
| K08 | 5,5 s | C4 | Plan large, yeux qui s'ouvrent, sourire 35 % |
| K09 | 6,2 s | C4 | Sourire 55 %, regard sur la canette |
| K10 (option) | 7,0 s | C4 | Sourire 75 %, regard caméra |
| K11 | 7,4 s | C4 | Sourire 100 % |
| K12 | 8,0 s | C2 | La caméra approche, gouttes qui glissent |
| K13 | 8,6 s | C0 | Macro des gouttes sur la canette |
| K14 (option) | 9,3 s | C3 | La caméra recule, sourire 90 % |
| K15 | 10,0 s | C4 | Pose finale, sourire 80 %, zone texte libre |

**K02 (2,4 s) : C1 (cadrage réel de M3 : canette 66 %, bord haut y 25 %, bas y 91 %, centrée x 34 %)**
```
[BIBLE]
Camera C1, EXACTLY the same framing as the attached M3: the single can floating alone, upright, centred at x 34%, upper rim at y 25%, bottom at y 91%, the woman's chin at the top edge. Keep the can, the blazer, the chin and the wall pixel-identical in position and size. NEW: the lemon half enters from the top right corner: centred at x 84%, y 6%, 30% of the image width, rotated 30 degrees clockwise, half outside the top edge. No juice yet, no hand.
```
**K03 (3,0 s) : C1,5 (canette 63 %)**
```
[BIBLE]
Camera slightly further than the previous image: the can is 63% of the image height, centred at x 34%, upper rim at y 27%, bottom at y 90%, upright, no hand. The lemon half hovers above the can, centred at x 50%, y 9%, 28% of the image width, tilted 25 degrees so its cut face points down toward the can. A thin juice thread (3 px wide, glistening) pours from the lemon's lowest point (46%, 15%) straight down onto the can's upper rim at (42%, 27%). The woman's chin at the top edge, y 8%.
```
**K04 (3,5 s) : même cadrage que K03 (Gemini ne recule pas : le zoom se fera en code)**
```
[BIBLE]
Continue from the previous image (K03), EXACTLY the same framing: the can is 66% of the image height, centred at x 34%, upper rim at y 25%, bottom at y 91%, upright, no hand. The juice thread hits the upper rim at (38%, 25%): a burst of about 30 sharp droplets radiates up and sideways from that point, reaching up to 25% of the image width away, with a soft bright flare on the rim. The lemon is rising away: centred at x 62%, y 6%, 22% of the image width, partly cut by the top edge. The woman's chin stays at the top edge (y 8%).
```
**K05 (4,0 s) : même cadrage que K04, la main vient du bras de la femme (v2 après refus)**
```
[BIBLE]
Continue from the previous image (K04), EXACTLY the same framing: the can is 66% of the image height, centred at x 34%, upper rim at y 25%, bottom at y 91%, upright. Keep the can pixel-identical in position and size. The splash is at its peak: about 40 sharp droplets spread across x 10%-70%, y 5%-70%, and a juice streak 12% of the image height runs down the can's side. The lemon has left the frame.
NEW, ANATOMICALLY CONTINUOUS: the woman's arm on the right side of the image is lifting toward the can. The yellow blazer sleeve (previously hanging still) now moves with the arm: the shoulder rises slightly (top of the shoulder at y 36% instead of 39%), the sleeve fabric bunches and folds differently, and the forearm rises diagonally from the bottom edge (x 62%-95% at y 100%) toward the can, with the blazer cuff visible at the wrist (y 88%-100%). The hand at the end of this arm (same hand as in M2: four gold rings, short yellow nails, deep warm brown skin) has its fingers open, fingertips at x 55%-68%, y 62%-80%, reaching toward the can. The arm must be fully connected from the shoulder to the hand, no floating hand, nothing entering from the image border without an arm behind it. The woman's chin stays at the top edge (y 8%).
```
**K06 (4,5 s) : C3, la caméra recule vraiment (canette 58 %), la main saisit la canette, bras continu**
```
[BIBLE]
Continue from the previous image (K05). The camera now clearly pulls BACK: the can must look visibly SMALLER than in the previous image: 58% of the image height, 31% of the image width (x 18%-49%), upper rim at y 31%, bottom at y 89%, centred at x 33.5%, upright.
The woman now shows more of her face: eyes at the very top edge (y 2%), mouth at y 14%, chin at y 22%; eyes closed, lips closed and relaxed (smile 0%), same face identity as M1.
THE HAND WRAPS THE CAN, anatomically continuous: her arm on the right side of the image comes up from the bottom edge, blazer sleeve bunched with the cuff visible at the wrist, the shoulder slightly raised and the sleeve folds moving with the arm. Fingers curled around the right side of the can, hand spanning x 36%-66%, y 52%-85%, four gold rings, short yellow nails, same hand as in the third attached image (M2). No floating hand. About 25 sharp droplets falling around the can, the juice streak on its side. No lemon.
```
**K07 (5,0 s) : C3 (option)**
```
[BIBLE]
Same framing as the previous image. The hand grips the can firmly. The woman's lip corners rise barely (smile 15%), eyes closed. 20 droplets falling.
```
**K08 (5,5 s) : C4 (K06 est déjà au cadrage large de M2 ; pas de citron, il a quitté le cadre ; K07 sautée)**
```
[BIBLE]
Continue from the previous image (K06), EXACTLY the same framing, same can position (x 17%-43%, upper rim y 38%, bottom y 86%), same hand and arm. NO lemon. The can is raised by 2% of the image height. The woman: a clear closed-lip smile starting (smile 35%), eyes opening to a thin slit, head tilted 2 degrees toward the can, same face identity as M1. 25 suspended sharp droplets; the area x 55%-95%, y 40%-95% stays free of droplets.
```
**K09 (6,2 s) : C4, même cadrage que K08, sans citron**
```
[BIBLE]
Continue from the previous image (K08), EXACTLY the same framing, same can, same hand and arm. NO lemon. The woman: a full closed-lip smile (smile 55%), cheeks lifted, eyes half open looking down at the can, head tilted 2 degrees toward the can, same face identity as M1. 30 suspended sharp droplets; the area x 55%-95%, y 40%-95% stays free of droplets.
```
**K10 (7,0 s) : C4, même cadrage, sourire 75 %, regard caméra (sans citron)**
```
[BIBLE]
Continue from the previous image (K09), EXACTLY the same framing, same can, same hand and arm. NO lemon. The woman: smile 75%, lips parted, upper teeth just visible, eyes fully open and looking straight at the camera lens, head tilted 3 degrees toward the can, same face identity as M1. About 20 suspended sharp droplets; the area x 55%-95%, y 40%-95% stays free of droplets.
```
**K11 (7,4 s) : C4**
```
[BIBLE]
Camera C4 as M2. The woman: wide open smile (smile 100%), teeth visible, cheeks high, eye corners crinkled, eyes at the camera lens, head tilted 4 degrees toward her right (the left of the image). The can is 3% larger than in M2, upper rim at y 36%. 25 suspended droplets; area x 55%-95%, y 40%-95% free.
```
**K12 (8,0 s) : la caméra approche (canette ≈62 %), gouttes qui glissent ; K11 sautée (K10 est déjà le grand sourire)**
```
[BIBLE]
Continue from the previous image (K10). The camera moves IN on the can: the can must look clearly LARGER than in the previous image (1.3 times): about 34% of the image width (x 17%-51%), 62% of the image height (upper rim y 30%, bottom y 92%), centred at x 34%. Same hand and arm holding the can. The woman's face is cropped by the top edge: only her lower face remains, mouth at the very top edge (y 3%), the smile still wide (85%), teeth visible, same face identity as M1. NO lemon. Five round droplets of about 1.5% of the image width slide down the can's label, with thin wet trails behind them. About 15 droplets in the air.
```
**K13 (8,6 s) : C0, macro sur l'étiquette**
```
[BIBLE]
Continue from the previous image (K12) by moving the camera extremely close to the can's front label (macro lens). The can fills the whole image width and extends beyond it on every side. Visible: the lower part of the black Coca-Cola script lettering on the yellow can at the top of the image, then the "ZERO AZÚCAR" text and the yellow surface below it, exactly as printed on the can in the references. Large crisp condensation beads of 2% to 4% of the image width cover the surface; three beads are sliding down with long thin wet trails behind them; bright specular highlights on every bead; warm golden light from the upper left. No hand, no woman, no lemon, nothing but the can's surface. Photorealistic macro photography, tack-sharp.
```
**K14 (9,2 s) : la caméra recule du macro, la femme est EN MOUVEMENT (plus optionnelle)**
```
[BIBLE]
Use the K10 image (fifth attached) as the exact framing (can x 17%-43%, hand and arm as in K10) but the woman is now clearly MOVING, caught mid-gesture: she lifts the can toward her face, the can raised by 8% of the image height (upper rim at y 30%), the hand and arm following with the blazer sleeve folding; her head tilted 6 degrees toward the can, chin slightly down, laughing (smile 90%), eyes at the camera lens; her right shoulder (image right) lifted by about 2% of the image height, the blazer lapel shifting with it. NO lemon. About 15 suspended sharp droplets; the area x 55%-95%, y 40%-95% stays free.
```
**K15 v2 (10,0 s) : pose finale, à partir de K11 SEULE (deltas chiffrés), sans citron**
Joindre : REF, M1, M2, K11. Nouvelle conversation.
```
Edit the fourth attached image (K11) into a calmer final pose. Vertical portrait 3:4, same camera distance, same wall, blazer, lighting, face identity as the second attached image, same gold hoops, rings and nails, ONE can, no lemon, no text.
Do NOT return K11 unchanged. Change exactly these things:
1. FACE: the laugh settles into a warm confident smile (smile 75%, lips slightly parted, upper teeth just visible), eyes locked on the camera lens, head tilted 3 degrees toward the RIGHT of the image (opposite to the can), chin raised by 1% of the image height.
2. CAN: raised by 3% of the image height and tilted back to 0 degrees (perfectly upright), as if offered to the viewer; hand and arm follow, sleeve folds adapt, the arm stays continuous.
3. SHOULDERS: both relaxed, the right shoulder (image right) back up by 2% of the image height.
4. DROPLETS: about 10, all on the left half of the image (x 0%-45%). The whole area x 55%-95%, y 40%-95% is smooth yellow blazer with no droplet and no object.
```

---

## Contrôle de chaque image avant de continuer
1. Même visage que M1. 2. Aucun flou, aucune zone baveuse. 3. UNE seule canette, logo identique à REF. 4. Positions et tailles respectées (la canette a la bonne hauteur en %). 5. Aucun texte. 6. Format 3:4.
Si une image rate, ne pas enchaîner : me l'envoyer, je corrige le prompt suivant.


---
## RÉORGANISATION APRÈS K14 (la femme doit bouger de façon continue)

Nouvel ordre : K10 (7,0 s) → K11 (7,5 s, pose intermédiaire) → K14 (8,0 s, rit, corps tourné vers la caméra) → zoom en code sur la canette de K14 puis fondu vers K13 macro (8,6 s) → K15 (10,0 s, recul final). K12 devient inutile.

**K11 v2 (7,5 s) : pose intermédiaire, à partir de K10 SEULEMENT (v1 refusée : Gemini copiait la pose)**
Joindre : REF, M1, M2, K10 (PAS K14).
```
Edit the fourth attached image (K10) into a new image with a VISIBLY DIFFERENT pose. Vertical portrait 3:4, same camera distance, same wall, same blazer, same lighting, same face identity as the second attached image, same gold hoops, same rings and nails, ONE can, no lemon, no text.
The result must NOT look like K10: change exactly these things, measured as percentages of the image:
1. HEAD: move the head 5% of the image width to the right (face centre from x 34% to x 39%) and 6% of the image height DOWN (mouth from y 16% to y 22%), so more of the forehead and the top of the head become visible (the top of the head is only slightly cropped by the top edge). Tilt the head 5 degrees toward the can.
2. SHOULDERS: rotate the torso toward the camera: the right shoulder (image right) drops by 3% of the image height and moves 2% to the right, the lapels open a little more.
3. CAN: move the can 2% to the left and 3% downward, tilt it 4 degrees to the left (top toward the left); the hand and the arm follow, the sleeve folds change accordingly, the arm stays continuous from the shoulder to the hand.
4. FACE: laughing, smile 85%, teeth visible, eyes at the camera lens.
About 12 suspended sharp droplets.
```


**K05b (4,25 s) : image intermédiaire obligatoire entre K05 et K06** (joindre REF, M1, M2, K05 ; nouvelle conversation)
```
Edit the fourth attached image (K05) into a new image, same wall, blazer, lighting, face identity as the second attached image, same hand (gold rings, yellow nails) as the third attached image, ONE can, no lemon, no text. Vertical portrait 3:4.
Do NOT return K05 unchanged. Change exactly these things:
1. CAMERA: pull back by 15%: the can is now 56% of the image height and 30% of the image width (x 17%-47%, upper rim y 31%, bottom y 87%), upright.
2. FACE: the lower face is now visible at the top edge: lips at y 5%, chin at y 12%, lips closed and relaxed.
3. HAND: the hand has reached the can: fingertips touching its right edge (x 44%-50%, y 55%-75%), the four fingers about to curl around it; the arm is continuous from the shoulder to the hand, the blazer sleeve folded and the cuff visible at the bottom right.
4. SPLASH: the crown of the splash has fallen apart into about 30 sharp droplets falling around the can, a juice streak on the can's side.
```


**K05b v2 (4,25 s) : v1 refusée (Gemini n'a appliqué que le point 4, gouttes)** Joindre : REF, M1, M2, K05 ; nouvelle conversation.
```
Edit the fourth attached image (K05). Vertical portrait 3:4. Keep the same wall, blazer, lighting, the woman's identity as in the second attached image, and the same hand (gold rings, yellow nails) as in the third attached image. ONE can, no lemon, no text.
Make exactly THREE changes, all clearly visible:
A. ZOOM OUT: the camera pulls back so that the can looks visibly SMALLER than in K05, only about 85% of its size in K05 (the can goes from 66% to 56% of the image height, its top rim moves DOWN from y 25% to y 31%). Because the camera moved back, the woman's mouth and chin now appear at the top of the image (lips at y 5%, chin at y 12%), lips closed.
B. THE HAND TOUCHES THE CAN: the fingertips are now on the right edge of the can (x 44%-50%), the fingers starting to curl around it, with the thumb behind the can. The arm stays connected to the shoulder, the sleeve folded.
C. The splash has become about 30 droplets falling around the can.
Everything else stays the same. If the can is not visibly smaller and the lips are not visible, the result is wrong.
```


## IMAGES INTERMÉDIAIRES (après le test d'interpolation raté vers 4,4 s et 7,35 s)
Ordre : K05b (4,25) → K05c (4,33) → K05d (4,42) → K06 (4,5) ; K10 (7,0) → K10b (7,23) → K10c (7,47) → K11 (7,7).
Chaque image part de la précédente, SEULE (+ REF, M1, M2), nouvelle conversation.

**K05c (4,33 s), à partir de K05b**
```
Edit the fourth attached image (K05b) into a new image, a small step of the same movement. Vertical portrait 3:4, same wall, blazer, lighting, face identity as the second attached image, same hand (gold rings, yellow nails) as the third attached image, ONE can, no lemon, no text. Do NOT return the fourth image unchanged: all four changes below must be visible.
1. CAN: move 3% of the image width to the left (x 22%-49%), upper rim 1% lower (y 37%), same size.
2. HAND: the fingers start to curl around the can: the index and middle fingers bend about 30 degrees around the can's right edge, the thumb begins to appear behind the can; the arm stays continuous.
3. HEAD: the head turns back toward the front and tilts down: the lips move left from x 50% to x 46% and down from y 5% to y 8%, the chin from y 15% to y 17%, lips closed and relaxed.
4. SPLASH: the droplets keep falling: about 25 droplets, positioned lower by 3% of the image height.
```


## MÉTHODE v2 des intermédiaires (K05c v1 : Gemini a renvoyé K05b inchangée)
Je fabrique en code une image « fantôme » (mélange de deux clés, `cles/blend_k05c.png`, `blend_k05d.png`, `blend_k10b.png`, `blend_k10c.png`) qui a la bonne géométrie ; Gemini doit la REDESSINER en une seule photo nette.
Joindre : REF, M1, M2, puis le blend.
```
The fourth attached image is a rough computer blend of two consecutive photographs of the same shoot: everything is doubled and ghosted (two faces overlapping, two can outlines, a smeared hand with too many fingers, doubled droplets). Recreate it as ONE single clean, sharp, photorealistic photograph. Vertical portrait 3:4.
KEEP the geometry of the blend: the can, the head, the shoulders, the hand and the arm must stay exactly where the blend puts them on average (where the doubled contours overlap, place the object in the middle between the two outlines).
FIX: one single face (identity of the second attached image, M1), one single can (printed design as in the references, ONE can only), one single hand with exactly four fingers and a thumb, gold rings and short yellow nails as in the third attached image (M2), anatomically correct, one continuous arm with the blazer sleeve, crisp sharp droplets without doubling. Same yellow wall, same warm light, same grain. No lemon, no text.
```


**Blends v2 : joindre UNIQUEMENT le blend (v1 : avec M2 jointe, Gemini a redessiné M2 sans citron)**
```
The attached image is a rough computer blend of two consecutive photographs of the same shoot: everything is doubled and ghosted (two faces overlapping, two can outlines, a smeared hand with too many fingers, doubled droplets). Recreate THIS image as ONE single clean, sharp, photorealistic photograph, vertical portrait 3:4, keeping its exact composition.
KEEP everything where the blend puts it: the position and size of the can, the head, the shoulders, the hand, the arm, the blazer, the framing. Where contours are doubled, place the object in the middle between the two outlines. Do not add or remove any object, do not change the framing, do not change the camera distance.
FIX only the ghosting: one single face (same woman, same skin tone, same gold hoop earrings), one single can with its printed design (ONE can only), one single hand with exactly four fingers and a thumb, gold rings and short yellow nails, anatomically correct, one continuous arm with the blazer sleeve, crisp sharp droplets without doubling. Keep the same yellow wall, the same warm light, the same grain. No lemon, no text.
```
