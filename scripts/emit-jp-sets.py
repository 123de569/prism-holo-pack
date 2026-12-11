"""把卡表 + 日文数据 + 包装图信息合并生成 src/jp-sets.js（233 套全量）。"""

import json
import os
import re

TEMP = os.path.expandvars(r"%TEMP%")
BUILD = os.path.join(TEMP, "jp-build")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "src", "jp-sets.js")

TYPE_JP = {
    "Grass": "草", "Fire": "炎", "Water": "水", "Lightning": "雷", "Psychic": "超",
    "Fighting": "闘", "Darkness": "悪", "Metal": "鋼", "Dragon": "竜", "Colorless": "無", "Fairy": "妖",
}
STAGE_JP = {
    "Basic": "たね", "Stage 1": "1進化", "Stage 2": "2進化", "VSTAR": "VSTAR",
    "VMAX": "VMAX", "V-UNION": "V-UNION", "LEGEND": "LEGEND", "BREAK": "BREAK",
}
TCG_RARITY = {
    "Common": "C", "Uncommon": "U", "Rare": "R", "Holo Rare": "R",
    "Double rare": "RR", "Triple Rare": "RRR", "Radiant Rare": "K",
    "Character Rare": "CHR", "Character Super Rare": "CSR",
    "Ultra Rare": "SR", "Mega Hyper Rare": "MHR",
    "Illustration rare": "AR", "Special illustration rare": "SAR",
    "Shiny rare": "S", "Shiny Ultra Rare": "SSR", "Secret Rare": "UR",
    "Black White Rare": "BWR", "Futuristic Rare": "FUR", "Hyper rare": "HR", "Hyper Rare": "HR",
    "ACE SPEC": "ACE", "Prism Rare": "PRISM", "Prism Star": "PRISM",
    "Rare Holo Star": "STAR", "Rare Holo ☆": "STAR", "Rare Holo ex": "EX",
    "Legend": "LGD", "Mega Attack Rare": "MAR", "Secret Super Rare": "SSR",
    "Super Ultra Rare": "SUR", "Ultra-premium character": "UPC",
    "Rainbow Rare": "RGB", "Promo": "PR", "Artrea": "AR",
}
# CardOS 的标签更细（日文/特殊印刷），命中这些就直接采用，不被 TCGdex 的通用稀有度覆盖
CARDOS_SPECIAL = {
    "blackwhiterare": "BWR", "blackandwhiterare": "BWR",
    "futuristicrare": "FUR", "フューチャリスティックレア": "FUR",
    "acespec": "ACE", "prismrare": "PRISM", "prismstar": "PRISM",
    "rareholostar": "STAR", "rareholo☆": "STAR", "rareholoex": "EX",
    "legend": "LGD", "megaattackrare": "MAR", "secretsuperrare": "SSR",
    "superultrarare": "MUR", "超ウルトラレア": "MUR", "megaultrarare": "MUR", "メガウルトラレア": "MUR", "secretrare": "UR",
    "ultrapremiumcharacter": "UPC", "rainbowrare": "RGB", "レインボーレア": "RGB",
}
CARDOS_RARITY = {
    "usually": "C", "non": "U", "common": "C", "uncommon": "U", "promo": "PR", "プロモ": "PR",
    "rare": "R", "rare holo": "R", "holo": "R", "ホロ": "R",
    "double rare": "RR", "ダブルレア": "RR", "triple rare": "RRR",
    "art rare": "AR", "artrea": "AR", "アートレア": "AR",
    "special art rare": "SAR", "スペシャルアートレア": "SAR",
    "super rare": "SR", "スーパーレア": "SR", "ultra rare": "UR", "hyper rare": "HR", "ハイパーレア": "HR",
    "character rare": "CHR", "secret rare": "UR", "rare secret": "UR",
    "shiny rare": "S", "pikachu rare": "PIKA", "ピカチュウレア": "PIKA",
}
TIER = {
    "C": "common", "U": "rare", "R": "holo", "RR": "holo", "RRR": "holo",
    "AR": "ultra", "SR": "ultra", "CHR": "ultra", "K": "ultra",
    "SAR": "secret", "UR": "secret", "CSR": "secret", "MHR": "secret", "S": "ultra", "SSR": "secret",
    "PR": "rare", "BWR": "secret", "FUR": "secret", "ACE": "ultra", "PRISM": "ultra",
    "STAR": "secret", "EX": "ultra", "LGD": "ultra", "MAR": "secret", "SUR": "secret",
    "UPC": "secret", "RGB": "secret", "PIKA": "ultra", "MUR": "secret", "HR": "secret",
}
MARK = {
    "C": "◆", "U": "◆◆", "R": "◆◆◆", "RR": "◆◆◆", "RRR": "◆◆◆",
    "AR": "★★★", "SR": "★★★", "CHR": "★★★", "K": "★★★", "S": "★★★",
    "SAR": "✦✦✦", "UR": "✦✦✦", "CSR": "✦✦✦", "MHR": "✦✦✦", "SSR": "✦✦✦",
    "PR": "◆◆", "BWR": "✦✦✦", "FUR": "✦✦✦", "ACE": "★★★", "PRISM": "★★★",
    "STAR": "✦✦✦", "EX": "★★★", "LGD": "★★★", "MAR": "✦✦✦", "SUR": "✦✦✦",
    "UPC": "✦✦✦", "RGB": "✦✦✦", "PIKA": "★★★", "MUR": "✦✦✦", "HR": "✦✦✦",
}
LABEL = {
    "C": "C · COMMON", "U": "U · UNCOMMON", "R": "R · RARE", "RR": "RR · DOUBLE RARE",
    "RRR": "RRR · TRIPLE RARE", "AR": "AR · ART RARE", "SR": "SR · SUPER RARE",
    "CHR": "CHR · CHARACTER RARE", "K": "K · RADIANT", "S": "S · SHINY",
    "SAR": "SAR · SPECIAL ART", "UR": "UR · ULTRA RARE", "CSR": "CSR · CHARACTER SUPER",
    "MHR": "MHR · MEGA HYPER", "SSR": "SSR · SHINY ULTRA",
    "PR": "PR · PROMO", "BWR": "BWR · BLACK WHITE", "FUR": "FUR · FUTURISTIC",
    "ACE": "ACE · ACE SPEC", "PRISM": "PRISM · PRISM RARE", "STAR": "STAR · HOLO STAR",
    "EX": "EX · RARE HOLO EX", "LGD": "LGD · LEGEND", "MAR": "MAR · MEGA ATTACK",
    "SUR": "SUR · SUPER ULTRA", "UPC": "UPC · ULTRA PREMIUM", "RGB": "RGB · RAINBOW",
    "PIKA": "PIKA · PIKACHU RARE", "MUR": "MUR · MEGA ULTRA", "HR": "HR · HYPER RARE",
}

