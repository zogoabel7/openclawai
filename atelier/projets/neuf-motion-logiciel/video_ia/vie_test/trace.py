import sys,cv2,numpy as np
names=['veste_g','veste_d','revers_d','cou','machoire','boucle']
fichiers=[('acte1v2_s23.mp4',(150,150,150)),('acte1v2_s23_vie.mp4',(40,40,220))]
tiles=[]
for i,n in enumerate(names):
  im=np.full((260,520,3),255,np.uint8); ymax=0.6
  for y in np.arange(0,ymax+1e-6,0.1):
    yy=int(240-y/ymax*220); cv2.line(im,(30,yy),(510,yy),(225,225,225),1); cv2.putText(im,'%.1f'%y,(2,yy+4),0,0.35,(0,0,0),1)
  for t in range(0,97,12): xx=int(30+t*5); cv2.line(im,(xx,20),(xx,240),(235,235,235),1); cv2.putText(im,str(t),(xx-5,255),0,0.35,(0,0,0),1)
  for f,col in fichiers:
    for pas,th in ((1,1),(4,2)):
      v=np.load(f+'.fb%d.npy'%pas)[i]
      pts=np.array([[int(30+(t+pas/2)*5),int(240-min(x,ymax)/ymax*220)] for t,x in enumerate(v)],np.int32)
      cv2.polylines(im,[pts],False,col if pas==4 else tuple(int(c*0.5+127) for c in col),th)
  cv2.putText(im,n+'  gris=avant rouge=apres (epais: pas 4)',(35,15),0,0.4,(0,0,0),1)
  tiles.append(im)
cv2.imwrite('courbes_flux.png',np.vstack([np.hstack(tiles[0:2]),np.hstack(tiles[2:4]),np.hstack(tiles[4:6])]))
