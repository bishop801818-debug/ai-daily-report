# -*- coding: utf-8 -*-
"""[2026-12-11 临时工具 4] 第四批：换条真源搜索"""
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
    'sjl_cbr': {
        'queries': [
            '容百科技 多线并进 布局 高镍 磷酸铁锂 钠电 正极材料',
            '容百科技 高镍NCM811 首家量产 正极材料 央广网',
        ],
    },
    'bych_qw2': {
        'queries': [
            '七维氢能 中南大学 科技成果转化 催化剂 膜电极 株洲',
            '株洲 七维氢能 膜电极 制备 场地 电堆装备 检测',
            '湖南七维氢能 专利 12项 催化剂 小批量制备',
        ],
    },
    'lpsd_lp': {
        'queries': [
            '龙蟠科技 11月 新增对外担保 63708.32万元 锂源 印尼 湖北锂源',
            '龙蟠科技 对外担保 进展公告 12月10日 锂源',
        ],
    },
    'czly_exp': {
        'queries': [
            '磷酸铁锂 头部企业 扩产 抢占 高压实 市场 德方纳米 富临精工 丰元股份',
            '四代以上 高压实 磷酸铁锂 供需比 1.08 单吨盈利 高1000-2000元',
        ],
    },
    'dkhx_51': {
        'queries': [
            '工信部 公示 51项 行业标准 报批意见 化工 2026年12月10日',
            '工信部 行业标准报批公示 化工行业标准 2026年12月',
        ],
    },
    'lhy_tran': {
        'queries': [
            '变压器油 出厂价 上调 50-100元/吨 昆仑 长城 2026年12月',
            '中央政治局会议 绿色低碳转型 节能型润滑油 受益 证券日报',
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
                              'snippet': (r.get('content', '') or '')[:240],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211d_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
