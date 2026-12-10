"""Mesures avant/après : flux optique (Farneback) par zone, DMA canette, raccord k04."""
import sys, cv2, numpy as np
def lire(p):
    cap=cv2.VideoCapture(p); im=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        im.append(f)
    return im
Z={'veste_g':(0,95,260,880),'veste_d':(365,660,300,880),'revers_d':(355,470,230,420),'cou':(110,255,95,200),'machoire':(100,250,0,80),'boucle':(30,95,0,62)}
def mesure(p,out=None):
    im=lire(p); g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in im]
    res={k:[] for k in Z}
    for t in range(len(g)-1):
        fl=cv2.calcOpticalFlowFarneback(g[t],g[t+1],None,0.5,4,21,5,7,1.5,0)
        m=np.hypot(fl[...,0],fl[...,1])
        for k,(x0,x1,y0,y1) in Z.items(): res[k].append(float(m[y0:y1,x0:x1].mean()))
    can=np.load(sys.path[0]+'/m_can_fill.npy')
    can=cv2.erode(can.astype(np.uint8),np.ones((5,5),np.uint8))>0
    can[:260]=False  # sous le rebord (jus)
    dma=[float(np.abs(im[t+1].astype(int)-im[t].astype(int))[can].mean()) for t in range(len(im)-1)]
    return im,res,dma
for p in sys.argv[1:]:
    im,res,dma=mesure(p)
    print('==',p)
    for k,v in res.items():
        v=np.array(v)
        d2=np.abs(np.diff(v))
        print(f'{k:9s} moy {v.mean():.3f}  min {v.min():.3f}  max {v.max():.3f}  0-47 {v[:48].mean():.3f}  48-95 {v[48:].mean():.3f}  saut max {d2.max():.3f}')
    print('DMA canette max %.2f moy %.2f'%(max(dma),np.mean(dma)))
    k=cv2.resize(cv2.imread(sys.path[0]+'/../../cles/k04.png'),(672,896),interpolation=cv2.INTER_AREA)
    print('écart 96/k04 %.2f  95/k04 %.2f  90/k04 %.2f'%tuple(np.abs(im[t].astype(float)-k).mean() for t in (96,95,90)))
    np.save(p.split('/')[-1]+'.flux.npy',np.array([res[k] for k in Z]))
