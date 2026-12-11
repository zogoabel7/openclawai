# Image de départ 9:16 de la scène citron : canette seule, basse dans le cadre, beaucoup d'air au-dessus.
import sys, numpy as np
from PIL import Image, ImageFilter
S=sys.argv[1]  # dossier contenant can_cut.png (détourage rembg de image_depart_canette_seule.png)
src=np.array(Image.open('gemini_video/image_depart_canette_seule.png').convert('RGB')).astype(np.float32)
bgc=np.median(src[100:300,50:250].reshape(-1,3),0)
can=Image.open(S+'/can_cut.png'); a=np.array(can)[:,:,3]; ys,xs=np.where(a>128)
can=can.crop((xs.min()-4,ys.min()-4,xs.max()+5,ys.max()+5))
sc=0.66; can=can.resize((int(can.width*sc),int(can.height*sc)),Image.LANCZOS)
c=np.array(can).astype(np.float32); h,w=c.shape[:2]
yy,xx=np.mgrid[:h,:w]
# épaule : du bord du couvercle (x 14..283 à y 3) jusqu'au corps (x 3..294 à y 44), courbe douce
t=np.clip((yy-12)/18.0,0,1); t=np.sin(t*np.pi/2)
L=15-10*t; R=279+13*t
m=np.clip(xx-L+1,0,1)*np.clip(R-xx+1,0,1); m[yy<2]=0
c[:,:,3]*=np.where(yy<46,m,np.clip(xx-4,0,1))
can=Image.fromarray(c.clip(0,255).astype(np.uint8))
W,H=1080,1920; Y,X=np.mgrid[:H,:W]
g=bgc[None,None,:]*(1+0.05*np.exp(-(((X-300)/700)**2+((Y-500)/800)**2)))[...,None]
img=Image.fromarray(np.clip(g,0,255).astype(np.uint8)).convert('RGBA')
bx=(W-w)//2; by=1770-h
sa=np.exp(-(((X-(W/2+40))/(w*0.75))**2+((Y-1772)/22)**2))*0.55
shadow=Image.fromarray((sa*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
img=Image.composite(Image.new('RGBA',(W,H),(90,50,0,255)),img,shadow).convert('RGBA')
img.alpha_composite(can,(bx,by))
n=np.random.default_rng(3).normal(0,4.0,(H,W,1))
Image.fromarray(np.clip(np.array(img.convert('RGB')).astype(np.float32)+n,0,255).astype(np.uint8)).save('gemini_video/image_depart_citron.png')
