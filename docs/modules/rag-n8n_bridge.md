# Module `rag/n8n_bridge.py`

Fichier du projet.

Pont sortant Process Assistant -> n8n (webhook HTTP). Aucune écoute entrante n'est ajoutée côté n8n.

Variables d'environnement relues à chaque appel :
- PA_N8N_WEBHOOK : URL du webhook n8n (vide = pont désactivé, comportement inchangé)
- PA_N8N_TIMEOUT : délai en secondes (défaut 5)

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `url_webhook` | 14 | - |
| `construire_evenement` | 18 | Événement lisible par n8n : ce que PA a reçu et produit, sans aucune clé. |
| `notifier` | 35 | Poste l'événement au webhook n8n. Ne lève jamais : un n8n coupé ne casse pas la réponse PA. |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
