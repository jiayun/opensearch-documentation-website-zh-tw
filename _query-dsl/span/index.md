---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "跨度查詢"
has_children: true
has_toc: false
nav_order: 75
redirect_from: 
  - /opensearch/query-dsl/span-query/
  - /query-dsl/query-dsl/span-query/
  - /query-dsl/span-query/
  - /query-dsl/span/
---

# 跨度查詢

您可以使用跨度查詢 (span query) 執行精確的位置搜尋。跨度查詢是低階且特定的查詢，可讓您控制指定查詢詞彙的順序與鄰近程度。跨度查詢主要用於搜尋法律文件與專利。

跨度查詢包含下列查詢類型。

| 查詢類型 | 說明 |
| :--- | :--- |
| [包含跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-containing/) | 傳回內含較小跨度的較大跨度。與 `span_within` 查詢相反。 |
| [欄位遮蔽跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-field-masking/) | 讓某個欄位看起來像另一個欄位，使跨度查詢能跨不同欄位運作。當相同文字使用不同分析器編製索引時很實用。 |
| [起始跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-first/) | 比對出現在距欄位開頭指定位置數以內的詞彙或片語。 |
| [多詞彙跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-multi-term/) | 讓多詞彙查詢（例如 `prefix`、`wildcard` 或 `fuzzy`）能在跨度查詢中運作。 |
| [鄰近跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-near/) | 尋找彼此相距在指定距離以內的詞彙或片語。支援要求比對結果依特定順序出現。 |
| [排除跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-not/) | 排除與另一個跨度查詢重疊的比對結果。 |
| [或跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-or/) | 比對符合任一所提供跨度查詢的文件。 |
| [詞彙跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-term/) | 比對單一詞彙，同時保留位置資訊，以供其他跨度查詢使用。 |
| [內含跨度查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/span-within/) | 傳回被較大跨度包含的較小跨度。與 `span_containing` 查詢相反。 |

## 設定

若要試用本節中的範例，請依照下列步驟設定範例索引。

### 步驟 1：建立索引

首先，為電子商務服飾網站建立索引。`description` 欄位使用預設的 `standard` 分析器，而 `description.stemmed` 子欄位則套用 `english` 分析器以啟用詞幹提取：

```json
PUT /clothing
{
  "mappings": {
    "properties": {
      "description": {
        "type": "text",
        "analyzer": "standard",
        "fields": {
          "stemmed": {
            "type": "text",
            "analyzer": "english"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 2：將資料編製索引

將範例文件編製索引至該索引：

```json
POST /clothing/_doc/1
{
  "description": "Long-sleeved dress shirt with a formal collar and button cuffs. "
}

```
{% include copy-curl.html %}

```json
POST /clothing/_doc/2
{
  "description": "Beautiful long dress in red silk, perfect for formal events."
}
```
{% include copy-curl.html %}

```json
POST /clothing/_doc/3
{
  "description": "Short-sleeved shirt with a button-down collar, can be dressed up or down."
}
```
{% include copy-curl.html %}

```json
POST /clothing/_doc/4
{
  "description": "A set of two midi silk shirt dresses with long sleeves in black. "
}
```
{% include copy-curl.html %}
