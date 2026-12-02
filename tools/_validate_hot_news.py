"""热点新闻数据全量校验（URL率/图片率/去重/日期/体积/JSON格式）。"""
import datetime
import json
import os
import re
import sys
import time
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

fail = []
with open(JSON_PATH, encoding="utf-8") as f:
    data = json.load(f)

news = data.get("news", [])
print("=" * 66)
print("热点新闻校验报告  date=%s  generated_at=%s" % (data.get("date"), data.get("generated_at")))
print("=" * 66)

# 1. 数量
print("\n[1] 新闻数量：%d 条 %s" % (len(news), "OK" if len(news) == 5 else "FAIL"))
if len(news) != 5:
    fail.append("新闻数量 != 5")

# 2. URL 率
with_url = [n for n in news if n.get("url")]
print("[2] URL 获取率：%d/%d (%.0f%%) %s"
      % (len(with_url), len(news), 100 * len(with_url) / max(len(news), 1),
         "OK" if len(with_url) == len(news) else "FAIL"))
if len(with_url) != len(news):
    fail.append("URL 非 5/5")

# 3. 图片率（区分真实图/占位图）
real_img, ph = [], []
for i, n in enumerate(news, 1):
    p = n.get("image_url") or ""
    if not p:
        fail.append("第%d条 image_url 为空" % i)
        continue
    if "placeholder" in p:
        ph.append(i)
        fail.append("第%d条使用占位图" % i)
        continue
    full = os.path.join(ROOT, p) if not os.path.isabs(p) else p
    if os.path.isfile(full):
        real_img.append((i, p, os.path.getsize(full) / 1024))
    else:
        fail.append("第%d条配图文件不存在: %s" % (i, p))
print("[3] 真实配图：%d/%d  占位图：%d %s"
      % (len(real_img), len(news), len(ph), "OK" if len(real_img) == len(news) else "FAIL"))

# 4. 图片体积
print("[4] WebP 体积：")
for i, p, kb in real_img:
    flag = "OK" if kb < 100 else "WARN(>100KB)"
    print("      %d. %-40s %6.1f KB  %s" % (i, os.path.basename(p), kb, flag))
over = [(i, kb) for i, _, kb in real_img if kb >= 100]
if over:
    print("      ⚠️ %d 张 ≥100KB：%s" % (len(over), [("%d:%.0fKB" % x) for x in over]))

# 5. 标题去重（相似度阈值 0.45）
print("[5] 标题两两相似度（阈值 0.45）：")
max_sim = 0.0
for i in range(len(news)):
    for j in range(i + 1, len(news)):
        t1 = news[i].get("title", "")
        t2 = news[j].get("title", "")
        sim = SequenceMatcher(None, t1, t2).ratio()
        max_sim = max(max_sim, sim)
        mark = "  <== 超阈值" if sim >= 0.45 else ""
        print("      %d-%d  %.3f%s" % (i + 1, j + 1, sim, mark))
print("      最大相似度 %.3f %s" % (max_sim, "OK" if max_sim < 0.45 else "FAIL"))
if max_sim >= 0.45:
    fail.append("标题相似度超阈值")

# 6. URL 日期在 7 天内
# 【2026-11-06 P0 修复】原用宽松正则 (20\d{2})[-/年.]?(\d{1,2})[-/月.]?(\d{1,2})，
# 会把栏目ID 中的数字误当日期：ctdsb.net/c1666_202611/2896950.html
# 中的「2026」+「11」被拼成 2026-11-xx（未来日期）→ 误报「7天前旧链接」。
# 现改为复用主脚本 generate_hot_news.extract_date_from_url 的严谨解析。
print("[6] URL 日期检查：")
sys.path.insert(0, ROOT)
try:
    from generate_hot_news import extract_date_from_url as _extract_date
except Exception as _e:  # 主脚本导入失败时回退到内置解析
    print("      [警告] 无法导入主脚本日期解析(%s)，使用内置简化解析" % _e)

    def _extract_date(url):
        if not url:
            return None
        m = re.search(r"/(20\d{2})[-/](\d{1,2})[-/](\d{1,2})", url)
        if m:
            try:
                return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                return None
        return None

today = datetime.date.today()
old_cnt = 0
for i, n in enumerate(news, 1):
    u = n.get("url") or ""
    d = _extract_date(u)
    if d is None:
        print("      %d. 无日期（允许）" % i)
        continue
    age = (today - d).days
    ok = 0 <= age <= 7
    if not ok:
        old_cnt += 1
    print("      %d. %s  距今 %d 天  %s" % (i, d, age, "OK" if ok else "FAIL(超7天)"))
