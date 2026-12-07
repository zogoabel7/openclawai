# Extrait la vapeur d'une photo (passe-haut) pour la repasser PAR-DESSUS un titre (effet profondeur).
# Usage : python3 vapeur_carelle.py bg.png steam.png  (zone à ajuster dans m[...])
import sys
from PIL import Image, ImageFilter
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB');a=np.asarray(im).astype(float)
b=np.asarray(im.filter(ImageFilter.GaussianBlur(28))).astype(float)
hp=np.clip((a-b).mean(2)-1.5,0,None)
m=np.zeros(a.shape[:2]);m[330:1000,360:680]=1
m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(50))).astype(float)/255
st=np.zeros(a.shape[:2]+(4,),'uint8');st[...,:3]=[245,232,214];st[...,3]=np.clip(hp*m*5.5,0,255).astype('uint8')
Image.fromarray(st).filter(ImageFilter.GaussianBlur(2.5)).save(sys.argv[2])
