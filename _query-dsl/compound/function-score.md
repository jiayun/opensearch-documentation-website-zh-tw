---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "函式分數"
parent: Compound queries
nav_order: 60
has_math: true
redirect_from:
  - /query-dsl/query-dsl/compound/function-score/
---

# 函式分數查詢

使用 `function_score` 查詢來變更結果中傳回文件的相關性分數。`function_score` 查詢會定義一個查詢，以及一或多個函式。這些函式可套用至所有結果或部分結果，以重新計算其相關性分數。`function_score` 查詢會變更文件的排名方式，但不會變更傳回哪些文件。若您省略頂層 `query` 參數，`function_score` 會在 `match_all` 上執行，因此索引中的每份文件都會符合，並獲得 `1` 的基本查詢分數。若要限制傳回哪些文件，請提供明確的頂層 `query`，例如 [`bool` 查詢](#returning-only-documents-that-match-a-function-filter)，或指定 [`min_score`](#filtering-documents-that-dont-meet-a-threshold)。

## 參數

`function_score` 查詢接受下列參數。所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 查詢物件 | 決定傳回哪些文件的查詢。預設為 `match_all`。
`functions` | 物件陣列 | 一或多個評分函式，每個函式可選擇僅套用至符合篩選條件的文件。如需詳細資訊，請參閱[將評分函式套用至部分文件](#applying-a-scoring-function-to-a-subset-of-documents)和[使用多個評分函式](#using-multiple-scoring-functions)。
`weight`、`random_score`、`field_value_factor`、`script_score`、`gauss`、`exp` 或 `linear` | 數字或物件 | 套用至所有傳回文件的單一評分函式。請在頂層指定一個函式或指定 `functions` 陣列，但不能同時指定兩者。如需詳細資訊，請參閱[支援的函式](#supported-functions)。
`score_mode` | 字串 | 多個函式分數的合併方式。有效值為 `multiply`、`sum`、`avg`、`first`、`max` 和 `min`。預設為 `multiply`。如需詳細資訊，請參閱[合併多個函式的分數](#combining-scores-from-multiple-functions)。
`boost_mode` | 字串 | 合併後的函式分數與查詢分數的合併方式。有效值為 `multiply`、`replace`、`sum`、`avg`、`max` 和 `min`。預設為 `multiply`。如需詳細資訊，請參閱[將所有函式的分數與查詢分數合併](#combining-the-score-for-all-functions-with-the-query-score)。
`max_boost` | 浮點數 | 合併後函式分數的最大值。預設為 `float` 的最大值。如需詳細資訊，請參閱[指定分數上限](#specifying-an-upper-limit-for-a-score)。
`min_score` | 浮點數 | 文件必須達到才會傳回的最低最終分數。如需詳細資訊，請參閱[篩選未達閾值的文件](#filtering-documents-that-dont-meet-a-threshold)。
`boost` | 浮點數 | 套用至查詢分數的乘數。預設為 `1.0`。如需詳細資訊，請參閱[提升整個查詢的權重](#boosting-the-whole-query)。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

`functions` 陣列中的每個物件都包含一個評分函式及下列選用欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`filter` | 查詢物件 | 決定函式要為哪些文件評分的查詢。預設為 `match_all`。
`weight` | 浮點數 | 套用至函式所產生分數的乘數。若物件未包含其他函式，則函式會傳回 `weight` 值。
`_name` | 字串 | 函式名稱，會顯示在分數說明中。如需詳細資訊，請參閱[具名函式](#named-functions)。

## 範例資料

本頁的範例使用包含下列文件的 `blogs` 索引：

```json
POST _bulk
{ "index": { "_index": "blogs", "_id": "1" } }
{ "name": "Semantic search in OpenSearch", "views": 1200, "likes": 150, "comments": 16, "date_posted": "2022-04-17" }
{ "index": { "_index": "blogs", "_id": "2" } }
{ "name": "Get started with OpenSearch 2.7", "views": 1400, "likes": 100, "comments": 20, "date_posted": "2022-05-02" }
{ "index": { "_index": "blogs", "_id": "3" } }
{ "name": "Distributed tracing with Data Prepper", "views": 800, "likes": 50, "comments": 5, "date_posted": "2022-04-25" }
{ "index": { "_index": "blogs", "_id": "4" } }
{ "name": "A very old blog", "views": 100, "likes": 20, "comments": 3, "date_posted": "2000-04-25" }
```
{% include copy-curl.html %}

## 使用單一評分函式

`function_score` 查詢最基本的範例是使用一個函式來重新計算分數。下列查詢使用 `weight` 函式將所有相關性分數加倍。由於未指定頂層 `query` 參數，因此 `function_score` 會在 `match_all` 上執行，所以此函式會套用至結果中的所有文件：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "weight": "2"
    }
  }
}
```
{% include copy-curl.html %}

四份文件全部傳回，每份文件的分數皆為 `2`：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 2.0,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 2.0,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 2.0,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 2.0,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 2.0,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      }
    ]
  }
}
```
</details>

## 限制要評分的文件

使用頂層 `query` 參數來定義 `function_score` 要在哪些文件上執行。只有符合此查詢的文件才會傳回。下列查詢會將結果限制為符合 `OpenSearch` 的部落格文章，然後將其相關性分數加倍：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "query": {
        "match": {
          "name": "OpenSearch"
        }
      },
      "weight": "2"
    }
  }
}
```
{% include copy-curl.html %}

傳回包含 `OpenSearch` 的兩份文件，每份文件的分數皆為其原始分數的兩倍：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
    "max_score": 0.66014016,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 0.66014016,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.6027367,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      }
    ]
  }
}
```
</details>

## 將評分函式套用至部分文件

若只要將評分函式套用至部分符合的文件，請在 `functions` 陣列中為函式指定 `filter`。該函式只會對符合其篩選條件的文件影響分數。省略 `filter` 等同於指定 `match_all`，因此該函式會套用至每份文件。篩選查詢所產生的相關性分數不會用於計算。

函式的 `filter` 決定該函式要為哪些文件評分，但不會影響傳回哪些文件。符合頂層查詢（或隱含的 `match_all`）但不符合任何函式篩選條件的文件仍會傳回。
{: .important}

下列查詢會為瀏覽次數至少 1,000 次的部落格文章分數加上 `0.5`，並為按讚數至少 150 個的部落格文章分數加上 `1`。由於未指定頂層 `query`，`function_score` 會在 `match_all` 上執行，並傳回索引中的每份文件：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "score_mode": "sum",
      "functions": [
        {
          "filter": {
            "range": {
              "views": {
                "gte": 1000
              }
            }
          },
          "weight": 0.5
        },
        {
          "filter": {
            "range": {
              "likes": {
                "gte": 150
              }
            }
          },
          "weight": 1
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

四篇部落格文章全部都會傳回：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 1.5,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 1.5,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 1.0,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.5,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      }
    ]
  }
}
```
</details>

分數的計算方式如下：

- 文件 1 符合兩個篩選條件，獲得的分數為 `1.5`（函式係數 `0.5 + 1` 乘以 `match_all` 查詢分數 `1`）。
- 文件 2 只符合 `views` 篩選條件，獲得的分數為 `0.5`。
- 文件 3 和 4 兩個篩選條件都不符合，各自獲得的分數為 `1`。隱含的 `match_all` 查詢貢獻 `1`，而由於沒有任何函式符合，函式係數也是 `1`：

$$ \text{final score} = \text{query score} \times \text{function factor} = 1 \times 1 = 1 $$

因此，不符合任何函式篩選條件的文件，排名可能高於符合篩選條件的文件。在上述結果中，文件 3 和 4 的分數為 `1`，而文件 2 的分數為 `0.5`。若要確認這是否為分數異常的原因，請將 `explain` 參數設為 `true`，並在說明中尋找 `No function matched` 項目。若要排除這些文件，請參閱[僅傳回符合函式篩選條件的文件](#returning-only-documents-that-match-a-function-filter)。

## 支援的函式

`function_score` 查詢支援下列函式。

函式 | 說明
:--- | :---
[`weight`](#the-weight-function) | 將文件分數乘以常數係數。
[`random_score`](#the-random-score-function) | 提供可使用種子值重現的隨機分數。
[`field_value_factor`](#the-field-value-factor-function) | 使用指定文件欄位的值重新計算分數。
[`script_score`](#the-script-score-function) | 使用自訂指令碼為文件評分。
[`gauss`、`exp` 和 `linear`](#decay-functions) | 根據欄位值與原點之間的距離，使用衰減函式重新計算分數。

## weight 函式

使用 `weight` 函式時，原始相關性分數會乘以 `weight` 的浮點數值：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "weight": "2"
    }
  }
}
```
{% include copy-curl.html %}

在回應中，四篇部落格文章的分數都是 `2`：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 2.0,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 2.0,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 2.0,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 2.0,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 2.0,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      }
    ]
  }
}
```
</details>

與 `boost` 值不同，`weight` 函式不會經過正規化。

若您指定 `weight` 而未搭配任何其他函式，它會作為傳回 `weight` 值的函式。若您在 `functions` 陣列中將它與另一個函式一起指定，它會把該函式產生的分數乘上 weight。

## 隨機分數函式

`random_score` 函式會提供隨機分數。分數為 [0, 1) 範圍內的浮點數。若您未提供 `seed`，OpenSearch 會根據目前時間產生一個值，並使用 Lucene 內部文件 ID 為文件評分。產生的分數無法重現：分數會在不同請求之間改變，而且文件在分段合併後也可能重新編號。若要在產生隨機值時維持一致性，請提供 `seed` 和 `field` 參數。`field` 必須是已啟用 `fielddata` 的欄位（通常是數值欄位）。分數的計算會使用 `seed`、`field` 的 `fielddata` 值，以及根據索引名稱和分片 ID 計算出的鹽值。由於位於同一分片中的文件具有相同的索引名稱和分片 ID，因此 `field` 值相同的文件會被指派相同的分數。若要確保同一分片中的所有文件都獲得不同的分數，請使用在所有文件中皆具有唯一值的 `field`。其中一個選項是使用 `_seq_no` 欄位。不過，若您選擇此欄位，文件更新時，分數可能會因為對應的 `_seq_no` 更新而改變。

下列查詢使用 `random_score` 函式，並搭配 `seed` 和 `field`：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "random_score": {
        "seed": 20,
        "field": "_seq_no"
      }
    }
  }
}
```
{% include copy-curl.html %}

