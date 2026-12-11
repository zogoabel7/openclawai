# Scène citron v2 (remplace le plan 1) : la canette tourne, puis : chute, rebond, pressage en l'air, explosion d'eau

**Avant de générer (dans Gemini) :**
1. Ouvre une NOUVELLE conversation.
2. Choisis le format **Portrait 9:16** dans les réglages de la vidéo. Écrire « 9:16 » dans le prompt ne suffit pas : la dernière fois, Gemini a sorti du 16:9.
3. Joins une seule image : `image_depart_citron.png`.

Pourquoi la canette seule, sans citron : Veo invente tout ce qui n'est pas dans la première image. Un citron, il le dessine très bien (voir le plan 1). Le lettrage de la canette, il doit le recopier : c'est donc elle qu'on lui donne.

```
Create an 8-second vertical 9:16 video. The attached image is the exact first frame: the same can, the same label, the same position low in the frame, the same mustard-yellow studio backdrop. The camera never moves.

STYLE: real high-end beverage commercial, filmed on a Phantom high-speed cinema camera with a 100 mm macro lens. Photorealistic, natural physics, warm golden key light from the upper left, soft real shadows on the yellow seamless backdrop, subtle film grain. From 2.5 s on, everything happens in smooth high-speed slow motion (about 4 times slower than real time), but gravity always feels real: objects speed up when they fall and slow down when they rise.

THE CAN (must never change): the slim yellow Coca-Cola Zero Azúcar Limón can from the image: black Coca-Cola script, "Limón" above it, "ZERO AZÚCAR" below it, a red Coca-Cola disc with "SABORES", cold condensation droplets, silver rim. In every frame the label stays identical, sharp, readable and never mirrored, warped or rewritten. The can is rigid metal: it can turn, tilt and rock, but it never bends, dents or changes shape.

THE LEMON: one single fresh halved lemon, bright yellow rind, juicy pale-yellow flesh with visible segments and one or two seeds, about half the width of the can. It is ALWAYS one single lemon half from start to end: it never splits into slices or wheels, never duplicates, never morphs, never changes size. It stays fully inside the frame at all times.

ACTION, second by second:
0.0 to 2.5 s: the can alone rotates slowly and smoothly on its vertical axis, like on a hidden turntable, one full turn at a constant elegant speed, the highlight on the metal staying fixed while the label turns past it; it stops gently at 2.5 s with the label facing the camera, exactly as in the first frame. Nothing else in the frame.
2.5 to 4.0 s: the lemon half falls into the frame from the top centre, slightly right of the can's axis, tumbling slowly end over end in ONE constant direction as it falls. Its soft shadow appears on the backdrop and grows sharper as it gets closer.
4.0 to 4.3 s: the lemon hits the right edge of the can's top rim with its rind (no juice yet). The can tips about 10 degrees, its edge lifting a few millimetres off the floor; condensation droplets jump off the metal.
4.3 to 5.8 s: the can rocks back and forth twice, each swing smaller, and settles perfectly upright, label facing the camera. The lemon rebounds up and slightly to the right along a smooth parabolic arc, keeping the SAME spin direction, its spin slowing down steadily, never reversing and never flipping suddenly. It reaches the top of its arc in the upper part of the frame, well inside the frame (about 65 % of the frame width from the left), with its cut face turned down toward the can.
5.8 to 6.6 s: at the top of its arc, almost weightless, the lemon half squeezes itself: its rind folds and creases inward from both sides as if crushed by an invisible fist, the cut face bulges outward, the flesh is pressed out, and thick jets of lemon juice burst from the cut face down toward the can, with tiny pulp sacs and one seed flying out.
6.6 to 8.0 s: the juice turns into a spectacular burst of crystal-clear sparkling water that bursts out of the crushed lemon only: liquid ribbons and droplets with tiny bubbles inside, glittering in the golden light, falling with real gravity onto and around the can and running down the label. The crushed, empty lemon peel (still one single piece) drops down past the right side of the can.

CAMERA: one single continuous shot, locked-off on a tripod, no zoom, no push-in, no pan, no cuts, no transitions.

AUDIO: realistic sound effects only: a soft metallic hum while the can turns, a soft whoosh as the lemon falls, a crisp metallic clink and a short rattle of the can rocking on the floor, a wet squelch when the lemon is crushed, a bright fizzy splash. No music, no voice, no speech.

DO NOT: add any on-screen text, title, caption, logo or watermark; change, warp, blur, mirror or rewrite the can label; let the can fall over, float, bend or slide; show a hand, a person or any other object; split the lemon into slices or add a second lemon; let the lemon reverse its spin or flip suddenly; let the lemon leave the frame before it is crushed; spray juice before the squeeze; make the liquid look like CGI, gel, smoke or foam; make water appear out of nowhere or rain from the top of the frame; add glowing particles, sparkles or lens flares; cut to another shot.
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
