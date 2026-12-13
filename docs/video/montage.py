#!/usr/bin/env python3
"""Montage de la vidéo explicative. Tout part de script.md. Sous-commandes : audio, images, assembler, controles."""
import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SORTIE = HERE / "sortie"
PREUVES = ROOT / "preuves" / "phase-5"
VB = Path.home() / ".hermes" / "scripts" / "vb-voicebox.sh"
# Dossier où les commandes sont rejouées : copie du dépôt (liens vers .venv et data), pour ne jamais écrire dans les preuves suivies.
RELECTURE = Path(os.environ.get("VIDEO_COPIE", SORTIE / "copie"))
W, H, FPS = 1920, 1080, 25


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), text=True, capture_output=True, **kw)


def lire_script():
    """Lit script.md et rend une liste de scènes (numéro, titre, images, narration, commande, preuve).
    Tout le montage part de ce fichier : changer la vidéo, c'est changer script.md."""
    scenes, cur = [], None
    for ligne in (HERE / "script.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## Scène (\d+) : (.*)", ligne)
        if m:
            cur = {"n": int(m.group(1)), "titre": m.group(2), "images": [], "narration": [], "commande": "", "preuve": ""}
            scenes.append(cur)
            mode = None
            continue
        if cur is None:
            continue
        if ligne.startswith("Narration:"):
            mode = "narr"
        elif mode == "narr":
            if ligne.strip():
                cur["narration"].append(ligne.strip())
        elif ligne.startswith("Images:"):
            cur["images"] = [x.strip() for x in ligne[len("Images:"):].split(" ; ")]
        elif ligne.startswith("Commande :"):
            cur["commande"] = ligne.split(":", 1)[1].strip().strip("`")
        elif ligne.startswith("Preuve :"):
            cur["preuve"] = ligne.split(":", 1)[1].strip()
    for s in scenes:
        s["texte"] = " ".join(s["narration"])
    return scenes


def duree(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)])
    return float(r.stdout.strip())


# ---------------- audio ----------------
def cmd_audio():
    (SORTIE / "audio").mkdir(parents=True, exist_ok=True)
    PREUVES.mkdir(parents=True, exist_ok=True)
    cache = SORTIE / "audio" / "empreintes.json"
    emp = json.loads(cache.read_text()) if cache.exists() else {}
    log = ROOT / "preuves" / "phase-5" / "audio.log"
    for s in lire_script():
        wav = SORTIE / "audio" / f"s{s['n']}.wav"
        h = hashlib.sha256(s["texte"].encode()).hexdigest()
        if wav.exists() and emp.get(str(s["n"])) == h:
            print(f"scène {s['n']} : audio en cache", flush=True)
            continue
        for essai in range(1, 4):
            # VB_VS_CLI inexistant : on saute VoiceStudio pour obtenir la voix Bf_voice (Voicebox), sans modifier le script officiel.
            env = dict(os.environ, VB_VS_CLI="/inexistant")
            t0 = time.time()
            r = subprocess.run([str(VB)], input=s["texte"], text=True, capture_output=True, env=env)
            ogg = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
            moteur = [l for l in r.stderr.splitlines() if l.startswith("vb: moteur=")]
            ok_bf = any("Bf_voice" in l and "statut=ok" in l for l in moteur)
            with log.open("a") as f:
                f.write(f"scène {s['n']} essai {essai} {time.time()-t0:.0f}s rc={r.returncode} {moteur[-1] if moteur else r.stderr[-200:]}\n")
            if r.returncode == 0 and ok_bf and ogg and Path(ogg).exists():
                sh(["ffmpeg", "-y", "-loglevel", "error", "-i", ogg, "-ac", "1", "-ar", "48000", str(wav)])
                emp[str(s["n"])] = h
                cache.write_text(json.dumps(emp))
                print(f"scène {s['n']} : ok {duree(wav):.1f}s", flush=True)
                break
        else:
            (PREUVES / "voicebox-erreur.txt").write_text(f"Scène {s['n']} : 3 échecs.\n{r.stderr[-1500:]}\n")
            print("STOP : Voicebox a échoué 3 fois", flush=True)
            sys.exit(2)
    # sous-titres alignés sur la durée réelle de chaque piste
    cmd_srt()


