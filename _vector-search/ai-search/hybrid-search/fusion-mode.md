---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "融合模式"
parent: Hybrid search
grand_parent: AI search
nav_order: 3
---

# 融合模式
**自 3.10 起導入**
{: .label .label-purple }

在融合模式（亦稱為查詢內融合）中，[混合查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)會在協調節點上將其子查詢分數正規化並合併。您在查詢本身內的 `fusion` 物件中設定正規化與合併技術，因此以融合模式執行的混合查詢不需要搜尋管線。

融合模式是執行相同混合查詢的另一種方式。其子查詢、正規化技術與合併技術，與[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)和[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)所支援的相同，且回應格式也相同。

關於如何在融合模式與搜尋管線之間選擇，請參閱[在搜尋管線與融合模式之間選擇]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#choosing-between-a-search-pipeline-and-fusion-mode)。

若要使用融合模式，叢集中的所有節點都必須執行 OpenSearch 3.10 或更新版本。
{: .important}

## 使用融合模式

本節的範例使用[使用搜尋管線設定以分數為基礎的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#configuring-score-based-hybrid-search-using-a-search-pipeline)中建立的索引。您不需要步驟 3 建立的搜尋管線。執行範例之前，請先完成該頁面的下列先決條件與步驟：

- 先決條件，其中說明文字嵌入模型，以及若您已經產生嵌入時該如何處理
- [步驟 1：建立資料匯入管線]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-1-create-an-ingest-pipeline)
- [步驟 2：建立供匯入使用的索引]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-2-create-an-index-for-ingestion)
- [步驟 4：將文件匯入索引]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-4-ingest-documents-into-the-index)

### 使用以分數為基礎的合併

下列範例以融合模式執行混合查詢。`fusion` 物件是空的，因此 OpenSearch 會套用預設技術，且請求未指定搜尋管線。`neural` 子句將 `k` 設為 `100`（預設視窗大小），使該子句能貢獻完整視窗的結果：

```json
GET /my-nlp-index/_search
{
  "_source": {
    "exclude": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "fusion": {},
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
              "k": 100
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

或者，您也可以明確設定每個選項。下列請求使用 `min_max` 正規化與 `arithmetic_mean` 合併，從每個子查詢最多考慮前 100 筆結果，並使用 `weights` 參數，將權重 `0.3` 指派給關鍵字子句、將 `0.7` 指派給語意子句：

```json
GET /my-nlp-index/_search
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
      "fusion": {
        "window_size": 100,
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      },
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
              "k": 100
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應的格式與[使用搜尋管線的混合查詢回應]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-5-search-the-index-using-hybrid-search)相同。

### 使用以排名為基礎的合併

若要使用倒數排名融合 (RRF) 合併結果，請將正規化與合併技術都設為 `rrf`。您也可以選擇設定排名常數。下列請求將排名常數設為 `60`，也就是預設值：

