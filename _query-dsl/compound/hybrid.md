---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "混合"
parent: Compound queries
nav_order: 70
---

# 混合查詢

使用混合查詢，可將多個查詢的相關性分數合併為指定文件的單一分數。混合查詢包含一或多個查詢的清單，並在分片層級針對每個子查詢獨立計算文件分數。子查詢的重寫在協調節點層級執行，以避免重複計算。

若要正規化並合併子查詢分數，請在請求中附加包含[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)或[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)的[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)，或在查詢中新增 `fusion` 參數。如需更多資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

如需混合搜尋的逐步指南，請參閱[混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/)。如需使用嵌入模型的完整範例，請參閱[語意搜尋與混合搜尋入門]({{site.url}}{{site.baseurl}}/tutorials/vector-search/neural-search-tutorial/)。

## 參數

下表列出 `hybrid` 查詢支援的所有頂層參數。

參數 | 說明
:--- | :---
`queries` | 由一或多個查詢子句組成的陣列，用於比對文件。文件必須至少符合一個查詢子句，才會在結果中傳回。所有查詢子句的文件相關性分數會合併為單一分數，方法是套用[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)或指定 `fusion` 參數。查詢子句的數量上限為 5。必要。
`weights` | 數字陣列，用於在合併查詢子句分數時為各子句加權，每個查詢子句對應一個數字，順序與 `queries` 陣列相同。每個權重必須介於 0.0 到 1.0 之間，且權重總和必須為 `1.0`，容許誤差為 `0.01`。同時適用於使用搜尋管線的查詢及融合模式下的查詢。選用。若未提供，所有查詢子句的權重皆相同。如需更多資訊，請參閱[為子查詢加權](#weighting-subqueries)。
`filter` | 套用至混合查詢所有子查詢的篩選條件。篩選條件必須是單一查詢物件。若要套用多個篩選條件，請將其合併於[布林查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/bool/)中。如需更多資訊，請參閱[使用預先篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pre-filtering/)。
`pagination_depth` | 每個子查詢從每個分片傳回的搜尋結果數量上限。此參數會限制搜尋管線要正規化及合併的文件集合，因此會同時影響您可分頁的深度及最終排序。有效值為 `1` 到 [`index.max_result_window`]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/) 值（預設為 10000）之間的整數。若 `from` 大於 `0`，則為必要。若未提供，每個子查詢從每個分片最多傳回 `size` 筆結果。如需更多資訊，請參閱[為混合查詢結果分頁]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pagination/)。在融合模式下，無論 `from` 為何值，此參數皆為選用。若您指定此參數但未指定 `fusion.window_size`，則會增加每個子查詢提供給融合的結果數量。如需更多資訊，請參閱[候選視窗大小]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#candidate-window-size)。
`fusion` | 以融合模式執行查詢，在此模式下，OpenSearch 會在協調節點上正規化並合併子查詢分數。包含 `normalization`、`combination`、`window_size` 和 `source` 參數。指定 `fusion` 的混合查詢不需要搜尋管線。選用。如需更多資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

`hybrid` 查詢不接受 `boost` 參數。若要變更每個子查詢的貢獻度，請使用 `weights`。

## 範例

下列範例會在同一個索引上合併詞彙式 `match` 查詢與 [k-NN 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/index/)。為了讓範例自成一體，向量為三維，並直接在文件與查詢中指定。在正式環境的應用程式中，向量由嵌入模型產生，您可以使用 [`neural` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)從文字產生查詢向量。

建立包含文字欄位與向量欄位的索引：

```json
PUT /tech-articles
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "title": { "type": "text" },
      "description": { "type": "text" },
      "category": { "type": "keyword" },
      "popularity": { "type": "integer" },
      "embedding": {
        "type": "knn_vector",
        "dimension": 3,
        "space_type": "l2"
      }
    }
  }
}
```
{% include copy-curl.html %}

將下列文件編製索引：

```json
POST /tech-articles/_bulk?refresh
{ "index": { "_id": "1" } }
{ "title": "Building a search engine", "description": "A guide to modern search engine architecture", "category": "guide", "popularity": 120, "embedding": [0.9, 0.2, 0.1] }
{ "index": { "_id": "2" } }
{ "title": "Introduction to search", "description": "Learn about search engine basics", "category": "tutorial", "popularity": 300, "embedding": [0.8, 0.3, 0.2] }
{ "index": { "_id": "3" } }
{ "title": "Database engine tuning", "description": "How to optimize your search queries", "category": "guide", "popularity": 80, "embedding": [0.3, 0.8, 0.4] }
{ "index": { "_id": "4" } }
{ "title": "Vector databases explained", "description": "How vector similarity powers semantic retrieval", "category": "tutorial", "popularity": 210, "embedding": [0.7, 0.4, 0.6] }
{ "index": { "_id": "5" } }
{ "title": "Caring for cast iron pans", "description": "Seasoning and cleaning tips", "category": "guide", "popularity": 45, "embedding": [0.1, 0.1, 0.9] }
```
{% include copy-curl.html %}

