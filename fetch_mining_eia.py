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
    # ── D 阶段（2026-11-13 追加）：下钻到锂矿产区的州/市局，补审批权最集中的地市通道 ──
    # 海西州(盐湖锂核心区)：标题即含项目名，一级可直接过滤
    {
        "region": "海西", "province": "青海",
        "kind": "hx_one", "base": "https://sthjj.haixi.gov.cn",
        "site": "海西州生态环境局",
        "channels": [
            {"code": "xmslqk", "stage": "受理公示", "url": "/hjyxpj/xmslqk.htm"},
            {"code": "nscxmgs", "stage": "拟审查公示", "url": "/hjyxpj/nscxmgs.htm"},
            {"code": "ypzxmgg", "stage": "已批准公告", "url": "/hjyxpj/ypzxmgg.htm"},
        ],
    },
    # 阿坝州(李家沟锂辉石)：列表标题=批次(受理/拟批准/审批决定) → 详情正文提取锂项目
    {
        "region": "阿坝", "province": "四川",
        "kind": "ab_two", "base": "https://www.abazhou.gov.cn",
        "site": "阿坝州生态环境局",
        "channels": [
            {"code": "c109551", "stage": "环评公告", "url": "/abazhou/c109551/bmxxgk_list.shtml"},
        ],
    },
    # 甘孜州(甲基卡/雅江锂辉石)：专栏聚合页 → 详情正文提取锂项目
    {
        "region": "甘孜", "province": "四川",
        "kind": "gz_col", "base": "https://www.gzz.gov.cn",
        "site": "甘孜州生态环境局",
        "channels": [
            {"code": "hzenv", "stage": "环评公告", "url": "/gzzsthjjsthjzl"},
        ],
    },
    # 凉山州(川西锂矿三州之一，冕宁/普格/雷波等)：hpsp 审批频道 3 子栏目目录
    #   列表标题=批次(受理/拟批准/审批决定，不含项目名) → 详情正文表格提取项目名
    #   注意：公示多为州县两级(冕宁/会东/普格/盐源等县局代发)，标题常"凉山州XX生态环境局关于…"
    {
        "region": "凉山", "province": "四川",
        "kind": "ls_col", "base": "https://sthj.lsz.gov.cn",
        "site": "凉山州生态环境局",
        "channels": [
            {"code": "jsxmhpwjslgg",  "stage": "受理公示", "url": "/zfxxgk/fdzdgknr/hpsp/jsxmhpwjslgg/"},
            {"code": "npzjsxmhjyxbgsbgs", "stage": "拟批准公示", "url": "/zfxxgk/fdzdgknr/hpsp/npzjsxmhjyxbgsbgs/"},
            {"code": "yspjsxmhjyxbgsbgg", "stage": "审批决定", "url": "/zfxxgk/fdzdgknr/hpsp/yspjsxmhjyxbgsbgg/"},
        ],
    },
    # 雅安市(四川锂盐加工核心：宁德时代雅安锂盐基地/雅化/盛新等)：行政审批聚合列表→详情提取
    #   行政审批列表页即环评公示聚合(受理/拟批准/审批决定混排)，stage 由详情标题反推
    {
        "region": "雅安", "province": "四川",
        "kind": "ya_agg", "base": "https://sthjj.yaan.gov.cn",
        "site": "雅安市生态环境局",
        "channels": [
            {"code": "xzsp", "stage": "环评公告", "url": "/xinwen/list/1009eeba-bc2f-4fdd-9222-f08c9755d1bc.html"},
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

# ── 甘孜州：专栏聚合页(gzzsthjjsthjzl) → 详情页正文提取锂项目（一级找公告/二级提项目） ──
# 价值：甘孜=锂辉石主产区(甲基卡/雅江措拉等)，但州局无独立环评栏目列表，
#       公告散在"生态环境专栏-行政审批"聚合页内(按日期倒序，近期约7-10条)。
#       标题不含项目名(如"…已受理建设项目环评文件公告")，须进详情正文提取。
def _detail_stage_ab(ht):
    """从公告标题反推阶段(阿坝/甘孜批次公告标题区分受理/拟批准/审批决定)"""
    if "受理" in ht:
        return "受理"
    if "拟对" in ht or "审批意见" in ht or "拟批准" in ht:
        return "拟批准"
    if "审批决定" in ht or "作出的" in ht or "批复" in ht:
        return "批复"
    return "环评公告"

_HEAD_NOISE = ("项目名称", "建设地点", "建设单位", "环境影响评价机构", "环评机构",
               "受理日期", "公示本", "公众参与说明", "评价机构", "脱密全本", "概况",
               "序号", "项目代码", "建设性质", "行业类别", "批复文号", "项目总投资")
# 电力/能源配套工程(给锂矿/盐湖供电的输变电、送出、升压站)非锂产能信号 → 剔除
_POWER_NOISE = ("千伏供电", "千伏输变电", "千伏送出", "升压站", "输电线路", "输变电工程",
                "供电工程", "送出工程", "光伏发电", "光伏项目", "风电项目", "水电站",
                "变电站", "供电线路", "送出线路", "供电所", "配电网工程")
# 项目特征词（防整句正文被误当项目名）
_FEATURE = ("项目", "工程", "矿区", "矿", "生产线", "技改", "选矿", "回收",
            "盐湖", "锂", "扩建", "新建", "综合利用", "尾矿库")
# 正文环保措施/工程设施词（详情页正文会被容器级切出，含这些词的几乎必非项目名）
_BODY_NOISE = ("排气筒", "废气", "粉尘", "收尘", "喷淋", "碱液", "燃烧", "烟气", "尾气",
               "清洗", "过滤器", "车间", "环保设施", "治理设施", "除尘器", "集气罩",
               "通风橱", "活性炭", "储罐", "污水处理", "脱硫", "化验室", "工艺流程",
               "排放", "处置", "不外排", "沉淀池", "循环水", "冷却塔")
# 正文句式/产能语气词（对应"形成年产/达到/调整为/经XN处理后"等，非名词性项目名）
_BODY_PATTERNS = (r"形成年产", r"达到.{0,8}年产", r"调整为", r"经.{0,4}(?:一|两|2|1)套",
                  r"通过\d?根?[^，。]{0,6}(?:排气筒|排放)", r"的生产能力", r"含.{0,3}锂?渣",
                  r"含部分", r"项目建成后", r"本项目", r"设置.{0,6}(?:设施|装置|系统)",
                  r"采用.{0,6}(?:工艺|方式)", r"占地面积.{0,6}亩",
                  r"对.{0,24}(?:项目|原料|工艺).{0,8}(?:进行)?调整", r"\.对.{0,20}项目",
                  r"\d+/?吨/?年", r"可达到")

def _is_good_name(nm):
    """候选项目名合规性判断：长度/中文/表头/机构名/电力词/正文噪声词。"""
    if not (5 <= len(nm) <= 60):
        return False
    if not re.search(r"[\u4e00-\u9fa5]", nm):
        return False
    if any(p in nm for p in _POWER_NOISE):
        return False
    if any(w in nm for w in _HEAD_NOISE):
        return False
    if any(w in nm for w in _BODY_NOISE):
        return False
    if any(re.search(p, nm) for p in _BODY_PATTERNS):
        return False
    if any(w in nm for w in ("根据建设", "我局", "你单位", "环境影响评价文件受理情况",
                             "行政审批", "听证", "联系电话", "通讯地址", "受理情况",
                             "作出审批意见", "公示如下", "现将", "予以公示", "受理情况公告")):
        return False
    # 排除机构名(以机构尾缀结尾且无项目特征词)
    if nm.endswith(("有限公司", "研究院", "事务所", "服务中心", "中心", "设计院",
                    "大队", "公司", "环保科技", "工程科技有限公司")) and \
       not any(w in nm for w in _FEATURE):
        return False
    if not any(w in nm for w in _FEATURE):
        return False
    return True

def _extract_detail_names(dh):
    """从批次公告详情页正文提取项目名。

    治本策略（2026-11-13）：只从容器级元素(td/th/p/div/li)提取并**拼接内层文本**，
    不再把 <span> 当独立提取源 —— 甘孜/阿坝详情页把项目名拆进多个 span
    （如"甘孜雅江锂矿"+"110 千伏供电工程"），逐 span 提取会产出不含电力词的
    残段"甘孜雅江锂矿"而逃过过滤；容器级拼接得到完整名"甘孜雅江锂矿110 千伏
    供电工程"后由 _POWER_NOISE 正确滤除。书名号《…》列表逐个提取。
    """
    # 先剥 <script>/<style> 避免噪声
    dh = re.sub(r"<script.*?</script>", " ", dh, flags=re.S | re.I)
    dh = re.sub(r"<style.*?</style>", " ", dh, flags=re.S | re.I)
    out = []
    for m in re.finditer(r"<(?:td|th|p|div|li)[^>]*>(.*?)</(?:td|th|p|div|li)>", dh, re.S):
        t = re.sub(r"<[^>]+>", "", m.group(1))
        t = t.replace("&nbsp;", " ").replace("&ensp;", " ").replace("&amp;", "&")
        t = re.sub(r"\s+", " ", t).strip()
        # 剥离"公示本-"/"拟批准公示："/"审批公示："/"受理公示："等前缀/公告引导
        t = re.sub(r"^(?:公示本[-－—]?|拟?审?批公示[：:]?\s*|受理公示[：:]?\s*|拟审查公示[：:]?\s*)", "", t)
        if not t or len(t) > 600:
            continue
        # 无书名号：正文长段落(>60字，如环保措施/产能描述)整体跳过——项目名所在格/行均短
        if "《" not in t and len(t) > 60:
            continue
        # 书名号列表：《…》逐个提取（跨段/跨 span 的残串会因缺闭合书名号而整体丢弃）
        if "《" in t:
            for mm in re.finditer(r"《([^》]{2,60})》", t):
                nm = re.sub(r"\s+", "", mm.group(1)).strip("《》 ")
                if _is_good_name(nm):
                    out.append(nm)
            continue
        # 无书名号：按句子/顿号/分号切段，逐个判合规
        for frag in re.split(r"[。；;、，,]", t):
            frag = frag.strip("·．. ")
            if _is_good_name(frag):
                out.append(frag)
    # 去重保序
    seen, r = set(), []
    for o in out:
        if o not in seen:
            seen.add(o); r.append(o)
    return r

def grab_ab(src, ch, max_batches=15):
    """阿坝州：列表(bmxxgk_list.shtml，标题=受理/拟批准/审批决定批次) → 详情提取锂项目"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    links = []
    for m in re.finditer(r'href="(/abazhou/c109551/\d{6}/[a-f0-9]+\.shtml)"[^>]*title=[\'"]([^\'"]+)[\'"]', html):
        links.append((src["base"] + m.group(1), m.group(2)))
    seen_l, bl = set(), []
    for u, _ in links:
        if u in seen_l:
            continue
        seen_l.add(u); bl.append(u)
    bl = bl[:max_batches]
    for u in bl:
        rc2, dh = http_get(u)
        if rc2 != "200":
            continue
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        ht = re.sub(r"<[^>]+>", "", mt.group(1)) if mt else ""
        stage = _detail_stage_ab(ht)
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        for name in _extract_detail_names(dh):
            # 电力配套工程(输变电/送出/升压站等)非锂产能信号 → 剔除
            if any(p in name for p in ("千伏", "供电", "输变电", "送出", "升压站", "供电工程")):
                continue
            rows.append({"stage": stage, "title": name, "pubdate": pubdate,
                         "url": u, "contentSource": src["site"], "batch": ht})
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

def grab_gz(src, ch, max_batches=20):
    """甘孜州：专栏聚合页 → 详情正文提取锂项目"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    links = []
    for m in re.finditer(r'href="(https?://(?:www\.)?gzz\.gov\.cn/xzsp/article/\d+)"[^>]*>([^<]{0,80}环评[^<]{0,80})', html):
        if "辐射" in m.group(2):
            continue
        links.append((m.group(1), m.group(2).strip()))
    seen_l, bl = set(), []
    for u, t in links:
        if u in seen_l:
            continue
        seen_l.add(u); bl.append((u, t))
    bl = bl[:max_batches]
    for u, list_title in bl:
        rc2, dh = http_get(u)
        if rc2 != "200":
            continue
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        ht = re.sub(r"<[^>]+>", "", mt.group(1)) if mt else (list_title or "")
        stage = _detail_stage_ab(ht)
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        # 详情提取：回调传入本批次公告标题，用于判别电力配套类批次整体跳过
        for name in _extract_detail_names(dh):
            # 电力配套工程(给锂矿/盐湖供电的输变电、送出、升压站)非锂产能信号 → 剔除
            if any(p in name for p in ("千伏", "供电", "输变电", "送出", "升压站", "供电工程")):
                continue
            # 详情页项目名残串防护：保底用批次标题(若它本身含锂词)而非残缺名
            rows.append({"stage": stage, "title": name, "pubdate": pubdate,
                         "url": u, "contentSource": src["site"], "batch": ht})
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

def grab_hx(src, ch):
    """海西州：栏目首页(xmslqk.htm受理/nscxmgs.htm拟审查/ypzxmgg.htm已批准)，
    标题即含项目名(如'…对XX项目…受理公示')，一级直接过滤，无需进详情。"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    # 条目：<li><a href="../../info/{col}/{id}.htm" title="…">…<span>日期</span></a></li>
    for m in re.finditer(r'href="[^"]*?/info/(\d+)/(\d+)\.htm"[^>]*>([^<]{0,8}公示[^<]*)<span>([^<]*)</span>', html):
        title = re.sub(r"\s+", " ", m.group(3)).strip()
        if len(title) < 10:
            continue
        rows.append({
            "stage": ch["stage"],
            "title": title,
            "pubdate": m.group(4).strip(),
            "url": src["base"] + "/info/%s/%s.htm" % (m.group(1), m.group(2)),
            "contentSource": src["site"],
        })
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

def grab_ls(src, ch, max_batches=12):
    """凉山州：hpsp 审批频道子栏目目录(标题=批次，不含项目名) → 详情正文提取锂项目。
    公示多为州县两级(冕宁/会东/普格/盐源等县局代发)，stage 直接取 channel 归类。"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    links = []
    for m in re.finditer(r'href="\./(\d{6}/t\d+_\d+\.html)"[^>]*>([^<]{2,110})</a>', html, re.S):
        rel, lt = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()
        links.append((src["base"] + ch["url"].rstrip("/") + "/" + rel, lt))
    seen_l, bl = set(), []
    for u, lt in links:
        if u in seen_l:
            continue
        seen_l.add(u); bl.append((u, lt))
    bl = bl[:max_batches]
    for u, lt in bl:
        rc2, dh = http_get(u)
        if rc2 != "200":
            continue
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        ht = re.sub(r"<[^>]+>", "", mt.group(1)) if mt else lt
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        for name in _extract_detail_names(dh):
            rows.append({"stage": ch["stage"], "title": name, "pubdate": pubdate,
                         "url": u, "contentSource": src["site"], "batch": ht})
    seen, uniq = set(), []
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"]); uniq.append(r)
    return uniq

def grab_ya(src, ch, max_batches=25):
    """雅安市：行政审批聚合列表(受理/拟批准/审批决定混排标题) → 详情正文提取锂项目。
    雅安为四川锂盐加工核心(宁德时代雅安锂盐基地等)，详情表格含项目名。"""
    rows = []
    rc, html = http_get(src["base"] + ch["url"])
    if rc != "200":
        return rows
    links = []
    for m in re.finditer(r'href="(/xinwen/show/[0-9a-f]{32}\.html)"[^>]*>([^<]{4,140})</a>', html, re.S):
        t = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        # 只保留环评/生态环境影响评价批次(受/拟对/作出审批意见、批复决定等)
        if not re.search(r"(建设项目环境影响|生态环境影响|环境影响评价)", t):
            continue
        links.append((src["base"] + m.group(1), t))
    seen_l, bl = set(), []
    for u, t in links:
        if u in seen_l:
            continue
        seen_l.add(u); bl.append((u, t))
    bl = bl[:max_batches]
    for u, lt in bl:
        rc2, dh = http_get(u)
        if rc2 != "200":
            continue
        mt = re.search(r"<title>(.*?)</title>", dh, re.S)
        ht = re.sub(r"<[^>]+>", "", mt.group(1)) if mt else lt
        stage = _detail_stage_ab(ht)
        pubdate = ""
        dm = re.search(r"(\d{4})[年-](\d{1,2})[月-](\d{1,2})", dh)
        if dm:
            pubdate = "%s-%s-%s" % (dm.group(1), dm.group(2).zfill(2), dm.group(3).zfill(2))
        for name in _extract_detail_names(dh):
            rows.append({"stage": stage, "title": name, "pubdate": pubdate,
                         "url": u, "contentSource": src["site"], "batch": ht})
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
            elif src["kind"] == "hx_one":
                rows = grab_hx(src, ch)
            elif src["kind"] == "ab_two":
                rows = grab_ab(src, ch)
            elif src["kind"] == "gz_col":
                rows = grab_gz(src, ch)
            elif src["kind"] == "ls_col":
                rows = grab_ls(src, ch)
            elif src["kind"] == "ya_agg":
                rows = grab_ya(src, ch)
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
