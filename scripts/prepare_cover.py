#!/usr/bin/env python3
"""把任意比例的源图规范成博客封面：居中裁成 16:10 -> 缩到 1600x1000 -> JPEG 质量 84。

依赖：Python 3 + Pillow（pip install pillow）

用法：
    python3 prepare_cover.py <源图路径或下载后的文件> <输出路径.jpg>

示例：
    python3 prepare_cover.py /tmp/cover-src.img \
        /home/user/astro-blog/public/images/covers/daily-2026-12-19.jpg

说明：
- 源图可能是 PNG / JPEG / WebP，PIL 都能打开，脚本统一转 RGB 再存 JPEG。
- 不猜“安全区域”，只做居中裁切；如果生成图的重要物件不在正中，
  可以在提示词里要求“主体居中偏左/偏上，另一侧留白”，或者先手动裁剪源图再跑本脚本。
"""
import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("缺少 Pillow，请先执行：pip install pillow")


def main() -> None:
    ap = argparse.ArgumentParser(description="规范博客封面为 1600x1000 JPEG q84")
    ap.add_argument("src", help="源图路径")
    ap.add_argument("dst", help="输出 .jpg 路径")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--quality", type=int, default=84)
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        sys.exit(f"找不到源图：{args.src}")

    im = Image.open(args.src)
    src_fmt, src_size = im.format, im.size
    im = im.convert("RGB")

    sw, sh = im.size
    target_ratio = args.width / args.height
    if sw / sh > target_ratio:
        # 太宽：左右各裁一点
        new_w = round(sh * target_ratio)
        left = (sw - new_w) // 2
        box = (left, 0, left + new_w, sh)
    else:
        # 太高：上下各裁一点
        new_h = round(sw / target_ratio)
        top = (sh - new_h) // 2
        box = (0, top, sw, top + new_h)

    im = im.crop(box).resize((args.width, args.height), Image.LANCZOS)

    os.makedirs(os.path.dirname(os.path.abspath(args.dst)), exist_ok=True)
    im.save(args.dst, "JPEG", quality=args.quality, optimize=True)

    print(f"源图: {src_fmt} {src_size[0]}x{src_size[1]}  ->  裁切框 {box}")
    print(f"输出: {args.dst}  {args.width}x{args.height} JPEG q{args.quality}  "
          f"{os.path.getsize(args.dst):,} 字节")


if __name__ == "__main__":
    main()