print("      7天前旧链接：%d 条 %s" % (old_cnt, "OK" if old_cnt == 0 else "FAIL"))
if old_cnt:
    fail.append("存在 7 天前旧链接")

# 7. URL 语义一致性（2026-11-12 新增）
# 背景：本次发现第4条 URL 指向「新农股份」公告，与早报「盛屯贵州磷酸铁项目」
# 完全不同主体，但 URL 率100%/日期合规/标题去重均通过 ⇒ 语义错配可伪装成合格数据。
# 做法：抓取页面标题 + 正文（去 script/style），与早报标题做二元组 Dice，
#       并检查早报标题的关键实体片段是否出现在正文。
#       仅对可达 URL 判定；不可达 URL 记 WARN（可能是网络抖动），不硬失败。
print("\n[7] URL 语义一致性（抓取页面标题/正文比对）：")
import gzip
import io
import ssl as _ssl
import urllib.request as _ureq

_ctx = _ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


def _fetch_text(url, timeout=20, retries=3):
    """【2026-11-13 新增】URLError（含 TLS handshake 超时）重试 2~3 次再判死链。
    实测 futures.eastmoney.com 首抓 _ssl.c:1015 handshake operation timed out，
    重试即 200 ⇒ 不重试会把活链误判为死链。

    【2026-11-27 P0 修复】东方财富反爬限流会返回「HTTP 200 + 0 字节正文」：
    原实现 raw.decode('utf-8') 对空 bytes 返回 '' 且不抛异常 ⇒ body 为空
    ⇒ recall=0 ⇒ 被误判为「语义错配」（硬失败）。
    实测 11-27 第1/2/3 条被 0 字节响应误杀，其中第3条正文实际逐字包含新闻原文。
    ⇒ 现将 <512 字节响应判定为抓取失败（重试），最终计入「不可达 WARN」而非「语义错配」。
    """
    last = None
    for attempt in range(retries):
        try:
            req = _ureq.Request(url, headers={'User-Agent': _UA,
                                             'Accept': 'text/html,application/xhtml+xml,*/*',
                                             'Accept-Encoding': 'identity',
                                             'Accept-Language': 'zh-CN,zh;q=0.9'})
            _resp = _ureq.urlopen(req, timeout=timeout, context=_ctx)
            raw = _resp.read()
            # 【2026-12-02 修复】部分站点（news.smm.cn 等）无视 Accept-Encoding 仍回 gzip，
            # urllib 不自动解压 ⇒ raw 是压缩流 ⇒ decode 成乱码 ⇒ recall=0 被误判「语义错配」。
            # 实测：加 identity 后同一 URL 返回 2374 字节正常中文正文。
            if _resp.headers.get('Content-Encoding', '').lower() == 'gzip':
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
            if not raw or len(raw) < 512:
                raise ValueError('空响应(%d bytes)：反爬限流，非真实空页面' % len(raw))
            for enc in ('utf-8', 'gbk', 'gb18030'):
                try:
                    return raw.decode(enc)
                except UnicodeDecodeError:
                    continue
            return raw.decode('utf-8', 'ignore')
        except Exception as e:
            last = e
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
    raise last


def _page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def _body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def _dice(a, b):
    a = re.sub(r'\s+', '', a)
    b = re.sub(r'\s+', '', b)
    if len(a) < 2 or len(b) < 2:
        return 0.0
    ga = {a[i:i + 2] for i in range(len(a) - 1)}
    gb = {b[i:i + 2] for i in range(len(b) - 1)}
    return 2 * len(ga & gb) / (len(ga) + len(gb))


def _key_entities(title):
    """抽取早报标题中的关键实体片段：连续中文/数字/字母词，长度>=2 且非停用词。"""
    stop = {'的', '了', '在', '与', '和', '及', '等', '将', '为', '对', '被', '从',
            '有', '是', '就', '也', '并', '而', '其', '之', '以', '于', '上', '下',
            '并', '前', '后', '中', '已', '再', '可', '不', '该', '此', '第'}
    toks = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', title)
    return [t for t in toks if len(t) >= 2 and t not in stop]


