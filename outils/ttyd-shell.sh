#!/bin/zsh
# Lancé par ttyd -a : $1 = clé de la carte, $2 = index. La commande vient seulement de visite.COMMANDES.
# Le shell démarre dans le dépôt avec la commande posée à l'invite (print -z), non exécutée.
R="${0:A:h:h}"
cle="$1"; i="${2:-0}"
if [[ ! "$cle" =~ '^[a-z-]{1,30}$' || ! "$i" =~ '^[0-9]{1,2}$' ]]; then print "Refus : clé ou index invalide."; exit 2; fi
CMD=$(cd "$R" && PYTHONDONTWRITEBYTECODE=1 "$R/.venv/bin/python" -c 'import sys
from rag import visite
c = visite.COMMANDES.get(sys.argv[1])
i = int(sys.argv[2])
if c is None or i >= len(c): sys.exit(3)
print(c[i])' "$cle" "$i") || { print "Refus : clé inconnue ($cle)."; exit 3; }
Z=$(mktemp -d "${TMPDIR:-/tmp}/rag-ttyd.XXXXXX") || exit 4
cat > "$Z/.zshrc" <<'RC'
ZDOTDIR="$HOME"
[[ -f "$HOME/.zshrc" ]] && source "$HOME/.zshrc"
cd "$RAG_DEPOT"
print -z -- "$RAG_CMD"
RC
RAG_DEPOT="$R" RAG_CMD="$CMD" ZDOTDIR="$Z" zsh -i
rm -rf "$Z"
