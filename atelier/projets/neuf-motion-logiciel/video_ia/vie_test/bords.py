import cv2,numpy as np
def strip(x0,y0,w,h,nom,ts=range(30,91,6),s=5):
  th=[]
  for t in ts:
    c=cv2.resize(cv2.imread('out/%03d.png'%(t+1))[y0:y0+h,x0:x0+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.putText(c,str(t),(3,14),0,0.5,(255,255,255),1); th.append(c)
  c=cv2.resize(cv2.imread('src/051.png')[y0:y0+h,x0:x0+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.putText(c,'src50',(3,14),0,0.5,(255,255,255),1); th.append(c)
  n=len(th)//2; cv2.imwrite(nom,np.vstack([np.hstack(th[:n]),np.hstack(th[n:2*n])]))
strip(80,250,50,50,'v3_bord_gauche_canette.png')
strip(90,200,60,40,'v3_coin_haut_gauche.png')
strip(310,200,60,50,'v3_coin_haut_droit.png')
strip(330,450,40,60,'v3_bord_droit_milieu.png')
strip(90,770,60,60,'v3_coin_bas_gauche.png')
