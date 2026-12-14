"""Route /visite, vidéos en lecture seule et liste blanche des tests."""
import json
import re
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import cockpit, visite


class TestVisite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.Gestionnaire)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def get(self, chemin, entetes=None):
        with urllib.request.urlopen(urllib.request.Request(self.url + chemin, headers=entetes or {"Host": "127.0.0.1:8765"}), timeout=10) as r:
            return r.status, r.headers, r.read()

    def post(self, corps):
        req = urllib.request.Request(self.url + "/visite/tester", data=corps.encode(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_page_et_themes(self):
        code, _, b = self.get("/visite")
        t = b.decode()
        self.assertEqual(code, 200)
        for th in ("win98", "winxp", "macos", "linuxmint", "void"):
            self.assertIn(f'value="{th}"', t)
        self.assertIn('href="#top"', t)
        self.assertIn("odtheme", self.get("/visite/js/theme.js")[2].decode())
        self.assertEqual(self.get("/visite/css/visite.css")[0], 200)

    def test_cartes_ordre(self):
        cs = json.loads(self.get("/visite/cartes.json")[2])
        self.assertEqual([c["num"] for c in cs], ["01", "02", "03", "04", "05", "06", "07", "P4", "P6", "C"])
        for c in cs[:-1]:
            self.assertIn(c["cle"], visite.LISTE_BLANCHE)
            self.assertTrue(c["essayer"].startswith("/?q="))

    def test_notebooks(self):
        cs = json.loads(self.get("/visite/cartes.json")[2])[:-1]
        for c in cs:
            self.assertTrue(c["notebooks"], c["cle"])
            for n in c["notebooks"]:
                code, h, b = self.get(n["local"])
                self.assertEqual(code, 200)
                self.assertIn("cells", json.loads(b))
                self.assertTrue(n["colab"].endswith(n["local"].rsplit("/", 1)[1]))
                self.assertTrue(n["titre"], n["nom"])
            ordre = [visite.ORDRE_PHASES.index(n["phase"]) for n in c["notebooks"]]
            self.assertEqual(ordre, sorted(ordre))
        self.assertIn("/visite/notebook/process-assistant.ipynb", self.get("/visite")[2].decode())
        with self.assertRaises(urllib.error.HTTPError):
            self.get("/visite/notebook/..%2Fmodeles.ipynb")

    def test_essayer_prerempli(self):
        self.assertIn("/fragment/question?q=hello%20world", self.get("/?q=hello%20world")[2].decode())

    def test_liste_blanche_refuse(self):
        for corps in ("cle=rm%20-rf%20%2F", "cle=", "commande=ls", "cle=brancher%3Bls"):
            code, j = self.post(corps)
            self.assertEqual(code, 400, corps)
            self.assertIn("erreur", j)

    def test_liste_blanche_fixe(self):
        self.assertEqual(set(visite.LISTE_BLANCHE), {c[1] for c in visite.CARTES})
        for cmd in visite.LISTE_BLANCHE.values():
            self.assertIsInstance(cmd, list)

    def test_tester_pass(self):
        code, j = self.post("cle=garde-fous")
        self.assertEqual(code, 200)
        self.assertEqual(j["verdict"], "PASS", j["sortie"])

    def test_videos_p4_p6_complete(self):
        cs = {c["num"]: c for c in visite.cartes()}
        attendu = {"P4": ("/visite/video/08", "brique-08-"), "P6": ("/visite/video/09", "brique-09-"),
                   "C": ("/visite/video/complet", visite.VIDEO_COMPLETE)}
        for num, (url, nom) in attendu.items():
            if not (visite.video_complete() if num == "C" else visite.video(num)):
                self.skipTest("vidéos absentes sur cette machine")
            self.assertIn(url, (cs[num]["video"], cs[num]["ancienne"]))
            code, h, b = self.get(url, {"Range": "bytes=0-99"})
            self.assertEqual((code, len(b)), (206, 100))
        self.assertTrue(visite.video("P4").name.startswith("brique-08-"))
        if not visite.video_phase("3"):
            self.assertEqual(cs["03"]["video"], "/visite/video/03")

    def test_section_videos_phases(self):
        ps = json.loads(self.get("/visite/phases.json")[2])
        self.assertEqual([p["phase"] for p in ps], visite.ORDRE_PHASES + ["complet"])
        for p in ps[:-1]:
            self.assertEqual(p["titre"], visite.titre_phase(p["phase"]))
        self.assertIn('id="phases-videos"', self.get("/visite")[2].decode())
        if not all(p["video"] for p in ps):
            self.skipTest("vidéos des phases absentes sur cette machine")
        for p in ps:
            code, h, b = self.get(p["video"], {"Range": "bytes=0-9"})
            self.assertEqual((code, h["Content-Type"]), (206, "video/mp4"))
        cs = {c["num"]: c for c in visite.cartes()}
        for num, url in {"03": "phase-3", "06": "phase-3b", "P4": "phase-4", "P6": "phase-6", "C": "phases-complet"}.items():
            self.assertEqual(cs[num]["video"], "/visite/video/" + url)
            self.assertTrue(cs[num]["ancienne"], num)
        self.assertIsNone(cs["01"]["ancienne"])
        self.assertTrue(visite.video_phase("3b").name.startswith("phase-03b-"))

    def test_video_phase_absente(self):
        ancien = visite.VIDEOS
        visite.VIDEOS = Path("/nexiste/pas")
        try:
            self.assertIsNone(visite.video_phase("3"))
            self.assertTrue(all(p["video"] is None for p in visite.phases_videos()))
            self.assertIsNone(visite.video_phase("9"))
        finally:
            visite.VIDEOS = ancien

    def test_video_range(self):
        if not visite.video("01"):
            self.skipTest("dossier vidéos absent")
        code, h, b = self.get("/visite/video/01", {"Range": "bytes=0-99"})
        self.assertEqual(code, 206)
        self.assertEqual(len(b), 100)
        self.assertEqual(h["Content-Type"], "video/mp4")
        with self.assertRaises(urllib.error.HTTPError):
            self.get("/visite/video/..")


    # --- Essayer : Terminal avec la commande de la vidéo, posée à l'invite sans exécution ---
    def terminal(self, corps, entetes=None):
        h = {"Host": "127.0.0.1:8765", "Origin": "http://127.0.0.1:8765"}
        h.update(entetes or {})
        req = urllib.request.Request(self.url + "/visite/terminal", data=corps.encode(), method="POST", headers=h)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def setUp(self):
        self.scripts = []
        self._osa = visite.osascript
        visite.osascript = lambda s: self.scripts.append(s) or 0

    def tearDown(self):
        visite.osascript = self._osa

    def test_commandes_table(self):
        cles = {c[1] for c in visite.CARTES} | {"complet"}
        self.assertEqual(set(visite.COMMANDES), cles)
        for cle, cmds in visite.COMMANDES.items():
            self.assertTrue(cmds and all(isinstance(c, str) and c for c in cmds), cle)
        self.assertEqual(visite.COMMANDES["complet"], ["./rejouer.sh tout"])
        self.assertEqual(visite.COMMANDES["explicabilite"], [".venv/bin/python outils/docs_pa.py --verif"])
        self.assertIn("test_export_import", visite.COMMANDES["migration"][0])

    def test_commandes_identiques_journal(self):
        """Chaque commande des cartes 01 à 07 est une ligne « $ » du journal de sa vidéo, dans le même ordre."""
        if not visite.JOURNAUX.is_dir():
            self.skipTest("journaux vidéo absents")
        montage = ("clear", "rm ", "disconnect", "npx", "ffmpeg")
        for num, cle, *_ in visite.CARTES:
            if not num.isdigit() or cle == "cockpit":
                continue
            (j,) = visite.JOURNAUX.glob(f"brique-{num}-*.journal.log")
            lignes = []
            for l in j.read_text(encoding="utf-8", errors="replace").splitlines():
                l = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", l)
                if l.startswith("$ ") and l[2:].strip() and not any(m in l for m in montage):
                    lignes.append(l[2:].strip())
            self.assertEqual(visite.COMMANDES[cle], lignes, cle)

    def test_terminal_ok_sans_execution(self):
        code, j = self.terminal("cle=version&i=1")
        self.assertEqual(code, 200)
        self.assertEqual(j["commande"], visite.COMMANDES["version"][1])
        self.assertIn("print -z", self.scripts[0])
        self.assertIn('tell application "Terminal"', self.scripts[0])
        self.assertIn("activate", self.scripts[0])

    def test_terminal_cle_inconnue_400(self):
        for corps in ("cle=inconnue", "cle=", "cle=version&i=9", "cle=version&i=-1", "commande=ls"):
            code, j = self.terminal(corps)
            self.assertEqual(code, 400, corps)
        self.assertEqual(self.scripts, [])

    def test_terminal_origine_403(self):
        for e in ({"Origin": "http://evil.example"}, {"Host": "evil.example:8765"}, {"Origin": "http://127.0.0.1:9999"}):
            code, j = self.terminal("cle=repondre", e)
            self.assertEqual(code, 403, e)
        self.assertEqual(self.scripts, [])

    def test_cartes_json_host_etranger_refuse(self):
        """cartes.json porte le jeton ttyd : un Host étranger (rebinding DNS) reçoit 403."""
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.get("/visite/cartes.json", {"Host": "evil.example:8765"})
        self.assertEqual(e.exception.code, 403)


if __name__ == "__main__":
    unittest.main()
