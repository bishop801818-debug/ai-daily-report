# -*- coding: utf-8 -*-
"""
[2026-12-03 通用工具] 热点 URL 正文要素级复核器（gzip 感知 + 可配置要素组）

用法：
  python tools/_probe_1203.py                       # 用内置 GROUPS 复核 hot_news_data.json
  python tools/_probe_1203.py --json groups.json    # 从 JSON 读要素组 {"1": [[..],[..]], ...}
  python tools/_probe_1203.py --json groups.json --url-map urls.json
                                                    # 额外对指定 URL 逐个打分（回填候选评估）

要素组语义：每条新闻一组「必须同时命中」的子组（组内 OR，组间 AND）。
【12-02 修复】所有抓取带 Accept-Encoding: identity + 显式 gzip 解压，
             否则 news.smm.cn 等站会被误判为「语义错配/死链」。

【12-03 新增】--url-map 支持 {"<序号>": {"title":..,"url":..,"groups":[[..]]}} 形式，
             对任意候选 URL 做「页面日期 + 要素组 + recall」三维复核，
             用于脚本抽签失效后的真源回填评估。
"""
import gzip
import io
import json
import os
import re
import ssl
import sys
import time
import urllib.request as ureq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

# 2026-12-03 要素组（脚本抽签后按实际标题填写）
GROUPS = {}


def fetch_text(url, timeout=25, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = ureq.Request(url, headers={'User-Agent': _UA,
                                             'Accept-Encoding': 'identity',
                                             'Accept-Language': 'zh-CN,zh;q=0.9'})
            resp = ureq.urlopen(req, timeout=timeout, context=_ctx)
            raw = resp.read()
            if resp.headers.get('Content-Encoding', '').lower() == 'gzip':
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
            if not raw or len(raw) < 512:
                raise ValueError('空响应(%d bytes)' % len(raw))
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


def page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def page_date(html, url=''):
    """从正文/URL 抽取页面日期，返回 YYYY-MM-DD 或 ''。"""
    pats = [
        r'(20\d{2})[-/年](\d{1,2})[-/月](\d{1,2})',
        r'(20\d{2})(\d{2})(\d{2})',
    ]
    for p in pats:
        m = re.search(p, html)
        if m:
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 2020 <= y <= 2026 and 1 <= mo <= 12 and 1 <= d <= 31:
                return '%04d-%02d-%02d' % (y, mo, d)
    m = re.search(r'(20\d{2})(\d{2})(\d{2})', url)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 2020 <= y <= 2026 and 1 <= mo <= 12 and 1 <= d <= 31:
            return '%04d-%02d-%02d' % (y, mo, d)
    return ''


def bigrams(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def recall(q, b):
    gq, gb = bigrams(q), bigrams(b)
    if not gq:
        return 0.0
    return len(gq & gb) / float(len(gq))


def check_one(title, url, groups, idx=None, show_body=260):
    """返回 (pass, info)。info 含 recall / 页面日期 / 要素组命中明细。"""
    try:
        html = fetch_text(url)
    except Exception as e:
        print('\n  [%s] %s' % (idx or '?', url))
        print('    ❌ 抓取失败: %s' % e)
        return False, {'error': str(e)}
    pt = page_title(html)
    bt = body(html)
    rc = recall(title, bt)
    pdate = page_date(html, url)
    hits, miss = [], []
    for gi, grp in enumerate(groups or [], 1):
        got = [w for w in grp if w in bt]
        (hits if got else miss).append(got if got else grp)
    ok = (not miss) and rc >= 0.40
    print('\n  [%s] %s' % (idx or '?', url))
    print('    标题: %s' % title[:58])
    print('    页面: %s' % pt[:64])
    print('    页面日期: %s | recall=%.3f' % (pdate or '无', rc))
    print('    要素组: 命中 %s | 缺 %s' % (hits or '无', miss or '无'))
    print('    正文摘录: %s' % bt[:show_body])
    print('    => %s' % ('PASS' if ok else '*** FAIL ***'))
    return ok, {'page_title': pt, 'page_date': pdate, 'recall': rc,
                'groups_hit': hits, 'groups_miss': miss}


def main():
    args = sys.argv[1:]
    groups = GROUPS
    data = None
    url_map = None
    i = 0
    while i < len(args):
        if args[i] == '--json':
            with open(args[i + 1], encoding='utf-8') as f:
                groups = {int(k): v for k, v in json.load(f).items()}
            i += 2
        elif args[i] == '--url-map':
            with open(args[i + 1], encoding='utf-8') as f:
                url_map = json.load(f)
            i += 2
        else:
            i += 1

    if url_map:
        print('=' * 70)
        print('候选 URL 三维复核（页面日期 + 要素组 + recall）')
        print('=' * 70)
        npass = 0
        for k in sorted(url_map, key=lambda x: int(x)):
            item = url_map[k]
            g = item.get('groups') or groups.get(int(k)) or []
            ok, _ = check_one(item.get('title', ''), item.get('url', ''), g, idx=k)
            if ok:
                npass += 1
        print('\n候选 PASS: %d/%d' % (npass, len(url_map)))
        return 0 if npass == len(url_map) else 2

    with open(JSON_PATH, encoding='utf-8') as f:
        data = json.load(f)
    news = data.get('news', [])
    print('=' * 70)
    print('热点新闻正文要素级复核  date=%s' % data.get('date'))
    print('=' * 70)
    npass = 0
    for idx, n in enumerate(news, 1):
        g = groups.get(idx, [])
        ok, _ = check_one(n.get('title', ''), n.get('url', ''), g, idx=idx)
        if ok:
            npass += 1
    print('\n=== 复核结果: %d/%d PASS ===' % (npass, len(news)))
    return 0 if npass == len(news) else 2


if __name__ == '__main__':
    sys.exit(main())
