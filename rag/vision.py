"""Module vision : image -> {texte, description, modele}. Tesseract d'abord (CPU), modèle de vision si activé."""
import base64
import mimetypes
import subprocess

from . import client, config
from .contrats import valider


def ocr(chemin_image, langues):
    r = subprocess.run(["tesseract", str(chemin_image), "-", "-l", langues], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError("tesseract: " + r.stderr.strip()[:200])
    return r.stdout.strip()


def _analyser(chemin_image, avec_texte):
    mime = mimetypes.guess_type(str(chemin_image))[0] or "image/png"
    with open(chemin_image, "rb") as f:
        url = f"data:{mime};base64," + base64.b64encode(f.read()).decode()
    consigne = "Décris l'image en français en deux ou trois phrases (schéma, tableau, photo, capture d'écran, éléments clés)."
    if avec_texte:
        consigne += " Recopie aussi tout le texte lisible. Réponds exactement sous la forme :\nTEXTE: <texte recopié>\nDESCRIPTION: <description>"
    msg = [{"role": "user", "content": [{"type": "text", "text": consigne}, {"type": "image_url", "image_url": {"url": url}}]}]
    opts = {"temperature": 0}
    if client.bloc("vision").get("fournisseur") == "local":
        opts["chat_template_kwargs"] = {"enable_thinking": False}
    rep = client.chat("vision", msg, **opts).strip()
    if not avec_texte:
        return "", rep
    texte, desc = "", rep
    if "DESCRIPTION:" in rep:
        avant, desc = rep.split("DESCRIPTION:", 1)
        texte = avant.replace("TEXTE:", "", 1).strip()
    return texte, desc.strip()


def lire(chemin_image, reglages):
    """Rend {texte, description, modele}. Un échec du modèle garde l'OCR et note l'erreur dans le journal."""
    texte, desc, modele, ocr_texte = "", "", "tesseract", None
    try:
        texte = ocr(chemin_image, reglages["tesseract_langues"])
    except Exception as e:
        config.journaliser(chemin_image, f"ocr: {e}")
    b = config.modeles().get("vision") or {}
    if b.get("actif"):
        try:
            toujours = bool(reglages.get("vision_toujours", False))
            avec_texte = toujours or len(texte) < reglages["vision_si_ocr_moins_de"]
            t2, desc = _analyser(chemin_image, avec_texte)
            if toujours:
                ocr_texte, texte = texte, t2
            elif avec_texte and t2:
                texte = t2
            modele = b["modele"]
        except Exception as e:
            config.journaliser(chemin_image, f"vision: {e}")
    res = {"texte": texte, "description": desc, "modele": modele}
    if ocr_texte is not None:
        res["ocr"] = ocr_texte
    return valider("vision", res)


def unite_texte(v):
    """Texte d'unité au format imposé. Avec vision_toujours, l'OCR et le texte du modèle sont gardés tous deux."""
    if "ocr" in v:
        return f"[OCR] {v['ocr']}\n[Texte lu par le modèle] {v['texte']}\n[Description] {v['description']}"
    return f"[Texte lu dans l'image] {v['texte']}\n[Description] {v['description']}"
