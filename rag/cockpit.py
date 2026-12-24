"""Cockpit : question + gestion des modèles par rôle. Bibliothèque standard, HTMX local, 127.0.0.1 seulement."""
import datetime
import html
import json
import signal
import re
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import apercu, client, config, n8n_bridge, recherche, reponse, plan, visite, source, terminal

STATIC = Path(__file__).resolve().parent / "static"
THEMES = [("win98", "🪟 98"), ("winxp", "🐬 XP"), ("macos", "🍎 Mac"), ("linuxmint", "🍃 Mint"), ("void", "🌌 Void")]


# ---------- journal en ajout seul ----------
def fichier_journal():
    return config.data() / "journal-modeles.jsonl"


def journaliser_modele(role, modele, action, qui="cockpit", horodatage=None):
    """Ajoute {horodatage, role, modele, action, qui}. Ne lève jamais."""
    try:
        config.data().mkdir(parents=True, exist_ok=True)
        ligne = {"horodatage": horodatage or datetime.datetime.now().isoformat(timespec="seconds"),
                 "role": role, "modele": modele, "action": action, "qui": qui}
        with open(fichier_journal(), "a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False


def evenements():
    f = fichier_journal()
    if not f.exists():
        return []
    out = []
    for l in f.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out


def actif_le(date_heure):
    """Dernier événement « bascule » par rôle, à la date donnée ou avant (ISO). Rend {role: modele}."""
    res = {}
    for e in sorted(evenements(), key=lambda e: e["horodatage"]):
        if e.get("action") == "bascule" and e["horodatage"] <= date_heure:
            res[e["role"]] = e["modele"]
    return res


# ---------- sondes ----------
def _req(url, corps=None, timeout=5):
    """Rend (code, json|None). Code 0 si le serveur ne répond pas."""
    try:
        data = json.dumps(corps).encode() if corps is not None else None
        r = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if data else {},
                                   method="POST" if data is not None else "GET")
        with urllib.request.urlopen(r, timeout=timeout) as rep:
            brut = rep.read().decode("utf-8", "replace")
            try:
                return rep.status, json.loads(brut)
            except ValueError:
                return rep.status, None
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return 0, None


def _racine_url(b):
    return re.sub(r"/v1/?$", "", b["base_url"].rstrip("/"))


def _port(b):
    return urllib.parse.urlparse(b["base_url"]).port


def type_serveur(b):
    """ollama (route /api/ps), routeur llama-server (POST /models/unload existe) ou simple."""
    racine = _racine_url(b)
    if _req(racine + "/api/ps")[0] == 200:
        return "ollama"
    if _req(racine + "/models/unload", {"model": "__sonde__"})[0] == 400:
        return "routeur"
    return "simple"


def _rss_port(port):
    try:
        pids = subprocess.run(["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"], capture_output=True, text=True, timeout=5).stdout.split()
        if not pids:
            return None
        ko = subprocess.run(["ps", "-o", "rss=", "-p", pids[0]], capture_output=True, text=True, timeout=5).stdout.strip()
        return int(ko) * 1024
    except Exception:
        return None


def etat_role(role, b):
    racine = _racine_url(b)
    typ = type_serveur(b)
    e = {"role": role, "modele": b.get("modele"), "type": typ, "repond": False, "charge": None, "memoire": None,
         "parametres": {k: v for k, v in b.items() if k not in ("modele",)}}
    code, _ = _req(b["base_url"].rstrip("/") + "/models")
    e["repond"] = code == 200 or typ == "ollama"
    if typ == "ollama":
        _, ps = _req(racine + "/api/ps")
        mods = [m for m in (ps or {}).get("models", []) if m.get("name", "").split(":")[0] == b["modele"].split(":")[0]]
        e["charge"] = bool(mods)
        e["memoire"] = sum(m.get("size", 0) for m in mods) or None
    else:
        if typ == "routeur":
            _, lst = _req(b["base_url"].rstrip("/") + "/models")
            for m in (lst or {}).get("data", []):
                if m.get("id") == b["modele"]:
                    e["charge"] = m.get("status", {}).get("value") == "loaded"
        else:
            e["charge"] = e["repond"]
        if _port(b):
            e["memoire"] = _rss_port(_port(b))
    return e


