# Découpe Albert en 9 bandes-bougies qui montent (canevas 2160×2700 = affiche 1080×1350 en ×2)
import numpy as np, cv2, sys
from PIL import Image
from rembg import remove, new_session
CW, CH = 2160, 2700
src = Image.open('albert_portrait.jpg').convert('RGB')
cut = remove(src, session=new_session('isnet-general-use'))
a = np.array(cut).astype(np.float32)
al = a[..., 3] / 255.
g = cv2.cvtColor(a[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.
# contraste profond (courbe en S) + noirs denses
g = np.clip((g - 0.04) / 0.92, 0, 1); g = g * g * (3 - 2 * g) * 0.85 + g * 0.15
h, w = g.shape
ys, xs = np.where(al > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
# lumière bleue électrique sur le côté droit (rim light) + froid dans les ombres
xx = np.linspace(0, 1, w)[None, :].repeat(h, 0)
rim = np.clip((xx - 0.55) / 0.45, 0, 1) ** 1.6
blue = np.array([0.17, 0.48, 1.0])                         # #2B7AFF
rgb = g[..., None] * np.array([0.93, 0.95, 1.0])          # N&B légèrement froid
rgb = rgb + (blue[None, None] * rim[..., None] * 0.55 * (0.35 + 0.65 * g[..., None]))
rgb = np.clip(rgb, 0, 1)
# mise à l'échelle : hauteur du sujet = 2350 px, bas du buste coupé par le bas du canevas
S = 2150 / (y1 - y0)
rgb = np.clip(cv2.resize(rgb, (int(w * S), int(h * S)), interpolation=cv2.INTER_LANCZOS4), 0, 1)
al = np.clip(cv2.resize(al, (int(w * S), int(h * S)), interpolation=cv2.INTER_LINEAR), 0, 1)
x0, x1, y0 = int(x0 * S), int(x1 * S), int(y0 * S)
cx = int(CW * 0.555)                                       # sujet au centre-droit
top = 640                                                  # haut du crâne sur le canevas
out = np.zeros((CH, CW, 4), np.float32)
N, GAP = 9, 14
bw = (x1 - x0) / N
offs = [0, -60, -25, -85, -100, -88, -130, -210, -330]
wicks = []
full = np.dstack([rgb, al]).astype(np.float32)
canvas = Image.new('RGBA', (CW, CH), (0,0,0,0))
dx = cx - (x0 + x1) // 2
for i in range(N):
    sx0, sx1 = int(x0 + i * bw + GAP / 2), int(x0 + (i + 1) * bw - GAP / 2)
    dy = top - y0 + offs[i]
    band = full[:, sx0:sx1].copy()
    if i == N - 1:
        lum = band[..., :3].mean(2, keepdims=True)
        band[..., :3] = np.clip(lum * 0.55 + blue * (0.35 + 0.75 * lum), 0, 1)
    canvas.alpha_composite(Image.fromarray((band * 255).astype(np.uint8), 'RGBA'), (0, 0)) if False else None
    tile = Image.fromarray((band * 255).astype(np.uint8), 'RGBA')
    layer = Image.new('RGBA', (CW, CH), (0,0,0,0)); layer.paste(tile, (sx0 + dx, dy)); canvas.alpha_composite(layer)
    rows = np.where(al[:, sx0:sx1].max(1) > 0.5)[0]
    if len(rows):
        ttop = rows.min() + dy; xm = (sx0 + sx1) // 2 + dx
        L = [70, 40, 90, 55, 80, 45, 100, 60, 130][i]
        wicks.append((xm, ttop - L, ttop, i == N - 1))
img = canvas
from PIL import ImageDraw
d = ImageDraw.Draw(img)
for xm, ya, yb, last in wicks:                             # mèches
    d.line([(xm, ya), (xm, yb)], fill=(43, 122, 255, 255) if last else (235, 240, 255, 230), width=4)
img.save('albert_bougies.png')
import json; json.dump({'wicks': [[int(v) for v in w[:3]] + [w[3]] for w in wicks]}, open('bougies.json', 'w'))
print('ok', img.size, wicks[-1])
