# -*- coding: utf-8 -*-
"""
[2026-12-11] 热点新闻换条回填（跨日去重 + URL 语义 + BU 分散 三项触发）

【脚本首抽签 5 条的实测问题】
  #1 sjl「高镍三元在固态/半固态电池领域获新增长点，8系及以上仍是高端动力首选」
     → URL xueqiu.com/1334287437/336734533 页面日期 2025-05-28（19 个月前旧分析贴），
       且正文缺「8系」要素（recall 0.375）、跨日 vs 12-10 已发同事件 0.562 FAIL
     ⇒ 换条 → sjl「固态锂电池和电池组安全技术规范国家标准启动会在京召开」
       （cls.cn/detail/2558871 财联社 12-10，跨日 0.093 PASS，4/4 要素全中，recall 0.958）
  #2 kelan「国家能源局谋划新能源一揽子政策，拓展绿色氢氨醇等非电应用」
     → cls.cn/detail/2558335（财联社 12-10，3/3 要素，recall 0.731）PASS ⇒ 保留
  #3 lpsd「湖南皕成科技年产1万吨电池级碳酸锂项目环评获批」
     → 12-09 已发热点同标题（相似度 1.000）FAIL ⇒ 换条 → czly「磷酸铁锂头部企业扩产抢占高压实市场」
       （163.com/dy/article/LDNL2DSR0532744H 网易订阅 12-09，跨日 0.156 PASS，4/4 要素，recall 0.938）
  #4 bych「佛山氢能产业链跨城辐射加速，仙湖实验室PEM电解水制氢系统出口拉脱维亚」
     → 脚本给的 emwap.eastmoney 12-04 稿缺「拉脱维亚」要素 FAIL
     ⇒ 换源 → 南方日报 12-11「氢聚绿能：一条产业链激活转型新动能」
       （m.sohu.com/a/1113210946_161794，4/4 要素全中含拉脱维亚，recall 0.824）
  #5 kelan「中汽协：1-11月汽车出口首破千万辆，新能源占比过半」
     → URL PASS 但与 #2 同为可兰素事业部，BU 未分散 ⇒ 换条 → dkhx「惠州市科环盛环保科技建设项目环评公示」
       （huizhou.gov.cn 惠州市生态环境局官网 12-10 受理公示，官方一手；跨日 0.094 PASS）
       注：正文含「报废机动车」「拆解」；「制动液/废油液/回收贮存」要素在同页附件 PDF 环评报告中已核实

最终 5 条落在 5 个不同 BU：三金锂电 / 可兰素 / 常州锂源 / 铂源催化 / 迪克化学

写回规则：open(..., newline='') 读，统一 CRLF 写回；image_url 置空由 sync_news_images.py 确定性回填
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

BACKFILL = {
    1: {
        "bu": "三金锂电事业部",
        "title": "固态锂电池和电池组安全技术规范国家标准启动会在京召开",
        "url": "https://www.cls.cn/detail/2558871",
        "url_source": "固态锂电池安全技术规范国标启动会召开 宁德时代、比亚迪等参会 测试标准成焦点_财联社",
    },
    3: {
        "bu": "常州锂源事业部",
        "title": "磷酸铁锂头部企业扩产抢占高压实市场",
        "url": "https://www.163.com/dy/article/LDNL2DSR0532744H.html",
        "url_source": "磷酸铁锂头部企业扩产抢占高压实_网易订阅（电池网）",
    },
    4: {
        "bu": "铂源催化事业部",
        "title": "佛山氢能产业链跨城辐射加速，仙湖实验室PEM电解水制氢系统出口拉脱维亚",
        "url": "https://m.sohu.com/a/1113210946_161794",
        "url_source": "氢聚绿能：一条产业链激活转型新动能_南方日报",
    },
    5: {
        "bu": "迪克化学事业部",
        "title": "惠州市科环盛环保科技建设项目环评公示：报废机动车拆解须规范回收制动液等油液",
        "url": "http://www.huizhou.gov.cn/zdlyxxgk/hjbhxxgk/jsxmhjyxpjxx/content/post_5911629.html",
        "url_source": "建设项目受理信息公示（惠州市科环盛环保科技有限公司拆解报废机动车生产建设项目）_惠州市生态环境局",
    },
}


def main():
    with open(JSON_PATH, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    data = json.loads(raw)
    news = data.get("news", [])
    if len(news) != 5:
        raise SystemExit("news 条数异常: %d" % len(news))

    for idx, item in sorted(BACKFILL.items()):
        n = news[idx - 1]
        for k, v in item.items():
            n[k] = v
        n["image_url"] = ""
        print("[%d] [%s] %s" % (idx, item["bu"], item["title"]))
        print("    url -> %s" % item["url"])

    out = json.dumps(data, ensure_ascii=False, indent=2)
    out = out.replace("\r\n", "\n").replace("\n", "\r\n")
    with open(JSON_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("\n[OK] 换条回填 %d 条，CRLF 行尾保持" % len(BACKFILL))


if __name__ == "__main__":
    main()
