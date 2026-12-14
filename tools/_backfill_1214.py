# -*- coding: utf-8 -*-
"""
[2026-12-14] 热点 URL 真源回填（脚本首抽 URL 时效/内容不合格 → 换真源）

替换依据（每条均经 tools/_probe_1203.py 三维复核：页面日期 + 要素组 + recall）：
 #1 沧州环评：首抽 itdcw.com/news/qiye/12031595612026.html 页面日期 2026-12-03（事件本身为 12-01 二次公示）
     → 换「沧州临港经济技术开发区」官方公示页（http://www.czcip.gov.cn/...，2026-12-01，一手政府源，
       页面标题即「…环境影响评价第二次信息公示」，recall=0.593 要素全命中）
     → 注：itdcw.com/news/dczk/120Q59C12026.html（电解液周报 12-08）已于 12-09 作为法恩莱特条目发布，
       本轮不重复使用，避免跨日重复 URL
 #2 博汇股份：caiwennews 12-08，全部要素命中（近万吨/Ⅲ类/基础油/直供/单批次），保留
 #3 碳酸锂 2.78 万吨：首抽 SMM newenergy.smm.cn 页面为付费预览，正文无「2.78」「质量边际弱化」
     → 换新浪财经原发《碳酸锂日报：周度库存延续去化 价格区间震荡》（华泰期货，2026-12-11），
       正文含「碳酸锂周度总产量27850吨，环比-1277吨」＝2.78 万吨，库存 47145 吨环比-705 吨
 #4 海四达钠星：首抽 itdcw.com/news/focus/01201532422026.html 页面日期 2026-01-20（11 个月前），
     正文「力争2026年8月实现首批产线投产」与标题「已投产」矛盾
     → 换「内江市人民政府」官网（2026-12-11，一手政府源，海四达/钠/内江/投产 全命中，
       含「全极耳大圆柱钠离子电芯」；recall=0.654 为各候选最高）
 #5 西藏抽查：首抽 xzqa.org.cn 页面日期 2025-09-03，且为 2025 年第二期数据，与标题「2026 年」矛盾
     → 换西藏自治区市场监督管理局官网《关于2026年工业产品质量监督抽查情况的通报（第三期）》
       （2026-12-11，车用防冻液 52 家销售单位 58 批次；附件 xlsx 内含 32 处「冷却液」记录）

用法：python tools/_backfill_1214.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSONP = os.path.join(ROOT, 'hot_news_data.json')

REPL = {
    1: 'http://www.czcip.gov.cn/czcip/c100999/202612/01c6dddd1d0743418008b4de38d2d158.shtml',
    3: 'https://finance.sina.com.cn/money/future/fmnews/2026-12-11/doc-inkctktx6404390.shtml',
    4: 'https://www.neijiang.gov.cn/njs/bmdt/202612/4ade3f3fc48b4037a2e671bc10fabf57.shtml',
    5: 'http://amr.xizang.gov.cn/content/tzgg/6b1bb43be4b033a0f3767b65.htm',
}

SRC = {
    1: '沧州临港经济技术开发区',
    3: '新浪财经（华泰期货）',
    4: '内江市人民政府',
    5: '西藏自治区市场监督管理局',
}


def main():
    with open(JSONP, encoding='utf-8', newline='') as f:
        raw = f.read()
    data = json.loads(raw)
    news = data.get('news', [])
    for idx, n in enumerate(news, 1):
        if idx in REPL:
            old = n.get('url')
            n['url'] = REPL[idx]
            n['source'] = SRC[idx]
            print('#%d' % idx)
            print('   旧: %s' % old)
            print('   新: %s' % n['url'])
            print('   源: %s' % n['source'])
    # 保持 CRLF 行尾（历史文件为 CRLF，改 LF 会造成 diff 抖动）
    out = json.dumps(data, ensure_ascii=False, indent=2)
    with open(JSONP, 'w', encoding='utf-8', newline='') as f:
        f.write(out.replace('\n', '\r\n'))
    print('\n已写回 %s' % JSONP)


if __name__ == '__main__':
    main()
