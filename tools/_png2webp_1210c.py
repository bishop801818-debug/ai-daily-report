# -*- coding: utf-8 -*-
"""[2026-12-10] 按指定 PNG 序号转换为 WebP（900x675 优先，体积阶梯降至 <100KB）"""
import os
import sys

from PIL import Image

ROOT = r'D:/trae/AI Daily report'
GDIR = os.path.join(ROOT, 'generated-images')
LADDER = [80, 78, 76, 74, 72, 68, 64, 60, 56, 52]
MAX = 100 * 1024


def convert(src, idx):
    dst = os.path.join(GDIR, 'hotnews_20261210_%d.webp' % idx)
    im = Image.open(src).convert('RGB')
    size = None
    for w in (900, 860, 820):
        im2 = im.resize((w, int(w * 768 / 1024)), Image.LANCZOS)
        for q in LADDER:
            im2.save(dst, 'WebP', quality=q, method=6)
            size = os.path.getsize(dst)
            if size <= MAX:
                break
        if size <= MAX:
            break
    os.remove(src)
    W, H = Image.open(dst).size
    print('#%d -> %.1fKB %dx%d %s' % (idx, size / 1024.0, W, H,
                                      'OK' if size <= MAX else '!!>100KB'))
    return size


def main():
    # argv: idx=filename 配对
    pairs = []
    for a in sys.argv[1:]:
        i, fn = a.split('=', 1)
        pairs.append((int(i), os.path.join(GDIR, fn)))
    for idx, src in pairs:
        if not os.path.exists(src):
            print('!! missing %s' % src)
            return 2
        convert(src, idx)
    print('\n--- 5张终检 ---')
    ok = True
    for i in range(1, 6):
        p = os.path.join(GDIR, 'hotnews_20261210_%d.webp' % i)
        s = os.path.getsize(p)
        if s > MAX:
            ok = False
        print('  #%d %.1fKB %s' % (i, s / 1024.0, Image.open(p).size))
    return 0 if ok else 2


if __name__ == '__main__':
    raise SystemExit(main())
