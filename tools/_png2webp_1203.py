# -*- coding: utf-8 -*-
"""
[2026-12-03] ImageGen PNG -> 确定性命名 WebP（hotnews_YYYYMMDD_i.webp），通用版

用法：
  python tools/_png2webp_1203.py                # 自动取当天日期 + 自动收集当天新生成的 PNG
  python tools/_png2webp_1203.py --date 20261203
  python tools/_png2webp_1203.py --pngs a.png b.png ...   # 显式指定（按给定顺序 = news 序号）

设计：
- 压缩沿用 tools/_optimize_hotnews_webp.py 的 LADDER（分辨率+质量梯度），确保单张 < 100KB。
- 先写独立 tmp -> verify() 可解码 -> 再覆盖正式名 -> 删 PNG（避免半成品污染目录）。
- PNG 收集只认【当天生成】（mtime >= 今日 00:00）的 PNG，避免误吃昨天残留。
"""
import argparse
import datetime
import glob
import io
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "generated-images")
TARGET_KB = 100.0

LADDER = [
    (1024, 768, 80), (896, 672, 80), (896, 672, 78), (900, 675, 74),
    (864, 648, 76), (860, 645, 72), (820, 615, 70), (800, 600, 74),
    (780, 585, 68), (768, 576, 72), (740, 555, 66), (720, 540, 72),
]


def compress(im):
    fallback = None
    for (w, h, q) in LADDER:
        resized = im if (im.width, im.height) == (w, h) else im.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        resized.save(buf, "WebP", quality=q, method=6)
        data = buf.getvalue()
        kb = len(data) / 1024
        if fallback is None or kb < fallback[1]:
            fallback = (data, kb, (w, h, q))
        if kb < TARGET_KB:
            return data, kb, (w, h, q)
    return fallback[0], fallback[1], fallback[2]


def collect_today_pngs():
    """收集 generated-images/ 顶层 + _genN 子目录下当天生成的 PNG（mtime 升序 = 生成顺序）。"""
    start = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    found = []
    for p in glob.glob(os.path.join(IMG_DIR, '*.png')) + \
            glob.glob(os.path.join(IMG_DIR, '_gen*', '*.png')):
        try:
            if os.path.getmtime(p) >= start:
                found.append(p)
        except OSError:
            pass
    return sorted(found, key=os.path.getmtime)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', default=None, help='YYYYMMDD，默认今天')
    ap.add_argument('--pngs', nargs='*', default=None, help='显式 PNG 列表（顺序=序号）')
    args = ap.parse_args()

    day = args.date or datetime.date.today().strftime('%Y%m%d')

    if args.pngs:
        pngs = [os.path.abspath(p) for p in args.pngs]
    else:
        pngs = collect_today_pngs()

    if not pngs:
        print('❌ 未找到今天生成的 PNG（generated-images/），请确认 ImageGen 已落盘')
        sys.exit(1)
    if len(pngs) != 5:
        print('⚠️ 期望 5 个 PNG，实际 %d 个：' % len(pngs))
        for p in pngs:
            print('   ', p)

    for i, png in enumerate(pngs, 1):
        final = os.path.join(IMG_DIR, 'hotnews_%s_%d.webp' % (day, i))
        tmp = os.path.join(IMG_DIR, '_tmp_conv_%d.webp' % i)
        im = Image.open(png)
        if im.mode != 'RGB':
            im = im.convert('RGB')
        data, kb, params = compress(im)
        with open(tmp, 'wb') as f:
            f.write(data)
        with Image.open(tmp) as chk:
            chk.verify()
        with Image.open(tmp) as chk:
            dims = chk.size
        shutil.copyfile(tmp, final)
        os.remove(tmp)
        try:
            os.remove(png)
        except OSError:
            pass
        print('[%d] %s  %.1f KB  %dx%d  q=%d  <- %s'
              % (i, os.path.basename(final), kb, dims[0], dims[1], params[2],
                 os.path.basename(png)))

    print('\n完成，PNG 已全部删除，仅保留 WebP。')


if __name__ == '__main__':
    main()