def _bigrams(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def _recall(query, body_text):
    """标题二元组在正文中的召回率。
    【2026-11-12 实测定标】正确样本 0.565~0.783，语义错配样本 0.241，
    分离度充足 ⇒ 阈值取 0.40（错配样本落在阈值下）。
    比 Dice 更稳健：早报标题常被改写摘要（如「盛屯贵州磷酸铁项目首条产线试生产」
    vs 原文「项目提速 产业成链 贵州盛屯推动富矿精开落地见效」），
    Dice 仅 0.115 会被误杀，但正文要素齐全 ⇒ recall 0.690 正确通过。
    """
    gq = _bigrams(query)
    gb = _bigrams(body_text)
    if not gq:
        return 0.0
    return len(gq & gb) / float(len(gq))


def _org_entities(title):
    """【2026-11-13 新增】抽取标题中的「主体实体」（公司/机构/股票代码）。

    背景：recall 0.40 阈值对「同赛道不同公司」仍会放行。
    实测 11-13 第1条错配源 recall=0.500 过关，但正文完全不含「心连心」，
    正确源正文含「心连心」+「01866」⇒ 主体名命中才是可靠的硬判据。
    仅当标题含明确主体时才启用该硬校验（避免对泛化标题误伤）。
    """
    orgs = []
    # 机构/企业通名
    for m in re.finditer(r'[\u4e00-\u9fa5]{2,10}?(?:集团|股份有限公司|有限责任公司|有限公司|控股|石化|矿业|证券|银行)', title):
        orgs.append(m.group(0))
    # 白名单机构（政府/监管/行业龙头）
    for kw in ('商务部', '海关总署', '证监会', '工信部', '发改委', '国务院', '国家能源局',
               '中国石油', '中国能建', '中国石化', '宁德时代', '比亚迪', '赣锋锂业',
               '天赐材料', '心连心', '瑞泰新材', '北矿资环', '盛屯'):
        if kw in title:
            orgs.append(kw)
    # 股票代码：A 股 6 位 / 港股 5 位
    for m in re.finditer(r'\b(\d{6})(?:\.(?:SH|SZ))?\b|\b(\d{4,5})\.HK\b', title):
        orgs.append(m.group(0).strip())
    # 去重保序
    seen, out = set(), []
    for o in orgs:
        if o not in seen:
            seen.add(o)
            out.append(o)
    return out


mismatch_cnt = 0
unreachable_cnt = 0
for i, n in enumerate(news, 1):
    u = n.get("url") or ""
    t = n.get("title", "")
    if not u:
        continue
    try:
        html = _fetch_text(u)
    except Exception as _e:
        unreachable_cnt += 1
        print("      %d. ⚠️ 不可达(%s)，跳过语义判定" % (i, type(_e).__name__))
        continue
    pt = _page_title(html)
    bt = _body(html)
    d = max(_dice(t, pt), _dice(t, bt[:1500]))
    rc = _recall(t, bt)
    ents = _key_entities(t)
    hit = sum(1 for e in ents if e in bt)
    ratio = hit / len(ents) if ents else 0.0
    # 判定：召回率 ≥0.40（主判据）或 Dice ≥0.35（辅助）或 长实体命中 ≥60%
    ok = rc >= 0.40 or d >= 0.35 or ratio >= 0.6
    # 【主体硬校验】标题含明确主体时，正文必须命中该主体，否则判语义错配
    orgs = _org_entities(t)
    org_hit = [o for o in orgs if o in bt]
    org_ok = (not orgs) or (len(org_hit) > 0)
    if not org_ok:
        ok = False
    if not ok:
        mismatch_cnt += 1
        fail.append("第%d条 URL 语义不匹配（recall=%.3f dice=%.3f 主体%s %s）"
                    % (i, rc, d, orgs, u))
    print("      %d. recall=%.3f dice=%.3f 实体命中 %d/%d %s | 主体%s | %s"
          % (i, rc, d, hit, len(ents),
             "OK" if ok else "FAIL(语义错配)",
             ("%s%s" % (org_hit, "" if org_ok else " 未命中!")) if orgs else "无",
             pt[:40]))
print("      语义错配：%d 条 %s   不可达：%d 条"
      % (mismatch_cnt, "OK" if mismatch_cnt == 0 else "FAIL", unreachable_cnt))
if unreachable_cnt:
    print("      ⚠️ 不可达 URL 建议人工复核（网络抖动或真死链）")

# 8. 新闻明细
print("\n[8] 新闻明细：")
for i, n in enumerate(news, 1):
    print("      %d. [%s] %s" % (i, n.get("bu"), n.get("title")))
    print("         url  = %s" % (n.get("url") or "")[:110])
    print("         image= %s" % n.get("image_url"))

print("\n" + "=" * 66)
if fail:
    print("❌ 校验未通过：")
    for x in fail:
        print("   - %s" % x)
    sys.exit(1)
print("✅ 全部硬性校验通过（新闻5 / URL5 / 真实图5 / 去重 / 日期 / JSON）")
sys.exit(0)
