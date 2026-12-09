#!/usr/bin/env python3
"""Test d'animation 3 s : affiche Coca-Cola animée par calques (déformation, ressort, particules). 1080x1440, 30 i/s, flou de mouvement par sous-images."""
import numpy as np, cv2, subprocess, sys, math
from PIL import Image
D = '/home/user/openclawai/atelier/projets/neuf-motion-logiciel/'
K = 1080/736.0; W, H = 1080, 1440; FPS = 30; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
OUT = sys.argv[2] if len(sys.argv) > 2 else D+'test_3s.mp4'
SUB = 5
def load(n): return np.array(Image.open(D+'calques/'+n)).astype(np.float32)
def premult(a):
    a = a.copy(); a[..., :3] *= a[..., 3:4]/255.0; return a
plate = cv2.resize(np.array(Image.open(D+'cles/chatgpt_plate_propre.png').convert('RGB')).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
can0 = premult(load('can.png')); lem0 = premult(load('lemon.png'))
can = cv2.resize(can0, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); lem = cv2.resize(lem0, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
can[..., :3] = np.minimum(can[..., :3], can[..., 3:4]); lem[..., :3] = np.minimum(lem[..., :3], lem[..., 3:4])
CAN_O = (80*K, 340*K); LEM_O = (500*K, 20*K)
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x*x*(3-2*x)
def spring(u, w=10., z=.75):
    """réponse d'un ressort amorti de 0 à 1 (dépassement ~3 %)"""
    if u <= 0: return 0.
    wd = w*math.sqrt(1-z*z)
    return 1 - math.exp(-z*w*u)*(math.cos(wd*u) + z*w/wd*math.sin(wd*u))
def out_cubic(x): x = clamp(x); return 1-(1-x)**3

def affine(origin, pivot, tx, ty, rot, sc, cam_s, cam_c=(W/2, H/2)):
    """layer px -> canvas px : placement, rotation/échelle autour du pivot, translation, puis caméra"""
    a = math.radians(rot); c, s_ = math.cos(a)*sc, math.sin(a)*sc
    T1 = np.array([[1,0,origin[0]],[0,1,origin[1]],[0,0,1]], np.float64)
    T2 = np.array([[1,0,pivot[0]+tx],[0,1,pivot[1]+ty],[0,0,1]]) @ np.array([[c,-s_,0],[s_,c,0],[0,0,1]]) @ np.array([[1,0,-pivot[0]],[0,1,-pivot[1]],[0,0,1]])
    Cm = np.array([[cam_s,0,cam_c[0]*(1-cam_s)],[0,cam_s,cam_c[1]*(1-cam_s)],[0,0,1]])
    return (Cm @ T2 @ T1)[:2]

def over(canvas, layer_rgba_premult, M):
    w = cv2.warpAffine(layer_rgba_premult, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0,0))
    a = w[..., 3:4]/255.0
    return canvas*(1-a) + w[..., :3]

# --- sprite de goutte (verre : bord sombre bas-droite, reflet net haut-gauche, lueur réfractée en bas)
def make_drop(r, ss=4):
    n = int((2*r+6)*ss); c = n/2; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); R = r*ss
    dx, dy = (xx-c)/R, (yy-c)/R; d = np.sqrt(dx*dx+dy*dy)
    mask = np.clip((1-d)*R/1.5, 0, 1)
    rgb = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32)
    body = mask*.22; rgb += np.array([255, 232, 130])*body[..., None]; al += body
    lower = np.clip(((dx*.55+dy*.85)-.15)/.85, 0, 1)*mask*np.clip((d-.45)/.55, 0, 1)
    rgb += np.array([70, 28, 0])*(lower*.55)[..., None]; al += lower*.55
    upper = np.clip((-(dx*.6+dy*.8)-.25)/.75, 0, 1)*mask*np.clip((d-.5)/.5, 0, 1)
    rgb += np.array([255, 246, 210])*(upper*.5)[..., None]; al += upper*.5
    cau = np.exp(-(((dx-.12)/.38)**2+((dy-.5)/.16)**2))*mask*.6
    rgb += np.array([255, 238, 150])*cau[..., None]; al += cau
    sp = np.exp(-(((dx+.38)/.22)**2+((dy+.42)/.15)**2))*mask
    rgb += 255*sp[..., None]; al += sp
    al = np.clip(al, 0, 1); rgb = np.clip(rgb, 0, 255*al[..., None]) if False else np.minimum(rgb, 255*al[..., None])
    sp4 = np.dstack([rgb, al*255]); small = cv2.resize(sp4, None, fx=1/ss, fy=1/ss, interpolation=cv2.INTER_AREA)
    return small.astype(np.float32)
_cache = {}
def sprite(r):
    k = round(r*2)/2
    if k not in _cache: _cache[k] = make_drop(k*K)
    return _cache[k]
