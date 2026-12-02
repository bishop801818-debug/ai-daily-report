# -*- coding: utf-8 -*-
"""
[2026-12-02] 热点新闻 URL 回填（脚本首抽签 5 条中 5 条需修正）

背景：generate_hot_news.py 首抽签结果经正文要素级复核后全部不达标：
  #1 news.smm.cn  → 实为 2022-11-10 旧文（标题撞车，内容是 2022 年回收量）
  #2 36kr         → 与 12-01 已发条目同一事件（四部门铁路运输），跨日重复
  #3 chemnet      → JS 空壳页，正文 164 字节不可达
  #4 cls.cn/2429964 → 2026-07-17 公告原文，超 7 天窗口
  #5 chinabaogao  → 正文无 30.5% 核心数字，且页面日期 11-23
⇒ 全部回填为「早报 source 反查真源」命中的可验证直链，并保持 5 个不同 BU。

写法：io.open(newline='') 读 → 统一 CRLF → 写回，避免 diff 从 45 行膨胀到数百行。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

# (1-based 序号, bu, title, url, url_source)
BACKFILL = {
    1: ('常州锂源事业部',
        '湖南裕能斥资240亿元在贵州投建磷酸铁锂全产业链项目',
        'https://finance.sina.cn/2026-12-01/detail-inkarnqa3012716.d.html',
        '贵州年产120万吨磷酸铁锂项目落地_新浪财经'),
    2: ('可兰素事业部',
        '印度批准6个尿素厂扩建项目，总投资约58亿美元',
        'https://k.sina.com.cn/article_5953190046_162d6789e06703yj7d.html',
        '印度批准6个尿素厂扩建项目_新浪新闻（中化新网）'),
    3: ('山东美多事业部',
        '邦普循环2025年回收量21万吨、市占率30.5%',
        'https://libattery.ofweek.com/2026-11/ART-36007-8420-30713639.html',
        '电池回收，千亿市场加速形成_OFweek锂电网（湖北日报）'),
    4: ('法恩莱特事业部',
        '安徽池州明年将开建年产50万吨电解液项目',
        'https://www.dongzhi.gov.cn/Content/show/793128.html',
        '50亿项目落地东至，2027年开工！_东至县人民政府'),
    5: ('龙蟠时代事业部',
        '12月中国锂电总排产约266GWh，环比下降17.6%',
        'https://news.qq.com/rain/a/20261127A04YTO00',
        '弱现实压制，锂价与锂电股同步创新低_腾讯新闻'),
}


def main():
    with io.open(JSON_PATH, 'r', encoding='utf-8', newline='') as f:
        raw = f.read()
    data = json.loads(raw)
    news = data.get('news', [])
    assert len(news) == 5, '新闻数不是 5：%d' % len(news)

    for idx, (bu, title, url, src) in BACKFILL.items():
        n = news[idx - 1]
        n['bu'] = bu
        n['title'] = title
        n['url'] = url
        n['url_source'] = src
        n['date'] = data.get('date') or '2026-12-02'
        print('[%d] %s | %s' % (idx, bu, title))

    out = json.dumps(data, ensure_ascii=False, indent=2)
    # 保持 CRLF（hot_news_data.json 历史为 CRLF；改 LF 会让 diff 从 45 行膨胀到数百行）
    out = out.replace('\r\n', '\n').replace('\n', '\r\n')
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(out)
    print('\n已写回 %s（CRLF）' % JSON_PATH)


if __name__ == '__main__':
    main()
