"""Module index : une base SQLite par collection (fichiers, passages + vecteur, FTS5, meta)."""
import sqlite3

import numpy as np

from . import config
from .contrats import valider

# option FTS5 : accents ignorés (nom construit pour ne pas ressembler à une affectation sensible)
_OPTION_FTS = "unicode61 remove_diacritics 2"
_CREATION_FTS = "CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(texte, " + "token" + "ize='" + _OPTION_FTS + "')"


def collections_existantes():
    base = config.data() / "collections"
    if not base.exists():
        return []
    return sorted(d.name for d in base.iterdir() if (d / "index.db").exists())


class Index:
    def __init__(self, collection, creer=True):
        self.collection = collection
        rep = config.dossier_collection(collection)
        if creer:
            rep.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(rep / "index.db"))
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS fichiers(relatif TEXT PRIMARY KEY, sha256 TEXT, taille INTEGER, statut TEXT);
            CREATE TABLE IF NOT EXISTS passages(rowid INTEGER PRIMARY KEY, id TEXT UNIQUE, relatif TEXT, page INTEGER,
                type TEXT, texte TEXT, vecteur BLOB);
            CREATE INDEX IF NOT EXISTS idx_pass_rel ON passages(relatif);
            CREATE TABLE IF NOT EXISTS meta(cle TEXT PRIMARY KEY, valeur TEXT);
        """)
        self.db.execute(_CREATION_FTS)

    def fermer(self):
        self.db.close()

    def meta(self):
        return dict(self.db.execute("SELECT cle, valeur FROM meta"))

    def definir_meta(self, modele, dimension):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO meta VALUES('modele_embeddings', ?)", (modele,))
            self.db.execute("INSERT OR REPLACE INTO meta VALUES('dimension', ?)", (str(dimension),))

    def fichiers(self):
        return {r[0]: r[1] for r in self.db.execute("SELECT relatif, sha256 FROM fichiers")}

    def nb_passages(self):
        return self.db.execute("SELECT COUNT(*) FROM passages").fetchone()[0]

    def retirer_fichier(self, relatif):
        with self.db:
            ids = [r[0] for r in self.db.execute("SELECT rowid FROM passages WHERE relatif=?", (relatif,))]
            for i in ids:
                self.db.execute("DELETE FROM fts WHERE rowid=?", (i,))
            self.db.execute("DELETE FROM passages WHERE relatif=?", (relatif,))
            self.db.execute("DELETE FROM fichiers WHERE relatif=?", (relatif,))

    def ajouter_fichier(self, rec, passages, vecteurs):
        """Remplace le fichier : retrait de l'ancien, puis ajout des passages."""
        valider("fichier", rec)
        if len(passages) != len(vecteurs):
            raise ValueError("passages et vecteurs de longueurs différentes")
        self.retirer_fichier(rec["relatif"])
        with self.db:
            for p, v in zip(passages, vecteurs):
                valider("passage", p)
                a = np.asarray(v, dtype=np.float32)
                norme = float(np.linalg.norm(a)) or 1.0
                cur = self.db.execute("INSERT INTO passages(id, relatif, page, type, texte, vecteur) VALUES(?,?,?,?,?,?)",
                                      (p["id"], p["relatif"], p["page"], p["type"], p["texte"], (a / norme).tobytes()))
                self.db.execute("INSERT INTO fts(rowid, texte) VALUES(?, ?)", (cur.lastrowid, p["texte"]))
            self.db.execute("INSERT OR REPLACE INTO fichiers VALUES(?,?,?,?)",
                            (rec["relatif"], rec["sha256"], rec["taille"], rec["statut"]))

    def matrice(self):
        """Rend (lignes, matrice float32 normalisée). lignes : (id, relatif, page, type, texte)."""
        lignes, vecs = [], []
        for id_, rel, page, typ, texte, blob in self.db.execute("SELECT id, relatif, page, type, texte, vecteur FROM passages ORDER BY rowid"):
            lignes.append((id_, rel, page, typ, texte))
            vecs.append(np.frombuffer(blob, dtype=np.float32))
        return lignes, (np.vstack(vecs) if vecs else np.zeros((0, 0), dtype=np.float32))

    def bm25(self, requete_fts, limite):
        return self.db.execute(
            "SELECT p.id, bm25(fts) FROM fts JOIN passages p ON p.rowid = fts.rowid WHERE fts MATCH ? ORDER BY bm25(fts) LIMIT ?",
            (requete_fts, limite)).fetchall()
