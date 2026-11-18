#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
电解液价格「反推」自动同步到飞书多维表 (Pilot) -- 数据源 = 鑫椤 ICC数据中心
================================================
⚠️ 数据源(2026-11-18 用户确认): 电解液多维表 P9gdbmJ8vaWYAms2zXbcNrMwn5d 的真实数据源是
   **鑫椤 ICC 数据中心 (http://iccdatacenter.iccsino.com.cn)**, 不是 SMM。
   取数链路: Playwright 注入已登录的 storage_state(_sources/iccsino_session/storage_state.json)
   → 打开 userdatalist/<id> 页面 → 明文价格表(多种序列) 直接万元/吨。

思路: 不再依赖用户下载"带锁"的源文件, 而是:
  1. 用已登录会话(微信扫码捕获的 storage_state) Playwright 打开 ICC 各价格页取数
  2. 按"ICC页+规格 -> 多维表价格表"映射 + 字段名(运行时从 field-list 识别)
  3. 检查目标表最新日期, 当日已存在则跳过, 否则 record-batch-create 写回
用法:
  python electrolyte_reverse_sync.py                              # 现场抓ICC+干跑预览(不写)
  python electrolyte_reverse_sync.py --write                      # 抓取+真写回多维表
  python electrolyte_reverse_sync.py --json iccsino_prices_*.json # 复用已抓JSON, 不重抓
  python electrolyte_reverse_sync.py --date yyyy-mm-dd            # 指定日期
  python electrolyte_reverse_sync.py --coverage                   # 覆盖率报告
依赖: Playwright + 本机Chrome; lark-cli 在 PATH; 需先运行 tools/_iccsino_login_dump.py 取得登录态.
"""
import argparse
import json
import glob
import os
import subprocess
import sys
import io
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE_TOKEN = "P9gdbmJ8vaWYAms2zXbcNrMwn5d"
LARK = None  # 在 main 里探测
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICC_FETCHER = os.path.join(ROOT, "tools", "iccsino_fetcher.py")

# lark-cli = node <run.js>; 直接调用 node 避免依赖 .cmd 包装
_NODE = r"C:\Users\1\.workbuddy\binaries\node\versions\22.22.2-6\node.exe"
_RUNJS = r"C:\Users\1\.workbuddy\binaries\node\cli-connector-packages\node_modules\@larksuite\cli\scripts\run.js"

# 反推目标: ICC(userdatalist 页面id, 规格关键字) -> 多维表
# 字段名不硬编码! 运行时由 resolve_schema() 按名称语义(日期/最低/最高/均价)从 field-list 自动识别
# div: 取数值 -> 表单位 的除数。ICC 直接给 万元/吨 => div=1 (SMM才是 元/吨 div=10000)
TARGETS = [
    {  # 电解液-铁锂动力
        "icc": ("569", "动力磷酸铁锂"),
        "table": "tblMzzYj2zrVMXFi", "table_name": "电解液价格-磷酸铁锂动力型",
        "div": 1, "round_dp": 2,
    },
    {  # 电解液-铁锂储
        "icc": ("569", "储能磷酸铁锂"),
        "table": "tblfPwOh84u3oIcy", "table_name": "电解液价格-磷酸铁锂储能型",
        "div": 1, "round_dp": 2,
    },
    {  # 电解液-三元动力
        "icc": ("569", "动力三元"),
        "table": "tblorWdZYXmux59d", "table_name": "电解液价格-三元动力型",
        "div": 1, "round_dp": 2,
    },
    {  # 电解液-圆柱2200
        "icc": ("569", "三元/圆柱/2200mAh"),
        "table": "tblkXjwzdFSsmAYg", "table_name": "电解液价格-圆柱2200mAh",
        "div": 1, "round_dp": 2,
    },
    {  # 电解液-圆柱2600
        "icc": ("569", "三元/圆柱/2600mAh"),
        "table": "tblOIQ95v9BG9LhI", "table_name": "电解液价格-圆柱2600mAh",
        "div": 1, "round_dp": 2,
    },
    {  # 高压电解液-4.35V
        "icc": ("569", "高电压（4.35V）"),
        "table": "tblwM10KCZhtjnZd", "table_name": "高压电解液-4.35V",
        "div": 1, "round_dp": 2,
    },
    {  # 高压电解液-4.4V
        "icc": ("569", "高电压（4.4V）"),
        "table": "tblSWMN9bR9H7Nfk", "table_name": "高压电解液-4.4V",
        "div": 1, "round_dp": 2,
    },
    {  # 高压电解液-＞4.4V
        "icc": ("569", "高电压（>4.4V）"),
        "table": "tbltmQ1BCzXjMPXG", "table_name": "高压电解液-＞4.4V",
        "div": 1, "round_dp": 2,
    },
    {  # 六氟-主流市场
        "icc": ("440", "主流市场"),
        "table": "tbl8CPxpRet7NWI4", "table_name": "溶质价格-六氟主流市场",
        "div": 1, "round_dp": 2,
    },
    {  # 六氟-出口
        "icc": ("440", "出口"),
        "table": "tblxjuKY4uFX4rL4", "table_name": "溶质价格-六氟出口",
        "div": 1, "round_dp": 2,
    },
    {  # LiFSI-固态
        "icc": ("650", "固态"),
        "table": "tbliwapBBGtB0RSy", "table_name": "溶质价格-LiFSI-固态",
        "div": 1, "round_dp": 2,
    },
    {  # LiFSI-液态
        "icc": ("650", "液态"),
        "table": "tblDw3zmMBo277R7", "table_name": "溶质价格-LiFSI-液态",
        "div": 1, "round_dp": 2,
    },
    # 注: FEC(tbl51Aj1J8FrkqlT 当前为空, ICC页628)、PS(630) 暂缓;
    #     六氟国产长协(440)多维表无对应表; VC ICC页619 待接.
]


def resolve_schema(table_id):
    """运行时从 field-list 按名称语义识别 日期/最低/最高/均价 四个字段及其类型.
    返回 dict or None(缺关键字段时). 这正是"根据里面的字段"反推的核心. """
    d = run_lark(["base", "+field-list",
                  "--base-token", BASE_TOKEN, "--table-id", table_id, "--format", "json"])
    try:
        fields = d.get("data", {}).get("fields", [])
    except Exception:
        return None
    if not fields:
        return None
    def find(*kws, **pred):
        for f in fields:
            raw = f.get("name") or ""
            nm = raw.strip()  # 去空格用于语义匹配; 写回须用 raw(原字段名含空格, 否则 lark-cli 精确匹配 not_found)
            if all(k in nm for k in kws):
                if all(pred.get(k) is None or f.get("type") == pred[k] for k in pred):
                    return raw, f.get("type")
        return None, None
    date_f, _ = find("日期")
    if not date_f:
        # 兜底: 取类型为 datetime 的字段
        for f in fields:
            if f.get("type") == "datetime":
                date_f = f.get("name") or ""; break
    low_f, low_t = find("最低"); 
    if not low_f: low_f, low_t = find("低")
    high_f, high_t = find("最高")
    if not high_f: high_f, high_t = find("高")
    avg_f, avg_t = find("均价")
    if not avg_f: avg_f, avg_t = find("平均")
    if not (date_f and low_f and high_f and avg_f):
        return None
    return {"date_f": date_f, "low_f": low_f, "high_f": high_f, "avg_f": avg_f,
            "low_t": low_t, "high_t": high_t, "avg_t": avg_t}


def _rnd(v, dp):
    """half-up 四舍五入到 dp 位小数"""
    q = Decimal("1").scaleb(-dp)
    return float(Decimal(str(v)).quantize(q, rounding=ROUND_HALF_UP))


def _fmt_cell(v, t, div, dp):
    """按字段类型格式化 CellValue"""
    val = float(v) / div if div else float(v)
    if t == "text":
        return f"{_rnd(val, dp):.{dp}f}" if dp is not None else str(val)
    return _rnd(val, dp) if dp is not None else val


def run_lark(args):
    cmd = [_NODE, _RUNJS] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(r.stdout or "{}")
    except Exception:
        return {"raw": r.stdout, "err": r.stderr}


def latest_date(table_id):
    """返回目标表最新(降序)的日期字符串, 无记录返回 None"""
    d = run_lark(["base", "+record-list",
                  "--base-token", BASE_TOKEN, "--table-id", table_id,
                  "--page-size", "1", "--sort-json", '[{"field":"日期","desc":true}]',
                  "--format", "json"])
    try:
        data = d.get("data", {}).get("data", [])
        fields = d.get("data", {}).get("fields", [])
        if not data:
            return None
        row = dict(zip(fields, data[0]))
        for k, v in row.items():
            if "日" in k or "文本" in k:
                if isinstance(v, str) and "T" in v:
                    return v[:10]
                return str(v)[:10]
        return None
    except Exception:
        return None


def fetch_icc(payload_json=None):
    """payload_json 为 None 则现场跑 iccsino_fetcher, 否则复用它产出的 JSON 文件.
    返回 (items_list, err)"""
    if payload_json:
        with open(payload_json, encoding="utf-8") as f:
            data = json.load(f)
            # 兼容两种情况: 直接列表, 或 {page_id: [items]}(按 page_id 展平)
            if isinstance(data, dict):
                items = []
                for pid, lst in data.items():
                    for it in lst:
                        it = dict(it); it["page_id"] = pid
                        items.append(it)
                return items, None
            return data, None
    # 现场跑 iccsino_fetcher
    py = sys.executable
    out = os.path.join(ROOT, "iccsino_prices_run.json")
    r = subprocess.run([py, ICC_FETCHER,
                        "--out", out], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        return None, f"iccsino_fetcher 失败 exit={r.returncode}: {r.stderr[:800] or r.stdout[:800]}"
    if not os.path.exists(out):
        return None, "iccsino_fetcher 未产出 json"
    with open(out, encoding="utf-8") as f:
        return json.load(f), None


def build_plan(icc_items, target_date):
    """生成写回计划: 每条 = {target, record(dict 字段->值), dry_line}
    字段名与类型运行时由 resolve_schema() 从多维表真实 schema 识别.
    icc_items: iccsino_fetcher 产出的列表, 每项含 page_id/规格/产地/最低价/最高价/平均价"""
    # 标识匹配: (page_id, 规格) 或 (page_id, 产地) 皆可 —— 六氟的标识在产地列
    by = {}
    for it in icc_items:
        pid = str(it.get("page_id", ""))
        for key_col in ("规格", "产地"):
            key = it.get(key_col)
            if key:
                by.setdefault((pid, key), it)
    plan = []
    missing = []
    for t in TARGETS:
        pid, spec = t["icc"]
        item = by.get((pid, spec))
        if item is None:
            missing.append(t["table_name"])
            continue
        sch = resolve_schema(t["table"])
        if sch is None:
            print(f"  ⚠ {t['table_name']}: 无法从字段识别日期/价字段, 跳过")
            continue
        low = item.get("最低价"); high = item.get("最高价"); avg = item.get("平均价")
        dp = t.get("round_dp", 2)
        record = {
            sch["date_f"]: target_date,
            sch["low_f"]: _fmt_cell(low, sch["low_t"], t["div"], dp),
            sch["high_f"]: _fmt_cell(high, sch["high_t"], t["div"], dp),
            sch["avg_f"]: _fmt_cell(avg, sch["avg_t"], t["div"], dp),
        }
        plan.append({"table": t["table"], "table_name": t["table_name"], "record": record,
                     "schema": sch, "latest": latest_date(t["table"])})
    return plan, missing


def coverage():
    """扫描电解液多维表全部表, 标注反推覆盖率. """
    d = run_lark(["base", "+table-list", "--base-token", BASE_TOKEN, "--format", "json"])
    tables = d.get("data", {}).get("tables", [])
    table_ids = {t["table"] for t in TARGETS}
    print(f"== 电解液多维表共 {len(tables)} 张表 ==")
    price_kw = ("价格", "溶质", "高压", "圆柱", "添加剂")
    for t in sorted(tables, key=lambda x: x["name"]):
        nm, tid = t["name"], t["id"]
        cnt = t.get("records_count", 0)
        if tid in table_ids:
            tag = "✅ 自动反推(ICC已登录)"
        elif "产量" in nm or "出口" in nm:
            tag = "🔒 产量/出口,付费报告,无法自动"
        elif price_kw and any(k in nm for k in price_kw):
            tag = "⚠️ 价格序列,ICC未接入"
        else:
            tag = "🔒 其他,需手动"
        print(f"  {tag:22s} | {nm} | {cnt}条")
    print("\n说明: ✅=本工具可直接自动写回(ICC已登录); ⚠️=价格序列,ICC对应页面尚未接入映射;")
    print("        🔒=产量/排名/出口类, 来自付费行业报告, 无法自动取数.")


def main():
    global LARK
    LARK = [_NODE, _RUNJS]
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="真写回多维表(默认只预览)")
    ap.add_argument("--json", help="复用已抓取的 iccsino_prices_*.json, 不重抓")
    ap.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"), help="要写入的日期(yyyy-mm-dd)")
    ap.add_argument("--coverage", action="store_true", help="打印电解液多维表反推覆盖率, 不写入")
    args = ap.parse_args()

    if args.coverage:
        coverage()
        return

    target_date = args.date

    icc, err = fetch_icc(args.json)
    if icc is None:
        print(f"❌ 取数失败: {err}")
        sys.exit(2)

    plan, missing = build_plan(icc, target_date)
    print(f"== 目标日期: {target_date} | 可用品种 {len(TARGETS)} 条 ==")
    to_write = []
    skip_exist = 0
    for p in plan:
        latest = p["latest"]
        if latest and latest >= target_date:
            print(f"  ⏭ {p['table_name']}: 已有 {latest} 记录, 跳过(防重复)")
            skip_exist += 1
            continue
        to_write.append(p)
        s = p["schema"]
        print(f"  📝 {p['table_name']} (最新 {latest or '空'}) "
              f"[字段: {s['date_f']}/{s['low_f']}/{s['high_f']}/{s['avg_f']}]")
        print(f"       {json.dumps(p['record'], ensure_ascii=False)}")
    if missing:
        print(f"  ⚠ 无对应ICC规格,跳过: {missing}")

    print(f"\n== 将新增 {len(to_write)} 条 (跳过重复 {skip_exist}) ==")
    if not args.write:
        print("\n[干跑] 未写入。确认无误后加 --write 真写回。")
        return

    for p in to_write:
        payload = json.dumps({"create_records": [p["record"]]}, ensure_ascii=False)
        r = run_lark(["base", "+record-batch-create",
                      "--base-token", BASE_TOKEN, "--table-id", p["table"],
                      "--json", payload, "--format", "json"])
        ok = r.get("ok")
        print(f"  {'✅' if ok else '❌'} 写入 {p['table_name']}: {json.dumps(r, ensure_ascii=False)[:200]}")
    print("\n完成。")


if __name__ == "__main__":
    main()
