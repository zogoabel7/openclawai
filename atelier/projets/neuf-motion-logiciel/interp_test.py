import cv2, numpy as np, sys
D='cles/'
KEYS=[(2.4,'k02'),(3.0,'k03'),(3.5,'k04'),(4.0,'k05'),(4.25,'k05b'),(4.33,'k05c'),(4.42,'k05d'),(4.5,'k06'),(5.5,'k08'),(6.2,'k09'),(7.0,'k10'),(7.23,'k10b'),(7.47,'k10c'),(7.7,'k11'),(8.1,'k14')]
img={n:cv2.imread(D+n+'.png') for _,n in KEYS}
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a,b):
    ga=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);gb=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    return dis.calc(ga,gb,None)
H,W=img['k02'].shape[:2]
gx,gy=np.meshgrid(np.arange(W),np.arange(H));gx=gx.astype(np.float32);gy=gy.astype(np.float32)
def warp(im,fl,s):
    return cv2.remap(im,gx-fl[...,0]*s,gy-fl[...,1]*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
cache={}
def pair(i):
    if i not in cache:
        a=img[KEYS[i][1]];b=img[KEYS[i+1][1]]
        cache.clear();cache[i]=(flow(a,b),flow(b,a))
    return cache[i]
def ss(u):return u*u*(3-2*u)
fps=30;out=cv2.VideoWriter(sys.argv[1],cv2.VideoWriter_fourcc(*'mp4v'),fps,(W,H))
t0,t1=float(sys.argv[2]),float(sys.argv[3]);n=int((t1-t0)*fps)
for f in range(n+1):
    t=t0+f/fps
    i=max(j for j in range(len(KEYS)-1) if KEYS[j][0]<=t+1e-9) if t<KEYS[-1][0] else len(KEYS)-2
    ta,tb=KEYS[i][0],KEYS[i+1][0];u=ss(min(1,max(0,(t-ta)/(tb-ta))))
    a=img[KEYS[i][1]];b=img[KEYS[i+1][1]];fab,fba=pair(i)
    wa=warp(a,fab,u);wb=warp(b,fba,1-u)
    fr=cv2.addWeighted(wa,1-u,wb,u,0)
    out.write(fr)
    if len(sys.argv)>4: cv2.imwrite('/tmp/it_%05d.png'%f,fr)
out.release()
