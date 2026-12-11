# Scène citron (remplace le plan 1) : chute, rebond, pressage en l'air, explosion d'eau

**Avant de générer (dans Gemini) :**
1. Ouvre une NOUVELLE conversation.
2. Choisis le format **Portrait 9:16** dans les réglages de la vidéo. Écrire « 9:16 » dans le prompt ne suffit pas : la dernière fois, Gemini a sorti du 16:9.
3. Joins une seule image : `image_depart_citron.png`.

Pourquoi la canette seule, sans citron : Veo invente tout ce qui n'est pas dans la première image. Un citron, il le dessine très bien (voir le plan 1). Le lettrage de la canette, il doit le recopier : c'est donc elle qu'on lui donne.

```
Create an 8-second vertical 9:16 video. The attached image is the exact first frame: the same can, the same label, the same position low in the frame, the same mustard-yellow studio backdrop. The camera never moves.

STYLE: real high-end beverage commercial, filmed on a Phantom high-speed cinema camera with a 100 mm macro lens. Photorealistic, natural physics, warm golden key light from the upper left, soft real shadows on the yellow seamless backdrop, subtle film grain. Everything happens in smooth high-speed slow motion (about 4 times slower than real time), but gravity always feels real: objects speed up when they fall and slow down when they rise.

THE CAN (must never change): the slim yellow Coca-Cola Zero Azúcar Limón can from the image: black Coca-Cola script, "Limón" above it, "ZERO AZÚCAR" below it, a red Coca-Cola disc with "SABORES", cold condensation droplets, silver rim. In every frame the label stays identical, sharp, readable and never mirrored, warped or rewritten. The can is rigid metal: it can tilt and rock, but it never bends, dents or changes shape.

THE LEMON: one single fresh halved lemon, bright yellow rind, juicy pale-yellow flesh with visible segments and one or two seeds, about half the width of the can. Always the same single lemon half: it never duplicates, morphs or changes size.

ACTION, second by second:
0.0 to 2.0 s: the lemon half falls into the frame from the top centre, slightly right of the can's axis, tumbling slowly end over end as it falls, so we see its cut face, then its rind, then its cut face again catching the light. Its soft shadow appears on the backdrop and grows sharper as it gets closer to the can.
2.0 to 2.3 s: the lemon hits the right edge of the can's top rim. On impact the can tips about 10 degrees to the left, its right edge lifting a few millimetres off the floor; condensation droplets jump off the metal.
2.3 to 4.0 s: the can rocks back and forth twice, each swing smaller, and settles perfectly upright, label facing the camera. At the same time the lemon rebounds up and to the right along a smooth parabolic arc, spinning faster than before because of the off-centre hit, slowing down as it rises, until it reaches the top of its arc in the upper right third of the frame, well above the can.
4.0 to 5.0 s: at the top of its arc, almost weightless, the lemon half squeezes itself: its rind folds and creases inward from both sides as if crushed by an invisible fist, the cut face bulges outward, the flesh is pressed out, and thick jets of lemon juice burst from the cut face toward the can, with tiny pulp sacs and one seed flying out.
5.0 to 7.0 s: the juice turns into a spectacular burst of crystal-clear sparkling water that bursts out of the crushed lemon: liquid ribbons and thousands of droplets with tiny bubbles inside, glittering in the golden light, all coming from the lemon only, then falling with real gravity onto and around the can; droplets land on the top of the can and run down the label. The crushed, empty lemon peel drops down past the right side of the can and out of the frame.
7.0 to 8.0 s: the last droplets fall and bead on the can, which stands still, upright and perfectly sharp in the lower part of the frame, the label fully readable; the upper part of the frame is clean empty yellow.

CAMERA: one single continuous shot, locked-off on a tripod, no zoom, no push-in, no pan, no cuts, no transitions.

AUDIO: realistic sound effects only: a soft whoosh as the lemon falls, a crisp metallic clink and a short rattle of the can rocking on the floor, a wet squelch when the lemon is crushed, a bright fizzy splash and droplets landing. No music, no voice, no speech.

DO NOT: add any on-screen text, title, caption, logo or watermark; change, warp, blur, mirror or rewrite the can label; let the can fall over, float, bend or slide; show a hand, a person or any other object; add a second lemon or lemon slices; make the liquid look like CGI, gel, smoke or foam; make water appear out of nowhere; add glowing particles, sparkles or lens flares; cut to another shot.
```

## À vérifier quand la vidéo arrive
- Format 1080×1920 (ou 720×1280), portrait.
- Lettrage lisible et à l'endroit du début à la fin.
- Le citron est **vraiment pressé** en l'air (la peau se plie et le jus sort du citron) avant l'eau.
- Un seul citron, aucune coupe, aucun texte.

## Plan B si le pressage rate encore
Deux générations au lieu d'une :
- **A** (4 à 6 s) : chute, choc, rebond, citron au sommet de sa courbe.
- **B** : elle part de la dernière image de A, que j'extrais proprement. Elle ne contient que le pressage et l'explosion d'eau : c'est l'action la plus dure, et elle aurait toute l'attention de Veo.
