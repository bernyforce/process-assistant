"""Terminal intégré à /visite : ttyd sur 127.0.0.1 seulement, lancé et arrêté avec le serveur."""
import atexit
import os
import secrets
import shutil
import socket
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parent.parent
HOTE = "127.0.0.1"
PORT = int(os.environ.get("RAG_TTYD_PORT", "7681"))
TTYD = os.environ.get("RAG_TTYD", shutil.which("ttyd") or "/opt/homebrew/bin/ttyd")
SCRIPT = R / "outils" / "ttyd-shell.sh"
# Chemin de base secret de ttyd (-b /<jeton>) : tiré au démarrage, en mémoire seulement, jamais écrit ni journalisé.
# Une page d'un autre site (même par rebinding DNS, que -O ne bloque pas) ne connaît pas ce chemin.
JETON = None


def commande(port=PORT, jeton=None):
    """Ligne ttyd : écoute 127.0.0.1, chemin de base secret, écriture permise, arguments d'URL passés au script, origine vérifiée."""
    return [TTYD, "-i", HOTE, "-p", str(port), "-b", "/" + (jeton or JETON), "-W", "-a", "-O", "-w", str(R),
            "-t", "fontSize=14", "-t", "rendererType=dom", "-t", "disableLeaveAlert=true", str(SCRIPT)]


def ecoute(port=PORT):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((HOTE, port)) == 0


def demarrer(port=PORT):
    """Lance ttyd si le port est libre. Renvoie le processus, ou None (déjà lancé, ou ttyd absent).
    Sans lancement, JETON reste None et le terminal intégré est indisponible (jamais d'URL sans jeton)."""
    global JETON
    if ecoute(port) or not Path(TTYD).exists():
        return None
    JETON = secrets.token_urlsafe(32)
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


def base(port=PORT):
    """Base de l'URL du terminal avec le jeton, ou None si ttyd n'a pas été lancé par ce serveur."""
    return f"http://{HOTE}:{port}/{JETON}/" if JETON else None


def url(cle, index=0, port=PORT):
    b = base(port)
    return f"{b}?arg={cle}&arg={int(index)}" if b else None
