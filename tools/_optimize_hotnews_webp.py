"""热点新闻 WebP 自适应压缩：确保单张 < 100KB 软目标。

策略：按“分辨率阶梯 + 质量阶梯”逐级尝试，取第一个满足 <TARGET_KB 的组合。
分辨率下限 720x540（前端热点槽约 985x440 CSS px，720 宽足够 1x 铺满且留余量）。
用法： python tools/_optimize_hotnews_webp.py [YYYYMMDD]
"""
import glob
import io
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "generated-images")
TARGET_KB = 100.0

# (宽, 高, quality) 阶梯：先保画质，再逐步降分辨率
# 【2026-11-27 扩展】补入 11-26 实测验证的降采样梯度（900/74 → 740/66）：
#   11-26 结论「不是 100KB 不可达，而是固定 quality=80 不可达」，
#   降采样比单纯降质量更优（金属反光/织物流平度/矿卡细节经 ViewImage 核验无可见失真）。
LADDER = [
    (1024, 768, 80),
    (896, 672, 80),
    (896, 672, 78),
    (900, 675, 74),
    (864, 648, 76),
    (860, 645, 72),
    (820, 615, 70),
    (800, 600, 74),
    (780, 585, 68),
    (768, 576, 72),
    (740, 555, 66),
    (720, 540, 72),
]


def compress(im: Image.Image):
    """返回 (bytes, 参数字组, KB)；找不到达标项则返回最优兜底。"""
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
    day = sys.argv[1] if len(sys.argv) > 1 else None
    if day:
        paths = [os.path.join(IMG_DIR, "hotnews_%s_%d.webp" % (day, i)) for i in range(1, 6)]
    else:
        paths = sorted(glob.glob(os.path.join(IMG_DIR, "hotnews_*.webp")),
                       key=lambda p: os.path.getmtime(p))[-5:]
    if not paths:
        print("[FAIL] 未找到目标 WebP 文件")
        sys.exit(1)

    over = 0
    for p in paths:
        if not os.path.isfile(p):
            print("[FAIL] 缺失: %s" % os.path.basename(p))
            over += 1
            continue
        im = Image.open(p)
        if im.mode != "RGB":
            im = im.convert("RGB")
        data, kb, params = compress(im)
        with open(p, "wb") as f:
            f.write(data)
        flag = "OK" if kb < TARGET_KB else "WARN(>=%.0fKB)" % TARGET_KB
        if kb >= TARGET_KB:
            over += 1
        print("[OK] %-34s %6.1f KB  %dx%d q=%d  %s"
              % (os.path.basename(p), kb, params[0], params[1], params[2], flag))

    print("[DONE] 全部处理完成，%d 张仍 >= %.0fKB" % (over, TARGET_KB))
    sys.exit(0 if over == 0 else 2)


if __name__ == "__main__":
    main()
