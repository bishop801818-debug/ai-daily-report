# -*- coding: utf-8 -*-
"""
[2026-12-03] 热点新闻真源回填（按 1-based 序号）

每条候选均已通过 tools/_probe_1203.py 的三维复核（页面日期 + 要素组 + recall）：
  recall>=0.40 且 要素组全命中 且 页面日期在 7 天窗口内。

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
        "bu": "铂源催化事业部",
        "title": "郑州就氢能综合应用试点方案征求意见",
        "url": "http://finance.eastmoney.com/a/202612023945297121.html",
        "url_source": "郑州就氢能综合应用试点方案征求意见_东方财富网",
    },
    {
        "bu": "山东美多事业部",
        "title": "动力电池数字身份证征求意见稿公开，推动回收全程溯源",
        "url": "https://www.cnenergynews.cn/article/4UGSEBGKcWd",
        "url_source": "动力电池、光伏组件陆续退役，回收赛道风口已至，盈利拐点何时到来？_中国能源网",
    },
    {
        "bu": "常州锂源事业部",
        "title": "德方纳米29亿元定增推进，21.5亿元投建20万吨磷酸盐新材料项目",
        "url": "http://www.zqrb.cn/finance/hangyedongtai/2026-12-02/A1796198634733.html",
        "url_source": "锂电正极材料企业竞逐高端产能_证券日报网",
    },
    {
        "bu": "三金锂电事业部",
        "title": "国内动力电池前10个月装车675.6GWh，同比增长16.9%",
        "url": "https://www.ce.cn/cysc/newmain/yc/jsxw/202612/t20261202_3316870.shtml",
        "url_source": "成本与供给双重推动 三元前驱体价格反弹_中国经济网（转证券日报）",
    },
    {
        "bu": "迪克化学事业部",
        "title": "乙二醇港口库存降至10.9万吨，供应偏紧支撑期价",
        "url": "https://finance.sina.com.cn/money/future/fmnews/2026-12-01/doc-inkarhhe7484854.shtml",
        "url_source": "美伊谈判遥遥无期 乙二醇盘面维持高位宽幅震荡_新浪财经",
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
