# -*- coding: utf-8 -*-
"""[2026-12-15] 热点新闻真源回填（脚本首抽 4/5 URL 语义错配 + felt 跨日撞车后的回写）

背景：
  - generate_hot_news.py 首抽 5 条：#1 czly / #2 dkhx / #3 sjl / #4 felt / #5 dkhx
  - 实测：#1#2#4#5 URL 指向无关文章（龙蟠产能利用率 / IDC AI市场 / 股东会决议 / 担保公告）
  - #4 felt「石大胜华电解液开始出货」与 12-14 已发热点 max=1.000 撞车 → felt 全池 0 PASS
  - #2#5 同为 dkhx → BU 未分散
  ⇒ 最终按「当日早报 topnews 池 + 跨日去重 PASS + 三维复核 PASS + 5 BU 分散」重选 5 条

每条均已过 tools/_probe_1203.py 三维复核（页面日期 + 要素组 + recall≥0.40）
"""
import json
import os

ROOT = r'D:/trae/AI Daily report'
JSONP = os.path.join(ROOT, 'hot_news_data.json')

# 终态 5 条：序号 / BU / 标题 / 真源 URL / 来源域 / 要素组(复核用) / 页面日期 / recall
FINAL = [
    {
        'bu': '三金锂电事业部',
        'title': '工信部发布三新管理办法，提高车企创新准入门槛',
        'url': 'https://news.qq.com/rain/a/20261214A0FRWZ00',
        'url_source': '腾讯新闻（第一财经官方账号）',
        'groups': [['工信部'], ['三新'], ['准入'], ['2027年1月1日']],
        'page_date': '2026-12-15', 'recall': 0.619,
        'note': '原 #3 保留标题换真源；第一财经原文，页面日期 2026-12-15，4/4 要素命中',
    },
    {
        'bu': '常州锂源事业部',
        'title': '中西部新增产能占比预计达35%，成为正极材料新增长极',
        'url': 'https://www.gepresearch.com/88/view-1391651-1.html',
        'url_source': '全球环保研究网',
        'groups': [['正极材料'], ['35%'], ['中西部'], ['产能']],
        'page_date': '2026-12-08', 'recall': 0.708,
        'note': '早报 czly 同源（source=全球环保研究网）；4/4 要素命中',
    },
    {
        'bu': '迪克化学事业部',
        'title': '怡达股份自主开发机动车制动液并批量配套新能源制动系统产业链',
        'url': 'https://m.10jqka.com.cn/20261214/c682851193.shtml',
        'url_source': '同花顺财经（新华财经）',
        'groups': [['怡达股份'], ['制动液'], ['新能源汽车']],
        'page_date': '2026-12-14', 'recall': 0.852,
        'note': '原 #5 保留标题换真源；正文含「自主开发机动车制动液…已批量配套供给新能源汽车制动系统产业链」逐字要素',
    },
    {
        'bu': '润滑油事业部',
        'title': '基础油价格小幅上涨2.6%，150N周均价报10379元/吨',
        'url': 'https://nenghua.mysteel.com/a/26121108/6A3DF68763281D8C.html',
        'url_source': '我的钢铁网（Mysteel）',
        'groups': [['基础油'], ['150N'], ['10379'], ['2.6%']],
        'page_date': '2026-12-11', 'recall': 0.897,
        'note': '早报 lubricant 同题；专篇非聚合页；4/4 要素命中',
    },
    {
        'bu': '龙蟠时代事业部',
        'title': '碳酸锂供应端收缩支撑锂价反弹，短期关注上方9万压力位',
        'url': 'https://mp.weixin.qq.com/s?__biz=MzAxMDI2NTAwNw==&mid=2652294193&idx=2&sn=dbdc935d9de83ef07ff5ceeca181f080&chksm=8126420712551443a5c91068ef179589b8e382cba58bfb54c6b673836157081ebc555c491ed0#rd',
        'url_source': '建信期货（微信公众号）',
        'groups': [['碳酸锂'], ['供应端'], ['9万'], ['去库']],
        'page_date': '2026-12-14', 'recall': 0.960,
        'note': '早报 lpsd 同题；4/4 要素命中，recall 0.960',
    },
]

with open(JSONP, encoding='utf-8') as f:
    data = json.load(f)

news = []
for i, item in enumerate(FINAL, 1):
    news.append({
        'bu': item['bu'],
        'title': item['title'],
        'date': '2026-12-15',
        'url': item['url'],
        'url_source': item['url_source'],
        'image_url': '',          # 由 sync_news_images.py 按序号确定性回填
    })

data['news'] = news
data['date'] = '2026-12-15'
data['generated_at'] = data.get('generated_at', '')

# 保留 CRLF（hot_news_data.json 历史约定），避免 diff 4→45 行
txt = json.dumps(data, ensure_ascii=False, indent=2).replace('\n', '\r\n')
with open(JSONP, 'w', encoding='utf-8', newline='') as f:
    f.write(txt)

print('✅ 已回填 %d 条真源（5 BU 分散）' % len(news))
for i, n in enumerate(news, 1):
    print('  %d. [%s] %s' % (i, n['bu'], n['title']))
    print('     %s' % n['url'])
    print('     页面日期=%s recall=%.3f | %s' % (
        FINAL[i - 1]['page_date'], FINAL[i - 1]['recall'], FINAL[i - 1]['note']))
