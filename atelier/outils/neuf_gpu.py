#!/usr/bin/env python3
"""Côté Claude : prépare, vérifie et déballe les paquets de travail pour le notebook NEUF GPU (Colab).

  neuf_gpu.py pack TYPE -i cle=fichier [-i cle=fichier…] [-p '{"param": …}'] [-o job.zip]
  neuf_gpu.py check job.zip
  neuf_gpu.py unpack resultat_ID.zip [-o dossier]
  neuf_gpu.py envoie job.zip         (dépose le travail sur la branche boîte aux lettres neuf-gpu)
  neuf_gpu.py recupere [-o dossier]  (rapatrie et déballe les résultats arrivés)

Types et entrées obligatoires : voir REQUIS. Un seul travail par paquet (le T4 n'en fait qu'un à la fois).
"""
import argparse, glob, hashlib, json, os, shutil, subprocess, sys, time, zipfile

REQUIS = {
    "blender": ({"script"}, {"blend"}, set()),
    "rife": ({"video"}, set(), set()),
    "esrgan": ({"video"}, set(), set()),
    "propainter": ({"video", "masques"}, set(), set()),
    "lama": ({"images", "masques"}, set(), set()),
    "sam2": ({"video"}, set(), {"objets"}),
    "cotracker": ({"video"}, set(), set()),
    "whisper": ({"audio"}, set(), set()),
    "test": ({"video"}, set(), set()),
}
LIMITE_MO = 500
DEPOT_URL = os.environ.get("NEUF_DEPOT_URL", "https://github.com/zogoabel7/openclawai.git")
BRANCHE = "neuf-gpu"
BOITE = os.path.expanduser(os.environ.get("NEUF_BOITE", "~/neuf-boite"))
RESULTATS = os.environ.get("NEUF_RESULTATS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gpu_resultats"))


def g(*args, cwd=BOITE, check=True):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and p.returncode:
        sys.exit(f"git {' '.join(args)} : {p.stderr.strip()}")
    return p


def boite():
    """Clone (ou met à jour) la branche boîte aux lettres ; la crée vide si elle n'existe pas encore."""
    if not os.path.isdir(os.path.join(BOITE, ".git")):
        os.makedirs(BOITE, exist_ok=True)
        if g("ls-remote", "--exit-code", "--heads", DEPOT_URL, BRANCHE, cwd=BOITE, check=False).returncode == 0:
            g("clone", "-q", "--depth", "1", "-b", BRANCHE, DEPOT_URL, ".")
        else:
            g("init", "-q", "-b", BRANCHE)
            g("remote", "add", "origin", DEPOT_URL)
            for d in ("attente", "resultats", "fait"):
                os.makedirs(os.path.join(BOITE, "gpu", d), exist_ok=True)
                open(os.path.join(BOITE, "gpu", d, ".garde"), "w").close()
            open(os.path.join(BOITE, "LISEZMOI.md"), "w").write(
                "Boîte aux lettres du notebook NEUF GPU (Colab) : gpu/attente → gpu/resultats, puis gpu/fait.\n")
            g("add", "-A")
            g("commit", "-q", "-m", "Boîte aux lettres NEUF GPU")
            g("push", "-q", "-u", "origin", BRANCHE)
    else:
        g("pull", "-q", "--rebase", "origin", BRANCHE)


MOTEUR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf_gpu_colab.py")


def maj_moteur():
    """Copie la version courante du moteur Colab sur la branche (le notebook la télécharge à chaque lancement)."""
    import py_compile
    py_compile.compile(MOTEUR, doraise=True)
    dst = os.path.join(BOITE, "moteur", "neuf_gpu_colab.py")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(MOTEUR, dst)
    g("add", "-A")
    if g("diff", "--cached", "--quiet", check=False).returncode:
        g("commit", "-q", "-m", "moteur Colab mis à jour")
        g("push", "-q", "origin", BRANCHE)
        print("moteur Colab mis à jour sur la branche")


def envoie(a):
    with zipfile.ZipFile(a.zip) as z:
        job = json.loads(z.read("job.json"))
        err = verifie(job, set(z.namelist()))
    if err:
        sys.exit("paquet refusé :\n- " + "\n- ".join(err))
    boite()
    maj_moteur()
    dst = os.path.join(BOITE, "gpu", "attente", f"job_{job['id']}.zip")
    shutil.copy(a.zip, dst)
    g("add", "-A")
    g("commit", "-q", "-m", f"travail {job['id']} ({job['type']})")
    g("push", "-q", "origin", BRANCHE)
    att = sorted(os.listdir(os.path.join(BOITE, "gpu", "attente")))
    print(f"déposé : {job['id']} — en attente : {len([x for x in att if x.endswith('.zip')])}. Il suffit de lancer le notebook Colab.")


