"""把卡包图处理成「直角方边 + 更清晰」：
1. 透明圆角用最近邻颜色扩散填满，得到直角矩形；
2. 统一裁切/缩放到 500×1000；
3. USM 锐化；SV3 源图只有 200×400，先放大再锐化。
"""

import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "packs")


def fill_transparency(im, iters=120):
    arr = np.array(im).astype(np.float32)
    alpha = arr[..., 3]
    mask = alpha > 8
    rgb = arr[..., :3].copy()
    rgb[~mask] = 0
    m = mask.copy()
    for _ in range(iters):
        if m.all():
            break
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            r = np.roll(rgb, (dy, dx), (0, 1))
            mm = np.roll(m, (dy, dx), (0, 1))
            take = (~m) & mm
            if not take.any():
                continue
            rgb[take] = r[take]
            m |= take
    out = np.dstack([rgb, np.full(alpha.shape, 255, np.float32)])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def main():
    for name in ("S11a", "SV1S", "SV2D", "SV3"):
        path = os.path.join(ROOT, f"{name}.webp")
        im = Image.open(path).convert("RGBA")
        src_size = im.size
        im = fill_transparency(im).convert("RGB")

        # 统一到 500×1000：先按比例铺满再居中裁切
        target = (500, 1000)
        scale = max(target[0] / im.width, target[1] / im.height)
        size = (round(im.width * scale), round(im.height * scale))
        im = im.resize(size, Image.LANCZOS)
        left = (im.width - target[0]) // 2
        top = (im.height - target[1]) // 2
        im = im.crop((left, top, left + target[0], top + target[1]))

        sharp = 110 if name == "SV3" else 65
        im = im.filter(ImageFilter.UnsharpMask(radius=1.3, percent=sharp, threshold=2))
        im.save(path, "WEBP", quality=92, method=6)
        print(name, src_size, "->", im.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
