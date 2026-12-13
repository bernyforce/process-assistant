"""Génère le corpus SharePoint 100 % fictif (entreprise inventée « Maplewood Auto Recycling »).
Usage : .venv/bin/python outils/gen_corpus.py [dossier]   (défaut : corpus-fictif/SharePoint)
Dépendances : python-docx, pillow, soffice (LibreOffice) pour Word -> PDF."""
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.text import WD_BREAK
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RACINE = Path(__file__).resolve().parent.parent
FICTIF = "FICTIONAL DOCUMENT / DOCUMENT FICTIF - Maplewood Auto Recycling (invented company)"

# Chaque document : (dossier, nom, format, titre, en-tête de version, pages = listes de lignes)
DOCS = [
    ("RH-HR", "HR-ONB-001 Employee Onboarding Procedure", "pdf",
     "HR-ONB-001 Employee Onboarding Procedure", "System: Both | Effective: 2025-01-01 | Owner: HR Manager", [
         ["Purpose: give every new employee the same first steps on every site.",
          "Before day one:",
          "Step 1. The hiring manager sends the welcome email 5 business days before the start date.",
          "Step 2. HR creates the employee file in the HR portal with form HR-F01.",
          "Step 3. The manager requests the badge and computer accounts from IT with form IT-F07."],
         ["Day one:",
          "Step 4. Greet the new employee at reception at 8:00.",
          "Step 5. Collect tax forms. Varies by province: Quebec employees fill TP-1015.3-V and TD1; Ontario employees fill TD1 and TD1ON.",
          "Step 6. The Yard Safety Lead gives a 2-hour safety orientation; the employee signs form SAF-F02.",
          "Step 7. Issue personal protective equipment; the steel-toe boot allowance is 150 dollars."],
         ["First 90 days:",
          "Step 8. Assign a buddy from the same team for the first two weeks.",
          "Step 9. The manager holds a 30-day check-in and records it in the HR portal.",
          "Step 10. Probation ends at 90 days; the site manager approves form HR-F09."]]),
    ("RH-HR", "RH-ACC-101 Accueil employe saisonnier", "docx",
     "RH-ACC-101 Procédure d'accueil d'un employé saisonnier", "Système : Les deux | En vigueur : 2025-03-01 | Responsable : Ressources humaines", [
         ["Étape 1. Le gérant de site confirme la date d'arrivée par courriel 3 jours ouvrables avant.",
          "Étape 2. L'employé saisonnier signe le contrat saisonnier RH-F12 le premier jour.",
          "Étape 3. Formation sécurité de cour abrégée de 1 heure avec le chef de cour.",
          "Étape 4. Remise des gants et de la veste haute visibilité ; les bottes restent à la charge de l'employé.",
          "Étape 5. Fin de saison : remise du badge et entrevue de départ avec le formulaire RH-F14."]]),
    ("Securite-Yard", "YRD-SAF-002 Yard Safety Procedure", "docx",
     "YRD-SAF-002 Yard Safety Procedure", "System: Both | Effective: 2025-01-01 | Owner: Yard Safety Lead", [
         ["Step 1. Wear steel-toe boots, safety glasses and a high-visibility vest at all times in the yard.",
          "Step 2. Walk only on the painted green pedestrian lanes.",
          "Step 3. Place vehicles on wheel stands rated 3 tonnes; never work under a vehicle held only by a jack.",
          "Step 4. Forklift speed in the yard is limited to 8 km/h.",
          "Step 5. Report any incident or near miss to the Yard Safety Lead within 24 hours with form SAF-F05."]]),
    ("Securite-Yard", "COUR-SEC-102 Vidange des fluides", "pdf",
     "COUR-SEC-102 Sécurité de cour : vidange des fluides", "Système : Les deux | En vigueur : 2025-06-01 | Responsable : Chef de cour", [
         ["Étape 1. Porter des gants en nitrile et des lunettes de protection.",
          "Étape 2. Vidanger l'essence dans le bac rouge.",
          "Étape 3. Vidanger l'antigel dans le bac vert.",
          "Étape 4. Vidanger l'huile moteur dans le bac noir."],
         ["En cas de déversement :",
          "Étape 5. Couvrir avec la trousse absorbante jaune.",
          "Étape 6. Aviser le chef de cour et remplir le formulaire ENV-F03 dans les 2 heures.",
          "Étape 7. Au-delà de 20 litres, appeler la ligne Urgence-Environnement."]]),
    ("Caisse-POS", "POS-CSH-003 Cash Closing Odoo", "pdf",
     "POS-CSH-003 Cash Register Closing (Odoo)", "System: Odoo | Effective: 2025-01-01 to 2027-03-31 | Owner: Finance", [
         ["Step 1. In Odoo Point of Sale, click Close Session.",
          "Step 2. Count the cash drawer; a float of 200 dollars stays in the drawer.",
          "Step 3. Enter the counted amount in the Odoo Cash Control window."],
         ["Step 4. A difference over 10 dollars needs manager sign-off on form CSH-F02.",
          "Step 5. Seal the deposit bag and write it in the safe log."]]),
    ("Caisse-POS", "POS-CSH-004 Cash Closing NKS", "pdf",
     "POS-CSH-004 Cash Register Closing (NKS)", "System: NKS | Effective: 2027-04-01 | Owner: Finance", [
         ["Step 1. In NKS, open the End of Day tile.",
          "Step 2. Count the cash drawer; a float of 250 dollars stays in the drawer.",
          "Step 3. NKS calculates the variance automatically."],
         ["Step 4. A variance over 5 dollars needs the manager PIN approval in NKS.",
          "Step 5. Scan the barcode of the deposit bag before placing it in the safe."]]),
    ("Caisse-POS", "CAISSE-103 Remboursement client", "jpg",
     "CAISSE-103 Remboursement client", "Système : Les deux | En vigueur : 2025-01-01 | Responsable : Finances", [
         ["Étape 1. Le client présente le reçu ; remboursement dans les 30 jours.",
          "Étape 2. Les pièces électriques ne sont pas remboursables.",
          "Étape 3. Rembourser sur le mode de paiement d'origine.",
          "Étape 4. Au-delà de 100 dollars, approbation du gérant requise."]]),
    ("Securite-Yard", "YRD-SAF-005 Battery Handling", "pdf-scan",
     "YRD-SAF-005 Battery Handling", "System: Both | Effective: 2025-01-01 | Owner: Yard Safety Lead", [
         ["Step 1. Wear a face shield and acid-resistant gloves.",
          "Step 2. Store batteries upright on plastic pallets, at most 3 high.",
          "Step 3. Neutralize an acid spill with baking soda."]]),
    ("Achats-Buying", "ACH-104 Buying a Vehicle from a Customer", "docx",
     "ACH-104 Buying a Vehicle from a Customer", "System: Both | Effective: 2025-01-01 | Owner: Purchasing Manager", [
         ["Step 1. The customer shows a valid government photo ID and the vehicle ownership papers.",
          "Step 2. If the customer has no ID, do not buy the vehicle and record the refusal in the purchase log.",
          "Step 3. Register the transfer. Varies by province: in Quebec record the transfer with SAAQ; in Ontario use ServiceOntario.",
          "Step 4. Pay by cheque when the price is over 5000 dollars; cash is allowed up to 5000 dollars."]]),
]


