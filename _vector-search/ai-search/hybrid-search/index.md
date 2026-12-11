---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "混合搜尋"
parent: AI search
has_children: true
nav_order: 40
redirect_from:
   - /search-plugins/hybrid-search/
   - /vector-search/ai-search/hybrid-search/
---

# 混合搜尋
**2.11 版推出**
{: .label .label-purple }

混合搜尋結合關鍵字搜尋與語意搜尋，以提升搜尋相關性。OpenSearch 會執行 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)的每個查詢子句，將結果正規化，再合併為單一排名。

## 選擇合併方法

OpenSearch 會使用下表所列的其中一種方法來合併查詢子句的結果。

方法 | 說明 | 適用時機
:--- | :--- | :---
以分數為基礎 | 將各查詢子句的分數轉換為共同尺度後再合併，並保留文件之間的差距。 | 兩份文件分數之間的差異包含最終排名必須反映的資訊，或您需要透過正規化技術、合併技術與分數界限進行細部控制。
以排名為基礎 | 使用[倒數排名融合 (RRF)]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)，依據文件在各查詢子句結果中的位置合併文件，並忽略分數本身。 | 您需要一種不必先評估查詢子句如何為文件評分即可運作的組態。

若要使用您自己的資料與判斷清單比較這兩種方法，請參閱[最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)。

## 搜尋管線與融合模式

混合查詢必須指定如何正規化與合併查詢子句的分數。您可以在下列其中一處設定任一種方法：

- [搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)：以分數為基礎的合併需包含[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)，以排名為基礎的合併則需包含[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)。管線會將相同的組態套用至每個使用該管線的請求。
- `hybrid` 查詢本身：加入 `fusion` 物件。此方法稱為融合模式，支援相同的技術，且不需要搜尋管線。如需更多資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

### 在搜尋管線與融合模式之間做選擇

在下列情況下，建議使用融合模式：

- 您希望執行混合搜尋，而不必建立與維護搜尋管線。正規化與合併組態是每個請求的一部分，因此對同一索引的不同請求可以使用不同的技術。
- 您希望候選項目的選取不受分片數量影響。使用搜尋管線時，每個子查詢會從每個分片提供其排名最前的結果，因此候選項目集合會隨著分片數量增加。在融合模式中，每個子查詢會從所有分片中提供排名最前的 `window_size` 個結果，因此無論文件如何分布，候選項目集合都相同。如需更多資訊，請參閱[候選視窗大小]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#candidate-window-size)。
- 您需要將混合查詢巢狀置於其他查詢中，例如 `bool` 或 `dis_max` 查詢，或對合併後的結果套用 `rescore`。如需更多資訊，請參閱[巢狀混合查詢]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#nesting-a-hybrid-query)與[重新評分]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#rescoring)。

在下列情況下，建議使用搜尋管線：

