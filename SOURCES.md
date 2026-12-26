# 📚 SOURCES.md — 資料來源與出處

> [逐店索引](references/shops-detailed.md) 列出地址、估價、狀態、原始標籤和可查的文章。下方是歷史資料蒐集清單，外部網站的店數與本庫範圍分開計算。

## 如何使用來源

- `source` 是匯入時的標籤，可能只是一個帳號或搜尋詞。例如大角與隱家原本只記載 IG @ramen_roamers，欠缺貼文網址。不能將該帳號當成直接證據。
- `source_url`、`source_title`、`source_checked` 和 `source_scope` 記錄另行查到的文章、查閱日和這篇文章能支持的欄位。未提供時，直接說「未附逐店出處」。不能推論其他欄位已確認。
- `meta.snapshot` 是原始資料日期，`meta.updated` 是整份檔案修訂日。未提供即時營業資料，標籤、過往等候、價格與評分都可能過期。
- `candidate` 代表可供篩選，`reported_closed` 只適用於有停業報導的舊分店。`needs_review` 暫不推薦。`duplicate` 保留原始 ID，改查 `duplicate_of` 指向的主要紀錄。重複資料以同縣市、行政區、門牌和同店名稱人工比對。
- 新增記錄請附可公開查閱的分店原文，以 HTTPS 連結並註明查閱範圍。若只有商圈或路名，出發前另查精確位置。地圖搜尋按鈕只是查詢入口。

## 更正紀錄

| 店名 | 依據 | 能確認的內容 |
|---|---|---|
| 麵屋一燈 | [經理人](https://www.managertoday.com.tw/articles/view/69717) | 南京店最後營業日為 2024-12-28 |
| 隱家拉麵 | [食尚玩家](https://supertaste.tvbs.com.tw/infocard/25317) | 南京西路 25 巷的赤峰店屬大同區 |
| 豚人拉麵 | [瑪姬幸福過日子](https://maggieblog.tw/post-35137897/) | 忠孝東路四段 170 巷 5 弄 10 號。原標籤所指的波妮整理文未列這家店 |
| 大角拉麵 | [銀狐食記](https://www.sfoxstudio.com/18798/dajiao-clear-chicken-soap-shoyu-ramen/) | 台北店地址與雞清湯醬油品項，當次單價 270 元 |
| 新竹 Hiro's | [新竹本店](https://www.ramenclub.tw/shop-pages/enhanced-shop.php?id=350) | 長安街 76 號在北區，補回截斷的店名 |

## Primary Sources

### 1. 台灣拉麵協會 Taiwan Ramen Association
- **Type**: Non-profit organization (2025年8月成立)
- **Coverage**: 300+ shops, 22 counties
- **Website**: https://taiwan-ramen-association.github.io
- **Instagram**: https://instagram.com/twramen.assoc
- **Threads**: https://threads.com/@twramen.assoc
- **Facebook**: https://facebook.com/taiwanramenassociation
- **Data used**: Shop listings, association info, membership types
- **Historical list date**: 2026-04

### 2. 台灣拉麵愛好會 Taiwan Ramen Club
- **Type**: Facebook community (est. ~2015)
- **Members**: 5萬+ (社團), 9萬+ (粉專), 2.5萬 (IG)
- **Facebook Page**: https://facebook.com/TWRamen/
- **Facebook Group**: https://facebook.com/groups/RamenTW/
- **Instagram**: https://instagram.com/twramenclub/
- **Data used**: Annual Golden Award results, shop rankings, community consensus
- **Manager**: Stars Yang
- **Events**: Annual vote every November
- **Historical list date**: 2026-04

### 3. 拉麵地圖 Ramen Map (ラーメン地図)
- **Type**: Crowdsourced Google My Maps
- **Coverage**: 1071 shops across Taiwan
- **Google Maps**: http://tinyurl.com/p6e9u8l (also: mid=1WCW-1ocsYYbQjBVOOgx5dZEyvmE)
- **Facebook**: https://facebook.com/ramenchizu/
- **Version**: CZ2.5 (2019.04.11 last major update)
- **Color coding**:
  - 橘色: 雞湯系 28家
  - 黑色: 醬油&魚介系 20家
  - 紫色: 味噌系 13家
  - 綠色: 沾麵 10家
  - 藍色: 烏龍麵/蕎麥麵 86家
  - 黃色: 豚骨系 104家
  - 紅色: 綜合 377家
  - 灰色: 拌麵/担担/韓式/泰式 37家
  - 各色: 加盟連鎖 396家
- **Historical list date**: 2026-04

### 4. Google Maps
- **Type**: Map & review platform
- **Data used**: Map searches and historical references
- **Historical list date**: 2026-04

## Secondary Sources (Media / Rankings)

### Annual Rankings & Reviews
| Source | Article | Date | URL |
|--------|---------|------|-----|
| 自由時報 玩咖 | 2023 Top10 + 勝王三連霸 | 2024-11 | https://playing.ltn.com.tw/article/30327 |
| 妞新聞 niusnews | 2022 Top10 金賞 | 2022-08 | https://www.niusnews.com/=P3iit2812 |
| every little d | 2020 金賞完整分析 | 2023-08 | https://everylittled.com/article/144852 |
| 關鍵評論網 TNL | 2020 金賞前10分析 | 2024-05 | https://www.thenewslens.com/article/147685 |
| 儂儂 Bella | 2020 Top5 排行 | N/A | https://www.bella.tw/articles/travel&foodies/27725 |
| 波波黛莉 PopDaily | 2020 金賞前10 | 2024-08 | https://www.popdaily.com.tw/food/877236 |
| ETtoday | 2021 疫情新星20家 | 2021-09 | https://www.ettoday.net/news/20210908/2075130.htm |
| 食力 foodNEXT | Okaeri金賞蟬聯專訪 | N/A | https://www.foodnext.net/news/industry/paper/6111077816 |
| Klook | 2026 台北拉麵推薦11家 | 2026-04 | https://www.klook.com/zh-TW/blog/ramen-taipei-taiwan/ |
| 波妮說食話 | 2025 台北拉麵12間 | 2025-11 | https://foodieteller.com/taipei-ramen-package/ |

### Ramen Knowledge Sources
| Source | Topic | URL |
|--------|-------|-----|
| JNTO 日本觀光局 | 拉麵湯頭深度解說 | https://www.japan.travel/tw/tw/shindo/gastronomy/noodle/column/ |
| 日本食遊 | 高湯/調味醬/香味油 | https://www.foodsjapan.jp/feature23 |
| 鏡週刊 | 20種拉麵分類 (青木健《拉麵之魂》) | https://www.mirrormedia.mg/story/20220930food001 |
| slowandtravel | 4大湯底完整介紹 | https://slowandtravel.com/?p=13867 |
| edokagura | 豚骨/雞白湯/沾麵/油拌麵 | https://edokagura.com/en/howtoeatramentc2/ |
| LINE購物 | 拉麵知識集 | https://buy.line.me/u/article/44776 |
| 悠活原力 | 拉麵熱量比較 | https://www.yohopower.tw/blogs/health-note/125158 |
| ETtoday健康 | 湯頭熱量排行 | https://health.ettoday.net/news/1320714 |
