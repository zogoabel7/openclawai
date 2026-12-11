# Rendu final de la scène citron : v2 (nettoyée) + B, vitesse variable avec rampes douces,
# images nettes seulement (pas de fondu : le lettrage se dédoublait), 1080x1920, étalonnage, vignette, grain, netteté.
import cv2, numpy as np, subprocess, json
from nettoie_giclee import nettoie
def frames(p,n=None):
    c=cv2.VideoCapture(p); out=[]
    while n is None or len(out)<n:
        ok,f=c.read()
        if not ok: break
        out.append(f)
    return out
v2=frames('scene_citron_v2.mp4',129); B=frames('scene_citron_B.mp4',217)
for i in range(92,126): v2[i]=nettoie(v2[i])[0]
src=v2[2:]+B                 # on saute les 2 premières images de la v2 (ombre qui apparaît d'un coup)
OFF=2; NB=len(v2)-OFF        # index où commence B dans src
# zones de vitesse : (début, fin, vitesse) en index de src
Z=[(0,50,1.6),(50,92,1.7),(92,116,1.0),(116,NB+12,3.0),(NB+12,NB+101,1.0),(NB+101,NB+161,1.5),(NB+161,len(src)-1,1.0)]
def vitesse(x):
    # rampes douces de 6 images entre deux zones
    for k,(a,b,s) in enumerate(Z):
        if a<=x<b:
            if k>0 and x<a+6:
                p=Z[k-1][2]; t=(x-a)/6; t=t*t*(3-2*t); return p+(s-p)*t
            return s
    return Z[-1][2]
# carte temps de sortie -> temps source
ts=[0.0]
while ts[-1]<len(src)-1.001: ts.append(ts[-1]+vitesse(ts[-1]))
ts=ts[:-1]
def echant(x):
    i=int(np.floor(x)); t=x-i; j=min(i+1,len(src)-1)
    if t<1e-3: return src[i].astype(np.float32)
    return src[i].astype(np.float32)*(1-t)+src[j].astype(np.float32)*t
H,W=1920,1080
yy,xx=np.mgrid[:H,:W]; r=np.hypot((xx-W/2)/(W/2),(yy-H*0.55)/(H/2))
vign=(1-0.20*np.clip(r-0.45,0,1)**1.6)[...,None].astype(np.float32)
rng=np.random.default_rng(7)
def etalonne(f):
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4)
    bl=cv2.GaussianBlur(f,(0,0),1.3); f=f+0.6*(f-bl)                 # netteté
    x=np.clip(f/255,0,1)
    x=x+0.10*(x-0.5)*(1-np.abs(2*x-1))*2                               # courbe en S douce
    g=x.mean(2,keepdims=True); x=g+(x-g)*1.06                          # saturation +6 %
    x=x*np.array([0.97,1.0,1.025],np.float32)                          # BGR : un peu plus chaud
    x=x*vign
    n=rng.normal(0,0.016,(H//2,W//2,1)).astype(np.float32)
    n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]   # grain fin, un peu doux
    x=x+n*(0.6+0.4*(1-np.abs(2*g-1)))
    return np.clip(x*255,0,255).astype(np.uint8)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-',
  '-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','video_tmp.mp4'],stdin=subprocess.PIPE)
for x in ts:
    # image source la plus proche : jamais de fondu entre deux images (sinon le lettrage se dédouble)
    p.stdin.write(etalonne(src[min(int(round(x)),len(src)-1)].astype(np.float32)).tobytes())
p.stdin.close(); p.wait()
# son : même carte de temps, par zone (atempo garde la hauteur)
segs=[]
for a,b,s in Z:
    out=sum(1 for x in ts if a<=x<b)/24.0
    if out>0: segs.append((a,b,out))
json.dump({'n':len(ts),'segs':segs,'NB':NB,'OFF':OFF},open('rendu_scene_citron.json','w'))
print(len(ts),len(ts)/24)
