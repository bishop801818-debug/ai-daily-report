# -*- coding: utf-8 -*-
"""[2026-12-10] 终检：跨日去重（近3天已发热点 + 早报全部标题）+ BU 分散"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'
JSONP = os.path.join(ROOT, 'hot_news_data.json')

cur = json.load(open(JSONP, encoding='utf-8'))['news']
hist = []

for c in subprocess.run(['git', 'log', '--format=%H', '-14', '--', 'hot_news_data.json'],
                       cwd=ROOT, capture_output=True, text=True).stdout.split():
    try:
        raw = subprocess.run(['git', 'show', '%s:hot_news_data.json' % c], cwd=ROOT,
                             capture_output=True, text=True).stdout
        d = json.loads(raw)
        if d.get('date', '') < '2026-12-10':
            hist += [(d.get('date', ''), n['title']) for n in d['news']]
    except Exception:
        pass

for f in glob.glob(os.path.join(ROOT, 'reports', '2026-12-0[789].json')):
    dd = json.load(open(f, encoding='utf-8'))
    day = os.path.basename(f)[8:18]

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


print('=== 终检：跨日去重（近3天已发热点 + 早报全部标题）===')
allok = True
for i, n in enumerate(cur, 1):
    best = max((sim(n['title'], t) for dt, t in hist), default=0)
    ok = best < 0.45
    allok &= ok
    print('  [%s] #%d max=%.3f  %s' % ('PASS' if ok else 'FAIL', i, best, n['title']))
print('=> %s' % ('全部通过' if allok else '仍有重复'))

print('\n=== BU 分散 + 明细 ===')
for i, n in enumerate(cur, 1):
    print('  #%d [%s] %s' % (i, n['bu'], n['title'][:46]))
    print('      %s' % n['url'][:96])
    print('      img=%s' % n['image_url'])
print('  唯一 BU 数 = %d' % len(set(n['bu'] for n in cur)))
