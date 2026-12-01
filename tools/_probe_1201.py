# -*- coding: utf-8 -*-
"""
[2026-12-01 通用工具] 热点 URL 正文要素级复核（可配置要素组）

用法：
  python tools/_probe_1201.py            # 用内置 GROUPS 复核 hot_news_data.json
  python tools/_probe_1201.py --json g.json   # 从 JSON 读要素组 { "1": [[..],[..]], ... }

输出：每条新闻的页面标题 + 页面日期 + 要素组命中 + 正文摘要片段。
"""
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

# 2026-12-01 要素组：每条新闻一组「必须同时命中」的子组（组内是 OR，组间是 AND）
GROUPS = {
    1: [['蜂巢能源', '龙鳞甲'], ['混合固液'], ['魏牌'], ['量产', '下线']],
    2: [['德方纳米'], ['高压实', '磷酸铁锂'], ['产能缺口'], ['披露', '投资者关系']],
    3: [['海安集团'], ['矿用轮胎'], ['上调'], ['7%', '10%', '价格']],
    4: [['三元', '前驱体'], ['跳涨', '上涨', '涨幅'], ['容百科技'], ['5%']],
    5: [['重庆江津'], ['氢能'], ['基金', '20亿'], ['潍柴', '燃料电池']],
}


def fetch_text(url, timeout=25, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = ureq.Request(url, headers={'User-Agent': _UA,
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
    groups = GROUPS
    if len(sys.argv) > 2 and sys.argv[1] == '--json':
        with open(sys.argv[2], encoding='utf-8') as f:
            groups = {int(k): v for k, v in json.load(f).items()}

    with open(JSON_PATH, encoding='utf-8') as f:
        data = json.load(f)

    for i, n in enumerate(data.get('news', []), 1):
        url = n.get('url', '')
        print('\n' + '=' * 78)
        print('[%d] %s' % (i, n.get('title')))
        print('     BU=%s' % n.get('bu'))
        print('     url=%s' % url)
        try:
            html = fetch_text(url)
        except Exception as e:
            print('     ❌ 抓取失败: %s' % e)
            continue
        title = page_title(html)
        txt = body(html)
        m = re.search(r'(20\d{2})[-/年](\d{1,2})[-/月](\d{1,2})', (title + ' ' + txt[:3000]))
        print('     页面标题: %s' % title)
        print('     页面日期: %s' % (m.group(0) if m else '未提取到'))
        print('     正文字数: %d' % len(txt))
        gs = groups.get(i)
        if gs:
            for gi, grp in enumerate(gs, 1):
                hit = [w for w in grp if w in txt]
                flag = '✅' if hit else '❌'
                print('       组%d %s %s -> %s' % (gi, flag, grp, hit))
        for kw in ['龙鳞甲', '蜂巢', '魏牌', '德方纳米', '高压实', '海安', '矿用轮胎',
                   '前驱体', '容百', '江津', '氢能', '潍柴']:
            if kw in txt:
                p = txt.find(kw)
                print('       · %-6s ...%s...' % (kw, txt[max(0, p - 60):p + 90]))


if __name__ == '__main__':
    main()