SYNTH = [
    ("special art", "SAR"), ("special illustration", "SAR"), ("character super", "CSR"),
    ("character", "CHR"), ("art rare", "AR"), ("illustration", "AR"),
    ("shiny ultra", "SSR"), ("shiny", "S"), ("super", "SR"), ("ultra", "UR"),
    ("hyper", "MHR"), ("secret", "UR"), ("triple", "RRR"), ("double", "RR"),
    ("radiant", "K"), ("holo", "R"), ("rare", "R"), ("usually", "C"),
    ("common", "C"), ("non", "U"), ("uncommon", "U"),
]

# 这些稀有度也参与「命中位」抽取（权重很低）
SPECIAL_HIT = ("BWR", "FUR", "ACE", "PRISM", "STAR", "EX", "LGD", "MAR", "SUR", "MUR", "HR", "UPC", "RGB", "PIKA", "SSR")


def cardos_rarity(label):
    low = (label or "").strip().lower()
    if not low:
        return ""
    if "☆" in (label or "") or "star" in low:
        return "STAR"
    if low in CARDOS_RARITY:
        return CARDOS_RARITY[low]
    special = CARDOS_SPECIAL.get(norm(low))
    if special:
        return special
    for key, code in SYNTH:
        if key in low:
            return code
    return ""


def tcg_rarity(label):
    low = (label or "").strip().lower()
    if not low:
        return ""
    for key, code in TCG_RARITY.items():
        if key.lower() == low:
            return code
    return ""


def resolve_rarity(cardos_label, tcg_label):
    """CardOS 的『特殊印刷』标签优先，其余以 TCGdex 的日版稀有度为准。"""
    low = (cardos_label or "").strip().lower()
    special = CARDOS_SPECIAL.get(norm(low))
    if special:
        return special
    return tcg_rarity(tcg_label) or cardos_rarity(cardos_label) or ""


# 源站缺录、需要手工补的卡（图已放在 assets/cards/<套组>/<编号>.webp）
EXTRA_CARDS = {
    "m6a_ja": [
        {"no": "166", "name": "ミュウ", "tag": "超", "type": "Psychic", "rar": "RGB", "illus": "YOSHIKAWA", "stage": "たね"},
        {"no": "167", "name": "ミュウ", "tag": "超", "type": "Psychic", "rar": "RGB", "illus": "YOSHIKAWA", "stage": "たね"},
        {"no": "168", "name": "ミュウ", "tag": "超", "type": "Psychic", "rar": "RGB", "illus": "YOSHIKAWA", "stage": "たね"},
    ],
}

