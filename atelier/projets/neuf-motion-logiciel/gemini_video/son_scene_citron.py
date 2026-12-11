# Son de la scène citron, recalé sur la carte de vitesse du rendu.
import json, subprocess
d=json.load(open('rendu_scene_citron.json')); NB,OFF=d['NB'],d['OFF']
parts=[]
for a,b,out in d['segs']:
    pieces=[]
    if a<NB: pieces.append((0,(a+OFF)/24,(min(b,NB)+OFF)/24))
    if b>NB: pieces.append((1,(max(a,NB)-NB)/24,(b-NB)/24))
    tot=sum(e-s for _,s,e in pieces)
    for k,s,e in pieces: parts.append((k,s,e,out*(e-s)/tot))
f=[];lab=[]
for i,(k,s,e,o) in enumerate(parts):
    f.append(f'[{k}:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,atempo={(e-s)/o:.4f}[s{i}]'); lab.append(f'[s{i}]')
f.append(''.join(lab)+f'concat=n={len(lab)}:v=0:a=1,afade=t=out:st={d["n"]/24-0.6:.3f}:d=0.6[a]')
subprocess.run(['ffmpeg','-v','error','-y','-i','scene_citron_v2.mp4','-i','scene_citron_B.mp4','-i','video_tmp.mp4',
 '-filter_complex',';'.join(f),'-map','2:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','scene_citron_rendu_v2.mp4'],check=True)
