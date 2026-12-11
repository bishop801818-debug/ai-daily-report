# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 3] 第三批：龙蟠时代 / 铂源催化 换条搜索"""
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
    'lpsd_fresh': {
        'queries': [
            '龙蟠科技 2026年第三季度业绩说明会 12月10日',
            '龙蟠科技 对外担保 进展公告 2026年12月',
            '碳酸锂期货 2701合约 12月10日 收盘 广期所',
            '磷酸铁锂 碳酸锂 12月11日 早报 行业动态',
        ],
    },
    'bych_fresh': {
        'queries': [
            '湖南七维氢能 催化剂 膜电极 产业化提速 小批量制备能力',
            '大湾区城市群 入选 国家氢能综合应用试点',
            '重庆潍柴 首批 氢燃料电池产品 下线',
            '韩国JNTG 佛山 新一代 燃料电池 气体扩散层 发布',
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
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
                print('         pub=%s' % (r.get('published_date', '') or ''))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211c_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
