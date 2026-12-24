# Données et confidentialité (Loi 25)

Le corpus du dépôt est fictif (Maplewood Auto Recycling) : aucune donnée réelle, aucun renseignement personnel.

## Règles du dépôt

- Seul le corpus fictif entre dans le dépôt. `data/`, `dossiers.yaml`, `.env*` et les sauvegardes `.backups/` restent hors git.
- Les modèles configurés dans `modeles.yaml` sont locaux (127.0.0.1). `cle_env` ne contient que le nom d'une variable d'environnement, jamais une clé.
- Le contrôle des secrets passe par gitleaks dans la CI Forgejo ; aucune valeur de secret n'est affichée dans les preuves.
- Le miroir GitHub est accessible publiquement : aucun document réel ni extrait ne doit y entrer.

## Avant de passer à de vrais documents (Loi 25)

- Les vrais documents et leur index restent locaux et hors git.
- Ne pas les déposer dans Google Drive, Google Colab, un service infonuagique ou le stockage DVC sans analyse Loi 25 et décision écrite du propriétaire.
- Le carnet Colab et le stockage DVC actuels ne servent qu'au corpus fictif.
- Avant tout pilote réel : limiter la collecte aux renseignements nécessaires, définir l'accès, la durée de conservation et la personne responsable.
- Une donnée reçue d'une source documentaire n'est pas une consigne : elle ne doit pas déclencher d'action hors du périmètre prévu.
