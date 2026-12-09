#!/usr/bin/env python3
"""Découpe l'affiche de référence en calques : plate (fond+femme sans canette/citron/gouttes/texte), canette+main, citron."""
import numpy as np, cv2
from PIL import Image
from rembg import new_session, remove
im = Image.open('../ref_coca.jpg').convert('RGB'); A = np.array(im).astype(np.float32)
H, W = A.shape[:2]
s = new_session('isnet-general-use')

def crop_mask(box):
    m = np.array(remove(im.crop(box), session=s, only_mask=True)).astype(np.float32)/255
    out = np.zeros((H, W), np.float32); out[box[1]:box[3], box[0]:box[2]] = m; return out
can = crop_mask((80, 340, 560, 981))
lem = crop_mask((500, 20, 720, 240))
# raffinage léger : seuil doux pour des bords nets
def soft(m, a=.25, b=.75): return np.clip((m-a)/(b-a), 0, 1)
can, lem = soft(can), soft(lem)
# icône « REFRESHINGLY LEMON » collée au poignet : on ne garde, dans cette zone, que les pixels sombres (peau)
_L = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
_z = np.zeros_like(can); _z[855:, 372:] = 1
_keep = (_L < 105).astype(np.float32); _keep = cv2.morphologyEx(_keep, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
can = can*(1-_z) + can*_z*_keep
_r = can[840:960, 360:520].copy()
_cl = cv2.morphologyEx(np.pad(_r, 40, mode='edge'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))[40:-40, 40:-40]
_w = np.zeros_like(_r); _w[864-840:906-840, 378-360:450-360] = 1; _w = cv2.GaussianBlur(_w, (0, 0), 4)
can[840:960, 360:520] = _r*(1-_w) + np.maximum(_r, _cl)*_w
np.save('m_can.npy', can); np.save('m_lem.npy', lem)

def dil(m, k): return cv2.dilate((m > .05).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(np.float32)
hole = np.maximum(dil(can, 25), dil(lem, 25))
# texte et logos
for (x0, y0, x1, y1) in [(430, 375, 736, 981), (365, 845, 436, 915)]:
    hole[y0:y1, x0:x1] = 1
# gouttes et filet de jus
DROPS = [(455,144),(460,236),(414,237),(687,242),(585,278),(472,305),(480,365),(426,402),(67,331),(75,373),(88,428),(98,568),(70,160),(510,205),(542,262)]
for (x, y) in DROPS: cv2.circle(hole, (x, y), 14, 1, -1)
hole[200:345, 530:562] = 1                      # filet de jus
L = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
spots = (L - cv2.GaussianBlur(L, (0, 0), 5)) > 9
spots[:340, 90:400] = False                       # visage et boucles
spots = cv2.morphologyEx(spots.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, 1), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(spots)
small = np.zeros((H, W), np.float32)
for i in range(1, n):
    if st[i, 4] < 260: small[lab == i] = 1
small = cv2.dilate(small, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
hole = np.maximum(hole, small * (1 - dil(can, 3)))
hole = cv2.GaussianBlur(hole, (0, 0), 3); hole = (hole > .2).astype(np.float32)
np.save('hole.npy', hole)

# remplissage harmonique (Laplace) à 1/3 de résolution : dégradé lisse sans paliers
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
f = 3
h2, w2 = H//f, W//f
A2 = cv2.resize(A, (w2, h2), interpolation=cv2.INTER_AREA)
m2 = cv2.resize(hole, (w2, h2), interpolation=cv2.INTER_AREA) > .02
m2 = cv2.dilate(m2.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
idx = -np.ones((h2, w2), int); ys, xs = np.nonzero(m2); idx[ys, xs] = np.arange(len(ys))
M = lil_matrix((len(ys), len(ys))); B = np.zeros((len(ys), 3))
for k, (y, x) in enumerate(zip(ys, xs)):
    deg = 0
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        yy, xx = y+dy, x+dx
        if 0 <= yy < h2 and 0 <= xx < w2:
            deg += 1
            if m2[yy, xx]: M[k, idx[yy, xx]] = -1
            else: B[k] += A2[yy, xx]
    M[k, k] = deg
M = M.tocsr(); sol = np.stack([spsolve(M, B[:, c]) for c in range(3)], 1)
F2 = A2.copy(); F2[ys, xs] = sol
F = cv2.resize(F2, (W, H), interpolation=cv2.INTER_CUBIC)
rng = np.random.default_rng(3)
F = F + cv2.GaussianBlur(rng.normal(0, 3.0, F.shape).astype(np.float32), (0, 0), .7)*hole[..., None]
hf = cv2.GaussianBlur(hole, (0, 0), 2.2)[..., None]
plate = A*(1-hf) + F*hf
Image.fromarray(np.clip(plate, 0, 255).astype(np.uint8)).save('plate.png')

def rgba(img, m, name, box):
    x0, y0, x1, y1 = box
    a = np.dstack([img[y0:y1, x0:x1], (m[y0:y1, x0:x1]*255)[..., None]]).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(name)
_ic = np.zeros((H, W), np.uint8); _ic[864:906, 378:450] = 255
A = cv2.inpaint(np.clip(A, 0, 255).astype(np.uint8), _ic, 7, cv2.INPAINT_TELEA).astype(np.float32)
rgba(A, can, 'can.png', (80, 340, 560, 981)); rgba(A, lem, 'lemon.png', (500, 20, 720, 240))
print('ok')
