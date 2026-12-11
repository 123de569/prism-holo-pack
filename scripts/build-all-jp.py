"""全量日版卡包构建流水线（233 套正作補充包）

阶段：
  python scripts/build-all-jp.py catalog   # 抓取每套的完整卡表（编号/卡名/稀有度/卡图 URL）
  python scripts/build-all-jp.py images    # 下载并压缩 22k 张卡图 + 233 张卡包图
  python scripts/build-all-jp.py emit      # 生成 src/jp-sets.js 与 assets/packs

中间缓存写在 %TEMP%/jp-build/。
"""

import json
import math
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

TEMP = os.path.expandvars(r"%TEMP%")
CACHE = os.path.join(TEMP, "jp-build")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
UA = {"User-Agent": "Mozilla/5.0"}
last = []


def get(url, timeout=30):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return ""


def load_sets():
    return json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))


def fetch_set(s):
    pages = min(30, math.ceil(s["cards"] / 36) + 2)
    cards = {}
    for page in range(1, pages + 1):
        html = get(f"https://business.getcardos.com/browse/pokemon/expansions/{s['id']}?page={page}")
        if not html:
            break
        blocks = html.split('<a class="card')[1:]
        if not blocks:
            break
        for b in blocks:
            cid = re.search(r'href="/browse/pokemon/cards/([a-z0-9_]+-[a-z0-9]+)"', b)
            img = re.search(r'<img src="([^"]+)"', b)
            alt = re.search(r'alt="([^"]*)"', b)
            rar = re.search(r'class="rarity[^"]*">([^<]+)<', b)
            if not cid or not img:
                continue
            raw = cid.group(1).split("-")[-1]
            m = re.match(r"^(\d+)", raw)
            num = str(int(m.group(1))) if m else raw
            has_suffix = bool(re.match(r"^\d+[a-z]+$", raw))
            old = cards.get(num)
            if old is None or (old["suffix"] and not has_suffix):
                cards[num] = {
                    "num": num,
                    "name": alt.group(1) if alt else "",
                    "img": img.group(1),
                    "rarity": rar.group(1) if rar else "",
                    "suffix": has_suffix,
                }
    return s["id"], cards


def phase_catalog():
    os.makedirs(CACHE, exist_ok=True)
    sets = load_sets()
    out = {}
    out_path = os.path.join(CACHE, "catalog.json")
    if os.path.exists(out_path):
        out = json.load(open(out_path, encoding="utf-8"))
    todo = [s for s in sets if len(out.get(s["id"], {})) < max(1, s["cards"] * 0.4)]
    print(f"catalog: {len(sets)} sets, {len(todo)} to fetch", flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i, (sid, cards) in enumerate(pool.map(fetch_set, todo), 1):
            if len(cards) > len(out.get(sid, {})):
                out[sid] = cards
            if i % 10 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} {sid} {len(cards)}", flush=True)
                json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    # 二次补抓：仍明显缺卡的套组，串行慢速重试
    bad = [s for s in sets if len(out.get(s["id"], {})) < max(1, s["cards"] * 0.4)]
    print("retry slow:", len(bad), flush=True)
    for s in bad:
        for _ in range(2):
            sid, cards = fetch_set(s)
            if len(cards) > len(out.get(sid, {})):
                out[sid] = cards
            if len(cards) >= max(1, s["cards"] * 0.4):
                break
            time.sleep(2.0)
        print("  retry", s["id"], len(out.get(s["id"], {})), "/", s["cards"], flush=True)
        json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    total = sum(len(v) for v in out.values())
    print("catalog done: sets", len(out), "cards", total)


def fetch_image(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 3000:
        return True
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im = im.resize((420, 588), Image.LANCZOS)
            im.save(path, "WEBP", quality=82, method=4)
            return True
        except Exception as exc:
            last.append(f"{type(exc).__name__}:{str(exc)[:70]}")
            time.sleep(0.4 * (attempt + 1))
    return False


def phase_images():
    sets = {s["id"]: s for s in load_sets()}
    catalog = json.load(open(os.path.join(CACHE, "catalog.json"), encoding="utf-8"))
    jobs = []
    for sid, cards in catalog.items():
        if sid not in sets:
            continue
        outdir = os.path.join(ROOT, "assets", "cards", sid)
        os.makedirs(outdir, exist_ok=True)
        for num, c in cards.items():
            jobs.append((c["img"], os.path.join(outdir, f"{num}.webp")))
    print("images:", len(jobs), "to ensure", flush=True)
    ok = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i, res in enumerate(pool.map(fetch_image, jobs), 1):
            ok += bool(res)
            if i % 250 == 0:
                print(f"  {i}/{len(jobs)} ok={ok} fails={len(last)}", flush=True)
                if last:
                    print("   last error:", last[-1], flush=True)
                last.clear()
    print("images done:", ok, "/", len(jobs))


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "catalog"
    {"catalog": phase_catalog, "images": phase_images}[phase]()