# 不作为「卡包系列」展示的非补充包商品（礼盒 / 高级卡组 / 预组）
EXCLUDE_SETS = {
    # 起始卡组 / 起始套牌不计入「卡包系列」
    "saf_ja", "sag_ja", "sal_ja", "sar_ja", "saw_ja",
    "mbd_ja", "mbg_ja",
    # 2026-12 按用户要求移除：礼盒 / 高级训练家盒 / 预组 / 起始卡组100 CoroCiao
    "ma_ja", "mp1_ja", "swsh5i_ja", "swsh5r_ja", "smm_ja",
    "sm1p_ja", "sm2p_ja",
}


def era_odds(series):
    return {
        "Scarlet & Violet": {"R": 55, "RR": 24, "AR": 9, "SR": 8, "SAR": 2.5, "UR": 1.5},
        "Mega Evolution": {"R": 54, "RR": 24, "AR": 9.5, "SR": 8, "SAR": 3, "UR": 1.5},
        "Sword & Shield": {"R": 55, "RR": 22, "SR": 12, "CHR": 4, "CSR": 1, "UR": 2, "MHR": 4},
        "Sun & Moon": {"R": 56, "RR": 22, "SR": 12, "CHR": 2, "UR": 4, "MHR": 4},
        "XY": {"R": 58, "RR": 22, "SR": 12, "UR": 4, "MHR": 4},
        "Black & White": {"R": 58, "RR": 24, "SR": 12, "UR": 6},
    }.get(series, {"R": 62, "RR": 24, "SR": 10, "UR": 4})


def norm(text):
    return "".join(ch for ch in (text or "").lower() if ch.isalnum())


