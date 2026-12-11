# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 14] MIIT 12月公示列表 / 润滑油情报网热点 直查"""
import gzip
import io
import re
import ssl
import urllib.request as ureq

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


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


def dump_links(html, base, label, limit=30):
    print('\n=== %s ===' % label)
    seen = set()
    n = 0
    for m in re.finditer(r'href="([^"]+)"[^>]*>([^<]{0,120})</a>', html):
        href, txt = m.group(1), re.sub(r'\s+', ' ', m.group(2)).strip()
        if not txt or len(txt) < 8:
            continue
        if href.startswith('/'):
            href = base.rstrip('/') + href
        elif not href.startswith('http'):
            continue
        if href in seen:
            continue
        seen.add(href)
        if re.search(r'公示|报批|标准|征求', txt):
            print('  %s\n     %s' % (txt[:78], href))
            n += 1
            if n >= limit:
                break


for u, base, lab in [
    ('https://www.miit.gov.cn/jgsj/kjs/jscx/bzgf/index.html', 'https://www.miit.gov.cn', 'MIIT 公示列表'),
    ('http://www.lube-info.com/market/focus/2.html', 'http://www.lube-info.com', '润滑油情报网热点'),
]:
    try:
        h = fetch(u)
        print('[OK] %s %d bytes' % (u, len(h)))
        dump_links(h, base, lab)
    except Exception as e:
        print('[FAIL] %s -> %s' % (u, e))
