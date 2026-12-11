# Traduit l'étiquette de la canette sur une image 720x1280 (canette droite, de face, comme à la fin de B) :
# efface les mots espagnols (inpaint), écrit les mots français en Montserrat (même hauteur de capitale,
# même largeur, même encre), puis remet les reflets des gouttes par-dessus.
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ENCRE=np.array([10,30,58],np.float32)   # BGR, mesurée sur l'original
# (boîte à effacer), mot, graisse, hauteur de capitale (px), centre x, ligne de base y, largeur visée
MOTS=[((316,726,381,746),'Citron',500,10.0,348,742,63),
      ((272,876,430,901),'ZÉRO SUCRE',600,12.0,351,897,136),
      ((338,959,407,977),'SAVEURS',600,10.0,372.5,973,63)]
K=8
def mot_alpha(mot,w,cap,larg):
    font=ImageFont.truetype(f'polices/montserrat-{w}.ttf',int(round(cap/0.70*K)))
    nat=sum(font.getlength(c) for c in mot); track=(larg*K-nat)/max(len(mot)-1,1)
    asc=font.getmetrics()[0]
    im=Image.new('L',(int(larg*K+40*K),int(cap*K*3)),0); d=ImageDraw.Draw(im)
    x=20*K; base=int(cap*K*2)
    for c in mot:
        d.text((x,base-asc),c,font=font,fill=255); x+=font.getlength(c)+track
    a=np.array(im).astype(np.float32)/255
    a=cv2.resize(a,(im.width//K,im.height//K),interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(a,(0,0),0.4), 20, cap*2   # alpha, décalage x du début, ligne de base dans l'alpha
def ecrit(f,M=None):
    """M : matrice affine 2x3 (coordonnées de référence -> image) si la canette a bougé."""
    out=f.copy()
    if M is None: M=np.float32([[1,0,0],[0,1,0]])
    for (x0,y0,x1,y1),mot,w,cap,cx,by,larg in MOTS:
        # effacement : pixels sombres dans la boîte (transformée)
        box=np.zeros(f.shape[:2],np.uint8)
        pts=cv2.transform(np.float32([[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]]),M).astype(np.int32)
        cv2.fillPoly(box,pts,1)
        lum=f.astype(np.float32).mean(2); bg=cv2.medianBlur(f,21).astype(np.float32).mean(2)
        m=((lum<bg-28)&(box>0)).astype(np.uint8)*255
        m=cv2.dilate(m,np.ones((3,3),np.uint8))
        out=cv2.inpaint(out,m,4,cv2.INPAINT_TELEA)
        # nouveau mot
        a,ox,ob=mot_alpha(mot,w,cap,larg)
        T=np.float32([[1,0,cx-larg/2-ox],[0,1,by-ob]])
        A=np.vstack([M,[0,0,1]])@np.vstack([T,[0,0,1]])
        aw=cv2.warpAffine(a,A[:2],(f.shape[1],f.shape[0]),flags=cv2.INTER_LINEAR)[...,None]
        base=f.astype(np.float32)
        hl=np.clip(base-cv2.GaussianBlur(base,(0,0),2.0),0,None)
        o=out.astype(np.float32)
        o=o*(1-aw)+ENCRE*aw+hl*aw*0.9
        out=np.clip(o,0,255).astype(np.uint8)
    return out
if __name__=='__main__':
    import sys
    f=cv2.imread(sys.argv[1]); g=ecrit(f)
    a=cv2.resize(f[700:1000,250:450],(600,900),interpolation=cv2.INTER_CUBIC)
    b=cv2.resize(g[700:1000,250:450],(600,900),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(sys.argv[2],np.hstack([a,b]))
