# -*- coding: utf-8 -*-
"""
[2026-12-01 工具] 热点 URL 回填（按 1-based 序号）

用法：python tools/_backfill_1201.py
规则：只改 url / url_source /（必要时）title；保留 image_url 字段原值（后续由
      sync_news_images.py 统一回填）。写回使用 newline='' + 统一 CRLF，
      避免 git diff 膨胀（hot_news_data.json 为 CRLF 文件）。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "hot_news_data.json")

# idx(1-based) -> (title|None, url, url_source)
PATCH = {
    # #1 原 URL 为「车展速递丨魏牌V8X、V9X推EV版」，正文短且缺「量产下线」要素
    #    → 换中财网原文，逐字含「龙鳞甲混合固液超充电池已量产下线，首发搭载魏牌EV车型」
    1: (None,
        "https://www.cfi.net.cn/p20261130000504.html",
        "cfi.net.cn"),
    # #2 原 URL 为「万润新能以高压实产品筑牢成长底座」，主体与「德方纳米」不符
    #    → 换国家铁路局官网原文（四部门锂电池铁路运输意见），与早报 P0 同源
    2: ("四部门联合发文推动锂电池铁路运输常态化，储能大件物流成本有望大幅下降",
        "https://www.nra.gov.cn/jglz/ysjg/fgys/202611/t20261130_352432.shtml",
        "nra.gov.cn"),
    # #3 原 URL 为「投资日历（12月1日）」聚合页 → 换中国金融信息网专文
    3: (None,
        "https://m.cnfin.com/gs-lb//zixun/20261201/4502573_1.html",
        "cnfin.com"),
}


def main():
    with io.open(JSON_PATH, 'r', encoding='utf-8', newline='') as f:
        raw = f.read()
    data = json.loads(raw)

    for idx, (title, url, src) in PATCH.items():
        n = data['news'][idx - 1]
        print('[%d] %s' % (idx, n['title']))
        if title:
            print('    标题: %s -> %s' % (n['title'], title))
            n['title'] = title
        print('    URL : %s -> %s' % (n.get('url'), url))
        n['url'] = url
        n['url_source'] = src

    out = json.dumps(data, ensure_ascii=False, indent=2)
    # 统一 CRLF + 保留文件尾换行风格（与原文件一致）
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(out.replace('\r\n', '\n').replace('\n', '\r\n'))
    print('\n[OK] 已写回 %s' % JSON_PATH)


if __name__ == '__main__':
    main()
