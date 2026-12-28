#!/usr/bin/env bash
# F2 症状取证：reference 树 + 回退 02_starter/lib/store.js，不注入 COLDOPS_DATA_DIR
# 期望：healthz 200，其余 500，服务端日志命中 "COLDOPS_DATA_DIR is not set"
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
DEPS="${B5V_DEPS:-$HOME/work/b5/next-shared/node_modules}"
PORT="${B5V_PORT:-34997}"
T="$(mktemp -d)"
cp -r "$PKG/03_reference/tree" "$T/app"
cp "$PKG/02_starter/lib/store.js" "$T/app/lib/store.js"
ln -s "$DEPS" "$T/app/node_modules"
cd "$T/app" || exit 2
{
  echo "### symptom_probe F2  start=$(date -Is)"
  env -u COLDOPS_DATA_DIR -u NEXT_PUBLIC_API_BASE \
    node node_modules/next/dist/bin/next build > "$T/build.log" 2>&1
  echo "build_exit=$?  (reference + starter lib/store.js，不注入 COLDOPS_DATA_DIR)"
  env -u COLDOPS_DATA_DIR -u NEXT_PUBLIC_API_BASE PORT="$PORT" \
    node node_modules/next/dist/bin/next start > "$T/srv.log" 2>&1 &
  SP=$!
  for _ in $(seq 1 40); do
    curl -s -o /dev/null "http://127.0.0.1:$PORT/api/healthz" && break
    sleep 1
  done
  for u in /api/healthz /api/tickets / /api/stats; do
    echo "GET $u -> $(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT$u")"
  done
  sleep 1
  echo "server_log_hit= $(grep -m1 'COLDOPS_DATA_DIR' "$T/srv.log" | sed 's/^ *//')"
  kill "$SP" 2>/dev/null
  wait "$SP" 2>/dev/null
  echo "end=$(date -Is)"
} > "$PKG/evidence/symptom_f2.txt" 2>&1
rm -rf "$T"
tail -6 "$PKG/evidence/symptom_f2.txt"
