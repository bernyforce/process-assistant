#!/usr/bin/env bash
# Livraison automatique de Process Assistant sur mx. Lancé par le timer systemd utilisateur pa-livraison.timer.
# 1. Lit main dans le dépôt nu Forgejo du VPS par ssh (lecture seule, aucun jeton).
# 2. Si main a avancé : lit le statut du dernier run CI de ce commit dans la base Forgejo (sqlite en lecture seule).
# 3. CI en succès : extrait le commit dans versions/<sha>, lance ./eval-citations.sh, bascule le lien courant seulement si PASS.
# Sinon la version précédente reste en place et le journal le dit. Rien n'est écrit hors de $PA_DEPLOY.
set -u
D="${PA_DEPLOY:-$HOME/deploy-pa}"
VPS="${PA_VPS:-vps1}"
SRC="$VPS:/opt/forgejo/data/git/repositories/bernard/process-assistant.git"
DB="/opt/forgejo/data/gitea/gitea.db"
UV="${PA_UV:-$HOME/.local/bin/uv}"
J="$D/journal.log"
mkdir -p "$D/versions" "$D/echecs"
log() { echo "$(date -Is) $*" >> "$J"; }
exec 9>"$D/.verrou"; flock -n 9 || exit 0

[ -d "$D/depot.git" ] || git init -q --bare "$D/depot.git"
git --git-dir="$D/depot.git" fetch -q "$SRC" +refs/heads/main:refs/heads/main 2>>"$J" || { log "ECHEC lecture de main sur $VPS"; exit 1; }
SHA=$(git --git-dir="$D/depot.git" rev-parse main)
ACTUEL=$(basename "$(readlink "$D/courant" 2>/dev/null)" 2>/dev/null)
[ "$ACTUEL" = "$SHA" ] && exit 0
[ -f "$D/echecs/$SHA" ] && exit 0

ST=$(ssh -o BatchMode=yes "$VPS" "sqlite3 'file:$DB?mode=ro' \"select r.status from action_run r join repository p on p.id=r.repo_id where p.name='process-assistant' and r.commit_sha='$SHA' order by r.id desc limit 1\"" 2>>"$J")
if [ "$ST" != "1" ]; then
  ETAT="$SHA statut=${ST:-absent}"
  [ "$(cat "$D/.attente" 2>/dev/null)" = "$ETAT" ] || log "ATTENTE CI $ETAT (1 = succès exigé)"
  echo "$ETAT" > "$D/.attente"
  case "$ST" in 2|3|4) touch "$D/echecs/$SHA"; log "CI non verte pour $SHA : pas de livraison, courant reste ${ACTUEL:-aucun}";; esac
  exit 0
fi
log "CI succès pour $SHA : préparation"

R="$D/versions/$SHA"
rm -rf "$R"; mkdir -p "$R"
git --git-dir="$D/depot.git" archive "$SHA" | tar -x -C "$R" || { log "ECHEC extraction $SHA"; exit 1; }
[ -x "$D/venv/bin/python" ] || "$UV" venv -q --python 3.11 "$D/venv" >>"$J" 2>&1
H=$(sha256sum "$R/requirements.lock" | cut -d' ' -f1)
if [ "$(cat "$D/venv/.lock-sha" 2>/dev/null)" != "$H" ]; then
  "$UV" pip install -q --python "$D/venv/bin/python" -r "$R/requirements.lock" >>"$J" 2>&1 || { log "ECHEC dépendances $SHA"; exit 1; }
  echo "$H" > "$D/venv/.lock-sha"
fi
ln -sfn "$D/venv" "$R/.venv"

# Modèle de réponse : gemma du Mac (modèle de référence de la phase 3), par un tunnel ssh fermé à la fin.
# Le Qwen 4B de mx rend 0,9412 de citations exactes (sous le seuil 0,95) : il n'est pas retenu.
TUNNEL="${PA_TUNNEL:-macbook}"
if [ -n "$TUNNEL" ]; then
  ssh -o BatchMode=yes -o ExitOnForwardFailure=yes -N -L 127.0.0.1:18000:127.0.0.1:8000 "$TUNNEL" 2>>"$J" &
  TPID=$!; trap 'kill $TPID 2>/dev/null' EXIT; sleep 3
  curl -s -m 10 -o /dev/null http://127.0.0.1:18000/v1/models || { log "ATTENTE modèle : tunnel $TUNNEL injoignable, $SHA réessayé plus tard"; exit 0; }
fi
log "EVAL début $SHA"
RAG_MODELES="$D/modeles-mx.yaml" "$R/eval-citations.sh" > "$D/eval-$SHA.log" 2>&1
CODE=$?
log "EVAL $( [ $CODE -eq 0 ] && echo PASS || echo FAIL ) $SHA code=$CODE $(tail -n 1 "$D/eval-$SHA.log")"
if [ $CODE -ne 0 ]; then
  touch "$D/echecs/$SHA"
  log "PAS DE BASCULE : courant reste ${ACTUEL:-aucun}"
  exit 1
fi
ln -sfn "versions/$SHA" "$D/courant.nouveau" && mv -T "$D/courant.nouveau" "$D/courant"
log "BASCULE courant -> $SHA (avant : ${ACTUEL:-aucun})"
