"""Pont sortant Process Assistant -> n8n (webhook HTTP). Aucune écoute entrante n'est ajoutée côté n8n.

Variables d'environnement relues à chaque appel :
- PA_N8N_WEBHOOK : URL du webhook n8n (vide = pont désactivé, comportement inchangé)
- PA_N8N_TIMEOUT : délai en secondes (défaut 5)
"""
import datetime
import json
import os
import urllib.error
import urllib.request


def url_webhook():
    return os.environ.get("PA_N8N_WEBHOOK", "").strip()


def construire_evenement(question, date, plan):
    """Événement lisible par n8n : ce que PA a reçu et produit, sans aucune clé."""
    return {
        "event": "process_assistant.question",
        "event_version": 1,
        "source": "process-assistant",
        "horodatage": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "question": question,
        "date": date,
        "refus": bool(plan.get("refus")),
        "clarification": bool(plan.get("clarification")),
        "etapes": len(plan.get("etapes") or []),
        "sources": [{"fichier": s.get("fichier"), "page": s.get("page")} for s in plan.get("sources") or []],
        "texte": plan.get("texte", ""),
    }


def notifier(question, date, plan, url=None, timeout=None):
    """Poste l'événement au webhook n8n. Ne lève jamais : un n8n coupé ne casse pas la réponse PA."""
    cible = (url if url is not None else url_webhook()).strip()
    if not cible:
        return {"configure": False, "ok": False, "http": None, "execution_id": None, "reponse_n8n": None, "erreur": None}
    corps = json.dumps(construire_evenement(question, date, plan), ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        cible, data=corps, method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    delai = float(timeout if timeout is not None else os.environ.get("PA_N8N_TIMEOUT", "5"))
    try:
        with urllib.request.urlopen(req, timeout=delai) as rep:
            brut = rep.read().decode("utf-8", "replace")
            try:
                donnees = json.loads(brut)
            except ValueError:
                donnees = None
            return {
                "configure": True,
                "ok": 200 <= rep.status < 300,
                "http": rep.status,
                "execution_id": (donnees or {}).get("executionId") if isinstance(donnees, dict) else None,
                "reponse_n8n": donnees,
                "erreur": None,
            }
    except urllib.error.HTTPError as e:
        return {"configure": True, "ok": False, "http": e.code, "execution_id": None, "reponse_n8n": None,
                "erreur": f"HTTP {e.code}"}
    except Exception as e:
        return {"configure": True, "ok": False, "http": None, "execution_id": None, "reponse_n8n": None,
                "erreur": type(e).__name__}
