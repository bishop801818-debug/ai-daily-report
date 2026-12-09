# -*- coding: utf-8 -*-
"""
[2026-12-09] 热点新闻真源回填 + 换条（按 1-based 序号）

脚本首抽签 5 条中 2 条不合格 + 1 条 BU 重复：
  #2 felt 璞欣氟材 → cn.solarbe.com 正文缺「沧州」要素（该文只讲璞欣氟材，
     不含沧州和力化工项目）⇒ 换电池网同题周报 itdcw（要素 4/4、recall 0.903、12-08）
  #5 sdmd 六部门《废旧动力电池回收和综合利用管理暂行办法》 → cadcc.com.cn
     页面日期 2026-03-30（超 7 天窗口 8 个多月）⇒ 该政策为 3 月旧文，不可作今日热点
     ⇒ 换 bych topnews[1] 嘉庚实验室五兆瓦混联制氢入选国家能源局首台（套）
     （厦门火炬高新区政府官网转载《海峡导报》，12-08，要素 4/4、recall 0.903）
  #1 sdmd 赣锋锂电南昌基地二期 → ne-time.cn 页面日期 12-01（8 天前偏旧）
     ⇒ 换电池网同事件周报 itdcw（12-06，要素 5/5、recall 0.548）
  #3 lpsd 碳酸锂期货跌破8.5万 → m.ccmn.cn（12-08，要素 3/3、recall 0.955）保留
  #4 dkhx 机动车出厂合格证 → sina.cn（12-07，要素 3/3、recall 0.912）保留

BU 分散：换条后 5 条落在 5 个不同 BU
  山东美多 / 法恩莱特 / 龙蟠时代 / 迪克化学 / 铂源催化
跨日去重：与 12-04 / 12-07 / 12-08 已发标题最大相似度 < 0.45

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
        "bu": "山东美多事业部",
        "title": "赣锋锂电南昌基地二期设备安装调试推进，储能业务扩展至整套系统交付",
        "url": "https://www.itdcw.com/news/focus/120615962R026.html",
        "url_source": "【一周投资热点】紫金矿业固态电池材料项目有新进展！璞泰来布局电解质锂盐赛道_电池网",
    },
    {
        "bu": "法恩莱特事业部",
        "title": "璞欣氟材拟投近8亿建20万吨电解液项目，河北沧州新增4万吨添加剂项目",
        "url": "https://www.itdcw.com/news/dczk/120Q59C12026.html",
        "url_source": "【电解液周报】河北沧州新增4万吨电解液添加剂项目！璞欣氟材拟投近8亿建20万吨电解液项目_电池网",
    },
    {
        "bu": "龙蟠时代事业部",
        "title": "碳酸锂期货跌破8.5万，锂电材料链成本传导受阻",
        "url": "https://m.ccmn.cn/mnewsinfo/b574d89704d5465e8570d5aeb461f367.html",
        "url_source": "从碳酸锂到六氟磷酸锂全线下挫！碳酸锂2701跌破8.5万，锂电材料链谁在硬扛？_长江有色金属网",
    },
    {
        "bu": "迪克化学事业部",
        "title": "市场监管总局发布《机动车出厂合格证》强制性国家标准，2027年7月实施",
        "url": "https://www.sina.cn/news/detail/5373531883045940.html",
        "url_source": "以后买车更踏实，智能驾驶等级和电池信息都要写在合格证上_新浪新闻",
    },
    {
        "bu": "铂源催化事业部",
        "title": "嘉庚实验室五兆瓦混联制氢系统入选国家能源局首台（套）重大技术装备",
        "url": "https://xmtorch.xm.gov.cn/gxqdt_82627/mtjj/82690/202612/t20261208_3029548.html",
        "url_source": "《海峡导报》：从氢能出海 到“屏”步青云 厦门以科技创新 引领产业升级_厦门火炬高新区",
    },
]


def main():
    with open(JSON_PATH, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    data = json.loads(raw)
    news = data.get("news", [])
    if len(news) != len(BACKFILL):
        raise SystemExit("news 条数(%d) 与 BACKFILL 条数(%d) 不一致" % (len(news), len(BACKFILL)))

    for item, bf in zip(news, BACKFILL):
        item["bu"] = bf["bu"]
        item["title"] = bf["title"]
        item["url"] = bf["url"]
        item["url_source"] = bf["url_source"]
        item["date"] = data.get("date")
        item["image_url"] = ""  # 由 sync_news_images.py 按序号确定性回填

    out = json.dumps(data, ensure_ascii=False, indent=2)
    with open(JSON_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(out.replace("\n", "\r\n"))
    print("回填完成：%d 条" % len(news))
    for i, n in enumerate(news, 1):
        print("  [%d] %s | %s" % (i, n["bu"], n["title"][:34]))


if __name__ == "__main__":
    main()
