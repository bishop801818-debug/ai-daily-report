# -*- coding: utf-8 -*-
"""
[2026-12-14 临时工具] 热点 URL 真源检索（Tavily）

用途：脚本首抽 URL 时效/内容不合格时，重新检索候选真源。
输出：tools/_search_1214_out.json（不写 hot_news_data.json，待人工/探针核验）
用法：python tools/_search_1214.py [topic_key ...]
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
    # ===== 当前 5 条中 URL 有问题的：找真源 =====
    # #1 felt 沧州环评（itdcw 为 12-03，需 12-08 之后的镜像/转载）
    'felt_cangzhou': {
        'queries': [
            '沧州和力化工 年产4万吨锂离子电池电解液添加剂 环境影响评价 第二次信息公示',
            '沧州临港 和力化工 氯代碳酸乙烯酯 CEC 4万吨 项目 公示',
            '同花顺 沧州 4万吨 电解液添加剂 环评公示',
        ],
    },
    # #3 lpsd 碳酸锂周度产量 2.78万吨（须含"2.78万吨"或浙商期货口径）
    'lpsd_li2co3': {
        'queries': [
            '碳酸锂 周度产量 2.78万吨 库存 去化',
            '浙商期货 碳酸锂 周报 12月 产量 2.78万吨 质量边际',
            '碳酸锂 周度产量 下降 2.78万吨 12月13日',
        ],
    },
    # #4 sjl/czly 海四达钠星内江基地投产（须有真实"投产"新闻）
    'sjl_haisida': {
        'queries': [
            '海四达钠星 内江 6GWh 钠离子电池 基地 投产',
            '内江 川渝钠离子电池产业园 海四达钠星 投产 大圆柱',
            '起点钠电 海四达钠星 钠电产线 投产 2026年12月',
        ],
    },
    # #5 dkhx 西藏 2026 年产品质量监督抽查（须 2026 年）
    'dkhx_xizang': {
        'queries': [
            '西藏自治区市场监督管理局 2026年 产品质量监督抽查 情况通报',
            '西藏 2026 车用防冻液 冷却液 抽查 合格 通报',
            '西藏自治区质量协会 市场监督管理信息 2026 抽查通报',
        ],
    },
    # ===== 备选（来自当日早报 topnews 池，跨日去重 PASS 者）=====
    'czly_wanhua': {
        'queries': [
            '万华化学 255万吨 磷酸铁锂 项目 节能审查 公示 山东',
            '万华化学 磷酸铁锂 255万吨 获批 节能',
            '万华 磷酸铁锂 一体化项目 环评 山东 淄博 2026年12月',
        ],
    },
    'sdmd_bangpu': {
        'queries': [
            '邦普循环 累计回收处理废旧电池 80万吨 锂回收率 96.5%',
            '邦普循环 宁乡 废旧电池 回收 锂回收率 96.5% 2026年12月',
            '湖南邦普 循环 回收 80万吨 新闻',
        ],
    },
    'sdmd_wukuang': {
        'queries': [
            '五矿新能 回收 前驱体 正极 循环体系 供应链 碳数据 85%',
            '五矿新能 锂电回收 碳足迹 碳数据 85% 2026',
            '第一财经 五矿新能 循环体系 正极碳数据',
        ],
    },
    'sdmd_jinchang': {
        'queries': [
            '金昌经开区 2万吨 黑粉 精深加工 5万吨 退役电池 回收 项目',
            '金昌 经济技术开发区 黑粉 精深加工 退役电池 回收项目 推介',
            '金昌市 招商 废旧锂电池 黑粉 回收 2026年12月',
        ],
    },
    'dkhx_eg': {
        'queries': [
            '乙二醇 现货价格 6283元/吨 华东主港 库存 回升 5.5万吨',
            '生意社 乙二醇 6283元 库存 12月11日',
            '乙二醇 价格 下跌 华东主港库存 12月 生意社',
        ],
    },
    'felt_6f': {
        'queries': [
            '六氟磷酸锂 价格 周环比 下跌 5.84% 7.25万元/吨',
            '六氟磷酸锂 均价 7.25万元/吨 12月',
            '西部证券 六氟磷酸锂 电解液 价格 12月 研报',
        ],
    },
    'lpsd_304': {
        'queries': [
            '12月 中国电池企业 总排产 304.48GWh 环比降5.6%',
            '电池排产 304.48GWh 锂盐需求 季节性走弱 12月',
            '华福证券 电池 排产 12月 304GWh',
        ],
    },
    'czly_cyl': {
        'queries': [
            '大圆柱 磷酸铁锂 电芯 全极耳 降低内阻 应用场景 拓宽',
            '维科网 大圆柱 磷酸铁锂 电芯 全极耳 内阻',
            '大圆柱磷酸铁锂 电芯 2026年12月 全极耳技术',
        ],
    },
    'bych_qw': {
        'queries': [
            '湖南七维氢能 催化剂 膜电极 小批量制备 PEM 配套验证',
            '七维氢能 膜电极 电解水制氢装备 株洲',
            '株洲市生态环境局 七维氢能 环评',
        ],
    },
    'bych_elec': {
        'queries': [
            'Electrogenos 730万美元 融资 兆瓦级 电解槽',
            'Electrogenos financing electrolyzer 7.3 million',
            '兆瓦级电解槽 研发 商业化 730万美元 融资 2026',
        ],
    },
    'kls_urea': {
        'queries': [
            '尿素 周报 印标 开标 延期 12月15日 下游开工 提升缓慢',
            '2027年 尿素 基本面 供需格局 展望 供需双增 库存高位',
            '尿素 价格 2026年12月 期货周报 印标',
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
    op = os.path.join(ROOT, 'tools', '_search_1214_out.json')
    with open(op, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('\n>>> saved %s' % op)


if __name__ == '__main__':
    main()
