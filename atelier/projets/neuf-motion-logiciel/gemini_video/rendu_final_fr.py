# Rendu final 8 s, version française : étiquette traduite, texte de l'affiche traduit qui apparaît ligne à ligne.
import cv2, numpy as np, subprocess, json
from nettoie_giclee import nettoie
from etiquette_video import Etiquette
def frames(p,n):
    c=cv2.VideoCapture(p); o=[]
    for _ in range(n):
        ok,f=c.read(); o.append(f)
    return o
v2=frames('scene_citron_v2.mp4',129); B=frames('scene_citron_B.mp4',217)
for i in range(92,126): v2[i]=nettoie(v2[i])[0]
ET=Etiquette(v2,B)
OFF=2; NB=129-OFF
src=[('v2',i) for i in range(OFF,129)]+[('B',i) for i in range(217)]
Z=[(0,50,1.9),(50,92,2.3),(92,116,1.15),(116,NB+12,4.0),(NB+12,NB+101,1.45),(NB+101,NB+161,2.4),(NB+161,len(src)-1,1.6)]
def vitesse(x):
    for k,(a,b,s) in enumerate(Z):
        if a<=x<b:
            if k>0 and x<a+5:
                p=Z[k-1][2]; t=(x-a)/5; t=t*t*(3-2*t); return p+(s-p)*t
            return s
    return Z[-1][2]
ts=[0.0]
while ts[-1]<len(src)-1.001: ts.append(ts[-1]+vitesse(ts[-1]))
ts=ts[:192]
H,W=1920,1080
yy,xx=np.mgrid[:H,:W]; r=np.hypot((xx-W/2)/(W/2),(yy-H*0.55)/(H/2))
vign=(1-0.20*np.clip(r-0.45,0,1)**1.6)[...,None].astype(np.float32)
rng=np.random.default_rng(7)
def etalonne(f):
    f=cv2.resize(f.astype(np.float32),(W,H),interpolation=cv2.INTER_LANCZOS4)
    bl=cv2.GaussianBlur(f,(0,0),1.3); f=f+0.6*(f-bl)
    x=np.clip(f/255,0,1); x=x+0.10*(x-0.5)*(1-np.abs(2*x-1))*2
    g=x.mean(2,keepdims=True); x=g+(x-g)*1.06
    return x*np.array([0.97,1.0,1.025],np.float32)
def finition(x):
    g=x.mean(2,keepdims=True); x=x*vign
    n=rng.normal(0,0.016,(H//2,W//2,1)).astype(np.float32)
    n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    return np.clip((x+n*(0.6+0.4*(1-np.abs(2*g-1))))*255,0,255).astype(np.uint8)
# calques de texte
box=json.load(open('texte/boites.json'))
cal={k:cv2.imread(f'texte/{k}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255 for k in box}
T0=124; DEP={'l1':0,'l2':3,'l3':6,'l4':9,'l5':14,'l6':16,'l7':20,'l8':24,'l9':27}; DUR=9
def texte(x,n):
    for k,d in DEP.items():
        t=(n-T0-d)/DUR
        if t<=0: continue
        t=min(t,1); e=1-(1-t)**3
        L=cal[k]; x0,y0,x1,y1=[int(round(v)) for v in box[k]]; y0-=6; y1+=12
        h=y1-y0; dy=int(round((1-e)*h*0.55))
        a=np.zeros((H,W,1),np.float32); rgb=np.zeros((H,W,3),np.float32)
        if dy<h:
            a[y0+dy:y1]=L[y0:y1-dy,:,3:]*e; rgb[y0+dy:y1]=L[y0:y1-dy,:,:3]
        x=x*(1-a)+rgb*a
    return x
cache={}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-',
  '-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','video_tmp.mp4'],stdin=subprocess.PIPE)
for n,x in enumerate(ts):
    j=min(int(round(x)),len(src)-1); s,i=src[j]
    if (s,i) not in cache: cache={(s,i):ET.traite(s,i)}
    p.stdin.write(finition(texte(etalonne(cache[(s,i)]),n)).tobytes())
p.stdin.close(); p.wait()
segs=[]
for a,b,s in Z:
    out=sum(1 for x in ts if a<=x<b)/24.0
    if out>0: segs.append((a,b,out))
json.dump({'n':len(ts),'segs':segs,'NB':NB,'OFF':OFF},open('rendu_scene_citron.json','w'))
print(len(ts),len(ts)/24,'fin src',ts[-1],len(src))
