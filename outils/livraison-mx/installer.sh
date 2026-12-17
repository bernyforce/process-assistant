#!/usr/bin/env bash
# Installe la livraison automatique sur mx, dans le compte utilisateur (aucun root). Usage depuis le dépôt : ssh mx 'bash -s' < outils/livraison-mx/installer.sh
# Attend les fichiers déjà copiés dans ~/deploy-pa/bin (voir README.md).
set -eu
D="$HOME/deploy-pa"
chmod +x "$D/bin/livrer.sh"
mkdir -p "$HOME/.config/systemd/user"
cp "$D/bin/pa-livraison.service" "$D/bin/pa-livraison.timer" "$HOME/.config/systemd/user/"
[ -f "$D/modeles-mx.yaml" ] || cp "$D/bin/modeles-mx.yaml" "$D/modeles-mx.yaml"
systemctl --user daemon-reload
systemctl --user enable --now pa-livraison.timer
systemctl --user list-timers pa-livraison.timer --no-pager
