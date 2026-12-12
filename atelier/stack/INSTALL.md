# Rapport d'installation (phase 2) — 11/12/2026

Commande unique, relançable sans risque : `bash atelier/stack/install.sh`.

## Installé sur la machine
| Composant | Version | Source | Test | Résultat |
|---|---|---|---|---|
| melt / MLT | 7.22.0 | apt | rendu de 2 clips avec transition luma → H.264 540×960 + AAC | ✅ rendu OK. ⚠️ 96 images au lieu des 84 attendues : la durée de la transition reste à vérifier en phase 5 |
| MLT : modules | — | apt | `melt -query` : producteurs avformat, color, qtext, kdenlivetitle, xml ; transitions luma, mix, composite, affine, qtblend ; 489 filtres | ✅ |
| MediaInfo | 24.01 | apt | `--version` | ✅ |
| SoX (+ tous formats) | 14.4.2 | apt | `--version` | ✅ |
| rubberband (CLI) | 3.3.0 | apt | `--version` | ✅ |
| rclone | 1.60.1 | apt | `--version` | ✅ (aucun stockage distant configuré) |
| exiftool | 12.76 | apt | `-ver` | ✅ |
| venv Python `~/.venvs/neuf` | Python 3.13 ; OpenTimelineIO 0.18.1, pyloudnorm, soundfile, pyflakes | PyPI | imports | ✅ |
| RIFE ncnn (machine seulement ; inutilisable sur Colab, faute de Vulkan) | 20221029 (modèles v4.6…) | GitHub releases | image intermédiaire entre 2 images de la canette qui tourne (720×1280), Vulkan logiciel | ✅ **14 s par image**, lettrage net, sans dédoublement. Utilisable ici pour quelques images ; sur Colab pour une séquence |
| Real-ESRGAN ncnn | 0.2.5.0 (x4plus) | GitHub releases | agrandissement ×4 d'une image 720×1280 | ✅ mais **906 s par image** : inutilisable ici pour de la vidéo (192 images ≈ 48 h), donc à faire uniquement sur Colab. ⚠️ Il lisse le grain (aspect « plastique ») : remettre du grain après |

Espace utilisé : environ 1 Go (dont 0,5 Go pour les binaires ncnn et leurs modèles). Il reste 46 Go libres.

## Déjà présent (non réinstallé)
FFmpeg 6.1.1, Node 22.23, npm 10.9, Remotion 4.0.549 (projet `atelier/projets/neuf-motion-logiciel/remotion`), chrome-headless-shell 1243 (Playwright), Python 3.13, OpenCV 5.1, onnxruntime 1.29, rembg 2.0.88, ImageMagick 6.9, Git 2.43, jq 1.7.

## Volontairement non installé
- **Blender** : il tourne sur Colab (notebook `NEUF_GPU.ipynb`).
- **PyTorch** : la roue CUDA fait environ 2,5 Go et ne sert à rien sans GPU. Tout ce qui demande PyTorch passe par Colab.
- Kdenlive (interface), DaVinci Resolve, Docker, ComfyUI, Natron.

## GPU : notebook Colab `atelier/outils/NEUF_GPU.ipynb`
- Code source : `atelier/outils/neuf_gpu_colab.py`. Côté Claude : `atelier/outils/neuf_gpu.py` (pack, check, envoie, recupere, unpack).
- Fonctionnement : boîte aux lettres sur la branche `neuf-gpu` du dépôt (public ou privé : le jeton sert aussi à lire).
  1. Claude dépose `gpu/attente/job_*.zip`.
  2. L'utilisateur ouvre Colab et clique sur ▶.
  3. Le notebook fait les travaux un par un et renvoie `gpu/resultats/resultat_*.zip` (découpés en morceaux de 90 Mo si besoin).
  4. Claude lance `recupere`.
- Pas de serveur, pas de tunnel, pas de ligne à recopier. Il faut un secret Colab `GITHUB_TOKEN` (jeton fine-grained, Contents read/write sur ce seul dépôt), créé une seule fois.
- Travaux : blender (Cycles OptiX/CUDA), rife, esrgan, propainter, lama, sam2, cotracker, whisper, test.
- **1er lancement réel (12/12)** : la boîte aux lettres marche (2 travaux faits et revenus tout seuls, Tesla T4). Mais **Vulkan ne voit pas le T4 sur Colab** (`vkCreateInstance failed -9`), donc la version ncnn de RIFE est retombée sur le processeur et a produit **des images cassées (rayures) marquées « réussies »**.
- Correctifs :
  - rife et esrgan passent en PyTorch/CUDA avec `ccvfi` (RIFE 4.26 heavy) et `ccrestoration` (Real-ESRGAN x2plus et x4plus). Les poids sont sur les releases GitHub d'EutropicAI.
  - RIFE : l'image est complétée par des bords, et non étirée, au multiple de 64. Le lettrage reste net.
  - **Contrôles automatiques** : une image interpolée qui ne ressemble pas au mélange de ses voisines fait refuser le travail. Ce contrôle refuse bien le résultat cassé (23 images sur 46). Pour esrgan, l'écart entre l'image réduite et l'original doit rester sous 12/255.
  - Testé ici avec PyTorch processeur (environnement temporaire de 5,7 Go, supprimé ensuite) : RIFE à environ 1 s par image, Real-ESRGAN x2 à environ 10 s par image 360×640, images propres.
- Le notebook n'est plus qu'un **lanceur** : il télécharge `moteur/neuf_gpu_colab.py` depuis la branche `neuf-gpu` (API GitHub + jeton) à chaque ▶. `neuf_gpu.py envoie` publie le moteur à jour : plus jamais de notebook à retélécharger.
- Testé ici (sans GPU, avec un faux dépôt local) : dépôt, exécution, renvoi, récupération, deux travaux d'affilée, lancement sans travail, découpage puis recollage d'un gros résultat, jeton absent de tous les fichiers. ✅
- **Validés sur le T4 le 12/12** (moteur PyTorch, lanceur) :
  - rife : 24 → 47 images en 36 s, contrôle 0 suspecte sur 23, lettrage net ;
  - esrgan x2plus : 24 images → 1080×1920 en 75 s, écart réduit/original 2,1/255, bords et gouttes plus nets, grain un peu lissé.
- Encore à valider sur le T4 : blender, propainter, lama, sam2, cotracker, whisper.
