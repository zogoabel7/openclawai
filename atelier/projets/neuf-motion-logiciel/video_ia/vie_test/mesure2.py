"""Flux optique calibré : CLAHE + Farneback (10 itérations), pas de 1 et de 4 images, par zone."""
import sys, cv2, numpy as np
cl=cv2.createCLAHE(4.0,(8,8))
def lire(p):
    cap=cv2.VideoCapture(p); im=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        im.append(cl.apply(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)))
    return im
Z={'veste_g':(0,95,260,880),'veste_d':(365,660,300,880),'revers_d':(355,470,230,420),'cou':(110,255,95,200),'machoire':(100,250,0,80),'boucle':(30,95,0,62)}
for p in sys.argv[1:]:
    g=lire(p); print('==',p)
    for pas in (1,4):
        res={k:[] for k in Z}
        for t in range(len(g)-pas):
            fl=cv2.calcOpticalFlowFarneback(g[t],g[t+pas],None,0.5,3,15,10,5,1.1,0)
            m=np.hypot(fl[...,0],fl[...,1])/pas
            for k,(x0,x1,y0,y1) in Z.items(): res[k].append(float(m[y0:y1,x0:x1].mean()))
        for k,v in res.items():
            v=np.array(v); print(f'pas {pas} {k:9s} moy {v.mean():.3f} min {v.min():.3f} max {v.max():.3f}  0-47 {v[:48].mean():.3f} 48-fin {v[48:].mean():.3f} saut {np.abs(np.diff(v)).max():.3f}')
        np.save(p.split('/')[-1]+f'.fb{pas}.npy',np.array([res[k] for k in Z]))
