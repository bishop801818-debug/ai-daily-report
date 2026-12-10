# -*- coding: utf-8 -*-
"""[2026-12-10 临时] 候选标题跨日查重（比对近3天已发热点 + 早报标题）"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'

CANDS = [
    '吉锐新能源打通磷酸铁锂废渣再生闭环，全组分回收破解经济性难题',
    '潍柴动力WP15氢内燃机通过国六验证，WEF300配套49吨重卡',
]


def bg(s):
    s = re.sub(r'\s+', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def sim(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / float(len(A | B)) if (A | B) else 0


hist = []
out = subprocess.run(['git', 'log', '--format=%H', '-14', '--', 'hot_news_data.json'],
                     cwd=ROOT, capture_output=True, text=True).stdout.split()
for c in out:
    try:
        raw = subprocess.run(['git', 'show', '%s:hot_news_data.json' % c], cwd=ROOT,
                             capture_output=True, text=True).stdout
        d = json.loads(raw)
        if d.get('date', '') < '2026-12-10':
            hist += [(d.get('date', ''), n['title']) for n in d['news']]
    except Exception:
        pass

for f in glob.glob(os.path.join(ROOT, 'reports', '2026-12-0[789].json')):
    try:
        dd = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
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

for c in CANDS:
    best = (0, None)
    for dt, t in hist:
        s = sim(c, t)
        if s > best[0]:
            best = (s, (dt, t))
    print('[%s] max=%.3f  %s' % ('FAIL' if best[0] >= 0.45 else 'PASS', best[0], c))
    print('        vs %s' % str(best[1]))
