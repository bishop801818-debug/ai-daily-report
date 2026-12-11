# -*- coding: utf-8 -*-
"""[2026-12-11] 诊断：跨日重复来源 + 近14次已发热点标题"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'
CUR = '2026-12-11'

hist = []
commits = subprocess.run(['git', 'log', '--format=%H', '-14', '--', 'hot_news_data.json'],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
for c in commits:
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


targets = [
    '高镍三元在固态/半固态电池领域获新增长点，8系及以上仍是高端动力首选',
    '湖南皕成科技年产1万吨电池级碳酸锂项目环评获批',
]
for t in targets:
    print('TARGET:', t[:52])
    for s, src, tt in sorted(((sim(t, x), src, x) for src, x in hist), reverse=True)[:5]:
        print('   %.3f [%s] %s' % (s, src, tt[:66]))
    print()

print('=== 近 14 次提交中的已发热点 ===')
for c in commits:
    try:
        raw = subprocess.run(['git', 'show', '%s:hot_news_data.json' % c], cwd=ROOT,
                             capture_output=True, text=True).stdout
        d = json.loads(raw)
        print('--', d.get('date'))
        for n in d['news']:
            print('    ', n['title'][:64])
    except Exception:
        pass
