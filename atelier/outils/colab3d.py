#!/usr/bin/env python3
"""Client local du serveur Blender sur Colab.

  colab3d.py set 'COLAB3D=https://xxx.trycloudflare.com#jeton'   (une fois par session Colab)
  colab3d.py health
  colab3d.py upload fichier.glb [nom/distant.glb]
  colab3d.py run scene.py [--blend nom.blend] [--out dossier]    (attend la fin, rapatrie les fichiers)
"""
import json, os, sys, time, urllib.request

CONF = os.path.expanduser("~/.config/colab3d/endpoint")


def endpoint():
    try:
        url, token = open(CONF).read().strip().split("#", 1)
    except FileNotFoundError:
        sys.exit("Aucun serveur : lance la cellule Colab puis `colab3d.py set 'COLAB3D=…'`")
    return url.rstrip("/"), token


def call(path, data=None, raw=False, retry=True):
    url, token = endpoint()
    req = urllib.request.Request(url + path, data=data, method="POST" if data is not None else "GET",
                                 headers={"X-Token": token})
    # le tunnel a des micro-coupures : on réessaie les appels sans effet de bord (lecture, envoi de fichier),
    # jamais /run (ça lancerait deux fois le rendu)
    tries = 1 if path.startswith("/run") or not retry else 7
    for k in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read()
            return body if raw else json.loads(body)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code < 500:
                raise                                       # vraie réponse du serveur (rendu inconnu…) : inutile d'insister
            if k == tries - 1:
                raise
            print(f"[colab3d] coupure réseau ({e}), nouvel essai dans {5 * (k + 1)} s", file=sys.stderr)
            time.sleep(5 * (k + 1))


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "set":
        os.makedirs(os.path.dirname(CONF), exist_ok=True)
        with open(CONF, "w") as f:
            f.write(a[1].split("=", 1)[-1].strip())
        os.chmod(CONF, 0o600)
        print(call("/health"))
    elif cmd == "health":
        print(call("/health"))
    elif cmd == "upload":
        name = a[2] if len(a) > 2 else os.path.basename(a[1])
        print(call(f"/upload?name={name}", open(a[1], "rb").read()))
    elif cmd == "run":
        opts = dict(zip(a[2::2], a[3::2]))
        jid = start(a[1], opts.get("--blend"))
        follow(jid, opts.get("--out", f"colab3d-{jid}"))
    elif cmd == "attach":                                  # reprendre le suivi d'un rendu déjà lancé
        follow(a[1], dict(zip(a[2::2], a[3::2])).get("--out", f"colab3d-{a[1]}"))


def start(script, blend=None, timeout=14400):
    q = f"?timeout={timeout}" + (f"&blend={blend}" if blend else "")   # 4 h : un rendu long n'est plus coupé au bout d'1 h
    jid = call("/run" + q, open(script, "rb").read())["id"]
    print(f"[colab3d] rendu lancé : {jid}", flush=True)
    return jid


def fetch(jid, name, out):
    """Télécharge un fichier une seule fois, de façon atomique (jamais de fichier à moitié écrit en local)."""
    dst = os.path.join(out, name)
    if os.path.exists(dst) and not name.endswith(".json"):   # les données (.json) changent d'un rendu à l'autre
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    data = call(f"/file?job={jid}&name={name}", raw=True)
    with open(dst + ".part", "wb") as f:
        f.write(data)
    os.replace(dst + ".part", dst)
    return True


def follow(jid, out, every=8):
    """Suit un rendu et rapatrie chaque fichier dès qu'il est complet : une coupure ne coûte que la vue en cours."""
    os.makedirs(out, exist_ok=True)
    while True:
        job = call(f"/job?id={jid}")
        got = [n for n in job.get("ready", []) if fetch(jid, n, out)]
        if got:
            print(f"[colab3d] {len(got)} fichier(s) reçu(s), dernier : {got[-1]}", flush=True)
        if job["status"] != "running":
            break
        time.sleep(every)
    for n in job["files"]:
        fetch(jid, n, out)
    print(job["log_tail"][-1500:])
    print(f"\ncode={job['code']} durée={job['seconds']} s fichiers={len(job['files'])} → {out}")
    return job


if __name__ == "__main__":
    main(sys.argv[1:])
