---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "混合"
parent: Compound queries
nav_order: 70
---

# 混合查詢

您可以使用混合查詢，將多個查詢的相關性分數合併為特定文件的單一分數。混合查詢包含一個或多個查詢的清單，並在分片層級針對每個子查詢獨立計算文件分數。子查詢重寫會在協調節點層級執行，以避免重複計算。

若要正規化並合併子查詢分數，請將[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)附加至請求，或在查詢中加入 `fusion` 參數。如需詳細資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

## 範例

請依照[混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/)中的步驟，瞭解如何使用 `hybrid` 查詢。

如需完整範例，請參閱[語意與混合搜尋入門]({{site.url}}{{site.baseurl}}/ml-commons-plugin/semantic-search#tutorial)。

## 參數

下表列出 `hybrid` 查詢支援的所有頂層參數。

參數 | 說明
:--- | :---
`queries` | 用於比對文件的一個或多個查詢子句陣列。文件必須符合至少一個查詢子句，才會在結果中傳回。系統會套用[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)或指定 `fusion` 參數，將所有查詢子句的文件相關性分數合併為單一分數。查詢子句的數量上限為 5。必要。
`weights` | 在合併分數時用於為查詢子句加權的數值陣列，每個查詢子句對應一個權重，順序與 `queries` 陣列相同。每個權重都必須介於 0.0--1.0 範圍內，且權重總和必須為 `1.0`（容許誤差為 `0.01`）。同時適用於使用搜尋管線的查詢與融合模式下的查詢。選用。若未提供，所有查詢子句的權重皆相同。如需詳細資訊，請參閱[為子查詢加權](#weighting-subqueries)。
`filter` | 套用至混合查詢所有子查詢的篩選條件。此篩選條件必須是單一查詢物件。若要套用多個篩選條件，請將其組合在[布林查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/bool/)中。如需詳細資訊，請參閱[具備預先篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pre-filtering/)。
`pagination_depth` | 每個子查詢從各個分片傳回的搜尋結果數量上限。這會限制搜尋管線進行正規化與合併的文件集合，因此會影響可分頁的深度以及最終排序。有效值為 `1` 到 [`index.max_result_window`]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/) 值（預設為 10000）之間的整數。若 `from` 大於 `0` 則為必要；否則為選用。若未提供，每個子查詢從各個分片最多傳回 `size` 筆結果。如需詳細資訊，請參閱[將混合查詢結果分頁]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pagination/)。在融合模式下，無論 `from` 為何，此參數皆為選用；若在未指定 `fusion.window_size` 的情況下指定此參數，則會提高每個子查詢提供給融合處理的結果數量。如需詳細資訊，請參閱[候選視窗大小]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#candidate-window-size)。
`fusion` | 以融合模式執行查詢，在此模式下，OpenSearch 會在協調節點上正規化並合併子查詢分數。包含 `normalization`、`combination`、`window_size` 與 `source` 參數。指定 `fusion` 的混合查詢不需要搜尋管線。選用。如需詳細資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

### 為子查詢加權
**3.10 版新增**
{: .label .label-purple }

預設情況下，所有查詢子句對合併分數的比重皆相同。若要為其設定不同權重，請在頂層 `hybrid` 查詢中加入 `weights` 陣列，其中包含每個查詢子句對應的一個權重，順序與 `queries` 陣列相同。每個權重都必須介於 0.0--1.0 範圍內，且權重總和必須為 `1.0`。

如果查詢使用搜尋管線，該管線必須包含正規化處理器（normalization processor）或分數排名處理器（score ranker processor），且只有請求的 `query` 欄位中的頂層 `hybrid` 查詢可以指定 `weights`。請求中其他位置的 `hybrid` 查詢（例如在 `post_filter` 中）則無法指定。如果管線未包含這兩種處理器，請新增其中一種，或以融合模式執行查詢。

您可以在下列位置指定權重。