def main():
    only_complete = "--complete" in os.sys.argv
    sets = json.load(open(os.path.join(TEMP, "sets233.json"), encoding="utf-8"))
    catalog = json.load(open(os.path.join(BUILD, "catalog.json"), encoding="utf-8"))
    tcg = json.load(open(os.path.join(BUILD, "tcgdex.json"), encoding="utf-8"))
    packs = json.load(open(os.path.join(BUILD, "packs.json"), encoding="utf-8"))

    tcg_sets = tcg["sets"]
    tcg_cards = tcg["cards"]
    zh_names = json.load(open(os.path.join(ROOT, "scripts", "set-names-zh.json"), encoding="utf-8"))
    gold_path = os.path.join(ROOT, "docs", "gold-cards.json")
    gold = json.load(open(gold_path, encoding="utf-8")) if os.path.exists(gold_path) else {}
    by_code = {k.lower(): k for k in tcg_sets}
    by_name = {}
    by_date = {}
    for k, v in tcg_sets.items():
        by_name.setdefault(norm(v.get("en")), k)
        if v.get("release"):
            by_date.setdefault(v["release"], []).append(k)

    out = []
    stats = {"sets": 0, "cards": 0, "with_ja": 0}
    for s in sets:
        if s["id"] in EXCLUDE_SETS:
            continue
        sid = s["id"]
        code = sid.replace("_ja", "")
        hit = by_code.get(code.lower()) or by_name.get(norm(s["name"])) or ""
        if not hit:
            cands = by_date.get(s["date"].replace("/", "-"), [])
            if cands:
                best = min(cands, key=lambda c: abs(tcg_sets[c]["official"] - s["cards"]))
                if abs(tcg_sets[best]["official"] - s["cards"]) <= max(6, s["cards"] * 0.05):
                    hit = best
        cards_in = catalog.get(sid, {})
        if not cards_in:
            continue
        if only_complete:
            folder = os.path.join(ROOT, "assets", "cards", sid)
            if any(not os.path.exists(os.path.join(folder, f"{num}.webp")) for num in cards_in):
                continue
        official = tcg_sets.get(hit, {}).get("official") if hit else 0
        if not official:
            official = len(cards_in)
        rows = []
        codes = set()
        for num in sorted(cards_in, key=lambda x: (int(x) if x.isdigit() else 9999, x)):
            c = cards_in[num]
            key = f"{hit}/{num.zfill(3)}"
            info = tcg_cards.get(key, {}) if hit else {}
            if not info and hit:
                info = tcg_cards.get(f"{hit}/{num}", {})
            rar = resolve_rarity(c.get("rarity", ""), info.get("rarity", "")) or "R"
            # 源站把金卡标成 Common 的（预组/特殊商品），按卡图检测结果提升为 MUR / UR
            if rar in ("C", "U", "R") and num in gold.get(sid, []):
                rar = "MUR" if s.get("series") == "Mega Evolution" else "UR"
            name = info.get("ja") or c["name"] or num
            cat = info.get("cat", "")
            if cat in ("Trainer", "Energy"):
                tag = "サポート" if cat == "Trainer" else "エネルギー"
                type_key = "Trainer"
            else:
                type_key = info.get("type") or "Colorless"
                tag = TYPE_JP.get(type_key, "無")
            rows.append({
                "no": num,
                "name": name,
                "tag": tag,
                "type": type_key,
                "rar": rar,
                "illus": info.get("illus", ""),
                "stage": STAGE_JP.get(info.get("stage", ""), ""),
                "img": f"assets/cards/{sid}/{num}.webp",
            })
            codes.add(rar)
            stats["with_ja"] += 1 if info.get("ja") else 0
        for extra in EXTRA_CARDS.get(sid, []):
            if any(r["no"] == extra["no"] for r in rows):
                continue
            rows.append({
                "no": extra["no"],
                "name": extra["name"],
                "tag": extra.get("tag", "無"),
                "type": extra.get("type", "Colorless"),
                "rar": extra["rar"],
                "illus": extra.get("illus", ""),
                "stage": extra.get("stage", ""),
                "img": f"assets/cards/{sid}/{extra['no']}.webp",
            })
            codes.add(extra["rar"])
        if not rows or len(rows) < 5:
            # 数据不足 5 张的套组（半卡组/礼盒残留）不展示，避免整包都是同一张
            continue
        odds = era_odds(s["series"])
        present = {k: v for k, v in odds.items() if k in codes}
        if not present:
            filled = [k for k in ("R", "RR", "RRR", "SR", "UR", "SAR", "AR", "CHR", "MHR") if k in codes]
            present = {k: 100.0 / len(filled) for k in filled} if filled else {"R": 100}
        # 特殊印刷（BWR/FUR/ACE/PRISM/STAR/EX/LEGEND…）也进命中位，给小概率
        for special in SPECIAL_HIT:
            if special in codes and special not in present:
                present[special] = 0.6
        # 该弹没有的档位，其权重全部并入「最低档」，避免剩余高罕被等比放大
        if present:
            tier_rank = {"common": 1, "rare": 2, "holo": 3, "ultra": 4, "secret": 5}
            base_total = sum(odds.values())
            kept = sum(v for k, v in present.items() if k in odds)
            missing = max(0.0, base_total - kept)
            if missing > 0:
                fill = min(present, key=lambda k: tier_rank.get(TIER.get(k, "common"), 1))
                present[fill] += missing
        # 早期卡池只有 C/U/R：命中位按「大多数包没有闪卡」的实感分配
        if codes <= {"C", "U", "R"}:
            present = {"R": 35, "U": 65}
        total = sum(present.values())
        present = {k: round(v * 100 / total, 1) for k, v in present.items()}
        colors = packs.get(sid, {}).get("colors", ["#243044", "#5b6b86", "#0b0f18"])
        out.append({
            "id": sid,
            "code": (tcg_sets.get(hit, {}).get("id") or code.upper()) if hit else code.upper(),
            "name": tcg_sets.get(hit, {}).get("ja") or s["name"],
            "nameCn": zh_names.get(sid) or s["name"],
            "en": s["name"],
            "series": s["series"],
            "date": s["date"].replace("/", "-"),
            "official": official,
            "total": len(rows),
            "pack": f"assets/packs/{sid}.webp",
            "colors": colors,
            "odds": present,
            "cards": rows,
        })
        stats["sets"] += 1
        stats["cards"] += len(rows)

    out.sort(key=lambda x: (x["date"], x["id"]))
    lines = ["// 由 scripts/emit-jp-sets.py 生成：233 套日版卡表 + 卡图映射，请勿手改",
             "export const JP_SETS = ["]
    for st in out:
        head = {k: st[k] for k in ("id", "code", "name", "nameCn", "en", "series", "date", "official", "total", "pack", "colors", "odds")}
        head_s = json.dumps(head, ensure_ascii=False, separators=(",", ":"))
        lines.append("  " + head_s[:-1] + ',"cards":[')
        for r in st["cards"]:
            lines.append("    " + json.dumps(r, ensure_ascii=False, separators=(",", ":")) + ",")
        lines.append("  ]},")
    lines.append("];")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    size = os.path.getsize(OUT) / 1024 / 1024
    print(f"wrote {OUT}: sets={stats['sets']} cards={stats['cards']} with_ja={stats['with_ja']} size={size:.1f}MB")


if __name__ == "__main__":
    main()
