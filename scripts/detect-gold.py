"""检测「金卡」：整张卡面以金色为主（金框 + 金色浮雕），源站稀有度常把它标成 Common。

输出 docs/gold-cards.json：{ 套组 ID: [卡号, ...] }
"""

import json
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GOLD_THRESHOLD = 0.85


def goldness(path):
    im = Image.open(path).convert("RGB").resize((60, 84))
    px = list(im.getdata())
    n = len(px)
    gold = sum(1 for r, g, b in px if r > 150 and g > 105 and b < 95 and (r - b) > 65)
    return gold / n


def main():
    import re

    js = open(os.path.join(ROOT, "src", "jp-sets.js"), encoding="utf-8").read()
    out = {}
    checked = 0
    for m in re.finditer(r'"id":"([^"]+)".*?"cards":\[(.*?)\]\}', js, re.S):
        sid, body = m.group(1), m.group(2)
        folder = os.path.join(ROOT, "assets", "cards", sid)
        if not os.path.isdir(folder):
            continue
        rows = re.findall(
            r'\{"no":"([^"]+)","name":"[^"]*","tag":"[^"]*","type":"[^"]*","rar":"([^"]+)"', body
        )
        nums = [int(n) for n, _ in rows if n.isdigit()]
        top = max(nums) * 0.9 if nums else 0
        for no, rar in rows:
            if not no.isdigit() or int(no) < top:
                continue
            if rar not in ("C", "U", "R"):
                continue
            path = os.path.join(folder, f"{no}.webp")
            if not os.path.exists(path):
                continue
            checked += 1
            try:
                if goldness(path) >= GOLD_THRESHOLD:
                    out.setdefault(sid, []).append(no)
            except Exception:
                continue
    dest = os.path.join(ROOT, "docs", "gold-cards.json")
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("checked", checked, "gold sets", len(out), "gold cards", sum(len(v) for v in out.values()))


if __name__ == "__main__":
    main()
