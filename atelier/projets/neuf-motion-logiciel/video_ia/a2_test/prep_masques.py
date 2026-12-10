"""Masques canette + main (+ manche) par image, rembg isnet, mis en cache."""
import sys, numpy as np, cv2
from PIL import Image
from rembg import new_session, remove
s = new_session('isnet-general-use')
H, W = 896, 672
haut = 150
out = np.zeros((121, H, W), np.uint8)
for t in range(121):
    f = cv2.imread('src/%03d.png' % t)
    box = (30, max(0, haut), W, H)
    m = np.array(remove(Image.fromarray(f[:, :, ::-1]).crop(box), session=s, only_mask=True))
    M = np.zeros((H, W), np.uint8); M[box[1]:, box[0]:] = (m > 127)
    # trous bouchés
    ff = M.copy(); pad = np.zeros((H + 2, W + 2), np.uint8)
    inv = (1 - M).astype(np.uint8); cv2.floodFill(inv, pad, (0, H - 1), 0)
    # inv now : 1 = trous intérieurs non reliés au bord (0,H-1)
    M = M | inv
    n, lab, st, _ = cv2.connectedComponentsWithStats(M, 8)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = st[:, cv2.CC_STAT_AREA] > 4000; keep[0] = False
        M = keep[lab].astype(np.uint8)
    out[t] = M
    ys = np.where(M.any(1))[0]
    haut = (ys.min() - 60) if len(ys) else 150
    print(t, haut, M.sum(), flush=True)
np.save('cache/rigide_brut.npy', out)
