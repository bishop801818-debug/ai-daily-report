# -*- coding: utf-8 -*-
"""[2026-12-11] 12-11 早报 topnews 全池跨日查重（对比 12-08~12-10 早报 + 已发热点）"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'
CUR = '2026-12-11'

hist = []
for c in subprocess.run(['git', 'log', '--format=%H', '-14', '--', 'hot_news_data.json'],
                         cwd=ROOT, capture_output=True, text=True).stdout.split():
    try:
        raw = subprocess.run(['git', 'show', '%s:hot_news_data.json' % c], cwd=ROOT,
                             capture_output=True, text=True).stdout
        d = json.loads(raw)
        if d.get('date', '') < CUR:
            for n in d['news']:
                hist.append(('HOT ' + d.get('date', ''), n['title']))
    except Exception:
        pass

for f in glob.glob(os.path.join(ROOT, 'reports', '2026-12-*.json')):
    day = os.path.basename(f)[:10]
    if day >= CUR:
        continue
    dd = json.load(open(f, encoding='utf-8'))

    def walk(o):
        if isinstance(o, dict):
            t = str(o.get('title', ''))
            if len(t) > 8:
                hist.append((day, t))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(dd)


def bg(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def sim(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / float(len(A | B)) if (A | B) else 0


pool = []
for f in sorted(glob.glob(os.path.join(ROOT, 'reports', '2026-12-11-*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    bu = d.get('bu_id')
    name = d.get('name')
    for s in d.get('sections', []):
        if s.get('dim') != 'topnews':
            continue
        for it in s.get('items', []):
            pool.append((bu, name, it.get('title', ''), it.get('date')))

print('=== 12-11 早报 topnews 全池跨日查重 ===')
ok_pool = []
for bu, name, t, dt in pool:
    scored = sorted(((sim(t, x), src, x) for src, x in hist), reverse=True)
    top = scored[0] if scored else (0, '', '')
    ok = top[0] < 0.45
    if ok:
        ok_pool.append((bu, name, t, dt))
    print('[%s] %-8s max=%.3f  d=%s  %s'
          % ('PASS' if ok else 'FAIL', bu, top[0], dt, t[:46]))
    if not ok:
        print('        -> [%s] %s' % (top[1], top[2][:64]))

print('\n=== 可用条目（%d 条）===' % len(ok_pool))
seen_bu = set()
for bu, name, t, dt in ok_pool:
    print('  %-8s %-10s %s' % (bu, dt, t[:60]))
print('\n可用 BU 覆盖: %s' % sorted(set(p[0] for p in ok_pool)))
