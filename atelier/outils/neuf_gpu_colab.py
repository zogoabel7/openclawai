# NEUF — atelier GPU sur Google Colab (T4), à la demande.
# Une seule cellule. Exécution > Modifier le type d'exécution > GPU T4, puis ▶. C'est tout.
# Elle prend sur GitHub les travaux préparés par Claude, les fait un par un, renvoie les résultats sur GitHub, puis s'arrête.
# Aucun serveur, aucun tunnel, aucune ligne à recopier, aucun service en arrière-plan.
#
# Types de travail : blender, rife, esrgan, propainter, lama, sam2, cotracker, whisper.
# Le fichier job.json du paquet dit quoi faire (voir atelier/outils/neuf_gpu.py, côté Claude).

import glob, hashlib, json, os, shutil, subprocess, sys, time, zipfile

VERSION = "1.0"
BLENDER_VERSION = "5.2.5"
ROOT = os.environ.get("NEUF_ROOT", "/content")
JOB = os.path.join(ROOT, "neuf_job")
IN = os.path.join(JOB, "in")
OUT = os.path.join(JOB, "out")
OUTILS = os.path.join(ROOT, "neuf_outils")
LOG = []
T0 = time.time()


def step(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def sh(cmd, timeout=3600, cwd=None, env=None):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd, env=env)
    journal = os.path.join(JOB, "log.txt") if os.path.isdir(JOB) else os.path.join(ROOT, "neuf_journal.txt")
    with open(journal, "a") as f:
        f.write(f"\n$ {cmd}\n{p.stdout}\n{p.stderr}\n")
    if p.returncode != 0:
        raise RuntimeError(f"échec ({p.returncode}) : {cmd}\n{(p.stderr or p.stdout)[-1500:]}")
    return p.stdout


def pip(*pkgs):
    sh(f"{sys.executable} -m pip install -q " + " ".join(pkgs), timeout=1800)


def gpu_name():
    try:
        return subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader",
                              shell=True, capture_output=True, text=True).stdout.strip() or "aucun"
    except Exception:
        return "aucun"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- boîte aux lettres GitHub
# Branche dédiée du dépôt (public ou privé) : gpu/attente/job_*.zip → travail → gpu/resultats/resultat_*.zip (+ job déplacé dans gpu/fait/).
# Lecture et écriture avec le secret Colab GITHUB_TOKEN (à créer UNE fois, voir l'en-tête du notebook).
DEPOT = "zogoabel7/openclawai"
BRANCHE = "neuf-gpu"
DEPOT_URL = os.environ.get("NEUF_DEPOT_URL", f"https://github.com/{DEPOT}.git")
BOITE = os.path.join(ROOT, "neuf_boite")
MORCEAU = int(os.environ.get("NEUF_MORCEAU", 90 * 1024 * 1024))  # GitHub refuse les fichiers de plus de 100 Mo : on découpe


def jeton():
    try:
        from google.colab import userdata
        return userdata.get("GITHUB_TOKEN")
    except Exception:
        return os.environ.get("GITHUB_TOKEN")


