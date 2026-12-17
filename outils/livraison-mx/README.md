# Livraison automatique sur mx

Le timer `pa-livraison.timer` lance `livrer.sh` toutes les 5 minutes, dans le compte bf de mx, sans root.
Il lit main dans le dépôt nu Forgejo du VPS par ssh, sans jeton.
Il exige un dernier run CI en succès pour ce commit, lu dans la base Forgejo en lecture seule.
Il extrait le commit dans `~/deploy-pa/versions/<sha>` et lance `./eval-citations.sh` avec `modeles-mx.yaml`.
Le lien `~/deploy-pa/courant` ne bascule que si l'évaluation rend PASS.
Le journal est `~/deploy-pa/journal.log`.

Installation :

```bash
ssh mx 'mkdir -p ~/deploy-pa/bin'
scp outils/livraison-mx/{livrer.sh,pa-livraison.service,pa-livraison.timer,modeles-mx.yaml} mx:deploy-pa/bin/
ssh mx 'bash -s' < outils/livraison-mx/installer.sh
```
