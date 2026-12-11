"""解析 TCGdex 日版卡表（data-asia）为扁平 JSON：套组元信息 + 每张卡的日文名/属性/画师/阶段/稀有度。"""

import json
import os
import re
import zipfile

TEMP = os.path.expandvars(r"%TEMP%")
OUT = os.path.join(TEMP, "jp-build", "tcgdex.json")
ZIP = os.path.join(TEMP, "cards-database.zip")


def main():
    z = zipfile.ZipFile(ZIP)
    names = z.namelist()
    root = names[0].split("/")[0]
    sets, cards = {}, {}
    for n in names:
        rest = n[len(root) + 1:]
        parts = rest.split("/")
        if not rest.startswith("data-asia/") or not n.endswith(".ts"):
            continue
        if len(parts) == 3:  # 套组元信息
            txt = z.read(n).decode("utf-8", "ignore")
            sid = parts[2][:-3]
            block = re.search(r"name:\s*\{([\s\S]*?)\}", txt)
            body = block.group(1) if block else ""
            ja = re.search(r"ja:\s*'([^']+)'", body) or re.search(r'ja:\s*"([^"]+)"', body)
            en = re.search(r"\bid:\s*'([^']+)'", body)
            off = re.search(r"official:\s*(\d+)", txt)
            rel = re.search(r"releaseDate:\s*\{[\s\S]*?ja:\s*'([\d-]+)'", txt) or re.search(
                r"releaseDate:\s*'([\d-]+)'", txt
            )
            sets[sid] = {
                "id": sid,
                "ja": ja.group(1) if ja else "",
                "en": en.group(1) if en else "",
                "official": int(off.group(1)) if off else 0,
                "release": rel.group(1) if rel else "",
            }
        elif len(parts) == 4:  # 单卡
            sid, fname = parts[2], parts[3]
            if not fname.endswith(".ts"):
                continue
            txt = z.read(n).decode("utf-8", "ignore")
            ja = re.search(r'name:\s*\{[\s\S]*?ja:\s*"([^"]+)"', txt) or re.search(r"name:\s*\{[\s\S]*?ja:\s*'([^']+)'", txt)
            rar = re.search(r'rarity:\s*"([^"]+)"', txt) or re.search(r"rarity:\s*'([^']+)'", txt)
            cat = re.search(r'category:\s*"([^"]+)"', txt) or re.search(r"category:\s*'([^']+)'", txt)
            types = re.search(r"types:\s*\[([^\]]*)\]", txt)
            ill = re.search(r'illustrator:\s*"([^"]+)"', txt) or re.search(r"illustrator:\s*'([^']+)'", txt)
            stage = re.search(r'stage:\s*"([^"]+)"', txt) or re.search(r"stage:\s*'([^']+)'", txt)
            tlist = [t.strip().strip('"\'') for t in types.group(1).split(",") if t.strip()] if types else []
            cards[f"{sid}/{fname[:-3]}"] = {
                "ja": ja.group(1) if ja else "",
                "rarity": rar.group(1) if rar else "",
                "cat": cat.group(1) if cat else "",
                "type": tlist[0] if tlist else "",
                "illus": ill.group(1) if ill else "",
                "stage": stage.group(1) if stage else "",
            }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"sets": sets, "cards": cards}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("tcgdex sets", len(sets), "cards", len(cards))


if __name__ == "__main__":
    main()
