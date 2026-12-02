# -*- coding: utf-8 -*-
"""[2026-12-02] 最终 5 条候选 URL 全量复核（5 个不同 BU）。"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location('sc', 'tools/_score_cands_1202.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

FINAL = [
    (1, '湖南裕能斥资240亿元在贵州投建磷酸铁锂全产业链项目',
     'https://finance.sina.cn/2026-12-01/detail-inkarnqa3012716.d.html',
     [['湖南裕能'], ['240亿'], ['磷酸铁锂'], ['贵州'], ['99.9%']]),
    (2, '印度批准6个尿素厂扩建项目，总投资约58亿美元',
     'https://k.sina.com.cn/article_5953190046_162d6789e06703yj7d.html',
     [['印度'], ['尿素'], ['棕地'], ['5400亿'], ['58亿美元'], ['127万吨']]),
    (3, '邦普循环2025年回收量21万吨、市占率30.5%',
     'https://libattery.ofweek.com/2026-11/ART-36007-8420-30713639.html',
     [['邦普'], ['21万吨'], ['30.5%', '市场占有率'], ['389亿']]),
    (4, '安徽池州明年将开建年产50万吨电解液项目',
     'https://www.dongzhi.gov.cn/Content/show/793128.html',
     [['池州'], ['天赐'], ['50万吨'], ['电解液'], ['2027']]),
    (5, '12月中国锂电总排产约266GWh，环比下降17.6%',
     'https://news.qq.com/rain/a/20261127A04YTO00',
     [['266GWh'], ['17.6%'], ['排产'], ['12月']]),
]

if __name__ == '__main__':
    allok = True
    for idx, title, url, groups in FINAL:
        print('\n===== [%d] =====' % idx)
        if not m.check(title, url, groups):
            allok = False
    print('\n>>> 全部通过' if allok else '\n>>> 存在失败项')
    sys.exit(0 if allok else 1)
