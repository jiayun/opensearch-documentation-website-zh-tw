---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "萬用字元"
parent: Term-level queries
nav_order: 90
---

# 萬用字元查詢

使用 `wildcard` 查詢來搜尋符合萬用字元模式的詞彙。模式可以包含下列萬用字元運算子。

運算子 | 說明
:--- | :---
`*` | 比對零個或多個字元。
`?` | 比對任何單一字元。

若要比對字面上的 `*` 或 `?` 字元，請使用反斜線將其逸出。在 JSON 中，反斜線本身也必須逸出，因此模式 `size\*l*` 須寫成 `"size\\*l*"`。

`wildcard` 查詢不會分析模式。在 `text` 欄位上，模式會與該欄位分析器產生的每個詞元進行比對。若 `keyword` 欄位設有[正規化器]({{site.url}}{{site.baseurl}}/analyzers/normalizers/)，OpenSearch 會將正規化器套用至模式。

## 範例

下列請求會執行區分大小寫的搜尋，尋找以 `H` 開頭並以 `Y` 結尾的詞彙：

```json
GET shakespeare/_search
{
  "query": {
    "wildcard": {
      "speaker": {
        "value": "H*Y",
        "case_insensitive": false
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含發言者為 `HENRY PERCY` 的文件：

```json
{
  "took": 3,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 46,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "79578",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 79579,
          "play_name": "Richard II",
          "speech_number": 5,
          "line_number": "2.3.24",
          "speaker": "HENRY PERCY",
          "text_entry": "I had thought, my lord, to have learnd his health of you."
        }
      }
    ]
  }
}
```

若將 `*` 變更為 `?`，查詢將不會傳回任何相符結果，因為 `?` 只會比對恰好一個字元。同樣地，除非將 `case_insensitive` 設為 `true`，否則模式 `h*y` 不會傳回任何相符結果。

若除了模式之外不需要指定任何其他參數，您可以使用下列較簡短的語法：

```json
GET shakespeare/_search
{
  "query": {
    "wildcard": {
      "speaker": "H*Y"
    }
  }
}
```
{% include copy-curl.html %}

## 效能考量

萬用字元查詢可能較慢，因為需要逐一走訪許多詞彙。請避免以 `*` 或 `?` 作為模式的開頭，因為如此一來 OpenSearch 必須檢查欄位中的每個詞彙，這在資源與時間上都可能非常耗費成本。

[萬用字元欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/wildcard/)會建立專為有效率執行萬用字元與規則運算式查詢而設計的索引。

## 參數

此查詢接受欄位名稱（`<field>`）作為頂層參數：

```json
GET _search
{
  "query": {
    "wildcard": {
      "<field>": {
        "value": "patt*rn",
        ...
      }
    }
  }
}
```
{% include copy-curl.html %}

`<field>` 接受下列參數。除了 `value` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`value` | 字串 | 用於比對 `<field>` 中所指定欄位內詞彙的萬用字元模式。
`boost` | 浮點數 | 指定此欄位對相關性分數權重的浮點數值。大於 1.0 的值會提高欄位的相關性。介於 0.0 與 1.0 之間的值會降低欄位的相關性。預設值為 1.0。
`case_insensitive` | 布林值 | 若為 `true`，則不論字母大小寫，皆將模式與已編製索引的欄位值進行比對。預設值為 `false`。
`rewrite` | 字串 | 決定 OpenSearch 如何重寫多詞彙查詢並為其評分。有效值為 `constant_score`、`constant_score_blended`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 與 `top_terms_blended_freqs_N`。對於 `keyword` 與 `text` 欄位，預設值為 `constant_score_blended`。如需詳細資訊，請參閱[重寫]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

若 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/index/#expensive-queries) 設為 `false`，則不會執行萬用字元查詢。
{: .important}
