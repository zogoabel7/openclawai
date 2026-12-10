# Pub Coca-Cola Zero Limón : génération vidéo avec Gemini (Veo)

Deux générations de 8 s chacune (limite de Gemini), à faire dans DEUX nouvelles conversations.
Le texte de la pub sera ajouté ensuite en code : aucun texte ne doit apparaître à l'écran.

## Plan 1 : la canette qui tourne seule, puis le citron pressé et l'explosion (0-8 s)
Image à joindre : `image_depart_canette_seule.png` (et rien d'autre).

```
Create an 8-second vertical 9:16 video. Use the attached image as the exact first frame: same can, same label, same yellow background, same lighting.

STYLE: high-end beverage commercial shot on a cinema camera, photorealistic, macro-sharp, warm golden studio key light from the upper left, soft shadow under the can, seamless saturated mustard-yellow studio backdrop (#EE9700 to #F2A900), subtle 35mm film grain. No CGI look, no cartoon look.

THE CAN (must never change): a slim 330 ml yellow Coca-Cola Zero Azúcar Limón can, exactly as in the attached image: black Coca-Cola script, "Limón" above it, "ZERO AZÚCAR" below it, a small red Coca-Cola disc with "SABORES" next to it, cold condensation droplets all over the metal, silver rim. The label artwork, the letters, the logo, the colours and the proportions of the can stay identical to the image in every frame. The letters stay sharp, readable and never mirrored, warped, melted or reinvented. The can stays rigid like real metal.

ACTION, second by second:
0.0 to 3.0 s: the can stands alone in the centre of the frame and rotates slowly and smoothly on its vertical axis, about half a turn, at a constant elegant speed, like on a hidden turntable. The highlight on the metal stays fixed relative to the light while the label turns, condensation droplets catch the light. The camera very slowly pushes in.
3.0 to 4.5 s: the can finishes its rotation facing the camera, label centred, exactly like the first frame, and stops gently with no jolt. At the same time a fresh, bright yellow halved lemon enters from the top of the frame and floats just above and slightly to the right of the can, cut side facing down, juicy pulp visible.
4.5 to 5.5 s: the lemon half is squeezed in mid-air by an invisible force, its peel folds and compresses realistically, and a powerful burst of lemon juice and sparkling water shoots out of it.
5.5 to 8.0 s: the liquid explodes around the top of the can in a spectacular crown-shaped splash: thousands of crystal-clear droplets and thin liquid ribbons fly outward in every direction, frozen-sharp, glittering in the golden light, then fall back with real gravity, some droplets landing and running down the can. Shot as a high-speed slow-motion moment (as if filmed at 1000 fps), continuous and fluid. The can stays perfectly still, sharp and readable in the centre through the splash. The lemon falls out of the top-right of the frame.

CAMERA: one continuous shot, no cuts, no transitions, locked on the can, slow push-in, perfectly stable, no shake.

AUDIO: realistic sound effects only: a soft metallic hum during the rotation, a crisp squeeze of the lemon, a satisfying fizzy liquid splash and droplets. No music, no voice, no speech.

DO NOT: add any on-screen text, title, caption, subtitle, logo or watermark; change, warp, blur, mirror or rewrite the can label; turn the can into another shape or brand; show a hand, a person or any other object; cut to another shot; let the liquid look like smoke, foam or jelly.
```

## Plan 2 : la femme entre, prend la canette en souriant et la présente (8-16 s)
Image à joindre : la DERNIÈRE image du plan 1. Envoie-moi d'abord la vidéo du plan 1 : je t'extrais cette dernière image proprement (une capture d'écran est floue et compressée).

```
Create an 8-second vertical 9:16 video. Use the attached image as the exact first frame: same can, same label, same yellow background, same lighting, same last droplets.

STYLE: high-end beverage commercial shot on a cinema camera, photorealistic, warm golden studio key light from the upper left, seamless saturated mustard-yellow studio backdrop, subtle 35mm film grain. No CGI look.

THE WOMAN (introduce her exactly like this): a young Black woman in her mid-twenties with deep brown skin, very short cropped natural black hair, high cheekbones, full lips, natural glowing skin, large gold hoop earrings, several thick gold rings on her fingers, short almond nails painted glossy yellow, wearing an oversized mustard-yellow tailored blazer over bare skin, the same yellow as the backdrop. Natural, elegant, confident, joyful.

THE CAN (must never change): the slim yellow Coca-Cola Zero Azúcar Limón can from the image: black Coca-Cola script, "Limón", "ZERO AZÚCAR", red disc "SABORES", condensation droplets. The label stays identical, sharp, readable and never mirrored or warped in every frame; the can stays rigid metal.

ACTION, second by second:
0.0 to 1.0 s: the last droplets of the splash fall and run down the can, which stands still in the centre. The camera starts to pull back slowly.
1.0 to 3.0 s: the woman enters the frame from the right side, walking in calmly, her upper body and face coming into view; she looks at the can and a warm smile starts on her lips. Her blazer moves naturally with her body.
3.0 to 4.5 s: she reaches out with her right hand and takes the can firmly: her five fingers wrap around the lower half of the can, the rings and yellow nails clearly visible, the hand clearly attached to her arm and blazer sleeve. The fingers never cover the "Coca-Cola" script or "ZERO AZÚCAR".
4.5 to 6.5 s: she turns to face the camera, lifts the can to chest height beside her face, label facing the lens, and her smile opens into a genuine, radiant smile with natural teeth; her cheeks lift, she blinks once naturally, her gold hoops swing gently, she breathes, her shoulders relax.
6.5 to 8.0 s: she holds the can steady toward the camera, presenting it proudly, looking straight into the lens with a confident, happy smile, a tiny natural head tilt. Final frame: medium close-up, her face upper left of centre, the can on the right side of the frame, label perfectly readable, and empty yellow space at the top of the frame for text.

CAMERA: one continuous shot, no cuts, smooth slow pull-back from the can to a medium close-up of the woman, perfectly stable, natural real-time motion (not slow motion), no speed-ramp jumps.

AUDIO: realistic sound effects only: soft fabric rustle, the light metallic touch of the rings on the can, a soft happy exhale. No music, no voice, no speech, no dialogue.

DO NOT: add any on-screen text, title, caption, subtitle, logo or watermark; change, warp, blur, mirror or rewrite the can label; give her extra fingers, fused fingers, a floating hand or a hand without an arm; let her face distort or change identity; let her cover her mouth with the can; cut to another shot; show any other person.
```

## Conseils
- Une génération = une nouvelle conversation, et UNE seule image jointe.
- Vérifie avant de valider : lettrage de la canette lisible et à l'endroit, aucun texte ajouté, aucune coupe.
- Si Gemini propose le format, choisis « Portrait / 9:16 ».
- Ensuite : je monte les deux plans, je raccorde la fin du plan 1 au début du plan 2, je pose le texte, le logo NEUF si voulu, et la musique.
