---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "自動產生稀疏向量嵌入"
parent: Neural sparse search
grand_parent: AI search
nav_order: 10
has_children: false
redirect_from:
  - /search-plugins/neural-sparse-with-pipelines/
---

# 自動產生稀疏向量嵌入

自動產生稀疏向量嵌入可讓神經稀疏搜尋的運作方式類似詞彙搜尋。若要利用這種封裝，請設定資料匯入管線，以便在匯入期間從文件文字建立並儲存稀疏向量嵌入。查詢時，輸入純文字，系統會自動將其轉換為向量嵌入以進行搜尋。

神經稀疏搜尋的運作方式如下：

- 匯入時，神經稀疏搜尋會使用稀疏編碼模型，從文字欄位產生稀疏向量嵌入。 

- 查詢時，神經稀疏搜尋會以下列兩種搜尋模式之一運作： 

    - **僅文件模式（預設）**：稀疏編碼模型會在匯入時從文件產生稀疏向量嵌入。查詢時，神經稀疏搜尋會將查詢文字斷詞，並從查閱表取得詞元權重。此方法可加快擷取速度，但搜尋相關性會略為下降。查詢時的斷詞可由下列元件執行：
      - **DL 模型分析器（預設）**：[DL 模型分析器]({{site.url}}{{site.baseurl}}/analyzers/supported-analyzers/dl-model-analyzers/)使用內建的 ML 模型。此方法可加快擷取速度，但搜尋相關性會略為下降。
      - **自訂斷詞器**：您可以使用 [Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/index/) 部署自訂斷詞器，以便將查詢文字斷詞。此方法提供更高的彈性，同時在整個神經稀疏搜尋實作中維持一致的斷詞。 

    - **雙編碼器模式**：稀疏編碼模型會同時從文件與查詢文字產生稀疏向量嵌入。此方法可提升搜尋相關性，但延遲會增加。 

建議您使用預設的僅文件模式搭配 DL 分析器，因為對大多數使用案例而言，此組合在效能與相關性之間取得最佳平衡。 
{: .tip}

搭配分析器的預設僅文件模式運作方式如下：

1. 匯入時：
   - 您已註冊的稀疏編碼模型會產生稀疏向量嵌入。
   - 這些嵌入會以詞元-權重配對的形式儲存在索引中。

2. 搜尋時：
   - 查詢文字會使用內建的 DL 模型分析器進行分析（該分析器使用對應的內建 ML 模型斷詞器）。
   - 詞元權重來自 OpenSearch 內建的預先計算查閱表。
   - 斷詞結果符合稀疏編碼模型的預期，因為兩者使用相同的斷詞方案。

因此，您必須在匯入時選擇並套用 ML 模型，但在搜尋時只需指定分析器（不必指定模型）。

## 稀疏編碼模型與分析器的相容性

下表列出可在僅文件模式中使用的所有模型。每個模型都搭配應在搜尋時使用的相容分析器。請依據您的語言需求（英文或多語）與效能需求來選擇。

| 模型                                                                    | 分析器        | BEIR 相關性 | MIRACL 相關性 | 模型參數 |
| ------------------------------------------------------------------------ | --------------- | -------------- | ---------------- | ---------------- |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v1`          | `bert-uncased`  | 0.490          | N/A              | 133M             |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-distill`  | `bert-uncased`  | 0.504          | N/A              | 67M              |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-mini`     | `bert-uncased`  | 0.497          | N/A              | 23M              |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill`  | `bert-uncased`  | 0.517          | N/A              | 67M              |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte`       | `bert-uncased`  | 0.546          | N/A              | 133M             |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-multilingual-v1` | `mbert-uncased` | 0.500          | 0.629            | 168M             |

## 範例：使用搭配分析器的預設僅文件模式

此範例使用建議的 **僅文件** 模式搭配 **DL 模型分析器**。在此模式下，OpenSearch 會在匯入時套用稀疏編碼模型，並在搜尋時套用相容的 DL 模型分析器。如需其他模式的範例，請參閱[使用自訂組態進行神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-custom/)。 

