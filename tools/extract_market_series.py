#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把电解液 / 回收 价格序列抽取为 市场行情监控(market-section / inline_02.js) 可用的
reports/*_history.json（格式与 lc_futures_history.json 等一致：update_time + history[{date,close}]）。

输出目录：ROOT/reports/（脚本不写 dist，由外层同步 dist-miaoda-test 副本，保证 R4 md5 一致）

用法：python tools/extract_market_series.py
依赖：electrolyte_data.js（ELECTROLYTE_DATA，SMM 电解液/添加剂/溶剂价格）
      recycling_history.js（RECYCLING_HISTORY，回收料价格，单位万元/吨）
"""
import json, os, re, sys, io, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'reports')
EL_FILE = os.path.join(ROOT, 'electrolyte_data.js')
RC_FILE = os.path.join(ROOT, 'recycling_history.js')

# (key, 表名, 显示名, 均价字段, 单位, 来源, dom)  dom: el=electrolyte源 rc=recycling源
MAPPING = [
    # --- 电解液（SMM，元/吨） ---
    ('electrolyte_lfp_power',      '电解液价格-磷酸铁锂动力型', '电解液·磷酸铁锂动力', '均价',    '元/吨',   'SMM',      'el'),
    ('electrolyte_lfp_storage',    '电解液价格-磷酸铁锂储能型', '电解液·磷酸铁锂储能', '均价',    '元/吨',   'SMM',      'el'),
    ('electrolyte_ternary_power',  '电解液价格-三元动力型',     '电解液·三元动力',     '均价',    '元/吨',   'SMM',      'el'),
    ('lifsi',                      'LiFSI价格-固态',            'LiFSI',               '均价',    '元/吨',   'SMM',      'el'),
    ('vc',                         '添加剂VC-价格',             '添加剂VC',            '均价',    '元/吨',   'SMM',      'el'),
    ('fec',                        '添加剂FEC-价格',            '添加剂FEC',           '均价',    '元/吨',   'SMM',      'el'),
    ('ec_solvent',                 '溶剂EC-价格',               '溶剂EC',              '均价',    '元/吨',   'SMM',      'el'),
    ('dmc_solvent',                '溶剂DMC-价格',              '溶剂DMC',             '均价',    '元/吨',   'SMM',      'el'),
    ('emc_solvent',                '溶剂EMC-价格',              '溶剂EMC',             '均价',    '元/吨',   'SMM',      'el'),
    # --- 回收（富宝/SMM，万元/吨） ---
    ('rc_lfp_black_powder',   '磷酸铁锂黑粉-磷酸铁锂极片粉',     '磷酸铁锂黑粉',   '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_ternary_black_powder','三元黑粉-三元523极片粉',         '三元黑粉',       '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_ternary_scrap',      '三元废料-三元铝壳523型',          '三元废料',       '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_lfp_scrap_battery',  '磷酸铁锂废料-废旧磷酸铁锂铝壳电池','废旧磷酸铁锂电', '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_lfp_pos_power',      '正极片-废旧磷酸铁锂动力正极片',   '磷酸铁锂动力正极片', '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_lfp_pos_storage',    '正极片-废旧磷酸铁锂储能正极片',   '磷酸铁锂储能正极片', '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_ternary_pack',       '三元电池包-三元铝壳5系电池包',     '三元电池包',     '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_cobalt_pack',        '钴酸锂电池包-钴酸锂铝壳电池包',    '钴酸锂电池包',   '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_ternary_softpack',   '三元电池包-三元软包电池包',        '三元软包电池包', '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_al_powder',          '铝箔-铝粉',                       '铝粉',           '今日均价', '万元/吨', '富宝/SMM', 'rc'),
    ('rc_cu_powder',          '铜箔-铜粉',                       '铜粉',           '今日均价', '万元/吨', '富宝/SMM', 'rc'),
]


def load_js_obj(file):
    """把 'const NAME = {...}' 形式的 JS 数据文件加载为 dict。recycling 尾部有 JS 风格 trailing comma，先清洗。"""
    txt = open(file, encoding='utf-8').read()
    txt = re.sub(r',\s*\}\s*;?\s*$', '}', txt, count=1, flags=re.S)
    m = re.search(r'=\s*(\{.*\})', txt, re.S)
    return json.loads(m.group(1))


def main():
    el = load_js_obj(EL_FILE)
    rc = load_js_obj(RC_FILE)
    pool = {'el': el, 'rc': rc}
    os.makedirs(OUT, exist_ok=True)
    digest = hashlib.md5()
    n = 0
    for key, tab, name, price_field, unit, source, dom in MAPPING:
        rows = pool[dom].get(tab) or []
        hist = []
        for r in rows:
            date = r.get('日期')
            v = r.get(price_field)
            if not date or v in (None, ''):
                continue
            try:
                close = float(v)
            except (TypeError, ValueError):
                continue
            hist.append({'date': date, 'close': close})
        hist.sort(key=lambda x: x['date'])
        if not hist:
            print('WARN:', key, tab, '无数据')
            continue
        out = {
            'symbol': name,
            'contract': tab,
            'update_time': hist[-1]['date'] + ' 08:00:00',
            'source': source,
            'unit': unit,
            'start_date': hist[0]['date'],
            'end_date': hist[-1]['date'],
            'data_points': len(hist),
            'history': hist,
        }
        p = os.path.join(OUT, key + '_history.json')
        s = json.dumps(out, ensure_ascii=False, indent=2) + '\n'
        open(p, 'w', encoding='utf-8', newline='\n').write(s)
        digest.update(s.encode('utf-8'))
        print('%-26s %-14s n=%-4d 最新 %s = %s %s' % (key, name, len(hist), hist[-1]['date'], hist[-1]['close'], unit))
        n += 1
    print('MD5:', digest.hexdigest())
    print('共生成 %d 个文件 -> %s' % (n, OUT))


if __name__ == '__main__':
    main()
