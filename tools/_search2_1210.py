# -*- coding: utf-8 -*-
"""[2026-12-10 临时] 搜索含指定关键词组合的候选页（news topic, 近10天）"""
import json
import os
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = ''
for line in open(os.path.join(ROOT, '.env'), encoding='utf-8'):
    line = line.strip()
    if line.startswith('TAVILY_API_KEY='):
        key = line.split('=', 1)[1].strip().strip('"').strip("'")

queries = [
    '尿素 日产 20.5万吨 12月产量 620万吨 期货日报',
    '印度尿素招标 延期 12月10日 截标 150万吨 库存 168.9万吨',
    '印度尿素进口招标 推迟 12月10日 截标 意向采购量 150万吨 东海岸 西海岸 2026年12月9日',
    '7hcn 尿素 印度招标 延期 12月10日 150万吨 早评',
]

for q in queries:
    body = {'api_key': key, 'query': q, 'search_depth': 'advanced',
            'include_answer': False, 'max_results': 10, 'topic': 'news', 'days': 10}
    req = urllib.request.Request('https://api.tavily.com/search',
                                 data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    print('\n[Q] %s' % q)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            for x in json.loads(r.read().decode()).get('results', []):
                sn = x.get('content') or ''
                h1 = ('12月10日' in sn) or ('12 月 10 日' in sn)
                h2 = ('150万吨' in sn) or ('150 万吨' in sn)
                h3 = ('20.5万吨' in sn) or ('20.5 万吨' in sn)
                flag = '*' if (h1 and h2) else ('o' if (h1 or h2 or h3) else ' ')
                print('  [%s][%.3f] %s' % (flag, x.get('score', 0), (x.get('title') or '')[:62]))
                print('        %s' % x.get('url'))
                print('         %s | 12/10=%s 150=%s 20.5=%s' % (x.get('published_date') or '', h1, h2, h3))
                print('         %s' % sn[:170].replace('\n', ' '))
    except Exception as e:
        print('  ERR %s' % e)
    time.sleep(0.4)
