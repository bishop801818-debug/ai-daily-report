# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 12] 政府站直查：惠州环评受理 / 工信部12月公示"""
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
    req = ureq.Request(url, headers={'User-Agent': _UA, 'Accept-Encoding': 'identity',
                                     'Accept-Language': 'zh-CN,zh;q=0.9'})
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


def links(html, base, kw):
    out = []
    for m in re.finditer(r'href="([^"]+)"[^>]*>([^<]{0,120})</a>', html):
        href, txt = m.group(1), re.sub(r'\s+', ' ', m.group(2)).strip()
        if kw in txt:
            if href.startswith('/'):
                href = base.rstrip('/') + href
            elif not href.startswith('http'):
                continue
            out.append((txt, href))
    return out


BASE_HZ = 'http://shj.huizhou.gov.cn'
PAGES = [
    BASE_HZ + '/zwgk/jsxmhpglxxgk/hpsqgs/index.html',
    BASE_HZ + '/zwgk/jsxmhpglxxgk/hpsqgs/index_1.html',
    BASE_HZ + '/zwgk/jsxmhpglxxgk/hpsqgs/index_2.html',
    BASE_HZ + '/zwgk/jsxmhpglxxgk/hpsqgs/index_3.html',
    BASE_HZ + '/zwgk/jsxmhpglxxgk/hpsqgs/index_4.html',
    'http://www.huizhou.gov.cn/zdlyxxgk/hjbhxxgk/jsxmhjyxpjxx/index.html',
    'http://www.huizhou.gov.cn/zdlyxxgk/hjbhxxgk/jsxmhjyxpjxx/index_4.html',
]
for u in PAGES:
    try:
        h = fetch(u)
    except Exception as e:
        print('[FAIL] %s -> %s' % (u, e))
        continue
    ls = links(h, u if 'huizhou.gov.cn' in u else BASE_HZ, '科环盛')
    ls += links(h, u if 'huizhou.gov.cn' in u else BASE_HZ, '报废机动车')
    print('[OK] %s  links=%d  hits=%d' % (u, len(re.findall(r'href=', h)), len(ls)))
    for t, href in ls[:8]:
        print('     * %s\n       %s' % (t[:70], href))

print('\n' + '=' * 70)
MIIT = 'https://www.miit.gov.cn/jgsj/kjs/jscx/bzgf/index.html'
try:
    h = fetch(MIIT)
    print('[OK] miit 公示列表 %d bytes' % len(h))
    for t, href in links(h, MIIT, '公示')[:25]:
        print('   - %s\n     %s' % (t[:80], href))
except Exception as e:
    print('[FAIL] miit -> %s' % e)