def git(cmd, tok=None, timeout=900):
    """Le jeton passe par une variable d'environnement : il n'apparaît ni dans la commande ni dans le journal."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    aide = ""
    if tok:
        env["NEUF_TOK"] = tok
        aide = "-c credential.helper= -c credential.helper='!f(){ echo username=x-access-token; echo password=$NEUF_TOK; }; f' "
    return sh(f"git {aide}{cmd}", timeout=timeout, env=env)


def ouvrir_boite(tok):
    shutil.rmtree(BOITE, ignore_errors=True)
    git(f"clone -q --depth 1 -b {BRANCHE} {DEPOT_URL} {BOITE}", tok)
    git(f"-C {BOITE} config user.name 'NEUF GPU (Colab)'")
    git(f"-C {BOITE} config user.email 'neuf-gpu@users.noreply.github.com'")
    return sorted(glob.glob(os.path.join(BOITE, "gpu", "attente", "job_*.zip")))


def deposer(zname, job_zip, tok, ok):
    """Résultat (découpé si gros) dans gpu/resultats, job déplacé dans gpu/fait, commit + push (3 essais)."""
    res = os.path.join(BOITE, "gpu", "resultats")
    fait = os.path.join(BOITE, "gpu", "fait")
    os.makedirs(res, exist_ok=True)
    os.makedirs(fait, exist_ok=True)
    base = os.path.basename(zname)
    taille = os.path.getsize(zname)
    if taille <= MORCEAU:
        shutil.copy(zname, os.path.join(res, base))
    else:
        with open(zname, "rb") as f:
            for k, morceau in enumerate(iter(lambda: f.read(MORCEAU), b"")):
                open(os.path.join(res, f"{base}.{k:03d}"), "wb").write(morceau)
    shutil.move(job_zip, os.path.join(fait, os.path.basename(job_zip)))
    git(f"-C {BOITE} add -A gpu")
    git(f"-C {BOITE} commit -q -m '{'résultat' if ok else 'échec'} {base}'")
    for k in range(3):
        try:
            git(f"-C {BOITE} pull -q --rebase origin {BRANCHE}", tok)
            git(f"-C {BOITE} push -q origin HEAD:{BRANCHE}", tok)
            step(f"renvoyé sur GitHub : {base} ({taille / 1e6:.1f} Mo)")
            return True
        except RuntimeError as e:
            step(f"envoi refusé (essai {k + 1}/3) : {str(e)[-300:]}")
            time.sleep(10 * (k + 1))
    return False


# ---------------------------------------------------------------- un paquet de travail
def ouvrir_paquet(src):
    shutil.rmtree(JOB, ignore_errors=True)
    os.makedirs(IN)
    os.makedirs(OUT)
    with zipfile.ZipFile(src) as z:
        for m in z.namelist():
            if m.startswith("/") or ".." in m.split("/"):
                raise SystemExit(f"chemin refusé dans le paquet : {m}")
        z.extractall(IN)
    job = json.load(open(os.path.join(IN, "job.json")))
    for name, h in job.get("sha256", {}).items():
        if sha256(os.path.join(IN, name)) != h:
            raise SystemExit(f"fichier abîmé pendant le transfert : {name}")
    step(f"travail {job['id']} : {job['type']} (paquet vérifié)")
    return job


def fermer_paquet(job, ok, err="", t0=None):
    rapport = {"id": job.get("id"), "type": job.get("type"), "ok": ok, "erreur": err, "gpu": gpu_name(),
               "notebook": VERSION, "secondes": round(time.time() - (t0 or T0), 1), "journal": LOG[:],
               "fichiers": sorted(os.path.relpath(os.path.join(r, f), OUT) for r, _, fs in os.walk(OUT) for f in fs)}
    json.dump(rapport, open(os.path.join(OUT, "rapport.json"), "w"), ensure_ascii=False, indent=1)
    if os.path.exists(os.path.join(JOB, "log.txt")):
        shutil.copy(os.path.join(JOB, "log.txt"), os.path.join(OUT, "log.txt"))
    zname = os.path.join(ROOT, f"resultat_{job.get('id', 'x')}.zip")
    with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(OUT):
            for f in fs:
                p = os.path.join(r, f)
                z.write(p, os.path.relpath(p, OUT))
    step(f"résultat : {os.path.basename(zname)} ({os.path.getsize(zname) / 1e6:.1f} Mo) — {'OK' if ok else 'ÉCHEC : ' + err[-300:]}")
    return zname


def executer(src):
    t0 = time.time()
    LOG.clear()
    try:
        job = ouvrir_paquet(src)
    except BaseException as e:
        job = {"id": os.path.basename(src)[4:-4], "type": "?"}
        return fermer_paquet(job, False, f"paquet illisible : {e}", t0), False
    try:
        TRAVAUX[job["type"]](job)
        return fermer_paquet(job, True, t0=t0), True
    except BaseException as e:  # on rend toujours un zip, même en cas d'échec, avec le journal
        return fermer_paquet(job, False, f"{type(e).__name__}: {e}", t0), False

# ---------------------------------------------------------------- outils communs
def frames_de(video, dossier, ext="png"):
    os.makedirs(dossier, exist_ok=True)
    sh(f'ffmpeg -v error -y -i "{video}" -vsync 0 "{dossier}/%05d.{ext}"' + (" -q:v 2" if ext == "jpg" else ""))
    return sorted(glob.glob(os.path.join(dossier, f"*.{ext}")))


def video_de(dossier, sortie, fps, vf=""):
    """Assemble toutes les images du dossier, dans l'ordre des noms (quelle que soit la numérotation)."""
    n = len(glob.glob(os.path.join(dossier, "*.png")))
    if n == 0:
        raise RuntimeError(f"aucune image dans {dossier}")
    sh(f'ffmpeg -v error -y -framerate {fps} -pattern_type glob -i "{dossier}/*.png" {vf} '
       f'-c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p "{sortie}"')
    return n