```json
GET /my-nlp-index/_search
{
  "_source": {
    "exclude": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "fusion": {
        "normalization": {
          "technique": "rrf",
          "parameters": {
            "rank_constant": 60
          }
        },
        "combination": {
          "technique": "rrf"
        }
      },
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
              "k": 100
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應的格式與[使用搜尋管線的混合查詢回應]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-5-search-the-index-using-hybrid-search)相同。

## 從搜尋管線讀取組態

如果您已有包含正規化處理器或分數排名處理器的搜尋管線，可以將 `source` 設為 `pipeline`，以融合模式執行查詢並重複使用該管線的組態（包括其權重）。下列範例使用[設定混合搜尋的步驟 3]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#step-3-configure-a-search-pipeline)中建立的 `nlp-search-pipeline`：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "query": {
    "hybrid": {
      "fusion": {
        "source": "pipeline"
      },
      "queries": [
        {
          "match": {
            "passage_text": {
              "query": "Hi world"
            }
          }
        },
        {
          "term": {
            "passage_text": {
              "value": "planet"
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

OpenSearch 會使用 `search_pipeline` 查詢參數中指定的管線；若請求未指定，則使用索引的[預設搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/using-search-pipeline/#default-search-pipeline)。該管線必須包含正規化處理器或分數排名處理器，且其正規化處理器不能使用 `lower_bounds` 或 `upper_bounds`。您也可以將 `"fusion": "pipeline"` 寫成 `"fusion": {"source": "pipeline"}` 的簡寫。

若要在單一請求中使用管線的技術但採用不同權重，請參閱[覆寫管線的權重](#overriding-the-pipelines-weights)。

## 融合參數

`fusion` 物件接受下列參數。所有參數皆為選用。空的 `fusion` 物件會使用預設值。

參數 | 資料類型 | 說明
:--- | :--- | :---
`normalization` | 物件 | 分數正規化組態。關於此物件包含的欄位，請參閱[正規化欄位](#normalization-fields)。
`combination` | 物件 | 分數組合組態。關於此物件包含的欄位，請參閱[組合欄位](#combination-fields)。
`window_size` | 整數 | 每個子查詢對融合所貢獻的結果數量。必須大於 `0`，且落在[視窗大小限制](#window-size-limits)內。預設為 `100`。如需詳細資訊，請參閱[候選視窗大小](#candidate-window-size)。
`source` | 字串 | 設為 `pipeline`，即可從搜尋管線讀取正規化與組合組態。不能與 `normalization` 或 `combination` 併用。如需詳細資訊，請參閱[從搜尋管線讀取組態](#reading-the-configuration-from-a-search-pipeline)。

### 正規化欄位

`normalization` 物件包含下列欄位。所有欄位皆為選用。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`technique` | 字串 | 正規化分數的技術。有效值為 `min_max`、`l2`、`z_score` 與 `rrf`。預設為 `min_max`。
`parameters` | 物件 | 當 `technique` 為 `rrf` 時，可包含 `rank_constant`，其為範圍從 `1` 到 `10000` 的整數（預設為 `60`）。融合模式不支援 `lower_bounds` 與 `upper_bounds` 參數。

### 組合欄位

`combination` 物件包含下列欄位。所有欄位皆為選用。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`technique` | 字串 | 組合分數的技術。有效值為 `arithmetic_mean`、`geometric_mean`、`harmonic_mean` 與 `rrf`。預設為 `arithmetic_mean`。若正規化技術為 `z_score`，組合技術必須為 `arithmetic_mean`。若要使用倒數排名融合（RRF），請將正規化與組合技術都設為 `rrf`。
`parameters` | 物件 | 包含選用的 `weights` 陣列，可替代 `hybrid` 查詢的 `weights` 參數。如需詳細資訊，請參閱[為子查詢設定權重](#weighting-subqueries)。
`rank_constant` | 整數 | RRF 排名常數，在 `combination` 物件中指定，方式與 [分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)相同。可替代 `normalization.parameters.rank_constant`；請只在其中一個位置指定。有效值的範圍從 `1` 到 `10000`。預設為 `60`。

關於各項技術的說明與選擇指引，請參閱[正規化技術]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/#normalization-techniques)與[倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)。

## 為子查詢設定權重

預設情況下，每個子查詢對組合分數的貢獻相等。若要為子查詢設定不同權重，請在 `hybrid` 查詢中加入 `weights` 陣列，其中包含每個子查詢的一個權重，順序與 `queries` 陣列相同。如需範例，請參閱[使用以分數為基礎的組合](#using-score-based-combination)中的第二個請求。如需有效值，請參閱混合查詢文件中的[為子查詢設定權重]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)。

在融合模式中，您也可以改為在 `fusion` 物件內的 `combination.parameters.weights` 指定權重。兩種形式效果相同。我們建議使用 `hybrid` 查詢的 `weights` 參數，因為相同語法也適用於使用搜尋管線的查詢。請指定其中一種形式：同時包含兩者的查詢會遭到拒絕，即使值相同也一樣。下列 `fusion` 物件的效果與[使用以分數為基礎的組合](#using-score-based-combination)中的第二個請求相同：

```json
"fusion": {
  "window_size": 100,
  "normalization": {
    "technique": "min_max"
  },
  "combination": {
    "technique": "arithmetic_mean",
    "parameters": {
      "weights": [
        0.3,
        0.7
      ]
    }
  }
}
```
{% include copy.html %}

OpenSearch 會拒絕直接放在 `fusion` 物件中的 `weights` 鍵。請在 `hybrid` 查詢中指定 `weights`。

### 覆寫管線的權重

若要使用搜尋管線的技術，並為該請求選擇權重，請將 `weights` 參數加入 `hybrid` 查詢，並將 `source` 設為 `pipeline`。下列範例使用 `"fusion": "pipeline"` 簡寫，並將子查詢的權重分別設為 `0.3` 與 `0.7`：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "query": {
    "hybrid": {
      "weights": [
        0.3,
        0.7
      ],
      "fusion": "pipeline",
      "queries": [
        {
          "match": {
            "passage_text": {
              "query": "Hi world"
            }
          }
        },
        {
          "term": {
            "passage_text": {
              "value": "planet"
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

請求的權重只會在此請求中取代管線的權重。

## 候選視窗大小

`window_size` 參數控制每個子查詢對融合所貢獻的結果數量。OpenSearch 會跨所有分片，為每個子查詢收集最多 `window_size` 筆結果，加以正規化並組合，再從組合後的排名傳回所請求的頁面。預設為 `100`。

較大的視窗可以改善組合排名，但也會增加每個請求所需的工作。

`knn` 或 `neural` 子查詢從每個分片或分段最多傳回 `k` 筆結果，不論 `window_size` 為何。未指定 `k` 的 `neural` 子查詢會使用預設值 `10`。若要讓向量子查詢填滿視窗，請將 `k` 至少設為 `window_size`。如需詳細資訊，請參閱[傳回的結果數量]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/approximate-knn/#the-number-of-returned-results)。

對於頂層混合查詢，當結果依 `_score` 排序時（此為預設），查詢傳回的文件數最多為視窗所包含的數量。起始位置超出視窗結尾的頁面為空。若要分頁到更後面，請提高 `window_size`。

### 將結果分頁

在融合模式中，您可以使用 `from` 與 `size` 將結果分頁，而不必指定 `pagination_depth`。若您指定 `pagination_depth` 但未指定 `window_size`，視窗會設為 `pagination_depth` 或 `100` 中較大者。若您指定 `window_size`，則由它決定視窗，`pagination_depth` 沒有作用。如需詳細資訊，請參閱[將混合查詢結果分頁]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pagination/)。

### 視窗大小限制

視窗不得超過下列任一限制：

- [`index.max_result_window`]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/) 設定（預設為 `10000`）。當請求以多個索引為目標時，採用其中的最低值。
- 比 `indices.query.bool.max_clause_count` 設定少 1。若使用預設值 `1024`，最大視窗為 `1023`。

這些限制適用於 `window_size`；若未設定 `window_size`，也適用於 `pagination_depth`。

若您未設定 `window_size`，且某一限制低於預設視窗 `100`，OpenSearch 會使用較低的值，並傳回指名該設定的 `Warning` 標頭。例如，若請求的目標是 `logs-*`，且其中一個相符的索引將 `index.max_result_window` 設為 `10`，則整個請求的視窗為 `10`。
{: .note}

## 巢狀混合查詢

使用搜尋管線的混合查詢必須是最上層查詢。融合模式 (fusion mode) 的混合查詢可以巢狀放在 `bool` 查詢、`dis_max` 查詢，或另一個指定 `fusion` 的混合查詢內。

融合模式的混合查詢必須位於請求的 `query` 物件中。它不能用於其他位置，例如 `post_filter` 或 `highlight_query`。若要以相同子句進行篩選或醒目提示，請使用 `bool` 查詢，並將子查詢作為 `should` 子句。

當融合模式的混合查詢巢狀於 `bool` 查詢時，OpenSearch 會先選取候選視窗，再套用外層 `bool` 查詢的其他子句，因此外層查詢中的 `must` 或 `filter` 子句可能從視窗中移除文件。對結果的影響取決於 OpenSearch 是否再次執行子查詢；預設會再次執行，以便計算符合項目總數：

- 若 OpenSearch 再次執行子查詢，結果可以包含視窗外的文件。混合查詢對這些文件貢獻的分數為 `0`。
- 否則，結果只包含視窗中符合外層查詢的文件，且文件數可能少於所請求的數量。

若要限制子查詢擷取的文件，請使用混合查詢本身的 `filter` 參數。

## 重新評分

您可以在融合模式的混合查詢中使用 [`rescore`]({{site.url}}{{site.baseurl}}/query-dsl/rescore/) 參數。重新評分查詢會在正規化與合併之後，套用到合併排名最前面的文件，作法與標準查詢相同。

下列範例會執行融合模式的混合查詢，並使用 `match_phrase` 重新評分查詢，提高包含精確片語「search engine」的文件排名：

```json
GET /my-index/_search
{
  "query": {
    "hybrid": {
      "fusion": {},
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

在融合模式中使用重新評分時，請注意下列事項：

- 重新評分可以重新排列候選視窗中的文件，但無法加入視窗外的文件。若要讓更多文件符合資格，請提高 `fusion.window_size`。
- `rescore.window_size` 參數（預設為 `10`）是每個分片重新評分的文件數，從合併排名的最前面開始計算。若要重新評分候選視窗中的每份文件，請將它設為至少 `fusion.window_size`。
- 合併分數位於正規化尺度上（例如 `min_max` 為 0--1），但重新評分查詢的分數未經正規化，而且可能大得多。請使用 `query_weight` 與 `rescore_query_weight` 控制重新評分對排名的影響程度。
- 混合查詢必須是最上層的 `query`，且不能巢狀於另一個查詢內。

## 限制

融合模式的混合查詢不支援下列功能：

- `lower_bounds` 與 `upper_bounds` 正規化參數。若要使用分數界限，請在搜尋管線中設定正規化，並省略 `fusion` 物件。
- `scroll` 請求。若要對大型結果集分頁，請使用[時間點 (Point in Time)]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/)。
- `terminate_after` 參數。
- `indices_boost` 參數。若要為子查詢加權，請參閱[為子查詢加權](#weighting-subqueries)。
- 設為 `_none_` 的 `stored_fields` 參數。若要省略已儲存的欄位，請指定空陣列（`"stored_fields": []`）。
- 在搜尋請求中定義的[衍生欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/derived/)。
- 跨叢集搜尋。

## 效能考量

下列功能在融合模式中受到支援，但需要 OpenSearch 在每個分片上再次執行子查詢，因而增加延遲：

- 計算超出視窗的符合項目總數。預設情況下，OpenSearch 會計算符合文件，上限為 `track_total_hits` 閾值（預設為 `10000`），因此需要第二次執行。對於最上層混合查詢，若其中一個子查詢符合的文件數超過閾值，OpenSearch 可以略過第二次執行。將 `track_total_hits` 設為 `true` 一律需要第二次執行。
- 依 `_score` 以外的任何欄位排序，包括 `_score` 之後的決勝條件。如需詳細資訊，請參閱[搭配混合查詢使用排序]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/sorting/)。
- 使用 `inner_hits` 的[摺疊結果]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/collapse/)。不使用 `inner_hits` 的摺疊只在計算符合項目總數時需要第二次執行，因此將 `track_total_hits` 設為 `false` 即可避免。
- [彙總]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/aggregations/)，其計算範圍是所有符合的文件，不只是候選視窗。
- 醒目提示。

