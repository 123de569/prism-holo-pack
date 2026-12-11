"""下载 233 套日版卡包的包装图，统一处理成 500×1000 直角方边，并抽取主题色。

没有官方包装图的套组会合成一张（套组 logo + 主卡卡图 + 扩展包文案）。

输出：assets/packs/<set_id>.webp 与 %TEMP%/jp-build/packs.json
"""

import io
import json
import math
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEMP = os.path.expandvars(r"%TEMP%")
BUILD = os.path.join(TEMP, "jp-build")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PACKS = os.path.join(ROOT, "assets", "packs")
CARDS = os.path.join(ROOT, "assets", "cards")
UA = {"User-Agent": "Mozilla/5.0"}

JP_FONT = "C:/Windows/Fonts/meiryo.ttc"


def get_bytes(url, timeout=30):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return None


def get_text(url, timeout=30):
    data = get_bytes(url, timeout)
    return data.decode("utf-8", "ignore") if data else ""


def square_and_resize(im):
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    # 透明圆角用最近邻颜色补满，得到直角矩形
    import numpy as np
    arr = np.array(im).astype(np.float32)
    alpha = arr[..., 3]
    mask = alpha > 8
    if not mask.all():
        rgb = arr[..., :3].copy()
        rgb[~mask] = 0
        m = mask.copy()
        for _ in range(160):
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
        im = Image.fromarray(np.dstack([rgb, np.full(alpha.shape, 255, np.float32)]).clip(0, 255).astype("uint8"))
    im = im.convert("RGB")
    scale = max(500 / im.width, 1000 / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left = (im.width - 500) // 2
    top = (im.height - 1000) // 2
    return im.crop((left, top, left + 500, top + 1000))


def palette(im):
    small = im.resize((24, 48), Image.LANCZOS)
    px = list(small.getdata())
    px = [p for p in px if not (p[0] > 240 and p[1] > 240 and p[2] > 240)]
    if not px:
        px = [(90, 90, 110)]
    r = sum(p[0] for p in px) // len(px)
    g = sum(p[1] for p in px) // len(px)
    b = sum(p[2] for p in px) // len(px)
    def hexed(c):
        return "#%02x%02x%02x" % c
    base = (r, g, b)
    hi = tuple(min(255, int(v * 1.55 + 40)) for v in base)
    sh = tuple(max(0, int(v * 0.32)) for v in base)
    return [hexed(base), hexed(hi), hexed(sh)]


def synth_pack(s, catalog, tcg):
    """没有官方包装图时：用套组 logo + 主卡卡图合成一张。"""
    sid = s["id"]
    logo_url = f"https://api.rip.fun/storage/v1/object/public/tcg/sets/{sid}.logo.png"
    logo_cache = os.path.join(BUILD, "logos")
    os.makedirs(logo_cache, exist_ok=True)
    logo_path = os.path.join(logo_cache, f"{sid}.png")
    if not os.path.exists(logo_path):
        data = get_bytes(logo_url)
        if data:
            open(logo_path, "wb").write(data)
    nums = [n for n in catalog.get(sid, {}) if n.isdigit()]
    nums.sort(key=lambda x: int(x))
    art = None
    for num in reversed(nums):
        path = os.path.join(CARDS, sid, f"{num}.webp")
        if os.path.exists(path):
            art = Image.open(path).convert("RGB")
            break
    canvas = Image.new("RGB", (500, 1000), (18, 20, 30))
    if art:
        scale = max(500 / art.width, 1000 / art.height)
        a = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)
        left = (a.width - 500) // 2
        top = (a.height - 1000) // 2
        canvas.paste(a.crop((left, top, left + 500, top + 1000)), (0, 0))
        # 上下的暗色渐变，保证 logo / 文案可读
        veil = Image.new("L", (500, 1000), 0)
        vd = ImageDraw.Draw(veil)
        for y in range(1000):
            if y < 210:
                alpha = int(150 * (1 - y / 210))
            elif y > 780:
                alpha = int(170 * ((y - 780) / 220))
            else:
                alpha = 0
            vd.line([(0, y), (500, y)], fill=alpha)
        canvas.paste(Image.new("RGB", (500, 1000), (6, 8, 14)), (0, 0), veil)
    draw = ImageDraw.Draw(canvas)
    # 上下热压封口
    draw.rectangle([0, 0, 500, 28], fill=(212, 216, 220))
    draw.rectangle([0, 972, 500, 1000], fill=(212, 216, 220))
    for y in range(0, 28, 5):
        draw.line([(0, y), (500, y)], fill=(182, 186, 192), width=1)
    for y in range(972, 1000, 5):
        draw.line([(0, y), (500, y)], fill=(182, 186, 192), width=1)
    if os.path.exists(logo_path):
        try:
            lg = Image.open(logo_path).convert("RGBA")
            w = int(500 * 0.74)
            lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
            canvas.paste(lg, ((500 - w) // 2, 96), lg)
        except Exception:
            pass
    try:
        f = ImageFont.truetype(JP_FONT, 32)
        fs = ImageFont.truetype(JP_FONT, 22)
        draw.text((250, 44), "拡張パック", font=f, fill=(28, 28, 34), anchor="mm")
        draw.text((250, 894), "5枚入り", font=f, fill=(255, 255, 255), anchor="mm")
        draw.text((250, 946), s.get("id", "").replace("_ja", "").upper(), font=fs, fill=(225, 228, 234), anchor="mm")
    except Exception:
        pass
    return canvas.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))


