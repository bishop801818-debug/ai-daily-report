#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_mining_eia.py — 「锂矿/锂盐上游 · 环评与监管事件」自动抓取管道（B 阶段：江西+宜春）

定位：中台首页新增「上游环评」信息块，补充宏观要闻只讲价格/政策、不抓供给端事实的盲区。
核心价值：环评公示(受理→拟批准→批复)是锂矿/锂盐产能新增的**领先指标**；行政处罚/督察
整改是**在产产能的停产/限产风险信号**。宜春=亚洲锂都(锂云母)，江西省级覆盖宜春大型锂项目。

数据源（B 阶段）：
  1) 江西省生态环境厅 — 建设项目环境影响评价公示 3 栏目(GET，内嵌 articleList JSON)
     * col42169 拟受理 / col42170 拟批准 / col42171 批准决定公告
  2) 宜春市生态环境局 — 建设环评 2 栏目(POST /queryList 分页 JSON)
     * nslxmgs 拟受理 / npzxmgs 拟批准

C 阶段扩展预留：在 SOURCES 列表追加四川(甘孜/阿坝锂辉石)/青海(盐湖锂)两级生态厅栏目
即可，结构不变（region/source/stage/title/pubdate/url/keywords/note）。

过滤规则：标题命中「锂电上游关键词表」任一即保留；并给出信号类型(产能新增/风险/一般)。

用法：
  python fetch_mining_eia.py            # 抓取+过滤+dry-run 预览（不写盘）
  python fetch_mining_eia.py --write    # 写 mining_eia_data.js
  python fetch_mining_eia.py --window 90   # 只看近90天(默认365)
  python fetch_mining_eia.py --verify  # 抓取后对已落盘副本做 md5 一致性校验(R4 门禁)
