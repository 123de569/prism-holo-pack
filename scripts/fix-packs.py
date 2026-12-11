"""重建卡包图：只认真正的 Booster Pack 商品图；没有官方图时按「卡图 + 套组 logo」合成。

用法：
  python scripts/fix-packs.py            # 只处理 src/jp-sets.js 里已构建的套组
  python scripts/fix-packs.py --all      # 处理全部 233 套
  python scripts/fix-packs.py --synth    # 只重建「没有官方包装图」的套组
"""

import colorsys
import io
import json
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
FONT_CANDIDATES = (
    "C:/Windows/Fonts/YuGothM.ttc",
    "C:/Windows/Fonts/msgothic.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
)
CATALOG = {}
SYNTH_ONLY = False
FORCE_SYNTH = False


def jp_font(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def get_bytes(url, timeout=25, retries=5):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            time.sleep(0.7 * (attempt + 1))
    return None


def get_text(url, timeout=25):
    data = get_bytes(url, timeout)
    return data.decode("utf-8", "ignore") if data else ""


def norm(text):
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def square(im):
    import numpy as np

    if im.mode != "RGBA":
        im = im.convert("RGBA")
    arr = np.array(im).astype(np.float32)
    alpha = arr[..., 3]
    mask = alpha > 8
    if not mask.all():
        rgb = arr[..., :3].copy()
        rgb[~mask] = 0
        m = mask.copy()
        for _ in range(180):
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
        im = Image.fromarray(
            np.dstack([rgb, np.full(alpha.shape, 255, np.float32)]).clip(0, 255).astype("uint8")
        )
    return im.convert("RGB")


def fit(im, size=(500, 1000)):
    scale = max(size[0] / im.width, size[1] / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left = (im.width - size[0]) // 2
    top = (im.height - size[1]) // 2
    return im.crop((left, top, left + size[0], top + size[1]))


def palette(im):
    small = im.resize((24, 48), Image.LANCZOS)
    px = [p for p in small.getdata() if not (p[0] > 238 and p[1] > 238 and p[2] > 238)]
    if not px:
        px = [(90, 90, 110)]
    r = sum(p[0] for p in px) // len(px)
    g = sum(p[1] for p in px) // len(px)
    b = sum(p[2] for p in px) // len(px)
    base = (r, g, b)
    hi = tuple(min(255, int(v * 1.55 + 42)) for v in base)
    sh = tuple(max(0, int(v * 0.30)) for v in base)
    return ["#%02x%02x%02x" % base, "#%02x%02x%02x" % hi, "#%02x%02x%02x" % sh]


def logo_color(path):
    try:
        im = Image.open(path).convert("RGBA")
        px = [p for p in im.resize((60, 20)).getdata() if p[3] > 200 and (p[0] + p[1] + p[2]) < 700]
        if px:
            r = sum(p[0] for p in px) // len(px)
            g = sum(p[1] for p in px) // len(px)
            b = sum(p[2] for p in px) // len(px)
            return (r, g, b)
    except Exception:
        pass
    return (60, 70, 110)


def pick_card_art(sid):
    """优先挑该弹的高稀有度卡，避开灰白卡面；裁出卡面插画区。"""
    folder = os.path.join(CARDS, sid)
    if not os.path.isdir(folder):
        return None
    rows = CATALOG.get(sid, {})
    ranked = [
        num
        for num, row in rows.items()
        if re.search(r"art|special|secret|ultra|super|rare|holo", (row.get("rarity") or "").lower())
    ]
    if not ranked:
        ranked = [f[:-5] for f in os.listdir(folder) if f.endswith(".webp") and f[:-5].isdigit()]
    ranked = [n for n in ranked if os.path.exists(os.path.join(folder, f"{n}.webp"))]
    ranked.sort(key=lambda n: int(n) if n.isdigit() else 0, reverse=True)
    best, best_score = None, -1
    for num in ranked[:8]:
        try:
            im = Image.open(os.path.join(folder, f"{num}.webp")).convert("RGB")
            w, h = im.size
            art = im.crop((int(w * 0.08), int(h * 0.20), int(w * 0.92), int(h * 0.56)))
            small = art.resize((16, 16), Image.LANCZOS)
            px = list(small.getdata())
            sat = sum((max(r, g, b) - min(r, g, b)) / 255 for r, g, b in px) / len(px)
            if sat > best_score:
                best, best_score = art, sat
        except Exception:
            continue
    return best


def synth_pack(s, logo_path):
    """没有官方包装图时：套组 logo + 该弹主卡插画 + 5枚入り。"""
    base = logo_color(logo_path) if os.path.exists(logo_path) else (60, 70, 110)
    r, g, b = [v / 255 for v in base]
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    if ss < 0.28:
        hh = (sum(ord(ch) for ch in s.get("id", "x")) % 360) / 360
        ss = 0.62
        vv = 0.86
    else:
        vv = max(0.55, min(0.92, vv))
        ss = max(0.55, ss)
    base = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hh, ss, vv))
    hi = tuple(min(255, int(c * 1.22 + 45)) for c in base)
    sh = tuple(max(14, int(c * 0.45)) for c in base)

    canvas = Image.new("RGB", (500, 1000))
    d = ImageDraw.Draw(canvas)
    for y in range(1000):
        t = y / 1000
        if t < 0.5:
            col = tuple(int(hi[i] + (base[i] - hi[i]) * (t / 0.5)) for i in range(3))
        else:
            col = tuple(int(base[i] + (sh[i] - base[i]) * ((t - 0.5) / 0.5)) for i in range(3))
        d.line([(0, y), (500, y)], fill=col)

    foil = Image.new("RGBA", (500, 1000), (0, 0, 0, 0))
    fd = ImageDraw.Draw(foil)
    for x in range(-600, 1100, 46):
        fd.polygon([(x, 0), (x + 16, 0), (x - 300, 1000), (x - 316, 1000)], fill=(255, 255, 255, 16))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), foil).convert("RGB")
    d = ImageDraw.Draw(canvas)

    art = pick_card_art(s.get("id", ""))
    if art:
        art = art.resize((500, 620), Image.LANCZOS)
        mask = Image.new("L", (500, 620), 0)
        md = ImageDraw.Draw(mask)
        for y in range(620):
            a = 255
            if y < 90:
                a = int(255 * (y / 90))
            elif y > 520:
                a = int(255 * (1 - (y - 520) / 100))
            md.line([(0, y), (500, y)], fill=a)
        canvas.paste(art, (0, 210), mask)
        d = ImageDraw.Draw(canvas)
        top = Image.new("RGBA", (500, 1000), (0, 0, 0, 0))
        td = ImageDraw.Draw(top)
        for y in range(210):
            td.line([(0, y), (500, y)], fill=(10, 12, 20, int(200 * (1 - y / 210))))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), top).convert("RGB")
        d = ImageDraw.Draw(canvas)

    d.rectangle([0, 0, 500, 26], fill=(214, 218, 222))
    d.rectangle([0, 974, 500, 1000], fill=(214, 218, 222))
    for y in range(0, 26, 5):
        d.line([(0, y), (500, y)], fill=(184, 188, 194), width=1)
    for y in range(974, 1000, 5):
        d.line([(0, y), (500, y)], fill=(184, 188, 194), width=1)

    if os.path.exists(logo_path):
        try:
            lg = Image.open(logo_path).convert("RGBA")
            w = int(500 * 0.74)
            lg = lg.resize((w, max(1, int(lg.height * w / lg.width))), Image.LANCZOS)
            canvas.paste(lg, ((500 - w) // 2, 86), lg)
        except Exception:
            pass

    try:
        fb = jp_font(30)
        fs = jp_font(22)
        d.rounded_rectangle([150, 806, 350, 858], radius=26, fill=(255, 255, 255))
        d.text((250, 832), "5枚入り", font=fb, fill=(40, 40, 48), anchor="mm")
        d.text((250, 900), s.get("name", "")[:18], font=fb, fill=(255, 255, 255), anchor="mm")
        d.text((250, 944), s.get("id", "").replace("_ja", "").upper(), font=fs, fill=(240, 240, 246), anchor="mm")
    except Exception:
        pass
    return canvas.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))


