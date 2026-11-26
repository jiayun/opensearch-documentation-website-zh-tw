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

混合搜尋結合關鍵字搜尋與語意搜尋，以提升搜尋相關性。OpenSearch 會執行 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/) 的每個查詢子句，將結果正規化，再合併為單一排名。

## 選擇合併方法

OpenSearch 會使用下表所列的其中一種方法，合併查詢子句的結果。

方法 | 說明 | 選擇時機
:--- | :--- | :---
以分數為基礎 | 將每個查詢子句的分數轉換為共同尺度後再合併，並保留文件之間的差距。 | 兩份文件分數之間的差異包含最終排名必須反映的資訊，或您需要透過正規化技術、合併技術與分數界限進行精細控制。
以排名為基礎 | 使用[倒數排名融合 (RRF)]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)，依照文件在每個查詢子句結果中的位置合併文件，並忽略分數本身。 | 您希望組態不需要先衡量查詢子句如何為文件評分即可運作。

若要在您自己的資料與判斷清單上比較這兩種方法，請參閱[最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)。

## 搜尋管線與融合模式

您可以在下列其中一處設定任一方法：

- 包含用於以分數為基礎之合併的[正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)，或用於以排名為基礎之合併的[分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/) 的[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)。管線會將相同組態套用至使用它的每個請求。
- `hybrid` 查詢本身，方法是新增 `fusion` 物件。此方法稱為融合模式，支援相同的技術，且不需要搜尋管線。如需詳細資訊，請參閱[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)。

### 在搜尋管線與融合模式之間選擇

請考慮在下列情況使用融合模式：

- 您希望執行混合搜尋，而不建立與維護搜尋管線。正規化與合併組態是每個請求的一部分，因此對相同索引的不同請求可以使用不同技術。
- 您希望候選項目選取不依賴分片數量。使用搜尋管線時，每個子查詢會從每個分片貢獻其排名最前的結果，因此候選項目集合會隨分片數量增加。在融合模式中，每個子查詢會跨所有分片貢獻其排名最前的 `window_size` 筆結果，因此無論文件如何分布，候選項目集合都相同。如需詳細資訊，請參閱[候選視窗大小]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#candidate-window-size)。
- 您需要將混合查詢巢狀置於另一個查詢內，例如 `bool` 或 `dis_max` 查詢，或對合併結果套用 `rescore`。如需詳細資訊，請參閱[巢狀混合查詢]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#nesting-a-hybrid-query) 與[重新評分]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#rescoring)。

請考慮在下列情況使用搜尋管線：