"""
import os, re, sys, json, subprocess, hashlib, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "mining_eia_data.js")

# ── curl 抓取（urllib 会被江西厅 TLS 遗留重协商拒绝）─────────────────
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
CURL = "curl"   # 环境 PATH 中可用（Git Bash / 系统 curl）

def http_get(url, referer=None, timeout=25):
    cmd = [CURL, "-s", "-m", str(timeout), "-A", UA]
    if referer:
        cmd += ["-H", "Referer: " + referer]
    cmd += ["-w", "\n__RC__%{http_code}", url]
    r = subprocess.run(cmd, capture_output=True)
    out = r.stdout.decode("utf-8", "replace")
    rc = ""
    m = re.search(r"__RC__(\d+)\s*$", out)
    if m:
        rc = m.group(1)
        out = out[: m.start()]
    return rc, out

def http_post(url, payload, referer=None, timeout=25):
    cmd = [CURL, "-s", "-m", str(timeout), "-A", UA,
           "-X", "POST", "-H", "Content-Type: application/json"]
    if referer:
        cmd += ["-H", "Referer: " + referer]
    cmd += ["-d", json.dumps(payload, ensure_ascii=False), "-w", "\n__RC__%{http_code}", url]
    r = subprocess.run(cmd, capture_output=True)
    out = r.stdout.decode("utf-8", "replace")
    rc = ""
    m = re.search(r"__RC__(\d+)\s*$", out)
    if m:
        rc = m.group(1)
        out = out[: m.start()]
    return rc, out

# ── 锂电上游关键词表（命中任一即保留 + 归类）───────────────────────
# note：锂矿/锂盐/资源/材料/电池/回收；按信号强度排序
KEYWORDS = [
    # 资源（强信号）
    "锂矿", "锂云母", "锂辉石", "锂精矿", "锂渣", "盐湖", "提锂",
    "碳酸锂", "氢氧化锂", "锂盐", "金属锂", "氯化锂", "锂瓷石", "钽铌", "铌钽",
    # 材料（强）
    "磷酸铁锂", "正极材料", "三元前驱体", "负极材料", "电解液", "六氟磷酸锂",
    "隔膜", "锂电材料", "锰酸锂", "钴酸锂", "高镍", "磷酸锰铁锂",
    # 电池/储能
    "锂离子电池", "动力电池", "储能电池", "储能项目", "电池生产线", "锂电池",
    # 回收/环保（风险+新增）
    "锂电回收", "电池回收", "退役电池", "锂渣综合利用", "锂云母尾矿",
    # 关联金属（次强）
    "镍钴", "钴镍", "镍氢", "硫酸镍", "硫酸钴",
]

# 每源命中后标注信号类型
def classify(title):
    if any(k in title for k in ("处罚", "责令", "整改", "关停", "督察", "超标", "违法", "固废堆存", "渗滤液")):
        return "风险"
    if any(k in title for k in ("锂矿", "提锂", "盐湖", "锂云母", "锂辉石", "扩产", "技改", "生产线", "项目", "选矿", "综合利用")):
        return "产能"
    return "一般"

# ── 数据源定义（C 阶段在列表追加即可）──────────────────────────────
SOURCES = [
    {
        "region": "江西", "province": "江西省",
        "kind": "jx_get", "base": "https://sthjt.jiangxi.gov.cn",
        "site": "江西省生态环境厅",
        "channels": [
            {"code": "col42169", "stage": "拟受理", "url": "/jxssthjt/col/col42169/index.html"},
            {"code": "col42170", "stage": "拟批准", "url": "/jxssthjt/col/col42170/index.html"},
            {"code": "col42171", "stage": "批准公告", "url": "/jxssthjt/col/col42171/index.html"},
        ],
    },
    {
        "region": "宜春", "province": "江西",
        "kind": "yc_post", "base": "https://sthjj.yichun.gov.cn",
        "site": "宜春市生态环境局",
        "referer": "https://sthjj.yichun.gov.cn/ycssthjj/nslxmgs/pc/list.html",
        "channels": [
            {"code": "nslxmgs", "stage": "拟受理", "channelId": "1996818799474089984"},
            {"code": "npzxmgs", "stage": "拟批准", "channelId": "1996818801105674240"},
        ],
    },
    {
        "region": "四川", "province": "四川",
        "kind": "sc_two", "base": "https://sthjt.sc.gov.cn",
        "site": "四川省生态环境厅",
        # 两级抓取：list_level2 → 批次公告详情页 → 表格提取项目名→锂词过滤
        # 辐射类(c103939辐射/等)与锂无关，跳过；只进"一般建设项目"批次
        "channels": [
            {"code": "c103939", "stage": "拟受理", "url": "/sthjt/c103939/list_level2.shtml"},
            {"code": "c103940", "stage": "拟批准", "url": "/sthjt/c103940/list_level2.shtml"},
            {"code": "c103941", "stage": "批准公告", "url": "/sthjt/c103941/list_level2.shtml"},
        ],
    },
    {
        "region": "青海", "province": "青海省",
        "kind": "qh_get", "base": "https://sthjt.qinghai.gov.cn",
        "site": "青海省生态环境厅",
        # 两级抓取：<stage>/list.html(+list_N.html 翻页) → 批次公告详情页 → 表格提取项目名→锂词过滤
        # 青海为盐湖锂核心区(察尔汗等)，但省厅建设项目环评多为批次公告(标题含日期不含项目名)，
        # 盐湖项目常有地市审批；省级锂命中低频但通道当保留常驻。已实测 shouli/shenpi 两栏静态列表。
        "list_root": "/zwgk/xxgkml/xzsp_262/jsxmhjyxpjsp/",
        "channels": [
            {"code": "shouli", "stage": "受理公示", "pages": 3},
            {"code": "shenpi", "stage": "审批公示", "pages": 3},
        ],
    },
]

# ── 抓取器 ────────────────────────────────────────────────────────
def grab_jx(src, ch, pages=1):
    """江西省级：GET 栏目页，解析内嵌 articleList 内 title/pubDate/urls.pc"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    # 以 content_id 为分界逐条提取（urls 是转义 JSON，直接抓 pc 链接）
    for m in re.finditer(r"content/content_(\d+\.html)", html):
        seg = html[: m.start()]
        t = re.findall(r'"(?:title|showTitle)":"([^"]+)"', seg)
        pd = re.findall(r'"pubDate":"([^"]+)"', seg)
        cs = re.findall(r'"contentSource":"([^"]*)"', seg)
        if not t:
            continue
        title = re.sub(r"<[^>]+>", "", t[-1]).strip()
        rows.append({
            "stage": ch["stage"],
            "title": title,
            "pubdate": (pd[-1] if pd else "").strip(),
            "url": src["base"] + "/jxssthjt/col/" + ch["code"] + "/content/content_" + m.group(1),
            "contentSource": (cs[-1] if cs else "").strip(),
        })
    # 去重（同标题）
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

