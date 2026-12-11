# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 5] 第五批：容百科技 / 七维氢能 / 南方网仙湖 真源"""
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
    'sjl_cbr2': {
        'queries': [
            '容百科技 正极材料 高镍三元 磷酸铁锂 钠电 磷酸锰铁锂 多元材料体系 央广网',
            '容百科技 宁德时代 钠电 正极材料 12月10日 2026',
            '容百科技 688005 2026年12月 高镍 磷酸铁锂 钠电 多线布局',
        ],
    },
    'bych_qw3': {
        'queries': [
            '七维氢能 株洲市生态环境局 环评 膜电极 制备 催化剂',
            '株洲市生态环境局 七维氢能 项目 环境影响 2026年12月',
            '七维氢能 中联重科 广东卡沃罗 中船派瑞 电解槽 验证',
        ],
    },
    'bych_nf': {
        'queries': [
            '南方网 佛山 氢能 产业链 跨城辐射 仙湖实验室 拉脱维亚',
            '仙湖实验室 氢分离项目 生产交付 广东清能 中华煤气 商厦氢能充电站',
            '粤港澳 氢能合作 佛山 仙湖实验室 香港生产力促进局 2026年12月',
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
                              'snippet': (r.get('content', '') or '')[:260],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:64]))
                print('         %s' % u)
                print('         pub=%s' % (r.get('published_date', '') or ''))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211e_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
