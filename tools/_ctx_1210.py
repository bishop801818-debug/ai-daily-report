# -*- coding: utf-8 -*-
"""
[2026-12-10 临时工具] 候选 URL 关键词上下文取证（解决中文空格/单位写法盲区）

用途：对候选 URL 抓正文，输出每个关键词的上下文片段 + 去空格匹配结果，
      避免 "150 万吨"（带空格）被判为未命中。
用法：python tools/_ctx_1210.py <url> <kw1> <kw2> ...
"""
import gzip
import io
import re
import ssl
import sys
import urllib.request as ureq

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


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
    raise last


def body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def main():
    url = sys.argv[1]
    kws = sys.argv[2:]
    try:
        html = fetch_text(url)
    except Exception as e:
        print('FETCH FAIL: %s' % e)
        return 2
    bt = body(html)
    flat = re.sub(r'\s+', '', bt)
    print('URL: %s' % url)
    print('LEN: raw=%d body=%d flat=%d' % (len(html), len(bt), len(flat)))
    for kw in kws:
        kflat = re.sub(r'\s+', '', kw)
        idxs = [m.start() for m in re.finditer(re.escape(kw), bt)]
        fidxs = [m.start() for m in re.finditer(re.escape(kflat), flat)]
        print('\n--- KW: %s | 原样命中 %d | 去空格命中 %d' % (kw, len(idxs), len(fidxs)))
        for i in fidxs[:4]:
            print('    ...%s...' % flat[max(0, i - 60):i + 90])
    return 0


if __name__ == '__main__':
    sys.exit(main())
