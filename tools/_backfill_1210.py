# -*- coding: utf-8 -*-
"""
[2026-12-10] 热点新闻真源回填（按 1-based 序号）

脚本首抽签 5 条 URL 中 2 条不合格：
  #4 kls 印度招标推迟至12月10日开标，意向采购150万吨
     → 脚本给的 pt.cacac.com.cn/xuqiu/detail/313 实为「印度计划采购170万吨散装尿素」
       页面日期 2021-09-16（旧闻 5 年）⇒ 换新浪看点 k.sina.com.cn
       正文：「印度NFL 150万吨招标，截标时间从8日推迟到10日」双要素齐备
       页面日期 2026-12-10、要素 5/5、recall 0.583
  #5 lubricant 埃克森美孚印度首座润滑油工厂投产，年产能最高15.9万千升
     → 脚本给的 news.chemnet.com/toutiao/detail-100077.html 实为 791 字节 JS 空壳
       （HTTP200 但无正文）⇒ 换印度行业权威媒体 autocarpro.in
       正文：first lubricants manufacturing plant in India in Raigad, Maharashtra
            / annual capacity of 159,000 kiloliters / 07 Dec 2026
       页面日期 2026-12-07、要素 5/5、英文标题 recall 1.000
       （该 URL 即微信公众号《汽车》2026-12-08 引用信源，交叉验证一致）

保留（首抽签即 PASS）：
  #1 czly 国科能源兰州30GWh → www.163.com（12-07、要素 5/5、recall 0.900）
  #2 felt 工信部电解液泄漏考核 → feng.ifeng.com（12-09、要素 4/4、recall 0.957）
  #3 bych 马来西亚TNB绿氢 → www.ne21.com（12-04、要素 4/4、recall 0.800）

BU 分散：5 条落在 5 个不同 BU（常州锂源 / 法恩莱特 / 铂源催化 / 可兰素 / 润滑油）

写回规则：
  - open(..., newline='') 读，统一 CRLF，写回亦 CRLF ⇒ diff 行数不膨胀
  - image_url 置空，由 sync_news_images.py 按序号确定性回填（严禁手写）
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

BACKFILL = {
    4: {
        "bu": "可兰素事业部",
        "title": "印度招标推迟至12月10日开标，意向采购150万吨",
        "url": "https://k.sina.com.cn/article_7419414693_1ba3b48a502001r0e4.html",
        "url_source": "高库存压顶、印标延期、需求掉链！尿素现货大面积降价？_新浪看点",
    },
    5: {
        "bu": "润滑油事业部",
        "title": "埃克森美孚印度首座润滑油工厂投产，年产能最高15.9万千升",
        "url": "https://www.autocarpro.in/news/exxonmobil-commences-lubricant-production-at-maharashtra-plant-136423",
        "url_source": "ExxonMobil Commences Lubricant Production at Maharashtra Plant | Autocar Professional",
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
        print("[%d] %s" % (idx, item["title"]))
        print("    url -> %s" % item["url"])

    out = json.dumps(data, ensure_ascii=False, indent=2)
    out = out.replace("\r\n", "\n").replace("\n", "\r\n")
    with open(JSON_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("\n[OK] 已回填 %d 条，CRLF 行尾保持" % len(BACKFILL))


if __name__ == "__main__":
    main()