def possibilites(b, typ):
    """{charger: raison|None, decharger: raison|None} ; None = permis, texte = bouton désactivé avec la raison."""
    if typ == "ollama":
        return {"charger": None, "decharger": None}
    if typ == "routeur":  # /models/unload existe ; sans /models/load, le routeur charge à la première requête
        return {"charger": None, "decharger": None}
    raison = "serveur simple (pas de route de gestion) : arrêtez ou relancez le processus à la main"
    return {"charger": raison, "decharger": raison}


def agir(role, action, qui="cockpit"):
    """charger | decharger | redemarrer. Rend (ok, message). Jamais de kill ni de sudo."""
    b = client.bloc(role)
    typ = type_serveur(b)
    poss = possibilites(b, typ)
    racine = _racine_url(b)
    if action == "redemarrer":
        ok1, m1 = agir(role, "decharger", qui)
        ok2, m2 = agir(role, "charger", qui)
        return ok1 and ok2, f"{m1} ; {m2}"
    if action not in ("charger", "decharger"):
        return False, "action inconnue"
    if poss[action]:
        return False, poss[action]
    modele = b["modele"]
    if typ == "ollama":
        corps = {"model": modele, "keep_alive": "5m" if action == "charger" else 0}
        chemin = "/api/embed" if role == "embeddings" else "/api/generate"
        if role == "embeddings":
            corps["input"] = "x"
        code, _ = _req(racine + chemin, corps, timeout=300)
    elif action == "decharger":  # routeur
        code, _ = _req(racine + "/models/unload", {"model": modele}, timeout=120)
    else:  # routeur : requête courte, le routeur charge le modèle à la demande
        code, _ = _req(b["base_url"].rstrip("/") + "/chat/completions",
                       {"model": modele, "messages": [{"role": "user", "content": "ok"}], "max_tokens": 1}, timeout=600)
    ok = code == 200
    journaliser_modele(role, modele, action, qui)
    return ok, f"{action} {modele} : HTTP {code}"


# ---------- bascule ----------
def basculer(role, modele, qui="cockpit"):
    """Change `modele:` du bloc du rôle dans modeles.yaml (commentaires conservés), sauvegarde horodatée avant."""
    modele = modele.strip()
    if not re.fullmatch(r"[\w./:@+-]+", modele):
        raise ValueError("nom de modèle invalide")
    f = config.fichier_modeles()
    if role not in config.modeles():
        raise KeyError(f"rôle inconnu : {role}")
    rep = f.parent / ".backups"
    rep.mkdir(exist_ok=True)
    sauve = rep / f"{f.name}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S-%f}"
    shutil.copy2(f, sauve)
    if sauve.read_bytes() != f.read_bytes():
        raise RuntimeError("sauvegarde non conforme, modification annulée")
    lignes, dans = f.read_text(encoding="utf-8").splitlines(keepends=True), False
    for i, l in enumerate(lignes):
        if re.match(r"^\S.*:\s*$", l):
            dans = l.split(":")[0] == role
        elif dans and re.match(r"^\s+modele:", l):
            lignes[i] = re.sub(r"modele:.*", f"modele: {modele}", l.rstrip("\n")) + "\n"
            break
    else:
        raise RuntimeError("ligne modele introuvable")
    f.write_text("".join(lignes), encoding="utf-8")
    if config.modeles()[role]["modele"] != modele:
        shutil.copy2(sauve, f)
        raise RuntimeError("écriture non conforme, original restauré")
    journaliser_modele(role, modele, "bascule", qui)
    return str(sauve)


