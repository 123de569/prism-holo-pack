"""高速卡图下载器：每个线程复用一条 HTTPS keep-alive 连接，避免 TLS 握手风暴。

用法：python scripts/fetch-images-fast.py [线程数]
"""

import http.client
import io
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

from PIL import Image

TEMP = os.path.expandvars(r"%TEMP%")
BUILD = os.path.join(TEMP, "jp-build")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HOST = "api.rip.fun"
lock = threading.Lock()
done = 0
fail = 0


def worker(jobs, total):
    global done, fail
    conn = http.client.HTTPSConnection(HOST, timeout=30)
    for url, path in jobs:
        if os.path.exists(path) and os.path.getsize(path) > 3000:
            with lock:
                done += 1
            continue
        ok = False
        for attempt in range(3):
            try:
                u = urlparse(url)
                conn.request("GET", u.path + ("?" + u.query if u.query else ""), headers={"User-Agent": "Mozilla/5.0"})
                resp = conn.getresponse()
                data = resp.read()
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                im = Image.open(io.BytesIO(data)).convert("RGB")
                im = im.resize((420, 588), Image.LANCZOS)
                im.save(path, "WEBP", quality=82, method=4)
                ok = True
                break
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                conn = http.client.HTTPSConnection(HOST, timeout=30)
                time.sleep(0.5 * (attempt + 1))
        with lock:
            if ok:
                done += 1
            else:
                fail += 1
            n = done + fail
            if n % 250 == 0:
                print(f"  {n}/{total} ok={done} fail={fail}", flush=True)
    conn.close()


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    catalog = json.load(open(os.path.join(BUILD, "catalog.json"), encoding="utf-8"))
    sets = {s["id"] for s in json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))}
    jobs = []
    for sid, cards in catalog.items():
        if sid not in sets:
            continue
        outdir = os.path.join(ROOT, "assets", "cards", sid)
        os.makedirs(outdir, exist_ok=True)
        for num, c in cards.items():
            path = os.path.join(outdir, f"{num}.webp")
            if not (os.path.exists(path) and os.path.getsize(path) > 3000):
                jobs.append((c["img"], path))
    print("missing:", len(jobs), "threads:", threads, flush=True)
    if not jobs:
        return
    chunks = [jobs[i::threads] for i in range(threads)]
    with ThreadPoolExecutor(max_workers=threads) as pool:
        list(pool.map(lambda ch: worker(ch, len(jobs)), chunks))
    print("finished ok=", done, "fail=", fail, flush=True)


if __name__ == "__main__":
    main()
