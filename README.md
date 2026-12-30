# 🍜 麵魂 MIAN-HUN · 台灣拉麵指南

[開啟店家搜尋](https://eric-lam.com/mian-hun/website/index.html#finder) · [店家索引](references/shops-detailed.md) · [來源與限制](SOURCES.md) · [CSV](data/ramen-shops.csv)

想在大安區找醬油拉麵？輸入「臺北 大安 醬油」，再填預算。搜尋以估價**上限**篩選，抽卡也會沿用條件。地址連到地圖搜尋，有單店出處的卡片會列出文章實際提到的項目。

網頁和命令列都會先按完整的縣市、行政區關鍵字篩選，再搜尋其他文字。例如「台北 中山 雞白湯」限台北市中山區，「台北 中山站 雞白湯」則可跨區找資料中標記中山站的分店。「新竹」可查縣市兩邊，若只想找市區請寫「新竹市」。捷運站依資料標記，沒有計算步行距離。

**資料範圍**　原始資料快照為 2026-04-16。6.1 版共 211 筆紀錄，20 個縣市有 200 家候選。另保留 7 筆同址重複、3 筆待查、1 筆有停業報導的分店，方便用舊 ID 查資料。22 筆附補查連結與範圍。資料庫修訂日並非每間店的驗證日。

評分、等候時間、價格與品項為歷史參考，無即時營業狀態。出發前請向店家確認。飲食限制或過敏原須另問店家，無法從湯頭名稱判斷。

[技能說明](SKILL.md) · [網站原始檔](website) · [資料來源](SOURCES.md) · [測試](tests)

## 離線查詢

只需 Python 3.9 以上版本的標準函式庫。從專案根目錄執行以下指令。

```sh
python3 scripts/search_shops.py --city 臺北市 --district 大安 --broth 醬油 --max-price 340
python3 scripts/search_shops.py "臺北 大安 醬油" --max-wait 30 --json
python3 scripts/search_shops.py "麵屋一燈" --include-history
```

第一個範例在 6.1 版會列出 3 家。大角拉麵估價為 270–340 元，若改填 300 元即會被排除。第二個範例排除等候未知的店。第三個查詢會顯示南京店的停業報導。無符合結果時，`--json` 回傳空陣列。

例如 `python3 scripts/search_shops.py "臺北 味噌"` 會列出 5 家，逐筆附上連結和可核對的品項。雞吉君西門店的辣雞白是報導中的限定口味，出發前請先問店家。外送菜單與內用價格也可能不同。

## Using the skill

Attach [the JSON file](data/ramen-database.json) to your assistant. Use the
[ChatGPT](prompts/chatgpt-system.md), [Gemini](prompts/gemini-system.md),
[Claude Projects](prompts/claude-project.md) or [universal](prompts/universal-system.md)
instructions. For a local skill, keep [SKILL.md](SKILL.md), `references/`,
`SOURCES.md`, `scripts/` and `data/` together. The [compact JSON](data/ramen-database-min.json)
contains the same records. Recommend only rows with `status == "candidate"`.

- [湯頭、麵體與吃法](references/knowledge.md)
- [推薦步驟與限制](references/recommendation-engine.md)
- [店家名稱、地址、價位和出處](references/shops-detailed.md)

## 維護與網站

1. 修改 [主檔](data/ramen-database.json)，每筆沿用唯一 ID。更新 `meta.count`、`meta.candidates`、修訂日與版本說明。來源欄位見 [SOURCES.md](SOURCES.md)。
2. 執行下方指令同步 CSV、精簡 JSON、網站資料、資源版本和店家索引。直接修改衍生檔會在下次同步時被覆蓋。
3. 在本機從專案根目錄啟動網站，開啟 <http://127.0.0.1:8000/website/>。打卡儲存在該瀏覽器內。網站會認得舊店名，重複紀錄計為同一家。

```sh
python3 scripts/sync_data.py
python3 scripts/sync_data.py --check
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1
```

若有自己的 KML，可先執行 `python3 scripts/import_kml.py map.kml --output review.json` 產生待核對清單。逐筆補齊分店資料、估價、來源與狀態後才加入主檔。

## License

Data: [CC BY 4.0](LICENSE). Code: MIT. Please credit the original sources and note changes.