# ---------- pages ----------
CSS = """
:root,[data-theme=macos]{--bg:#f5f5f7;--fg:#1d1d1f;--card:#fff;--ac:#0071e3;--bd:#d2d2d7;--f:-apple-system,sans-serif;--r:10px;--lk:#0058b8}
[data-theme=win98]{--bg:#008080;--fg:#000;--card:#c0c0c0;--ac:#000080;--bd:#808080;--f:Tahoma,Arial,sans-serif;--r:0;--lk:#ffffff}
[data-theme=winxp]{--bg:#3a6ea5;--fg:#000;--card:#ece9d8;--ac:#0b58d0;--bd:#7a96df;--f:Tahoma,Verdana,sans-serif;--r:6px;--lk:#ffffff}
[data-theme=linuxmint]{--bg:#e8e8e8;--fg:#2e3436;--card:#fafafa;--ac:#6ba26b;--bd:#c4c4c4;--f:Ubuntu,sans-serif;--r:6px;--lk:#1d5c1d}
[data-theme=void]{--bg:#0d1117;--fg:#e6edf3;--card:#161b22;--ac:#58a6ff;--bd:#30363d;--f:system-ui,sans-serif;--r:8px;--lk:#79b8ff}
a{color:var(--lk)}
body{background:var(--bg);color:var(--fg);font-family:var(--f);margin:0;padding:1rem;line-height:1.5}
main{max-width:60rem;margin:auto}.card{background:var(--card);border:1px solid var(--bd);border-radius:var(--r);padding:1rem;margin:.8rem 0}
button,input,select{font:inherit;padding:.35rem .7rem;border:1px solid var(--bd);border-radius:var(--r);background:var(--card);color:var(--fg)}
button{cursor:pointer}button:disabled{opacity:.5;cursor:not-allowed}button.on{background:var(--ac);color:#fff}
.theme-selector{font:inherit;font-size:1rem;padding:.3rem .5rem;margin-bottom:12px;max-width:100%;border:1px solid currentColor;border-radius:4px;cursor:pointer}nav{display:flex;gap:.4rem;flex-wrap:wrap;margin:.5rem 0}.ok{color:#2a9d3f}.ko{color:#d1342f}
table{border-collapse:collapse;width:100%;table-layout:fixed}td,th{overflow-wrap:anywhere;border-bottom:1px solid var(--bd);padding:.3rem;text-align:left;vertical-align:top}small{opacity:.75}
"""

JS = """
(function(){var t='macos';try{t=localStorage.getItem('odtheme')||'macos'}catch(e){}
document.documentElement.setAttribute('data-theme',t);
window.setTheme=function(n){document.documentElement.setAttribute('data-theme',n);try{localStorage.setItem('odtheme',n)}catch(e){}
var s=document.querySelector('select.theme-selector');if(s)s.value=n};
document.addEventListener('DOMContentLoaded',function(){setTheme(document.documentElement.getAttribute('data-theme'))});})();
"""


def page(q="", onglet=""):
    """Page HTML du cockpit : sélecteur de thème, onglets Question et Modèles chargés par HTMX.
    `q` pré-remplit la question (lien « Essayer » de la visite)."""
    th = "".join(f'<option value="{k}">{v}</option>' for k, v in THEMES)
    depart = "/fragment/modeles" if onglet == "modeles" else "/fragment/question" + ("?q=" + urllib.parse.quote(q) if q else "")
    return f"""<!doctype html><html lang="fr" data-theme="macos"><head><meta charset="utf-8"><title>Cockpit RAG</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style><script>{JS}</script>
<script src="/static/htmx.min.js"></script></head><body id="top"><main>
<h1>Cockpit RAG</h1><select class="theme-selector" aria-label="Thème" onchange="setTheme(this.value)">{th}</select>
<nav><button hx-get="/fragment/question" hx-target="#contenu">Question</button>
<button hx-get="/fragment/modeles" hx-target="#contenu">Modèles</button> <a href="/plan">Plan du projet</a>
<a href="/apprendre">Pour aller plus loin</a> <a href="/visite">Visite guidée</a></nav>
<div id="contenu" hx-get="{depart}" hx-trigger="load"></div>
<p><a href="#top">Retour en haut</a></p></main></body></html>"""


