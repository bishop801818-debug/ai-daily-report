# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 10] 最后收官：bych 南方网 / lubricant 变压器油 / dkhx 惠州环评"""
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
    'bych_south2': {
        'queries': [
            'southcn.com 佛山 氢能 仙湖实验室 2026年12月',
            '南方网 佛山 氢能产业链 2026年12月11日 大会 成果',
            '南方都市报 佛山 氢能 跨城 辐射 仙湖 拉脱维亚 交付',
        ],
    },
    'lhy_yub': {
        'queries': [
            '宇博产业研究院 变压器油 2026年12月 价格 上调',
            'yuboinfo 变压器油 涨价 2026年12月',
            '变压器油 2026年12月10日 出厂价 上调 炼厂 隆众',
        ],
    },
    'dkhx_hz2': {
        'queries': [
            '科环盛环保科技 惠州 建设项目 环境影响 制动液 2026',
            '惠州 报废机动车拆解 建设项目 环评 2026年12月 制动液',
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
                              'snippet': (r.get('content', '') or '')[:300],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211j_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