def phrases(texte):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte) if p.strip()]


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def cmd_srt():
    scenes = lire_script()
    t0, cues, i = 0.0, [], 1
    for s in scenes:
        d = duree(SORTIE / "audio" / f"s{s['n']}.wav")
        ph = phrases(s["texte"])
        tot = sum(len(p) for p in ph)
        t = t0
        for p in ph:
            dp = d * len(p) / tot
            cues.append(f"{i}\n{stamp(t)} --> {stamp(t+dp)}\n{p}\n")
            i += 1
            t += dp
        t0 += d + PAUSE
    (HERE / "sous-titres.srt").write_text("\n".join(cues), encoding="utf-8")


PAUSE = 1.0  # silence entre deux scènes


# ---------------- images ----------------
CSS = """body{margin:0;background:#2b3544;color:#e6edf3;font-family:Menlo,Monaco,monospace}
.bar{background:#1f2733;padding:14px 28px;font-size:26px;color:#a8b3c0;border-bottom:1px solid #46526a}
.bar b{color:#58a6ff}pre{margin:0;padding:28px 36px;font-size:31px;line-height:1.38;white-space:pre-wrap;word-break:break-all}
.p{color:#3fb950}.c{color:#e6edf3}.t{position:fixed;bottom:18px;right:28px;font-size:22px;color:#6e7681}"""


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def preparer_copie():
    """Copie légère du dépôt (sans .venv, data, exports, .git) avec liens vers .venv et data."""
    RELECTURE.mkdir(parents=True, exist_ok=True)
    sh(["rsync", "-a", "--delete", "--exclude", ".venv", "--exclude", "data", "--exclude", "exports", "--exclude", ".git",
        "--exclude", "docs/video/sortie", "--exclude", "__pycache__", f"{ROOT}/", f"{RELECTURE}/"])
    for n in (".venv", "data"):
        lien = RELECTURE / n
        if not lien.exists() and not lien.is_symlink():
            lien.symlink_to(ROOT / n)
    (RELECTURE / ".git").mkdir(exist_ok=True)  # certains outils testent la présence de .git


def rejouer(cmd, k):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", CORPUS=os.environ.get("CORPUS", ""))
    t0 = time.time()
    r = subprocess.run(cmd, shell=True, cwd=RELECTURE, text=True, capture_output=True, env=env, executable="/bin/bash")
    sortie = (r.stdout + r.stderr).rstrip()
    (PREUVES / "sorties").mkdir(parents=True, exist_ok=True)
    (PREUVES / "sorties" / f"{k}.txt").write_text(f"$ {cmd}\n{sortie}\n(code {r.returncode}, {time.time()-t0:.1f} s)\n", encoding="utf-8")
    return sortie, r.returncode


def html_terminal(cmd, sortie, code, page, pages):
    corps = f'<span class="p">$ </span><span class="c">{esc(cmd)}</span>\n{esc(sortie)}\n<span class="p">(code de sortie {code})</span>'
    t = f'<div class="t">{page}/{pages}</div>' if pages > 1 else ""
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="bar"><b>terminal</b> réel, rejeu du {time.strftime("%Y-%m-%d")}</div><pre>{corps}</pre>{t}'


SCENES = 9  # une scène par phase (0, 1, 2, 3, 3b, 4, 5, 6) plus une scène finale


def cmd_images():
    from playwright.sync_api import sync_playwright
    scenes = lire_script()
    img = SORTIE / "images"
    img.mkdir(parents=True, exist_ok=True)
    preparer_copie()
    plan = {}
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        ctx = nav.new_context(viewport={"width": W, "height": H})
        page = ctx.new_page()
        for s in scenes:
            plan[s["n"]] = []
            for k, spec in enumerate(s["images"]):
                nom = f"s{s['n']}-{k+1}"
                typ, _, val = spec.partition(":")
                if typ == "page":
                    chemin, _, y = val.partition("@")
                    page.goto(f"file://{ROOT/chemin}")
                    page.wait_for_timeout(400)
                    page.evaluate(f"window.scrollTo(0,{int(y or 0)})")
                    page.wait_for_timeout(300)
                    f = img / f"{nom}.png"
                    page.screenshot(path=str(f))
                    plan[s["n"]].append(str(f))
                elif typ == "cmd":
                    sortie, code = rejouer(val, nom)
                    lignes = sortie.splitlines() or ["(aucune sortie)"]
                    morceaux = [lignes[i:i+22] for i in range(0, len(lignes), 22)]
                    for j, m in enumerate(morceaux):
                        page.set_content(html_terminal(val, "\n".join(m), code, j+1, len(morceaux)))
                        f = img / f"{nom}{'' if len(morceaux)==1 else chr(97+j)}.png"
                        page.screenshot(path=str(f))
                        plan[s["n"]].append(str(f))
                elif typ == "img":
                    f = img / f"{nom}.png"
                    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ROOT / val), "-vf",
                        f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0d1117", str(f)])
                    plan[s["n"]].append(str(f))
                elif typ == "clip":
                    plan[s["n"]].append(str(enregistrer_clip(pw, nom)))
        nav.close()
    (SORTIE / "plan-images.json").write_text(json.dumps(plan, indent=1))


