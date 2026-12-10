# v2 : visage intact (pas de barreaux), seules les épaules/le costume deviennent des bougies
import numpy as np, cv2, json
from PIL import Image, ImageDraw
from rembg import remove, new_session
CW, CH = 2160, 2700
src = Image.open('albert_portrait.jpg').convert('RGB')
a = np.array(remove(src, session=new_session('isnet-general-use'))).astype(np.float32)
al = a[..., 3] / 255.
g = cv2.cvtColor(a[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.
g = np.clip((g - 0.04) / 0.92, 0, 1); g = g * g * (3 - 2 * g) * 0.85 + g * 0.15
h, w = g.shape
ys, xs = np.where(al > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
xx = np.linspace(0, 1, w)[None, :].repeat(h, 0)
rim = np.clip((xx - 0.55) / 0.45, 0, 1) ** 1.6
blue = np.array([0.17, 0.36, 1.0])
rgb = np.clip(g[..., None] * np.array([0.93, 0.95, 1.0]) + blue * rim[..., None] * 0.5 * (0.35 + 0.65 * g[..., None]), 0, 1)
S = 2150 / (y1 - y0)
rgb = np.clip(cv2.resize(rgb, (int(w * S), int(h * S)), interpolation=cv2.INTER_LANCZOS4), 0, 1)
al = np.clip(cv2.resize(al, (int(w * S), int(h * S)), interpolation=cv2.INTER_LINEAR), 0, 1)
x0, x1, y0 = int(x0 * S), int(x1 * S), int(y0 * S)
full = np.dstack([rgb, al])
dx = int(CW * 0.555) - (x0 + x1) // 2
dy = 640 - 90 - y0
N, GAP = 9, 14
bw = (x1 - x0) / N
# décalage vertical (canevas ×2) : gauche plus bas, centre fixe, droite plus haut
offs = {0: 190, 1: 90, 7: -170, 8: -380}
canvas = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
def paste(arr, x, y):
    layer = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    layer.paste(Image.fromarray((arr * 255).astype(np.uint8), 'RGBA'), (x, y)); canvas.alpha_composite(layer)
edges = [int(x0 + i * bw) for i in range(N + 1)]
# bloc central (bandes 2 à 6) : visage entier
c0, c1 = edges[2] + GAP // 2, edges[7] - GAP // 2
paste(full[:, c0:c1].copy(), c0 + dx, dy)
wicks = []
for i, o in offs.items():
    sx0, sx1 = edges[i] + GAP // 2, edges[i + 1] - GAP // 2
    band = full[:, sx0:sx1].copy()
    if i == 8:
        lum = band[..., :3].mean(2, keepdims=True)
        band[..., :3] = np.clip(lum * 0.55 + blue * (0.35 + 0.75 * lum), 0, 1)
    paste(band, sx0 + dx, dy + o)
    rows = np.where(al[:, sx0:sx1].max(1) > 0.5)[0]
    ttop = rows.min() + dy + o; xm = (sx0 + sx1) // 2 + dx
    wicks.append((xm, ttop - {0: 70, 1: 50, 7: 80, 8: 140}[i], ttop, i == 8))
# fentes dans le costume uniquement (sous le col) pour les bandes centrales
A = np.array(canvas)
suit_y = 1830
for i in range(3, 7):
    xe = edges[i] + dx
    A[suit_y:, xe - GAP // 2:xe + GAP // 2, 3] = 0
canvas = Image.fromarray(A)
d = ImageDraw.Draw(canvas)
for xm, ya, yb, last in wicks:
    d.line([(xm, ya), (xm, yb)], fill=(43, 92, 255, 255) if last else (235, 240, 255, 230), width=4)
canvas.save('albert_bougies_v2.png')
json.dump({'wicks': [[int(v) for v in t[:3]] for t in wicks], 'edges': [e + dx for e in edges]}, open('bougies_v2.json', 'w'))
print(json.load(open('bougies_v2.json')))
