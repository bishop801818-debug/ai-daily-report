# -*- coding: utf-8 -*-
"""
[2026-12-10] ImageGen 产出的 PNG → WebP(quality=80)，按新闻序号确定性命名

用法：python tools/_png2webp_1210.py
规则：
  - 读取 generated-images/ 下当天(20261210)生成的 PNG，按文件名时间顺序映射到 news 序号
  - 输出 generated-images/hotnews_20261210_{i}.webp
  - 删除中间 PNG
  - 体积控制：>100KB 时降 quality 重压（72→64→56），仍超则提示
"""
import os
import glob
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDIR = os.path.join(ROOT, 'generated-images')
DATE = '20261210'
TARGET_MAX = 100 * 1024

LADDER = [80, 78, 76, 74, 72, 68, 64, 60, 56, 52, 48, 44]


def main():
    pngs = glob.glob(os.path.join(GDIR, '*.png'))
    # 只取当天生成的（文件名含当日时间戳 2026-12-10T）
    todays = [p for p in pngs if ('2026-12-10T' in os.path.basename(p) or '2026-12-10' in os.path.basename(p))]
    todays.sort(key=lambda p: os.path.basename(p))
    print('待转换 PNG: %d' % len(todays))
    for i, p in enumerate(todays, 1):
        print('  %d <- %s' % (i, os.path.basename(p)))

    if len(todays) != 5:
        print('!! 期望 5 张，实际 %d —— 需人工核对序号映射' % len(todays))
        if not todays:
            return 2

    results = []
    for i, p in enumerate(todays, 1):
        dst = os.path.join(GDIR, 'hotnews_%s_%d.webp' % (DATE, i))
        img = Image.open(p)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        best = None
        for q in LADDER:
            img.save(dst, 'WebP', quality=q, method=6)
            size = os.path.getsize(dst)
            best = (q, size)
            if size <= TARGET_MAX:
                break
        os.remove(p)
        w, h = Image.open(dst).size
        results.append((i, dst, best[0], best[1], w, h))
        print('  -> hotnews_%s_%d.webp  q=%d  %.1fKB  %dx%d' % (DATE, i, best[0], best[1] / 1024.0, w, h))

    over = [r for r in results if r[3] > TARGET_MAX]
    if over:
        print('!! 仍有 %d 张 >100KB' % len(over))
        return 2
    print('\n[OK] 5/5 转换完成，全部 <100KB')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