def enregistrer_clip(pw, nom):
    """Enregistre le vrai cockpit (./rag.sh serve sur la copie) : onglets et cinq thèmes."""
    import socket
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        port = so.getsockname()[1]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    srv = subprocess.Popen(["./rag.sh", "serve", "--port", str(port)], cwd=RELECTURE, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            if sh(f"curl -s -o /dev/null -w %{{http_code}} http://127.0.0.1:{port}/").stdout == "200":
                break
            time.sleep(0.5)
        rep = SORTIE / "clip-brut"
        rep.mkdir(exist_ok=True)
        for f in rep.glob("*.webm"):
            f.unlink()
        nav = pw.chromium.launch()
        ctx = nav.new_context(viewport={"width": W, "height": H}, record_video_dir=str(rep), record_video_size={"width": W, "height": H})
        p = ctx.new_page()
        p.goto(f"http://127.0.0.1:{port}/")
        p.wait_for_timeout(2500)
        p.get_by_role("button", name="Modèles", exact=True).click()
        p.wait_for_timeout(3500)
        for nomb in ["98", "XP", "Mac", "Mint", "Void"]:
            p.get_by_role("button", name=nomb, exact=True).click()
            p.wait_for_timeout(2500)
        p.get_by_role("button", name="Question", exact=True).click()
        p.wait_for_timeout(1500)
        p.fill("input[name=q]", "How do I close the cash register?")
        p.wait_for_timeout(3000)
        ctx.close()
        nav.close()
    finally:
        srv.terminate()
        srv.wait(timeout=10)
    webm = next(rep.glob("*.webm"))
    mp4 = SORTIE / "images" / f"{nom}.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm), "-vf", f"fps={FPS},scale={W}:{H}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(mp4)])
    return mp4


# ---------------- assemblage ----------------
def cmd_assembler():
    scenes = lire_script()
    plan = json.loads((SORTIE / "plan-images.json").read_text())
    seg = SORTIE / "segments"
    seg.mkdir(exist_ok=True)
    liste, chap, t0 = [], [], 0.0
    for s in scenes:
        wav = SORTIE / "audio" / f"s{s['n']}.wav"
        d = duree(wav) + PAUSE
        vis = plan[str(s["n"])]
        n = len(vis)
        part = d / n
        morceaux = []
        for k, v in enumerate(vis):
            out = seg / f"s{s['n']}-{k+1}.mp4"
            if v.endswith(".png"):
                src = ["-loop", "1", "-framerate", str(FPS), "-i", v]
            else:
                src = ["-stream_loop", "-1", "-i", v]
            r = sh(["ffmpeg", "-y", "-loglevel", "error", *src, "-t", f"{part:.3f}", "-vf", f"scale={W}:{H},format=yuv420p,fps={FPS}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)])
            if r.returncode:
                sys.exit(r.stderr)
            morceaux.append(out)
        sc = seg / f"s{s['n']}.mp4"
        lst = seg / f"s{s['n']}.txt"
        lst.write_text("".join(f"file '{m}'\n" for m in morceaux))
        r = sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                "-af", f"apad=pad_dur={PAUSE}", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(sc)])
        if r.returncode:
            sys.exit(r.stderr)
        liste.append(sc)
        chap.append((t0, t0 + d, f"Scène {s['n']} : {s['titre']}"))
        t0 += d
    (seg / "tout.txt").write_text("".join(f"file '{m}'\n" for m in liste))
    meta = ";FFMETADATA1\ntitle=Le RAG de référence\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a*1000)}\nEND={int(b*1000)}\ntitle={t}\n" for a, b, t in chap)
    (SORTIE / "chapitres.ffmetadata").write_text(meta, encoding="utf-8")
    mp4 = SORTIE / "process-assistant.mp4"
    r = sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(seg / "tout.txt"),
            "-i", str(SORTIE / "chapitres.ffmetadata"), "-i", str(HERE / "sous-titres.srt"),
            "-map", "0:v", "-map", "0:a", "-map", "2:0", "-map_metadata", "1", "-map_chapters", "1",
            "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=fra", "-movflags", "+faststart", str(mp4)])
    if r.returncode:
        sys.exit(r.stderr)
    print("OK", mp4, f"{duree(mp4):.1f}s")


