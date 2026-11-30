# -*- coding: utf-8 -*-
"""
[2026-11-30 临时工具] 通用关键词 -> 东方财富站内搜索候选 + 正文要素核验

用法：python tools/_search_any.py "<关键词1>|<关键词2>" "<必含要素1,要素2>" "<要素组1|要素组2>"
例  ：python tools/_search_any.py "尿素 企业库存 环比" "177.66,98.61" "尿素|企业库存|分位"
"""
import importlib.util
import re
import sys

_spec = importlib.util.spec_from_file_location('fts', 'tools/_find_true_source.py')
fts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fts)


def body_text(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def main():
    queries = sys.argv[1].split('|')
    must = [w for w in sys.argv[2].split(',') if w] if len(sys.argv) > 2 and sys.argv[2] else []
    groups = [g.split(',') for g in sys.argv[3].split('|')] if len(sys.argv) > 3 and sys.argv[3] else []
    seen = set()
    scored = []
    for q in queries:
        print('-- 查询: %s' % q)
        cands = fts.em_search(q)
        if not cands:
            print('   (无结果)')
            continue
        for c in cands:
            u = c['url'].split('?')[0]
            if u in seen:
                continue
            seen.add(u)
            try:
                text, nbytes = fts.fetch_text(c['url'])
            except Exception as e:
                print('   ⚠️ 抓取失败 %s :: %s' % (u[:70], e.__class__.__name__))
                continue
            b = body_text(text)
            tm = re.search(r'<title[^>]*>(.*?)</title>', text, re.S | re.I)
            ptitle = re.sub(r'\s+', ' ', tm.group(1)).strip() if tm else '(no title)'
            hits = [w for w in must if w in b]
            grp_hit = [g for g in groups if any(w in b or w in ptitle for w in g)]
            score = len(hits) + len(grp_hit)
            if not must and not groups:
                score = 0
            flag = '✅' if (must and len(hits) == len(must) and len(grp_hit) == len(groups)) else ('🟡' if hits else '  ')
            print('   %s score=%-2d bytes=%-7d %s' % (flag, score, nbytes, u[:76]))
            print('      标题: %s' % ptitle[:78])
            print('      命中: %s | 组: %s' % (hits, grp_hit))
            if hits and len(grp_hit) == len(groups):
                scored.append((score, c['date'], ptitle, c['url'], hits, grp_hit))
    print('-- 完整命中候选排序 --')
    for s, d, t, u, h, g in sorted(scored, key=lambda x: -x[0])[:8]:
        print('   [%d] %s\n       %s\n       %s' % (s, u, t[:80], '命中=%s 组=%s' % (h, g)))


if __name__ == '__main__':
    main()
