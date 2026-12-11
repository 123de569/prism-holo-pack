"""诊断：列出已构建套组的 sealed 商品候选，找出真正的补充包产品。"""

import json
import os
import re
import sys
import time
import urllib.request

TEMP = os.path.expandvars(r"%TEMP%")
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, timeout=20):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(0.8 * (i + 1))
    return ""


def main():
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "jp-sets.js"), encoding="utf-8").read()
    ids = re.findall(r'\{"id":"([^"]+)"', t)
    out = {}
    for sid in ids:
        html = get(f"https://business.getcardos.com/browse/pokemon/expansions/{sid}?tab=sealed")
        links = re.findall(r'href="/browse/pokemon/sealed/([^"]+)"[\s\S]{0,500}?<span class="name[^"]*">([^<]+)<', html)
        out[sid] = [{"id": l, "name": n} for l, n in links]
        print(sid, len(links), " | ".join(f'{l}:{n[:38]}' for l, n in links[:4]), flush=True)
    json.dump(out, open(os.path.join(TEMP, "sealed-audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
