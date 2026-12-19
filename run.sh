#!/usr/bin/env bash
# App Tester control script
set -euo pipefail
cd "$(dirname "$0")"
PORT="${PORT:-8000}"; export PORT
# emulator already exists -> keep the api pointed at it on start/update
if command -v docker >/dev/null && [[ -n "$(docker ps -q -f label=com.docker.compose.project=app-tester -f label=com.docker.compose.service=android 2>/dev/null)" ]]; then
  export ANDROID_ADB=android:5555
fi
need_docker(){
  command -v docker >/dev/null || { echo "Docker nahi mila: https://docs.docker.com/get-docker/"; exit 1; }
  docker compose version >/dev/null 2>&1 || { echo "Docker Compose v2 chahiye"; exit 1; }
  docker info >/dev/null 2>&1 || { echo "Docker daemon band hai (ya permission nahi)"; exit 1; }
}
dc(){ docker compose --profile android "$@"; }
case "${1:-help}" in
  start)
    need_docker; docker compose up -d --build
    echo "Ready: http://localhost:$PORT" ;;
  android)
    need_docker
    [[ -e /dev/kvm ]] || { echo "/dev/kvm nahi hai. BIOS me virtualization on karo (Linux), ya real phone use karo: ./run.sh start"; exit 1; }
    ANDROID_ADB=android:5555 dc up -d --build
    echo "Ready: http://localhost:$PORT  (emulator boot: 2-5 min)" ;;
  stop)    need_docker; dc down ;;
  restart) need_docker; dc restart ;;
  status)  need_docker; dc ps ;;
  logs)    need_docker; dc logs -f --tail=150 ${2:-} ;;
  update)  need_docker; git pull --ff-only; docker compose up -d --build ;;
  reset)
    need_docker
    read -rp "Saari history, APKs, screenshots delete hongi. 'yes' likho: " a
    [[ "$a" == yes ]] && dc down -v || echo "cancelled" ;;
  preview)
    f="$PWD/preview.html"
    if command -v xdg-open >/dev/null; then xdg-open "$f"
    elif command -v open >/dev/null; then open "$f"
    else echo "Browser me kholo: $f"; fi ;;
  site)    python3 site/build.py ${2:-} ;;
  github)
    repo="${2:?usage: ./run.sh github https://github.com/USER/REPO.git}"
    [[ -d .git ]] || git init -b main
    git add -A
    git diff --cached --quiet || git commit -m "App Tester update"
    if git remote get-url origin >/dev/null 2>&1; then git remote set-url origin "$repo"; else git remote add origin "$repo"; fi
    git push -u origin HEAD ;;
  *)
    cat <<H
Usage: ./run.sh <command>
  start            website + app (web testing, APK analysis, real phone via WiFi adb)
  android          same + Android emulator (Linux + KVM)
  preview          preview.html kholo (no install)
  status | logs [service] | restart | stop
  update           git pull + rebuild
  github <repo>    code GitHub pe push
  (tokens/passwords: ./token.sh)
  site [url]       website pages build karo (url do to sitemap + canonical bhi)
  reset            saara data delete (confirmation ke sath)
H
  ;;
esac