def handle_set(args):
    s, catalog, tcg = args
    sid = s["id"]
    out_path = os.path.join(PACKS, f"{sid}.webp")
    if not FORCE_SYNTH and os.path.exists(out_path) and os.path.getsize(out_path) > 8000:
        im = Image.open(out_path).convert("RGB")
        return sid, palette(im), "cached"

    sealed = get_text(f"https://business.getcardos.com/browse/pokemon/expansions/{sid}?tab=sealed")
    links = re.findall(r'href="/browse/pokemon/sealed/([^"]+)"[\s\S]{0,400}?<span class="name[^"]*">([^<]+)<', sealed)
    pack_id = ""
    for link, name in links:
        low = (link + " " + name).lower()
        if "booster pack" in low or link.endswith("bp"):
            pack_id = link
            break
    if pack_id:
        page = get_text(f"https://business.getcardos.com/browse/pokemon/sealed/{pack_id}")
        m = re.search(r"https://api\.rip\.fun/[^\"\s]+products[^\"\s]+\.(?:webp|png|jpg)", page)
        if m:
            data = get_bytes(m.group(0))
            if data:
                im = square_and_resize(Image.open(io.BytesIO(data)))
                im = im.filter(ImageFilter.UnsharpMask(radius=1.3, percent=60, threshold=2))
                im.save(out_path, "WEBP", quality=92, method=6)
                return sid, palette(im), "product"
    im = synth_pack(s, catalog, tcg)
    im.save(out_path, "WEBP", quality=90, method=6)
    return sid, palette(im), "synth"


def main():
    os.makedirs(PACKS, exist_ok=True)
    global FORCE_SYNTH
    FORCE_SYNTH = "--synth" in sys.argv
    sets = json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))
    catalog = json.load(open(os.path.join(BUILD, "catalog.json"), encoding="utf-8"))
    tcg = json.load(open(os.path.join(BUILD, "tcgdex.json"), encoding="utf-8"))
    meta = {}
    meta_path = os.path.join(BUILD, "packs.json")
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path, encoding="utf-8"))
    if FORCE_SYNTH:
        sets = [s for s in sets if meta.get(s["id"], {}).get("source") == "synth"]
    print("packs:", len(sets), flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, (sid, colors, how) in enumerate(pool.map(handle_set, [(s, catalog, tcg) for s in sets]), 1):
            meta[sid] = {"colors": colors, "source": how if how != "cached" else meta.get(sid, {}).get("source", "cached")}
            if i % 10 == 0 or i == len(sets):
                print(f"  {i}/{len(sets)} {sid} {how}", flush=True)
                json.dump(meta, open(meta_path, "w", encoding="utf-8"))
    json.dump(meta, open(meta_path, "w", encoding="utf-8"))
    print("packs done", len(meta))


if __name__ == "__main__":
    main()
