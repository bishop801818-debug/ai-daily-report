# -*- coding: utf-8 -*-
"""
[2026-12-11 临时工具] 热点 URL 真源搜索（Tavily 多查询变体）

用途：抽签后 URL 失效/重复/换条时，重新检索候选真源。
用法：python tools/_search_1211.py <topic_key> [more_keys...]
输出：tools/_search_1211_out.json（不写入 hot_news_data.json，待人工核验）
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
    # #1 换条：三金锂电（固态锂电池和电池组安全技术规范国家标准启动会）
    'sjl_std': {
        'queries': [
            '固态锂电池和电池组安全技术规范国家标准启动会在京召开',
            '固态锂电池 电池组 安全技术规范 国家标准 启动会 2026年12月',
            '工信部 固态锂电池安全技术规范 国家标准 2026',
        ],
    },
    # #3 换条：山东美多（动力电池数字身份证 / 24位编码）
    'sdmd_id': {
        'queries': [
            '动力电池数字身份证 征求意见 24位编码 全链条 2027年施行',
            '动力电池数字身份证 征求意见稿 工信部 编码',
            '新能源汽车 动力电池 数字身份证 编码 国家标准',
        ],
    },
    # #4 换条：铂源催化（湖南七维氢能催化剂与膜电极产业化）
    'bych_qw': {
        'queries': [
            '湖南七维氢能 催化剂 膜电极 产业化 小批量制备',
            '七维氢能 膜电极 电解水制氢装备 配套验证',
            '仙湖实验室 PEM电解水制氢系统 出口 拉脱维亚',
        ],
    },
    # #5 换条：可兰素 → 换到润滑油/山东美多（华鲁恒升尿素 / 变压器油）
    'kls_hualu': {
        'queries': [
            '华鲁恒升 中颗粒尿素 出厂报价 上调 10元/吨 1755元/吨',
            '昆仑 长城 变压器油 出厂价 上调 50-100元/吨 2026',
            '中石化长城润滑油 酯类变压器油 工业化试验',
        ],
    },
    # 备选：常州锂源（高压实磷酸铁锂 / 云南20万吨项目）
    'czly_hgz': {
        'queries': [
            '德方纳米 第四代 高压实 磷酸铁锂 稳定批量供货',
            '磷酸铁锂 高压实 第四代 大规模出货 第五代 验证',
            '云南 20万吨 磷酸铁锂 项目 新进展 环评',
        ],
    },
    # 备选：迪克化学（工信部公示51项行业标准报批意见）
    'dkhx_std': {
        'queries': [
            '工信部 公示 51项 行业标准 报批意见 4项化工行业标准',
            '工信部 行业标准 报批意见 公示 2026年12月',
        ],
    },
    # 备选：法恩莱特（电解液市场量价齐跌 6F VC）
    'felt_price': {
        'queries': [
            '电解液 市场价格 下跌 六氟磷酸锂 6F VC 添加剂 价格走弱',
            '电解液 行情 2026年12月 六氟磷酸锂 均价',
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
    op = os.path.join(ROOT, 'tools', '_search_1211_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