# ---------------- contrôles ----------------
def cmd_controles():
    scenes = lire_script()
    mp4 = SORTIE / "process-assistant.mp4"
    d = duree(mp4)
    ff = sh(["ffprobe", "-v", "error", str(mp4)])
    ch = json.loads(sh(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", str(mp4)]).stdout)["chapters"]
    srt = (HERE / "sous-titres.srt").read_text(encoding="utf-8")
    fins = re.findall(r"--> (\d+):(\d+):(\d+),(\d+)", srt)
    h, m, s_, ms = map(int, fins[-1])
    fin_srt = h * 3600 + m * 60 + s_ + ms / 1000
    pistes = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,codec_type", "-of", "json", str(mp4)]).stdout
    st = json.loads(pistes)["streams"]
    video = next(x for x in st if x["codec_type"] == "video")
    lum = []
    for f in sorted((SORTIE / "images").glob("*.png")):
        r = sh(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"])
        r2 = sh(f"ffmpeg -i '{f}' -vf signalstats,metadata=print:file=- -f null - 2>/dev/null | grep YAVG")
        v = float(r2.stdout.strip().split("=")[-1])
        lum.append({"image": f.name, "luminance_moyenne": round(v, 2), "ok": v > 20})
    # images extraites du clip
    for f in sorted((SORTIE / "images").glob("*.mp4")):
        r2 = sh(f"ffmpeg -ss 5 -i '{f}' -frames:v 1 -vf signalstats,metadata=print:file=- -f null - 2>/dev/null | grep YAVG")
        v = float(r2.stdout.strip().split("=")[-1])
        lum.append({"image": f.name + " (image à 5 s)", "luminance_moyenne": round(v, 2), "ok": v > 20})
    titres = [c["tags"]["title"] for c in ch]
    res = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "scenes_script": len(scenes),
        "scenes_attendues": SCENES,
        "scenes_presentes": len(scenes) == SCENES and len(ch) == SCENES,
        "duree_s": round(d, 2),
        "duree_entre_180_et_600": 180 <= d <= 600,
        "ffprobe_v_error_sortie": ff.stderr.strip() + ff.stdout.strip(),
        "ffprobe_sans_sortie": not (ff.stderr.strip() + ff.stdout.strip()),
        "codec_video": video["codec_name"], "resolution": f"{video['width']}x{video['height']}",
        "h264_1920x1080": video["codec_name"] == "h264" and video["width"] == 1920 and video["height"] == 1080,
        "piste_sous_titres": any(x["codec_type"] == "subtitle" for x in st),
        "chapitres": len(ch), "titres_chapitres": titres,
        "fin_dernier_sous_titre_s": round(fin_srt, 2),
        "ecart_fin_srt_duree_s": round(d - fin_srt, 2),
        "ecart_inferieur_2s": abs(d - fin_srt) < 2,
        "luminance_images": lum,
        "luminance_toutes_sup_20": all(x["ok"] for x in lum),
    }
    res["verdict"] = "PASS" if all(res[k] for k in ("scenes_presentes", "duree_entre_180_et_600", "ffprobe_sans_sortie", "h264_1920x1080",
                                                      "ecart_inferieur_2s", "luminance_toutes_sup_20", "piste_sous_titres")) and len(ch) == SCENES else "FAIL"
    PREUVES.mkdir(parents=True, exist_ok=True)
    (PREUVES / "controles.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(res["verdict"], f"{d:.1f}s", "chapitres", len(ch), "ecart", res["ecart_fin_srt_duree_s"])


if __name__ == "__main__":
    {"audio": cmd_audio, "srt": cmd_srt, "images": cmd_images, "assembler": cmd_assembler, "controles": cmd_controles}[sys.argv[1]]()