def put(canvas, sp, cx, cy, sx=1., sy=1., rot=0., alpha=1.):
    h, w = sp.shape[:2]; rw, rh = int(w*max(sx, sy)*1.5)+4, int(h*max(sx, sy)*1.5)+4
    x0, y0 = int(cx-rw/2), int(cy-rh/2)
    if x0 < 0 or y0 < 0 or x0+rw > W or y0+rh > H: return canvas
    a = math.radians(rot); c, s_ = math.cos(a), math.sin(a)
    A = np.array([[c*sx, -s_*sy], [s_*sx, c*sy]])
    off = np.array([cx-x0, cy-y0]) - A @ np.array([w/2, h/2])
    M = np.hstack([A, off[:, None]])
    wp = cv2.warpAffine(sp, M, (rw, rh), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
    al = wp[..., 3:4]/255.0*alpha
    canvas[y0:y0+rh, x0:x0+rw] = canvas[y0:y0+rh, x0:x0+rw]*(1-al) + wp[..., :3]*(alpha)
    return canvas

rng = np.random.default_rng(11)
DR = [(455,144),(460,236),(414,237),(687,242),(585,278),(472,305),(480,365),(426,402),(67,331),(75,373),(88,428),(98,568),(70,160),(510,205),(542,262),(612,330),(398,330),(640,420),(520,120),(300,130)]
AIR = [dict(x=x, y=y, r=float(rng.uniform(3.2, 7.5)), ph=float(rng.uniform(0, 6.28)), ph2=float(rng.uniform(0, 6.28)), ti=float(0.15+rng.uniform(0, 1.3)),
            ax=float(rng.uniform(2, 7)), ay=float(rng.uniform(3, 9)), w=float(rng.uniform(.8, 1.6))) for x, y in DR]
# gouttes de condensation qui glissent sur la canette (coordonnées affiche, locales)
SL = [dict(x=165, y=430, r=5.5, v=70, t0=1.5), dict(x=225, y=470, r=6.5, v=95, t0=1.2), dict(x=190, y=560, r=5, v=55, t0=1.7),
      dict(x=255, y=620, r=6, v=80, t0=1.4), dict(x=150, y=680, r=5, v=60, t0=1.9), dict(x=205, y=380, r=5, v=65, t0=1.6)]

def render_t(t):
    # caméra : poussée lente, parallaxe par calque
    e = smooth(t/DUR)
    cs = lambda f: 1 + 0.045*f*e
    # fondu d'ouverture
    fade = smooth(t/0.7)
    # --- plate (femme) : respiration, balancement de tête
    B = 3.8*math.sin(2*math.pi*t/3.3)*K
    th = math.radians(0.9*math.sin(2*math.pi*t/5.1+.6))
    wsh = np.exp(-(((gx-230*K)/(170*K))**2 + ((gy-480*K)/(200*K))**2))
    whd = np.exp(-(((gx-230*K)/(150*K))**2 + ((gy-170*K)/(230*K))**2))
    px, py = 240*K, 330*K
    dx = -th*(gy-py)*whd; dy = B*wsh + th*(gx-px)*whd + 2.2*K*math.sin(2*math.pi*t/3.3+.4)*whd
    base = cv2.remap(plate, (gx-dx).astype(np.float32), (gy-dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t < 1.0:
        sg = 9*(1-smooth(t/1.0)); base = cv2.GaussianBlur(base, (0, 0), max(sg, .01)) if sg > .3 else base
    Mp = affine((0, 0), (0, 0), 0, 0, 0, 1, cs(.6)); canvas = cv2.warpAffine(base, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # --- gouttes en suspension (derrière la canette)
    for d in AIR:
        al = smooth((t-d['ti'])/.5)
        if al <= 0: continue
        x = (d['x'] + d['ax']*math.sin(d['w']*t+d['ph']))*K; y = (d['y'] + d['ay']*math.sin(.7*d['w']*t+d['ph2']) + 3*t)*K
        cx_, cy_ = W/2 + (x-W/2)*cs(1.9), H/2 + (y-H/2)*cs(1.9)
        canvas = put(canvas, sprite(d['r']*(1+.02*e)), cx_, cy_, alpha=al)
    # --- canette + main : entrée du bas, ressort, vie
    t0 = 0.85; u = t - t0
    sp_ = spring(u, 10., .75); rise = 1 - sp_ if u > 0 else 1.
    idle = smooth(u/.8)
    ty = (rise*640*K/1.0 + idle*3.2*K*math.sin(2*math.pi*(t-t0)/2.3)) if u > -.01 else 700*K
    rot = (rise*-7 + idle*0.55*math.sin(2*math.pi*(t-t0)/3.1+.8))
    if t > t0-.2:
        cl = can.copy()
        # reflet qui glisse sur la canette
        gl = smooth((t-1.75)/.9) if t < 2.65 else 1.
        if 1.75 < t < 2.65:
            xx = np.arange(cl.shape[1], dtype=np.float32)[None, :]; yy = np.arange(cl.shape[0], dtype=np.float32)[:, None]
            pos = -150 + gl*(cl.shape[1]+300)
            band = np.exp(-(((xx - pos + yy*.35)/70.)**2))*.45*np.sin(math.pi*gl)
            cl[..., :3] += (band[..., None]*255*(cl[..., 3:4]/255.0)); cl[..., :3] = np.minimum(cl[..., :3], cl[..., 3:4])
        # gouttes de condensation qui glissent
        for s_ in SL:
            uu = t - s_['t0']
            if uu <= 0: continue
            sy_ = s_['y'] + s_['v']*uu*(1+.35*math.sin(3*uu)) ; lx = (s_['x']-80)*K; ly = (sy_-340)*K
            if ly > cl.shape[0]-30: continue
            trail = max(0., min(1., uu))*s_['v']*uu*K*.5
            a_ = cl[..., 3]
            for k in range(int(trail), 0, -3):  # sillage mouillé
                yk = int(ly-k)
                if 0 <= yk < cl.shape[0] and 0 <= int(lx) < cl.shape[1]:
                    cl[yk, max(0, int(lx)-1):int(lx)+2, :3] = np.minimum(cl[yk, max(0, int(lx)-1):int(lx)+2, :3]*0.96+8, cl[yk, max(0, int(lx)-1):int(lx)+2, 3:4]) if cl[yk, int(lx), 3] > 250 else cl[yk, max(0, int(lx)-1):int(lx)+2, :3]
            sp = sprite(s_['r']); h, w = sp.shape[:2]
            x0, y0 = int(lx-w/2), int(ly-h/2)
            if x0 >= 0 and y0 >= 0 and x0+w < cl.shape[1] and y0+h < cl.shape[0]:
                a = (sp[..., 3:4]/255.0)*(cl[y0:y0+h, x0:x0+w, 3:4]/255.0)
                cl[y0:y0+h, x0:x0+w, :3] = cl[y0:y0+h, x0:x0+w, :3]*(1-a) + sp[..., :3]*(cl[y0:y0+h, x0:x0+w, 3:4]/255.0)
        M = affine(CAN_O, (330*K-CAN_O[0]+CAN_O[0], 800*K), 0, ty, rot, 1, cs(1.2))
        # pivot en coordonnées canvas : (330,800) affiche
        M = affine(CAN_O, (330*K, 800*K), 0, ty, rot, 1, cs(1.2))
        canvas = over(canvas, cl, M)
    # --- citron : chute + rotation, filet de jus
    tl = 1.95; v = t - tl
    if v > -.05:
        p = out_cubic(v/.85); fl = smooth(v/.4)
        lx = (190*(1-p) + 4*math.sin(1.1*max(v, 0)+.5)*fl)*K; ly = (-330*(1-p)*1.0 + 3*math.sin(1.4*max(v, 0))*fl)*K
        lr = 38*(1-out_cubic(v/1.1)) + 1.8*math.sin(1.3*max(v, 0)+1)*fl
        M = affine(LEM_O, (610*K, 128*K), lx, ly, lr, 1, cs(1.6))
        canvas = over(canvas, lem, M)
        # filet et gouttes de jus
        bx, by = (558*K + lx), (212*K + ly)
        ccx = lambda x_: W/2 + (x_-W/2)*cs(1.6); ccy = lambda y_: H/2 + (y_-H/2)*cs(1.6)
        for k in range(5):
            tk = v - .25 - k*.37
            if tk <= 0 or tk > 1.2: continue
            fy = by + (.5*900*tk*tk + 40*tk)*K; st = 1 + min(.9, 900*tk*K/900.)
            if fy < H-20: canvas = put(canvas, sprite(3.6 - .3*k % 1.2), ccx(bx+ (k%2)*4*K), ccy(fy), sx=.8, sy=st, alpha=min(1, tk*4))
        if v > .55:
            Lh = min(70., 120*(v-.55))*K
            ys = np.linspace(by, by+Lh, 24)
            for yv in ys[::2]: canvas = put(canvas, sprite(2.1), ccx(bx), ccy(yv), sx=.9, sy=1.5, alpha=.7*smooth((v-.55)/.3))
    # --- lumière, vignette, fondu
    glow = np.exp(-(((gx-(300+80*math.sin(t*.8))*K)/(420*K))**2+((gy-(330)*K)/(380*K))**2))*(.06+.03*math.sin(t*1.7))
    canvas = canvas + glow[..., None]*np.array([255, 210, 90])
    vig = 1 - .28*(((gx-W/2)/(W*.75))**2 + ((gy-H/2)/(H*.75))**2)
    canvas = canvas*vig[..., None]*(0.04 + .96*fade)
    return canvas

def main():
    n = int(DUR*FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    rg = np.random.default_rng(5)
    for i in range(n):
        acc = np.zeros((H, W, 3), np.float32)
        for k in range(SUB):
            acc += render_t(i/FPS + (k/SUB - .5)*(.5/FPS))
        acc /= SUB
        acc += rg.normal(0, 3.2, (H, W, 1)).astype(np.float32)*(1 + 0*acc)
        ff.stdin.write(np.clip(acc, 0, 255).astype(np.uint8).tobytes())
        if i in (8, 30, 48, 60, 75, 89) and len(sys.argv) > 3:
            Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8)).save(f'/tmp/fr_{i}.png')
        if i % 15 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait()
if __name__ == '__main__': main()
