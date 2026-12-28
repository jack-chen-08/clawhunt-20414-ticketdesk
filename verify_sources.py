#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 source-manifest.json 逐文件核对 sha256（缺文件/多文件/改字节都报错）。"""
import hashlib, json, os, sys

root = os.path.dirname(os.path.abspath(__file__))
man = json.load(open(os.path.join(root, "source-manifest.json"), encoding="utf-8"))
bad, miss = [], []
for rel, want in man["files"].items():
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        miss.append(rel); continue
    got = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if got != want:
        bad.append(rel)
extra = []
for d, sub, fs in os.walk(root):
    sub[:] = [s for s in sub if s not in (".git", "node_modules", ".next", "__pycache__")]
    for f in fs:
        rel = os.path.relpath(os.path.join(d, f), root)
        if rel in man["files"] or rel in ("source-manifest.json", "verify_sources.py", "evidence/verify_sources.txt"):
            continue
        extra.append(rel)
print("manifest files=%d missing=%d mismatch=%d extra=%d" % (len(man["files"]), len(miss), len(bad), len(extra)))
for x in (miss[:5] + bad[:5] + extra[:5]):
    print("  !", x)
sys.exit(1 if (miss or bad or extra) else 0)