只要文件未經更新，重複送出請求就會傳回相同的分數：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 0.6584315,
    "hits": [
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 0.6584315,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.6169572,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 0.53540105,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 0.34483612,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      }
    ]
  }
}
```
</details>

指定 `seed` 而未搭配 `field` 的用法已遭棄用。在此情況下，OpenSearch 會使用 `_id` 欄位，這需要載入其 `fielddata`，並會耗用大量記憶體。指定 `seed` 時，請務必提供 `field`。
{: .warning}

## 欄位值因子函式

`field_value_factor` 函式會使用指定文件欄位的值重新計算分數。如果該欄位是多值欄位，則只會使用其第一個值進行計算。

`field_value_factor` 函式支援下列選項：

- `field`：用於分數計算的欄位。必要。

- `factor`：欄位值所要乘上的選用因子。預設為 1。

- `modifier`：要套用至值 $$v$$ 的修飾詞之一，該值為欄位值乘以 `factor` 的結果。預設為 `none`。下表列出所有支援的修飾詞。

    修飾詞 | 公式 | 說明
    :--- | :--- | :---
    `log`| $$\log v$$ | 取該值以 10 為底的對數。對非正數取對數是不合法的運算，會導致錯誤。對於介於 0（不含）與 1（不含）之間的值，此函式會傳回負值，進而導致錯誤。值為 1 時會產生 0 分；在預設 `boost_mode` 為 `multiply` 的情況下，會將文件的最終分數設為 0。建議您使用 `log1p` 或 `log2p` 取代 `log`。
    `log1p`| $$\log (1 + v)$$ | 取 1 與該值之和以 10 為底的對數。
    `log2p`| $$\log (2 + v)$$ | 取 2 與該值之和以 10 為底的對數。
    `ln`| $$\ln v$$ | 取該值的自然對數。對非正數取對數是不合法的運算，會導致錯誤。對於介於 0（不含）與 1（不含）之間的值，此函式會傳回負值，進而導致錯誤。值為 1 時會產生 0 分；在預設 `boost_mode` 為 `multiply` 的情況下，會將文件的最終分數設為 0。建議您使用 `ln1p` 或 `ln2p` 取代 `ln`。
    `ln1p`| $$\ln (1 + v)$$ | 取 1 與該值之和的自然對數。
    `ln2p`| $$\ln (2 + v)$$ | 取 2 與該值之和的自然對數。
    `reciprocal`| $$\frac {1}{v}$$ | 取該值的倒數。
    `square`| $$v^2$$ | 取該值的平方。
    `sqrt`| $$\sqrt v$$ | 取該值的平方根。對負數取平方根是不合法的運算，會導致錯誤。請確保 $$v$$ 為非負數。
    `none`| N/A | 不套用任何修飾詞。

- `missing`：當文件中缺少該欄位時所使用的值。`factor` 和 `modifier` 會套用至此值，而非套用至缺少的欄位值。若您未指定 `missing`，不包含該欄位的文件會導致搜尋請求失敗。

例如，下列查詢使用 `field_value_factor` 函式，為 `views` 欄位賦予較高的權重：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "field_value_factor": {
        "field": "views",
        "factor": 1.5,
        "modifier": "log1p",
        "missing": 1
      }
    }
  }
}
```
{% include copy-curl.html %}

