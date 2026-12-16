#!/bin/zsh
set -eu
cd "${0:A:h}/.."
umask 077
put_secret() {
  local file=$1 key=$2
  if ! grep -q "^${key}=." "$file"; then
    printf '\n%s=%s\n' "$key" "$(openssl rand -hex 32)" >> "$file"
  fi
}
[[ -f .env ]] || cp .env.example .env
[[ -f backend/.env ]] || cp backend/.env.example backend/.env
put_secret .env DEMO_DB_PASSWORD
put_secret backend/.env JWT_SECRET
put_secret backend/.env SEED_PASSWORD