關鍵字子查詢增加的延遲通常很小。對於 `knn` 或 `neural` 子查詢，可能包含在每個分片上額外進行一次向量搜尋。當融合模式的混合查詢巢狀於另一個混合查詢內時，增加的延遲也可能包含對巢狀查詢中每個 `neural` 子查詢再進行一次模型推論。

若要降低延遲，請使用下列選項：

- 若您不需要符合項目總數，請將 `track_total_hits` 設為 `false`。
- 若您只需要知道是否還有比頁面所顯示更多的結果，請將 `track_total_hits` 設為不大於 `window_size` 的值。
- 只有在需要時，才請求排序、使用 `inner_hits` 的摺疊、彙總與醒目提示。

若要判斷請求是否再次執行了子查詢，請搭配 `"profile": true` 執行。在回應的 `profile` 區段中，協調節點項目包含一個 `FusedHybridQuery` 節點。在其 `debug` 區段中，若子查詢再次執行，`tail_built` 為 `true`，而 `legs` 會列出每個子查詢所花費的時間。

## 停用融合模式

融合模式預設為啟用。若要停用，請將 `plugins.neural_search.hybrid.fusion.enabled` 叢集設定設為 `false`。此設定為動態設定，因此您可以在不重新啟動節點的情況下變更它。如需詳細資訊，請參閱 [Neural Search 外掛程式設定]({{site.url}}{{site.baseurl}}/vector-search/settings/#neural-search-plugin-settings)。

停用融合模式後，混合查詢必須使用搜尋管線。若要將融合模式查詢轉換為使用搜尋管線，請移除 `fusion` 物件，並指定包含正規化處理器或分數排名處理器的搜尋管線。如需範例，請參閱[使用搜尋管線設定以分數為基礎的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/index/#configuring-score-based-hybrid-search-using-a-search-pipeline)。

## 相關設定

`plugins.neural_search.hybrid.fusion.max_leg_searches` 設定會限制單一請求中，所有融合模式混合查詢的子查詢總數。它只適用於包含巢狀或多個融合模式混合查詢的請求。關於此設定與 `plugins.neural_search.hybrid.fusion.fast_path_fetch_budget` 設定，請參閱 [Neural Search 外掛程式設定]({{site.url}}{{site.baseurl}}/vector-search/settings/#neural-search-plugin-settings)。
