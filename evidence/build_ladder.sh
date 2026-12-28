#!/usr/bin/env bash
# 逐级打补丁 → 每级跑一次 next build，记录第一处报错（验证「F1–F7 层层挡住」的叙述）
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
DEPS="${B5V_DEPS:-$HOME/work/b5/next-shared/node_modules}"
T="$(mktemp -d)"
cp -r "$PKG/02_starter" "$T/app"
ln -s "$DEPS" "$T/app/node_modules"
cd "$T/app" || exit 2
{
  echo "### build_ladder start=$(date -Is)  deps=$DEPS"
  for i in 0 1 2 3 4 5 6 7; do
    if [ "$i" -gt 0 ]; then
      p="$(ls "$PKG"/03_reference/patches/0${i}_*.patch)"
      echo "--- apply $(basename "$p")"
      patch -p1 --no-backup-if-mismatch -s < "$p"
    fi
    env -u COLDOPS_DATA_DIR -u SEATDESK_DATA_DIR -u NEXT_PUBLIC_API_BASE \
      node node_modules/next/dist/bin/next build > "$T/build_$i.log" 2>&1
    code=$?
    first="$(grep -m1 -E "Module not found|Edge Runtime|is not set|Error: |TypeError" "$T/build_$i.log" | cut -c1-150)"
    echo "S$i state=$([ "$i" -eq 0 ] && echo starter || echo "fix01..0$i") build_exit=$code  first_hit=${first:-<none>}"
  done
  echo "### ladder end=$(date -Is)"
} > "$PKG/evidence/build_ladder.txt" 2>&1
rm -rf "$T"
tail -9 "$PKG/evidence/build_ladder.txt"
