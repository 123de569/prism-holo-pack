"""生成 docs/jp-expansions.md：日版卡包全清单（数据来自 CardOS 目录 + TCGdex 卡表匹配）。"""

import json
import os
import html
from collections import OrderedDict

TEMP = os.path.expandvars(r"%TEMP%")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "jp-expansions.md")

ORDER = [
    ("Original", "Original（1996 初代）"),
    ("Gym", "Gym（ジム拡張）"),
    ("Neo", "Neo（金銀）"),
    ("VS", "VS（ポケモンカード★VS）"),
    ("Web", "Web（ポケモンカード★web）"),
    ("Vending", "Vending（拡張シート）"),
    ("E-Card", "E-Card（e カード）"),
    ("ADV", "ADV（アドバンス）"),
    ("PCG", "PCG（ポケモンカードゲーム）"),
    ("Diamond & Pearl", "Diamond & Pearl（ダイヤモンド&パール）"),
    ("Platinum", "Platinum（プラチナ）"),
    ("LEGEND", "LEGEND（ハートゴールド&ソウルシルバー）"),
    ("Black & White", "Black & White（ブラック&ホワイト）"),
    ("XY", "XY"),
    ("Sun & Moon", "Sun & Moon（サン&ムーン）"),
    ("Sword & Shield", "Sword & Shield（ソード&シールド）"),
    ("Scarlet & Violet", "Scarlet & Violet（スカーレット&バイオレット）"),
    ("Mega Evolution", "Mega Evolution（メガシンカ）"),
    ("Other", "Other（卡组 / 周边 / 特典，非补充包）"),
]


def year(date):
    return date.split("/")[0] if date else "?"


def norm(text):
    return "".join(ch for ch in html.unescape(text or "").lower() if ch.isalnum())


def main():
    exp = json.load(open(os.path.join(TEMP, "expansions3.json"), encoding="utf-8"))
    tcg = json.load(open(os.path.join(TEMP, "tcgdex-sets.json"), encoding="utf-8"))
    by_name = {}
    for key, value in tcg.items():
        by_name.setdefault(norm(value.get("en")), key)

    for e in exp:
        e["series"] = html.unescape(e["series"])
        e["name"] = html.unescape(e["name"])
        code = e["id"].replace("_ja", "").lower()
        hit = code if code in tcg else by_name.get(norm(e["name"]), "")
        e["tcg"] = hit
        e["tcgJa"] = tcg[hit]["ja"] if hit else ""
    tcg = json.load(open(os.path.join(TEMP, "tcgdex-sets.json"), encoding="utf-8")) if os.path.exists(
        os.path.join(TEMP, "tcgdex-sets.json")) else {}

    groups = OrderedDict((k, []) for k, _ in ORDER)
    for e in exp:
        groups.setdefault(e["series"], []).append(e)
    for k in groups:
        groups[k].sort(key=lambda x: x["date"])

    lines = [
        "# 日版宝可梦卡包全清单",
        "",
        "> 数据来源：CardOS 公开目录（卡图 / 发售日 / 卡数）+ TCGdex 日版卡表（日文卡名 / 属性）。",
        "> 「卡表」列 ✅ 表示能在 TCGdex 找到该弹的日文卡表（可显示日文卡名与属性），— 表示只能拿到 CardOS 的英文名。",
        "",
        "## 总览",
        "",
        "| 系列 | 套数 | 卡数 | 年份 |",
        "| --- | ---: | ---: | --- |",
    ]
    total_sets = total_cards = 0
    for key, label in ORDER:
        items = groups.get(key, [])
        if not items:
            continue
        cards = sum(i["cards"] for i in items)
        years = sorted(year(i["date"]) for i in items)
        total_sets += len(items)
        total_cards += cards
        lines.append(f"| {label} | {len(items)} | {cards:,} | {years[0]}–{years[-1]} |")
    lines.append(f"| **合计** | **{total_sets}** | **{total_cards:,}** |  |")
    lines += ["", "## 各系列明细", ""]

    for key, label in ORDER:
        items = groups.get(key, [])
        if not items:
            continue
        lines += [f"### {label}", "", "| 代码 | 日版名称 | 英文 / 通称 | 发售日 | 卡数 | 卡表 |", "| --- | --- | --- | --- | ---: | :---: |"]
        for e in items:
            ja = e.get("tcgJa") or "—"
            name = e["name"]
            mark = "✅" if e.get("tcg") else "—"
            lines.append(f"| `{e['id']}` | {ja} | {name} | {e['date']} | {e['cards']} | {mark} |")
        lines.append("")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    print("wrote", OUT, "sets", total_sets, "cards", total_cards)


if __name__ == "__main__":
    main()