def pick_pack_product(sid, set_name):
    html = get_text(f"https://business.getcardos.com/browse/pokemon/expansions/{sid}?tab=sealed")
    links = re.findall(
        r'href="/browse/pokemon/sealed/([^"]+)"[\s\S]{0,500}?<span class="name[^"]*">([^<]+)<', html
    )
    if not links:
        return [], "no-sealed-page"
    packs = [(l, n) for l, n in links if "booster pack" in n.lower()]
    if not packs:
        return [], "no-booster-pack"
    regular = [(l, n) for l, n in packs if "deluxe" not in n.lower() and "case" not in n.lower()]
    pool = regular or packs
    target = norm(set_name)
    pool.sort(
        key=lambda c: (norm(c[1]).replace("boosterpack", "") == target, "deluxe" not in c[1].lower()),
        reverse=True,
    )
    return pool, "candidate"


def product_image_url(page):
    urls = re.findall(r"https://[^\"'\s]+\.(?:webp|png|jpg)", page)
    urls = [u for u in urls if "logo" not in u and "symbol" not in u]

    def rank(u):
        if ".nobg.large.webp" in u:
            return 0
        if "rip-product-images" in u and ".large.webp" in u:
            return 1
        if "api.rip.fun" in u and ".large.webp" in u:
            return 1
        if "/packs/" in u:
            return 2
        if "rip-product-images" in u:
            return 3
        return 9

    urls.sort(key=rank)
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def handle(args):
    s, logo_path = args
    sid = s["id"]
    out_path = os.path.join(PACKS, f"{sid}.webp")
    why = ""
    cands = []
    if not SYNTH_ONLY:
        cands, why = pick_pack_product(sid, s.get("en") or s.get("name", ""))
    for cand in cands[:3]:
        page = get_text(f"https://business.getcardos.com/browse/pokemon/sealed/{cand[0]}")
        for url in product_image_url(page)[:3]:
            data = get_bytes(url)
            if not data:
                why = "image-fetch-failed"
                continue
            raw = Image.open(io.BytesIO(data))
            w, h = raw.size
            if h < w * 1.35:
                why = f"bad-ratio {w}x{h} ({cand[1]})"
                continue
            im = fit(square(raw)).filter(ImageFilter.UnsharpMask(radius=1.3, percent=65, threshold=2))
            im.save(out_path, "WEBP", quality=92, method=6)
            return sid, palette(im), "product", cand[1]
    im = synth_pack(s, logo_path)
    im.save(out_path, "WEBP", quality=90, method=6)
    return sid, palette(im), "synth", why


