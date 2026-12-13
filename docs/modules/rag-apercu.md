# Module `rag/apercu.py`

Cockpit : fiches des modèles (/api/modeles), plan du projet (/plan), sources pour apprendre (/apprendre).

Pages d'explication du cockpit : fiches des modèles, plan du projet (/plan), sources pour apprendre (/apprendre).
Tout est relu à chaque affichage : modeles.yaml, docs/carte-des-fichiers.md, la liste des sources et le contrôle des liens.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `coquille` | 44 | - |
| `lexique` | 74 | - |
| `_port` | 80 | - |
| `_taille` | 84 | - |
| `emplacement` | 91 | Cherche le fichier du modèle auprès de son service. Rend {chemin, taille, methode} ; chemin None si non trouvé. |
| `service` | 122 | Nom du service selon ce qu'il répond. Rend (nom, repond). |
| `fiche` | 137 | Partie fixe de la fiche : lue dans modeles.yaml et ROLES, sans appel réseau. |
| `fiche_complete` | 148 | - |
| `fiches` | 156 | - |
| `_go` | 160 | - |
| `fragment_fiches` | 164 | Fiches sans attente : la partie réseau (service, emplacement) se charge ensuite, une fiche à la fois. |
| `fragment_fiche_direct` | 183 | - |
| `carte_fichiers` | 221 | Lit docs/carte-des-fichiers.md et regroupe les lignes par dossier de premier niveau. |
| `_compte` | 236 | - |
| `page_plan` | 243 | - |
| `page_code` | 277 | Fichier de code en lecture seule, seulement s'il est dans la liste CODE_OK. None sinon. |
| `sources` | 286 | Entrées de la liste marquées « vérifié ». Rend une liste de dicts (titre, auteur, annee, url, type, niveau, pourquoi, theme). |
| `controles` | 325 | - |
| `page_apprendre` | 333 | - |
| `get` | 352 | GET des pages d'explication. True si la route est connue. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
