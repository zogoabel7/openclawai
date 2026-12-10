import cv2, numpy as np
D='cles/'
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def fl(a,b): return dis.calc(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),None)
def blend(na,nb,u,out):
    a=cv2.imread(D+na+'.png');b=cv2.imread(D+nb+'.png');H,W=a.shape[:2]
    gx,gy=np.meshgrid(np.arange(W),np.arange(H));gx=gx.astype(np.float32);gy=gy.astype(np.float32)
    fab=fl(a,b);fba=fl(b,a)
    wa=cv2.remap(a,gx-fab[...,0]*u,gy-fab[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    wb=cv2.remap(b,gx-fba[...,0]*(1-u),gy-fba[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite('cles/'+out+'.png',cv2.addWeighted(wa,1-u,wb,u,0))
blend('k05b','k06',0.33,'blend_k05c')
blend('k05b','k06',0.67,'blend_k05d')
blend('k10','k11',0.33,'blend_k10b')
blend('k10','k11',0.67,'blend_k10c')
