#!/usr/bin/env bash
# NEUF VIDEO STUDIO — installation légère de la machine (sans GPU). Idempotent : relançable sans risque.
# Usage : bash atelier/stack/install.sh
set -euo pipefail
echo "== apt (MLT, MediaInfo, SoX, rubberband, rclone, exiftool)"
need=()
for p in melt mediainfo sox libsox-fmt-all rubberband-cli rclone libimage-exiftool-perl jq; do
  dpkg -s "$p" >/dev/null 2>&1 || need+=("$p")
done
if [ ${#need[@]} -gt 0 ]; then
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "${need[@]}"
fi
echo "== Python : environnement ~/.venvs/neuf (réutilise OpenCV, NumPy, SciPy, onnxruntime, rembg du système)"
[ -x ~/.venvs/neuf/bin/python ] || python3 -m venv --system-site-packages ~/.venvs/neuf
~/.venvs/neuf/bin/pip install -q opentimelineio==0.18.1 pyloudnorm soundfile pyflakes
echo "== Binaires ncnn (RIFE, Real-ESRGAN) depuis les releases GitHub, modèles inclus"
B=~/.local/neuf-bin; mkdir -p "$B"
if [ ! -x "$B/rife-ncnn-vulkan-20221029-ubuntu/rife-ncnn-vulkan" ]; then
  curl -sSfL -o "$B/rife.zip" https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-ubuntu.zip
  unzip -q -o "$B/rife.zip" -d "$B" && rm "$B/rife.zip"
fi
if [ ! -x "$B/realesrgan/realesrgan-ncnn-vulkan" ]; then
  curl -sSfL -o "$B/esr.zip" https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-ubuntu.zip
  mkdir -p "$B/realesrgan" && unzip -q -o "$B/esr.zip" -d "$B/realesrgan" && rm "$B/esr.zip"
fi
chmod +x "$B"/rife-ncnn-vulkan-20221029-ubuntu/rife-ncnn-vulkan "$B"/realesrgan/realesrgan-ncnn-vulkan
echo "== Remotion : dépendances du projet (navigateur = chrome-headless-shell de Playwright, déjà présent)"
R="$(cd "$(dirname "$0")/../projets/neuf-motion-logiciel/remotion" && pwd)"
[ -d "$R/node_modules" ] || (cd "$R" && npm ci --silent)
echo "== Versions"
melt --version 2>&1 | head -1; mediainfo --version | tail -1; sox --version; rubberband --version 2>&1 | head -1
rclone --version | head -1; exiftool -ver; ffmpeg -version | head -1; node -v
~/.venvs/neuf/bin/python -c "import opentimelineio,cv2;print('otio',opentimelineio.__version__,'opencv',cv2.__version__)"
df -h / | tail -1 | awk '{print "disque libre :",$4}'
