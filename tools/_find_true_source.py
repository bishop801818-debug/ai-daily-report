# -*- coding: utf-8 -*-
"""
[2026-11-27 临时工具] 热点新闻 URL 真源反查器

用途：脚本自动抽签给出的 EastMoney URL 存在「同关键词跨主体」语义错配
（11-24/11-26/11-27 连续复现）。本工具用「早报标题关键要素 + source 媒体名」
重新查询候选源，人工/程序核验正文要素后回填 URL。

与 generate_hot_news.py 的差异：
  - 支持多个查询变体（要素级切分），而非只用完整标题
  - 输出全部候选（title/date/url），便于逐条核验
  - 不做自动写入，避免误改

用法：python tools/_find_true_source.py <topic_key>
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

# 每个主题：查询变体 + 必须出现在正文的要素（用于最终核验）
TOPICS = {
    'lihy_capacity': {
        'queries': [
            '氢氧化锂 产能 94万吨 四川 江西',
            '2026年中国氢氧化锂产能 78.4%',
            '氢氧化锂 产能 区域集聚 四川47.2万吨',
        ],
        'must': ['94.0万吨', '47.2万吨', '26.5万吨', '78.4%'],
    },
    'dhx_autos': {
        'queries': [
            '汽车保有量 3.66亿辆 制动液',
            '3.66亿辆 汽车 制动液 需求',
            '公安部统计 汽车保有量 制动液 防冻液',
        ],
        'must': ['3.66亿辆', '制动液'],
    },
    'lpsd_core': {
        'queries': [
            'Core Lithium Finniss 锂辉石精矿 装船',
            'Core Lithium Finniss 复产 达尔文港',
            '芬尼斯 锂矿 复产 首批精矿 装船',
        ],
        'must': ['Finniss', '装船'],
    },
    'lhy_kunlun': {
        'queries': [
            '昆仑润滑 水泥行业',
            '昆仑润滑 水泥 润滑方案',
            '昆仑润滑 从一滴油到一个系统',
        ],
        'must': ['昆仑润滑', '水泥'],
    },
}


def em_search(keyword, page_size=10):
    """查询东方财富站内搜索 API，返回候选列表。"""
    param_obj = {
        'uid': '',
        'keyword': keyword,
        'type': ['cmsArticleWebOld'],
        'client': 'web',
        'clientVersion': 'curr',
        'param': {
            'cmsArticleWebOld': {
                'searchScope': 'default',
                'sort': 'default',
                'pageIndex': 1,
                'pageSize': page_size,
            }
        },
    }
    api = ('https://search-api-web.eastmoney.com/search/jsonp?cb=jQuery&param='
           + urllib.parse.quote(json.dumps(param_obj, ensure_ascii=False)))
    req = urllib.request.Request(api, headers={
        'User-Agent': UA,
        'Referer': 'https://so.eastmoney.com/',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    })
    raw = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read().decode('utf-8', errors='ignore')
            break
        except Exception as e:
            print(f'  [EM] 请求失败({attempt + 1}/3): {e.__class__.__name__}')
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    if raw is None:
        return []
    m = re.search(r'jQuery\((\{.*\})\)', raw, re.DOTALL)
    if not m:
        print('  [EM] 响应格式不符')
        return []
    try:
        data = json.loads(m.group(1))
    except Exception:
        return []
    result = data.get('result', {}) or {}
    items = (result.get('cmsArticleWebOld') or result.get('cmsArticle')
             or result.get('data') or [])
    out = []
    for it in items:
        url = it.get('url') or it.get('Url') or ''
        title = re.sub(r'<[^>]+>', '', it.get('title') or it.get('Title') or '')
        date = it.get('date') or it.get('Date') or it.get('showTime') or ''
        if url:
            out.append({'title': title, 'url': url, 'date': str(date)})
    return out


def fetch_text(url, timeout=25):
    """抓取页面正文（含编码自适应），返回解码后的文本。"""
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'text/html,application/xhtml+xml',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        ctype = resp.headers.get('Content-Type', '') or ''
    cands = []
    m = re.search(r'charset=([\w-]+)', ctype, re.I)
    if m:
        cands.append(m.group(1))
    cands += ['utf-8', 'gb18030']
    for enc in cands:
        try:
            return raw.decode(enc, 'ignore'), len(raw)
        except Exception:
            continue
    return raw.decode('utf-8', 'ignore'), len(raw)


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else None
    keys = [key] if key else list(TOPICS.keys())
    for k in keys:
        spec = TOPICS[k]
        print('=' * 78)
        print(f'TOPIC: {k}')
        seen = set()
        for q in spec['queries']:
            print(f'-- 查询: {q}')
            cands = em_search(q)
            if not cands:
                print('   (无结果)')
                continue
            for c in cands:
                u = c['url'].split('?')[0]
                if u in seen:
                    continue
                seen.add(u)
                try:
                    text, nbytes = fetch_text(c['url'])
                    hits = [w for w in spec['must'] if w in text]
                    tm = re.search(r'<title[^>]*>(.*?)</title>', text, re.S | re.I)
                    ptitle = re.sub(r'\s+', ' ', tm.group(1)).strip() if tm else '(no title)'
                    ok = '✅' if len(hits) == len(spec['must']) else ('🟡' if hits else '❌')
                    print(f'   {ok} {c["date"][:16]:<18} bytes={nbytes:<7} 要素{len(hits)}/{len(spec["must"])}')
                    print(f'      标题: {c["title"][:70]}')
                    print(f'      页面: {ptitle[:80]}')
                    print(f'      URL : {c["url"]}')
                    if hits:
                        print(f'      命中: {hits}')
                except Exception as e:
                    print(f'   ⚠️ 抓取失败 {c["url"][:70]} :: {e.__class__.__name__}: {e}')
            print()


if __name__ == '__main__':
    main()