def fps_de(video):
    r = sh(f'ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "{video}"').strip()
    a, b = r.split("/")
    return float(a) / float(b)


def entree(job, cle):
    return os.path.join(IN, job["inputs"][cle])


# ---------------------------------------------------------------- travaux
def t_blender(job):
    bl_dir = os.path.join(ROOT, f"blender-{BLENDER_VERSION}")
    blender = os.path.join(bl_dir, "blender")
    if not os.path.exists(blender):
        step(f"installation de Blender {BLENDER_VERSION} (2 à 4 min)…")
        sh("apt-get -qq update && apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 "
           "libsm6 libgl1 libegl1 > /dev/null", timeout=900)
        major = ".".join(BLENDER_VERSION.split(".")[:2])
        sh(f"curl -sfL https://download.blender.org/release/Blender{major}/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
           f" | tar -xJ -C {ROOT} && mv {ROOT}/blender-{BLENDER_VERSION}-linux-x64 {bl_dir}", timeout=1200)
    script = entree(job, "script")
    full = os.path.join(JOB, "scene_complet.py")
    with open(full, "w") as f:
        f.write(PRELUDE_BLENDER + "\n# --- script ---\n" + open(script).read())
    blend = [entree(job, "blend")] if "blend" in job["inputs"] else []
    env = dict(os.environ, NEUF_OUT=OUT, NEUF_IN=IN, COLAB3D_OUT=OUT)
    step("rendu Blender…")
    sh(" ".join([f'"{blender}"', "-b"] + [f'"{b}"' for b in blend] +
                ["--python-exit-code", "1", "--python", f'"{full}"', "--", f'"{OUT}"']),
       timeout=job["params"].get("timeout", 5400), cwd=IN, env=env)


PRELUDE_BLENDER = r'''
import bpy, os
from bpy.app.handlers import persistent
OUT = os.environ["NEUF_OUT"]; IN = os.environ["NEUF_IN"]
def _gpu():
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = kind; p.get_devices()
            if any(d.type == kind for d in p.devices): break
        except Exception: pass
    for d in p.devices: d.use = d.type != "CPU"
    return p.compute_device_type
GPU = _gpu()
@persistent
def _force_gpu(scene, *_):
    if scene.render.engine == "CYCLES": scene.cycles.device = "GPU"
bpy.app.handlers.render_init.append(_force_gpu)
bpy.app.handlers.load_post.append(lambda *_: _gpu())
def clear_scene():
    bpy.ops.wm.read_homefile(use_empty=True)
print(f"[neuf] GPU={GPU} OUT={OUT}")
'''


def torch_device():
    import torch
    if torch.cuda.is_available():
        return torch.device("cuda"), True
    step("⚠️ CUDA indisponible : calcul sur le processeur (lent)")
    return torch.device("cpu"), False


def qc_interpolation(src_imgs, out_imgs, positions):
    """Chaque image créée doit ressembler au mélange de ses deux voisines (sinon : image cassée)."""
    import numpy as np
    pires = []
    for img, pos in zip(out_imgs, positions):
        i, t = int(pos), pos - int(pos)
        if t < 1e-6 or i + 1 >= len(src_imgs):
            continue
        a = src_imgs[i].astype(np.float32)
        b = src_imgs[i + 1].astype(np.float32)
        d_mid = float(np.abs(img.astype(np.float32) - (a * (1 - t) + b * t)).mean())
        d_ab = float(np.abs(a - b).mean())
        pires.append((d_mid - d_ab, pos, d_mid, d_ab))
    pires.sort(reverse=True)
    mauvaises = [x for x in pires if x[0] > 6.0]
    step(f"contrôle : {len(pires)} images créées, {len(mauvaises)} suspecte(s)"
         + (f" (pire : position {mauvaises[0][1]:.2f}, écart {mauvaises[0][2]:.1f} contre {mauvaises[0][3]:.1f})" if mauvaises else ""))
    if mauvaises:
        raise RuntimeError(f"{len(mauvaises)} image(s) interpolée(s) incohérente(s) : résultat refusé")


