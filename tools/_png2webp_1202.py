# -*- coding: utf-8 -*-
"""
[2026-12-02] ImageGen PNG -> 确定性命名 WebP（hotnews_YYYYMMDD_i.webp）

按 ImageGen 产出顺序（mtime 升序 = news 序号顺序）重命名，
压缩沿用 tools/_optimize_hotnews_webp.py 的 LADDER（分辨率+质量梯度），
确保单张 < 100KB。先写独立 tmp → verify() 可解码 → 再覆盖正式名 → 删 PNG。
"""
import glob
import io
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "generated-images")
DAY = '20261202'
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


def main():
    pngs = sorted(glob.glob(os.path.join(IMG_DIR, 'Professional_commercial_photog_*.png')),
                  key=lambda p: os.path.getmtime(p))
    if len(pngs) != 5:
        print('❌ 期望 5 个 PNG，实际 %d 个：%s' % (len(pngs), pngs))
        sys.exit(1)

    for i, png in enumerate(pngs, 1):
        final = os.path.join(IMG_DIR, 'hotnews_%s_%d.webp' % (DAY, i))
        tmp = os.path.join(IMG_DIR, '_tmp_conv_%d.webp' % i)
        im = Image.open(png)
        if im.mode != 'RGB':
            im = im.convert('RGB')
        data, kb, params = compress(im)
        with open(tmp, 'wb') as f:
            f.write(data)
        # 可解码自检
        with Image.open(tmp) as chk:
            chk.verify()
        with Image.open(tmp) as chk:
            dims = chk.size
        shutil.copyfile(tmp, final)
        os.remove(tmp)
        os.remove(png)
        print('[%d] %s  %.1f KB  %dx%d  q=%d  <- %s'
              % (i, os.path.basename(final), kb, dims[0], dims[1], params[2],
                 os.path.basename(png)))

    print('\n完成，PNG 已全部删除，仅保留 WebP。')


if __name__ == '__main__':
    main()
