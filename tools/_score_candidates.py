# -*- coding: utf-8 -*-
"""
[2026-11-27 新增] 热点新闻 URL 候选打分器

复用 tools/_validate_hot_news.py 的语义判定逻辑（_fetch_text/_body/_recall/
_dice/_key_entities），对多个候选 URL 逐一打分排序，输出最佳候选。

【关键修复】原 validator 把「HTTP 200 + 0 字节响应」当成正常页面：
  raw.decode('utf-8') 对空 bytes 返回 ''，不抛异常 ⇒ body 为空 ⇒
  recall=0 ⇒ 被误判为「语义错配」。实际这是 EastMoney 反爬的限流响应。
  ⇒ 本工具把 0 字节判定为 FETCH_FAIL（不计分、不误杀），并做多轮重试。

用法：python tools/_score_candidates.py <json_file>
      json_file: [{"key":"#1","title":"...","urls":["...","..."]}, ...]
"""
import json
import re
import ssl
import sys
import time
import urllib.request as _ureq

_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_ctx.verify_mode = ssl.CERT_NONE


def _fetch_text(url, timeout=25, retries=3):
    """抓取页面文本。0 字节 / 空白响应视为失败（EastMoney 反爬限流）。"""
    last = None
    for attempt in range(retries):
        try:
            req = _ureq.Request(url, headers={
                'User-Agent': _UA,
                'Accept': 'text/html,application/xhtml+xml,*/*',
                'Accept-Language': 'zh-CN,zh;q=0.9',
            })
            raw = _ureq.urlopen(req, timeout=timeout, context=_ctx).read()
            if not raw or len(raw) < 512:
                raise ValueError('空响应(%d bytes) 反爬限流' % len(raw))
            for enc in ('utf-8', 'gbk', 'gb18030'):
                try:
                    return raw.decode(enc)
                except UnicodeDecodeError:
                    continue
            return raw.decode('utf-8', 'ignore')
        except Exception as e:
            last = e
            if attempt < retries - 1:
                time.sleep(2.0 * (attempt + 1))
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
    stop = {'的', '了', '在', '与', '和', '及', '等', '将', '为', '对', '被', '从',
            '有', '是', '就', '也', '并', '而', '其', '之', '以', '于', '上', '下',
            '前', '后', '中', '已', '再', '可', '不', '该', '此', '第'}
    toks = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', title)
    return [t for t in toks if len(t) >= 2 and t not in stop]


def _bigrams(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def _recall(query, body_text):
    gq = _bigrams(query)
    gb = _bigrams(body_text)
    if not gq:
        return 0.0
    return len(gq & gb) / float(len(gq))


def score(title, url, must=None):
    """返回 (ok, detail)。must 为正文必须出现的关键要素列表。"""
    try:
        html = _fetch_text(url)
    except Exception as e:
        return False, 'FETCH_FAIL: %s' % (e,)
    pt = _page_title(html)
    bt = _body(html)
    rc = _recall(title, bt)
    d = max(_dice(title, pt), _dice(title, bt[:1500]))
    ents = _key_entities(title)
    hit = sum(1 for e in ents if e in bt)
    ratio = hit / len(ents) if ents else 0.0
    ok = rc >= 0.40 or d >= 0.35 or ratio >= 0.6
    detail = ('recall=%.3f dice=%.3f 实体%d/%d(%.2f) title=%s'
              % (rc, d, hit, len(ents), ratio, pt[:46]))
    if must:
        mhit = [m for m in must if m in bt]
        detail += ' | 要素%d/%d %s' % (len(mhit), len(must), mhit)
        if len(mhit) < len(must):
            ok = ok and False
    return ok, detail


def main():
    spec = json.load(open(sys.argv[1], 'r', encoding='utf-8'))
    for item in spec:
        title = item['title']
        must = item.get('must')
        print('=' * 78)
        print(f"{item.get('key','')} {title}")
        results = []
        for u in item['urls']:
            ok, det = score(title, u, must)
            flag = 'PASS' if ok else 'FAIL'
            print(f'  [{flag}] {det}\n         {u}')
            results.append((ok, det, u))
            time.sleep(1.2)
        good = [r for r in results if r[0]]
        if good:
            print(f'  => 最佳候选: {good[0][2]}')
        print()


if __name__ == '__main__':
    main()