位置 | 效果
:--- | :---
`hybrid` 查詢中的 `weights`（建議） | 僅適用於此請求（無論是使用搜尋管線或處於融合模式）。會覆寫管線的權重。
管線的[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)或[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)中的 `combination.parameters.weights` | 適用於使用該管線的每個請求。
`fusion` 物件中的 `combination.parameters.weights` | 僅限融合模式。效果與 `hybrid` 查詢中的 `weights` 相同。請擇一指定，切勿同時指定兩者。

以下請求使用在[混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-3-configure-a-search-pipeline)中建立的搜尋管線，並將 `0.3` 的權重指派給 `match` 查詢，將 `0.7` 的權重指派給 `neural` 查詢：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "_source": {
    "exclude": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "weights": [
        0.3,
        0.7
      ],
      "queries": [
        {
          "match": {
            "passage_text": {
              "query": "Hi world"
            }
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "Hi world",
              "model_id": "bQ1J8ooBpBj3wT4HVUsb",
              "k": 5
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

這些權重套用至 `arithmetic_mean`、`geometric_mean`、`harmonic_mean` 與 `rrf` 合併技術的方式，與處理器本身的 `weights` 參數相同。如需融合模式範例，請參閱[為子查詢加權]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#weighting-subqueries)。

當 `explain` 設為 `true` 時，解釋內容會列出套用至 `arithmetic_mean`、`geometric_mean` 與 `harmonic_mean` 技術的權重。如需詳細資訊，請參閱[混合搜尋解釋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/explain/)。

### 為混合查詢重新計分
**2.18 版新增**
{: .label .label-purple }

您可以將 [`rescore`]({{site.url}}{{site.baseurl}}/query-dsl/rescore/) 參數與混合查詢搭配使用。重新計分與混合查詢的互動方式，取決於查詢是使用搜尋管線還是以融合模式執行。

對於標準查詢，每個分片會在查詢執行後對其前幾筆結果套用重新計分查詢，再由協調節點合併重新計分後的結果。對於使用搜尋管線的混合查詢，系統會在正規化與合併管線執行之前，於**分片層級**針對每個子查詢的結果**獨立**套用重新計分。對於處於[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#rescoring)的混合查詢，重新計分則會在正規化與合併之後套用至合併後的排名，與標準查詢相同。

搭配重新計分並使用搜尋管線的混合查詢，其處理順序如下：

1. 混合查詢中的每個子查詢在分片上執行，產生各自的結果集。
2. 重新計分查詢獨立套用至每個子查詢的結果。
3. 重新計分後的結果傳送至協調節點。
4. 搜尋管線（正規化處理器或分數排名處理器）將重新計分後的子查詢分數進行正規化並合併。

在對使用搜尋管線的混合查詢進行重新計分時，請注意下列事項：

- `window_size` 會個別套用至每個子查詢的結果，而非合併後的結果。
- 重新計分無法與明確排序搭配使用。如果您嘗試在混合搜尋中將排序與重新計分查詢結合，OpenSearch 會傳回錯誤。
- 重新計分相容於[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)與[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)支援的所有基於分數與基於排名的正規化及合併技術。

以下範例在結合兩個欄位關鍵字比對的混合搜尋中，使用 `match_phrase` 重新計分查詢來提升包含完整片語「search engine」的文件權重：

```json
POST /my-index/_search?search_pipeline=nlp-search-pipeline
{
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

回應中包含的文件分數會同時反映初始混合查詢比對結果與重新計分的權重提升：

```json
{
  "took": 30,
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
    "max_score": 0.95,
    "hits": [
      {
        "_index": "my-index",
        "_id": "1",
        "_score": 0.95,
        "_source": {
          "title": "Building a search engine",
          "description": "A guide to modern search engine architecture"
        }
      },
      {
        "_index": "my-index",
        "_id": "2",
        "_score": 0.67,
        "_source": {
          "title": "Introduction to search",
          "description": "Learn about search engine basics"
        }
      },
      {
        "_index": "my-index",
        "_id": "3",
        "_score": 0.42,
        "_source": {
          "title": "Database engine tuning",
          "description": "How to optimize your search queries"
        }
      }
    ]
  }
}
```

在此範例中，文件 1 的排名最高，因為重新計分 `match_phrase` 查詢提升了它的分數（其 `title` 欄位包含完整片語「search engine」）。文件 2 僅在 `description` 欄位中包含該片語，因此從 `title` 的片語比對中獲得較低的權重提升。文件 3 在不同欄位中符合個別詞彙「search」與「engine」，但並非完整片語，因此獲得的權重提升最小。由於重新計分查詢會在正規化之前於分片層級獨立套用至每個子查詢的結果，因此片語權重提升會影響最終的合併分數。

<!-- vale off -->
### 混合查詢的 min_score 支援
<!-- vale on -->

從 OpenSearch 3.5 開始，[`min_score`]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search/#request-body) 參數會在分數正規化與組合之後套用。此參數僅能在依 `_score` 排序或未明確指定排序順序時使用。若將 `min_score` 與任何其他排序條件搭配使用，請求將會產生錯誤。
{: .note}

從 OpenSearch 3.5 開始，您可以在超過 512 個分片的索引上使用混合查詢。OpenSearch 會自動停用批次縮減，以確保在所有分片之間正確執行分數正規化。這不需要進行任何設定。請注意，對於具有大量分片的索引，協調節點上的記憶體使用量可能會較高。`_msearch` 端點不支援自動處理批次縮減。若要在跨越大量分片時使用混合查詢執行多重搜尋請求，請改用搭配索引模式或別名的 `_search` 端點。
{: .note}

## 限制

混合查詢的設計是作為搜尋請求中的頂層查詢。它不能巢狀置於其他複合查詢或包裝查詢（例如 `function_score`、`constant_score`、`script_score` 或 `boosting`）之內。此限制同樣適用於多層巢狀結構，例如在 `bool` 查詢中包含 `function_score` 查詢，而後者本身又包含 `hybrid` 查詢。將混合查詢巢狀置於這些包裝查詢內，可能會產生執行階段錯誤，或在無預警的情況下略過正規化管線。在[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#nesting-a-hybrid-query)下，混合查詢可以巢狀置於 `bool` 查詢、`dis_max` 查詢，或另一個處於融合模式的混合查詢之內。

混合查詢使用專用的評分機制，與包裝查詢不相容。包裝查詢使用不同的內部評分器，會略過混合查詢針對各子查詢的分數收集，而這項收集機制是正規化與組合管線正常運作的必要條件。

若要將分數加權函式套用至混合搜尋結果，請將 `hybrid` 查詢替換為 `bool` 查詢，並將您的子查詢移至 `should` 子句中。此替代方案適用於所有支援混合查詢的 OpenSearch 版本。

例如，以下查詢不受支援：

```json
GET /my-index/_search?search_pipeline=my-pipeline
{
  "query": {
    "function_score": {
      "query": {
        "hybrid": {
          "queries": [
            {"match": {"title": "search terms"}},
            {"term": {"category": "books"}}
          ]
        }
      },
      "functions": [{"field_value_factor": {"field": "popularity"}}]
    }
  }
}
```

請改用以下等效查詢：

```json
GET /my-index/_search
{
  "query": {
    "function_score": {
      "query": {
        "bool": {
          "should": [
            {"match": {"title": "search terms"}},
            {"term": {"category": "books"}}
          ]
        }
      },
      "functions": [{"field_value_factor": {"field": "popularity"}}]
    }
  }
}
```
{% include copy-curl.html %}

當使用 `bool` 查詢（內含 `should` 子句）來取代 `hybrid` 查詢時，不會套用搜尋管線的正規化與組合處理器。相對地，來自子查詢的分數會使用標準布林評分（相符子句的總和）進行組合，接著再將 `function_score` 函式套用至組合後的分數。
{: .note}