- 您希望在單一位置管理正規化與合併組態，並將其套用至每個使用該管線的請求。
- 您需要 `lower_bounds` 與 `upper_bounds` 正規化參數。
- 您需要的分頁深度超過融合模式[視窗大小限制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#window-size-limits)所允許的範圍。

如需融合模式不支援的功能，請參閱[限制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#limitations)。

## 設定混合搜尋

下表說明如何設定每種合併方法。

方法 | 搜尋管線 | 融合模式
:--- | :--- | :---
以分數為基礎 | 使用正規化處理器。如需範例，請參閱[使用搜尋管線設定以分數為基礎的混合搜尋](#configuring-score-based-hybrid-search-using-a-search-pipeline)。 | 將正規化技術設定為 `min_max`、`l2` 或 `z_score`。如需範例，請先完成[使用融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-fusion-mode)中的設定，再參閱[使用以分數為基礎的合併]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-score-based-combination)。
以排名為基礎 | 使用分數排名處理器。如需範例，請參閱[倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/#example-combining-keyword-and-vector-results)。 | 將正規化與合併技術設定為 `rrf`。如需範例，請先完成[使用融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-fusion-mode)中的設定，再參閱[使用以排名為基礎的合併]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-rank-based-combination)。

## 使用搜尋管線設定以分數為基礎的混合搜尋

下列範例使用包含正規化處理器的搜尋管線來設定混合搜尋。

**先決條件**<br>
若要依照此範例操作，您必須設定文字嵌入模型。如需更多資訊，請參閱[選擇模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/#choosing-a-model)。如果您已產生文字嵌入，請直接跳至[步驟 3](#step-3-configure-a-search-pipeline)。
{: .note}

若要設定混合搜尋，請依照下列步驟操作：

1. [建立資料匯入管線](#step-1-create-an-ingest-pipeline)。
1. [建立用於匯入的索引](#step-2-create-an-index-for-ingestion)。
1. [設定搜尋管線](#step-3-configure-a-search-pipeline)。
1. [將文件匯入索引](#step-4-ingest-documents-into-the-index)。
1. [使用混合搜尋來搜尋索引](#step-5-search-the-index-using-hybrid-search)。

### 步驟 1：建立資料匯入管線

若要產生向量嵌入，請建立包含 [`text_embedding` 處理器]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/processors/text-embedding/)的[資料匯入管線]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)，此處理器會將文件欄位中的文字轉換為向量嵌入。處理器的 `field_map` 決定要從哪些輸入欄位產生向量嵌入，以及要將嵌入儲存在哪些輸出欄位中。

下列範例請求會建立一個資料匯入管線，將 `passage_text` 中的文字轉換為文字嵌入，並將嵌入儲存在 `passage_embedding` 中。請將模型 ID 替換為您的文字嵌入模型 ID：

```json
PUT /_ingest/pipeline/nlp-ingest-pipeline
{
  "description": "A text embedding pipeline",
  "processors": [
    {
      "text_embedding": {
        "model_id": "bQ1J8ooBpBj3wT4HVUsb",
        "field_map": {
          "passage_text": "passage_embedding"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 步驟 2：建立用於匯入的索引

若要使用管線中定義的文字嵌入處理器，請建立向量索引，並將上一個步驟建立的管線設為預設資料匯入管線。請將 `field_map` 中定義的欄位對應為正確的類型。在此範例中，請將 `passage_embedding` 欄位對應為 `knn_vector`，並設定與模型嵌入維度相符的 `dimension`；再將 `passage_text` 欄位對應為 `text`。

下列範例請求會建立一個向量索引，並以該資料匯入管線作為預設管線。`dimension` 為 `768`，與 `huggingface/sentence-transformers/msmarco-distilbert-base-tas-b` 模型相符：

```json
PUT /my-nlp-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nlp-ingest-pipeline"
  },
  "mappings": {
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "method": {
          "engine": "lucene",
          "space_type": "l2",
          "name": "hnsw",
          "parameters": {}
        }
      },
      "passage_text": {
        "type": "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需建立向量索引及使用支援方法的詳細資訊，請參閱[建立向量索引]({{site.url}}{{site.baseurl}}/vector-search/creating-vector-index/)。

### 步驟 3：設定搜尋管線

若要設定包含[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)的搜尋管線，請傳送下列請求。此處理器使用 `min_max` 技術將分數正規化，並使用 `arithmetic_mean` 技術合併分數。`weights` 陣列會依各查詢子句在 `hybrid` 查詢中出現的順序，為每個子句指派權重。權重總和必須為 `1.0`：

```json
PUT /_search/pipeline/nlp-search-pipeline
{
  "description": "Post processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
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
    }
  ]
}
```
{% include copy-curl.html %}

管線的權重會套用至所有使用該管線的請求。若要針對特定請求使用不同的權重而不變更管線，請在 `hybrid` 查詢本身中指定 `weights` 陣列。如需詳細資訊，請參閱[為子查詢加權]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)。

### 步驟 4：將文件匯入索引

若要將文件匯入上一個步驟建立的索引，請傳送下列請求：

```json
PUT /my-nlp-index/_doc/1
{
  "passage_text": "Hello world",
  "id": "s1"
}
```
{% include copy-curl.html %}

```json
PUT /my-nlp-index/_doc/2
{
  "passage_text": "Hi planet",
  "id": "s2"
}
```
{% include copy-curl.html %}

在文件匯入索引之前，資料匯入管線會對文件執行 `text_embedding` 處理器，為 `passage_text` 欄位產生文字嵌入。已編製索引的文件包含 `passage_text` 欄位（內含原始文字）和 `passage_embedding` 欄位（內含向量嵌入）。

### 步驟 5：使用混合搜尋來搜尋索引

若要對索引執行混合搜尋，請使用 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)，此查詢會合併關鍵字搜尋與語意搜尋的結果。

下列範例請求合併了 `match` 查詢與 `neural` 查詢，並在 `search_pipeline` 查詢參數中指定步驟 3 建立的搜尋管線：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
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

回應包含相符的文件：

```json
{
  "took" : 154,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : 1.0,
    "hits" : [
      {
        "_index" : "my-nlp-index",
        "_id" : "2",
        "_score" : 1.0,
        "_source" : {
          "passage_text" : "Hi planet",
          "id" : "s2"
        }
      },
      {
        "_index" : "my-nlp-index",
        "_id" : "1",
        "_score" : 0.3007,
        "_source" : {
          "passage_text" : "Hello world",
          "id" : "s1"
        }
      }
    ]
  }
}
```

您也可以將此搜尋管線設為 `my-nlp-index` 索引的預設搜尋管線。如需詳細資訊，請參閱[預設搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/using-search-pipeline/#default-search-pipeline)。

混合查詢的查詢子句不一定要包含語意查詢。下列範例請求合併了 `match` 查詢與 `term` 查詢，並使用相同的搜尋管線：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "passage_text": "hello"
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

回應包含相符的文件：

```json
{
  "took" : 5,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : 0.7,
    "hits" : [
      {
        "_index" : "my-nlp-index",
        "_id" : "2",
        "_score" : 0.7,
        "_source" : {
          "passage_text" : "Hi planet",
          "id" : "s2"
        }
      },
      {
        "_index" : "my-nlp-index",
        "_id" : "1",
        "_score" : 0.3,
        "_source" : {
          "passage_text" : "Hello world",
          "id" : "s1"
        }
      }
    ]
  }
}
```

若要在單一步驟中建立資料匯入管線、索引和搜尋管線，請使用[混合搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#hybrid-search)。
{: .tip}

## 篩選資料

混合搜尋支援下列篩選方式：

- 預先篩選（pre-filtering）會在文件計分之前移除文件。若要使用預先篩選，請在 `hybrid` 查詢中新增頂層 `filter`。這是篩選混合搜尋結果最常用的方式。如需詳細資訊，請參閱[使用預先篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pre-filtering/)。
- 後置篩選（post-filtering）會在所有計分完成後移除文件。若要使用後置篩選，請在搜尋請求中新增 `post_filter`。若您要搭配彙總進行多面向搜尋（faceted search），並希望多面向結果反映未經篩選的查詢，而只篩選顯示的命中結果，請使用此方式。如需詳細資訊，請參閱[使用後置篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/post-filtering/)。

## 後續步驟

- 若要了解如何建置 AI 搜尋應用程式，請參閱[向量搜尋教學]({{site.url}}{{site.baseurl}}/tutorials/vector-search/)。 