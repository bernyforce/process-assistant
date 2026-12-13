"""Module découpage : unités -> passages {id, relatif, page, type, texte}."""
import hashlib

from .contrats import valider


def _morceaux(texte, taille, chev):
    texte = texte.strip()
    n, debut, sortie = len(texte), 0, []
    while debut < n:
        fin = min(debut + taille, n)
        if fin < n:
            zone = texte[debut + taille // 2:fin]
            coupe = max(zone.rfind("\n"), zone.rfind(" "))
            if coupe >= 0:
                fin = debut + taille // 2 + coupe + 1
        m = texte[debut:fin].strip()
        if m:
            sortie.append(m)
        if fin >= n:
            break
        debut = max(fin - chev, debut + 1)
    return sortie


def decouper(unites, reglages):
    """Coupe chaque page en passages d'environ decoupage_taille caractères, avec chevauchement.
    Chaque passage commence par « [fichier, page n] » : la source voyage avec le texte jusqu'au modèle."""
    taille, chev = reglages["decoupage_taille"], reglages["decoupage_chevauchement"]
    passages, compteur = [], {}
    for u in unites:
        valider("unite", u)
        cle = hashlib.sha1(u["relatif"].encode("utf-8")).hexdigest()[:10]
        for m in _morceaux(u["texte"], taille, chev):
            i = compteur.get(cle, 0)
            compteur[cle] = i + 1
            passages.append(valider("passage", {
                "id": f"{cle}-{u['page']}-{i}", "relatif": u["relatif"], "page": u["page"], "type": u["type"],
                "texte": f"[{u['relatif']}, page {u['page']}]\n{m}"}))
    return passages
