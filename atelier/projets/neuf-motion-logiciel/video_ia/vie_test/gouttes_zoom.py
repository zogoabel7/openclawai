import sys,cv2,numpy as np
sys.path.insert(0,'../..')
def lire(p):
    cap=cv2.VideoCapture(p); im=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        im.append(f)
    return im
im=lire(sys.argv[1]); pre=sys.argv[2]
plan=[(246,710,8),(209,622,22),(253,646,40),(195,681,56)]
for k,(x,y,t0) in enumerate(plan):
    ts=[t0+i*3 for i in range(12) if t0+i*3<=96]+[96]
    th=[]
    for t in ts:
        c=cv2.resize(im[t][y-20:830,x-25:x+25],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        cv2.rectangle(c,(0,0),(30,14),(0,0,0),-1); cv2.putText(c,str(t),(2,11),0,0.4,(255,255,255),1); th.append(c)
    cv2.imwrite(f'{pre}_goutte{k}.png',np.hstack(th))
