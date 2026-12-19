#!/usr/bin/env bash
# Publish Probelume to GitHub and put the website live on GitHub Pages.
# Usage: ./publish.sh [repo-name]          (default: probelume-app-and-website-tester)
# Token: paste when asked (hidden), or export GITHUB_TOKEN. It is never written to disk,
# never stored in git config and never put in a URL. Revoke it when this script finishes.
set -euo pipefail
cd "$(dirname "$0")"
API="${GITHUB_API:-https://api.github.com}"
REPO="${1:-probelume-app-and-website-tester}"
BRANCH=main

need() { command -v "$1" >/dev/null || { echo "Install '$1' first."; exit 1; }; }
need git; need curl; need python3

TOKEN="${GITHUB_TOKEN:-}"
if [[ -z $TOKEN ]]; then
  cat <<'H'
Token banao (temporary): github.com/settings/tokens > Tokens (classic) > Generate new token
  Scopes: repo, workflow     Expiration: 1 day
Fine-grained token chalega agar repo pehle se bana ho: Contents, Workflows, Pages, Administration = Read and write.
H
  read -r -s -p "GitHub token: " TOKEN; echo
fi
[[ -n $TOKEN ]] || { echo "Token khali hai."; exit 1; }
CF=$(mktemp)
trap 'TOKEN=; unset TOKEN GITHUB_TOKEN; rm -f "$CF"' EXIT

# api METHOD PATH [JSON]  -> body on stdout, HTTP status in $CODE. Token goes through stdin, not argv.
api() {
  local m="$1" p="$2" d="${3:-}" out
  out=$(mktemp)
  local args=(-sS -o "$out" -w '%{http_code}' -X "$m" -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28' -K -)
  [[ -n $d ]] && args+=(-H 'Content-Type: application/json' --data "$d")
  CODE=$(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" | curl "${args[@]}" "$API$p") || { rm -f "$out"; echo "Network error calling GitHub."; exit 1; }
  printf '%s' "$CODE" > "$CF"
  cat "$out"; rm -f "$out"
}
rc() { CODE=$(<"$CF"); }   # api() often runs in $(...), so read its status back from a file
jget() { python3 -c 'import json,sys
try: d=json.load(sys.stdin)
except Exception: d={}
for k in sys.argv[1].split("."):
    d=d.get(k) if isinstance(d,dict) else None
print("" if d is None else d)' "$1"; }

echo "== 1/7 Token check"
me=$(api GET /user); rc; [[ $CODE == 200 ]] || { echo "Token reject hua (HTTP $CODE). Scopes ya expiry check karo."; exit 1; }
OWNER=$(printf '%s' "$me" | jget login); OWNER_LC=$(printf '%s' "$OWNER" | tr 'A-Z' 'a-z')
echo "Logged in as $OWNER"

echo "== 2/7 Safety scan (no secrets in files)"
[[ -f .env ]] && ! git check-ignore -q .env 2>/dev/null && ! grep -qx '.env' .gitignore && { echo ".env ignore nahi hai"; exit 1; }
if grep -rIl -E 'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC )?PRIVATE KEY' \
     --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=dist --exclude-dir=dist-single --exclude=.env --exclude=publish.sh --exclude=token.sh . ; then
  echo "Upar wali files mein secret jaisa text mila. Hata do, phir dobara chalao."; exit 1
fi
echo "Clean."

echo "== 3/7 Prepare files"
sed -i "s|__OWNER_LC__|$OWNER_LC|g; s|__OWNER__|$OWNER|g; s|__REPO__|$REPO|g" README.md
[[ -f preview.html ]] || { echo "preview.html missing"; exit 1; }
python3 site/build.py "https://$OWNER_LC.github.io/$REPO" >/dev/null && echo "Website built for https://$OWNER_LC.github.io/$REPO/"

echo "== 4/7 Create repository"
desc="Probelume: free, self-hosted app and website tester. APK analyzer, 100+ device previews, bug finder, accessibility, SEO, GEO and AEO audits."
body=$(python3 -c 'import json,sys;print(json.dumps({"name":sys.argv[1],"description":sys.argv[2],"homepage":sys.argv[3],"private":False,"has_issues":True,"has_wiki":False,"has_projects":False}))' "$REPO" "$desc" "https://$OWNER_LC.github.io/$REPO/")
api POST /user/repos "$body" >/dev/null
case $CODE in
  201) echo "Created $OWNER/$REPO" ;;
  422) echo "Repo already exists, using it"; api PATCH "/repos/$OWNER/$REPO" "$(python3 -c 'import json,sys;print(json.dumps({"description":sys.argv[1],"homepage":sys.argv[2],"has_wiki":False}))' "$desc" "https://$OWNER_LC.github.io/$REPO/")" >/dev/null ;;
  *) echo "Repo nahi ban saka (HTTP $CODE). Fine-grained token ho to repo pehle khud bana lo (empty, no README)."; exit 1 ;;