def fragment_question(q=""):
    corps = ""
    if q:
        try:
            reg = config.reglages()
            rep = plan.planifier(q, reg)
            src = "".join(f"<li>[{s['n']}] {source.lien(s['fichier'], s['page'])}</li>" for s in rep["sources"])
            corps = f"<div class='card'><h2>Plan ({html.escape(rep['date'])})</h2><p style='white-space:pre-line'>{html.escape(rep['texte'])}</p><h3>Sources</h3><ul>{src or '<li>aucune</li>'}</ul></div>"
            if rep.get("clarification"):  # un clic repose la même question avec la province ajoutée
                corps += "<div class='card'>" + " ".join(
                    f"<button hx-get='/fragment/question?q={urllib.parse.quote(q + ' (' + pr + ')')}' hx-target='#contenu'>{pr}</button>"
                    for pr in ("Québec", "Ontario")) + "</div>"
        except Exception as e:
            corps = f"<div class='card'><b>Erreur :</b> {html.escape(str(e))}</div>"
    return (f"<form hx-get='/fragment/question' hx-target='#contenu'><input name='q' value=\"{html.escape(q, quote=True)}\" "
            f"style='width:75%' autofocus placeholder='Votre question'> <button>Demander</button></form>{corps}")


def fragment_modeles(message=""):
    cartes = [f"<p class='card'>{html.escape(message)}</p>"] if message else []
    for role, b in config.modeles().items():
        e = etat_role(role, b)
        p = possibilites(b, e["type"])
        mem = f"{e['memoire'] / 1e9:.2f} Go" if e["memoire"] else "inconnue"
        etat = "<span class='ok'>répond</span>" if e["repond"] else "<span class='ko'>ne répond pas</span>"
        charge = {True: "chargé", False: "non chargé", None: "?"}[e["charge"]]
        params = "".join(f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(str(v))}</td></tr>" for k, v in e["parametres"].items())
        boutons = ""
        for act, lib in (("charger", "Charger"), ("decharger", "Décharger"), ("redemarrer", "Redémarrer")):
            raison = p["charger"] if act != "decharger" else p["decharger"]
            dis = f" disabled title=\"{html.escape(raison, quote=True)}\"" if raison else ""
            boutons += f"<button hx-post='/action' hx-vals='{{\"role\":\"{role}\",\"action\":\"{act}\"}}' hx-target='#contenu'{dis}>{lib}</button> "
        note = f"<small>{html.escape(p['charger'])}</small>" if p["charger"] else ""
        cartes.append(
            f"<div class='card'><h3>{html.escape(role)} : {html.escape(str(e['modele']))}</h3>"
            f"<p>État : {etat} | {charge} | mémoire : {mem} | serveur : {e['type']}</p><table>{params}</table><p>{boutons}</p>{note}"
            f"<form hx-post='/bascule' hx-target='#contenu'><input type='hidden' name='role' value='{html.escape(role, quote=True)}'>"
            f"<input name='modele' placeholder='nouveau modèle' required> <button>Basculer</button></form></div>")
    cartes.append("<form hx-get='/fragment/actif' hx-target='#actif'><label>Modèles actifs le (AAAA-MM-JJTHH:MM:SS) "
                  "<input name='date' placeholder='2026-12-10T12:00:00'></label> <button>Voir</button></form><div id='actif'></div>")
    return "".join(cartes)


def fragment_actif(date):
    r = actif_le(date)
    return "<ul>" + "".join(f"<li>{html.escape(k)} : {html.escape(v)}</li>" for k, v in r.items()) + "</ul>" if r else "<p>aucune bascule avant cette date</p>"


