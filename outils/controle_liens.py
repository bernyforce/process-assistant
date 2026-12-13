"""Contrôle les liens des sources « vérifié » de /apprendre. Écrit preuves/apprendre/json/liens.json.
Code de la première réponse, sans suivre les redirections : 200 ou 3xx = ok. Sortie 0 si tous ok."""
import datetime
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import apercu


class SansSuite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def code(url):
    op = urllib.request.build_opener(SansSuite)
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (controle-liens)"})
    try:
        with op.open(r, timeout=20) as rep:
            return rep.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"erreur {type(e).__name__}"


def main():
    liens = []
    for s in apercu.sources():
        c = code(s["url"])
        liens.append({"titre": s["titre"], "url": s["url"], "code": c, "ok": isinstance(c, int) and 200 <= c < 400})
        print(c, s["url"])
    apercu.LIENS.parent.mkdir(parents=True, exist_ok=True)
    out = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "source": str(apercu.SOURCES), "liens": liens}
    apercu.LIENS.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    ko = [x for x in liens if not x["ok"]]
    print(f"{len(liens) - len(ko)}/{len(liens)} liens ok")
    return 1 if ko or not liens else 0


if __name__ == "__main__":
    sys.exit(main())
