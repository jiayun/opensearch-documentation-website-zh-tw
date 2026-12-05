---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "布林"
parent: Compound queries
nav_order: 10
redirect_from:
  - /opensearch/query-dsl/compound/bool/
  - /opensearch/query-dsl/bool/
  - /query-dsl/query-dsl/compound/bool/
---

# 布林查詢

布林（`bool`）查詢會將多個查詢子句合併為一個查詢。這些子句以布林邏輯組合，以判斷哪些文件相符。

請在 `bool` 查詢中使用下列查詢子句。

子句 | 說明
:--- | :---
`must` | 邏輯 `and` 運算子。結果必須符合此子句中的所有查詢。
`must_not` | 邏輯 `not` 運算子。所有相符項目都會從結果中排除。如果 `must_not` 有多個子句，則只會傳回不符合其中任何子句的文件。例如，`"must_not":[{clause_A}, {clause_B}]` 等同於 `NOT(A OR B)`。
`should` | 邏輯 `or` 運算子。符合的 `should` 子句越多，文件的相關性分數就越高。您可以使用 [`minimum_should_match`]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/) 參數設定必須符合的最少查詢數量。如果查詢包含 `must` 或 `filter` 子句，`minimum_should_match` 的預設值為 0，因此文件不必符合任何 `should` 子句。否則，`minimum_should_match` 的預設值為 1，因此結果必須至少符合其中一個查詢。
`filter` | 不影響相關性分數的邏輯 `and` 運算子。文件不是符合 `filter` 子句中的查詢，就是不符合，且只會傳回相符的文件。OpenSearch 可以快取篩選查詢的結果，以加快後續搜尋的速度。請使用 `filter` 子句，根據完全相符、範圍、日期或數字來篩選結果。

`must` 和 `should` 子句會在[查詢脈絡]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)中執行，因此所有相符的 `must` 和 `should` 子句的分數會相加，產生文件的相關性分數。因此，符合較多子句的文件排名會較高。`filter` 和 `must_not` 子句會在篩選脈絡中執行：它們會判斷文件是否相符，但不會影響其分數，且 OpenSearch 可以快取其結果。僅包含 `filter` 和 `must_not` 子句的 `bool` 查詢，會為每個相符的文件指派 `0` 的分數。不包含任何子句的 `bool` 查詢會符合所有文件。

布林查詢的結構如下：

```json
GET _search
{
  "query": {
    "bool": {
      "must": [
        {}
      ],
      "must_not": [
        {}
      ],
      "should": [
        {}
      ],
      "filter": {}
    }
  }
}
```

## 參數

`bool` 查詢接受下列參數。所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`must` | 物件或物件陣列 | 文件必須符合的查詢。相符的查詢會計入相關性分數。
`should` | 物件或物件陣列 | 文件應符合的查詢。每個相符的查詢都會增加相關性分數。文件是否必須符合其中任何查詢，取決於 `minimum_should_match`。
`filter` | 物件或物件陣列 | 文件必須符合的查詢。這些查詢會在篩選脈絡中執行，不會計入相關性分數。
`must_not` | 物件或物件陣列 | 文件不得符合的查詢。這些查詢會在篩選脈絡中執行，不會計入相關性分數。
`minimum_should_match` | 整數或字串 | 文件必須符合的 `should` 子句數量或百分比。如果查詢包含 `must` 或 `filter` 子句，預設值為 `0`，否則為 `1`。如需有效值，請參閱[最少應符合數量]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`boost` | 浮點數 | 套用於整個 `bool` 查詢相關性分數的乘數。介於 0 與 1 之間的值會降低相關性，大於 1 的值會提高相關性。由於 `filter` 和 `must_not` 子句不會計入分數，因此 `boost` 對僅包含這些子句的查詢沒有作用。預設值為 `1.0`。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

## 範例

假設您已將莎士比亞全集編製索引至 OpenSearch 叢集中。您想要建構單一查詢，以符合下列需求：

1. `text_entry` 欄位必須包含 `love` 一詞，且應包含 `life` 或 `grace`。
2. `speaker` 欄位不得包含 `ROMEO`。
3. 將這些結果篩選為劇作 `Romeo and Juliet`，且不影響相關性分數。

