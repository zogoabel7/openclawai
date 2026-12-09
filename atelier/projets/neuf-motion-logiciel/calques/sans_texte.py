#!/usr/bin/env python3
"""Affiche de référence SANS TEXTE (canette, main, citron, gouttes conservés), agrandie x2 : sert de référence aux générateurs d'images."""
import numpy as np, cv2
from PIL import Image
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
A = np.array(Image.open('../ref_coca.jpg').convert('RGB')).astype(np.float32); H, W = A.shape[:2]
can = np.load('m_can.npy')
hole = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1) in [(430, 375, 736, 715), (495, 725, 722, 845), (376, 858, 722, 912), (462, 928, 632, 958)]: hole[y0:y1, x0:x1] = 1
hole *= 1 - cv2.dilate((can > .1).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
f = 2; h2, w2 = H//f, W//f
A2 = cv2.resize(A, (w2, h2), interpolation=cv2.INTER_AREA)
m2 = cv2.resize(hole, (w2, h2), interpolation=cv2.INTER_AREA) > .02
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
sol = np.stack([spsolve(M.tocsr(), B[:, c]) for c in range(3)], 1)
F2 = A2.copy(); F2[ys, xs] = sol
F = cv2.resize(F2, (W, H), interpolation=cv2.INTER_CUBIC)
F = F + cv2.GaussianBlur(np.random.default_rng(2).normal(0, 3, F.shape).astype(np.float32), (0, 0), .7)
hf = cv2.GaussianBlur(hole, (0, 0), 2)[..., None]
out = A*(1-hf) + F*hf
ic = np.zeros((H, W), np.uint8); ic[864:906, 378:450] = 255
out8 = cv2.inpaint(np.clip(out, 0, 255).astype(np.uint8), ic, 7, cv2.INPAINT_TELEA)
out = cv2.GaussianBlur(out8.astype(np.float32), (0, 0), .0001)
big = cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (W*2, H*2), interpolation=cv2.INTER_LANCZOS4)
Image.fromarray(big).save('../livrables/NEUF_coca_reference_sans_texte.png')
print(big.shape)