- 您希望在一處管理正規化與合併組態，並將其套用至使用該管線的每個請求。
- 您需要 `lower_bounds` 與 `upper_bounds` 正規化參數。
- 您需要分頁的深度超過融合模式[視窗大小限制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#window-size-limits)所允許的範圍。

關於融合模式不支援的功能，請參閱[限制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#limitations)。

## 設定混合搜尋

下表說明如何設定每種合併方法。

方法 | 搜尋管線 | 融合模式
:--- | :--- | :---
以分數為基礎 | 使用正規化處理器。如需範例，請參閱[使用搜尋管線設定以分數為基礎的混合搜尋](#configuring-score-based-hybrid-search-using-a-search-pipeline)。 | 將正規化技術設為 `min_max`、`l2` 或 `z_score`。如需範例，請先完成[使用融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-fusion-mode)中的設定，再參閱[使用以分數為基礎的合併]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-score-based-combination)。
以排名為基礎 | 使用分數排名處理器。如需範例，請參閱[倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/#example-combining-keyword-and-vector-results)。 | 將正規化與合併技術設為 `rrf`。如需範例，請先完成[使用融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-fusion-mode)中的設定，再參閱[使用以排名為基礎的合併]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#using-rank-based-combination)。

## 使用搜尋管線設定以分數為基礎的混合搜尋

下列範例使用包含正規化處理器的搜尋管線來設定混合搜尋。

**先決條件**<br>
若要依照此範例操作，您必須設定文字嵌入模型。如需詳細資訊，請參閱[選擇模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/#choosing-a-model)。如果您已產生文字嵌入，請跳至[步驟 3](#step-3-configure-a-search-pipeline)。
{: .note}

若要設定混合搜尋，請依照下列步驟操作：

1. [建立資料匯入管線](#step-1-create-an-ingest-pipeline)。
1. [建立用於匯入的索引](#step-2-create-an-index-for-ingestion)。
1. [設定搜尋管線](#step-3-configure-a-search-pipeline)。
1. [將文件匯入索引](#step-4-ingest-documents-into-the-index)。
1. [使用混合搜尋來搜尋索引](#step-5-search-the-index-using-hybrid-search)。

### 步驟 1：建立資料匯入管線

若要產生向量嵌入，您需要建立包含 [`text_embedding` 處理器]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/processors/text-embedding/) 的[資料匯入管線]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)，此處理器會將文件欄位中的文字轉換為向量嵌入。處理器的 `field_map` 會決定用來產生向量嵌入的輸入欄位，以及用來儲存嵌入的輸出欄位。

下列範例請求會建立資料匯入管線，將 `passage_text` 的文字轉換為文字嵌入，並將嵌入儲存在 `passage_embedding`：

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

為了使用管線中定義的文字嵌入處理器，請建立向量索引，並將上一步建立的管線加入為預設管線。請確認 `field_map` 中定義的欄位已對應為正確的類型。延續此範例，`passage_embedding` 欄位必須對應為 k-NN 向量，且維度須與模型維度相符。同樣地，`passage_text` 欄位應對應為 `text`。

以下範例請求會建立已設定預設資料匯入管線的向量索引：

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

如需建立向量索引及使用支援方法的詳細資訊，請參閱[建立向量索引]({{site.url}}{{site.baseurl}}/search-plugins/knn/knn-index/)。


### 步驟 3：設定搜尋管線

若要設定包含 [`normalization-processor`]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/) 的搜尋管線，請使用以下請求。處理器中的正規化技術設為 `min_max`，組合技術設為 `arithmetic_mean`。`weights` 陣列會以小數百分比指定指派給每個查詢子句的權重：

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

管線的權重會套用至使用該管線的每個請求。若要在不變更管線的情況下，為特定請求使用不同的權重，請在 `hybrid` 查詢本身指定 `weights` 陣列。如需詳細資訊，請參閱[子查詢加權]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)。

### 步驟 4：將文件匯入索引

若要將文件匯入上一步建立的索引，請傳送以下請求：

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

在文件匯入索引之前，資料匯入管線會對文件執行 `text_embedding` 處理器，為 `passage_text` 欄位產生文字嵌入。已編製索引的文件包含 `passage_text` 欄位（含原始文字）以及 `passage_embedding` 欄位（含向量嵌入）。 

### 步驟 5：使用混合搜尋來搜尋索引

若要對索引執行混合搜尋，請使用 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)，它會結合關鍵字搜尋與語意搜尋的結果。

#### 範例：結合 neural 查詢與 match 查詢

以下範例請求會結合兩個查詢子句---`neural` 查詢與 `match` 查詢。它會將上一步建立的搜尋管線指定為查詢參數：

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

或者，您可以為 `my-nlp-index` 索引設定預設搜尋管線。如需詳細資訊，請參閱[預設搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/using-search-pipeline/#default-search-pipeline)。

回應包含相符的文件：

```json
{
  "took" : 32,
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

#### 範例：結合 match 查詢與 term 查詢

以下範例請求會結合兩個查詢子句---`match` 查詢與 `term` 查詢。它會將上一步建立的搜尋管線指定為查詢參數：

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
      "queries": [
           {
             "match":{
                 "passage_text": "hello"
              }
           },
           {
             "term":{
              "passage_text":{
                 "value":"planet"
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
            "value": 2,
            "relation": "eq"
        },
        "max_score": 0.7,
        "hits": [
            {
                "_index": "my-nlp-index",
                "_id": "2",
                "_score": 0.7,
                "_source": {
                    "id": "s2",
                    "passage_text": "Hi planet"
                }
            },
            {
                "_index": "my-nlp-index",
                "_id": "1",
                "_score": 0.3,
                "_source": {
                    "id": "s1",
                    "passage_text": "Hello world"
                }
            }
        ]
    }
}
```

若要在一個步驟中建立資料匯入管線、索引與搜尋管線，您可以使用[混合搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#hybrid-search)。
{: .tip}

## 篩選資料

混合搜尋支援兩種篩選方式：

- **預先篩選**會在評分前移除文件。若要使用預先篩選，請在 `hybrid` 查詢中新增頂層 `filter`。這是篩選混合搜尋結果最常見的方式。如需詳細資訊，請參閱[使用預先篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pre-filtering/)
- **事後篩選**會在所有評分完成後移除文件。若要使用事後篩選，請在搜尋請求中新增 `post_filter`。當您希望面向反映未篩選的查詢，同時只篩選顯示的命中結果時，請將此方式用於搭配彙總的面向搜尋。如需詳細資訊，請參閱[使用事後篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/post-filtering/)。

## 後續步驟

- 探索我們的[教學]({{site.url}}{{site.baseurl}}/vector-search/tutorials/)，了解如何建置 AI 搜尋應用程式。 