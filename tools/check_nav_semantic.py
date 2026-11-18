#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
check_nav_semantic.py — 入口语义凝心校验（防「入口按钮文案 ↔ 落地页内容语义」错配复发）

背景（2026-11-18）：database_hub.html 曾于 2026-11-05 被整体改写为「宏观·行业要闻」整页，
导致首页「数据库」按钮（navigateTo('./database_hub.html')）进的是宏观要闻而非数据库看板，
属静默语义漂移（提交/发布均不报警）。本脚本在发布链上加一道硬门禁：直接对将要发布的
包（dist-miaoda-test）起本地服务，Playwright 读取各关键落地页 <title>，校验：
  - expect：标题必须含指定关键字（确认落地页语义是预期功能）
  - forbid ：标题不得含指定关键字（拦截反向语义漂移，如 database_hub 又变回宏观要闻）

任一校验失败 → exit 1（发布链 fail-closed：宁留旧版，不发语义错配版）。
如有意变更某页面语义，同步更新下方 NAV 表即可（这是有意的、显式的变更）。

用法：
  python check_nav_semantic.py [--port 8891] [--pkg dist-miaoda-test]
起服务目录 = 发布包目录（与线上同包），端口默认 8891（与 QA 8890 隔离）。
"""
import os, sys, io, argparse, threading, socket
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# 入口语义注册表： (按钮文本, 落地页, expect标题含[列表], forbid标题不得含[列表])
#  - expect 全中才通过；forbid 任一命中即失败。
#  - database_hub 的 forbid=['宏观','要闻'] 是本脚本核心守卫（本次 bug 复发拦截点）。
#  - 注：按钮文本与页面 <title> 用词允许不同（如「竞品比对」→《战略洞察中心》、
#    「集团监控」→《竞品情报监控》），按 title 实际稳定关键词取 expect，避免误报。
#    有意变更页面语义时，须同步更新本表记录（显式、可审计）。
# =============================================================================
NAV = [
    ("数据库",     "database_hub.html",          ["数据库"], ["宏观", "要闻"]),
    ("行业分析",   "analysis_hub.html",          ["分析"],   []),
    ("雷达看板",   "radar_hub.html",             ["雷达"],   []),
    ("政策中心",   "policy_center_v4.html",      ["政策"],   []),
    ("行业新闻",   "industry_news_embedded.html",["新闻"],   []),
    ("竞品比对",   "strategy_hub.html",          ["战略"],   []),
    ("集团监控",   "strategy_intel.html",        ["监控"],   []),
    ("直通客户",   "customer_hub.html",          ["客户"],   []),
    ("历史数据",   "archive_v3.html",            ["历史", "数据"], []),
]


def start_server(pkg_root, port):
    handler = partial(SimpleHTTPRequestHandler, directory=pkg_root)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8891)
    ap.add_argument("--pkg", default="dist-miaoda-test")
    args = ap.parse_args()

    pkg_root = os.path.abspath(os.path.join(BASE, "..", args.pkg))
    if not os.path.isdir(pkg_root):
        print("[nav-semantic] ❌ 发布包目录不存在: %s" % pkg_root)
        return 1
    missing_page = [n[1] for n in NAV if not os.path.isfile(os.path.join(pkg_root, n[1]))]
    if missing_page:
        print("[nav-semantic] ❌ 发布包缺少落地页: %s" % missing_page)
        return 1

    httpd = start_server(pkg_root, args.port)
    base = "http://127.0.0.1:%d" % args.port
    print("[nav-semantic] 起本地服务 %s -> %s" % (base, pkg_root))

    fails = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            for label, page, expect, forbid in NAV:
                url = "%s/%s" % (base, page)
                try:
                    pg = b.new_page()
                    pg.goto(url, wait_until="domcontentloaded", timeout=30000)
                    pg.wait_for_timeout(500)
                    title = pg.title() or ""
                    pg.close()
                except Exception as e:  # noqa: BLE001
                    fails.append((label, page, "PAGE_ERROR", str(e)[:120], title if 'title' in dir() else ''))
                    continue
                miss = [k for k in expect if k not in title]
                spilled = [k for k in forbid if k in title]
                if miss or spilled:
                    fails.append((label, page, "MISMATCH", title,
                                 ("缺:%s" % miss if miss else "") + (" 含禁词:%s" % spilled if spilled else "")))
                else:
                    print("[nav-semantic] ✅ %-8s %-34s title=《%s》" % (label, page, title))
            b.close()
    finally:
        httpd.shutdown()

    if fails:
        print("\n[nav-semantic] ⛔ 入口语义错配 %d 处（fail-closed，不发布）:" % len(fails))
        for label, page, kind, title, extra in fails:
            print("  - [%s] %s (%s) title=《%s》 %s" % (kind, label, page, title, extra))
        return 1

    print("\n[nav-semantic] ✅ 全部 %d 个关键入口语义一致。" % len(NAV))
    return 0


if __name__ == "__main__":
    sys.exit(main())
