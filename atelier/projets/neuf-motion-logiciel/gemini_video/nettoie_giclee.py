# Retire la giclée du premier choc (v2, images ~92-125) : gouttes pâles sur le fond orange, à gauche et au-dessus de la canette.
import cv2, numpy as np
def nettoie(f):
    h,w=f.shape[:2]
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(np.int16)
    zone=np.zeros((h,w),np.uint8)
    zone[300:760,0:245]=1          # à gauche de la canette
    zone[300:673,245:380]=1        # au-dessus du couvercle, côté gauche
    pale=(hsv[...,1]<200)&(hsv[...,2]>150)   # le fond orange est très saturé (S>220), les gouttes non
    m=(pale&(zone>0)).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((5,5),np.uint8))
    if m.sum()==0: return f,0
    return cv2.inpaint(f,m,6,cv2.INPAINT_TELEA), int((m>0).sum())
if __name__=='__main__':
    import sys
    c=cv2.VideoCapture('scene_citron_v2.mp4')
    for i in range(130):
        ok,f=c.read()
        if i in (98,102,108,115):
            g,n=nettoie(f); print(i,n)
            cv2.imwrite(sys.argv[1]+'/clean%d.png'%i,np.hstack([f[300:800,0:450],g[300:800,0:450]]))
