---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "全文查詢"
has_children: true
has_toc: false
nav_order: 30
redirect_from:
  - /opensearch/query-dsl/full-text/
  - /opensearch/query-dsl/full-text/index/
  - /query-dsl/query-dsl/full-text/
  - /query-dsl/full-text/
---

# 全文查詢

全文查詢會搜尋 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 欄位，例如標題、描述和訊息內文。在搜尋之前，全文查詢會使用所查詢欄位的搜尋分析器來[分析]({{site.url}}{{site.baseurl}}/analyzers/)查詢字串。分析器會將字串分割成詞彙，並以與該欄位文字在編製索引時相同的方式將其正規化。例如，預設的 `standard` 分析器會將詞彙轉換為小寫，因此 `Wind` 的查詢會比對到包含 `wind` 的文件。其他分析器也可以移除停用詞，或將單字還原為字根形式。

若要搜尋確切值，例如 ID、關鍵字或數字，請使用[詞彙層級查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/index/)。如需這兩種查詢類型的比較，請參閱[詞彙層級查詢與全文查詢比較]({{site.url}}{{site.baseurl}}/query-dsl/term-vs-full-text/)。

## 範例

將下列兩份文件編製索引至 `movies` 索引：

```json
PUT movies/_doc/1
{
  "title": "The Wind Rises"
}
```
{% include copy-curl.html %}

```json
PUT movies/_doc/2
{
  "title": "Gone with the Wind"
}
```
{% include copy-curl.html %}

`standard` 分析器會將標題 `The Wind Rises` 編製索引為小寫詞彙 `the`、`wind` 和 `rises`。下列 `match` 查詢會以相同方式分析查詢字串 `wind rises`，並搜尋包含任一詞彙的文件：

```json
GET movies/_search
{
  "query": {
    "match": {
      "title": "wind rises"
    }
  }
}
```
{% include copy-curl.html %}

兩份文件都包含詞彙 `wind`，因此兩者都會被傳回。文件 1 包含兩個詞彙，因此獲得較高的相關性分數：

```json
{
  "took": 1,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.4226401,
    "hits": [
      {
        "_index": "movies",
        "_id": "1",
        "_score": 0.4226401,
        "_source": {
          "title": "The Wind Rises"
        }
      },
      {
        "_index": "movies",
        "_id": "2",
        "_score": 0.0782976,
        "_source": {
          "title": "Gone with the Wind"
        }
      }
    ]
  }
}
```

針對同一個索引，以 [`term`]({{site.url}}{{site.baseurl}}/query-dsl/term/term/) 查詢搜尋 `Wind` 不會傳回任何結果，因為詞彙層級查詢不會分析查詢字串，而該索引只包含小寫詞彙 `wind`。

## 全文查詢類型

大多數全文查詢都接受選用參數，用來變更詞彙的比對與評分方式。請先從基本查詢開始，以具代表性的文件檢查結果，然後一次新增一個參數。

下表列出所有全文查詢類型。

查詢類型 | 描述
:--- | :---
[`match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/) | 搜尋單一欄位。比對包含任一已分析詞彙的文件；若您將 `operator` 參數設為 `and`，則比對包含所有已分析詞彙的文件。支援模糊比對。
[`match_phrase`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/) | 比對依指定順序包含已分析詞彙的文件。`slop` 參數可設定詞彙之間可以相隔多遠。
[`match_phrase_prefix`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase-prefix/) | 與 `match_phrase` 查詢類似，但會將最後一個詞彙視為前綴。
[`match_bool_prefix`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-bool-prefix/) | 建立一個[布林值查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/bool/)，在任何位置比對詞彙，並將最後一個詞彙視為前綴。
[`multi_match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/multi-match/) | 使用數種查詢類型之一（例如 `match` 或 `match_phrase`）搜尋多個欄位。
[`combined_fields`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/combined-fields/) | 將多個文字欄位視為單一欄位進行搜尋，並使用 BM25F 為結果評分。
[`simple_query_string`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/simple-query-string/) | 剖析使用簡易運算子語法的查詢字串。會捨棄查詢字串中無效的部分，而不傳回錯誤。
[`query_string`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) | 剖析使用嚴格語法的查詢字串，此語法支援布林值條件、萬用字元及跨多個欄位的搜尋。
[`intervals`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/intervals/) | 依據相符詞彙彼此之間的距離及其出現順序來比對文件，並使用您可以組合的規則。
