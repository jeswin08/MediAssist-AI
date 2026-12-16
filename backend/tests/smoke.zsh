#!/bin/zsh
set -eu
set -o pipefail
base=http://127.0.0.1:8000
curl -fsS "$base/docs" >/dev/null
curl -fsS "$base/openapi.json" | python -c 'import json,sys; paths=json.load(sys.stdin)["paths"]; print(*paths,sep="\n");assert sum(map(len,paths.values()))>=18'
api=$base/api/v1
python -c 'import secrets,json; print(json.dumps(dict(name="Smoke",email=secrets.token_hex(8)+"@example.com",password=secrets.token_hex())))' | curl -fsS --json @- "$api/auth/register" >/dev/null
token=$(python -c 'from app.core.config import get_settings; import json;print(json.dumps(dict(email="admin@example.com",password=get_settings().seed_password.get_secret_value())))' | curl -fsS --json @- "$api/auth/login" | python -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
for endpoint in auth/me admin/usage/stats; do
 print -r -- "Authorization: Bearer $token" | curl -fsS -H @- "$api/$endpoint" -o /dev/null -w '%{http_code}\n'
done
