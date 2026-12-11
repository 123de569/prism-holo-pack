"""一次性构建脚本：把日版卡表 + 官方卡图生成为 src/jp-sets.js

数据来源：
  - 卡名/属性/画师/阶段：TCGdex cards-database 的 data-asia 导出
  - 卡号/稀有度/卡图：CardOS 公开目录（api.rip.fun 存储的日版扫描图）

用法：
  python scripts/build-jp-sets.py <tcgdex data-asia 目录> <catalog.json 路径>
"""

import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SET_DIRS = {
    "S11a": ("S", "S11a", "swsh11a_ja"),
    "SV1S": ("SV", "SV1S", "sv1s_ja"),
    "SV3": ("SV", "SV3", "sv3_ja"),
    "SV2D": ("SV", "SV2D", "sv2d_ja"),
}

TYPE_JP = {
    "Grass": "草", "Fire": "炎", "Water": "水", "Lightning": "雷", "Psychic": "超",
    "Fighting": "闘", "Darkness": "悪", "Metal": "鋼", "Dragon": "竜", "Colorless": "無", "Fairy": "妖",
}

STAGE_JP = {
    "Basic": "たね", "Stage 1": "1進化", "Stage 2": "2進化",
    "VSTAR": "VSTAR", "VMAX": "VMAX", "V-UNION": "V-UNION", "LEGEND": "LEGEND",
}

# CardOS 英文稀有度 → 日版代码；tcgdex 的日版稀有度优先
CARDOS_RARITY = {
    "usually": "C", "Common": "C", "Non": "U", "Uncommon": "U",
    "Rare": "R", "Holo Rare": "R", "Double Rare": "RR", "Triple Rare": "RRR",
    "Art Rare": "AR", "Super Rare": "SR", "Special Art Rare": "SAR",
    "Ultra Rare": "UR", "Hyper Rare": "MHR", "Character Rare": "CHR",
    "Character Super Rare": "CSR", "Radiant Rare": "K", "Shiny rare": "S",
}
TCGDEX_RARITY = {
    "Common": "C", "Uncommon": "U", "Rare": "R", "Holo Rare": "R",
    "Double rare": "RR", "Triple Rare": "RRR", "Radiant Rare": "K",
    "Character Rare": "CHR", "Character Super Rare": "CSR",
    "Ultra Rare": "SR", "Mega Hyper Rare": "MHR",
    "Illustration rare": "AR", "Special illustration rare": "SAR",
}

TIER = {
    "C": "common", "U": "rare",
    "R": "holo", "RR": "holo", "RRR": "holo",
    "AR": "ultra", "SR": "ultra", "CHR": "ultra", "K": "ultra",
    "SAR": "secret", "UR": "secret", "CSR": "secret", "MHR": "secret",
}

MARK = {
    "C": "◆", "U": "◆◆", "R": "◆◆◆", "RR": "◆◆◆", "RRR": "◆◆◆",
    "AR": "★★★", "SR": "★★★", "CHR": "★★★", "K": "★★★",
    "SAR": "✦✦✦", "UR": "✦✦✦", "CSR": "✦✦✦", "MHR": "✦✦✦",
}
LABEL = {
    "C": "C · COMMON", "U": "U · UNCOMMON", "R": "R · RARE", "RR": "RR · DOUBLE RARE",
    "RRR": "RRR · TRIPLE RARE", "AR": "AR · ART RARE", "SR": "SR · SUPER RARE",
    "CHR": "CHR · CHARACTER RARE", "K": "K · RADIANT", "SAR": "SAR · SPECIAL ART",
    "UR": "UR · ULTRA RARE", "CSR": "CSR · CHARACTER SUPER", "MHR": "MHR · MEGA HYPER",
}


