# -*- coding: utf-8 -*-
"""
[2026-11-30 临时工具] 热点新闻 URL 真源反查（4 条语义错配条目）

复用 tools/_find_true_source.py 的东方财富站内搜索 API，
针对今日抽签错配的 4 条早报标题做要素级查询变体 + 正文要素核验。

用法：python tools/_find_source_1130.py
"""
import importlib.util
import re
import sys
import time

_spec = importlib.util.spec_from_file_location('fts', 'tools/_find_true_source.py')
fts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fts)

TOPICS = {
    'lpsd_vrf': {
        'title': '国家能源局将兆瓦级全钒液流电池储能系统列入首台套清单',
        'must': ['全钒液流', '首台套'],
        'must_any': [['国家能源局'], ['兆瓦级'], ['首台套']],
        'queries': [
            '国家能源局 第六批 首台套 重大技术装备 清单 兆瓦级 全钒液流电池储能系统',
            '全钒液流电池 储能系统 列入 首台套清单 国家能源局',
            '兆瓦级 模块化 并联架构 全钒液流电池储能系统 首台套',
        ],
    },
    'sdmd_ningxiang': {
        'title': '宁乡废旧锂电池回收利用产业集群入选国家中小企业特色产业集群',
        'must': ['宁乡', '锂电池'],
        'must_any': [['特色产业集群'], ['回收利用'], ['中小企业']],
        'queries': [
            '宁乡 废旧锂电池回收利用产业集群 入选 国家中小企业特色产业集群',
            '宁乡市 废旧锂电池 回收 特色产业集群 新一批名单',
            '国家中小企业特色产业集群 宁乡 废旧锂电池 邦普循环',
        ],
    },
    'kelan_urea': {
        'title': '尿素企业库存177.66万吨处近五年98.61%分位，高库存格局维持',
        'must': ['177.66', '98.61'],
        'must_any': [['尿素'], ['企业库存'], ['分位']],
        'queries': [
            '尿素 企业库存 177.66万吨 近五年 98.61%分位',
            '尿素 企业总库存 177.66万吨 下降10.2万吨 2026年11月25日',
            '尿素 高库存 格局 出口消息 提振情绪 企业库存分位',
        ],
    },
    'felt_anticompetition': {
        'title': '反内卷政策对电解液呈结构性利好，材料环节暂未纳入管控',
        'must': ['电解液'],
        'must_any': [['反内卷'], ['材料环节'], ['管控'], ['产能预警']],
        'queries': [
            '反内卷政策 电解液 结构性利好 材料环节 暂未纳入管控',
            '电解液 政策环境 需求侧鼓励 供给侧规范 贸易侧退坡 2026',
            '中投顾问 电解液 反内卷 容量电价 产能预警 材料类项目 不在管控之列',
        ],
    },
}


def body_text(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    keys = [only] if only else list(TOPICS.keys())
    for k in keys:
        spec = TOPICS[k]
        print('=' * 78)
        print('TOPIC: %s  |  %s' % (k, spec['title']))
        seen = set()
        scored = []
        for q in spec['queries']:
            print('-- 查询: %s' % q)
            cands = fts.em_search(q)
            if not cands:
                print('   (无结果)')
                continue
            for c in cands:
                u = c['url'].split('?')[0]
                if u in seen:
                    continue
                seen.add(u)
                try:
                    text, nbytes = fts.fetch_text(c['url'])
                except Exception as e:
                    print('   ⚠️ 抓取失败 %s :: %s' % (u[:70], e.__class__.__name__))
                    continue
                b = body_text(text)
                tm = re.search(r'<title[^>]*>(.*?)</title>', text, re.S | re.I)
                ptitle = re.sub(r'\s+', ' ', tm.group(1)).strip() if tm else '(no title)'
                hits = [w for w in spec['must'] if w in b]
                grp_hit = [g for g in spec['must_any'] if any(w in b or w in ptitle for w in g)]
                score = len(hits) + len(grp_hit)
                if score >= len(spec['must']) + 2:
                    scored.append((score, c['date'], ptitle, c['url'], hits, grp_hit))
                print('   %s score=%d bytes=%-7d %s' % (
                    '✅' if score >= len(spec['must']) + 2 else '  ', score, nbytes, u[:78]))
                print('      标题: %s' % ptitle[:80])
                print('      命中: %s | 要素组: %s' % (hits, grp_hit))
        print('-- 最佳候选排序 --')
        for s, d, t, u, h, g in sorted(scored, key=lambda x: -x[0])[:6]:
            print('   [%d] %s\n       %s\n       %s' % (s, u, t[:80], '命中=%s 组=%s' % (h, g)))
        print()


if __name__ == '__main__':
    main()
