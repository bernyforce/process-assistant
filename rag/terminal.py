"""Terminal intégré à /visite : ttyd sur 127.0.0.1 seulement, lancé et arrêté avec le serveur."""
import atexit
import os
import shutil
import socket
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parent.parent
HOTE = "127.0.0.1"
PORT = int(os.environ.get("RAG_TTYD_PORT", "7681"))
TTYD = os.environ.get("RAG_TTYD", shutil.which("ttyd") or "/opt/homebrew/bin/ttyd")
SCRIPT = R / "outils" / "ttyd-shell.sh"


def commande(port=PORT):
    """Ligne ttyd : écoute 127.0.0.1, écriture permise, arguments d'URL (clé, index) passés au script, origine vérifiée."""
    return [TTYD, "-i", HOTE, "-p", str(port), "-W", "-a", "-O", "-w", str(R),
            "-t", "fontSize=14", "-t", "rendererType=dom", "-t", "disableLeaveAlert=true", str(SCRIPT)]


def ecoute(port=PORT):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((HOTE, port)) == 0


def demarrer(port=PORT):
    """Lance ttyd si le port est libre. Renvoie le processus, ou None (déjà lancé, ou ttyd absent)."""
    if ecoute(port) or not Path(TTYD).exists():
        return None
    p = subprocess.Popen(commande(port), cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    atexit.register(arreter, p)
    return p


def arreter(p):
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()


def url(cle, index=0, port=PORT):
    return f"http://{HOTE}:{port}/?arg={cle}&arg={int(index)}"
