# -*- coding: utf-8 -*-
"""
[2026-11-30 临时工具] 批量为早报池条目找可直链真源

对指定 BU 的早报条目（sections[0..5] 的 item.title）逐条做
东方财富站内搜索 -> 抓正文 -> 要素级核验，输出可直链候选。

用法：python tools/_sweep_bu_1130.py lpsd sdmd kelan felt
"""
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location('fts', 'tools/_find_true_source.py')
fts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fts)

STOP = {'的', '了', '在', '与', '和', '及', '等', '将', '为', '对', '被', '从',
        '有', '是', '就', '也', '并', '而', '其', '之', '以', '于', '上', '下',
        '前', '后', '中', '已', '再', '可', '不', '该', '此', '第', '至',
        '约', '超', '近', '达', '亿元', '万吨', '同比', '环比', '涨', '跌'}


def body_text(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def key_terms(title):
    toks = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9.%]+', title)
    out = [t for t in toks if len(t) >= 3 and t not in STOP]
    return out[:5]


def page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''


def sweep_bu(bu, max_items=8):
    p = os.path.join(ROOT, 'reports', '2026-11-30-%s.json' % bu)
    d = json.load(open(p, encoding='utf-8'))
    titles = []
    for sec in d.get('sections', []):
        for it in sec.get('items', []):
            t = it.get('title')
            if t and t not in titles:
                titles.append(t)
    print('#' * 78)
    print('BU: %s  (共 %d 条候选标题)' % (bu, len(titles)))
    results = []
    for t in titles[:max_items]:
        terms = key_terms(t)
        if not terms:
            continue
        print('\n== 标题: %s' % t)
        print('   要素: %s' % terms)
        cands = fts.em_search(t)
        if not cands:
            print('   (站内搜索无结果)')
            continue
        seen = set()
        for c in cands[:6]:
            u = c['url'].split('?')[0]
            if u in seen:
                continue
            seen.add(u)
            try:
                text, nbytes = fts.fetch_text(c['url'])
            except Exception as e:
                print('   ⚠️ %s :: %s' % (u[:70], e.__class__.__name__))
                continue
            b = body_text(text)
            pt = page_title(text)
            hits = [w for w in terms if w in b]
            if len(hits) >= max(2, len(terms) - 2):
                flag = '✅'
                results.append((len(hits), u, pt, t, hits))
            else:
                flag = '  '
            print('   %s %d/%d %s' % (flag, len(hits), len(terms), u[:74]))
            print('      T: %s' % pt[:78])
            print('      hit: %s' % hits)
    print('\n-- %s 可用候选（按命中数）--' % bu)
    for s, u, pt, t, h in sorted(results, key=lambda x: -x[0])[:5]:
        print('   [%d] %s\n       页面: %s\n       对应标题: %s\n       命中: %s' % (s, u, pt[:78], t, h))
    return results


def main():
    bus = sys.argv[1:] or ['lpsd', 'sdmd', 'kelan', 'felt']
    for bu in bus:
        try:
            sweep_bu(bu)
        except Exception as e:
            print('BU %s 出错: %s' % (bu, e))


if __name__ == '__main__':
    main()
