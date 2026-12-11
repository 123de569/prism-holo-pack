"""删除源站缺卡面、只给「卡背」图的卡（卡背会被当成卡面显示，必须剔除）。

判定：与已知卡背图做归一化灰度相关，>0.86 视为卡背。
"""

import json
import math
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TEMP = os.path.expandvars(r"%TEMP%")
BUILD = os.path.join(TEMP, "jp-build")
CARDS = os.path.join(ROOT, "assets", "cards")
REF = os.path.join(CARDS, "m6a_ja", "119.webp")


def vec(path, size=24):
    im = Image.open(path).convert("L").resize((size, int(size * 1.4)), Image.LANCZOS)
    px = [v / 255.0 for v in im.getdata()]
    mean = sum(px) / len(px)
    return [v - mean for v in px]


def corr(a, b):
    num = sum(x * y for x, y in zip(a, b))
    da = math.sqrt(sum(x * x for x in a))
    db = math.sqrt(sum(y * y for y in b))
    return num / (da * db + 1e-9)


def main():
    ref = vec(REF)
    victims = []
    for sid in os.listdir(CARDS):
        folder = os.path.join(CARDS, sid)
        if not os.path.isdir(folder):
            continue
        for name in os.listdir(folder):
            if not name.endswith(".webp"):
                continue
            path = os.path.join(folder, name)
            try:
                if corr(ref, vec(path)) > 0.86:
                    victims.append((sid, name[:-5], path))
            except Exception:
                continue
    print("card-back images:", len(victims))
    for sid, num, _ in victims:
        print("  ", sid, num)

    catalog_path = os.path.join(BUILD, "catalog.json")
    catalog = json.load(open(catalog_path, encoding="utf-8"))
    removed = 0
    for sid, num, path in victims:
        if sid in catalog and num in catalog[sid]:
            del catalog[sid][num]
            removed += 1
        try:
            os.remove(path)
        except OSError:
            pass
    json.dump(catalog, open(catalog_path, "w", encoding="utf-8"), ensure_ascii=False)
    print("removed from catalog:", removed)


if __name__ == "__main__":
    main()
