# -*- coding: utf-8 -*-
"""
[2026-12-07] 热点新闻真源回填（按 1-based 序号）

脚本首抽签 5 条中 4 条需回填：
  #1 felt 电解液配方定制化  → chinasihan.com 页面日期 2026-02-05（超 7 天窗口 10 个月）
  #3 czly 德方纳米定增29亿  → 与 12-03 已发 #3 同一事件（跨日重复）
  #4 bych 郑州氢能试点      → 与 12-03 已发 #1 同一事件（跨日重复）+ 要素组缺价格数据
  #5 kelan 华泰尿素年报     → hibor.com.cn 正文抓取为空（JS 空壳），recall 0.103

替换策略：全部回到各 BU 当日 topnews 段取替代项（保证热点卡片与早报页面同源），
最终 5 个不同 BU：法恩莱特 / 山东美多 / 常州锂源 / 龙蟠时代 / 润滑油。

经 tools/_probe_1203.py 三维复核（页面日期 + 要素组 + recall）全部 PASS：
  recall >= 0.40 且 要素组全命中 且 页面日期在 7 天窗口内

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
        "bu": "法恩莱特事业部",
        "title": "电解液价格周环比普跌3%-7%，六氟磷酸锂均价降至7.5万元/吨",
        "url": "https://finance.sina.com.cn/money/future/nyzx/2026-12-04/doc-inkayizm5743007.shtml",
        "url_source": "生意社：本周六氟磷酸锂价格延续下行（11.30-12.4）_新浪财经",
    },
    {
        "bu": "山东美多事业部",
        "title": "达州5万吨磷酸铁锂再生修复产线投产，材料回收率突破99%",
        "url": "https://www.dazhou.gov.cn/news-show-273549.html",
        "url_source": "达州东部经开区全力打造西南动力电池回收利用区域中心_达州市人民政府",
    },
    {
        "bu": "常州锂源事业部",
        "title": "磷酸铁锂逆势涨500元：动力型报42000元、储能型报40800元",
        "url": "https://www.cjys.cn/news/ZX018/202612/a9483984a54b4ab98794a1bb2782676c.html",
        "url_source": "碳酸锂冲高回落跌2800元！锂辉石却连续2日狂飙超8%_长江有色金属网",
    },
    {
        "bu": "龙蟠时代事业部",
        "title": "国科能源兰州新区30GWh电池项目一期下线，西北锂电闭环制造能力形成",
        "url": "https://www.lzxq.gov.cn/system/2026/12/06/031469212.shtml",
        "url_source": "国科能源兰州新区30GWh新能源电池项目（一期）电池产品正式下线_兰州新区门户网站",
    },
    {
        "bu": "润滑油事业部",
        "title": "壳牌2027年III类基础油“三线并进”与废油扩产，全球高端供应格局生变",
        "url": "http://www.lube-info.com/2026/1204/18399.html",
        "url_source": "壳牌2027年III类基础油“三线并进”与废油扩产_润滑油情报网",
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