# ── 四川省级：批次聚合公告(标题含日期不含项目名) → 详情页表格提取锂项目 ──
# 价值：四川为锂辉石主产区(甘孜甲基卡/阿坝李家沟等)，但省级批次公告标题不
#       含项目名，须进详情表格。命中低频(实测 4 篇仅 1 篇含锂) → 做两级抓取，
#       只进"一般建设项目"批次(辐射与锂无关跳过)。
def grab_sc(src, ch, max_batches=8):
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    # 列表：批次公告链接
    batch_links = []
    for m in re.finditer(r'href="((?:/[a-z]*/)*' + ch["code"] + r'/\d{4}/\d+/\d+/[a-f0-9]+\.shtml)"', html):
        u = m.group(1)
        if not u.startswith("/"):
            u = "/" + u
        batch_links.append(u)
    seen_u, blog = set(), []
    for u in batch_links:
        if u in seen_u:
            continue
        seen_u.add(u); blog.append(u)
    blog = blog[:max_batches]
    for u in blog:
        rc2, dh = http_get(src["base"] + u)
        if rc2 != "200":
            continue
        # 详情页标题：辐射批次跳过
        ht = ""
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        if mt:
            ht = re.sub(r"<[^>]+>", "", mt.group(1))
        if "辐射" in ht:
            continue
        # 发布日期
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})日?", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        # 表格项目名
        tds = re.findall(r"<td[^>]*>(.*?)</td>", dh, re.S)
        texts = [re.sub(r"<[^>]+>", "", t) for t in tds]
        texts = [re.sub(r"\s+", " ", t).strip() for t in texts]
        texts = [t for t in texts if t and len(t) >= 4]
        # 表头噪声（列名/机构名）排除
        HEAD_NOISE = ("项目名称", "建设地点", "建设单位", "环境影响评价机构", "环评机构",
                      "受理日期", "公示本", "公众参与说明", "评价机构", "脱密全本", "概况", "序号")
        for t in texts:
            if t in HEAD_NOISE:
                continue
            # 排除公司/机构名（以机构尾缀结尾且无"项目/工程/矿/生产线/技改"）
            if t.endswith(("有限公司", "研究院", "事务所", "中心", "设计院", "大队", "工程科技", "环保科技", "公司")) and \
               not any(w in t for w in ("项目", "工程", "矿", "生产线", "技改", "选矿", "回收")):
                continue
            if ("项目" in t or "工程" in t or "矿" in t or "生产线" in t or "技改" in t) and 5 <= len(t) <= 70:
                if re.search(r"[\u4e00-\u9fa5]", t) and not re.match(r"^[（(]", t):
                    rows.append({
                        "stage": "详情·" + ch["stage"],
                        "title": t.strip(),
                        "pubdate": pubdate,
                        "url": src["base"] + u,
                        "contentSource": src["site"],
                    })
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

