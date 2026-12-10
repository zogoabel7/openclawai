# Pub Coca 10 s : assemblage complet (1080x1440, 30 i/s)
# usage : python3 -I build_pub.py sortie.mp4 [t0 t1] [--stills t1,t2,...]
import cv2, numpy as np, sys, subprocess, math
D = 'cles/'
W, H = 864, 1152
OW, OH = 1080, 1440
FPS = 30

def load(n): return cv2.imread(D + n + '.png').astype(np.float32)

KEYS = [(2.4,'k02'),(3.0,'k03'),(3.5,'k04'),(4.0,'k05'),(4.25,'k05b'),(4.33,'k05c'),(4.42,'k05d'),
        (4.5,'k06'),(5.5,'k08'),(6.2,'k09'),(7.0,'k10'),(7.23,'k10b'),(7.47,'k10c'),(7.7,'k11'),(8.1,'k14')]
IMG = {n: load(n) for _, n in KEYS}
for n in ('m3', 'k13', 'k15'): IMG[n] = load(n)

gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a, b):
    g = lambda x: cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    return dis.calc(g(a), g(b), None)
FL = {}
def pair(i):
    if i not in FL:
        a, b = IMG[KEYS[i][1]], IMG[KEYS[i+1][1]]
        FL[i] = (flow(a, b), flow(b, a))
    return FL[i]
