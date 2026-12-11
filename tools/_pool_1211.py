# -*- coding: utf-8 -*-
"""[2026-12-11] 打印 9 BU 的 topnews 候选池（含 date/source）"""
import glob
import json
import os

ROOT = r'D:/trae/AI Daily report'
for f in sorted(glob.glob(os.path.join(ROOT, 'reports', '2026-12-11-*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    bu = d.get('bu_id')
    print('=' * 74)
    print('[%s] %s' % (bu, d.get('name')))
    for s in d.get('sections', []):
        if s.get('dim') != 'topnews':
            continue
        for it in s.get('items', []):
            print('  - %s' % it.get('title', ''))
            print('      date=%s src=%s' % (it.get('date'), it.get('source')))
