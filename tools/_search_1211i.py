# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 9] 收官搜索：bych 七维氢能 / lubricant 变压器油 / dkhx 环评+标准"""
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
    'bych_qw4': {
        'queries': [
            '株洲市生态环境局 七维氢能 建设项目 环境影响评价 公示',
            '七维氢能 催化剂 膜电极 产业化 中南大学 成果转化 2026年12月10日',
            '南方网 株洲 七维氢能 氢能 膜电极 催化剂',
        ],
    },
    'lhy_oil3': {
        'queries': [
            '变压器油 价格 上涨 2026年12月 炼厂 出厂 涨价 行情',
            '中石化 长城 昆仑 变压器油 调价 50元/吨 100元/吨 2026',
            '宇博产业研究院 变压器油 出厂价 2026年12月',
        ],
    },
    'dkhx_hz': {
        'queries': [
            '惠州市科环盛环保科技 建设项目 环境影响评价 公示 制动液',
            '工信部 公示 行业标准 报批意见 4项化工行业标准 51项',
            '报废机动车 拆解 制动液 油液 回收 环评 广东',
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
                print('         %s' % (r.get('content', '') or '')[:160].replace('\n', ' '))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211i_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
