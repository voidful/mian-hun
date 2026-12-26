#!/usr/bin/env python3
"""依地區、湯頭和預算查詢本機拉麵資料。價格與等候時間為歷史估計。"""
import argparse
import json
from pathlib import Path
import re
import unicodedata

DATABASE = Path(__file__).resolve().parents[1] / "data/ramen-database.json"


def normalize(text):
    return unicodedata.normalize("NFKC", text).lower().replace("臺", "台").strip()


def wait_minutes(value):
    if value == "免排隊":
        return 0
    match = re.fullmatch(r"(\d+)分", value)
    return int(match[1]) if match else None


def area_names(value):
    name = normalize(value)
    if len(name) >= 3 and name[-1] in "縣市區鄉鎮":
        return {name, name[:-1]}
    return {name}


def station_names(value):
    return {name if name.endswith("站") else name + "站"
            for part in value.split("/") if (name := normalize(part)) not in ("", "—")}


def find(shops, *, city="", district="", broth="", query="", max_price=None,
         max_wait=None, include_history=False):
    city, district, broth = map(normalize, (city, district, broth))
    terms = set(normalize(query).split())
    if terms:
        # Interpret only complete tokens as places. A mention in the history
        # of a branch or the name of a nearby station is not its address.
        source = shops = list(shops)
        for field, names in (("city", area_names), ("district", area_names), ("mrt", station_names)):
            known = {name for shop in source for name in names(shop.get(field, ""))}
            requested = terms & known
            if requested:
                shops = [shop for shop in shops if requested <= names(shop.get(field, ""))]
                terms -= requested
    for shop in shops:
        if not include_history and shop["status"] != "candidate":
            continue
        if city and city not in normalize(shop["city"]):
            continue
        if district and district not in normalize(shop["district"]):
            continue
        if broth and not any(broth in normalize(b) for b in shop["broth_types"]):
            continue
        if max_price is not None and shop["price_max"] > max_price:
            continue
        minutes = wait_minutes(shop["wait_time"])
        if max_wait is not None and (minutes is None or minutes > max_wait):
            continue
        values = [shop.get(key, "") for key in
                  ("id", "name", "previous_name", "city", "district", "address", "mrt", "specialties")]
        text = normalize(" ".join(values + shop["broth_types"] + shop["tags"]))
        if all(term in text for term in terms):
            yield shop


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="關鍵字用空格分隔。中山指行政區，中山站指捷運站")
    parser.add_argument("--city", default="", help="縣市，例如臺北市")
    parser.add_argument("--district", default="", help="行政區，例如大安區")
    parser.add_argument("--broth", default="", help="湯頭，例如醬油")
    parser.add_argument("--max-price", type=int, help="歷史估價區間上限，含指定金額（元）")
    parser.add_argument("--max-wait", type=int, help="最長估計等候分鐘數，排除未知")
    parser.add_argument("--include-history", action="store_true", help="也列出待查、停業與重複紀錄")
    parser.add_argument("--json", action="store_true", help="輸出 JSON 陣列，無符合時為 []")
    args = vars(parser.parse_args())
    as_json = args.pop("json")
    if any(args[key] is not None and args[key] < 0 for key in ("max_price", "max_wait")):
        parser.error("預算和等候時間不得為負")
    db = json.loads(DATABASE.read_text(encoding="utf-8"))
    rows = list(find(db["shops"], **args))
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    print(f"共 {len(rows)} 筆。價格、排隊為舊資料估計，營業時間請向分店確認。")
    for s in rows:
        print(f"\n{s['name']} [{s['id']} · {s['status']}]")
        print(s["city"] + s["district"] + s["address"], "、".join(s["broth_types"]))
        print(f"約 NT$ {s['price_min']}–{s['price_max']}，等候參考 {s['wait_time']}")
        print("原始來源標籤", s["source"])
        if s.get("source_url"):
            print(s["source_title"], s["source_url"], s["source_checked"], s["source_scope"])
        else:
            print("無逐店原文連結或查閱日，請自行核實。")
        if s.get("duplicate_of"):
            print("重複紀錄，請查", s["duplicate_of"])


if __name__ == "__main__":
    main()