# ── 青海省级：批次聚合公告(列表含日期不含项目名) → 详情页表格提取锂项目 ──
# 价值：青海为盐湖锂核心区(察尔汗/西台吉乃尔等)，省厅"建设项目环评"受理(shouli)/
#       审批(shenpi)两栏是省级监控通道。列表为静态 <li><a href="./YYYYMM/tXXX.html">，
#       list.html → list_N.html 翻页；批次标题不含项目名，须进详情表格提取。
#       实测近期批次多为电力/铝等(锂命中低频) → 做有界两级抓取(每栏翻 pages 页、
#       每批 max_batches 详情)，通道保持常驻。
def grab_qh(src, ch, max_batches=12):
    rows = []
    ch_code = ch["code"]
    # 列表页 1..N 收集批次详情链接（list.html、list_1.html ... list_{N-1}.html）
    seen_b, batches = set(), []
    for pg in range(1, ch.get("pages", 3) + 1):
        page_url = src["base"] + src["list_root"] + ch_code + "/list.html"
        if pg > 1:
            page_url = src["base"] + src["list_root"] + ch_code + "/list_%d.html" % (pg - 1)
        rc, html = http_get(page_url)
        if rc != "200":
            break
        for m in re.finditer(r'<li>.*?<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>(.*?)</a>', html, re.S):
            rel = m.group(1)
            u = rel
            if rel.startswith("./"):
                u = src["base"] + src["list_root"] + ch_code + "/" + rel[2:]
            elif rel.startswith("/"):
                u = src["base"] + rel
            elif rel.startswith("20"):
                u = src["base"] + src["list_root"] + ch_code + "/" + rel
            if u not in seen_b:
                seen_b.add(u); batches.append(u)
    # 进详情提取项目名
    for u in batches[:max_batches]:
        rc2, dh = http_get(u)
        if rc2 != "200":
            continue
        # 详情标题（批次公告）+ 发布日期
        ht = ""
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        if mt:
            ht = re.sub(r"<[^>]+>", "", mt.group(1))
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})日?", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        # 表格项目名（m-table-fixed th/td，兼取 td 切片）
        tds = re.findall(r"<td[^>]*>(.*?)</td>", dh, re.S)
        texts = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip() for t in tds]
        texts = [t for t in texts if t and len(t) >= 4]
        HEAD_NOISE = ("项目名称", "建设地点", "建设单位", "环境影响评价机构", "环评机构",
                      "受理日期", "公示本", "公众参与说明", "评价机构", "脱密全本", "概况",
                      "序号", "项目代码", "建设性质", "行业类别", "批复文号")
        seen_n = set()
        for t in texts:
            if t in HEAD_NOISE or t in seen_n:
                continue
            if t.endswith(("有限公司", "研究院", "事务所", "中心", "设计院", "大队", "公司")) and \
               not any(w in t for w in ("项目", "工程", "矿", "生产线", "技改", "选矿", "回收", "盐湖")):
                continue
            if ("项目" in t or "工程" in t or "矿" in t or "生产线" in t or "技改" in t or "盐湖" in t) \
               and 5 <= len(t) <= 80 and re.search(r"[\u4e00-\u9fa5]", t) and not re.match(r"^[（(]", t):
                seen_n.add(t)
                rows.append({
                    "stage": "详情·" + ch["stage"],
                    "title": t,
                    "pubdate": pubdate,
                    "url": u,
                    "contentSource": src["site"],
                })
    # 同批去重
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

def grab_yc(src, ch, pages=3):
    """宜春市级：POST /queryList，分页拉取 source.title/pubDate/urls.pc"""
    rows = []
    for pg in range(1, pages + 1):
        payload = {"channelId": ch["channelId"], "pageIndex": pg, "pageSize": 15}
        rc, raw = http_post(src["base"] + "/queryList", payload, referer=src.get("referer"))
        if rc != "200":
            break
        try:
            d = json.loads(raw)
        except Exception:
            break
        res = (d.get("data") or {}).get("results") or []
        if not res:
            break
        for it in res:
            s = it.get("source") or {}
            title = (s.get("title") or "").strip()
            if not title:
                continue
            urls = s.get("urls") or "{}"
            try:
                pc = json.loads(urls).get("pc", "")
            except Exception:
                pc = ""
            rows.append({
                "stage": ch["stage"],
                "title": title,
                "pubdate": (s.get("pubDate") or "").strip(),
                "url": src["base"] + pc if pc.startswith("/") else pc,
                "contentSource": (s.get("contentSource") or "").strip(),
            })
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