class Gestionnaire(BaseHTTPRequestHandler):
    def _rendre(self, texte, code=200, type_="text/html; charset=utf-8"):
        octets = texte if isinstance(texte, bytes) else texte.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(octets)))
        self.end_headers()
        self.wfile.write(octets)

    def _repondre_json(self, obj, code=200):
        return self._rendre(json.dumps(obj, ensure_ascii=False), code, "application/json; charset=utf-8")

    def _api_ask(self, brut):
        try:
            corps = json.loads(brut.decode("utf-8") or "{}")
        except Exception:
            return self._repondre_json({"ok": False, "erreur": "JSON invalide"}, 400)
        if not isinstance(corps, dict):
            return self._repondre_json({"ok": False, "erreur": "objet JSON attendu"}, 400)
        question = str(corps.get("question") or "").strip()
        if not question:
            return self._repondre_json({"ok": False, "erreur": "question requise"}, 400)
        date = corps.get("date")
        date = str(date).strip() if date not in (None, "") else None
        try:
            rep = plan.planifier(question, config.reglages(), date)
        except Exception as e:
            return self._repondre_json({"ok": False, "erreur": type(e).__name__}, 500)
        n8n = n8n_bridge.notifier(question, date, rep)
        return self._repondre_json({"ok": True, "service": "process-assistant", "question": question,
                                    "date": date, "plan": rep, "n8n": n8n})

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        p = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        try:
            if u.path == "/api/v1/health":
                return self._repondre_json({"ok": True, "service": "process-assistant",
                                            "n8n_webhook_configure": bool(n8n_bridge.url_webhook())})
            if u.path == "/":
                return self._rendre(page(p.get("q", "").strip(), p.get("onglet", "")))
            if source.get(self, u, p):
                return
            if u.path.startswith("/visite") and visite.get(self, u.path):
                return
            if u.path == "/static/htmx.min.js":
                return self._rendre((STATIC / "htmx.min.js").read_bytes(), type_="application/javascript")
            if u.path == "/fragment/question":
                return self._rendre(fragment_question(p.get("q", "").strip()))
            if u.path == "/fragment/modeles":  # fiches tout de suite, gestion (sondes lentes) ensuite
                return self._rendre(apercu.fragment_fiches() + "<h2>Gestion</h2><div hx-get='/fragment/gestion' "
                                    "hx-trigger='load'>Chargement de l'état…</div>")
            if u.path == "/fragment/gestion":
                return self._rendre(fragment_modeles())
            if apercu.get(self, u, p):
                return
            if u.path == "/fragment/actif":
                return self._rendre(fragment_actif(p.get("date", "").strip()))
            if u.path == "/etat.json":
                return self._rendre(json.dumps([etat_role(r, b) for r, b in config.modeles().items()], default=str), type_="application/json")
        except Exception as e:
            return self._rendre(f"<p>Erreur : {html.escape(str(e))}</p>", 500)
        self._rendre("introuvable", 404, "text/plain")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        brut = self.rfile.read(n) if n else b""
        if self.path == "/api/v1/ask":
            return self._api_ask(brut)
        p = {k: v[0] for k, v in urllib.parse.parse_qs(brut.decode("utf-8")).items()}
        try:
            if visite.post(self, self.path, p) or source.post(self, self.path, p):
                return
            if self.path == "/action":
                ok, msg = agir(p["role"], p["action"])
                return self._rendre(fragment_modeles(("OK : " if ok else "Échec : ") + msg))
            if self.path == "/bascule":
                basculer(p["role"], p["modele"])
                return self._rendre(fragment_modeles(f"Bascule de {p['role']} vers {p['modele']} écrite."))
        except Exception as e:
            return self._rendre(fragment_modeles(f"Erreur : {e}"))
        self._rendre("introuvable", 404, "text/plain")

    def log_message(self, *a):
        pass


def servir(port=8765):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Gestionnaire)
    tty = terminal.demarrer()
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))  # launchd arrête par SIGTERM
    print(f"Cockpit RAG sur http://127.0.0.1:{port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        terminal.arreter(tty)
