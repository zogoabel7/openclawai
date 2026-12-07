import numpy as np, io
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as nd
W,H=1080,1350
pl=np.asarray(Image.open('planche.png').convert('RGB')).astype(float)
r,g,b=pl[...,0],pl[...,1],pl[...,2]
green=(g>150)&(r<140)&(b<140)
lab,n=nd.label(~green)
# alpha: soft, from greenness
gn=np.clip((g-np.maximum(r,b)-40)/60,0,1); A=1-gn
M=np.clip(((r+b)/2-g-110)/60,0,1)
lum=(r+b)/2
# despill: fibers lose magenta/green tint
fib=pl.copy();mx=np.maximum(np.minimum(fib[...,0],fib[...,2]),fib[...,1]);gray=(fib[...,0]+fib[...,1]+fib[...,2])/3
mn=np.min(fib,axis=2)
for i,t in enumerate([1.0,0.985,0.95]): fib[...,i]=(0.35*gray+0.65*np.minimum(mn+8,gray))*t*1.04
fib[...,1]=np.minimum(fib[...,1],np.maximum(fib[...,0],fib[...,2]))

# cheap content without extra crease
c=Image.open('cheap_full.png').convert('RGB').resize((540,675)).resize((W,H))
bb=io.BytesIO();c.save(bb,'JPEG',quality=22);c=Image.open(bb).convert('RGB')
import os
FADE=float(os.environ.get('FADE','0.12'));SAT=float(os.environ.get('SAT','0.85'))
c=ImageEnhance.Color(c).enhance(SAT)
cheap=np.asarray(c).astype(float)*(1-FADE)+np.array([238,226,200])*FADE
cream=np.zeros((H,W,3))+np.array([243,237,226])
black=np.zeros((H,W,3))+np.array([22,20,18])
def piece(label,scale,ang,cx,cy,fill):
    ys,xs=np.where(lab==label);x0,x1,y0,y1=xs.min()-6,xs.max()+7,ys.min()-6,ys.max()+7
    sl=(slice(y0,y1),slice(x0,x1))
    a=A[sl]*(nd.binary_dilation(lab[sl]==label,iterations=5))
    m=M[sl];L=lum[sl];p75=np.percentile(L[m>.9],70);sh=np.clip(L/p75,0.55,1.12)
    chans=[fib[sl][...,i] for i in range(3)]+[a*255,m*255,sh*200]
    out=[]
    for ch in chans:
        im=Image.fromarray(ch.astype('float32'),'F')
        im=im.resize((int(im.width*scale),int(im.height*scale)),Image.BICUBIC).rotate(ang,Image.BICUBIC,expand=True)
        out.append(np.asarray(im))
    h,w=out[0].shape;X=int(cx-w/2);Y=int(cy-h/2)
    lay=np.zeros((H,W,6));
    # paste with clipping
    sx0=max(0,-X);sy0=max(0,-Y);dx0=max(0,X);dy0=max(0,Y);dx1=min(W,X+w);dy1=min(H,Y+h)
    for i in range(6): lay[dy0:dy1,dx0:dx1,i]=out[i][sy0:sy0+(dy1-dy0),sx0:sx0+(dx1-dx0)]
    return lay,fill
import sys,json
P=json.loads(sys.argv[1]);OUT=sys.argv[2]
rgb=np.zeros((H,W,3));alpha=np.zeros((H,W));shadow=np.zeros((H,W))
for args in P:
    lay,fill=piece(*args)
    a=np.clip(lay[...,3]/255,0,1);m=np.clip(lay[...,4]/255,0,1);sh=lay[...,5]/200
    src={'cheap':cheap,'cream':cream,'black':black}[fill]
    col=src*sh[...,None]**1.1*m[...,None]+np.clip(lay[...,:3],0,255)*(1-m[...,None])
    # shadow of this piece onto everything below
    s=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(7)).transform((W,H),Image.AFFINE,(1,0,-7,0,1,-10))).astype(float)/255
    rgb=rgb*(1-0.45*s[...,None]*(alpha[...,None]>0))  # darken earlier pieces
    shadow=np.maximum(shadow,s)*(1-a)+0  # cleared under piece
    rgb=col*a[...,None]+rgb*(1-a[...,None]); alpha=a+alpha*(1-a)
out=np.dstack([np.clip(rgb,0,255),alpha*255]).astype('uint8')
Image.fromarray(out,'RGBA').save(OUT+'.png')
sha=np.dstack([np.zeros((H,W,3)),np.clip(shadow*0.55,0,1)*255]).astype('uint8')
Image.fromarray(sha,'RGBA').save(OUT+'_sh.png')
print('ok')