上述查詢使用下列公式計算相關性分數：

$$ \text{score} = \text{original score} \cdot \log(1 + 1.5 \cdot \text{views}) $$

例如，文件 2 有 1,400 次檢視，因此其分數為 $$1 \cdot \log(1 + 1.5 \cdot 1400) \approx 3.32$$：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 3.322426,
    "hits": [
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 3.322426,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 3.2555137,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 3.079543,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 2.178977,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      }
    ]
  }
}
```
</details>

## 指令碼分數函式

使用 `script_score` 函式，您可以撰寫自訂指令碼來為文件評分，並可選擇納入文件中欄位的值。原始相關性分數可透過 `_score` 變數存取。

計算出的分數不能為負數。負分數會導致錯誤。文件分數為正的 32 位元浮點數值。精確度更高的分數會轉換為最接近的 32 位元浮點數。
{: .important}

例如，下列查詢使用 `script_score` 函式，根據原始分數以及部落格文章的檢視次數與按讚次數來計算分數。為了降低檢視次數與按讚次數的權重，此公式會取檢視次數與按讚次數總和的對數。為了讓對數在檢視次數與按讚次數為 `0` 時仍然有效，會在其總和上加上 `1`：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "query": {"match": {"name": "opensearch"}},
      "script_score": {
        "script": "_score * Math.log(1 + doc['likes'].value + doc['views'].value)"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含兩篇符合的部落格文章，並依計算出的分數排序：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.78535,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 0.78535,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.6642683,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      }
    ]
  }
}
```
</details>

