# NEUF : motion marketing de 15 s (storyboard v1, à valider)

## Cadre
- **Durée** : 15 s.
- **Format principal** : 9:16 (1080×1920), pour les statuts WhatsApp, les stories et les reels. Déclinaison 4:5 en option.
- **Fabrication** : en code (HTML + animation pilotée image par image, Playwright, ffmpeg) à 30 images/s. **0 crédit.**
- **Contenu** : aucun prix (c'est du marketing). Tous les services : refonte, création, stories, logo, motion (flyer animé, vidéo, logo animé).
- **Matière réutilisée** : le flyer amateur, la photo de l'affiche 1, la photo strobo, la photo du saut, le typologo officiel, les grains.

## Plans

| Temps | Plan | Texte à l'écran | Mouvement |
|---|---|---|---|
| 0,0–1,6 s | **Accroche** : le flyer amateur en plein écran, criard | *Ton affiche fait amateur ?* | Le flyer tremble, zoom saccadé façon « mauvais montage » |
| 1,6–2,6 s | **La coupe** : la barre bleue du logo tranche l'écran en diagonale | **Je la rends pro.** | Le flyer se coupe en deux le long de la barre et glisse ; l'affiche pro apparaît dessous |
| 2,6–5,0 s | **Création** : 3 visuels NEUF arrivent en cartes (post 4:5 + story 9:16) | *Ou je t'en crée une.* puis les fragments `AFFICHES · STORIES · LOGOS` | Cartes empilées qui glissent avec ombres, rythme sec |
| 5,0–6,4 s | **Le logo** : le typologo se construit | `LOGO` | NE apparaît pâle, UF tombe, la barre coupe |
| 6,4–10,0 s | **Motion** : la photo strobo, les fantômes apparaissent un par un sur les images clés ◆, puis le sauteur traverse avec une traînée | **Et maintenant, ça bouge.** puis `FLYERS ANIMÉS · VIDÉOS · LOGOS ANIMÉS` | Barre de lecture qui avance, images clés qui s'allument |
| 10,0–12,4 s | **La promesse** | *Ils font défiler.* / **Toi, tu les arrêtes.** | Arrêt sur image net (freeze), avec un léger flash |
| 12,4–15,0 s | **Carte de fin** : fond crème, typologo officiel, *Visuels & motion design* | **Écris au 682 61 12 16** + icône WhatsApp | La barre se trace, puis tout reste fixe 2 s pour laisser lire le numéro |

## Questions ouvertes
- Format : 9:16 seul, ou aussi 4:5 ?
- Son : musique ElevenLabs (estimer le coût d'abord), ou musique ajoutée par l'utilisateur dans CapCut ?
- CTA de fin : « Écris au » ou « Envoie ton idée » ?

## Storyboard v2, après le roast indépendant (7,5/10) → vidéo v1

| Temps | Plan |
|---|---|
| 0–1,5 s | Flyer amateur qui tremble · *Ton affiche fait amateur ?* |
| 1,5–4 s | La barre trace la coupe, les deux moitiés s'écartent, l'affiche pro est tenue · **Je la rends pro.** |
| 4–6,5 s | Trois cartes (visuels NEUF) arrivent avec un rebond · *Ou je t'en crée une.* |
| 6,5–8,7 s | Strobo : les fantômes s'allument sur les images clés, la barre de lecture et le timecode avancent · *Et maintenant, ça bouge.* |
| 8,7–10,5 s | Le sauteur traverse avec une traînée |
| 10,5–12 s | Flash, arrêt sur image · **Toi, tu les arrêtes.** |
| 12–15 s | Le logo se construit (NE, puis UF qui tombe, puis la barre se trace) · VISUELS & MOTION DESIGN · WhatsApp « ENVOIE TON AFFICHE OU TON IDÉE » 682 61 12 16 |

- Pas de listes, pas de plan « LOGO ». Les coupes tombent sur une grille de 0,5 s (pour un beat à 120 BPM). Tout se comprend sans le son.
- Rendu : `atelier/outils/frames_video.js` (render(t) image par image, 30 images/s), puis `ffmpeg -c:v libx264 -crf 19`.
