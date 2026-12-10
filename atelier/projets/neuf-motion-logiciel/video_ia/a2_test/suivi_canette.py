import cv2, numpy as np, sys
sys.path.insert(0,'../..')
H,W=896,672
can0=np.load('../vie_test/m_can_fill.npy').astype(np.uint8)
def g(im): return cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2.0)
def peau(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    return ((L<110)|((hsv[...,0]<16)&(hsv[...,1]>80)&(L<170))).astype(np.uint8)
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6)
f0=cv2.imread('src/000.png'); T=g(f0); tm=cv2.erode(can0,np.ones((7,7),np.uint8))
Hs=[np.eye(3,dtype=np.float32)]; prev=np.eye(3,dtype=np.float32)
fprev=f0
for t in range(1,121):
    f=cv2.imread('src/%03d.png'%t)
    # pas à pas (image précédente -> courante), masque = canette précédente sans peau
    mprev=cv2.warpPerspective(tm,prev,(W,H),flags=cv2.INTER_NEAREST)
    mprev=(mprev&(1-peau(fprev))&(1-cv2.dilate(peau(fprev),np.ones((9,9),np.uint8)))).astype(np.uint8)
    D=np.eye(3,dtype=np.float32)
    try: _,D=cv2.findTransformECC(g(fprev),g(f),D,cv2.MOTION_HOMOGRAPHY,crit,mprev,5)
    except cv2.error as e: print('ecc', t, e)
    # D : coord prev -> coord cur (findTransformECC renvoie la carte template->input)
    Hc=(D@prev); Hc/=Hc[2,2]
    Hs.append(Hc.astype(np.float32)); prev=Hc; fprev=f
    c=cv2.perspectiveTransform(np.float32([[[230,230]],[[230,810]]]),Hc)
    print(t,c.reshape(-1).round(1),flush=True)
np.save('cache/H_canette.npy',np.array(Hs))