OpenSearch 會編譯並快取指令碼。若要善用快取，請重複使用相同的指令碼，並將請求之間會變動的任何值透過 `params` 傳遞。下列查詢傳回的分數與上述查詢相同：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "query": {
        "match": { "name": "opensearch" }
      },
      "script_score": {
        "script": {
          "params": {
            "add": 1
          },
          "source": "_score * Math.log(params.add + doc['likes'].value + doc['views'].value)"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含與上述查詢相同的分數：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
    "max_score": 0.78535,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 0.78535,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.6642683,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      }
    ]
  }
}
```
</details>

依預設，查詢分數會乘以指令碼結果。若要將指令碼結果作為最終分數，請將 `boost_mode` 設為 `replace`。如需詳細資訊，請參閱[將所有函式的分數與查詢分數結合](#combining-the-score-for-all-functions-with-the-query-score)。

## 衰減函式

使用衰減函式，依據距離遠近或時間新近程度對結果進行排名。衰減函式會使用三種衰減曲線之一來計算文件分數：高斯、指數或線性。

衰減函式僅適用於[數值]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/numeric/)、[日期]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/dates/)和[地理點]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/geo-point/)欄位。
{: .important}

衰減函式會依據 `origin`、`scale`、`offset` 和 `decay` 計算分數，如下圖所示。

![衰減函式曲線]({{site.url}}{{site.baseurl}}/images/decay-functions.png){: width="600" }

### 範例：地理點欄位

假設您正在尋找辦公室附近的飯店。建立一個 `hotels` 索引，將 `location` 欄位對應為地理點：

```json
PUT hotels
{
  "mappings": {
    "properties": {
      "location": {
        "type": "geo_point"
      }
    }
  }
}
```
{% include copy-curl.html %}

將兩份對應附近飯店的文件編製索引：

```json
PUT hotels/_doc/1
{
  "name": "Hotel Within 200",
  "location": {
    "lat": 40.7105,
    "lon": 74.00
  }
}
```
{% include copy-curl.html %}

```json
PUT hotels/_doc/2
{
  "name": "Hotel Outside 500",
  "location": {
    "lat": 40.7115,
    "lon": 74.00
  }
}
```
{% include copy-curl.html %}

`origin` 定義計算距離的起點（辦公室位置）。`offset` 指定與起點之間的距離，在此距離內的文件可獲得滿分 1。您可以讓距離辦公室 200 英尺內的飯店都獲得相同的最高分。`scale` 定義圖形的衰減速率，而 `decay` 定義距離起點 `scale` + `offset` 處的文件所指派的分數。超出 200 英尺半徑後，您可能會決定，如果必須再走 300 英尺才能抵達某間飯店（`scale` = 300 ft），就給予它原始分數的四分之一（`decay` = 0.25）。

下列查詢將 `origin` 設為緯度 40.71、經度 74.00：

```json
GET hotels/_search
{
  "query": {
    "function_score": {
      "functions": [
        {
          "exp": {
            "location": {
              "origin": "40.71,74.00",
              "offset": "200ft",
              "scale":  "300ft",
              "decay": 0.25
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩間飯店。距離辦公室 200 英尺內的飯店分數為 1，而位於 500 英尺半徑外的飯店分數為 0.20，低於 `decay` 值 0.25：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 854,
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
    "max_score": 1,
    "hits": [
      {
        "_index": "hotels",
        "_id": "1",
        "_score": 1,
        "_source": {
          "name": "Hotel Within 200",
          "location": {
            "lat": 40.7105,
            "lon": 74
          }
        }
      },
      {
        "_index": "hotels",
        "_id": "2",
        "_score": 0.20099315,
        "_source": {
          "name": "Hotel Outside 500",
          "location": {
            "lat": 40.7115,
            "lon": 74
          }
        }
      }
    ]
  }
}
```
</details>

### 參數

下表列出 `gauss`、`exp` 和 `linear` 函式支援的所有參數。

參數 | 說明
:--- | :---
`origin` | 計算距離的起點。數值欄位必須以數字提供，日期欄位必須以日期提供，地理點欄位必須以地理點提供。地理點和數值欄位為必要。日期欄位為選用（預設為 `now`）。對於日期欄位，`origin` 必須使用欄位對應中定義的日期 `format`，且支援日期運算（例如 `now-2d`）。
`offset` | 定義與起點之間的距離，在此距離內的文件可獲得分數 1。必須大於或等於 0。選用。預設值為 0。
`scale` | 與 `origin` 距離為 `scale` + `offset` 的文件會被指派分數 `decay`。必須大於 0。必要。<br>對於數值欄位，`scale` 可以是任意數字。<br>對於日期欄位，`scale` 必須定義為帶有[單位]({{site.url}}{{site.baseurl}}/api-reference/units/)的數字（例如 `5h`、`1d` 或 `1000ms`）。<br>對於地理點欄位，`scale` 可以定義為帶有[單位]({{site.url}}{{site.baseurl}}/api-reference/units/)的數字（例如 `1mi` 或 `5km`）。若未提供單位，`scale` 預設以公尺為單位。
`decay` | 定義與 `origin` 距離為 `scale` + `offset` 的文件分數。必須介於 0 與 1 之間（不含 0 和 1）。選用。預設值為 0.5。

對於文件中缺少的欄位，衰減函式會傳回分數 1。該欄位必須已在索引中對應，否則搜尋請求會失敗。
{: .note}

### 範例：數值欄位

下列查詢使用指數衰減函式，依留言數量排定部落格文章的優先順序：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "functions": [
        {
          "exp": {
            "comments": {
              "origin":  "20",
              "offset": "5",
              "scale":  "10"
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

結果中的前兩篇部落格文章分數為 1，因為其中一篇有 20 則留言（起點），另一篇有 16 則留言，距離為 4，落在 `offset` 5 的範圍內。如果文件的留言數量落在 20 $$\pm$$ 5 的範圍內，即 [15, 25]，就會獲得滿分。第三篇部落格文章有 5 則留言，與 `origin` 的距離為 `scale` + `offset`（10 + 5 = 15），因此獲得預設的 `decay` 分數（0.5）：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 1,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 1,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 0.5,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 0.4352753,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      }
    ]
  }
}
```
</details>

### 範例：日期欄位

以下查詢使用高斯衰減函式，優先排序在 04/24/2022 前後發布的部落格文章：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "functions": [
        {
          "gauss": {
            "date_posted": {
              "origin":  "2022-04-24",
              "offset": "1d",
              "scale":  "6d",
              "decay": 0.25
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

在結果中，第一篇部落格文章是在 04/24/2022 前後一天內發布，因此獲得最高分數 1。第二篇部落格文章於 04/17/2022 發布，距離為 `offset` + `scale`（`1d` + `6d`），因此分數等於 `decay`（0.25）。第三篇部落格文章在 04/24/2022 之後超過 7 天才發布，因此分數較低。最後一篇部落格文章是在數年前發布，因此分數為 0：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 1,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 0.25,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 0.15154076,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      },
      {
        "_index": "blogs",
        "_id": "4",
        "_score": 0,
        "_source": {
          "name": "A very old blog",
          "views": 100,
          "likes": 20,
          "comments": 3,
          "date_posted": "2000-04-25"
        }
      }
    ]
  }
}
```
</details>

### 多值欄位

如果您指定用於衰減計算的欄位包含多個值，可以使用 `multi_value_mode` 參數。此參數會指定下列其中一個函式，以決定用於計算的欄位值：

- `min`：（預設）與 `origin` 的最小距離。
- `max`：與 `origin` 的最大距離。
- `avg`：與 `origin` 的平均距離。
- `sum`：與 `origin` 所有距離的總和。

例如，將包含距離陣列的文件編製索引：

```json
PUT testindex/_doc/1
{
  "distances": [1, 2, 3, 4, 5]
}
```
{% include copy-curl.html %}

以下查詢使用多值欄位 `distances` 的 `max` 距離來計算衰減：

```json
GET testindex/_search
{
  "query": {
    "function_score": {
      "functions": [
        {
          "exp": {
            "distances": {
              "origin":  "6",
              "offset": "5",
              "scale":  "1"
            },
            "multi_value_mode": "max"
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

此文件獲得分數 1，因為與 `origin` 的最大距離（值 1 對應的距離為 5）未超過值為 5 的 `offset`：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 1,
        "_source": {
          "distances": [
            1,
            2,
            3,
            4,
            5
          ]
        }
      }
    ]
  }
}
```

### 衰減曲線計算

下列公式定義各種衰減函式的分數計算方式（$$v$$ 代表文件欄位值）。

**高斯**

$$ \text{score} = \exp \left(-\frac {(\max(0, \lvert v - \text{origin} \rvert - \text{offset}))^2} {2\sigma^2} \right), $$

其中 $$\sigma$$ 的計算方式可確保在與 `origin` 距離為 `offset` + `scale` 時，分數等於 `decay`：

$$ \sigma^2 = - \frac {\text{scale}^2} {2 \ln(\text{decay})} $$

**指數**

$$ \text{score} = \exp (\lambda \cdot \max(0, \lvert v - \text{origin} \rvert - \text{offset})),$$

其中 $$\lambda$$ 的計算方式可確保在與 `origin` 距離為 `offset` + `scale` 時，分數等於 `decay`：

$$\lambda = \frac {\ln(\text{decay})} {\text{scale}} $$

**線性**

$$ \text{score} = \max \left(0, \frac {s - \max(0, \lvert v - \text{origin} \rvert - \text{offset})} {s} \right), $$

其中 $$s$$ 的計算方式可確保在與 `origin` 距離為 `offset` + `scale` 時，分數等於 `decay`：

$$s = \frac {\text{scale}} {1 - \text{decay}}$$

線性函式會對與 `origin` 距離至少為 `offset` + $$s$$ 的文件指派分數 0。使用預設的 `decay` 值 0.5 時，$$s$$ 等於 `scale` 的兩倍。

## 使用多個評分函式

您可以在 `functions` 陣列中列出多個評分函式，藉此在函式分數查詢中指定這些函式。

### 合併多個函式的分數

不同函式可使用不同的評分尺度。例如，`random_score` 函式提供介於 0 到 1 之間的分數，但 `field_value_factor` 的分數沒有特定尺度。您也可能想要對不同函式的分數賦予不同權重。若要調整不同函式的分數，可以為每個函式指定 `weight` 參數。接著，每個函式提供的分數會乘以 `weight`，以產生該函式的最終分數。請將 `weight` 參數指定在 `functions` 陣列中與其所套用函式相同的物件內。在查詢最上層指定的 `weight` 是[權重函式](#the-weight-function)。

各函式提供的分數會使用 `score_mode` 參數合併，此參數接受下列其中一個值：

- `multiply`：（預設）將分數相乘。
- `sum`：將分數相加。
- `avg`：將分數平均。如果指定了 `weight`，則為[加權平均](https://en.wikipedia.org/wiki/Weighted_arithmetic_mean)。例如，若權重為 $$1$$ 的第一個函式傳回分數 $$10$$，而權重為 $$4$$ 的第二個函式傳回分數 $$20$$，則平均值的計算方式為 $$\frac {10 \cdot 1 + 20 \cdot 4}{1 + 4} = 18$$。
- `first`：採用第一個具有相符篩選條件之函式的分數。
- `max`：採用最大分數。
- `min`：採用最小分數。

如果文件不符合任何函式篩選條件，則對於所有 `score_mode` 值，函式分數都會維持中性值 `1`。

### 指定分數上限

您可以在 `max_boost` 參數中指定函式分數的上限。預設上限為 `float` 值的最大量值：(2 &minus; 2<sup>&minus;23</sup>) &middot; 2<sup>127</sup>。

### 提升整個查詢的權重

使用最上層的 `boost` 參數提升整個 `function_score` 查詢的權重。`boost` 值會乘以查詢分數，包括未指定最上層 `query` 時隱含的 `match_all` 查詢分數。預設值為 `1`。

由於 `max_boost` 僅限制合併後的函式分數上限，因此大於 `1` 的 `boost` 值可能產生超過 `max_boost` 的分數。例如，`weight` 為 `10`、`max_boost` 為 `2` 且 `boost` 為 `5` 的查詢，傳回的分數為 `10`：函式分數的上限為 `2`，接著再乘以經提升後的查詢分數 `5`。
{: .note}

### 將所有函式的分數與查詢分數合併

您可以在 `boost_mode` 參數中指定如何將使用所有函式計算出的分數與查詢分數合併，此參數接受下列其中一個值：

- `multiply`：（預設）將查詢分數乘以函式分數。
- `replace`：忽略查詢分數，使用函式分數。
- `sum`：將查詢分數與函式分數相加。
- `avg`：取查詢分數與函式分數的平均值。
- `max`：取查詢分數與函式分數中較大者。
- `min`：取查詢分數與函式分數中較小者。

在 `boost_mode` 為預設值 `multiply` 且使用隱含 `match_all` 查詢的情況下，未符合任何函式的文件會獲得 `1` 的分數。

### 篩選未達閾值的文件

變更相關性分數不會改變符合的文件清單。若要排除未達閾值的文件，請在 `min_score` 參數中指定閾值。接著，查詢傳回的所有文件都會經過評分，並使用該閾值進行篩選。

若要套用 `min_score`，OpenSearch 必須先計算每個符合查詢之文件的最終分數，然後逐一移除低分文件。`min_score` 閾值會減少結果數量，但不會減少評分工作，因此無法加快符合大量文件之查詢的速度。

由於 `min_score` 是在評分後才套用，因此不會根據文件所符合的函式篩選條件來排除文件。在[前述範例](#applying-a-scoring-function-to-a-subset-of-documents)中，將 `min_score` 設為 `0.9` 會排除文件 2（該文件符合 `views` 篩選條件，分數為 `0.5`），但會保留文件 3 和 4（這兩份文件未符合任何篩選條件，分數為 `1`）。
{: .note}

### 僅傳回符合函式篩選條件的文件

若只要傳回至少符合一個函式篩選條件的文件，請使用搭配 `minimum_should_match` 的 [`bool` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/bool/)，而非仰賴函式篩選條件：

```json
GET blogs/_search
{
  "query": {
    "bool": {
      "should": [
        { "range": { "views": { "gte": 1000 } } },
        { "range": { "likes": { "gte": 150 } } }
      ],
      "minimum_should_match": 1
    }
  }
}
```
{% include copy-curl.html %}

只會傳回文件 1 和 2：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
    "max_score": 2.0,
    "hits": [
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 2.0,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      },
      {
        "_index": "blogs",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Get started with OpenSearch 2.7",
          "views": 1400,
          "likes": 100,
          "comments": 20,
          "date_posted": "2022-05-02"
        }
      }
    ]
  }
}
```
</details>

若要使用評分函式為這些文件排名，請在 `function_score` 查詢中將 `bool` 查詢提供為最上層的 `query`。

### 範例：合併多個函式

下列請求會搜尋包含「OpenSearch Data Prepper」字詞的部落格文章，並偏好在 04/24/2022 前後發布的文章。此外，也會將瀏覽次數與按讚數納入考量。最後，截止閾值設定為 6 分：

```json
GET blogs/_search
{
  "query": {
    "function_score": {
      "boost": "5",
      "functions": [
        {
          "gauss": {
            "date_posted": {
              "origin": "2022-04-24",
              "offset": "1d",
              "scale": "6d"
            }
          },
          "weight": 1
        },
        {
          "gauss": {
            "likes": {
              "origin": 200,
              "scale": 200
            }
          },
          "weight": 4
        },
        {
          "gauss": {
            "views": {
              "origin": 1000,
              "scale": 800
            }
          },
          "weight": 2
        }
      ],
      "query": {
        "match": {
          "name": "opensearch data prepper"
        }
      },
      "max_boost": 10,
      "score_mode": "max",
      "boost_mode": "multiply",
      "min_score": 6
    }
  }
}
```
{% include copy-curl.html %}

有三篇部落格文章符合查詢，但 `6` 的 `min_score` 閾值排除了分數最低的一篇，因此回應包含兩篇部落格文章：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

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
    "max_score": 14.178148,
    "hits": [
      {
        "_index": "blogs",
        "_id": "3",
        "_score": 14.178148,
        "_source": {
          "name": "Distributed tracing with Data Prepper",
          "views": 800,
          "likes": 50,
          "comments": 5,
          "date_posted": "2022-04-25"
        }
      },
      {
        "_index": "blogs",
        "_id": "1",
        "_score": 6.321524,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        }
      }
    ]
  }
}
```
</details>

## 具名函式

定義函式時，您可以使用最上層的 `_name` 參數指定其名稱。此名稱有助於偵錯及了解評分過程。指定名稱後，函式名稱會盡可能包含在分數計算說明中（適用於函式、篩選條件及查詢）。您可以在回應中依據其 `_name` 識別該函式。

### 範例

下列請求為了偵錯而將 `explain` 設為 `true`，以便在回應中取得評分說明。每個函式都包含 `_name` 參數，讓您能明確識別各個函式：

```json
GET blogs/_search
{
  "explain": true,
  "size": 1,
  "query": {
    "function_score": {
      "functions": [
        {
          "_name": "likes_function",
          "script_score": {
            "script": {
              "lang": "painless",
              "source": "return doc['likes'].value * 2;"
            }
          },
          "weight": 0.6
        },
        {
          "_name": "views_function",
          "field_value_factor": {
            "field": "views",
            "factor": 1.5,
            "modifier": "log1p",
            "missing": 1
          },
          "weight": 0.3
        },
        {
          "_name": "comments_function",
          "gauss": {
            "comments": {
              "origin": 1000,
              "scale": 800
            }
          },
          "weight": 0.1
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應會說明評分過程。針對每個函式，說明會在其 `description` 中包含函式的 `_name`。值為 `1` 的 `*:*` 項目是隱含 `match_all` 查詢的分數，因為未指定最上層 `query`：

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

```json
{
  "took": 14,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 4,
      "relation": "eq"
    },
    "max_score": 6.1600614,
    "hits": [
      {
        "_shard": "[blogs][0]",
        "_node": "_yndTaZHQWimcDgAfOfRtQ",
        "_index": "blogs",
        "_id": "1",
        "_score": 6.1600614,
        "_source": {
          "name": "Semantic search in OpenSearch",
          "views": 1200,
          "likes": 150,
          "comments": 16,
          "date_posted": "2022-04-17"
        },
        "_explanation": {
          "value": 6.1600614,
          "description": "function score, product of:",
          "details": [
            {
              "value": 1,
              "description": "*:*",
              "details": []
            },
            {
              "value": 6.1600614,
              "description": "min of:",
              "details": [
                {
                  "value": 6.1600614,
                  "description": "function score, score mode [multiply]",
                  "details": [
                    {
                      "value": 180,
                      "description": "product of:",
                      "details": [
                        {
                          "value": 300,
                          "description": "script score function(_name: likes_function), computed with script:\"Script{type=inline, lang='painless', idOrCode='return doc['likes'].value * 2;', options={}, params={}}\"",
                          "details": [
                            {
                              "value": 1,
                              "description": "_score: ",
                              "details": [
                                {
                                  "value": 1,
                                  "description": "*:*",
                                  "details": []
                                }
                              ]
                            }
                          ]
                        },
                        {
                          "value": 0.6,
                          "description": "weight",
                          "details": []
                        }
                      ]
                    },
                    {
                      "value": 0.9766541,
                      "description": "product of:",
                      "details": [
                        {
                          "value": 3.2555137,
                          "description": "field value function(_name: views_function): log1p(doc['views'].value?:1.0 * factor=1.5)",
                          "details": []
                        },
                        {
                          "value": 0.3,
                          "description": "weight",
                          "details": []
                        }
                      ]
                    },
                    {
                      "value": 0.035040613,
                      "description": "product of:",
                      "details": [
                        {
                          "value": 0.35040614,
                          "description": "Function for field comments:",
                          "details": [
                            {
                              "value": 0.35040614,
                              "description": "exp(-0.5*pow(MIN[Math.max(Math.abs(16.0(=doc value) - 1000.0(=origin))) - 0.0(=offset), 0)],2.0)/461662.4130844683, _name: comments_function)",
                              "details": []
                            }
                          ]
                        },
                        {
                          "value": 0.1,
                          "description": "weight",
                          "details": []
                        }
                      ]
                    }
                  ]
                },
                {
                  "value": 3.4028235e+38,
                  "description": "maxBoost",
                  "details": []
                }
              ]
            }
          ]
        }
      }
    ]
  }
}
```
</details>

