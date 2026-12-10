#!/usr/bin/env python3
"""Planches de vérification de la vidéo : 12 images par chapitre, aux instants s+d*(k+0.5)/12, en grille 4x3.
Usage : python3 outils/planches.py <video.mp4> <dossier de sortie>. Écrit scene-NN.jpg et chapitres.json."""
import json
import subprocess
import sys
from pathlib import Path

video, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
ch = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", str(video)],
                               capture_output=True, text=True, check=True).stdout)["chapters"]
res = []
for i, c in enumerate(ch, 1):
    s, e = float(c["start_time"]), float(c["end_time"])
    d = e - s
    tmp = out / f"tmp-{i:02d}"
    tmp.mkdir(exist_ok=True)
    for k in range(12):
        t = s + d * (k + 0.5) / 12
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=640:360", str(tmp / f"{k:02d}.jpg")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / "%02d.jpg"), "-vf", "tile=4x3",
                    "-frames:v", "1", str(out / f"scene-{i:02d}.jpg")], check=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    res.append({"scene": i, "titre": c.get("tags", {}).get("title", ""), "debut_s": round(s, 2), "fin_s": round(e, 2)})
(out / "chapitres.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("PASS", len(res), "planches")
