"""当日热点 URL 正文要素级复核（不依赖 _validate_hot_news 的 import 副作用）。

用法：python tools/_probe_today.py
输出：每条新闻的页面标题 + 正文要素命中情况。
"""
import json
import os
import re
import ssl
import time
import urllib.request as ureq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


def fetch_text(url, timeout=20, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = ureq.Request(url, headers={'User-Agent': _UA,
                                             'Accept': 'text/html,application/xhtml+xml,*/*',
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


def page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def main():
    groups = {
        1: ['容百科技', '仙桃', '钠离子', '正极材料'],
        2: ['国家能源局', '全钒液流', '储能', '首台套'],
        3: ['宁乡', '锂电池', '回收', '产业集群'],
        4: ['尿素', '库存', '177.66', '98.61'],
        5: ['反内卷', '电解液', '材料', '管控'],
    }
    with open(JSON_PATH, encoding='utf-8') as f:
        data = json.load(f)
    for i, n in enumerate(data['news'], 1):
        url = n['url']
        try:
            html = fetch_text(url)
        except Exception as e:
            print('[%d] FETCH_FAIL %s (%s)' % (i, url, e))
            continue
        t = page_title(html)
        b = body(html)
        grp = groups.get(i, [])
        hit = [g for g in grp if g in b or g in t]
        miss = [g for g in grp if g not in b and g not in t]
        if not miss:
            status = 'OK'
        elif len(hit) >= 2:
            status = 'WEAK(%d/%d)' % (len(hit), len(grp))
        else:
            status = 'FAIL'
        print('[%d] %s' % (i, status))
        print('    title : %s' % t[:90])
        print('    hit   : %s' % hit)
        print('    miss  : %s' % miss)
        print('    body  : %s' % b[:400])
        print('')


if __name__ == '__main__':
    main()
