# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 7] 最终槽位真源搜索"""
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
    'qw_final': {
        'queries': [
            '七维氢能 催化剂 膜电极 申请发明专利12项 电堆装备 检测场地',
            '株洲 七维氢能 项目 环境影响报告 中南大学 成果转化',
            '湖南七维氢能科技有限公司 膜电极 催化剂 小批量制备',
        ],
    },
    'cbr_final': {
        'queries': [
            '容百科技 多体系 高镍三元 磷酸铁锂 钠电 正极材料 12月10日 央广网',
            '容百科技 调研 钠电 磷酸铁锂 高镍三元 全面覆盖 2026年12月10日',
        ],
    },
    'fs_final': {
        'queries': [
            '佛山 氢能 拉脱维亚 出口 仙湖 2026年12月 交付',
            '仙湖实验室 出口订单 海外氢能市场 拉脱维亚 2026年12月',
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
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:64]))
                print('         %s' % u)
                print('         %s' % (r.get('content', '') or '')[:170].replace('\n', ' '))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211g_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