def parse_card(path):
    txt = open(path, encoding="utf-8").read()
    def grab(pattern, default=""):
        m = re.search(pattern, txt)
        return m.group(1) if m else default
    name = grab(r'name:\s*\{[\s\S]*?ja:\s*"([^"]+)"')
    rarity = grab(r'rarity:\s*"([^"]+)"')
    category = grab(r'category:\s*"([^"]+)"')
    types = grab(r'types:\s*\[([^\]]*)\]')
    illus = grab(r'illustrator:\s*"([^"]+)"')
    stage = grab(r'stage:\s*"([^"]+)"')
    types = [t.strip().strip('"') for t in types.split(",") if t.strip()]
    return {
        "name": name,
        "rarity": rarity,
        "category": category,
        "type": types[0] if types else "",
        "illus": illus,
        "stage": stage,
    }


def main():
    db_root, catalog_path = sys.argv[1], sys.argv[2]
    catalog = json.load(open(catalog_path, encoding="utf-8"))
    out_dir = os.path.join("assets", "cards")
    os.makedirs(out_dir, exist_ok=True)

    result = {}
    jobs = []

    for code, (series, folder, catalog_id) in SET_DIRS.items():
        card_dir = os.path.join(db_root, series, folder)
        cards = {}
        for fname in os.listdir(card_dir):
            if not fname.endswith(".ts"):
                continue
            no = fname[:-3]
            cards[no] = parse_card(os.path.join(card_dir, fname))

        cat = {c["num"].zfill(3): c for c in catalog[code]}
        rows = []
        for no in sorted(cards):
            info = cards[no]
            row = cat.get(no)
            rarity_en = row["rarityEN"] if row else ""
            rar = TCGDEX_RARITY.get(info["rarity"], CARDOS_RARITY.get(rarity_en, "C"))
            if info["category"] in ("Trainer", "Energy"):
                type_key, tag = "Trainer", ("サポート" if info["category"] == "Trainer" else "エネルギー")
            else:
                type_key = info["type"] or "Colorless"
                tag = TYPE_JP.get(type_key, "無")
            stage = STAGE_JP.get(info["stage"], "")
            if info["category"] == "Energy":
                stage = ""
            rows.append({
                "no": no,
                "name": info["name"],
                "tag": tag,
                "type": type_key,
                "rar": rar,
                "tier": TIER.get(rar, "common"),
                "mark": MARK.get(rar, "◆"),
                "label": LABEL.get(rar, "C · COMMON"),
                "illus": info["illus"],
                "stage": stage,
                "img": f"assets/cards/{code}/{no}.webp" if row else "",
                "src": row["img"] if row else "",
            })
            if row:
                out_path = os.path.join(out_dir, code, f"{no}.webp")
                os.makedirs(os.path.dirname(out_path), exist_ok=True)
                jobs.append((row["img"], out_path))
        result[code] = rows
        print(code, len(rows), "cards;", sum(1 for r in rows if r["src"]), "with images")

    def fetch(job):
        url, path = job
        if os.path.exists(path) and os.path.getsize(path) > 5000:
            return True
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im = im.resize((420, 588), Image.LANCZOS)
            im.save(path, "WEBP", quality=82, method=4)
            return True
        except Exception as e:  # noqa: BLE001
            print("IMG FAIL", path, e)
            return False

    print("downloading", len(jobs), "images ...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch, jobs))
    print("images ok", sum(results), "/", len(results))

    out = ["// 由 scripts/build-jp-sets.py 生成：日版卡表 + 卡图映射，请勿手改", "export const JP_SETS = {"]
    for code, rows in result.items():
        out.append(f"  {code}: [")
        for r in rows:
            fields = ", ".join(
                f'{k}: {json.dumps(r[k], ensure_ascii=False)}'
                for k in ("no", "name", "tag", "type", "rar", "tier", "mark", "label", "illus", "stage", "img")
            )
            out.append(f"    {{ {fields} }},")
        out.append("  ],")
    out.append("};")
    with open(os.path.join("src", "jp-sets.js"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("wrote src/jp-sets.js")


if __name__ == "__main__":
    main()