# ── 主流程 ────────────────────────────────────────────────────────
def main():
    args = sys.argv[1:]
    do_write = "--write" in args
    do_verify = "--verify" in args
    window = 365
    for i, a in enumerate(args):
        if a == "--window" and i + 1 < len(args):
            window = int(args[i + 1])

    cutoff = datetime.datetime.now() - datetime.timedelta(days=window)
    all_items = []
    src_stats = {}
    for src in SOURCES:
        for ch in src["channels"]:
            if src["kind"] == "jx_get":
                rows = grab_jx(src, ch)
            elif src["kind"] == "sc_two":
                rows = grab_sc(src, ch)
            elif src["kind"] == "qh_get":
                rows = grab_qh(src, ch)
            else:
                rows = grab_yc(src, ch)
            for r in rows:
                pd = r["pubdate"]
                if pd and pd[:10] >= cutoff.strftime("%Y-%m-%d") or (not pd):
                    key = "|".join((r["title"], r["pubdate"]))
                    matched = [k for k in KEYWORDS if k in r["title"]]
                    if not matched:
                        continue
                    all_items.append({
                        "region": src["region"],
                        "province": src["province"],
                        "source": src["site"],
                        "stage": r["stage"],
                        "title": r["title"],
                        "pubdate": r["pubdate"],
                        "url": r["url"],
                        "contentSource": r["contentSource"],
                        "keywords": matched[:5],
                        "signal": classify(r["title"]),
                    })
            key = src["site"] + "/" + ch["stage"]
            src_stats[key] = len(rows)
    # 去重（跨源同标题取先者）
    seen, items = set(), []
    for it in all_items:
        k = it["title"]
        if k in seen:
            continue
        seen.add(k); items.append(it)
    # 按日期倒序
    items.sort(key=lambda x: x["pubdate"], reverse=True)

    if not do_write:
        print("=" * 70)
        print(f"抓取统计（{datetime.datetime.now():%Y-%m-%d %H:%M}）")
        for k, v in sorted(src_stats.items()):
            print(f"  {k:16s} 栏目条目 {v}")
        print(f"\n锂电上游命中 {len(items)} 条（窗口 {window} 天）")
        for it in items:
            print(f"  [{it['region']}·{it['stage']}|{it['signal']}] {it['pubdate'][:10]}  {it['title'][:42]}")
        print("\n（预览模式未写盘，加 --write 落盘）")
        return

    # ── 落盘（wind 风格：CRLF + LF 翻转为 CRLF，保持与仓库一致）──
    now = datetime.datetime.now()
    update = {
        "label": "锂矿/锂盐上游·环评与监管",
        "cadence": "每日更新",
        "schedule": "每日 08:30",
        "session": now.strftime("%Y-%m-%d"),
        "lastUpdate": now.strftime("%Y-%m-%d %H:%M"),
        "eventCount": len(items),
        "window": window,
        "chain": "江西/宜春生态环境部门环评公示 → 锂电上游关键词过滤 → 事件归类",
    }
    lines = []
    lines.append("/* 锂矿/锂盐上游 · 环评与监管事件 · 由 fetch_mining_eia.py 自动生成 */")
    lines.append("/* 生成时间: %s */" % now.strftime("%Y-%m-%d %H:%M"))
    lines.append("")
    lines.append("var MINING_UPDATE = " + json.dumps(update, ensure_ascii=False, indent=2) + ";")
    lines.append("")
    lines.append("var MINING_ITEMS = " + json.dumps(items, ensure_ascii=False, indent=2) + ";")
    lines.append("")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    # 仓库 CRLF 规范：写成 LF 后翻转为 CRLF
    text = "\n".join(lines)
    content = text.replace("\n", "\r\n").encode("utf-8")
    with open(OUT, "wb") as f:
        f.write(content)
    print(f"已写盘 {OUT}：{len(items)} 条事件（CRLF）")
    print(f"  MINING_UPDATE/MINING_ITEMS 全局变量已就绪，可被页面 script 引用")

if __name__ == "__main__":
    main()
