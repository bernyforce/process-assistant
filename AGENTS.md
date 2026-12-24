# Consignes pour les agents

- Pour rejouer le projet pas à pas : `REJOUER.md`. Commande rapide : `./rejouer.sh tout`.
- Plan et phases : `00-DIRECTION/phase-0-task.md` et `00-DIRECTION/PLAN-AMELIORATION.md`. Documentation : `docs/index.md` (MD et HTML).
- Pour chaque phase N : mandat `00-DIRECTION/phase-N-task.md`, rapport `phase-N-report.md`, verdict `phase-N-verdict.md`. Les chiffres officiels sont dans les verdicts.
- Rôles séparés : le planificateur-vérificateur écrit les task et les verdicts, l'exécutant applique et écrit le report. Un exécutant ne valide jamais son travail.
- Preuves : tout chiffre vient d'un fichier de `preuves/`, jamais de la mémoire. Un PASS demande une commande rejouée avec code de sortie.
- Aucun secret dans le dépôt : `modeles.yaml` ne porte que le NOM de la variable d'environnement (`cle_env`). Scan : `gitleaks detect --source . --redact --config outils/gitleaks.toml`.
- Sauvegarde avant toute modification d'un fichier existant, signature début et fin dans l'agent-ledger, pas de push sans ordre.
- Interdits : écrire dans le corpus, modifier un verdict ou le jeu d'or (`preuves/phase-0/jeu-or.csv`).

## Passerelle
Au début, lire ~/passerelle-projets/projets/process-assistant.md. À la fin, la mettre à jour puis lancer ~/passerelle-projets/sync.sh push.