def warp(im, fl, s):
    return cv2.remap(im, gx - fl[..., 0]*s, gy - fl[..., 1]*s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ss(u): return u*u*(3 - 2*u)
def eout(u): return 1 - (1 - u)**3
def ein(u): return u*u*u
def track(t, pts):
    if t <= pts[0][0]: return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1: return v0 + (v1 - v0) * ss((t - t0) / (t1 - t0))
    return pts[-1][1]

# ---------- A. rotation de la canette (M3) + citron qui entre ----------
X0, X1, Y0, Y1 = 139, 447, 298, 1032
CXC, R = (X0 + X1) / 2, (X1 - X0) / 2
def spin(img, phi):
    out = img.copy()
    xs = np.arange(X0 + 2, X1 - 1, dtype=np.float32)
    s = np.clip((xs - CXC) / R, -0.999, 0.999)
    th = np.arcsin(s) + math.radians(phi)
    th = np.where(th > math.pi/2, math.pi - th, th); th = np.where(th < -math.pi/2, -math.pi - th, th)
    src = CXC + R * np.sin(th)
    mx = np.tile(src, (Y1 - Y0, 1))
    my = np.tile(np.arange(Y0, Y1, dtype=np.float32)[:, None], (1, len(xs)))
    out[Y0:Y1, X0 + 2:X1 - 1] = cv2.remap(img, mx, my, cv2.INTER_CUBIC)
    return out
# citron : différence K02 / M3 dans le coin haut droit
_d = np.abs(IMG['k02'] - IMG['m3']).max(2)
_m = np.zeros((H, W), np.float32); _m[:int(H*0.32), int(W*0.55):] = (_d[:int(H*0.32), int(W*0.55):] > 38)
_m = cv2.morphologyEx(_m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
_m = cv2.morphologyEx(_m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
LEM_M = cv2.GaussianBlur(_m, (0, 0), 3)[..., None]
LEM = IMG['k02'] * LEM_M
def seq_spin(t):
    phi = track(t, [(0, -32), (1.0, 20), (1.65, -6), (2.15, 1.5), (2.4, 0)])
    base = spin(IMG['m3'], phi)
    u = seg(t, 1.85, 2.4)
    if u > 0:
        e = eout(u)
        dx, dy, rot = 320*(1 - e), -360*(1 - e), 25*(1 - e)
        M = cv2.getRotationMatrix2D((W*0.84, H*0.06), rot, 1.0); M[0, 2] += dx; M[1, 2] += dy
        lm = cv2.warpAffine(LEM_M, M, (W, H))[..., None]
        li = cv2.warpAffine(LEM, M, (W, H))
        base = base * (1 - lm) + li
    return base

# ---------- B. interpolation entre les clés ----------
def seq_keys(t):
    i = max(j for j in range(len(KEYS) - 1) if KEYS[j][0] <= t + 1e-9) if t < KEYS[-1][0] else len(KEYS) - 2
    ta, tb = KEYS[i][0], KEYS[i+1][0]
    u = clamp((t - ta) / (tb - ta))
    a, b = IMG[KEYS[i][1]], IMG[KEYS[i+1][1]]
    if u < 1e-4: return a.copy()
    if u > 1 - 1e-4: return b.copy()
    fab, fba = pair(i)
    return warp(a, fab, u) * (1 - u) + warp(b, fba, 1 - u) * u

# ---------- C/D. plongée macro et recul ----------
def zoom_at(img, cx, cy, s, tx=W/2, ty=H/2, blur=0.):
    def one(ss_):
        M = np.float32([[ss_, 0, tx - ss_*cx], [0, ss_, ty - ss_*cy]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if blur < 0.005: return one(s)
    acc = np.zeros_like(img)
    n = 7
    for k in range(n): acc += one(s * (1 - blur * k / (n - 1)))
    return acc / n
# alignement mesuré (template matching) : K13 = fp + S (x - fp)
S14, FP14 = 4.2, (166.6, 669.4)
S15, FP15 = 4.05, (227.9, 703.9)
def zfp(img, fp, s, blur=0.):
    def one(k):
        M = np.float32([[k, 0, fp[0]*(1-k)], [0, k, fp[1]*(1-k)]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if blur < 0.005: return one(s)
    acc = np.zeros_like(img); n = 7
    for k in range(n): acc += one(s * (1 - blur * k / (n - 1)))
    return acc / n
def s14(t):
    if t < 8.55:
        u = seg(t, 8.1, 8.55); return math.exp(math.log(S14) * (u**2.2))
    return S14 * (1 + 0.06 * seg(t, 8.55, 9.0))
def seq_end(t):
    if t < 9.0:
        s = s14(t)
        speed = (s14(t + 1/30) - s) / s
        out = zfp(IMG['k13'], FP14, s / S14, blur=min(0.04, speed * 0.45))
        if t < 8.56:
            a = zfp(IMG['k14'], FP14, s, blur=min(0.05, speed * 0.45))
            c = ss(seg(t, 8.44, 8.56))
            out = a * (1 - c) + out * c
        return out
    if t < 9.75:
        u = seg(t, 9.0, 9.7); e = eout(u)
        s = math.exp(math.log(S15 * 1.06) * (1 - e))
        sp = abs(math.exp(math.log(S15 * 1.06) * (1 - eout(seg(t + 1/30, 9.0, 9.7)))) - s) / s
        a = zfp(IMG['k15'], FP15, s, blur=min(0.05, sp * 0.45))
        c = 1 - ss(seg(t, 9.0, 9.12))
        if c > 0:
            m = zfp(IMG['k13'], FP15, s / S15, blur=min(0.04, sp * 0.45))
            a = a * (1 - c) + m * c
        return a
    return IMG['k15'].copy()

# ---------- caméra flottante + finition ----------
rng = np.random.default_rng(7)
vy, vx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = (1 - 0.22 * (((vx - OW/2) / (OW/2))**2 + ((vy - OH/2) / (OH/2))**2)).clip(0.6, 1)[..., None]
def camera(img, t):
    s = 1.045 + 0.012 * math.sin(2*math.pi*t/6.5) + 0.01 * t / 10
    tx = 5 * math.sin(2*math.pi*t/5.1 + 1.0) + 2.5 * math.sin(2*math.pi*t/1.9)
    ty = 4 * math.sin(2*math.pi*t/6.3 + 0.4) + 2 * math.sin(2*math.pi*t/2.3 + 2)
    rot = 0.35 * math.sin(2*math.pi*t/7.7)
    M = cv2.getRotationMatrix2D((W/2, H/2), rot, s); M[0, 2] += tx; M[1, 2] += ty
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def finish(img):
    up = cv2.resize(np.clip(img, 0, 255), (OW, OH), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(up, (0, 0), 1.4)
    up = up + 0.45 * (up - bl)                     # netteté
    up = up * VIG
    g = rng.normal(0, 5.5, (OH, OW, 1)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.7)[..., None] if g.ndim == 3 else g
    up = up + g
    return np.clip(up, 0, 255).astype(np.uint8)

def frame(t):
    if t < 2.4: im = seq_spin(t)
    elif t < 8.1: im = seq_keys(t)
    else: im = seq_end(t)
    return finish(camera(im, t))

if __name__ == '__main__':
    out = sys.argv[1]
    args = sys.argv[2:]
    if args and args[0] == '--stills':
        for t in map(float, args[1].split(',')):
            cv2.imwrite(out + '_%05d.png' % round(t*100), frame(t))
        sys.exit()
    t0, t1 = (float(args[0]), float(args[1])) if args else (0.0, 10.0)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17',
                          '-preset', 'slow', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(round((t1 - t0) * FPS))
    for f in range(n):
        p.stdin.write(frame(t0 + f / FPS).tobytes())
    p.stdin.close(); p.wait()
