#!/usr/bin/env bash
# 四态矩阵：逐目标跑 verifier，原始输出（含 date -Is 与 exit）落 evidence/
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$PKG/evidence"
mkdir -p "$OUT"

run() {
  local name="$1" target="$2"
  {
    echo "### target=$name  start=$(date -Is)"
    python3 "$PKG/04_verifier/verifier.py" --target "$target" --report "/tmp/b5v_rep_$$_$name" 2>&1
    echo "exit=$?  end=$(date -Is)"
  } > "$OUT/v_$name.txt"
  tail -2 "$OUT/v_$name.txt"
}

run starter   "$PKG/02_starter"
run reference "$PKG/03_reference/tree"
run alt1      "$PKG/variants/alt_1"
run m1        "$PKG/mutants/m1_basepath"
run m2        "$PKG/mutants/m2_static_stats"
run m3        "$PKG/mutants/m3_devbase"
