---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Neural
parent: AI and vector search queries
nav_order: 50
---

# Neural 查詢

在[向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/)中，使用 `neural` 查詢依文字、影像、視訊或音訊執行向量欄位搜尋。

## 請求本文欄位

在 `neural` 查詢中加入下列請求欄位：

```json
"neural": {
  "<vector_field>": {
    "query_text": "<query_text>",
    "query_image": "<image_binary>",
    "model_id": "<model_id>",
    "k": 100
  }
}
```

頂層的 `vector_field` 指定要對其執行搜尋查詢的向量或語意欄位。下表列出其他 neural 查詢欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- 
`query_text` | 字串 | 選用 | 用來產生向量嵌入的查詢文字。對於每個請求只接受一種輸入類型的模型（例如 Amazon Nova Multimodal Embeddings），您可以改為提供以 Base64 編碼的影像、視訊或音訊檔案。如需詳細資訊，請參閱[針對單一輸入模型使用視訊、音訊或影像進行搜尋](#searching-using-video-audio-or-images-for-single-input-models)。您必須至少指定一個 `query_text` 或 `query_image`。
`query_image` | 字串 | 選用 | 以 Base64 編碼的字串，對應用來產生向量嵌入的查詢影像。適用於在單一請求中同時嵌入文字和影像的模型，例如 Amazon Titan Multimodal Embeddings 或 Cohere 多模態嵌入模型。若使用 Amazon Nova Multimodal Embeddings，請使用 `query_text`。您必須至少指定一個 `query_text` 或 `query_image`。
`model_id` | 字串 | 若目標欄位為語意欄位，則為選用。若目標欄位為 `knn_vector` 欄位且未設定預設模型 ID，則為必要。如需詳細資訊，請參閱[在索引或欄位上設定預設模型]({{site.url}}{{site.baseurl}}/search-plugins/neural-text-search/#setting-a-default-model-on-an-index-or-field)。 | 用來從查詢文字產生向量嵌入的模型 ID。模型必須先在 OpenSearch 中部署才能使用。如需詳細資訊，請參閱[在 OpenSearch 中使用自訂模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)和 [AI 搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/index/)。不可與 `semantic_field_search_analyzer` 同時提供。
`k` | 整數 | 選用 | k-NN 搜尋傳回的結果數量。只能指定 `k`、`min_score` 或 `max_distance` 其中一個變數。若未指定任何變數，預設為 `k`，其值為 `10`。
`min_score` | 浮點數 | 選用 | 搜尋結果的最低分數閾值。只能指定 `k`、`min_score` 或 `max_distance` 其中一個變數。如需詳細資訊，請參閱[徑向搜尋]({{site.url}}{{site.baseurl}}/search-plugins/knn/radial-search-knn/)。
`max_distance` | 浮點數 | 選用 | 搜尋結果的最大距離閾值。只能指定 `k`、`min_score` 或 `max_distance` 其中一個變數。如需詳細資訊，請參閱[徑向搜尋]({{site.url}}{{site.baseurl}}/search-plugins/knn/radial-search-knn/)。
`filter` | 物件 | 選用 | 可用來減少納入考量之文件數量的查詢。如需篩選條件用法的詳細資訊，請參閱[使用篩選條件的向量搜尋]({{site.url}}{{site.baseurl}}/search-plugins/knn/filter-search-knn/)。
`method_parameters` | 物件 | 選用 | 用於微調搜尋的其他參數：<br>- `ef_search`（整數）：要檢查的向量數量（適用於 `hnsw` 方法）<br>- `nprobes`（整數）：要檢查的桶 (bucket) 數量（適用於 `ivf` 方法）。如需詳細資訊，請參閱[在查詢中指定方法參數]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/index/#specifying-method-parameters-in-the-query)。
`rescore` | 物件或布林值 | 選用 | 用於設定重新評分功能的參數：<br>- `oversample_factor`（浮點數）：控制在重新評分之前擷取多少候選向量。有效值範圍為 `[1.0, 100.0]`。對於 `in_memory` 模式（不重新評分）的欄位，預設值為 `false`；對於 `on_disk` 模式的欄位，預設值為 `enabled`（具有動態值）。在 `on_disk` 模式中，預設的 `oversample_factor` 由 `compression_level` 決定。如需詳細資訊，請參閱[壓縮層級表]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#rescoring-quantized-results-to-full-precision)。若要以預設的 `oversample_factor` 值 `1.0` 明確啟用重新評分，請將 `rescore` 設為 `true`。如需詳細資訊，請參閱[重新評分結果]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/index/#rescoring-results)。
`expand_nested_docs` | 布林值 | 選用 | 為 `true` 時，擷取每個父文件中所有巢狀欄位文件的分數。與巢狀查詢搭配使用。如需詳細資訊，請參閱[使用巢狀欄位的向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/nested-search-knn/)。
`semantic_field_search_analyzer` | 字串 | 選用 | 指定使用稀疏編碼模型時，用來將 `query_text` 斷詞的分析器。有效值為 `standard`、`bert-uncased` 和 `mbert-uncased`。不可與 `model_id` 同時使用。如需詳細資訊，請參閱[分析器]({{site.url}}{{site.baseurl}}/analyzers/supported-analyzers/)。
`query_tokens` | 詞元（字串）對權重（浮點數）的對應表 | 選用 | 以詞元及其權重形式表示的原始稀疏向量。用於直接輸入向量，作為 `query_text` 的替代方案。必須指定 `query_text` 或 `query_tokens` 其中之一。

#### 範例請求

下列範例顯示一個 `k` 值為 `100` 的搜尋，其篩選條件包含範圍查詢和詞彙查詢：

```json
GET /my-nlp-index/_search
{
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "Hi world",
        "query_image": "iVBORw0KGgoAAAAN...",
        "k": 100,
        "filter": {
          "bool": {
            "must": [
              {
                "range": {
                  "rating": {
                    "gte": 8,
                    "lte": 10
                  }
                }
              },
              {
                "term": {
                  "parking": "true"
                }
              }
            ]
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

下列搜尋查詢包含 `min_score` 為 `0.95` 的 k-NN 徑向搜尋，以及包含範圍查詢和詞彙查詢的篩選條件：

```json
GET /my-nlp-index/_search
{
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "Hi world",
        "query_image": "iVBORw0KGgoAAAAN...",
        "min_score": 0.95,
        "filter": {
          "bool": {
            "must": [
              {
                "range": {
                  "rating": {
                    "gte": 8,
                    "lte": 10
                  }
                }
              },
              {
                "term": {
                  "parking": "true"
                }
              }
            ]
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

下列搜尋查詢包含 `max_distance` 為 `10` 的 k-NN 徑向搜尋，以及包含範圍查詢和詞彙查詢的篩選條件：

```json
GET /my-nlp-index/_search
{
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "Hi world",
        "query_image": "iVBORw0KGgoAAAAN...",
        "max_distance": 10,
        "filter": {
          "bool": {
            "must": [
              {
                "range": {
                  "rating": {
                    "gte": 8,
                    "lte": 10
                  }
                }
              },
              {
                "term": {
                  "parking": "true"
                }
              }
            ]
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

下列範例顯示使用密集模型對 `semantic` 欄位進行搜尋。`semantic` 欄位會在其組態中儲存模型資訊。`neural` 查詢會自動從索引對應中 `semantic` 欄位的組態擷取 `model_id`，並重寫查詢以指向相應的嵌入欄位：

```json
GET /my-nlp-index/_search
{
  "query": {
    "neural": {
      "passage": {
        "query_text": "Hi world"
        "k": 100
      }
    }
  }
}
```
{% include copy-curl.html %}

下列範例顯示使用稀疏編碼模型對 `semantic` 欄位進行搜尋。此搜尋使用稀疏嵌入：

```json
GET /my-nlp-index/_search
{
  "query": {
    "neural": {
      "passage": {
        "query_tokens": {
          "worlds": 0.57605183
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱[語意欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/semantic/)。

## 針對單一輸入模型使用視訊、音訊或影像進行搜尋

部分多模態模型（例如 [Amazon Nova Multimodal Embeddings](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_nova_multimodal_model_blueprint.md)）每個請求只接受一種輸入類型，並為每種模態使用個別的連接器。若要搭配這類模型使用影像、視訊或音訊檔案進行搜尋，請在 `query_text` 欄位中提供以 Base64 編碼的檔案，並指定其連接器會處理該模態的模型。連接器的前處理函式會將 `query_text` 值作為媒體輸入傳送給模型。請勿搭配這些連接器使用 `query_image`：這些連接器只會讀取第一個輸入，因此 neural 查詢會忽略與 `query_text` 一起傳送的 `query_image` 值，而若 `query_image` 是唯一的輸入，查詢則會失敗。

下列範例使用以 Base64 編碼的視訊和 Nova Multimodal Embeddings 視訊嵌入模型，搜尋視訊嵌入欄位：

```json
GET /nova-multimodal-index/_search
{
  "query": {
    "neural": {
      "video_embedding": {
        "query_text": "AAAAHGZ0eXBtcDQy...",
        "model_id": "nV5fM6IBZzypD1MT5nfL",
        "k": 5
      }
    }
  }
}
```
{% include copy-curl.html %}

若要搜尋音訊，請在 `query_text` 中提供以 Base64 編碼的音訊檔案，並指定 Nova Multimodal Embeddings 音訊嵌入模型。如需完整範例，請參閱[使用 Amazon Nova Multimodal Embeddings 進行多模態搜尋]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/multimodal-search-nova/)。