def t_rife(job):
    """Interpolation de mouvement RIFE 4.26 (PyTorch/CUDA), jamais de fondu.
    Paramètres : 'facteur' (2, 3, 4…) ou 'images' (nombre total voulu) ; 'fps_sortie' optionnel."""
    pip("ccvfi")
    import cv2, numpy as np, torch
    import torch.nn.functional as F
    from ccvfi import AutoModel, ConfigType
    dev, fp16 = torch_device()
    m = AutoModel.from_pretrained(ConfigType.RIFE_IFNet_v426_heavy, device=dev, fp16=fp16)
    p = job["params"]
    video = entree(job, "video")
    fps = fps_de(video)
    src = [cv2.imread(f) for f in frames_de(video, os.path.join(JOB, "src"))]
    N = len(src)
    n = int(p.get("images") or (N - 1) * int(p.get("facteur", 2)) + 1)
    positions = [j * (N - 1) / (n - 1) for j in range(n)]
    H, W = src[0].shape[:2]
    ph, pw = (64 - H % 64) % 64, (64 - W % 64) % 64

    def tens(img):
        x = torch.from_numpy(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float().div(255).to(dev)
        x = F.pad(x, (0, pw, 0, ph), mode="replicate")  # bords complétés, pas d'étirement : le lettrage reste net
        return x.half() if fp16 else x

    step(f"RIFE 4.26 ({dev.type}) : {N} → {n} images")
    dst = os.path.join(OUT, "images")
    os.makedirs(dst)
    outs, cache = [], {}
    with torch.inference_mode():
        for j, pos in enumerate(positions):
            i, t = int(pos), pos - int(pos)
            if t < 1e-6 or i + 1 >= N:
                img = src[min(i, N - 1)]
            else:
                if i not in cache:
                    cache = {i: torch.cat([tens(src[i]), tens(src[i + 1])], 1)}
                r = m.model(cache[i], t, [16, 8, 4, 2, 1])[:, :, :H, :W]
                img = cv2.cvtColor((r[0].float().permute(1, 2, 0).cpu().numpy() * 255).clip(0, 255).astype(np.uint8),
                                   cv2.COLOR_RGB2BGR)
            outs.append(img)
            cv2.imwrite(os.path.join(dst, f"{j + 1:05d}.png"), img)
    qc_interpolation(src, outs, positions)
    out_fps = p.get("fps_sortie", fps * (n - 1) / (N - 1))
    video_de(dst, os.path.join(OUT, "rife.mp4"), out_fps)
    step(f"RIFE : {n} images à {out_fps:.3f} i/s")


def t_esrgan(job):
    """Agrandissement Real-ESRGAN (PyTorch/CUDA) image par image, puis taille finale exacte en Lanczos.
    Paramètres : 'modele' (x4plus | x2plus), 'largeur', 'hauteur'. Le grain est lissé : à remettre ensuite."""
    pip("ccrestoration")
    import cv2, numpy as np
    from ccrestoration import AutoModel, ConfigType
    dev, fp16 = torch_device()
    p = job["params"]
    nom = {"x4plus": ConfigType.RealESRGAN_RealESRGAN_x4plus_4x, "x2plus": ConfigType.RealESRGAN_RealESRGAN_x2plus_2x}[p.get("modele", "x2plus")]
    m = AutoModel.from_pretrained(nom, device=dev, fp16=fp16, tile=(256, 256))
    video = entree(job, "video")
    fps = fps_de(video)
    src = frames_de(video, os.path.join(JOB, "src"))
    w, h = p.get("largeur", 1080), p.get("hauteur", 1920)
    up = os.path.join(JOB, "up")
    os.makedirs(up)
    step(f"Real-ESRGAN {p.get('modele', 'x2plus')} ({dev.type}) : {len(src)} images → {w}×{h}")
    ecarts = []
    for k, f in enumerate(src):
        img = cv2.imread(f)
        r = m.inference_image(img)
        r = np.clip(cv2.resize(r.astype(np.float32), (w, h), interpolation=cv2.INTER_LANCZOS4), 0, 255).astype(np.uint8)
        cv2.imwrite(os.path.join(up, f"{k + 1:05d}.png"), r)
        retour = cv2.resize(r, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)
        ecarts.append(float(np.abs(retour.astype(np.float32) - img.astype(np.float32)).mean()))
    step(f"contrôle : écart moyen réduit/original {np.mean(ecarts):.2f}, pire {max(ecarts):.2f} (sur 255)")
    if max(ecarts) > 12:
        raise RuntimeError("une image agrandie ne ressemble plus à l'original : résultat refusé")
    video_de(up, os.path.join(OUT, "esrgan.mp4"), fps)


def t_propainter(job):
    """Effacement d'objets dans une vidéo (eau parasite, mots, giclée) avec cohérence entre les images."""
    repo = os.path.join(OUTILS, "ProPainter")
    if not os.path.isdir(repo):
        step("installation de ProPainter…")
        sh(f"git clone -q --depth 1 https://github.com/sczhou/ProPainter {repo}")
        pip("av addict einops future imageio-ffmpeg")
    p = job["params"]
    video = entree(job, "video")
    fps = fps_de(video)
    nom = "plan"
    frames_de(video, os.path.join(JOB, nom))
    masques = entree(job, "masques")  # dossier de PNG blancs = à effacer, mêmes numéros que les images
    if masques.endswith(".zip"):
        with zipfile.ZipFile(masques) as z:
            z.extractall(os.path.join(JOB, "masques"))
        masques = os.path.join(JOB, "masques")
    w, h = p.get("largeur", 720), p.get("hauteur", 1280)
    step(f"ProPainter {w}×{h}…")
    sh(f'{sys.executable} inference_propainter.py -i "{JOB}/{nom}" -m "{masques}" -o "{JOB}/pp" --width {w} --height {h} '
       f'--fp16 --subvideo_length {p.get("sous_video", 50)} --neighbor_length {p.get("voisins", 10)} '
       f'--ref_stride {p.get("ref_stride", 10)} --mask_dilation {p.get("dilatation", 4)} --save_frames --save_fps {round(fps)}',
       cwd=repo, timeout=7200)
    shutil.copytree(os.path.join(JOB, "pp", nom), os.path.join(OUT, "propainter"))


def t_lama(job):
    """Effacement sur images fixes (LaMa) : dossier images + dossier masques mêmes noms."""
    pip("simple-lama-inpainting")
    from simple_lama_inpainting import SimpleLama
    from PIL import Image
    lama = SimpleLama()
    imgs = entree(job, "images")
    masks = entree(job, "masques")
    for z, d in ((imgs, "images"), (masks, "masques")):
        if z.endswith(".zip"):
            with zipfile.ZipFile(z) as f:
                f.extractall(os.path.join(JOB, d))
    imgs, masks = os.path.join(JOB, "images"), os.path.join(JOB, "masques")
    os.makedirs(os.path.join(OUT, "lama"))
    noms = sorted(os.listdir(imgs))
    step(f"LaMa sur {len(noms)} images")
    for n in noms:
        im = Image.open(os.path.join(imgs, n)).convert("RGB")
        mk = Image.open(os.path.join(masks, os.path.splitext(n)[0] + ".png")).convert("L")
        res = lama(im, mk).crop((0, 0) + im.size)
        res.save(os.path.join(OUT, "lama", os.path.splitext(n)[0] + ".png"))


def t_sam2(job):
    """Masques suivis dans la vidéo (canette, liquide…) avec SAM 2.1 à partir de clics ou de boîtes."""
    import importlib.util
    if importlib.util.find_spec("sam2") is None:
        step("installation de SAM 2…")
        sh(f"SAM2_BUILD_CUDA=0 {sys.executable} -m pip install -q 'git+https://github.com/facebookresearch/sam2.git'", timeout=1800)
    ck = os.path.join(OUTILS, "sam2.1_hiera_large.pt")
    if not os.path.exists(ck):
        os.makedirs(OUTILS, exist_ok=True)
        sh(f"curl -sSfL -o {ck} https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_large.pt")
    import numpy as np, torch
    from PIL import Image
    from sam2.build_sam import build_sam2_video_predictor
    video = entree(job, "video")
    d = os.path.join(JOB, "jpg")
    frames_de(video, d, "jpg")
    for f in sorted(os.listdir(d)):  # SAM 2 veut 00000.jpg, 00001.jpg…
        os.rename(os.path.join(d, f), os.path.join(d, f"{int(f[:5]) - 1:05d}.jpg"))
    pred = build_sam2_video_predictor("configs/sam2.1/sam2.1_hiera_l.yaml", ck, device="cuda")
    with torch.inference_mode():
        st = pred.init_state(video_path=d, offload_video_to_cpu=True, offload_state_to_cpu=True)
        for o in job["params"]["objets"]:
            kw = {}
            if "points" in o:
                kw["points"] = np.array(o["points"], np.float32)
                kw["labels"] = np.array(o.get("labels", [1] * len(o["points"])), np.int32)
            if "boite" in o:
                kw["box"] = np.array(o["boite"], np.float32)
            pred.add_new_points_or_box(st, frame_idx=o.get("image", 0), obj_id=o["id"], **kw)
        step(f"SAM 2 : suivi de {len(job['params']['objets'])} objet(s)")
        for fi, ids, logits in pred.propagate_in_video(st):
            for k, oid in enumerate(ids):
                m = (logits[k, 0] > 0).cpu().numpy().astype(np.uint8) * 255
                dd = os.path.join(OUT, "masques", str(oid))
                os.makedirs(dd, exist_ok=True)
                Image.fromarray(m).save(os.path.join(dd, f"{fi + 1:05d}.png"))


def t_cotracker(job):
    """Suivi dense de points (CoTracker 3) : 'requetes' [[image, x, y], …] ou 'grille' N."""
    import numpy as np, torch
    video = entree(job, "video")
    src = frames_de(video, os.path.join(JOB, "src"), "jpg")
    import imageio.v3 as iio
    v = np.stack([iio.imread(f) for f in src])
    vt = torch.from_numpy(v).permute(0, 3, 1, 2)[None].float().cuda()
    step("chargement de CoTracker 3…")
    model = torch.hub.load("facebookresearch/co-tracker", "cotracker3_offline").cuda()
    p = job["params"]
    with torch.inference_mode():
        if "requetes" in p:
            q = torch.tensor(p["requetes"], dtype=torch.float32)[None].cuda()
            tracks, vis = model(vt, queries=q)
        else:
            tracks, vis = model(vt, grid_size=int(p.get("grille", 30)))
    np.savez_compressed(os.path.join(OUT, "suivi.npz"), tracks=tracks[0].cpu().numpy(), visible=vis[0].cpu().numpy())
    step(f"suivi : {tracks.shape[2]} points sur {tracks.shape[1]} images")


def t_whisper(job):
    """Transcription au mot près (faster-whisper large-v3) → json + srt."""
    pip("faster-whisper")
    from faster_whisper import WhisperModel
    m = WhisperModel(job["params"].get("modele", "large-v3"), device="cuda", compute_type="float16")
    segs, info = m.transcribe(entree(job, "audio"), language=job["params"].get("langue"), word_timestamps=True)
    data, srt = [], []
    tc = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
    for i, s in enumerate(segs, 1):
        data.append({"debut": s.start, "fin": s.end, "texte": s.text.strip(),
                     "mots": [{"mot": w.word, "debut": w.start, "fin": w.end} for w in (s.words or [])]})
        srt.append(f"{i}\n{tc(s.start)} --> {tc(s.end)}\n{s.text.strip()}\n")
    json.dump({"langue": info.language, "segments": data}, open(os.path.join(OUT, "transcription.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "transcription.srt"), "w").write("\n".join(srt))


def t_test(job):
    video = entree(job, "video")
    n = len(frames_de(video, os.path.join(JOB, "src")))
    video_de(os.path.join(JOB, "src"), os.path.join(OUT, "test.mp4"), fps_de(video))
    step(f"test : {n} images relues et réassemblées")


TRAVAUX = {"test": t_test, "blender": t_blender, "rife": t_rife, "esrgan": t_esrgan, "propainter": t_propainter, "lama": t_lama,
           "sam2": t_sam2, "cotracker": t_cotracker, "whisper": t_whisper}


def main():
    print(f"NEUF GPU {VERSION} — GPU : {gpu_name()}")
    if gpu_name() == "aucun" and not os.environ.get("NEUF_SANS_GPU"):
        print("⚠️ Pas de GPU : Exécution > Modifier le type d'exécution > T4, puis relance.")
    tok = jeton()
    if not tok:
        print("❌ Secret GITHUB_TOKEN introuvable. Une seule fois : icône 🔑 (Secrets) à gauche > Ajouter > "
              "nom GITHUB_TOKEN, valeur = ton jeton GitHub, et active « Accès au notebook ». Puis relance.")
        return
    jobs = ouvrir_boite(tok)
    if not jobs:
        print("Rien à faire : aucun travail en attente. Tu peux fermer Colab.")
        return
    print(f"{len(jobs)} travail(aux) en attente, un à la fois.\n")
    bilan = []
    for src in jobs:
        zname, ok = executer(src)
        envoye = deposer(zname, src, tok, ok)
        bilan.append((os.path.basename(src), ok, envoye))
    print("\n=== BILAN ===")
    for nom, ok, envoye in bilan:
        print(f"{'✅' if ok else '❌'} {nom} {'(renvoyé)' if envoye else '(⚠️ PAS renvoyé : relance la cellule)'}")
    print("\nTerminé. Dis simplement à Claude que c'est fini (ou rien : il vérifiera). Tu peux fermer Colab.")


if __name__ == "__main__" and os.environ.get("NEUF_NO_MAIN") != "1":
    main()
