# -*- coding: utf-8 -*-
"""
[2026-12-14] PNG→WebP 转换（显式 序号=文件名 映射）

【12-10 教训】PNG 文件名 tag 匹配易错（本轮 5 张文件名均为同一前缀
Professional_commercial_indust_2026-12-14T0X-XX-XX.png，靠 basename[-12:] 匹配会张冠李戴）
⇒ 本脚本用**生成时间顺序 + 显式映射表**，序号即 news 数组 1-based 序号。

【12-10 教训】1024x768 原图直接 q=80 会超 100KB（像素量 1.3x）
⇒ 先降到 900x675，再按 quality 阶梯 80→78→76 试探，取首个 <100KB 的结果。

输出：generated-images/hotnews_20261214_{i}.webp（i = news 数组 1-based 序号）
"""
import os
import glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENDIR = os.path.join(ROOT, 'generated-images')
DATE = '20261214'

# 序号 → PNG 文件名（按 ImageGen 生成时间顺序，1-based 对应 news 数组）
MAP = {
    1: 'Professional_commercial_indust_2026-12-14T02-11-11.png',   # CEC 电解液添加剂化工厂（沧州环评）
    2: 'Professional_commercial_indust_2026-12-14T02-11-43.png',   # Ⅲ类基础油炼厂/出口码头（博汇股份）
    3: 'Professional_commercial_indust_2026-12-14T02-12-11.png',   # 盐湖碳酸锂生产（碳酸锂周度产量）
    4: 'Professional_commercial_indust_2026-12-14T02-12-37.png',   # 钠电大圆柱电芯产线（海四达钠星）
    5: 'Professional_commercial_indust_2026-12-14T02-13-04.png',   # 防冻液/冷却液检测实验室（西藏抽查）
}


def convert(png, webp, target_max=100 * 1024):
    img = Image.open(png)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    # 尺寸降采样：1024x768 → 900x675（像素量降至 ~77%，q=80 下不超 100KB）
    img = img.resize((900, 675), Image.LANCZOS)
    for q in (80, 78, 76, 74, 72):
        img.save(webp, 'WebP', quality=q, method=6)
        size = os.path.getsize(webp)
        if size < target_max:
            return size, q, img.size
    return os.path.getsize(webp), 72, img.size


def main():
    for idx, png_name in sorted(MAP.items()):
        png = os.path.join(GENDIR, png_name)
        if not os.path.exists(png):
            print('[#%d] ❌ 缺 PNG: %s' % (idx, png_name))
            continue
        webp = os.path.join(GENDIR, 'hotnews_%s_%d.webp' % (DATE, idx))
        size, q, dim = convert(png, webp)
        ok = 'OK' if size < 100 * 1024 else 'OVER'
        print('[#%d] %s  %d KB  q=%d  %s  <- %s'
              % (idx, webp.replace(ROOT + os.sep, ''), size // 1024, q, dim, png_name))
        if size < 100 * 1024:
            os.remove(png)          # 仅在达标时删除 PNG，避免中间态丢图
        else:
            print('       (未达标，保留 PNG)')
    # 清理本次遗留的多余 PNG（不在映射表内的当日 PNG）
    for f in glob.glob(os.path.join(GENDIR, '*2026-12-14T*.png')):
        if os.path.basename(f) not in MAP.values():
            print('  额外 PNG（未映射）: %s' % os.path.basename(f))


if __name__ == '__main__':
    main()
