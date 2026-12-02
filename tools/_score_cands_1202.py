# -*- coding: utf-8 -*-
"""[2026-12-02] 候选 URL 打分器（复刻校验器算法，但独立实现，不触发校验器模块级执行）。

用法: python tools/_score_cands_1202.py
"""
import gzip
import io
import re
import ssl
import time
import urllib.request as ureq

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


def fetch(url, timeout=25, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = ureq.Request(url, headers={'User-Agent': _UA,
                                             'Accept-Encoding': 'identity',
                                             'Accept-Language': 'zh-CN,zh;q=0.9'})
            resp = ureq.urlopen(req, timeout=timeout, context=_ctx)
            raw = resp.read()
            if resp.headers.get('Content-Encoding', '').lower() == 'gzip':
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
            if not raw or len(raw) < 512:
                raise ValueError('空响应(%d bytes)' % len(raw))
            for enc in ('utf-8', 'gbk', 'gb18030'):
                try:
                    return raw.decode(enc)
                except UnicodeDecodeError:
                    continue
            return raw.decode('utf-8', 'ignore')
        except Exception as e:
            last = e
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
    raise last


def page_title(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def body(html):
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', h)


def dice(a, b):
    a = re.sub(r'\s+', '', a)
    b = re.sub(r'\s+', '', b)
    if len(a) < 2 or len(b) < 2:
        return 0.0
    ga = {a[i:i + 2] for i in range(len(a) - 1)}
    gb = {b[i:i + 2] for i in range(len(b) - 1)}
    return 2 * len(ga & gb) / (len(ga) + len(gb))


def bigrams(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def recall(q, b):
    gq, gb = bigrams(q), bigrams(b)
    if not gq:
        return 0.0
    return len(gq & gb) / float(len(gq))


_stop = {'的', '了', '在', '与', '和', '及', '等', '将', '为', '对', '被', '从',
         '有', '是', '就', '也', '并', '而', '其', '之', '以', '于', '上', '下',
         '前', '后', '中', '已', '再', '可', '不', '该', '此', '第'}


def key_entities(title):
    toks = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', title)
    return [t for t in toks if len(t) >= 2 and t not in _stop]


def org_entities(title):
    orgs = []
    for m in re.finditer(r'[\u4e00-\u9fa5]{2,10}?(?:集团|股份有限公司|有限责任公司|有限公司|控股|石化|矿业|证券|银行)', title):
        orgs.append(m.group(0))
    for kw in ('商务部', '海关总署', '证监会', '工信部', '发改委', '国务院', '国家能源局',
               '中国石油', '中国能建', '中国石化', '宁德时代', '比亚迪', '赣锋锂业',
               '天赐材料', '心连心', '瑞泰新材', '北矿资环', '盛屯'):
        if kw in title:
            orgs.append(kw)
    for m in re.finditer(r'\b(\d{6})(?:\.(?:SH|SZ))?\b|\b(\d{4,5})\.HK\b', title):
        orgs.append(m.group(0).strip())
    seen, out = set(), []
    for o in orgs:
        if o not in seen:
            seen.add(o)
            out.append(o)
    return out


def check(title, url, groups, quiet=False):
    try:
        html = fetch(url)
    except Exception as e:
        print('\n  ❌ %s -> 抓取失败: %s' % (url, e))
        return False
    pt = page_title(html)
    bt = body(html)
    d = max(dice(title, pt), dice(title, bt[:1500]))
    rc = recall(title, bt)
    ents = key_entities(title)
    hit = sum(1 for e in ents if e in bt)
    ratio = hit / len(ents) if ents else 0.0
    orgs = org_entities(title)
    org_hit = [o for o in orgs if o in bt]
    ok = rc >= 0.40 or d >= 0.35 or ratio >= 0.6
    if orgs and not org_hit:
        ok = False
    allhit = True
    gmiss = []
    for gi, grp in enumerate(groups, 1):
        g = [w for w in grp if w in bt]
        if not g:
            allhit = False
            gmiss.append(gi)
    print('\n  URL: %s' % url)
    print('    标题: %s' % title[:56])
    print('    页面: %s' % pt[:60])
    print('    recall=%.3f dice=%.3f 实体%d/%d(%.0f%%) 主体%s 要素组缺%s => %s'
          % (rc, d, hit, len(ents), ratio * 100, org_hit or '无',
             gmiss or '无', 'PASS' if (ok and allhit) else '*** FAIL ***'))
    return ok and allhit


if __name__ == '__main__':
    print('=== #1 格林美30万吨（现 URL 实为 2022 年文章）===')
    check('格林美规划2026年回收产能扩容至30万吨',
          'https://news.smm.cn/news/101999292',
          [['格林美'], ['回收'], ['30万吨', '30万'], ['2026']])

    print('\n=== #1 备选 A：法恩莱特 池州50万吨电解液 ===')
    check('安徽池州明年将开建年产50万吨电解液项目',
          'https://m.10jqka.com.cn/20261201/c682419010.shtml',
          [['池州'], ['天赐'], ['50万吨'], ['电解液'], ['2027']])

    print('\n=== #1 备选 B：龙蟠时代 12月锂电总排产266GWh ===')
    check('12月中国锂电总排产约266GWh，环比下降17.6%',
          'https://news.qq.com/rain/a/20261127A04YTO00',
          [['266GWh'], ['17.6%'], ['排产'], ['12月']])
    check('12月中国锂电总排产约266GWh，环比下降17.6%',
          'https://stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/search/rptid/849308460249/index.phtml',
          [['266GWh'], ['17.6%'], ['排产'], ['12月']])

    print('\n=== #3 印度尿素（新浪/中化新网，58亿美元）===')
    check('印度批准6个尿素厂扩建项目，总投资约58亿美元',
          'https://k.sina.com.cn/article_5953190046_162d6789e06703yj7d.html',
          [['印度'], ['尿素'], ['棕地'], ['5400亿'], ['58亿美元'], ['127万吨']])

    print('\n=== #5 邦普市占率30.5% 四类主体 ===')
    for u in ['https://stock.10jqka.com.cn/20261130/c682345461.shtml',
              'https://www.chinairn.com/scfx/20261130/115330443.shtml',
              'https://big5.chinairn.com/scfx/20261130/115330443.shtml',
              'https://libattery.ofweek.com/2026-11/ART-36007-8420-30713639.html']:
        check('动力电池回收行业形成四类主体格局，邦普市占率30.5%', u,
              [['邦普'], ['30.5%', '市占率'], ['回收'], ['格林美', '比亚迪']])

    print('\n=== #4 湖南裕能240亿 ===')
    check('湖南裕能斥资240亿元在贵州投建磷酸铁锂全产业链项目',
          'https://finance.sina.cn/2026-12-01/detail-inkarnqa3012716.d.html',
          [['湖南裕能'], ['240亿'], ['磷酸铁锂'], ['贵州']])
