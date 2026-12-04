# -*- coding: utf-8 -*-
"""
[2026-12-04] 热点新闻真源回填（按 1-based 序号）

本轮脚本首抽签 5 条 URL 全部需回填（延续 11-24→12-03 模式）：
  #1 czly 德方纳米定增  → 与 12-03 已发 #3 同一事件（跨日重复）
  #2 lubricant 统一石化 → 网易订阅自媒体页（权威性弱）
  #3 dkhx 北京绿色低碳  → 该政策在 9 个 BU 全量重复，无 BU 区分度
  #4 bych 国金证券氢能  → fxbaogao 为 JS 空壳站（12-03 同样被否）
  #5 bych 重庆江津氢能  → 与 12-01 已发 #5 同一事件（跨日重复）+ 与 #4 同 BU

最终 5 条经 tools/_probe_1203.py 三维复核（页面日期 + 要素组 + recall）全部 PASS：
  recall>=0.40 且 要素组全命中 且 页面日期在 7 天窗口内
  跨日标题相似度 max=0.333（阈值 0.45）/ 组内两两 max=0.222 / 5 个不同 BU

写回规则：
  - open(..., newline='') 读，统一 CRLF，写回亦 CRLF ⇒ diff 行数不膨胀
  - image_url 置空，由 sync_news_images.py 按序号确定性回填（严禁手写）
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

BACKFILL = [
    {
        "bu": "常州锂源事业部",
        "title": "四川富临年产35万吨正极材料项目B区全线量产",
        "url": "https://mztoday.gov.cn/show/97536.html",
        "url_source": "绵竹：挺起工业硬脊梁 勇立潮头攀高峰_今日绵竹（绵竹市人民政府）",
    },
    {
        "bu": "法恩莱特事业部",
        "title": "当升科技拟投建固态电解质项目，优先建设氧化物产线",
        "url": "https://www.stcn.com/article/detail/4360295.html",
        "url_source": "当升科技拟3.04亿元投建年产2000吨固态电解质项目_证券时报网",
    },
    {
        "bu": "龙蟠时代事业部",
        "title": "碳酸锂期货主力涨至88520元/吨，单日涨幅2.55%",
        "url": "https://futures.cngold.org/c/2026-12-04/c10922401.html",
        "url_source": "碳酸锂日报：短期锂价预计维持偏弱震荡 反弹不宜追高_金投网（华泰期货）",
    },
    {
        "bu": "山东美多事业部",
        "title": "浙江天能2.3万吨锂电池回收项目技改升级，新增氯化钴/氯化镍产品",
        "url": "https://finance.sina.cn/2026-12-03/detail-inkavyuc2250337.d.html",
        "url_source": "11月锂电池回收项目汇总_新浪财经（转电池工业网）",
    },
    {
        "bu": "润滑油事业部",
        "title": "统一石化销量同比增长25%，位列全球润滑油企业第23位",
        "url": "https://www.tongyioil.com/html/202612/a26578.htm",
        "url_source": "行业缩量，销量增长25%，刘润年度演讲中的统一石化案例_统一石化官网",
    },
]


def main():
    with open(JSON_PATH, encoding="utf-8", newline="") as f:
        raw = f.read()
    data = json.loads(raw)

    news = data.get("news", [])
    if len(news) != len(BACKFILL):
        print("❌ 条数不匹配：json=%d backfill=%d" % (len(news), len(BACKFILL)))
        raise SystemExit(1)

    for i, item in enumerate(news):
        b = BACKFILL[i]
        item["bu"] = b["bu"]
        item["title"] = b["title"]
        item["url"] = b["url"]
        item["url_source"] = b["url_source"]
        item["date"] = data.get("date", item.get("date", ""))
        item["image_url"] = ""  # 由 sync_news_images.py 回填

    out = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    with open(JSON_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out)

    print("✅ 已回填 %d 条真源 URL：" % len(BACKFILL))
    for i, b in enumerate(BACKFILL, 1):
        print("   %d. [%s] %s" % (i, b["bu"], b["title"][:44]))
        print("      %s" % b["url"])


if __name__ == "__main__":
    main()
