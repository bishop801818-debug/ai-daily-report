# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 13] 读取惠州环评公示正文 + 找详情子页"""
import gzip
import io
import re
import ssl
import urllib.request as ureq

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

URL = 'http://www.huizhou.gov.cn/zdlyxxgk/hjbhxxgk/jsxmhjyxpjxx/content/post_5911629.html'


def fetch(url, timeout=25):
    req = ureq.Request(url, headers={'User-Agent': _UA, 'Accept-Encoding': 'identity'})
    resp = ureq.urlopen(req, timeout=timeout, context=_ctx)
    raw = resp.read()
    if resp.headers.get('Content-Encoding', '').lower() == 'gzip':
        try:
            raw = gzip.decompress(raw)
        except Exception:
            raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
    for enc in ('utf-8', 'gbk', 'gb18030'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode('utf-8', 'ignore')


h = fetch(URL)
print('bytes=%d' % len(h))

# 找标题
for m in re.finditer(r'<title[^>]*>(.*?)</title>', h, re.S | re.I):
    print('TITLE:', re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip())

# 找科环盛附近文本
for m in re.finditer('科环盛', h):
    s = max(0, m.start() - 400)
    print('---- ctx @%d ----' % m.start())
    print(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h[s:m.start() + 900])))

# 子链接
print('\n--- 相关子链接 ---')
for m in re.finditer(r'href="([^"]+)"[^>]*>([^<]{0,100})</a>', h):
    txt = re.sub(r'\s+', ' ', m.group(2)).strip()
    if any(k in txt for k in ('科环盛', '拆解', '报废机动车', '环境影响', '详情', '公示')):
        print('  %s  ->  %s' % (txt[:70], m.group(1)))
