# Audit de la machine (phase 1) — 11/12/2026

Audit en lecture seule, fait avant toute installation.

## Matériel
| Élément | Constat |
|---|---|
| Système | Ubuntu 24.04.5 LTS, noyau 6.18 |
| Processeur | Intel Xeon 2,3 GHz, 4 cœurs |
| Mémoire | 15 Go (14 Go libres) |
| Disque | environ 47 Go libres sur environ 70 Go alloués à la session (le `df` affiche 252 Go, mais c'est le disque partagé) |
| GPU | aucun (pas de `/dev/dri`, pas de `nvidia-smi`). Vulkan logiciel disponible (`/opt/lavapipe`, sur le processeur) |
| Machine | temporaire : elle est reprise après inactivité, donc tout doit être reproductible et versionné |

## Logiciels présents
| Outil | État |
|---|---|
| FFmpeg / FFprobe | 6.1.1 ✓ : x264, x265, SVT-AV1, VP9, ProRes, DNxHD, AAC, Opus, MP3 ; filtres loudnorm, ebur128, rubberband, blackdetect, silencedetect, freezedetect, lut3d, zscale, minterpolate, vidstab, drawtext, ass |
| Node.js / npm | 22.23 / 10.9 ✓ |
| Remotion | 4.0.549, déjà en place dans `atelier/projets/neuf-motion-logiciel/remotion` ✓ |
| Navigateur sans interface | Chromium et chrome-headless-shell 1243 (Playwright) dans `/opt/pw-browsers` ✓ |
| Python | 3.13 + venv + pip ✓ ; OpenCV 5.1, NumPy 2.5, SciPy, scikit-image, Pillow, onnxruntime 1.29, rembg ✓ |
| Git, jq, ImageMagick 6 | ✓ |
| **Blender** | **absent ici. Il est sur Colab** (notebook `atelier/outils/blender_colab.ipynb`, Blender 5.2.5 sur T4) |
| MLT / melt | **manquant** |
| MediaInfo, SoX, rubberband (CLI), exiftool | **manquants** |
| rclone | absent du PATH (`/opt/rclone` contient un binaire système, pas pour nous) |
| torch, faster-whisper, OpenTimelineIO, pyloudnorm, soundfile | **manquants** |

## Réseau
- Autorisés : dépôts Ubuntu (apt), PyPI, npm, GitHub (y compris les fichiers de « releases »).
- Bloqués : huggingface.co, download.blender.org, remotion.media, skills.sh, *.trycloudflare.com (sauf hôte ajouté à la main).
- Conséquence : les poids des modèles d'IA (SAM 2, CoTracker, Whisper, etc.) ne se téléchargent PAS ici, alors que Colab y accède.

## Tailles des paquets apt (installés)
| Paquet | Version | Taille installée |
|---|---|---|
| melt (+ libmlt7, libmlt++7, modules) | 7.22.0 | environ 25 Mo en tout |
| mediainfo | 24.01 | < 1 Mo |
| sox | 14.4.2 | < 1 Mo |
| rubberband-cli | 3.3.0 | < 1 Mo |
| rclone | 1.60.1 | 61 Mo |
| libimage-exiftool-perl | 12.76 | 24 Mo |
| blender (apt, pour mémoire) | 4.0.2 | environ 400 Mo avec 68 dépendances → **non installé : Blender reste sur Colab** |

## Problèmes de compatibilité relevés
1. **Le prompt suppose Blender installé ici** : c'est faux, il est sur Colab. Tout rendu 3D passe par un job Colab.
2. **« Installer le Chrome Headless Shell supporté par Remotion »** : son téléchargement passe par remotion.media, qui est bloqué. On réutilise celui de Playwright (`remotion.config.ts` → `setBrowserExecutable`), testé et fonctionnel (vidéo motion v1 à v4).
3. **Ancien notebook Colab** : il lance un serveur HTTP et un tunnel trycloudflare, donc un « worker distant ». C'est exactement ce que le prompt interdit et ce que Colab gratuit déconseille. En plus, il fallait autoriser à la main un nouvel hôte à chaque session. → À remplacer par un notebook « à la demande » (paquet de travail en entrée, résultats en sortie, aucun serveur).
4. **rendus Remotion en parallèle** : lancer plusieurs `remotion still` en même temps fait planter le cache Rspack. Il faut construire le bundle une fois, puis rendre depuis le dossier.
5. **Kdenlive** : sans interface graphique ici, on ne peut pas prouver qu'un `.kdenlive` s'ouvre dans Kdenlive. On peut seulement prouver que `melt` le rend.