esac

echo "== 5/7 Push code"
[[ -d .git ]] || git init -q -b $BRANCH
git checkout -q -B $BRANCH
git config user.name >/dev/null 2>&1 || git config user.name "$OWNER"
git config user.email >/dev/null 2>&1 || git config user.email "$OWNER@users.noreply.github.com"
git add -A
git diff --cached --quiet || git commit -q -m "Probelume v3.1: premium website and app, CI, GitHub Pages"
PUSH_URL="${PUSH_URL:-https://github.com/$OWNER/$REPO.git}"
git remote remove origin 2>/dev/null || true
git remote add origin "$PUSH_URL"
auth=$(printf 'x-access-token:%s' "$TOKEN" | base64 | tr -d '\n')
git -c http.extraheader="Authorization: Basic $auth" push -u origin $BRANCH 2>&1 | sed 's/^/  /' || { echo "Push fail. Token mein repo + workflow scope chahiye."; exit 1; }
git remote set-url origin "https://github.com/$OWNER/$REPO.git"   # plain URL, no token
unset auth

echo "== 6/7 Repo settings, Pages"
api PUT "/repos/$OWNER/$REPO/topics" '{"names":["app-testing","website-testing","apk-analyzer","accessibility-checker","seo-audit","geo","aeo","llms-txt","visual-regression","responsive-design","playwright","flask","react","nodejs","mongodb","redis","self-hosted","docker"]}' >/dev/null || true
api PUT "/repos/$OWNER/$REPO/private-vulnerability-reporting" >/dev/null || true
api POST "/repos/$OWNER/$REPO/pages" '{"build_type":"workflow"}' >/dev/null
case $CODE in 201|409) : ;; *) api PUT "/repos/$OWNER/$REPO/pages" '{"build_type":"workflow"}' >/dev/null; echo "(Pages settings HTTP $CODE)";; esac
api POST "/repos/$OWNER/$REPO/actions/workflows/pages.yml/dispatches" "{\"ref\":\"$BRANCH\"}" >/dev/null || true

echo "== 7/7 Waiting for the website deploy"
URL="https://$OWNER_LC.github.io/$REPO/"
for i in $(seq 1 36); do
  r=$(api GET "/repos/$OWNER/$REPO/actions/workflows/pages.yml/runs?branch=$BRANCH&per_page=1"); rc
  st=$(printf '%s' "$r" | python3 -c 'import json,sys;d=json.load(sys.stdin).get("workflow_runs",[]);print((d[0]["status"]+" "+str(d[0]["conclusion"])) if d else "none")' 2>/dev/null || echo none)
  echo "  [$i] $st"
  case $st in "completed success") break ;; "completed "*) echo "Deploy fail. Logs: https://github.com/$OWNER/$REPO/actions"; exit 1 ;; esac
  sleep 10
done
echo
echo "Repo:    https://github.com/$OWNER/$REPO"
echo "Website: $URL"
echo "App demo: ${URL}demo.html"
echo
echo "AB ZAROORI: token revoke karo -> https://github.com/settings/tokens (Delete). Token is script ne kahin save nahi kiya."