def _docx(titre, entete, pages, chemin):
    d = docx.Document()
    d.add_heading(titre, 1)
    d.add_paragraph(entete)
    d.add_paragraph(FICTIF)
    for i, lignes in enumerate(pages):
        for l in lignes:
            d.add_paragraph(l)
        if i < len(pages) - 1:
            d.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    d.save(chemin)


def _police(taille):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, taille)
    return ImageFont.load_default()


def _scan(titre, entete, lignes, graine):
    """Page « scannée » : texte sur fond gris, points de bruit, légère rotation et flou."""
    rnd = random.Random(graine)
    img = Image.new("L", (1700, 2200), 245)
    dr = ImageDraw.Draw(img)
    y = 120
    dr.text((100, y), titre, font=_police(46), fill=0)
    y += 90
    for l in [entete, FICTIF, ""] + lignes:
        ligne = ""
        for m in l.split() + [None]:
            if m is None or len(ligne) + len(m) > 60:
                dr.text((100, y), ligne, font=_police(34), fill=20)
                y += 52
                ligne = ""
            if m:
                ligne += m + " "
        y += 20
    for _ in range(3000):
        dr.point((rnd.randrange(1700), rnd.randrange(2200)), fill=rnd.randrange(150, 230))
    return img.rotate(0.7, fillcolor=245).filter(ImageFilter.GaussianBlur(0.6))


def main():
    """Fabrique les 9 documents fictifs dans le dossier demandé (efface d'abord ce dossier).
    Word direct, PDF via LibreOffice, scan = image bruitée pour forcer l'OCR."""
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else RACINE / "corpus-fictif" / "SharePoint")
    if sortie.exists():
        shutil.rmtree(sortie)
    for k, (dossier, nom, fmt, titre, entete, pages) in enumerate(DOCS):
        d = sortie / dossier
        d.mkdir(parents=True, exist_ok=True)
        if fmt == "docx":
            _docx(titre, entete, pages, d / f"{nom}.docx")
        elif fmt == "pdf":
            with tempfile.TemporaryDirectory() as t:
                _docx(titre, entete, pages, Path(t) / f"{nom}.docx")
                subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(d), str(Path(t) / f"{nom}.docx")],
                               check=True, capture_output=True)
        elif fmt == "jpg":
            _scan(titre, entete, pages[0], k).convert("RGB").save(d / f"{nom}.jpg", quality=85)
        elif fmt == "pdf-scan":
            _scan(titre, entete, pages[0], k).convert("RGB").save(d / f"{nom}.pdf", resolution=200)
    n = sum(1 for f in sortie.rglob("*") if f.is_file())
    print(f"PASS {n} fichiers dans {sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
