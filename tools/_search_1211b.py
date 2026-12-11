# -*- coding: utf-8 -*-
"""
[2026-12-11 临时工具 2] 换条候选真源搜索（第二批）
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
    # #3 换条：龙蟠时代（锂盐/磷酸铁锂）
    'lpsd_li': {
        'queries': [
            '碳酸锂期货 12月10日 收盘 价格 下跌 万吨',
            '云南 20万吨 磷酸铁锂 项目 新进展 环评公示',
            '天奈科技 终止 锂电材料 眉山 生产基地 项目',
            '锂盐 碳酸锂 12月11日 行情 消息',
        ],
    },
    # #5 换条：常州锂源（高压实磷酸铁锂）
    'czly_hgz': {
        'queries': [
            '磷酸铁锂 高压实 第四代 大规模出货 第五代 验证阶段',
            '德方纳米 第四代 高压实 磷酸铁锂 稳定批量供货',
            '高压实 磷酸铁锂 能量密度 180-200Wh/kg 需求增长',
        ],
    },
    # 备选：润滑油（变压器油 / 绿色低碳）
    'lhy_oil': {
        'queries': [
            '昆仑 长城 变压器油 出厂价 上调 50-100元/吨 2026年12月',
            '中石化长城润滑油 酯类变压器油 工业化试验',
            '中央政治局会议 绿色低碳转型 节能型润滑油 2026年12月',
        ],
    },
    # 备选：法恩莱特（电解液 / 十五五规划）
    'felt_mkt': {
        'queries': [
            '电解液 市场价格 下跌 六氟磷酸锂 6F 添加剂 VC 价格走弱 2026年12月',
            '新型电池产业发展 十五五 规划 长寿命锂电池 循环寿命 1.5万次',
        ],
    },
    # 备选：山东美多（回收 / 钴价）
    'sdmd_rec': {
        'queries': [
            '五矿新能 回收 前驱体 正极 绿色循环 一南一北 电池回收基地',
            '电解钴 均价 反弹 33.1万元/吨 回收原料 价格',
        ],
    },
    # 备选：迪克化学（化工标准 / 制动液）
    'dkhx_chem': {
        'queries': [
            '工信部 公示 51项 行业标准 报批意见 4项化工行业标准',
            '机动车 制动液 强制认证 CCC 摩托车 刹车油',
        ],
    },
}


def tavily(query, key, days=None):
    body = {'api_key': key, 'query': query, 'search_depth': 'advanced',
            'include_answer': False, 'max_results': 8}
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
    keys = sys.argv[1:] or list(TOPICS)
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
                              'snippet': (r.get('content', '') or '')[:280],
                              'published': r.get('published_date', ''),
                              'score': round(r.get('score', 0), 3)})
                print('  [%.3f] %s' % (r.get('score', 0), (r.get('title', '') or '')[:62]))
                print('         %s' % u)
                print('         pub=%s' % (r.get('published_date', '') or ''))
            time.sleep(0.4)
        out[tk] = cands
    op = os.path.join(ROOT, 'tools', '_search_1211b_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
