# -*- coding: utf-8 -*-
"""
_weekly_roll.py — 竞品周度总结「滚动到基础文件」脚本（方案A治本）

背景：自动化任务 b02f67a4 每周五生成 weekly_summary_<bu>_YYYYMMDD.js（日期版本），
但各 expand 页硬编码引用固定基础文件 weekly_summary_<bu>.js（停在 11 月初）。
本脚本把每个 BU 最新日期版本滚动覆盖到基础文件，并统一 bump 页面版本戳，
使页面自动显示每周最新一期。ROOT + dist-miaoda-test 两副本同步（dist 为发布目标，gitignore 不入库）。

用法：
  python tools/_weekly_roll.py                    # 自动选每个 BU 最新日期版本
  python tools/_weekly_roll.py --date 20261127    # 强制滚动到指定期
  python tools/_weekly_roll.py --bu czly,lpsd     # 只处理部分 BU
  python tools/_weekly_roll.py --version 20261201 # 指定版本戳（默认=运行日期 YYYYMMDD）
"""
import os, re, sys, glob, argparse, datetime, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist-miaoda-test")

BUS = ["czly", "lpsd", "felt", "sjl", "sdmd", "kls", "lhy", "bych", "dhx"]
# 各 BU 的活跃承载页（czly 走 strategy_dashboard_expand.html，其余走各自 <bu> 页）
CARRIER = {
    "czly": "strategy_dashboard_expand.html",
    "lpsd": "strategy_dashboard_expand_lpsd.html",
    "felt": "strategy_dashboard_expand_felt.html",
    "sjl":  "strategy_dashboard_expand_sjl.html",
    "sdmd": "strategy_dashboard_expand_sdmd.html",
    "kls":  "strategy_dashboard_expand_kls.html",
    "lhy":  "strategy_dashboard_expand_lhy.html",
    "bych": "strategy_dashboard_expand_bych.html",
    "dhx":  "strategy_dashboard_expand_dhx.html",
}

# 匹配 <script src="weekly_summary_<bu>.js"  可能带 ?v=...   >
SCRIPT_RE = re.compile(r'(src="weekly_summary_<BU>\.js)(\?v=[^"]*)?(")')


def pick_latest(bu, date):
    if date:
        p = os.path.join(ROOT, f"weekly_summary_{bu}_{date}.js")
        return p if os.path.exists(p) else None
    cands = glob.glob(os.path.join(ROOT, f"weekly_summary_{bu}_20*.js"))
    # 排除基础文件本身，只挑带日期后缀的
    cands = [c for c in cands if re.search(r"_(\d{8})\.js$", c)]
    if not cands:
        return None
    cands.sort(key=lambda c: re.search(r"_(\d{8})\.js$", c).group(1))
    return cands[-1]


def bump_version(html_path, bu, ver):
    pat = re.compile(r'(src="weekly_summary_' + bu + r'\.js)(\?v=[^"]*)?(")')
    if not os.path.exists(html_path):
        return False, 0
    with open(html_path, "r", encoding="utf-8") as f:
        s = f.read()
    new_s, n = pat.subn(r'\1?v=' + ver + r'\3', s)
    if new_s != s:
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(new_s)
    return True, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="强制滚动到某期 YYYYMMDD")
    ap.add_argument("--bu", default=None, help="逗号分隔 BU 子集")
    ap.add_argument("--version", default=None, help="版本戳(默认运行日期)")
    args = ap.parse_args()

    ver = args.version or datetime.date.today().strftime("%Y%m%d")
    bus = args.bu.split(",") if args.bu else BUS
    changed = []
    for bu in bus:
        if bu not in CARRIER:
            print(f"[skip] 未知 BU: {bu}")
            continue
        src = pick_latest(bu, args.date)
        if not src:
            print(f"[skip] {bu}: 未找到日期版本文件（--date={args.date}）")
            continue
        base_root = os.path.join(ROOT, f"weekly_summary_{bu}.js")
        base_dist = os.path.join(DIST, f"weekly_summary_{bu}.js")

        # 校验源 JS 语法（有 node 才查）
        if shutil_which("node"):
            r = subprocess.run(["node", "--check", src], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"[FAIL] {bu}: node --check 失败: {r.stderr.strip()[:200]}")
                continue

        import shutil
        shutil.copyfile(src, base_root)
        if os.path.exists(DIST):
            shutil.copyfile(src, base_dist)

        # bump 版本戳（ROOT + dist）
        cp_root = os.path.join(ROOT, CARRIER[bu])
        cp_dist = os.path.join(DIST, CARRIER[bu])
        _, n_root = bump_version(cp_root, bu, ver)
        _, n_dist = bump_version(cp_dist, bu, ver)

        print(f"[OK] {bu}: {os.path.basename(src)} -> {os.path.basename(base_root)} (v={ver}, "
              f"carrier bump root={n_root} dist={n_dist})")
        changed.append(bu)
    print("\n完成，共处理 BU:", ", ".join(changed) or "无")


def shutil_which(name):
    import shutil
    return shutil.which(name)


if __name__ == "__main__":
    main()