def recupere(a):
    boite()
    out = a.o or RESULTATS
    os.makedirs(out, exist_ok=True)
    res = os.path.join(BOITE, "gpu", "resultats")
    noms = sorted({os.path.basename(f).split(".zip")[0] for f in glob.glob(os.path.join(res, "resultat_*.zip*"))})
    nouveaux = 0
    for n in noms:
        dest = os.path.join(out, n[len("resultat_"):])
        if os.path.isdir(dest):
            continue
        entier = os.path.join(res, n + ".zip")
        if not os.path.exists(entier):  # gros résultat découpé en morceaux de 90 Mo
            entier = os.path.join(BOITE, n + ".zip")
            with open(entier, "wb") as f:
                for m in sorted(glob.glob(os.path.join(res, n + ".zip.*"))):
                    f.write(open(m, "rb").read())
        with zipfile.ZipFile(entier) as z:
            for m in z.namelist():
                if m.startswith("/") or ".." in m.split("/"):
                    sys.exit(f"chemin refusé : {m}")
            z.extractall(dest)
        rap = json.load(open(os.path.join(dest, "rapport.json")))
        print(f"{'✅' if rap['ok'] else '❌'} {rap['id']} ({rap['type']}, {rap['secondes']} s, {rap['gpu']}) → {dest}"
              + ("" if rap["ok"] else f"\n   erreur : {rap['erreur'][-400:]}"))
        nouveaux += 1
    att = [x for x in os.listdir(os.path.join(BOITE, "gpu", "attente")) if x.endswith(".zip")]
    print(f"{nouveaux} nouveau(x) résultat(s) ; encore en attente : {len(att)}")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verifie(job, noms):
    t = job.get("type")
    if t not in REQUIS:
        return [f"type inconnu : {t}"]
    oblig, opt, params = REQUIS[t]
    err = [f"entrée manquante : {k}" for k in oblig - set(job["inputs"])]
    err += [f"entrée en trop : {k}" for k in set(job["inputs"]) - oblig - opt]
    err += [f"paramètre manquant : {k}" for k in params - set(job.get("params", {}))]
    err += [f"fichier absent du paquet : {v}" for v in job["inputs"].values() if v not in noms]
    if t == "blender" and "script" in job["inputs"] and job["inputs"]["script"] in noms:
        pass
    return err


def pack(a):
    inputs, files = {}, {}
    for kv in a.i or []:
        k, path = kv.split("=", 1)
        if not os.path.isfile(path):
            sys.exit(f"introuvable : {path}")
        name = f"{k}_{os.path.basename(path)}"
        inputs[k], files[name] = name, path
    params = json.loads(a.p) if a.p else {}
    jid = time.strftime("%m%d_%H%M%S") + f"_{a.type}"
    job = {"id": jid, "type": a.type, "inputs": inputs, "params": params,
           "sha256": {n: sha(p) for n, p in files.items()}}
    err = verifie(job, set(files))
    if a.type == "blender":
        import py_compile
        try:
            py_compile.compile(files[inputs["script"]], doraise=True)
        except py_compile.PyCompileError as e:
            err.append(f"script Blender invalide : {e.msg}")
    if err:
        sys.exit("paquet refusé :\n- " + "\n- ".join(err))
    out = a.o or f"job_{jid}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("job.json", json.dumps(job, ensure_ascii=False, indent=1))
        for n, p in files.items():
            z.write(p, n)
    mo = os.path.getsize(out) / 1e6
    if mo > LIMITE_MO:
        print(f"⚠️ paquet de {mo:.0f} Mo : passer par Google Drive plutôt que l'envoi manuel")
    print(json.dumps({"paquet": out, "id": jid, "mo": round(mo, 1)}, ensure_ascii=False))


def check(a):
    with zipfile.ZipFile(a.zip) as z:
        noms = set(z.namelist())
        job = json.loads(z.read("job.json"))
        err = verifie(job, noms)
        for n, h in job.get("sha256", {}).items():
            if hashlib.sha256(z.read(n)).hexdigest() != h:
                err.append(f"empreinte fausse : {n}")
    print("OK" if not err else "ERREURS :\n- " + "\n- ".join(err))
    sys.exit(1 if err else 0)


def unpack(a):
    with zipfile.ZipFile(a.zip) as z:
        for m in z.namelist():
            if m.startswith("/") or ".." in m.split("/"):
                sys.exit(f"chemin refusé : {m}")
        rap = json.loads(z.read("rapport.json"))
        out = a.o or os.path.splitext(os.path.basename(a.zip))[0]
        z.extractall(out)
    print(json.dumps({k: rap[k] for k in ("id", "type", "ok", "erreur", "gpu", "secondes")}, ensure_ascii=False))
    print("fichiers :", len(rap["fichiers"]), "→", out)
    sys.exit(0 if rap["ok"] else 1)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
p = sp.add_parser("pack"); p.add_argument("type", choices=sorted(REQUIS)); p.add_argument("-i", action="append")
p.add_argument("-p"); p.add_argument("-o"); p.set_defaults(f=pack)
p = sp.add_parser("check"); p.add_argument("zip"); p.set_defaults(f=check)
p = sp.add_parser("unpack"); p.add_argument("zip"); p.add_argument("-o"); p.set_defaults(f=unpack)
p = sp.add_parser("envoie"); p.add_argument("zip"); p.set_defaults(f=envoie)
p = sp.add_parser("recupere"); p.add_argument("-o"); p.set_defaults(f=recupere)
a = ap.parse_args()
a.f(a)
