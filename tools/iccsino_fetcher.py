#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ICC鑫椤数据中心 取数模块 (数据源 = iccdatacenter.iccsino.com.cn)
============================================================
用已保存的登录态(storage_state.json) 打开 userdatalist/<id> 页面, 解析价格表格。
产出结构与 smm_crawler.py 兼容的列表: 每项 = {品名, 规格, 产地, 最低价, 最高价, 平均价, 单位, 日期, 备注}
单位 = 万元/吨 (ICC 直接给万元/吨, 无需换算)

用法:
  python iccsino_fetcher.py                         # 抓默认试点三页(569/440/650), 输出 iccsino_prices_<ts>.json
  python iccsino_fetcher.py --pages 569,440,650     # 指定页面 id
  python iccsino_fetcher.py --date 2026-11-18       # 指定日期(页面默认取全部, 过滤出该日期)
  python iccsino_fetcher.py --date-range 2026-11-10 2026-11-18   # 取日期区间(用于回补历史)
  python iccsino_fetcher.py --dry                    # 不写 json 文件, 仅打印
"""
import argparse
import io
import json
import os
import sys
import time
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS_PATH = os.path.join(ROOT, "_sources", "iccsino_session", "storage_state.json")
BASE = "http://iccdatacenter.iccsino.com.cn"

# 试点页面: id -> (品名, [要提取的规格关键词])
# 规格关键词用于从页面行中筛选目标品种; None=全取
PAGES = {
    "569": ("电解液", [
        "动力磷酸铁锂", "储能磷酸铁锂", "动力三元", "三元/圆柱/2200mAh", "三元/圆柱/2600mAh",
        "高电压（4.35V）", "高电压（4.4V）", "高电压（>4.4V）",
    ]),
    "440": ("六氟磷酸锂", ["国产(长协)", "主流市场", "出口"]),
    "650": ("LiFSI", ["固态", "液态"]),
}

# 列顺序 (页面表格固定): 序号, 当前日期, 规格, 产地, 今日最低价格, 今日最高价格, 今日均价, 单位, 结算币种, 备注
COL_MAP = {
    "日期": 1, "规格": 2, "产地": 3,
    "最低价": 4, "最高价": 5, "均价": 6, "单位": 7, "备注": 9,
}


def ensure_session():
    if not os.path.exists(SS_PATH):
        sys.exit(f"❌ 未找到登录态 {SS_PATH}\n请先运行: python tools/_iccsino_login_dump.py 完成扫码登录")
    with open(SS_PATH, encoding="utf-8") as f:
        d = json.load(f)
    if not d.get("cookies") and not d.get("origins"):
        sys.exit(f"❌ 登录态文件为空, 需重新扫码登录: python tools/_iccsino_login_dump.py")
    return SS_PATH


def parse_table_rows(page_text):
    """从页面表格文本解析行。页面文本以制表符分隔列, 行以换行分隔。"""
    rows = []
    for line in page_text.split("\n"):
        parts = line.split("\t")
        if len(parts) < 8:
            continue
        # 判断是否价格表行: 第2列是日期(yyyy-mm-dd)
        if not parts[1].strip() or len(parts[1].strip()) != 10 or "-" not in parts[1]:
            continue
        try:
            datetime.strptime(parts[1].strip(), "%Y-%m-%d")
        except Exception:
            continue
        rows.append(parts)
    return rows


def parse_price_page(page_id, page, target_date=None, date_range=None, spec_filter=None):
    """打开 userdatalist/<id>, 解析价格表行.
    返回 [{品名,规格,产地,最低价,最高价,平均价,单位,日期,备注}]
    """
    url = f"{BASE}/userdatalist/{page_id}?channel=dc&is_virtual=0"
    page.goto(url, timeout=25000, wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    text = page.evaluate("() => document.body ? document.body.innerText : ''")
    rows = parse_table_rows(text)

    items = []
    for parts in rows:
        date = parts[COL_MAP["日期"]].strip()
        spec = parts[COL_MAP["规格"]].strip() if len(parts) > COL_MAP["规格"] else ""
        prod = parts[COL_MAP["产地"]].strip() if len(parts) > COL_MAP["产地"] else ""
        low = parts[COL_MAP["最低价"]].strip() if len(parts) > COL_MAP["最低价"] else ""
        high = parts[COL_MAP["最高价"]].strip() if len(parts) > COL_MAP["最高价"] else ""
        avg = parts[COL_MAP["均价"]].strip() if len(parts) > COL_MAP["均价"] else ""
        unit = parts[COL_MAP["单位"]].strip() if len(parts) > COL_MAP["单位"] else ""
        remark = parts[COL_MAP["备注"]].strip() if len(parts) > COL_MAP["备注"] else ""
        # 日期过滤
        if target_date and date != target_date:
            continue
        if date_range:
            d0, d1 = date_range
            if not (d0 <= date <= d1):
                continue
        # 规格过滤: 关键标识可出现在 规格列 或 产地列(如六氟: 国产(长协)/export 在产地列)
        identify = (spec + "|" + prod)
        if spec_filter:
            match = False
            for fk in spec_filter:
                # 直接包含(规格列)
                if fk in identify or identify in fk:
                    match = True; break
                # 全角 > 兼容(高压 >4.4V)
                fkfull = fk.replace(">", "＞")
                if fkfull in identify:
                    match = True; break
            if not match:
                continue
        def num(v):
            try:
                return float(v)
            except Exception:
                return None
        items.append({
            "品名": PAGES.get(page_id, [str(page_id)])[0],
            "规格": spec,
            "产地": prod,
            "最低价": num(low),
            "最高价": num(high),
            "平均价": num(avg),
            "单位": unit or "万元/吨",
            "日期": date,
            "备注": remark,
        })
    return items


def fetch_all(page_ids, target_date=None, date_range=None):
    """用登录态打开页面抓取. 返回 ({page_id: [items]}, err)"""
    from playwright.sync_api import sync_playwright
    ss = ensure_session()
    result = {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True,
                                        args=["--ignore-certificate-errors"])
            ctx = browser.new_context(ignore_https_errors=True, storage_state=ss)
            page = ctx.new_page()
            for pid in page_ids:
                items = parse_price_page(pid, page, target_date, date_range,
                                         PAGES.get(pid, [None])[1])
                result[pid] = items
                print(f"  [{pid}] {PAGES.get(pid,[''][0])}: 解析到 {len(items)} 条")
            browser.close()
        return result, None
    except Exception as e:
        import traceback
        return result, f"{e}\n{traceback.format_exc()}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="569,440,650", help="逗号分隔的 userdatalist 页面 id")
    ap.add_argument("--date", default=None, help="yyyy-mm-dd 只取该日期")
    ap.add_argument("--date-range", nargs=2, default=None, metavar=("D0", "D1"))
    ap.add_argument("--dry", action="store_true", help="不写 json, 仅打印")
    ap.add_argument("--out", default=None, help="输出 json 路径(默认 iccsino_prices_<ts>.json)")
    args = ap.parse_args()

    page_ids = [p.strip() for p in args.pages.split(",") if p.strip()]
    result, err = fetch_all(page_ids, args.date, args.date_range)
    if err:
        print("❌ 取数失败:", err[:800])
        sys.exit(2)

    # 展平
    all_items = []
    for pid, items in result.items():
        for it in items:
            it["page_id"] = pid
            all_items.append(it)

    print(f"\n== 共取到 {len(all_items)} 条 ==")
    for it in all_items:
        print(f"  {it['日期']} | {it['品名']} | {it['规格']} | {it['产地']} "
              f"| 低{it['最低价']} 高{it['最高价']} 均{it['平均价']} {it['单位']}")

    if args.dry:
        return
    out = args.out or os.path.join(ROOT, f"iccsino_prices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(all_items, f, ensure_ascii=False, indent=2)
    print(f"\n[已写] {out}")


if __name__ == "__main__":
    main()