def main():
    global SYNTH_ONLY, FORCE_SYNTH, CATALOG
    SYNTH_ONLY = "--synth" in sys.argv
    FORCE_SYNTH = SYNTH_ONLY
    CATALOG = json.load(open(os.path.join(BUILD, "catalog.json"), encoding="utf-8"))
    sets = json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))
    if "--all" not in sys.argv:
        ids = set(re.findall(r'\{"id":"([^"]+)"', open(os.path.join(ROOT, "src", "jp-sets.js"), encoding="utf-8").read()))
        sets = [s for s in sets if s["id"] in ids]
    logo_dir = os.path.join(BUILD, "logos")
    os.makedirs(logo_dir, exist_ok=True)
    meta_path = os.path.join(BUILD, "packs.json")
    meta = {}
    if os.path.exists(meta_path):
        try:
            meta = json.load(open(meta_path, encoding="utf-8"))
        except Exception:
            meta = {}
    if FORCE_SYNTH:
        sets = [s for s in sets if meta.get(s["id"], {}).get("source") == "synth"]
    print("rebuild packs:", len(sets), flush=True)

    def ensure_logo(s):
        lp = os.path.join(logo_dir, f"{s['id']}.png")
        if not os.path.exists(lp):
            data = get_bytes(
                f"https://api.rip.fun/storage/v1/object/public/tcg/sets/{s['id']}.logo.png",
                timeout=10,
                retries=2,
            )
            if data:
                open(lp, "wb").write(data)
        return s, lp

    with ThreadPoolExecutor(max_workers=6) as pool:
        jobs = list(pool.map(ensure_logo, sets))
    print("logos ready", sum(1 for _, p in jobs if os.path.exists(p)), "/", len(jobs), flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, (sid, colors, how, why) in enumerate(pool.map(handle, jobs), 1):
            meta[sid] = {"colors": colors, "source": how, "note": why}
            if i % 10 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} {sid} {how}", flush=True)
                json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False)
    print("done", sum(1 for s in sets if meta[s["id"]]["source"] == "product"), "product /", len(sets))


if __name__ == "__main__":
    main()