這些需求可以合併為下列查詢：

```json
GET shakespeare/_search
{
  "query": {
    "bool": {
      "must": [
        {
          "match": {
            "text_entry": "love"
          }
        }
      ],
      "should": [
        {
          "match": {
            "text_entry": "life"
          }
        },
        {
          "match": {
            "text_entry": "grace"
          }
        }
      ],
      "minimum_should_match": 1,
      "must_not": [
        {
          "match": {
            "speaker": "ROMEO"
          }
        }
      ],
      "filter": {
        "term": {
          "play_name": "Romeo and Juliet"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
  "took": 8,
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
    "max_score": 5.1232996,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "88020",
        "_score": 5.1232996,
        "_source": {
          "type": "line",
          "line_id": 88021,
          "play_name": "Romeo and Juliet",
          "speech_number": 19,
          "line_number": "4.5.61",
          "speaker": "PARIS",
          "text_entry": "O love! O life! not life, but love in death!"
        }
      }
    ]
  }
}
```

若要識別每份文件符合了哪些子句，請使用 `_name` 參數為每個查詢命名。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

若要新增 `_name` 參數，請將 `match` 查詢中的欄位名稱改為物件：

```json
GET shakespeare/_search
{
  "query": {
    "bool": {
      "must": [
        {
          "match": {
            "text_entry": {
              "query": "love",
              "_name": "love-must"
            }
          }
        }
      ],
      "should": [
        {
          "match": {
            "text_entry": {
              "query": "life",
              "_name": "life-should"
            }
          }
        },
        {
          "match": {
            "text_entry": {
              "query": "grace",
              "_name": "grace-should"
            }
          }
        }
      ],
      "minimum_should_match": 1,
      "must_not": [
        {
          "match": {
            "speaker": {
              "query": "ROMEO",
              "_name": "ROMEO-must-not"
            }
          }
        }
      ],
      "filter": {
        "term": {
          "play_name": "Romeo and Juliet"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 `matched_queries` 陣列，其中列出每份文件所符合的查詢：

```json
{
  "took": 22,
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
    "max_score": 5.1232996,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "88020",
        "_score": 5.1232996,
        "_source": {
          "type": "line",
          "line_id": 88021,
          "play_name": "Romeo and Juliet",
          "speech_number": 19,
          "line_number": "4.5.61",
          "speaker": "PARIS",
          "text_entry": "O love! O life! not life, but love in death!"
        },
        "matched_queries": [
          "love-must",
          "life-should"
        ]
      }
    ]
  }
}
```

移除不在此清單中的查詢並不會改變結果。檢查符合的是哪個 `should` 子句，有助於您了解每個結果的相關性分數。

您可以透過巢狀 `bool` 查詢來建構複雜的布林運算式。例如，使用下列查詢，在劇作 `Romeo and Juliet` 中尋找符合 (`love` OR `hate`) AND (`life` OR `grace`) 的 `text_entry` 欄位：

```json
GET shakespeare/_search
{
  "query": {
    "bool": {
      "must": [
        {
          "bool": {
            "should": [
              {
                "match": {
                  "text_entry": "love"
                }
              },
              {
                "match": {
                  "text_entry": "hate"
                }
              }
            ]
          }
        },
        {
          "bool": {
            "should": [
              {
                "match": {
                  "text_entry": "life"
                }
              },
              {
                "match": {
                  "text_entry": "grace"
                }
              }
            ]
          }
        }
      ],
      "filter": {
        "term": {
          "play_name": "Romeo and Juliet"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含三行相符的內容：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 6,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 5.557603,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "86436",
        "_score": 5.557603,
        "_source": {
          "type": "line",
          "line_id": 86437,
          "play_name": "Romeo and Juliet",
          "speech_number": 16,
          "line_number": "2.3.88",
          "speaker": "ROMEO",
          "text_entry": "Doth grace for grace and love for love allow;"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "88020",
        "_score": 5.1232996,
        "_source": {
          "type": "line",
          "line_id": 88021,
          "play_name": "Romeo and Juliet",
          "speech_number": 19,
          "line_number": "4.5.61",
          "speaker": "PARIS",
          "text_entry": "O love! O life! not life, but love in death!"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "86214",
        "_score": 5.0415897,
        "_source": {
          "type": "line",
          "line_id": 86215,
          "play_name": "Romeo and Juliet",
          "speech_number": 17,
          "line_number": "2.2.81",
          "speaker": "ROMEO",
          "text_entry": "My life were better ended by their hate,"
        }
      }
    ]
  }
}
```
</details>

## 使用篩選子句計分

`filter` 子句中的查詢會決定哪些文件相符，但不會增加相關性分數。分數僅取決於查詢中的計分子句（`must` 和 `should`）。下列範例使用 `support-tickets` 索引。請建立該索引，並將 `status` 欄位對應為 `keyword` 欄位，讓 `term` 查詢能精確比對該欄位：

```json
PUT support-tickets
{
  "mappings": {
    "properties": {
      "title": { "type": "text" },
      "status": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

為下列文件編製索引：

```json
POST support-tickets/_bulk?refresh
{ "index": { "_id": "1" } }
{ "title": "Login page times out", "status": "open" }
{ "index": { "_id": "2" } }
{ "title": "Password reset email not received", "status": "open" }
{ "index": { "_id": "3" } }
{ "title": "Dashboard loads slowly", "status": "closed" }
```
{% include copy-curl.html %}

下列三個查詢都會傳回這兩張未結案的工單，差別僅在於指派的分數。

下列查詢僅包含 `filter` 子句。由於沒有計分子句，每份相符的文件都會獲得 `0` 的分數：

```json
GET support-tickets/_search
{
  "query": {
    "bool": {
      "filter": {
        "term": {
          "status": "open"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩張未結案的工單，分數皆為 `0`：

```json
{
  "took": 2,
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
    "max_score": 0.0,
    "hits": [
      {
        "_index": "support-tickets",
        "_id": "1",
        "_score": 0.0,
        "_source": { "title": "Login page times out", "status": "open" }
      },
      {
        "_index": "support-tickets",
        "_id": "2",
        "_score": 0.0,
        "_source": { "title": "Password reset email not received", "status": "open" }
      }
    ]
  }
}
```

下列查詢在 `must` 子句中加入 `match_all` 查詢。`match_all` 查詢會為每份文件指派 `1` 的分數，因此這兩張未結案的工單都會獲得 `1` 的分數：

```json
GET support-tickets/_search
{
  "query": {
    "bool": {
      "must": {
        "match_all": {}
      },
      "filter": {
        "term": {
          "status": "open"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩張未結案的工單，分數皆為 `1`：

```json
{
  "took": 2,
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
    "max_score": 1.0,
    "hits": [
      {
        "_index": "support-tickets",
        "_id": "1",
        "_score": 1.0,
        "_source": { "title": "Login page times out", "status": "open" }
      },
      {
        "_index": "support-tickets",
        "_id": "2",
        "_score": 1.0,
        "_source": { "title": "Password reset email not received", "status": "open" }
      }
    ]
  }
}
```

下列 [`constant_score`]({{site.url}}{{site.baseurl}}/query-dsl/compound/constant-score/) 查詢會傳回與前一個查詢相同的結果。它會為每份符合其篩選條件的文件指派 `1` 的分數：

```json
GET support-tickets/_search
{
  "query": {
    "constant_score": {
      "filter": {
        "term": {
          "status": "open"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩張未結案的工單，分數皆為 `1`：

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
    "max_score": 1.0,
    "hits": [
      {
        "_index": "support-tickets",
        "_id": "1",
        "_score": 1.0,
        "_source": { "title": "Login page times out", "status": "open" }
      },
      {
        "_index": "support-tickets",
        "_id": "2",
        "_score": 1.0,
        "_source": { "title": "Password reset email not received", "status": "open" }
      }
    ]
  }
}
```

當 `must` 子句包含全文查詢時，篩選條件仍然不會改變分數。例如，在 `title` 欄位中搜尋 `login` 的 `match` 查詢會為工單 1 指派 `0.44583148` 的分數，無論該查詢是否也包含 `status` 篩選條件。
