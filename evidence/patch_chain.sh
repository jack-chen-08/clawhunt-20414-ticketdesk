#!/usr/bin/env bash
# 补丁链验证：02_starter + patches(01..07) 是否与 03_reference/tree 逐字节一致
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
{
  echo "### patch_chain start=$(date -Is)"
  cp -r "$PKG/02_starter" "$T/app"
  cd "$T/app" || exit 2
  for p in "$PKG"/03_reference/patches/*.patch; do
    echo "--- apply $(basename "$p")"
    patch -p1 --no-backup-if-mismatch < "$p" || echo "APPLY_FAILED $(basename "$p")"
  done
  echo "--- diff -r applied vs 03_reference/tree"
  diff -r "$T/app" "$PKG/03_reference/tree" && echo "IDENTICAL"
  echo "exit=$?  end=$(date -Is)"
} > "$PKG/evidence/patch_chain.txt" 2>&1
rm -rf "$T"
tail -3 "$PKG/evidence/patch_chain.txt"