建立包含正規化處理器的搜尋管線，該處理器使用 `min_max` 技術正規化子查詢分數，並使用 `arithmetic_mean` 技術合併分數：

```json
PUT /_search/pipeline/hybrid-search-pipeline
{
  "description": "Post-processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

使用混合查詢與搜尋管線搜尋索引：

```json
GET /tech-articles/_search?search_pipeline=hybrid-search-pipeline
{
  "_source": {
    "excludes": ["embedding"]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "title": "search engine"
          }
        },
        {
          "knn": {
            "embedding": {
              "vector": [0.85, 0.25, 0.15],
              "k": 3
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

`match` 查詢符合文件 1、2 和 3，`knn` 查詢傳回文件 1、2 和 4。文件 1 在兩個子查詢中都有最高分數，因此其合併分數為 `1.0`。文件 3 和 4 在各自唯一符合的子查詢中分數最低，因此各自的正規化分數接近 `0`：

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
    "max_score": 1.0,
    "hits": [
      {
        "_index": "tech-articles",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "popularity": 120,
          "description": "A guide to modern search engine architecture",
          "title": "Building a search engine",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "2",
        "_score": 0.5005,
        "_source": {
          "popularity": 300,
          "description": "Learn about search engine basics",
          "title": "Introduction to search",
          "category": "tutorial"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "3",
        "_score": 0.0005,
        "_source": {
          "popularity": 80,
          "description": "How to optimize your search queries",
          "title": "Database engine tuning",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "4",
        "_score": 0.0005,
        "_source": {
          "popularity": 210,
          "description": "How vector similarity powers semantic retrieval",
          "title": "Vector databases explained",
          "category": "tutorial"
        }
      }
    ]
  }
}
```
</details>

## 為子查詢設定權重
**3.10 版引入**
{: .label .label-purple }

根據預設，所有查詢子句對合併分數的貢獻相同。若要為它們設定不同的權重，請在最上層的 `hybrid` 查詢中新增 `weights` 陣列。此陣列為每個查詢子句各包含一個權重，順序與 `queries` 陣列相同。每個權重都必須在 0.0--1.0 範圍內，且權重總和必須為 `1.0`。

如果查詢使用搜尋管線，該管線必須包含正規化處理器或分數排名器處理器，而且只有請求的 `query` 欄位中最上層的 `hybrid` 查詢可以指定 `weights`。請求中其他位置的 `hybrid` 查詢（例如 `post_filter` 中的查詢）不能指定 `weights`。如果管線不包含這兩種處理器，請新增其中一種，或以融合模式執行查詢。

您可以在下列位置指定權重。

位置 | 效果
:--- | :---
`hybrid` 查詢中的 `weights`（建議） | 僅套用至此請求，可搭配搜尋管線或在融合模式中使用。會覆寫管線的權重。
管線的[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)或[分數排名器處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)中的 `combination.parameters.weights` | 套用至每個使用該管線的請求。
`fusion` 物件中的 `combination.parameters.weights` | 僅限融合模式。效果與 `hybrid` 查詢中的 `weights` 相同。請指定此參數或 `hybrid` 查詢中的 `weights`，兩者擇一。

下列請求使用[前一個範例](#example)中建立的搜尋管線，並將權重 `0.3` 指派給 `match` 查詢，將權重 `0.7` 指派給 `knn` 查詢：

```json
GET /tech-articles/_search?search_pipeline=hybrid-search-pipeline
{
  "_source": {
    "excludes": ["embedding"]
  },
  "query": {
    "hybrid": {
      "weights": [0.3, 0.7],
      "queries": [
        {
          "match": {
            "title": "search engine"
          }
        },
        {
          "knn": {
            "embedding": {
              "vector": [0.85, 0.25, 0.15],
              "k": 3
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

由於 `knn` 查詢的權重較高，與查詢向量相近的文件 2 得分會比在未加權查詢中更高：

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
    "max_score": 1.0,
    "hits": [
      {
        "_index": "tech-articles",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "popularity": 120,
          "description": "A guide to modern search engine architecture",
          "title": "Building a search engine",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "2",
        "_score": 0.7003,
        "_source": {
          "popularity": 300,
          "description": "Learn about search engine basics",
          "title": "Introduction to search",
          "category": "tutorial"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "4",
        "_score": 0.00070000003,
        "_source": {
          "popularity": 210,
          "description": "How vector similarity powers semantic retrieval",
          "title": "Vector databases explained",
          "category": "tutorial"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "3",
        "_score": 0.0003,
        "_source": {
          "popularity": 80,
          "description": "How to optimize your search queries",
          "title": "Database engine tuning",
          "category": "guide"
        }
      }
    ]
  }
}
```
</details>

這些權重套用至 `arithmetic_mean`、`geometric_mean`、`harmonic_mean` 和 `rrf` 組合技術的方式，與處理器本身的 `weights` 參數相同。如需融合模式範例，請參閱[為子查詢設定權重]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#weighting-subqueries)。

當 `explain` 設為 `true` 時，說明結果會列出 `arithmetic_mean`、`geometric_mean` 和 `harmonic_mean` 技術所套用的權重。如需詳細資訊，請參閱[混合搜尋說明]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/explain/)。

## 重新評分混合查詢
**2.18 版引入**
{: .label .label-purple }

您可以在混合查詢中使用 [`rescore`]({{site.url}}{{site.baseurl}}/query-dsl/rescore/) 參數。套用重新評分的階段，取決於查詢是使用搜尋管線，還是以融合模式執行。

使用標準查詢時，每個分片會在查詢執行後，將重新評分查詢套用至其排名最前面的結果，再由協調節點合併重新評分後的結果。若混合查詢使用搜尋管線，重新評分會在**分片層級**套用，並在正規化與組合管線執行之前，**個別**套用至每個子查詢的結果。若混合查詢採用[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#rescoring)，重新評分會在正規化與組合之後套用至合併後的排名，與標準查詢相同。

使用搜尋管線並搭配重新評分的混合查詢，其處理順序如下：

1. 混合查詢中的每個子查詢都會在分片上執行，產生各自獨立的結果集。
2. 重新評分查詢會個別套用至每個子查詢的結果。
3. 重新評分後的結果會傳送至協調節點。
4. 搜尋管線（正規化處理器或分數排名器處理器）會將重新評分後的子查詢分數正規化並加以組合。

在使用搜尋管線的混合查詢中使用重新評分時，請注意下列事項：

- `window_size` 會個別套用至每個子查詢的結果。
- 重新評分不能與明確排序搭配使用。如果您在混合搜尋中將排序與重新評分查詢結合使用，OpenSearch 會傳回錯誤。
- 重新評分與[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)和[分數排名器處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)支援的所有以分數為基礎及以排名為基礎的正規化與組合技術相容。

下列範例在結合兩個欄位關鍵字比對的混合搜尋中，使用 `match_phrase` 重新評分查詢，提升 `title` 欄位中包含片語「search engine」的文件分數：

```json
GET /tech-articles/_search?search_pipeline=hybrid-search-pipeline
{
  "_source": {
    "excludes": ["embedding"]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "title": "search engine"
          }
        },
        {
          "match": {
            "description": "search engine"
          }
        }
      ]
    }
  },
  "rescore": {
    "window_size": 50,
    "query": {
      "rescore_query": {
        "match_phrase": {
          "title": {
            "query": "search engine",
            "slop": 2
          }
        }
      },
      "query_weight": 0.7,
      "rescore_query_weight": 1.2
    }
  }
}
```
{% include copy-curl.html %}

回應中包含的文件，其分數同時反映初始混合查詢的比對結果與重新評分的提升效果：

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
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "tech-articles",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "popularity": 120,
          "description": "A guide to modern search engine architecture",
          "title": "Building a search engine",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "2",
        "_score": 0.13210388,
        "_source": {
          "popularity": 300,
          "description": "Learn about search engine basics",
          "title": "Introduction to search",
          "category": "tutorial"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "3",
        "_score": 0.001,
        "_source": {
          "popularity": 80,
          "description": "How to optimize your search queries",
          "title": "Database engine tuning",
          "category": "guide"
        }
      }
    ]
  }
}
```
</details>

文件 1 排名最高：其 `title` 欄位包含片語「search engine」，因此重新評分查詢會在兩個子查詢中都提升它的分數。文件 2 和文件 3 的 `title` 欄位各只包含其中一個詞彙，因此這些文件不會獲得提升。由於重新評分查詢會在正規化之前，於分片層級個別套用至每個子查詢的結果，片語提升會在分數正規化之前，拉大文件 1 與其他文件之間的差距。

## 依最低分數篩選結果

[`min_score`]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search/#request-body) 參數會在分數正規化與組合之後，套用至組合分數。只有在依 `_score` 排序或未指定明確的排序順序時，您才能使用 `min_score`。若您將 `min_score` 與任何其他排序條件搭配使用，OpenSearch 會傳回錯誤。

以下請求只會傳回組合分數至少為 `0.3` 的文件：

```json
GET /tech-articles/_search?search_pipeline=hybrid-search-pipeline
{
  "_source": {
    "excludes": ["embedding"]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "title": "search engine"
          }
        },
        {
          "match": {
            "description": "search engine"
          }
        }
      ]
    }
  },
  "min_score": 0.3
}
```
{% include copy-curl.html %}

文件 3 符合兩個子查詢，但其組合分數低於 `0.3`，因此會從結果中排除：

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
    "max_score": 0.89740664,
    "hits": [
      {
        "_index": "tech-articles",
        "_id": "1",
        "_score": 0.89740664,
        "_source": {
          "popularity": 120,
          "description": "A guide to modern search engine architecture",
          "title": "Building a search engine",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "2",
        "_score": 0.5005,
        "_source": {
          "popularity": 300,
          "description": "Learn about search engine basics",
          "title": "Introduction to search",
          "category": "tutorial"
        }
      }
    ]
  }
}
```
</details>

## 搜尋具有大量分片的索引

您可以在超過 512 個分片的索引上使用混合查詢。OpenSearch 會自動停用批次歸約 (batched reduction)，以確保在所有分片間正確進行分數正規化。不需要任何組態。對於具有大量分片的索引，協調節點上的記憶體使用量可能較高。`_msearch` 端點不會自動處理批次歸約。若要對跨多個分片的混合查詢執行多重搜尋請求，請搭配索引模式或別名使用 `_search` 端點。

## 限制

混合查詢必須是搜尋請求中的最上層查詢。它不能巢狀置於其他複合查詢或包裝查詢中，例如 `function_score`、`constant_score`、`script_score` 或 `boosting`。此限制也適用於多層巢狀，例如 `bool` 查詢包含 `function_score` 查詢，而該查詢本身又包含 `hybrid` 查詢。將混合查詢巢狀置於這些包裝查詢中，可能會產生執行階段錯誤，或在無任何提示的情況下略過正規化管線。在[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#nesting-a-hybrid-query)中，混合查詢可以巢狀置於 `bool` 查詢、`dis_max` 查詢，或另一個融合模式的混合查詢中。

混合查詢使用與包裝查詢不相容的特殊評分機制。包裝查詢使用不同的內部評分器，會略過混合查詢逐一收集各子查詢分數的機制，而正規化與組合管線需要此機制。

若要將提升分數的函式套用至混合搜尋結果，請將 `hybrid` 查詢替換為 `bool` 查詢，並將您的子查詢移至 `should` 子句中。

例如，以下查詢不受支援，並會傳回錯誤：

```json
GET /tech-articles/_search?search_pipeline=hybrid-search-pipeline
{
  "query": {
    "function_score": {
      "query": {
        "hybrid": {
          "queries": [
            { "match": { "title": "search engine" } },
            { "term": { "category": "guide" } }
          ]
        }
      },
      "functions": [{ "field_value_factor": { "field": "popularity" } }]
    }
  }
}
```

請改用以下等效查詢：

```json
GET /tech-articles/_search
{
  "_source": {
    "excludes": ["embedding"]
  },
  "query": {
    "function_score": {
      "query": {
        "bool": {
          "should": [
            { "match": { "title": "search engine" } },
            { "term": { "category": "guide" } }
          ]
        }
      },
      "functions": [{ "field_value_factor": { "field": "popularity" } }]
    }
  }
}
```
{% include copy-curl.html %}

在回應中，`should` 子句的分數會加總，再乘以每份文件的 `popularity` 值：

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
    "max_score": 211.35327,
    "hits": [
      {
        "_index": "tech-articles",
        "_id": "1",
        "_score": 211.35327,
        "_source": {
          "popularity": 120,
          "description": "A guide to modern search engine architecture",
          "title": "Building a search engine",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "2",
        "_score": 128.11737,
        "_source": {
          "popularity": 300,
          "description": "Learn about search engine basics",
          "title": "Introduction to search",
          "category": "tutorial"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "3",
        "_score": 114.16463,
        "_source": {
          "popularity": 80,
          "description": "How to optimize your search queries",
          "title": "Database engine tuning",
          "category": "guide"
        }
      },
      {
        "_index": "tech-articles",
        "_id": "5",
        "_score": 45.0,
        "_source": {
          "popularity": 45,
          "description": "Seasoning and cleaning tips",
          "title": "Caring for cast iron pans",
          "category": "guide"
        }
      }
    ]
  }
}
```
</details>

當您使用包含 `should` 子句的 `bool` 查詢取代 `hybrid` 查詢時，不會套用搜尋管線的正規化與組合處理器。相符子查詢的分數會如同任何布林查詢一樣相加，接著再將 `function_score` 函式套用至組合分數。
{: .note}
