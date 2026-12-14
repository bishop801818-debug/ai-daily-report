# -*- coding: utf-8 -*-
"""[2026-12-14] 抓取今日热点5条URL正文，供人工核对标题与正文一致性"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import importlib.util
spec = importlib.util.spec_from_file_location("probe", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', '_probe_1203.py'))
probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)

d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hot_news_data.json'), encoding='utf-8'))
out = []
for i, n in enumerate(d['news'], 1):
    url = n['url']
    try:
        html = probe.fetch_text(url)
    except Exception as e:
        print('### #%d 抓取失败: %s' % (i, e)); out.append((i, n['title'], '', '', str(e))); continue
    pt = probe.page_title(html); bt = probe.body(html); pdate = probe.page_date(html, url)
    print('### #%d %s' % (i, n['title']))
    print('URL: %s' % url)
    print('页面标题: %s' % pt)
    print('页面日期: %s' % (pdate or '无'))
    print('正文(%d字): %s' % (len(bt), bt[:1400]))
    print('-' * 100)
    out.append((i, n['title'], pt, pdate, bt[:1400]))
