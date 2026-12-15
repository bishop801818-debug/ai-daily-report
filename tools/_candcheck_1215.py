# -*- coding: utf-8 -*-
"""[2026-12-15] 早报 topnews 全池跨日去重查重（日期切片已修为 [:10]）

输出：每个 BU 的 topnews 条目 vs 近3天已发热点 + 近3天早报全标题 的最大相似度
"""
import glob
import json
import os
import re
import subprocess

ROOT = r'D:/trae/AI Daily report'
JSONP = os.path.join(ROOT, 'hot_news_data.json')
CUR_DATE = "2026-12-15"

hist = []

# 近 N 天已发热点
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

# 近 3 天早报全部标题
for f in glob.glob(os.path.join(ROOT, 'reports', '2026-12-*.json')):
    base = os.path.basename(f)
    day = base[:10]              # 2026-12-11（不可用 [8:18]，会带上扩展名）
    if day >= CUR_DATE:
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


print('历史标题样本：%d 条（热点 %d + 早报）' % (len(hist), len(hist)))
print('=' * 78)

pool = []
for f in sorted(glob.glob(os.path.join(ROOT, 'reports', '2026-12-15-*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    bu = d.get('bu_id')
    for s in d.get('sections', []):
        if s.get('dim') != 'topnews':
            continue
        for it in s.get('items', []):
            t = it.get('title', '')
            best_dt, best_t = '', ''
            best = 0.0
            for dt, ht in hist:
                sc = sim(t, ht)
                if sc > best:
                    best, best_dt, best_t = sc, dt, ht
            ok = best < 0.45
            pool.append({'bu': bu, 'title': t, 'date': it.get('date'),
                         'source': it.get('source'), 'max': round(best, 3),
                         'hit_dt': best_dt, 'hit_title': best_t, 'pass': ok})
            print('[%s] max=%.3f  %s' % ('PASS' if ok else 'FAIL', best, t))
            if not ok:
                print('        ↳ 撞: %s %s' % (best_dt, best_t[:60]))

print('\n=== 按 BU 汇总 PASS 池 ===')
for bu in sorted(set(p['bu'] for p in pool)):
    ps = [p for p in pool if p['bu'] == bu and p['pass']]
    print('%s: %d 条' % (bu, len(ps)))
    for p in ps:
        print('   - %s (src=%s date=%s)' % (p['title'], p['source'], p['date']))

with open(os.path.join(ROOT, 'tools', '_candpool_1215.json'), 'w', encoding='utf-8') as fp:
    json.dump(pool, fp, ensure_ascii=False, indent=1)
print('\n>>> saved tools/_candpool_1215.json')
