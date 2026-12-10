"""Module extraction : fichier -> unités {relatif, page, type, texte}."""
import subprocess
import tempfile
from pathlib import Path

from . import vision
from .contrats import valider


def _u(relatif, page, type_, texte):
    return valider("unite", {"relatif": relatif, "page": page, "type": type_, "texte": texte})


def _unite_image(relatif, page, img, reglages):
    v = vision.lire(img, reglages)
    if not v["texte"].strip() and not v["description"].strip():
        return None
    return _u(relatif, page, "image", vision.unite_texte(v))


def extraire(chemin, relatif, reglages):
    """Rend la liste des unités du fichier. Lève une exception si le fichier est illisible."""
    p = Path(chemin)
    ext = p.suffix.lower()
    unites = []
    if ext in (".txt", ".md"):
        t = p.read_text(encoding="utf-8", errors="replace")
        if t.strip():
            unites.append(_u(relatif, 1, "texte", t))
    elif ext == ".pdf":
        unites = _pdf(p, relatif, reglages)
    elif ext == ".docx":
        unites = _docx(p, relatif)
    elif ext == ".pptx":
        unites = _pptx(p, relatif)
    elif ext in (".png", ".jpg", ".jpeg"):
        u = _unite_image(relatif, 1, p, reglages)
        if u:
            unites.append(u)
    else:
        raise ValueError(f"extension non gérée: {ext}")
    return unites


def _pdf(p, relatif, reglages):
    from pypdf import PdfReader
    lecteur = PdfReader(str(p))
    unites = []
    minimum = reglages["pdf_page_min_caracteres"]
    for n, page in enumerate(lecteur.pages, start=1):
        t = (page.extract_text() or "").strip()
        if len(t) >= minimum:
            unites.append(_u(relatif, n, "texte", t))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(["pdftoppm", "-f", str(n), "-l", str(n), "-r", "150", "-png", str(p), str(Path(tmp) / "p")],
                               capture_output=True, text=True, timeout=300)
            images = sorted(Path(tmp).glob("p*.png"))
            if r.returncode != 0 or not images:
                raise RuntimeError(f"pdftoppm page {n}: {r.stderr.strip()[:200]}")
            u = _unite_image(relatif, n, images[0], reglages)
        if u:
            unites.append(u)
        elif t:
            unites.append(_u(relatif, n, "texte", t))
    return unites


def _docx(p, relatif):
    import docx
    d = docx.Document(str(p))
    lignes = [par.text for par in d.paragraphs if par.text.strip()]
    for tab in d.tables:
        for lig in tab.rows:
            cellules = [c.text.strip() for c in lig.cells if c.text.strip()]
            if cellules:
                lignes.append(" | ".join(cellules))
    t = "\n".join(lignes)
    return [_u(relatif, 1, "texte", t)] if t.strip() else []


def _pptx(p, relatif):
    from pptx import Presentation
    unites = []
    for n, s in enumerate(Presentation(str(p)).slides, start=1):
        morceaux = []
        for forme in s.shapes:
            if forme.has_text_frame and forme.text_frame.text.strip():
                morceaux.append(forme.text_frame.text.strip())
            if getattr(forme, "has_table", False) and forme.has_table:
                for lig in forme.table.rows:
                    morceaux.append(" | ".join(c.text.strip() for c in lig.cells if c.text.strip()))
        if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip():
            morceaux.append(s.notes_slide.notes_text_frame.text.strip())
        t = "\n".join(m for m in morceaux if m)
        if t.strip():
            unites.append(_u(relatif, n, "texte", t))
    return unites
