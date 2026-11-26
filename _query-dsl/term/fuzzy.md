---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "模糊"
parent: Term-level queries
nav_order: 80
---

# 模糊查詢

模糊查詢會搜尋文件，找出其中與搜尋詞彙相似、且落在允許的最大 [Damerau–Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance) 內的詞彙。Damerau–Levenshtein 距離衡量將一個詞彙變更為另一個詞彙所需的單一字元變更次數。這些變更包括：

- 取代：**c**at 變成 **b**at
- 插入：cat 變成 cat**s**
- 刪除：**c**at 變成 at
- 轉置：**ca**t 變成 **ac**t

模糊查詢會建立一份清單，列出落在 Damerau-Levenshtein 距離內的搜尋詞彙所有可能展開。您可以在 `max_expansions` 欄位中指定這類展開的數量上限。查詢接著會搜尋符合任一展開的文件。若您將 `transpositions` 參數設為 `false`，搜尋會使用傳統的 [Levenshtein 距離](https://en.wikipedia.org/wiki/Levenshtein_distance)。

下列範例查詢會搜尋拼錯的講者名稱 `HALET`（正確拼法為 `HAMLET`）。未指定最大編輯距離，因此使用預設的 `AUTO` 編輯距離：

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

回應包含 `HAMLET` 為講者的所有文件。

下列範例查詢會使用進階參數搜尋單字 `HALET`：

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

## 參數

查詢接受欄位名稱（`<field>`）作為頂層參數：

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

`<field>` 接受下列參數。除 `value` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`value` | 字串 | 要在 `<field>` 所指定欄位中搜尋的詞彙。
`boost` | 浮點數 | 指定此欄位對相關性分數之權重的浮點數值。大於 1.0 的值會提高此欄位的相關性。介於 0.0 與 1.0 之間的值會降低此欄位的相關性。預設為 1.0。
`fuzziness` | `AUTO`、`0` 或正整數 | 比對詞彙時允許的編輯次數上限，可指定為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。預設為 `AUTO`。如需詳細資訊，請參閱 [模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`max_expansions` | 正整數 |  查詢可展開的詞彙數量上限。模糊查詢會「展開為」距離落在 `fuzziness` 所指定範圍內的若干相符詞彙。接著 OpenSearch 會嘗試比對這些詞彙。預設為 `50`。
`prefix_length` | 非負整數 | 計算模糊度時不納入考量的前導字元數。預設為 `0`。
`rewrite` | 字串 | 決定 OpenSearch 如何重寫多詞彙查詢並計算其分數。有效值為 `constant_score`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 與 `top_terms_blended_freqs_N`。預設為 `constant_score`。
`transpositions` | 布林值 | 指定是否允許將兩個相鄰字元的轉置（`ab` 變成 `ba`）視為編輯。預設為 `true`。

在 `max_expansions` 中指定過大的值可能導致效能不佳，尤其是當 `prefix_length` 設為 `0` 時，因為 OpenSearch 會嘗試比對該字的大量變體。
{: .warning}

若將 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/index/#expensive-queries) 設為 `false`，則不會執行模糊查詢。
{: .important}
