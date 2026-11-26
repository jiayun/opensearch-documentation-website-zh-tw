---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "模糊比對"
nav_order: 82
---

# 模糊比對

`fuzziness` 參數可讓查詢比對與搜尋詞略有差異的詞彙，因此當使用者打錯字時，搜尋仍會傳回結果。例如，啟用模糊比對後，搜尋 `lantren` 會比對到包含 `lantern` 的文件。

模糊比對以編輯次數衡量。一次編輯是下列單一字元變更之一：

- 插入一個字元，例如從 `tnt` 變成 `tent`
- 刪除一個字元，例如從 `tennt` 變成 `tent`
- 將一個字元替換為另一個字元，例如從 `tant` 變成 `tent`
- 交換兩個相鄰字元（_轉置_），例如從 `tnet` 變成 `tent`

將一個詞彙變成另一個詞彙所需的編輯次數，稱為 [Damerau–Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)。若某詞彙與搜尋詞的距離不大於允許的編輯次數，即視為比對成功。

下列查詢與功能支援 `fuzziness`：

- [`fuzzy`]({{site.url}}{{site.baseurl}}/query-dsl/term/fuzzy/) 查詢，預設會啟用模糊比對（`AUTO`）
- [`match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/)、[`multi_match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/multi-match/) 與 [`match_bool_prefix`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-bool-prefix/) 查詢，除非您指定，否則不會啟用模糊比對
- [`intervals`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/intervals/) 查詢的 `fuzzy` 規則
- [`query_string`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) 與 [`simple_query_string`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/simple-query-string/) 查詢，這些查詢使用 `~` 運算子，例如 `tnt~` 或 `tnt~1`
- [自動完成]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/completion/) 建議工具

## 模糊比對值

下表列出您可以為 `fuzziness` 指定的值。

值 | 說明
:--- | :---
`0`、`1` 或 `2` | 允許的最大編輯次數。`0` 需要完全相符。OpenSearch 最多支援 2 次編輯：較大的整數會視為 `2`。
`AUTO` | 依搜尋詞的長度設定允許的編輯次數。0--2 個字元的詞彙必須完全相符，3--5 個字元的詞彙允許 1 次編輯，6 個字元以上的詞彙允許 2 次編輯。建議用於大多數搜尋。
`AUTO:<low>,<high>` | 運作方式與 `AUTO` 相同，但使用自訂的長度閾值。短於 `<low>` 個字元的詞彙必須完全相符，短於 `<high>` 個字元的詞彙允許 1 次編輯，更長的詞彙允許 2 次編輯。例如，`AUTO:4,7` 要求 0--3 個字元的詞彙完全相符，4--6 個字元的詞彙允許 1 次編輯，7 個字元以上的詞彙允許 2 次編輯。`AUTO` 等同於 `AUTO:3,6`。

`AUTO` 取決於搜尋詞的長度，而不是已編製索引詞彙的長度。例如，5 個字元的搜尋詞 `lntrn` 只允許 1 次編輯，因此不會比對到需要 2 次編輯的 `lantern`。若要讓 5 個字元的詞彙允許 2 次編輯，請降低高閾值，例如設為 `AUTO:3,5`。

## 相關參數

下列參數控制模糊比對的套用方式。有些查詢對同一個參數使用不同的名稱。下表列出每個參數的所有名稱。

參數 | 說明
:--- | :---
`fuzzy_transpositions`、`transpositions` | 交換兩個相鄰字元是否算作一次編輯。若為 `false`，轉置算作兩次編輯，距離則為不包含轉置的 [Levenshtein 距離](https://en.wikipedia.org/wiki/Levenshtein_distance)。預設為 `true`。
`fuzzy_prefix_length`、`prefix_length` | 開頭必須完全相符的字元數。只有在此前綴之後才允許編輯。例如，將 `prefix_length` 設為 `1` 時，`xent` 不會比對到 `tent`。提高 `prefix_length` 會減少候選詞彙的數量，並加快查詢速度。預設為 `0`。
`fuzzy_max_expansions`、`max_expansions` | 查詢展開的候選詞彙數量上限。預設為 `50`。較低的值會讓查詢更快，但可能略過相符的詞彙。
`fuzzy_rewrite`、`rewrite` | 決定 OpenSearch 如何將候選詞彙轉換為查詢，這會影響相符文件的評分方式。接受的值與其他多詞彙查詢的 `rewrite` 參數相同，例如 `constant_score` 或 `top_terms_N`。各值的說明請參閱 [重寫]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。預設會依相符詞彙的頻率為模糊比對評分（`top_terms_blended_freqs_N`，其中 `N` 是 `max_expansions` 的值）。將 `fuzzy_rewrite` 設為 `constant_score` 時，所有相符文件的分數都是 `1.0`。

## 範例：比對拼錯的詞彙

將一份文件編製索引到 `fuzzy-test` 索引：

```json
PUT /fuzzy-test/_doc/1?refresh=true
{
  "product": "lantern"
}
```
{% include copy-curl.html %}

使用 `AUTO` 模糊比對搜尋拼錯的詞彙 `lamtrn`。此詞彙與 `lantern` 相差 2 次編輯：`m` 取代 `n`，且缺少 `e`。因為此詞彙包含 6 個字元，`AUTO` 允許 2 次編輯：

```json
GET /fuzzy-test/_search
{
  "query": {
    "match": {
      "product": {
        "query": "lamtrn",
        "fuzziness": "AUTO"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
  "took": 4,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.08717638,
    "hits": [
      {
        "_index": "fuzzy-test",
        "_id": "1",
        "_score": 0.08717638,
        "_source": {
          "product": "lantern"
        }
      }
    ]
  }
}
```

將 `fuzziness` 設為 `1` 時，相同的查詢不會傳回任何結果。

## 範例：比對交換的字元

預設情況下，交換兩個相鄰字元算作一次編輯。下列請求搜尋 `lantren`，其中 `e` 與 `r` 互換，且只允許 1 次編輯：

```json
GET /fuzzy-test/_search
{
  "query": {
    "match": {
      "product": {
        "query": "lantren",
        "fuzziness": 1
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件，因為轉置算作 1 次編輯：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.11208393,
    "hits": [
      {
        "_index": "fuzzy-test",
        "_id": "1",
        "_score": 0.11208393,
        "_source": {
          "product": "lantern"
        }
      }
    ]
  }
}
```

若在相同請求中將 `fuzzy_transpositions` 設為 `false`，轉置會算作 2 次編輯，查詢不會傳回任何結果。

## 範例：允許短詞彙有更多編輯

使用 `AUTO` 時，5 個字元的搜尋詞 `lntrn` 只允許 1 次編輯，不會比對到需要 2 次編輯的 `lantern`。下列請求將高閾值降為 5，使 5 個字元的詞彙允許 2 次編輯：

```json
GET /fuzzy-test/_search
{
  "query": {
    "match": {
      "product": {
        "query": "lntrn",
        "fuzziness": "AUTO:3,5"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.07845875,
    "hits": [
      {
        "_index": "fuzzy-test",
        "_id": "1",
        "_score": 0.07845875,
        "_source": {
          "product": "lantern"
        }
      }
    ]
  }
}
```
