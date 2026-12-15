# -*- coding: utf-8 -*-
"""[2026-12-15 临时工具] 热点 URL 真源检索（Tavily）

用途：脚本首抽 URL 时效/内容不合格时，重新检索候选真源。
输出：tools/_search_1215_out.json（不写 hot_news_data.json，待人工/探针核验）
用法：python tools/_search_1215.py [topic_key ...]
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
    # ===== sjl =====
    'sjl_putailai': {
        'queries': [
            '璞泰来 拟投105.8亿元 锂离子电池隔膜 PVDF 项目',
            '璞泰来 105.8亿 隔膜 PVDF 投资 公告 2026年12月',
            '璞泰来 广西 隔膜 PVDF 项目 105.8亿元',
        ],
    },
    'sjl_sanxin': {
        'queries': [
            '工信部 三新 管理办法 新产品 新工艺 新装备 车企 准入门槛',
            '汽车 三新 准入新规 明年1月施行 工信部',
            '工信部 制造业 新产品 新工艺 新装备 管理办法 2026',
        ],
    },
    # ===== czly =====
    'czly_patent': {
        'queries': [
            '磷酸铁锂 专利 布局 年均增长率 10% 正极材料',
            '磷酸铁锂 专利申请 数量 增长 10% 2026年',
            '正极材料 磷酸铁锂 知识产权 专利 密度 2026年12月',
        ],
    },
    'czly_lfp_price': {
        'queries': [
            '2026年 磷酸铁锂 均价 3.8万元/吨 下降5%',
            '磷酸铁锂 材料 均价 预计 稳定 3.8万 2026',
            '2026年磷酸铁锂价格走势 均价预测',
        ],
    },
    # ===== dkhx =====
    'dkhx_yida': {
        'queries': [
            '怡达股份 机动车制动液 批量配套 新能源制动系统',
            '怡达股份 自主开发 制动液 新能源汽车 配套 2026年12月',
            '怡达股份 制动液 产业链 2026年12月',
        ],
    },
    'dkhx_unified': {
        'queries': [
            '统一石化 全场景油液方案 冷却液 制动液 混动 纯电',
            '统一石化 油液 全场景 2026年12月',
            '统一润滑油 冷却液 制动液 纯电车型 方案',
        ],
    },
    # ===== bych =====
    'bych_hohhot': {
        'queries': [
            '呼和浩特经开区 十五五 产业规划 绿氢 全产业链',
            '呼和浩特经济技术开发区 绿氢 产业规划 发布 2026年12月',
            '呼和浩特 绿氢 产业集群 规划 2026',
        ],
    },
    'bych_xueren': {
        'queries': [
            '雪人股份 调整募投项目 燃料电池电堆 氢气压缩液化',
            '雪人集团 募投项目 变更 燃料电池电堆 研发 2026年12月',
            '雪人股份 燃料电池 电堆 氢气液化 研发投入',
        ],
    },
    # ===== lubricant =====
    'lub_baseoil': {
        'queries': [
            '基础油 价格 上涨2.6% 150N 周均价 10379元/吨',
            '基础油 150N 均价 10379元 2026年12月',
            '国内基础油价格 周报 12月 150N 涨2.6%',
        ],
    },
    'lub_eu7': {
        'queries': [
            '欧盟欧7 国六b 润滑油 配方升级 长寿命产品 应用比例 40%',
            '欧7 排放标准 润滑油 长寿命 2026年 占比40%',
            '欧盟欧七 润滑油 换油周期 长寿命 产品 2026',
        ],
    },
    # ===== sdmd =====
    'sdmd_gree': {
        'queries': [
            '格林美 年入370亿 累计申请专利5000多件 主导18项国标',
            '格林美 2025年 营收 370亿 专利5000 国标18项',
            '格林美 专利 国标 领先 2026年12月',
        ],
    },
    'sdmd_bangpu': {
        'queries': [
            '邦普循环 240多个回收网点 社会回收渠道',
            '邦普循环 回收网点 240个 2026年12月',
            '邦普循环 社会回收体系建设 网点数量',
        ],
    },
    # ===== lpsd =====
    'lpsd_supply': {
        'queries': [
            '碳酸锂 供应端收缩 支撑锂价反弹 9万压力位 建信期货',
            '碳酸锂 供应收缩 锂价反弹 9万元 2026年12月',
            '锂价 反弹 供应端 收缩 期货周报 12月',
        ],
    },
    # ===== kelan =====
    'kelan_urea': {
        'queries': [
            '2027年 车用尿素 需求 平台期 增量贡献趋近于零 光大期货',
            '车用尿素 需求 2027 平台期 光大期货 2026年12月',
            '印度招标 150万吨 尿素 连续延期 大越期货',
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
        with urllib.request.urlopen(req, timeout=45) as r:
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
        print('=' * 72)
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
        op = os.path.join(ROOT, 'tools', '_search_1215_out.json')
        with open(op, 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % os.path.join(ROOT, 'tools', '_search_1215_out.json'))


if __name__ == '__main__':
    main()
