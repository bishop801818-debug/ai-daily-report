# -*- coding: utf-8 -*-
"""[2026-12-15] 深度取证：检查探针因截断而漏判的要素（不限字数，全文检索）"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location('p', 'tools/_probe_1203.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

CASES = [
    ('https://www.cnstock.com/commonDetail/842616',
     ['璞泰来', '105.8', '隔膜', 'PVDF', '3万吨', '乳源东阳光氟树脂']),
    ('https://news.qq.com/rain/a/20261214A0F44X00',
     ['格林美', '371', '370', '5000', '18项', '国家标准']),
    ('https://m.10jqka.com.cn/20261214/c682851193.shtml',
     ['怡达股份', '制动液', '新能源汽车', '批量配套']),
    ('https://news.qq.com/rain/a/20261214A0FRWZ00',
     ['工信部', '三新', '准入', '2027年1月1日', '门槛']),
    ('https://epaper.cs.com.cn/zgzqb/html/2026-12/15/nw.D110000zgzqb_20261215_5-B037.htm',
     ['雪人', '募投', '电堆', '氢气压缩', '氢气液化', '调整']),
]

for url, keys in CASES:
    try:
        t = m.fetch_text(url)
    except Exception as e:
        print('!! %s -> %s' % (url, e))
        continue
    print('=' * 74)
    print('URL: %s   len=%d' % (url, len(t)))
    for k in keys:
        c = t.count(k)
        print('   %-22s x%-4d %s' % (k, c, 'HIT' if c else '*** MISS ***'))
    # 抽取要素周边上下文，便于人工核对语义
    for k in keys:
        i = t.find(k)
        if i >= 0:
            print('   [ctx %s] ...%s...' % (k, t[max(0, i - 60):i + 90].replace('\n', ' ')))
    print()
