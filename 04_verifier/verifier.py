#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""B5 部署排障题包 20414 验证器（单入口 · 纯标准库 + 可选 Playwright）。

用法：
    python3 verifier.py --target <候选工程目录> [--deps <node_modules>] [--report <目录>]

退出码：0＝全部断言通过；1＝有断言失败；2＝用法/环境错误。

断言集（17 条，V01–V17）见同目录 rubric.md。任何一条答不上来即判红。
"""
import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

PID = "20414"
SERVICE = "coldops"
ENV_KEY = "COLDOPS_DATA_DIR"
DATA_FILE = "tickets.json"
ROUTE = "tickets"
ACTION = "close"
ACT_FIELD = "closed_at"
ST_OPEN = "open"
ST_DONE = "closed"
STAT_OPEN_TID = "stat-open"
STAT_DONE_TID = "stat-closed"
LIST_TID = "ticket-list"
ROW_TID = "ticket-row"
FILTER_TID = "filter-open"
TARGET_ID = "CT-240001"
N_TOTAL, N_OPEN, N_DONE = 8, 5, 3
BLACKLIST = ["rxdesk", "pharmacy", "seatdesk", "bookings.json", "sr-2401",
             "seatdesk_data_dir", "selfstudy"]
CHECK_IDS = ["V%02d" % i for i in range(1, 18)]
DEFAULT_DEPS = os.path.expanduser("~/work/b5/next-shared/node_modules")
IGNORE = ("node_modules", ".next", ".git", "__pycache__", "evidence")


class Rec(object):
    def __init__(self):
        self.rows = {}

    def add(self, cid, ok, detail):
        self.rows[cid] = (bool(ok), str(detail)[:200].replace("\n", " "))

    def ordered(self):
        out = []
        for cid in CHECK_IDS:
            if cid in self.rows:
                out.append((cid, self.rows[cid][0], self.rows[cid][1]))
            else:
                out.append((cid, False, "未执行（前置步骤失败）"))
        return out


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def clean_env(extra=None):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "HOME": os.environ.get("HOME", "/tmp"), "LANG": "C.UTF-8"}
    env.update(extra or {})
    return env


def http(method, url, timeout=10):
    req = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # 连接失败/超时
        return None, str(e)


def first_error(text, fallback=""):
    for line in text.splitlines():
        low = line.lower()
        if "error" in low or "failed" in low or "can't resolve" in low:
            return line.strip()[:180]
    lines = [l for l in text.strip().splitlines() if l.strip()]
    return (lines[-1][:180] if lines else fallback)


def kill(p):
    if p is None:
        return
    try:
        os.killpg(os.getpgid(p.pid), signal.SIGTERM)
    except Exception:
        try:
            p.kill()
        except Exception:
            pass
    try:
        p.wait(timeout=10)
    except Exception:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except Exception:
            pass


def start_server(sb, extra_env, logpath, expect_up=60):
    port = free_port()
    env = clean_env({"PORT": str(port), "NODE_ENV": "production"})
    env.update(extra_env)
    fh = open(logpath, "w")
    p = subprocess.Popen(["npm", "start"], cwd=sb, env=env, stdout=fh,
                         stderr=subprocess.STDOUT, start_new_session=True)
    up = False
    deadline = time.time() + expect_up
    while time.time() < deadline:
        if p.poll() is not None:
            break
        code, _ = http("GET", "http://127.0.0.1:%d/api/healthz" % port, timeout=3)
        if code == 200:
            up = True
            break
        time.sleep(1)
    return port, p, up


def main():
    ap = argparse.ArgumentParser(description="ClawHunt B5 verifier (pid=%s)" % PID)
    ap.add_argument("--target", required=True, help="候选工程目录")
    ap.add_argument("--deps", default=os.environ.get("B5V_DEPS") or DEFAULT_DEPS,
                    help="预置 node_modules（默认 %s）" % DEFAULT_DEPS)
    ap.add_argument("--report", default=None, help="日志目录（默认 ./_report_<name>）")
    ap.add_argument("--keep", action="store_true", help="保留沙箱")
    ap.add_argument("--no-playwright", action="store_true", help="跳过浏览器断言")
    args = ap.parse_args()

    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        print("target 不存在: %s" % target)
        return 2
    report = os.path.abspath(args.report or os.path.join(
        os.getcwd(), "_report_" + os.path.basename(target.rstrip("/"))))
    os.makedirs(report, exist_ok=True)

    rec = Rec()
    print("== verifier %s ==" % PID)
    print("target=%s" % target)
    print("deps=%s" % args.deps)

    # ---------- 沙箱（绝不改动候选目录本体） ----------
    base = tempfile.mkdtemp(prefix="b5v_")
    sb = os.path.join(base, "app")
    shutil.copytree(target, sb, ignore=shutil.ignore_patterns(*IGNORE))
    for junk in (".env", ".env.local", ".env.production"):
        p = os.path.join(sb, junk)
        if os.path.exists(p):
            os.remove(p)

    # ---------- V01 依赖清单自洽（静态） ----------
    pkg_path = os.path.join(sb, "package.json")
    try:
        pkg = json.load(open(pkg_path, encoding="utf-8"))
    except Exception as exc:
        pkg = None
        rec.add("V01", False, "package.json 不可解析: %s" % exc)
    if pkg is not None:
        deps = pkg.get("dependencies") or {}
        scripts = pkg.get("scripts") or {}
        bad = []
        for name in ("next", "react", "react-dom"):
            if name not in deps:
                bad.append("缺 %s" % name)
        for name in ("next", "react", "react-dom"):
            v = str(deps.get(name, ""))
            if name in deps and not re.match(r"^\d+\.\d+\.\d+$", v):
                bad.append("%s 未锁版本(%s)" % (name, v))
        if str(deps.get("next", "")) and not str(deps.get("next", "")).startswith("14."):
            bad.append("next 非 14.x(%s)" % deps.get("next"))
        for s in ("build", "start"):
            if s not in scripts:
                bad.append("缺 scripts.%s" % s)
        rec.add("V01", not bad,
                "依赖/脚本自洽 next=%s react=%s react-dom=%s" % (
                    deps.get("next"), deps.get("react"), deps.get("react-dom"))
                if not bad else "; ".join(bad))

    # ---------- 依赖目录 ----------
    nm = os.path.join(sb, "node_modules")
    deps_ok = False
    if os.path.isdir(nm):
        deps_ok = True
    elif os.path.isdir(args.deps):
        os.symlink(args.deps, nm)
        deps_ok = True
    else:
        r = subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=sb,
                           env=clean_env(), capture_output=True, text=True, timeout=900)
        open(os.path.join(report, "npm_install.log"), "w").write(r.stdout + r.stderr)
        deps_ok = os.path.isdir(nm)

    # ---------- V03 next.config 不得残留 basePath/assetPrefix ----------
    cfg_info = "next.config 缺省（无 basePath）"
    cfg_ok = True
    node_bin = shutil.which("node") or "node"
    cjs = os.path.join(sb, "next.config.js")
    mjs = os.path.join(sb, "next.config.mjs")
    try:
        if os.path.exists(mjs):
            code = ('import c from "./next.config.mjs";const o=(c&&c.default)||c||{};'
                    'console.log(JSON.stringify({basePath:o.basePath||"",'
                    'assetPrefix:o.assetPrefix||""}))')
            r = subprocess.run([node_bin, "--input-type=module", "-e", code], cwd=sb,
                               env=clean_env(), capture_output=True, text=True, timeout=60)
        else:
            code = ('const m=require("./next.config.js");const o=(m&&m.default)||m||{};'
                    'console.log(JSON.stringify({basePath:o.basePath||"",'
                    'assetPrefix:o.assetPrefix||""}))')
            r = subprocess.run([node_bin, "-e", code], cwd=sb, env=clean_env(),
                               capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            cfg_ok = False
            cfg_info = "next.config.js 不可加载: " + first_error(r.stderr, r.stdout)
        else:
            data = json.loads(r.stdout.strip().splitlines()[-1])
            cfg_info = "basePath=%r assetPrefix=%r" % (data["basePath"], data["assetPrefix"])
            cfg_ok = (data["basePath"] == "" and data["assetPrefix"] == "")
    except Exception as exc:
        cfg_ok = False
        cfg_info = "next.config 检查异常: %s" % exc
    rec.add("V03", cfg_ok, cfg_info)

    # ---------- V02 清洁环境构建 ----------
    build_log = os.path.join(report, "build.log")
    build_ok = False
    build_detail = "缺少 node_modules 且无法安装"
    if deps_ok:
        next_bin = os.path.join(sb, "node_modules", "next", "dist", "bin", "next")
        t0 = time.time()
        try:
            r = subprocess.run([node_bin, next_bin, "build"], cwd=sb, env=clean_env(),
                               capture_output=True, text=True, timeout=900)
            open(build_log, "w").write(r.stdout + "\n" + r.stderr)
            build_ok = (r.returncode == 0)
            build_detail = ("exit=0 %.0fs 清洁环境(无 %s/PORT)" % (time.time() - t0, ENV_KEY)
                            if build_ok else "exit=%d %s" % (
                                r.returncode, first_error(r.stdout + r.stderr)))
        except Exception as exc:
            build_detail = "build 异常: %s" % exc
    rec.add("V02", build_ok, build_detail)

    # ---------- 服务与接口 ----------
    port, proc, up = None, None, False
    srv_info = ""
    if build_ok:
        port, proc, up = start_server(sb, {}, os.path.join(report, "start_default.log"))
        if not up:
            tail = open(os.path.join(report, "start_default.log")).read()[-400:]
            srv_info = "未在注入的 PORT 就绪：" + first_error(tail, tail[-120:])
    else:
        srv_info = "构建失败，跳过起服"

    if not up:
        for cid in ("V04", "V05", "V06", "V07", "V08", "V09", "V10", "V11",
                    "V13", "V14", "V15", "V16"):
            rec.add(cid, False, srv_info)
    else:
        base_url = "http://127.0.0.1:%d" % port
        code, body = http("GET", base_url + "/api/healthz")
        try:
            hz = json.loads(body)
        except Exception:
            hz = {}
        rec.add("V04", code == 200 and hz.get("status") == "ok" and hz.get("service") == SERVICE,
                "healthz=%s %s（PORT=%d 生效）" % (code, body[:90], port))

        # V05 全量列表
        code, body = http("GET", base_url + "/api/%s" % ROUTE)
        ok, detail = False, "HTTP %s %s" % (code, body[:120])
        if code == 200:
            try:
                d = json.loads(body)
                items = d.get("items") or []
                cnt = {ST_OPEN: 0, ST_DONE: 0}
                for it in items:
                    if it.get("status") in cnt:
                        cnt[it["status"]] += 1
                ok = (d.get("count") == N_TOTAL and len(items) == N_TOTAL
                      and cnt[ST_OPEN] == N_OPEN and cnt[ST_DONE] == N_DONE
                      and all(("id" in it and "status" in it) for it in items))
                detail = "count=%s len=%d %s=%d %s=%d" % (
                    d.get("count"), len(items), ST_OPEN, cnt[ST_OPEN], ST_DONE, cnt[ST_DONE])
            except Exception as exc:
                detail = "响应不是预期 JSON: %s" % exc
        rec.add("V05", ok, detail)

        # V06 过滤
        code1, b1 = http("GET", base_url + "/api/%s?status=%s" % (ROUTE, ST_OPEN))
        code2, b2 = http("GET", base_url + "/api/%s?status=%s" % (ROUTE, ST_DONE))
        ok, detail = False, "HTTP %s/%s" % (code1, code2)
        try:
            c1 = json.loads(b1).get("count")
            c2 = json.loads(b2).get("count")
            ok = (code1 == 200 and code2 == 200 and c1 == N_OPEN and c2 == N_DONE)
            detail = "?status=%s→%s  ?status=%s→%s" % (ST_OPEN, c1, ST_DONE, c2)
        except Exception as exc:
            detail = "过滤响应异常: %s" % exc
        rec.add("V06", ok, detail)

        # V07 统计
        code, body = http("GET", base_url + "/api/stats")
        ok, detail = False, "HTTP %s %s" % (code, body[:120])
        try:
            d = json.loads(body)
            bs = d.get("by_status") or {}
            ok = (code == 200 and d.get("total") == N_TOTAL
                  and bs.get(ST_OPEN) == N_OPEN and bs.get(ST_DONE) == N_DONE)
            detail = "total=%s by_status=%s" % (d.get("total"), json.dumps(bs, ensure_ascii=False))
        except Exception as exc:
            detail = "stats 响应异常: %s" % exc
        rec.add("V07", ok, detail)

        # V08 写操作
        code, body = http("POST", base_url + "/api/%s/%s/%s" % (ROUTE, TARGET_ID, ACTION))
        ok, detail = False, "HTTP %s %s" % (code, body[:120])
        stamp1 = None
        if code == 200:
            try:
                d = json.loads(body)
                stamp1 = d.get(ACT_FIELD)
                ok = (d.get("status") == ST_DONE and bool(stamp1)
                      and str(stamp1).endswith("+08:00")
                      and re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+08:00$", str(stamp1)))
                detail = "%s→status=%s %s=%s" % (TARGET_ID, d.get("status"), ACT_FIELD, stamp1)
            except Exception as exc:
                detail = "写操作响应异常: %s" % exc
        rec.add("V08", ok, detail)

        # V09 统计随写操作变化（非构建期快照）
        code, body = http("GET", base_url + "/api/stats")
        ok, detail = False, "HTTP %s %s" % (code, body[:120])
        try:
            d = json.loads(body)
            bs = d.get("by_status") or {}
            ok = (bs.get(ST_OPEN) == N_OPEN - 1 and bs.get(ST_DONE) == N_DONE + 1)
            detail = "写后 by_status=%s（期望 %s=%d %s=%d，非构建期快照）" % (
                json.dumps(bs, ensure_ascii=False), ST_OPEN, N_OPEN - 1, ST_DONE, N_DONE + 1)
        except Exception as exc:
            detail = "写后 stats 异常: %s" % exc
        rec.add("V09", ok, detail)

        # V10 写后列表读取实时文件
        code, body = http("GET", base_url + "/api/%s?status=%s" % (ROUTE, ST_OPEN))
        ok, detail = False, "HTTP %s %s" % (code, body[:120])
        try:
            d = json.loads(body)
            ok = (code == 200 and d.get("count") == N_OPEN - 1)
            detail = "?status=%s→%s（期望 %d）" % (ST_OPEN, d.get("count"), N_OPEN - 1)
        except Exception as exc:
            detail = "写后列表异常: %s" % exc
        rec.add("V10", ok, detail)

        # V11 落盘
        try:
            disk = json.load(open(os.path.join(sb, "data", DATA_FILE), encoding="utf-8"))
            hit = [x for x in disk if x.get("id") == TARGET_ID]
            ok = bool(hit) and hit[0].get("status") == ST_DONE and bool(hit[0].get(ACT_FIELD))
            detail = "data/%s 中 %s status=%s %s=%s" % (
                DATA_FILE, TARGET_ID, hit[0].get("status") if hit else None,
                ACT_FIELD, hit[0].get(ACT_FIELD) if hit else None)
        except Exception as exc:
            ok, detail = False, "读回 data 文件异常: %s" % exc
        rec.add("V11", ok, detail)

        # V16 幂等/边界
        code2, body2 = http("POST", base_url + "/api/%s/%s/%s" % (ROUTE, TARGET_ID, ACTION))
        code3, body3 = http("POST", base_url + "/api/%s/%s/%s" % (ROUTE, "NO-SUCH-ID", ACTION))
        try:
            d2 = json.loads(body2)
            same_stamp = (d2.get(ACT_FIELD) == stamp1)
        except Exception:
            same_stamp = False
        ok = (code2 == 409 and same_stamp and code3 == 404)
        rec.add("V16", ok, "重复%s→%s(时间戳未改写=%s) 未知id→%s" % (
            ACTION, code2, same_stamp, code3))

        # V13 SSR 看板（动态渲染）
        code, html_body = http("GET", base_url + "/", timeout=20)
        rows = html_body.count('data-testid="%s"' % ROW_TID) if code == 200 else 0
        m_done = re.findall(r'data-testid="%s">(\d+)<' % STAT_DONE_TID, html_body)
        m_tot = re.findall(r'data-testid="stat-total">(\d+)<', html_body)
        ok = (code == 200 and rows >= N_TOTAL
              and m_done and int(m_done[0]) == N_DONE + 1
              and m_tot and int(m_tot[0]) == N_TOTAL)
        rec.add("V13", ok, "HTTP %s %s行=%d %s=%s total=%s（写后应为 %d）" % (
            code, ROW_TID, rows, STAT_DONE_TID, m_done[0] if m_done else "?",
            m_tot[0] if m_tot else "?", N_DONE + 1))

        # V12 环境变量覆盖（用 pristine 副本另起实例）
        try:
            tmpdata = tempfile.mkdtemp(prefix="b5v_data_")
            shutil.copy2(os.path.join(target, "data", DATA_FILE),
                         os.path.join(tmpdata, DATA_FILE))
            port2, proc2, up2 = start_server(
                sb, {ENV_KEY: tmpdata}, os.path.join(report, "start_env.log"))
            if up2:
                code, body = http("GET", "http://127.0.0.1:%d/api/%s?status=%s" % (
                    port2, ROUTE, ST_OPEN))
                try:
                    d = json.loads(body)
                    ok = (code == 200 and d.get("count") == N_OPEN)
                    detail = "%s=%s 起第二实例 → count=%s（期望 %d）" % (
                        ENV_KEY, tmpdata, d.get("count"), N_OPEN)
                except Exception as exc:
                    ok, detail = False, "覆盖实例响应异常: %s" % exc
            else:
                ok, detail = False, "环境变量覆盖实例未就绪"
            kill(proc2)
        except Exception as exc:
            ok, detail = False, "环境变量覆盖检查异常: %s" % exc
        rec.add("V12", ok, detail)

        # ---------- V14 / V15 浏览器交互 ----------
        if args.no_playwright:
            rec.add("V14", False, "--no-playwright 跳过")
            rec.add("V15", False, "--no-playwright 跳过")
        else:
            try:
                from playwright.sync_api import sync_playwright
            except Exception as exc:
                rec.add("V14", False, "playwright 不可用: %s" % exc)
                rec.add("V15", False, "playwright 不可用: %s" % exc)
            else:
                try:
                    with sync_playwright() as pw:
                        br = pw.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
                        pg = br.new_page()
                        pg.set_default_timeout(15000)
                        pg.goto(base_url + "/", wait_until="domcontentloaded")
                        pg.click('[data-testid="%s"]' % FILTER_TID)
                        try:
                            pg.wait_for_function(
                                "document.querySelectorAll('[data-testid=\"filter-row\"]')"
                                ".length === %d" % (N_OPEN - 1), timeout=15000)
                        except Exception:
                            pass
                        n1 = pg.eval_on_selector_all('[data-testid="filter-row"]', "els => els.length")
                        err = pg.query_selector('[data-testid="list-error"]')
                        rec.add("V14", n1 == N_OPEN - 1 and err is None,
                                "点 %s → filter-row=%d（期望 %d）list-error=%s" % (
                                    FILTER_TID, n1, N_OPEN - 1, bool(err)))
                        pg.click('[data-testid="filter-all"]')
                        try:
                            pg.wait_for_function(
                                "document.querySelectorAll('[data-testid=\"filter-row\"]')"
                                ".length === %d" % N_TOTAL, timeout=15000)
                        except Exception:
                            pass
                        n2 = pg.eval_on_selector_all('[data-testid="filter-row"]', "els => els.length")
                        pg.reload(wait_until="domcontentloaded")
                        txt = pg.eval_on_selector('[data-testid="%s"]' % STAT_DONE_TID,
                                                  "el => el.textContent.trim()")
                        rec.add("V15", n2 == N_TOTAL and txt == str(N_DONE + 1),
                                "点 filter-all → %d 行（期望 %d）；reload 后 %s=%s（期望 %s）" % (
                                    n2, N_TOTAL, STAT_DONE_TID, txt, N_DONE + 1))
                        br.close()
                except Exception as exc:
                    msg = "浏览器断言异常: %s" % str(exc)[:150]
                    if "V14" not in rec.rows:
                        rec.add("V14", False, msg)
                    if "V15" not in rec.rows:
                        rec.add("V15", False, msg)

    # ---------- V17 残留检查（旧场景名/母本署名） ----------
    hits = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        for fn in files:
            p = os.path.join(root, fn)
            try:
                txt = open(p, "r", encoding="utf-8", errors="ignore").read().lower()
            except Exception:
                continue
            for tok in BLACKLIST:
                if tok in txt:
                    hits.append("%s:%s" % (os.path.relpath(p, target), tok))
    rec.add("V17", not hits, "无跨题残留" if not hits else "残留: " + ", ".join(hits[:5]))

    # ---------- 汇总 ----------
    kill(proc)
    rows = rec.ordered()
    for cid, ok, detail in rows:
        print("%s %s %s" % (cid, "PASS" if ok else "FAIL", detail))
    passed = sum(1 for _, ok, _ in rows if ok)
    failed = len(rows) - passed
    verdict = "GREEN" if failed == 0 else "RED"
    print("== summary pid=%s expected=%d recorded=%d passed=%d failed=%d verdict=%s" % (
        PID, len(CHECK_IDS), len(rows), passed, failed, verdict))
    json.dump({"pid": PID, "target": target, "expected": len(CHECK_IDS),
               "recorded": len(rows), "passed": passed, "failed": failed,
               "verdict": verdict,
               "checks": [{"id": c, "status": "PASS" if o else "FAIL", "detail": d}
                          for c, o, d in rows]},
              open(os.path.join(report, "result.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    if not args.keep:
        shutil.rmtree(base, ignore_errors=True)
    return 0 if (failed == 0 and len(rows) == len(CHECK_IDS)) else 1


if __name__ == "__main__":
    sys.exit(main())
