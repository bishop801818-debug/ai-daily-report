# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 11] 补齐 bych/dkhx/lubricant 三槽真源"""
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
    'qw_gov': {
        'queries': [
            'sthjj.zhuzhou.gov.cn 七维氢能 环评',
            '七维氢能 催化剂 膜电极 中南大学 成果转化 长沙晚报 氢能新赛道',
            '七维氢能 湖南 氢能 催化剂 膜电极 制备 检测 2026年12月 株洲',
        ],
    },
    'dkhx_hz3': {
        'queries': [
            'huizhou.gov.cn 科环盛 建设项目 环境影响 公示 2026',
            '惠州市生态环境局 建设项目环境影响评价 科环盛 报废机动车 制动液',
        ],
    },
    'lhy_tran3': {
        'queries': [
            '变压器油 市场 价格 上调 2026年12月 行情 分析',
            '绝缘油 变压器油 涨价 2026年12月 中石油 中石化 出厂价',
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
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode('utf-8')).get('results', [])
        except Exception as e:
            print('  [Tavily ERR try%d] %s' % (attempt + 1, e))
            time.sleep(2 * (attempt + 1))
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
                print('         %s' % (r.get('content', '') or '')[:150].replace('\n', ' '))
            time.sleep(0.5)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211k_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
