# Colab, clonage du dépôt privé en ÉCHEC (2026-12-10, 10h02)

- Le carnet s'ouvre dans Colab depuis main, sur un runtime T4.
- La cellule 1 dit que le secret Colab manque (SecretNotFoundError), puis que le clonage a échoué.
- La cellule 2 s'arrête (CalledProcessError), car le dossier du dépôt n'existe pas.
- Le dépôt reste privé : je n'ai pas changé sa visibilité.
- Pour débloquer : créer un jeton GitHub en lecture seule limité au dépôt, puis l'ajouter dans les Secrets Colab sous le nom prévu par le carnet.
- Capture : clonage-echec-2026-12-10.jpg
