# Exporte pour Remotion : images brutes (recadencées, non étalonnées) et étalonnées sans texte, demi-résolution, + images finales.
import cv2, numpy as np, os, sys
sys.argv=['x']
src_code=open('rendu_final_fr.py').read().split('# calques de texte')[0]
exec(src_code)
P='../remotion/public/coca'
for d in ('brut','etal','final'): os.makedirs(f'{P}/{d}',exist_ok=True)
cache={}
for n,x in enumerate(ts):
    j=min(int(round(x)),len(src)-1); s,i=src[j]
    if (s,i) not in cache: cache={(s,i):ET.traite(s,i)}
    f=cache[(s,i)]
    cv2.imwrite(f'{P}/brut/{n:03d}.jpg',cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
    e=finition(etalonne(f))
    cv2.imwrite(f'{P}/etal/{n:03d}.jpg',cv2.resize(e,(540,960),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
c=cv2.VideoCapture('../../../../livrables/NEUF_coca_citron_FR_8s_v1.mp4'); n=0
while True:
    ok,f=c.read()
    if not ok: break
    cv2.imwrite(f'{P}/final/{n:03d}.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,92]); n+=1
print('ok',len(ts),n)
