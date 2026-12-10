# -*- coding: utf-8 -*-
"""
[2026-12-10] 热点新闻换条回填（跨日去重触发）

跨日查重（比对近 3 天已发热点 + 早报标题）发现 2 条重复：
  #1 czly「国科能源兰州30GWh电池项目一期投产，588Ah储能电芯下线」
     vs 12-08 已发「国科能源兰州30GWh电池项目一期投产，西北锂电全环节闭环形成」相似度 0.463
     vs 12-07 已发「国科能源兰州新区30GWh电池项目一期下线…」同一事件
     ⇒ 换条 → czly「吉锐新能源打通磷酸铁锂废渣再生闭环，全组分回收破解经济性难题」
       （电池中国网 12-09，跨日相似度 0.098 PASS）
       真源：163.com 转载「跳出"只提锂"思维，吉锐新能源打通磷酸铁锂废渣再生闭环」
       要素：吉锐/磷酸铁锂/废渣/全组分/再生 全中
  #3 bych「马来西亚TNB绿氢示范项目落地，国富氢能提供制氢系统」
     12-08 早报 bych 已同标题发布过（相似度 1.000），且 URL 页面日期 12-04 偏旧
     ⇒ 换条 → bych「嘉膜科技AEM膜累计超100万小时实测，产品远销海外」
       （厦门火炬高新区网站 12-08，跨日相似度 0.050 PASS）
       真源：海峡导报（福建日报官方媒体）「科技创新 引领特区产业升级」12-08
       正文：孵化企业嘉膜科技的AEM膜已累计完成超100万小时电解水制氢实测，
             产品远销美国、加拿大、新加坡

保留（查重 + 三维复核均 PASS）：
  #2 felt 工信部电解液泄漏考核 → feng.ifeng.com（12-09，recall 0.957）
  #4 kls 印度招标推迟至12月10日 → k.sina.com.cn（12-10，recall 0.583，双要素齐备）
  #5 lubricant 埃克森美孚印度 → 微信公众号《汽车》12-08（recall 0.857，中文要素 5/5）

BU 分散：5 条落在 5 个不同 BU（常州锂源 / 法恩莱特 / 铂源催化 / 可兰素 / 润滑油）
写回规则：open(..., newline='') 读，统一 CRLF 写回；image_url 置空由 sync 确定性回填
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

BACKFILL = {
    1: {
        "bu": "常州锂源事业部",
        "title": "吉锐新能源打通磷酸铁锂废渣再生闭环，全组分回收破解经济性难题",
        "url": "https://www.163.com/dy/article/LDNHGSJT0553XZF1.html",
        "url_source": "跳出“只提锂”思维，吉锐新能源打通磷酸铁锂废渣再生闭环_网易订阅（电池中国网）",
    },
    3: {
        "bu": "铂源催化事业部",
        "title": "嘉膜科技AEM膜累计超100万小时实测，产品远销海外",
        "url": "https://hxdb.fjdaily.com/pc/con/202612/08/content_583416.html",
        "url_source": "科技创新 引领特区产业升级_海峡导报-福建日报",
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
    print("\n[OK] 换条回填 %d 条，CRLF 行尾保持" % len(BACKFILL))


if __name__ == "__main__":
    main()