在此範例中，您會使用 OpenSearch 內建的機器學習 (ML) 模型託管與資料匯入管線來進行神經稀疏搜尋。由於文字轉換為嵌入的作業是在 OpenSearch 內執行，因此匯入與搜尋文件時都會使用文字。 

### 先決條件

開始之前，請先完成[先決條件]({{site.url}}{{site.baseurl}}/search-plugins/neural-search-tutorial/#prerequisites)。 

### 步驟 1：設定用於匯入的稀疏編碼模型

若要使用僅文件模式，請先[選擇稀疏編碼模型](#sparse-encoding-modelanalyzer-compatibility)，以便在匯入時使用。接著註冊並部署該模型。例如，若要註冊並部署 `opensearch-neural-sparse-encoding-doc-v3-distill` 模型，請使用下列請求：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill",
  "version": "1.0.0",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

註冊模型是一項非同步工作。OpenSearch 會為您註冊的每個模型傳回工作 ID：

```json
{
  "task_id": "aFeif4oB5Vm0Tdw8yoN7",
  "status": "CREATED"
}
```

您可以呼叫 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/) 來檢查工作狀態：

```json
GET /_plugins/_ml/tasks/aFeif4oB5Vm0Tdw8yoN7
```
{% include copy-curl.html %}

工作完成後，工作狀態會變更為 `COMPLETED`，且 ML Tasks API 回應會包含已註冊模型的模型 ID：

```json
{
  "model_id": "<model ID>",
  "task_type": "REGISTER_MODEL",
  "function_name": "SPARSE_ENCODING",
  "state": "COMPLETED",
  "worker_node": [
    "4p6FVOmJRtu3wehDD74hzQ"
  ],
  "create_time": 1694358489722,
  "last_update_time": 1694358499139,
  "is_async": true
}
```

請記下您所建立模型的 `model_id`；後續步驟會用到它。

### 步驟 2：建立資料匯入管線

若要產生稀疏向量嵌入，您需要建立包含 [`sparse_encoding` 處理器]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/processors/sparse-encoding/) 的[資料匯入管線]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)，以便將文件欄位中的文字轉換為向量嵌入。處理器的 `field_map` 會決定要從哪些輸入欄位產生向量嵌入，以及要將嵌入儲存在哪些輸出欄位。

下列範例請求會建立資料匯入管線，將 `passage_text` 的文字轉換為稀疏向量嵌入，並儲存在 `passage_embedding`。請在請求中提供已註冊模型的模型 ID：

