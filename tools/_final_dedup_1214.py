# -*- coding: utf-8 -*-
"""[2026-12-11] 终检：跨日去重（近3天已发热点 + 早报全部标题）+ BU 分散 + 两两相似度"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'
JSONP = os.path.join(ROOT, 'hot_news_data.json')
CUR_DATE = "2026-12-14"

cur = json.load(open(JSONP, encoding='utf-8'))['news']
hist = []

for c in subprocess.run(['git', 'log', '--format=%H', '-14', '--', 'hot_news_data.json'],
                       cwd=ROOT, capture_output=True, text=True).stdout.split():
    try:
        raw = subprocess.run(['git', 'show', '%s:hot_news_data.json' % c], cwd=ROOT,
                             capture_output=True, text=True).stdout
        d = json.loads(raw)
        if d.get('date', '') < CUR_DATE:
            hist += [(d.get('date', ''), n['title']) for n in d['news']]
    except Exception:
        pass

for f in glob.glob(os.path.join(ROOT, 'reports', '2026-12-*.json')):
    base = os.path.basename(f)
    day = base[:10]              # 2026-12-11（不可用 [8:18]，会带上扩展名）
    if day >= CUR_DATE:          # 只比对前 1~3 天；今日早报天然包含这些标题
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


print('=== 终检：跨日去重（近3天已发热点 + 早报全部标题）===')
allok = True
for i, n in enumerate(cur, 1):
    best = max((sim(n['title'], t) for dt, t in hist), default=0)
    ok = best < 0.45
    allok &= ok
    print('  [%s] #%d max=%.3f  %s' % ('PASS' if ok else 'FAIL', i, best, n['title']))

print('\n=== 当日两两相似度（阈值 0.45）===')
for i in range(len(cur)):
    for j in range(i + 1, len(cur)):
        s = sim(cur[i]['title'], cur[j]['title'])
        ok = s < 0.45
        allok &= ok
        print('  [%s] #%d vs #%d = %.3f' % ('PASS' if ok else 'FAIL', i + 1, j + 1, s))

print('\n=== BU 分散 ===')
bus = [n.get('bu', '') for n in cur]
print('  BU 列表:', bus)
uniq = len(set(bus))
buok = uniq == len(bus)
allok &= buok
print('  [%s] 唯一 BU %d/%d' % ('PASS' if buok else 'FAIL', uniq, len(bus)))

print('\n=> %s' % ('全部通过' if allok else '存在问题'))
