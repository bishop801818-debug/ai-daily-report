# -*- coding: utf-8 -*-
"""
[2026-12-10] ImageGen PNG → WebP，统一 900x675 @ quality=80（历史标准口径）

规则：
  - #1/#2 沿用首轮已转好的 WebP（q=68 97.3KB / q=76 94.1KB，均 <100KB）
  - #3/#4/#5 用重出的干净 PNG（绿氢 / 尿素堆场 / 润滑油）重新转换
  - 体积阶梯：先降 quality（80→78→76→74→72→68→64→60→56），仍超则降一档分辨率（900→860）
  - 输出 generated-images/hotnews_20261210_{i}.webp，删除中间 PNG
"""
import os
import shutil

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDIR = os.path.join(ROOT, 'generated-images')
DATE = '20261210'
MAX = 100 * 1024
BASE_W = 900

# 序号 -> (源 PNG 文件名后缀时间戳 或 None 表示沿用现有 webp)
PNG_FOR = {
    3: '2026-12-10T01-58-41',
    4: '2026-12-10T01-59-09',
    5: '2026-12-10T01-59-40',
}
LADDER = [80, 78, 76, 74, 72, 68, 64, 60, 56, 52]


def find_png(tag):
    hits = [f for f in os.listdir(GDIR) if f.endswith('.png') and tag in f]
    if not hits:
        raise SystemExit('PNG not found for %s' % tag)
    return os.path.join(GDIR, sorted(hits)[0])


def convert(idx, src_png):
    dst = os.path.join(GDIR, 'hotnews_%s_%d.webp' % (DATE, idx))
    im = Image.open(src_png).convert('RGB')
    best = None
    for w in (BASE_W, 860, 820):
        im2 = im.resize((w, int(w * 768 / 1024)), Image.LANCZOS) if w != 1024 else im
        for q in LADDER:
            im2.save(dst, 'WebP', quality=q, method=6)
            size = os.path.getsize(dst)
            best = (q, size, w)
            if size <= MAX:
                break
        if size <= MAX:
            break
    os.remove(src_png)
    W, H = Image.open(dst).size
    return best[0], best[1], W, H


def main():
    for idx in (3, 4, 5):
        src = find_png(PNG_FOR[idx])
        q, size, w, h = convert(idx, src)
        print('  #%d -> hotnews_%s_%d.webp  q=%d  %.1fKB  %dx%d'
              % (idx, DATE, idx, q, size / 1024.0, w, h))
    # 校验 1/2 沿用图
    for idx in (1, 2):
        p = os.path.join(GDIR, 'hotnews_%s_%d.webp' % (DATE, idx))
        s = os.path.getsize(p)
        W, H = Image.open(p).size
        print('  #%d (沿用) %.1fKB  %dx%d  %s' % (idx, s / 1024.0, W, H,
                                                  'OK' if s <= MAX else '!! >100KB'))
    # 清理残留 PNG
    left = [f for f in os.listdir(GDIR) if f.endswith('.png')
            and '2026-12-10' in f]
    for f in left:
        os.remove(os.path.join(GDIR, f))
        print('  [清理] %s' % f)
    print('\n[OK] 5/5 WebP 落盘完成')


if __name__ == '__main__':
    main()
