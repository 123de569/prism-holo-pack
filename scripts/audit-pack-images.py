"""审计：重新解析每套选中的补充包商品图，记录原始尺寸，标出可疑的方图/盒图。"""

import io
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

spec = importlib.util.spec_from_file_location("fp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix-packs.py"))
fp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fp)

TEMP = os.path.expandvars(r"%TEMP%")
BUILD = os.path.join(TEMP, "jp-build")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def audit(sid, set_name):
    cands, why = fp.pick_pack_product(sid, set_name)
    if not cands:
        return sid, None, why, None, None
    for cand in cands[:3]:
        page = fp.get_text(f"https://business.getcardos.com/browse/pokemon/sealed/{cand[0]}")
        for url in fp.product_image_url(page)[:3]:
            data = fp.get_bytes(url, timeout=20, retries=2)
            if not data:
                continue
            try:
                im = Image.open(io.BytesIO(data))
            except Exception:
                continue
            return sid, cand[1], url, im.size, None
    return sid, None, why, None, None


def main():
    ids = re.findall(r'\{"id":"([^"]+)"', open(os.path.join(ROOT, "src", "jp-sets.js"), encoding="utf-8").read())
    sets = {s["id"]: s for s in json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))}
    results = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        for res in pool.map(lambda i: audit(i, sets[i].get("name", "")), ids):
            results.append(res)
    json.dump(results, open(os.path.join(TEMP, "pack-audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    flagged = []
    for sid, prod, url, size, _ in results:
        if not prod:
            continue
        w, h = size
        ratio = h / w
        if ratio < 1.65:
            flagged.append((sid, prod, f"{w}x{h}", round(ratio, 2), url))
    print("products:", sum(1 for r in results if r[1]), "flagged:", len(flagged))
    for f in flagged:
        print(" ", f[0], "|", f[1][:42], "|", f[2], "ratio", f[3])
        print("     ", f[4][:110])


if __name__ == "__main__":
    main()