```json
PUT /_ingest/pipeline/nlp-ingest-pipeline-sparse
{
  "description": "A sparse encoding ingest pipeline",
  "processors": [
    {
      "sparse_encoding": {
        "model_id": "<bi-encoder or doc-only model ID>",
        "prune_type": "max_ratio",
        "prune_ratio": 0.1,
        "field_map": {
          "passage_text": "passage_embedding"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

若要將長文字分割成段落，請在 `sparse_encoding` 處理器之前使用 `text_chunking` 資料匯入處理器。如需詳細資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/search-plugins/text-chunking/)。

### 步驟 3：建立用於匯入的索引

若要使用管線中定義的稀疏編碼處理器，請建立 rank features 索引，並將上一個步驟建立的管線新增為預設管線。請確認 `field_map` 中定義的欄位已對應為正確的類型。延續此範例，`passage_embedding` 欄位必須對應為 [`rank_features`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/rank/#rank-features)。同樣地，`passage_text` 欄位必須對應為 `text`。

下列範例請求會建立已設定預設資料匯入管線的 rank features 索引：

```json
PUT /my-nlp-index
{
  "settings": {
    "default_pipeline": "nlp-ingest-pipeline-sparse"
  },
  "mappings": {
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_embedding": {
        "type": "rank_features"
      },
      "passage_text": {
        "type": "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

若要節省磁碟空間，您可以如下所示，從來源排除嵌入向量：

```json
PUT /my-nlp-index
{
  "settings": {
    "default_pipeline": "nlp-ingest-pipeline-sparse"
  },
  "mappings": {
    "_source": {
      "excludes": [
        "passage_embedding"
      ]
    },
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_embedding": {
        "type": "rank_features"
      },
      "passage_text": {
        "type": "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

一旦從來源排除 `<token, weight>` 配對，就無法復原。套用此最佳化之前，請確認您的應用程式不需要 `<token, weight>` 配對。
{: .important}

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

在文件匯入索引之前，資料匯入管線會對文件執行 `sparse_encoding` 處理器，為 `passage_text` 欄位產生向量嵌入。已編製索引的文件包含存放原始文字的 `passage_text` 欄位，以及存放向量嵌入的 `passage_embedding` 欄位。


### 步驟 5：搜尋資料

若要對索引執行神經稀疏搜尋，請在 [Query DSL]({{site.url}}{{site.baseurl}}/opensearch/query-dsl/index/) 查詢中使用 `neural_sparse` 查詢子句。

下列範例請求使用 `neural_sparse` 查詢，以原始文字查詢搜尋相關文件。請指定與您所選模型相容的 `analyzer`（請參閱[稀疏編碼模型／分析器相容性](#sparse-encoding-modelanalyzer-compatibility)）：

```json
GET my-nlp-index/_search
{
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world",
        "analyzer": "bert-uncased"
      }
    }
  }
}
```
{% include copy-curl.html %}

如果您未指定分析器，系統會使用預設的 `bert-uncased` 分析器。因此，此查詢等同於前一個查詢：

```json
GET my-nlp-index/_search
{
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
  "took" : 105,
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
    "max_score" : 6.437132,
    "hits" : [
      {
        "_index" : "my-nlp-index",
        "_id" : "1",
        "_score" : 6.437132,
        "_source" : {
          "passage_text" : "Hello world",
          "passage_embedding" : {
            "hi" : 0.5843912,
            "worlds" : 0.57605296,
            "##world" : 0.48402736,
            "greeting" : 0.43309903,
            "world" : 0.9972398,
            "hey" : 0.5850294,
            "welcome" : 0.4868787,
            "earth" : 0.5179636,
            "hello" : 0.86150604,
            ...
          },
          "id" : "s1"
        }
      },
      {
        "_index" : "my-nlp-index",
        "_id" : "2",
        "_score" : 5.063226,
        "_source" : {
          "passage_text" : "Hi planet",
          "passage_embedding" : {
            "hi" : 0.80576324,
            "jupiter" : 0.35613275,
            "world" : 0.26026982,
            "planets" : 0.727188,
            "hey" : 0.51329255,
            "planet" : 0.91059506,
            "planetary" : 0.4176535,
            "earth" : 0.30087247,
            "hello" : 0.58877665,
            ...
          },
          "id" : "s2"
        }
      }
    ]
  }
}
```

若要將與稀疏嵌入來源相關的磁碟與網路 I/O 延遲降至最低，您可以如下所示，從查詢中排除嵌入向量來源：

```json
GET my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world",
        "analyzer": "bert-uncased"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 雙編碼器模式

在雙編碼器模式中，請註冊並部署雙編碼器模型，以便在匯入時與查詢時使用：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill",
  "version": "1.0.0",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

部署後，搜尋時請使用相同的 `model_id`：

