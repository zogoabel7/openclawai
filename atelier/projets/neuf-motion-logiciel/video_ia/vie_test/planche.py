"""Planches numérotées et gros plans. usage: planche.py video.mp4 prefixe"""
import sys,cv2,numpy as np
def lire(p):
    cap=cv2.VideoCapture(p); im=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        im.append(f)
    return im
v,pre=sys.argv[1],sys.argv[2]
im=lire(v)
def lab(i,t):
    i=i.copy(); cv2.rectangle(i,(0,0),(46,18),(0,0,0),-1); cv2.putText(i,str(t),(3,14),0,0.5,(255,255,255),1); return i
# planche de 12 images en 1/2
for d in range(0,97,24):
    ts=[min(96,d+k*2) for k in range(12)]
    th=[lab(cv2.resize(im[t],(224,299),interpolation=cv2.INTER_AREA),t) for t in ts]
    cv2.imwrite(f'{pre}_planche_{d:03d}.png',np.vstack([np.hstack(th[0:6]),np.hstack(th[6:12])]))
# gros plans x3 : (nom, x0,y0,w,h)
Zs=[('canette_haut',80,180,300,110),('canette_bas',120,600,230,230),('cou_boucle',0,0,320,230),('revers',300,180,300,300),('citron',240,0,300,240)]
for n,x0,y0,w,h in Zs:
    for d in (0,48):
        ts=list(range(d,min(97,d+49),8))
        s=2 if w>200 else 3
        th=[lab(cv2.resize(im[t][y0:y0+h,x0:x0+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),t) for t in ts]
        rows=[np.hstack(th[i:i+3]) for i in range(0,len(th)-len(th)%3,3)]
        cv2.imwrite(f'{pre}_zoom_{n}_{d:03d}.png',np.vstack(rows))
