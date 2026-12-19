#!/usr/bin/env bash
# Probelume token / password helper. Secrets go to .env (chmod 600, git-ignored), never into git.
set -euo pipefail
cd "$(dirname "$0")"
ENVF=.env
[[ -f $ENVF ]] || { cp .env.example $ENVF; }
chmod 600 $ENVF

setvar() {  # setvar KEY VALUE  (replaces or appends, safe for any characters)
  local k="$1" v="$2" tmp; tmp=$(mktemp)
  case "$v" in *"'"*|*$'\n'*) echo "Value mein ' ya newline nahi ho sakta."; rm -f "$tmp"; exit 1;; esac
  grep -v -E "^#?[[:space:]]*${k}=" $ENVF > "$tmp" || true
  printf "%s='%s'\n" "$k" "$v" >> "$tmp"
  cat "$tmp" > $ENVF; rm -f "$tmp"; chmod 600 $ENVF
}
ask() {  # ask PROMPT -> hidden input in $REPLY_SECRET
  read -r -s -p "$1: " REPLY_SECRET; echo
}
mask() { local v="$1"; v="${v#\'}"; v="${v%\'}"; [[ ${#v} -le 6 ]] && echo "****" || echo "${v:0:2}****${v: -2}"; }

case "${1:-}" in
  password)   # dashboard password (APP_PASSWORD). Blank input = random one.
    ask "Naya dashboard password (khali chhodo = random bana do)"
    pw="$REPLY_SECRET"
    [[ -n $pw ]] || { pw=$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 20); echo "Generated password: $pw   (abhi note kar lo, dobara nahi dikhega)"; }
    setvar APP_PASSWORD "$pw"
    echo "Saved. Apply karne ke liye: ./run.sh restart. Login: koi bhi username + ye password." ;;
  ai)         # AI provider key
    read -r -p "AI_BASE_URL (e.g. https://api.openai.com/v1): " u
    read -r -p "AI_MODEL: " m
    ask "AI_API_KEY (Ollama ke liye khali)"
    setvar AI_BASE_URL "$u"; setvar AI_MODEL "$m"; setvar AI_API_KEY "$REPLY_SECRET"
    echo "Saved. ./run.sh restart chalao." ;;
  webhook)    # Slack / Discord alert URL
    ask "ALERT_WEBHOOK_URL"
    setvar ALERT_WEBHOOK_URL "$REPLY_SECRET"; echo "Saved. ./run.sh restart chalao." ;;
  github)     # push using a GitHub token WITHOUT saving it in git config or the remote URL
    repo="${2:?usage: ./token.sh github https://github.com/USER/REPO.git}"
    [[ $repo == https://github.com/* ]] || { echo "Sirf https://github.com/... URL do."; exit 1; }
    ask "GitHub token (Settings > Developer settings > Fine-grained token, sirf is repo ka Contents: write)"
    tok="$REPLY_SECRET"; [[ -n $tok ]] || { echo "Token khali hai."; exit 1; }
    [[ -d .git ]] || git init -b main
    git add -A
    git diff --cached --quiet || git commit -m "App Tester update"
    if git remote get-url origin >/dev/null 2>&1; then git remote set-url origin "$repo"; else git remote add origin "$repo"; fi
    auth=$(printf 'x-access-token:%s' "$tok" | base64 | tr -d '\n')
    git -c http.extraheader="Authorization: Basic $auth" push -u origin HEAD
    unset tok auth REPLY_SECRET
    echo "Pushed. Token kahin save nahi hua." ;;
  show)       # masked view
    while IFS='=' read -r k v; do
      case "$k" in APP_PASSWORD|AI_API_KEY|ALERT_WEBHOOK_URL) echo "$k=$(mask "$v")";; AI_BASE_URL|AI_MODEL|ALLOWED_HOSTS) echo "$k=${v//\'/}";; esac
    done < <(grep -E '^[A-Z_]+=' $ENVF || true) ;;
  *)
    cat <<H
Usage: ./token.sh <command>
  password          dashboard password set/generate (APP_PASSWORD)
  ai                AI provider URL, model aur API key
  webhook           Slack/Discord alert URL
  github <repo>     GitHub token se push (token save nahi hota)
  show              .env ki values masked dikhao
H
    ;;
esac
