# Montage scène citron : v2 (0 -> image 129) + B (pressage), pause au sommet accélérée x2, 1080x1920.
import cv2, numpy as np, subprocess
def frames(p):
    c=cv2.VideoCapture(p); out=[]
    while True:
        ok,f=c.read()
        if not ok: return out
        out.append(f)
v2=frames('scene_citron_v2.mp4'); B=frames('scene_citron_B.mp4')
seq=v2[:118]+v2[118:129:2]+B[0:12:2]+B[12:192]
print(len(seq), len(seq)/24)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-',
 '-i','scene_citron_montage_v1.mp4','-map','0:v','-map','1:a','-shortest',
 '-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,format=yuv420p','-c:v','libx264','-crf','17','-preset','slow','-c:a','copy','scene_citron_montage.mp4'],stdin=subprocess.PIPE)
for f in seq: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
