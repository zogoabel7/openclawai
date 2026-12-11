# Traduction de l'étiquette dans la vidéo (repère de référence = image 205 de B, canette droite).
# - rotation (v2 0-53) : mots qui glissent sur le cylindre, décalage mesuré par corrélation de phase ;
# - bascule (v2 96-128) : suivi ECC image par image ;
# - B : la canette vacille sous le jus (±0,4°) : suivi par points (LK + RANSAC, suivi_B.json) ; l'eau masque le texte (occlusion).
import cv2, numpy as np, json
from traduit_etiquette import MOTS, mot_alpha, ENCRE
C0,R=355.0,97.0; PERIODE=402.2
g=lambda x: cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)
def comp(A,B): return (np.vstack([B,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2]
def inv(A): return cv2.invertAffineTransform(A)
class Etiquette:
    def __init__(self,v2,B):
        self.v2,self.B=v2,B; self.ref=B[205]
        # poses : référence -> image
        ch=json.load(open('suivi_bascule.json')); ch={int(k):np.float32(v) for k,v in ch.items()}
        crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-5)
        m=np.zeros(self.ref.shape[:2],np.uint8); m[780:1120,262:448]=255
        _,R128=cv2.findTransformECC(g(self.ref),g(v2[128]),np.eye(2,3,dtype=np.float32),cv2.MOTION_EUCLIDEAN,crit,m,5)
        base=comp(R128,inv(ch[128]))          # référence -> v2_95
        self.pose={i:(comp(base,ch[i]) if i in ch else base) for i in range(129)}
        # décalage de rotation (arc, px)
        us=np.linspace(-0.75*R*np.pi/2,0.75*R*np.pi/2,240); xs=(C0+R*np.sin(us/R)).astype(np.float32)
        def unwrap(f):
            G=g(f)[740:1000]; mx=np.tile(xs,(260,1)); my=np.tile(np.arange(260,dtype=np.float32)[:,None],(1,240))
            return cv2.remap(G,mx,my,cv2.INTER_LINEAR)
        U=[0.0]; prev=unwrap(v2[0]); win=cv2.createHanningWindow((240,260),cv2.CV_32F)
        for i in range(1,54):
            cur=unwrap(v2[i]); (dx,_),_=cv2.phaseCorrelate(prev,cur,win); U.append(U[-1]+dx*(us[1]-us[0])); prev=cur
        U=np.array(U); U*=PERIODE/abs(U[-1])   # recale le total exactement sur une période (négatif : vers la gauche)
        self.U=U
        self.poseB={int(k):np.float32(v) for k,v in json.load(open('suivi_B.json')).items()}
        self.alph=[mot_alpha(mot,w,cap,larg) for _,mot,w,cap,cx,by,larg in MOTS]
    def _efface(self,f,out,mask_ref,P):
        mk=cv2.warpAffine(mask_ref,P,(f.shape[1],f.shape[0]),flags=cv2.INTER_NEAREST)
        lum=g(f); bg=cv2.medianBlur(f,21).astype(np.float32).mean(2)
        rouge=(f[...,2].astype(int)-f[...,1].astype(int))>70
        m=((lum<bg-22)&(mk>0)&~rouge).astype(np.uint8)*255
        m=cv2.dilate(m,np.ones((3,3),np.uint8))
        return cv2.inpaint(out,m,4,cv2.INPAINT_TELEA)
    def traite(self,src,i):
        """src='v2' ou 'B', i = index de l'image dans sa vidéo."""
        f=(self.v2 if src=='v2' else self.B)[i]; H,W=f.shape[:2]
        if src=='B': P=self.poseB[i]; U=0.0
        else: P=self.pose[i]; U=self.U[i] if i<54 else 0.0
        X=np.arange(W,dtype=np.float32)
        inside=np.abs(X-C0)<R*0.985
        u=np.where(inside,R*np.arcsin(np.clip((X-C0)/R,-1,1)),1e9)
        alpha_ref=np.zeros((H,W),np.float32); mask_ref=np.zeros((H,W),np.uint8)
        for k,((x0,y0,x1,y1),mot,w,cap,cx,by,larg) in enumerate(MOTS):
            a,ox,ob=self.alph[k]; u0=R*np.arcsin((cx-C0)/R)
            for sh in ((0.0,PERIODE) if src=='v2' and i<54 else (0.0,)):
                c=u0+U+sh
                # effacement : colonnes dont l'arc tombe dans la boîte du mot espagnol
                ux0=R*np.arcsin(np.clip((x0-C0)/R,-1,1))+U+sh; ux1=R*np.arcsin(np.clip((x1-C0)/R,-1,1))+U+sh
                cols=(u>=ux0-14)&(u<=ux1+14); mask_ref[y0-3:y1+3,cols]=1
                # mot français : échantillonne la texture à l'arc (u - c), centre de la texture = ox+larg/2
                tx=(u-c)+ox+larg/2
                ok=inside&(tx>=0)&(tx<a.shape[1]-1)
                if not ok.any(): continue
                ty=np.arange(a.shape[0],dtype=np.float32)+(by-ob)
                rows=(ty>=0)&(ty<H)
                mx=np.tile(np.where(ok,tx,-10).astype(np.float32),(a.shape[0],1))
                my=np.tile(np.arange(a.shape[0],dtype=np.float32)[:,None],(1,W))
                strip=cv2.remap(a,mx,my,cv2.INTER_LINEAR,borderValue=0)
                yy=ty[rows].astype(int); alpha_ref[yy]=np.maximum(alpha_ref[yy],strip[rows])
        out=self._efface(f,f.copy(),mask_ref,P)
        aw=cv2.warpAffine(alpha_ref,P,(W,H))
        if src=='B':   # l'eau passe devant les mots
            refw=cv2.warpAffine(self.ref,P,(W,H),borderMode=cv2.BORDER_REPLICATE)
            d=np.abs(f.astype(np.float32)-refw.astype(np.float32)).max(2)
            d=cv2.GaussianBlur(d,(0,0),2.5); occ=np.clip((d-38)/30,0,1)
            aw=aw*(1-occ)
        aw=aw[...,None]
        base=f.astype(np.float32); hl=np.clip(base-cv2.GaussianBlur(base,(0,0),2.0),0,None)
        o=out.astype(np.float32)*(1-aw)+ENCRE*aw+hl*aw*0.9
        return np.clip(o,0,255).astype(np.uint8)
