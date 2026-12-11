# -*- coding: utf-8 -*-
"""[2026-12-11] 候选条目：跨日标题查重（对比前1~3天早报 + 已发热点）"""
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


CANDS = [
    ('固态锂电池和电池组安全技术规范国家标准启动会在京召开', '三金锂电事业部'),
    ('国家能源局谋划新能源一揽子政策，拓展绿色氢氨醇等非电应用', '可兰素事业部'),
    ('天奈科技终止20亿元锂电材料眉山项目并注销子公司', '常州锂源事业部'),
    ('佛山仙湖实验室PEM电解水制氢系统出口拉脱维亚', '铂源催化事业部'),
    ('五矿新能构建回收—前驱体—正极绿色循环体系，布局一南一北电池回收基地', '山东美多事业部'),
    ('磷酸铁锂第四代高压实产品大规模出货，第五代处于验证阶段', '常州锂源事业部'),
    ('电解液市场量价齐跌，6F价格下滑，添加剂VC价格走弱', '法恩莱特事业部'),
    ('昆仑、长城等头部炼厂2026年变压器油出厂价上调50-100元/吨', '润滑油事业部'),
    ('新型电池产业发展十五五规划明确2030年长寿命锂电池循环寿命达1.5万次', '法恩莱特事业部'),
]

for t, bu in CANDS:
    scored = sorted(((sim(t, x), src, x) for src, x in hist), reverse=True)[:2]
    top = scored[0]
    ok = top[0] < 0.45
    print('[%s] %-6s max=%.3f | %s' % ('PASS' if ok else 'FAIL', bu, top[0], t[:44]))
    if not ok:
        for s, src, tt in scored:
            print('        %.3f [%s] %s' % (s, src, tt[:64]))
