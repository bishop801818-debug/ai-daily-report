# -*- coding: utf-8 -*-
"""
[2026-11-30 临时工具] 最终 5 条 URL 全量复核

对回填后的 hot_news_data.json 逐条抓正文，做：
  - recall（二元组）+ dice
  - 要素组命中
  - 时效（页面日期 vs 今天）
输出最终结论表。
"""
import datetime
import json
import os
import re
import ssl
import time
import urllib.request as ureq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
_ctx = ssl.create_default_context()
_ctx.check_hostname = False

GROUPS = {
    1: [['容百科技', '仙桃'], ['钠离子', '钠电'], ['正极材料']],
    2: [['关税'], ['16个经济体'], ['电池', '汽车'], ['贸易代表办公室', '结构性产能过剩']],
    3: [['宁乡'], ['锂电池'], ['回收'], ['中小企业特色产业集群', '特色产业集群']],
    4: [['尿素'], ['177.66'], ['98.61', '分位'], ['出口']],
    5: [['反内卷'], ['电解液'], ['材料'], ['管控', '产能预警']],
}


def fetch_text(url, timeout=25, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = ureq.Request(url, headers={'User-Agent': UA,
                                             'Accept-Language': 'zh-CN,zh;q=0.9'})
            raw = ureq.urlopen(req, timeout=timeout, context=_ctx).read()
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


def body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''


def bg(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def recall(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / max(len(A), 1)


def dice(a, b):
    A, B = bg(a), bg(b)
    return 2 * len(A & B) / max(len(A) + len(B), 1)


def main():
    today = datetime.date.today()
    with open(JSON_PATH, encoding='utf-8') as f:
        data = json.load(f)
    allok = True
    for i, n in enumerate(data['news'], 1):
        u = n['url']
        title = n['title']
        try:
            html = fetch_text(u)
        except Exception as e:
            print('[%d] FETCH_FAIL %s (%s)' % (i, u, e.__class__.__name__))
            allok = False
            continue
        b = body(html)
        pt = page_title(html)
        rc = recall(title, b)
        dc = dice(title, b)
        grp = GROUPS.get(i, [])
        gh = [g for g in grp if any(w in b or w in pt for w in g)]
        gm = [g for g in grp if g not in gh]
        dm = sorted(set(re.findall(r'20\d{2}[-/年]\d{1,2}[-/月]\d{1,2}', b[:6000])))
        ok = (rc >= 0.40) and not gm
        if not ok:
            allok = False
        print('[%d] %s  recall=%.3f dice=%.3f  要素组 %d/%d  %s'
              % (i, 'OK  ' if ok else 'FAIL', rc, dc, len(gh), len(grp), gh if gh else ''))
        print('    url   : %s' % u)
        print('    title : %s' % pt[:80])
        print('    页面日期: %s' % (dm[:4] if dm else '(无)'))
        if gm:
            print('    缺失组: %s' % gm)
    print('\n==== 结论: %s ====' % ('全部通过' if allok else '存在未通过条目'))


if __name__ == '__main__':
    main()
