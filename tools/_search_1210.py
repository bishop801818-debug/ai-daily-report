# -*- coding: utf-8 -*-
"""
[2026-12-10 临时工具] 热点 URL 真源搜索（Tavily 多查询变体）

用途：generate_hot_news.py 抽签后 URL 语义错配/抓取空壳时，重新检索候选真源。
用法：python tools/_search_1210.py <topic_key> [more_keys...]
输出：候选 title / date / url 列表（不写入，待人工核验）
"""
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = os.path.join(ROOT, '.env')


def load_key():
    for line in open(ENV, encoding='utf-8'):
        line = line.strip()
        if line.startswith('TAVILY_API_KEY='):
            return line.split('=', 1)[1].strip().strip('"').strip("'")
    raise SystemExit('TAVILY_API_KEY not found in .env')


TOPICS = {
    # 可兰素：印度尿素招标推迟至12月10日开标，意向采购150万吨
    'kls_india_urea': {
        'queries': [
            '印度 尿素 招标 150万吨 12月10日 开标',
            '印度尿素招标 意向采购150万吨 东海岸 西海岸',
            '印度 尿素 招标 截标日期 推迟 12月10日 2027年1月31日 船期',
            'India urea tender 1.5 million tonnes December 10 opening',
        ],
    },
    # 润滑油：埃克森美孚印度马哈拉施特拉邦润滑油工厂投产，年产能15.9万千升
    'lhy_exxon_india': {
        'queries': [
            '埃克森美孚 印度 润滑油工厂 投产 15.9万千升',
            'ExxonMobil India lubricant plant Maharashtrapur 159000 kilolitres',
            '埃克森美孚 印度 马哈拉施特拉邦 赖加德 Isambe 润滑油 投产',
            '埃克森美孚 印度 润滑油工厂 90亿卢比 美孚 发动机油',
        ],
    },
}


def tavily(query, key, days=None):
    body = {'api_key': key, 'query': query, 'search_depth': 'advanced',
            'include_answer': False, 'max_results': 10}
    if days:
        body['topic'] = 'news'
        body['days'] = days
    req = urllib.request.Request(
        'https://api.tavily.com/search',
        data=json.dumps(body).encode('utf-8'),
        headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode('utf-8')).get('results', [])
    except Exception as e:
        print('  [Tavily ERR] %s' % e)
        return []


def main():
    key = load_key()
    keys = sys.argv[1:]
    if not keys:
        keys = list(TOPICS)
    out = {}
    for tk in keys:
        cfg = TOPICS.get(tk)
        if not cfg:
            print('!! unknown topic %s' % tk)
            continue
        print('=' * 70)
        print('TOPIC: %s' % tk)
        seen = set()
        cands = []
        for q in cfg['queries']:
            print('\n[Q] %s' % q)
            for r in tavily(q, key):
                u = r.get('url', '')
                if u in seen:
                    continue
                seen.add(u)
                cands.append({'title': r.get('title', ''), 'url': u,
                              'snippet': (r.get('content', '') or '')[:300],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
                print('         %s' % (r.get('published_date', '') or ''))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_cands_1210.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
