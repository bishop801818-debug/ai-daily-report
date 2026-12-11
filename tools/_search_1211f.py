# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 6] 第六批：最终槽位真源搜索"""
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
    'sjl_cbr3': {
        'queries': [
            '容百科技 钠电产线 前驱体 到 正极材料 制造环节 2026年12月9日 调研',
            '容百科技 多元正极材料 高镍三元 磷酸铁锂 钠电 磷酸锰铁锂 2026年12月',
        ],
    },
    'bych_nf2': {
        'queries': [
            '佛山 氢能 产业链 跨城辐射 仙湖实验室 拉脱维亚 南方网',
            '南方网 佛山 氢能 仙湖实验室 PEM电解水制氢 出口 2026',
        ],
    },
    'czly_exp2': {
        'queries': [
            '磷酸铁锂 头部企业 扩产 抢占高压实市场 富临精工 丰元股份 定增',
            '2025年 国内磷酸铁锂出货量 390万吨 增长58% 储能招采 占比94%',
        ],
    },
    'dkhx_51b': {
        'queries': [
            '工信部 公示 51项行业标准 报批意见 4项化工行业标准 2026',
            '工信部 报批公示 行业标准 2026年12月 化工 标准 4项',
        ],
    },
    'lhy_tran2': {
        'queries': [
            '变压器油 出厂价 上调 50-100元每吨 2026年12月 炼厂',
            '昆仑润滑油 变压器油 价格上调 2026年12月',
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
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211f_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
