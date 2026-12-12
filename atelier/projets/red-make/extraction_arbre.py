# Extraction de l'arbre du logo d'origine -> arbre_x4.bmp, puis : potrace arbre_x4.bmp -s -o arbre_brut.svg --turdsize 60 --alphamax 1.0 --opttolerance 0.3
import cv2, numpy as np
from PIL import Image
im=cv2.imread('logo_original.jpg'); h,w=im.shape[:2]
b,g,r=[im[...,i].astype(int) for i in range(3)]
yy,xx=np.mgrid[:h,:w]; dans=((xx-469)**2+(yy-470)**2) < 448**2
p=np.clip((np.minimum(r-g,r-b)-20)/60,0,1)*dans
vert=(g-r>15)&(g>50)&(g-b>5); orr=(r>110)&(g>90)&(b<100)&(g-b>30)
texte=cv2.dilate(((vert|orr)&dans).astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
zone=(xx>=345)&(yy>=400)&(yy<=525)
p[zone&texte]=0
p[(yy>=486)&(yy<=500)&(xx>=345)]=0  # filet sous le mot
S=4
big=cv2.GaussianBlur(cv2.resize((p*255).astype(np.uint8),(w*S,h*S),interpolation=cv2.INTER_CUBIC),(0,0),1.0)
bw=(big>128).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(bw,8)
_,_,_,_,c=None,None,None,None,None
_n,lab,st,cen=cv2.connectedComponentsWithStats(bw,8)
big0=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
keep=np.zeros(_n,bool); keep[big0]=True
for i in range(1,_n):
    cx,cy=cen[i]/S
    if st[i,cv2.CC_STAT_AREA]>3000 and not (cx>=340 and 395<=cy<=530): keep[i]=True
print('gardées',keep.sum())
bw=keep[lab].astype(np.uint8)
Image.fromarray(((1-bw)*255).astype(np.uint8)).convert('1').save('arbre_x4.bmp')
z=cv2.resize((1-bw)*255,(w,h),interpolation=cv2.INTER_AREA).astype(np.uint8)
cv2.imwrite('/tmp/claude-0/-home-user-openclawai/641ea356-eb46-5872-9e48-7187e0f060a5/scratchpad/zone4.png',np.hstack([cv2.resize(z[280:560,250:700],(640,398)), cv2.resize(z[90:900,60:700],(504,638))[:398]]))
