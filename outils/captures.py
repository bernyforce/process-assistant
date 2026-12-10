#!/usr/bin/env python3
"""Captures headless réelles des étapes décisives (cockpit, onglet Modèles, sorties de commandes).
Usage : python3 outils/captures.py   (Playwright du python3 système). Les commandes tournent vraiment ; leur sortie est
rendue en page HTML puis photographiée. Sorties : preuves/captures/*.png et preuves/captures/index.json (luminance > 10)."""
import datetime
import html
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parent.parent
OUT = R / "preuves" / "captures"
COMMANDES = [
    ("structure-fichiers", "find corpus-fictif rag outils -type f -not -path '*/__pycache__/*' | sort"),
    ("cmd-connect", "./rag.sh connect corpus-fictif/SharePoint"),
    ("cmd-update", "./rag.sh update"),
    ("cmd-ask-plan-odoo", "./rag.sh ask 'How do I close the cash register?' --date 2026-12-10"),
    ("cmd-ask-plan-nks", "./rag.sh ask 'How do I close the cash register?' --date 2027-04-15"),
    ("cmd-ask-fr", "./rag.sh ask \"Que faire en cas de déversement d'huile ?\""),
    ("cmd-clarification", "./rag.sh ask 'Which tax forms does a new hire fill?'"),
    ("cmd-refus", "./rag.sh ask 'What is the vacation policy for managers?'"),
    ("cmd-tests", ".venv/bin/python -m unittest discover -s tests 2>&1 | tail -n 3"),
    ("cmd-metriques", "cat preuves/phase-3/metriques.json"),
    ("cmd-modele-une-ligne", "grep -n -A3 '^reponse:' modeles.yaml"),
    ("cmd-rejouer", "./rejouer.sh tout 2>&1 | tail -n 8"),
]


def page_terminal(cmd, sortie):
    return (f"<html><body style='background:#0d1117;color:#e6edf3;font:15px Menlo,monospace;padding:18px;width:1200px'>"
            f"<div style='color:#58a6ff'>$ {html.escape(cmd)}</div><pre style='white-space:pre-wrap'>{html.escape(sortie)}</pre></body></html>")


def luminance(png):
    try:
        from PIL import Image, ImageStat
        return round(ImageStat.Stat(Image.open(png).convert("L")).mean[0], 1)
    except ImportError:
        r = subprocess.run([str(R / ".venv/bin/python"), "-c", "import sys;from PIL import Image,ImageStat;print(round(ImageStat.Stat(Image.open(sys.argv[1]).convert('L')).mean[0],1))", str(png)],
                           capture_output=True, text=True)
        return float(r.stdout) if r.returncode == 0 else None


def port_libre():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    port = port_libre()
    srv = subprocess.Popen([str(R / "rag.sh"), "serve", "--port", str(port)], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    try:
        with sync_playwright() as p:
            nav = p.chromium.launch()
            pg = nav.new_page(viewport={"width": 1280, "height": 900})
            for nom, cmd in COMMANDES:
                r = subprocess.run(["bash", "-c", cmd], cwd=R, capture_output=True, text=True, timeout=900)
                pg.set_content(page_terminal(cmd, (r.stdout + r.stderr).strip()[-6000:]))
                f = OUT / f"{nom}.png"
                pg.screenshot(path=str(f), full_page=True)
                index.append({"nom": nom, "commande": cmd, "code": r.returncode, "fichier": f"preuves/captures/{nom}.png"})
            base = f"http://127.0.0.1:{port}"
            pg.goto(base + "/")
            pg.wait_for_timeout(1500)
            pg.fill("input[name=q]", "How do I close the cash register?")
            pg.click("form button")
            pg.wait_for_selector("text=Plan", timeout=300000)
            pg.screenshot(path=str(OUT / "cockpit-question.png"), full_page=True)
            index.append({"nom": "cockpit-question", "url": base + "/", "fichier": "preuves/captures/cockpit-question.png"})
            pg.click("text=Modèles")
            pg.wait_for_timeout(4000)
            pg.screenshot(path=str(OUT / "cockpit-modeles.png"), full_page=True)
            index.append({"nom": "cockpit-modeles", "url": base + "/ (onglet Modèles)", "fichier": "preuves/captures/cockpit-modeles.png"})
            pg.set_viewport_size({"width": 360, "height": 780})
            pg.goto(base + "/")
            pg.wait_for_timeout(1500)
            larg = pg.evaluate("document.documentElement.scrollWidth")
            pg.screenshot(path=str(OUT / "cockpit-telephone-360.png"))
            index.append({"nom": "cockpit-telephone-360", "largeur_defilement": larg, "fichier": "preuves/captures/cockpit-telephone-360.png"})
            nav.close()
    finally:
        srv.terminate()
    for e in index:
        e["luminance"] = luminance(R / e["fichier"])
    ok = all((e["luminance"] or 0) > 10 for e in index) and all((e.get("code") or 0) in (0, 1) for e in index)
    (OUT / "index.json").write_text(json.dumps({"date": datetime.datetime.now().isoformat(timespec="seconds"), "captures": index,
                                                "verdict": "PASS" if ok else "FAIL"}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(("PASS" if ok else "FAIL"), len(index), "captures")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