```json
GET my-nlp-index/_search
{
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world",
        "model_id": "<bi-encoder model_id>"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需完整範例，請參閱[使用自訂組態進行神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-custom/)。

## 搭配自訂斷詞器的僅文件模式

您可以搭配自訂斷詞器使用僅文件模式。若要部署斷詞器，請傳送下列請求：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1",
  "version": "1.0.1",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

部署後，請在查詢中使用斷詞器的 `model_id`：

```json
GET my-nlp-index/_search
{
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world",
        "model_id": "<tokenizer model_id>"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需完整範例，請參閱[使用自訂組態進行神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-custom/)。

## 使用語意欄位

使用 `semantic` 欄位可簡化神經稀疏搜尋組態。若要使用 `semantic` 欄位，請依照下列步驟操作。如需詳細資訊，請參閱[語意欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/semantic/)。

### 步驟 1：註冊並部署稀疏編碼模型

首先，請如 [步驟 1](#step-1-configure-a-sparse-encoding-model-for-ingestion) 所述，註冊並部署稀疏編碼模型。

### 步驟 2：建立包含用於匯入的語意欄位的索引

上一個步驟所設定的稀疏編碼模型，會在匯入時用來產生稀疏向量嵌入。使用 `semantic` 欄位時，請將 `model_id` 設為匯入所用模型的 ID。若為僅文件模式，您還可以在 `search_model_id` 欄位中提供模型 ID，以額外指定查詢時要使用的模型。

下列範例說明如何使用稀疏編碼模型，建立包含以僅文件模式設定之 `semantic` 欄位的索引。若要啟用將長文字自動拆分為較小段落的功能，請在語意欄位組態中將 `chunking` 設為 `true`：

```json
PUT /my-nlp-index
{
  "mappings": {
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_text": {
        "type": "semantic",
         "model_id": "_kPwYJcBmp4cG9LrUQsE",
         "search_model_id": "AUPwYJcBmp4cG9LrmQy8",
         "chunking": true
      }
    }
  }
}
```
{% include copy-curl.html %}

建立索引後，您可以取得其對應，以確認嵌入欄位已自動建立：

```json
GET /my-nlp-index/_mapping
```
{% include copy-curl.html %}

回應包含自動建立的欄位：

```json
{
   "my-nlp-index": {
      "mappings": {
         "properties": {
            "id": {
               "type": "text"
            },
            "passage_text": {
               "type": "semantic",
               "model_id": "_kPwYJcBmp4cG9LrUQsE",
               "search_model_id": "AUPwYJcBmp4cG9LrmQy8",
               "raw_field_type": "text",
               "chunking": true
            },
            "passage_text_semantic_info": {
               "properties": {
                  "chunks": {
                     "type": "nested",
                     "properties": {
                        "embedding": {
                           "type": "rank_features"
                        },
                        "text": {
                           "type": "text"
                        }
                     }
                  },
                  "model": {
                     "properties": {
                        "id": {
                           "type": "text",
                           "index": false
                        },
                        "name": {
                           "type": "text",
                           "index": false
                        },
                        "type": {
                           "type": "text",
                           "index": false
                        }
                     }
                  }
               }
            }
         }
      }
   }
}
```

系統會自動建立名為 `passage_text_semantic_info` 的物件欄位。其中包含用於儲存嵌入的 `rank_features` 子欄位，以及用於記錄模型中繼資料的其他文字欄位。

### 步驟 3：將文件匯入索引

若要將文件匯入上一個步驟所建立的索引，請傳送下列請求：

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

在文件匯入索引之前，OpenSearch 會自動將文字切成區塊，並為每個區塊產生稀疏向量嵌入。若要確認嵌入已正確產生，請擷取該文件：

```json
GET /my-nlp-index/_doc/1
```
{% include copy-curl.html %}

回應包含所產生的嵌入：

```json
{
   "_index": "my-nlp-index",
   "_id": "1",
   "_version": 1,
   "_seq_no": 0,
   "_primary_term": 1,
   "found": true,
   "_source": {
      "passage_text": "Hello world",
      "passage_text_semantic_info": {
         "chunks": [
            {
               "text": "Hello world",
               "embedding": {
                  "hi": 0.5843912,
                  ...
               }
            }
         ],
         "model": {
            "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill",
            "id": "_kPwYJcBmp4cG9LrUQsE",
            "type": "SPARSE_ENCODING"
         }
      },
      "id": "s1"
   }
}
```

### 步驟 4：搜尋資料

若要搜尋語意欄位的嵌入，請在 [Query DSL]({{site.url}}{{site.baseurl}}/opensearch/query-dsl/index/) 查詢中使用 `neural` 查詢子句。

下列範例使用 `neural` 查詢，以文字輸入搜尋相關文件。您只需要指定 `semantic` 欄位名稱——OpenSearch 會自動改寫查詢，並將其套用至底層嵌入欄位，同時妥善處理任何巢狀物件。查詢中不需要提供 `model_id`，因為 OpenSearch 會從索引對應中 `semantic` 欄位的組態取得它：

```json
GET my-nlp-index/_search
{
   "_source": {
      "excludes": [
         "passage_text_semantic_info"
      ]
   },
   "query": {
      "neural": {
         "passage_text": {
            "query_text": "Hi world"
         }
      }
   }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
   "took": 19,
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
      "max_score": 6.437132,
      "hits": [
         {
            "_index": "my-nlp-index",
            "_id": "1",
            "_score": 6.437132,
            "_source": {
               "passage_text": "Hello world",
               "id": "s1"
            }
         },
         {
            "_index": "my-nlp-index",
            "_id": "2",
            "_score": 5.063226,
            "_source": {
               "passage_text": "Hi planet",
               "id": "s2"
            }
         }
      ]
   }
}
```

或者，您可以使用內建分析器對查詢文字進行斷詞：

```json
GET my-nlp-index/_search
{
   "_source": {
      "excludes": [
         "passage_text_semantic_info"
      ]
   },
   "query": {
      "neural": {
         "passage_text": {
            "query_text": "Hi world",
            "semantic_field_search_analyzer": "bert-uncased"
         }
      }
   }
}
```
{% include copy-curl.html %}

若要進一步簡化查詢，您可以在 `semantic` 欄位組態中定義 `semantic_field_search_analyzer`。這樣一來，您就可以在查詢本身省略分析器，因為 OpenSearch 會在搜尋期間自動套用已設定的分析器。

## 加速神經稀疏搜尋

若要進一步了解如何改善神經稀疏搜尋的擷取時間，請參閱 [加速神經稀疏搜尋]({{site.url}}{{site.baseurl}}/search-plugins/neural-sparse-search/#accelerating-neural-sparse-search)。

如果您搭配 `neural` 查詢使用 `semantic` 欄位，則不支援查詢加速。您可以直接對底層 `rank_features` 欄位執行 `neural_sparse` 查詢，以達到加速效果。
{: .note}

## 疑難排解

本節說明執行神經稀疏搜尋時常見問題的解決方式。

### 遠端連接器節流例外

使用連接器呼叫遠端服務（例如 Amazon SageMaker）時，匯入與搜尋呼叫有時會因遠端連接器節流例外而失敗。 

對於早於 2.15 版的 OpenSearch，節流例外會以來自遠端服務的錯誤傳回：

```json
{
  "type": "status_exception",
  "reason": "Error from remote service: {\"message\":null}"
}
```

若要減輕節流例外，請降低連接器的 [`client_config`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-client_config-object) 物件中 `max_connection` 設定所指定的連線數上限。如此可避免並行連線數上限超過遠端服務的閾值。您也可以修改重試設定，以避免匯入期間出現請求尖峰。

## 後續步驟

- 若要了解如何使用自訂神經稀疏搜尋組態，請參閱[使用神經稀疏搜尋的自訂組態]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-custom/)。 
- 若要進一步了解如何改善神經稀疏搜尋的擷取時間，請參閱[加速神經稀疏搜尋]({{site.url}}{{site.baseurl}}/search-plugins/neural-sparse-search/#accelerating-neural-sparse-search)。
- 若要了解如何建置 AI 搜尋應用程式，請探索我們的[教學]({{site.url}}{{site.baseurl}}/vector-search/tutorials/)。 
