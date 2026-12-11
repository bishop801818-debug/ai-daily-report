# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 8] 最后两槽真源搜索：bych 南方网 / lubricant 变压器油 / dkhx 51项标准"""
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
    'bych_south': {
        'queries': [
            '南方网 佛山 氢能 仙湖实验室 拉脱维亚 天然气电化学氢分离 生产交付',
            '佛山 氢能 产业链 跨城辐射 加速 仙湖 南方日报 2026年12月11日',
            '南方日报 佛山 氢能 拉脱维亚 出口 中华煤气 商厦氢能充电站',
        ],
    },
    'lhy_oil2': {
        'queries': [
            '变压器油 出厂报价 上调 2026年12月 炼厂 涨价',
            '润滑油 变压器油 涨价函 2026年12月 昆仑 长城 涨价',
            '2026年 变压器油 价格上调 50-100元/吨 行情',
        ],
    },
    'dkhx_51c': {
        'queries': [
            '工信部 公开征求 行业标准 报批意见 2026年12月 51项',
            '工信部 公示 行业标准 报批意见 2026年12月10日 化工标准',
            '工业和信息化部 公示 51项 行业标准 报批',
        ],
    },
}


def tavily(query, key):
    body = {'api_key': key, 'query': query, 'search_depth': 'advanced',
            'include_answer': False, 'max_results': 8}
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
    out = {}
    for tk in (sys.argv[1:] or list(TOPICS)):
        cfg = TOPICS.get(tk)
        if not cfg:
            print('!! unknown %s' % tk)
            continue
        print('=' * 70)
        print('TOPIC:', tk)
        seen = set()
        cands = []
        for q in cfg['queries']:
            print('\n[Q]', q)
            for r in tavily(q, key):
                u = r.get('url', '')
                if u in seen:
                    continue
                seen.add(u)
                cands.append({'title': r.get('title', ''), 'url': u,
                              'snippet': (r.get('content', '') or '')[:280],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
                print('         %s' % (r.get('content', '') or '')[:150].replace('\n', ' '))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211h_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
