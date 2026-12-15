# -*- coding: utf-8 -*-
"""[2026-12-15] PNG -> WebP 转换（显式序号映射 news[i] -> hotnews_20261215_{i+1}.webp）

从 _genN 子目录读取 ImageGen 产出的 PNG（按 mtime 取最新），显式按序号落盘到
generated-images/hotnews_20261215_{n}.webp，并删除 PNG（只保留 WebP）。

体积策略：先试 (1024,768) q=80；若 >=100KB 则降到 (900,675) q=76；
仍超则 (800,600) q=72。目标单张 <100KB（与 12-14 轮一致）。
"""
import os
from PIL import Image

ROOT = r'D:/trae/AI Daily report'
IMGDIR = os.path.join(ROOT, 'generated-images')
DATE = '20261215'

LADDER = [
    ((1024, 768), 80),
    ((900, 675), 76),
    ((800, 600), 72),
]

for n in range(1, 6):
    src_dir = os.path.join(IMGDIR, '_gen%d' % n)
    if not os.path.isdir(src_dir):
        print('!! _gen%d 目录不存在，跳过' % n)
        continue
    pngs = [f for f in os.listdir(src_dir) if f.lower().endswith('.png')]
    if not pngs:
        print('!! _gen%d 无 PNG，跳过' % n)
        continue
    src = max((os.path.join(src_dir, f) for f in pngs), key=os.path.getmtime)

    dst = os.path.join(IMGDIR, 'hotnews_%s_%d.webp' % (DATE, n))
    img = Image.open(src)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    chosen = None
    for size, q in LADDER:
        im = img.resize(size, Image.LANCZOS) if img.size != size else img.copy()
        im.save(dst, 'WebP', quality=q, method=6)
        kb = os.path.getsize(dst) / 1024
        print('   %d: %dx%d q=%d -> %.1fKB' % (n, size[0], size[1], q, kb))
        if kb < 100:
            chosen = (size, q, kb)
            break
        chosen = (size, q, kb)

    os.remove(src)   # 只保留 WebP
    print('✅ #%d -> %s (%.1fKB)' % (n, os.path.basename(dst), chosen[2]))
