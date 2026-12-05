---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "模糊查詢"
parent: Term-level queries
nav_order: 80
---

# 模糊查詢

模糊查詢會搜尋包含與搜尋詞彙相似之詞彙的文件，相似程度須在允許的最大 [Damerau–Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)內。Damerau–Levenshtein 距離衡量將一個詞彙變更為另一個詞彙所需的單一字元變更次數。這些變更包括：

- 取代：**c**at 變為 **b**at
- 插入：cat 變為 cat**s**
- 刪除：**c**at 變為 at
- 換位：**ca**t 變為 **ac**t

模糊查詢會建立一份清單，列出搜尋詞彙在 Damerau-Levenshtein 距離內所有可能的擴展。您可以在 `max_expansions` 參數中指定此類擴展的最大數量。接著，查詢會搜尋符合任一擴展的文件。如果您將 `transpositions` 參數設定為 `false`，搜尋就會使用傳統的 [Levenshtein 距離](https://en.wikipedia.org/wiki/Levenshtein_distance)，其中一次換位會計為兩次編輯。

`fuzziness` 參數設定最大編輯距離。`fuzziness` 預設為 `AUTO`，會根據搜尋詞彙的長度設定允許的編輯次數：0--2 個字元的詞彙必須完全相符，3--5 個字元的詞彙允許 1 次編輯，6 個以上字元的詞彙允許 2 次編輯。如需詳細資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。

模糊查詢不會分析搜尋詞彙。如果欄位具有[正規化器]({{site.url}}{{site.baseurl}}/analyzers/normalizers/)，OpenSearch 會先將正規化器套用至搜尋詞彙，再進行擴展。

## 範例：使用預設模糊度

下列查詢會搜尋發言者 `HALET`（`HAMLET` 的錯誤拼法）。由於未指定最大編輯距離，因此會使用預設的 `AUTO` 編輯距離。由於 `HALET` 包含 5 個字元，`AUTO` 允許 1 次編輯，足以插入缺少的 `M`：

```json
GET shakespeare/_search
{
  "query": {
    "fuzzy": {
      "speaker": {
        "value": "HALET"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 `HAMLET` 為發言者的所有文件：

```json
{
  "took": 15,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1582,
      "relation": "eq"
    },
    "max_score": 1.5469434,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "32700",
        "_score": 1.5469434,
        "_source": {
          "type": "line",
          "line_id": 32701,
          "play_name": "Hamlet",
          "speech_number": 9,
          "line_number": "1.2.66",
          "speaker": "HAMLET",
          "text_entry": "[Aside]  A little more than kin, and less than kind."
        }
      }
    ]
  }
}
```

如果除了搜尋詞彙之外不需要指定任何參數，您可以使用下列較簡短的語法：

```json
GET shakespeare/_search
{
  "query": {
    "fuzzy": {
      "speaker": "HALET"
    }
  }
}
```
{% include copy-curl.html %}

## 範例：使用進階參數

下列查詢會以最大編輯距離 2 搜尋 `HALET`，並為所有相符的文件指派相同的分數：

```json
GET shakespeare/_search
{
  "query": {
    "fuzzy": {
      "speaker": {
        "value": "HALET",
        "fuzziness": "2",
        "max_expansions": 40,
        "prefix_length": 0,
        "transpositions": true,
        "rewrite": "constant_score"
      }
    }
  }
}
```
{% include copy-curl.html %}

在允許 2 次編輯的情況下，查詢會同時比對到 `HAMLET` 和 `HELEN`，因此回應包含的文件比上一個範例更多。由於 `rewrite` 設定為 `constant_score`，所有相符文件的分數皆為 `1.0`：

```json
{
  "took": 18,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1606,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "32700",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 32701,
          "play_name": "Hamlet",
          "speech_number": 9,
          "line_number": "1.2.66",
          "speaker": "HAMLET",
          "text_entry": "[Aside]  A little more than kin, and less than kind."
        }
      }
    ]
  }
}
```

## 參數

此查詢接受欄位名稱（`<field>`）作為頂層參數：

```json
GET _search
{
  "query": {
    "fuzzy": {
      "<field>": {
        "value": "sample",
        ...
      }
    }
  }
}
```
{% include copy-curl.html %}

`<field>` 接受下列參數。除了 `value` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`value` | 字串 | 要在 `<field>` 所指定欄位中搜尋的詞彙。
`boost` | 浮點數 | 浮點數值，指定此欄位對相關性分數的權重。大於 1.0 的值會提高欄位的相關性。介於 0.0 與 1.0 之間的值會降低欄位的相關性。預設為 1.0。
`fuzziness` | 字串 | 比對詞彙時允許的最大編輯次數，可指定為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。預設為 `AUTO`。如需詳細資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`max_expansions` | 正整數 | 查詢可擴展的最大詞彙數量。模糊查詢會擴展為在 `fuzziness` 所指定距離內的多個相符詞彙，接著 OpenSearch 會嘗試比對這些詞彙。預設為 `50`。
`prefix_length` | 非負整數 | 必須完全相符且不納入模糊度計算的前導字元數。預設為 `0`。
`rewrite` | 字串 | 決定 OpenSearch 如何重寫多詞彙查詢並計算其分數。有效值為 `constant_score`、`constant_score_blended`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 和 `top_terms_blended_freqs_N`。預設為 `top_terms_blended_freqs_N`，其中 `N` 為 `max_expansions` 值。如需詳細資訊，請參閱[重寫]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。
`transpositions` | 布林值 | 指定是否允許將兩個相鄰字元的換位（`ab` 變為 `ba`）計為編輯。預設為 `true`。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

在 `max_expansions` 中指定較大的值可能導致效能不佳，尤其是當 `prefix_length` 設定為 `0` 時，因為 OpenSearch 會嘗試比對大量的單字變體。
{: .warning}

如果 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/index/#expensive-queries) 設定為 `false`，則不會執行模糊查詢。
{: .important}
