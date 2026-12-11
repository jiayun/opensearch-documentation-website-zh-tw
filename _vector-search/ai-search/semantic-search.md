---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "語意搜尋"
parent: AI search
nav_order: 35
has_children: false
redirect_from:
  - /search-plugins/neural-text-search/
  - /search-plugins/semantic-search/
---

# 語意搜尋

語意搜尋會考量查詢的脈絡與意圖。在 OpenSearch 中，語意搜尋使用文字嵌入模型將文字轉換為稠密向量（一組浮點數清單）。在匯入時，OpenSearch 會為每份文件產生一個向量，並將其儲存在向量索引中。在搜尋時，OpenSearch 會將查詢文字轉換為向量，並傳回向量與查詢向量最接近的文件。

**先決條件**<br>
使用語意搜尋之前，您必須先設定文字嵌入模型。如需詳細資訊，請參閱[選擇模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/#choosing-a-model)。
{: .note}

## 設定語意搜尋

您可以透過以下兩種方式之一設定語意搜尋。在[手動設定](#manual-setup)中，您需自行設定資料匯入管線與索引，因此可以掌控每個元件。或者，您也可以[使用語意欄位](#using-a-semantic-field)，這種方式可簡化設定，同時仍允許您自訂部分組態。

## 手動設定

若要手動設定語意搜尋，請依照下列步驟操作：

1. [建立資料匯入管線](#step-1-create-an-ingest-pipeline)。
1. [建立用於匯入的索引](#step-2-create-an-index-for-ingestion)。
1. [將文件匯入索引](#step-3-ingest-documents-into-the-index)。
1. [搜尋索引](#step-4-search-the-index)。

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

若要將長文字分割為段落，請在 `text_embedding` 處理器之前使用 `text_chunking` 匯入處理器。如需詳細資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/text-chunking/)。

### 步驟 2：建立用於匯入的索引

若要使用管線中定義的文字嵌入處理器，請建立向量索引，並將上一個步驟建立的管線設為預設資料匯入管線。將 `field_map` 中定義的欄位對應為正確的類型。在此範例中，請將 `passage_embedding` 欄位對應為 `knn_vector`，並設定與模型嵌入維度相符的 `dimension`，再將 `passage_text` 欄位對應為 `text`。

下列範例請求會建立一個向量索引，並使用該資料匯入管線作為其預設管線。`dimension` 為 `768`，與 `huggingface/sentence-transformers/msmarco-distilbert-base-tas-b` 模型相符：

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

如需建立向量索引及其支援方法的詳細資訊，請參閱[建立向量索引]({{site.url}}{{site.baseurl}}/vector-search/creating-vector-index/)。

### 步驟 3：將文件匯入索引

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

在文件匯入索引之前，資料匯入管線會對文件執行 `text_embedding` 處理器，為 `passage_text` 欄位產生文字嵌入。已編製索引的文件包含 `passage_text` 欄位（內含原始文字）以及 `passage_embedding` 欄位（內含向量嵌入）。 

### 步驟 4：搜尋索引

若要執行語意搜尋，請使用 [`neural`]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/) 查詢。OpenSearch 會使用指定的模型，從查詢文字產生嵌入，並在向量欄位中搜尋 `k` 個最接近的文件。若要將搜尋範圍限制在符合條件的文件，請使用[向量搜尋篩選器]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/index/)。

下列範例請求使用布林查詢來結合 `neural` 查詢與 `match` 查詢。每個子句都包裝在 `script_score` 查詢中，該查詢會將子句的分數乘以自訂權重：

```json
GET /my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "bool": {
      "should": [
        {
          "script_score": {
            "query": {
              "neural": {
                "passage_embedding": {
                  "query_text": "Hi world",
                  "model_id": "bQ1J8ooBpBj3wT4HVUsb",
                  "k": 100
                }
              }
            },
            "script": {
              "source": "_score * 1.5"
            }
          }
        },
        {
          "script_score": {
            "query": {
              "match": {
                "passage_text": "Hi world"
              }
            },
            "script": {
              "source": "_score * 1.7"
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩份文件，並依兩個子句的合併分數排序：

```json
{
  "took": 211,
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
    "max_score": 0.5848836,
    "hits": [
      {
        "_index": "my-nlp-index",
        "_id": "2",
        "_score": 0.5848836,
        "_source": {
          "passage_text": "Hi planet",
          "id": "s2"
        }
      },
      {
        "_index": "my-nlp-index",
        "_id": "1",
        "_score": 0.5824303,
        "_source": {
          "passage_text": "Hello world",
          "id": "s1"
        }
      }
    ]
  }
}
```

若要一次建立資料匯入管線與索引，請使用[語意搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#semantic-search)。
{: .tip}

### 為索引或欄位設定預設模型

`neural` 查詢需要模型 ID 來產生向量嵌入。為了避免在每個 `neural` 查詢中傳遞模型 ID，您可以為向量索引或欄位設定預設模型。

首先，建立含有 [`neural_query_enricher`]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/neural-query-enricher/) 請求處理器的[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/index/)。若要為索引設定預設模型，請在 `default_model_id` 參數中提供模型 ID。若要為特定欄位設定預設模型，請在 `neural_field_default_id` 對應表中提供欄位名稱及對應的模型 ID。如果同時提供 `default_model_id` 和 `neural_field_default_id`，則對於 `neural_field_default_id` 所列出的欄位，會優先採用其設定。查詢中指定的模型 ID 優先於這兩者：

```json
PUT /_search/pipeline/default_model_pipeline 
{
  "request_processors": [
    {
      "neural_query_enricher" : {
        "default_model_id": "bQ1J8ooBpBj3wT4HVUsb",
        "neural_field_default_id": {
           "my_field_1": "uZj0qYoBMtvQlfhaYeud",
           "my_field_2": "upj0qYoBMtvQlfhaZOuM"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

接著，將此搜尋管線設為索引的預設搜尋管線：

```json
PUT /my-nlp-index/_settings
{
  "index.search.default_pipeline" : "default_model_pipeline"
}
```
{% include copy-curl.html %}

現在，您在搜尋時可以省略模型 ID：

```json
GET /my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "Hi world",
        "k": 100
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩份文件：

```json
{
  "took" : 156,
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
    "max_score" : 0.032846622,
    "hits" : [
      {
        "_index" : "my-nlp-index",
        "_id" : "2",
        "_score" : 0.032846622,
        "_source" : {
          "passage_text" : "Hi planet",
          "id" : "s2"
        }
      },
      {
        "_index" : "my-nlp-index",
        "_id" : "1",
        "_score" : 0.0312111,
        "_source" : {
          "passage_text" : "Hello world",
          "id" : "s1"
        }
      }
    ]
  }
}
```

## 使用語意欄位

若要使用 `semantic` 欄位設定語意搜尋，請依照下列步驟操作。如需更多資訊，包括 `semantic` 欄位的限制，請參閱[語意欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/semantic/)。

### 步驟 1：建立含有語意欄位的索引

建立索引，並在 `semantic` 欄位中指定 `model_id`。在此範例中，`semantic` 欄位為 `passage_text`，模型為 `huggingface/sentence-transformers/all-MiniLM-L6-v2`。OpenSearch 會根據模型組態建立對應的嵌入欄位，並在匯入時產生嵌入，因此您不需要建立資料匯入管線：

```json
PUT /my-nlp-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "id": {
        "type": "text"
      },
      "passage_text": {
        "type": "semantic",
        "model_id": "9kPWYJcBmp4cG9LrbAvW"
      }
    }
  }
}
```
{% include copy-curl.html %}

若要確認 OpenSearch 已建立嵌入欄位，請擷取索引對應：

```json
GET /my-nlp-index/_mapping
```
{% include copy-curl.html %}

回應包含 OpenSearch 所建立的 `passage_text_semantic_info` 欄位。`embedding` 欄位的 `dimension` 和 `space_type` 取自模型組態：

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
          "model_id": "9kPWYJcBmp4cG9LrbAvW",
          "raw_field_type": "text"
        },
        "passage_text_semantic_info": {
          "properties": {
            "embedding": {
              "type": "knn_vector",
              "dimension": 384,
              "method": {
                "engine": "faiss",
                "space_type": "l2",
                "name": "hnsw",
                "parameters": {}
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

### 步驟 2：將文件匯入索引

若要將文件匯入上一個步驟所建立的索引，請傳送下列請求：

```json
PUT /my-nlp-index/_doc/1
{
  "passage_text": "Hello world",
  "id": "s1"
}
```
{% include copy-curl.html %}

在文件匯入索引之前，OpenSearch 會產生嵌入，並將其儲存在 `passage_text_semantic_info` 物件的 `embedding` 欄位中。若要確認已產生嵌入，請擷取該文件：

```json
GET /my-nlp-index/_doc/1
```
{% include copy-curl.html %}

回應的 `passage_text_semantic_info` 欄位中包含所產生的嵌入：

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
      "model": {
        "name": "huggingface/sentence-transformers/all-MiniLM-L6-v2",
        "id": "9kPWYJcBmp4cG9LrbAvW",
        "type": "TEXT_EMBEDDING"
      },
      "embedding": [
        -0.034477267,
        ...
      ]
    },
    "id": "s1"
  }
}
```

### 步驟 3：搜尋索引

若要搜尋 `semantic` 欄位，請在 `neural` 查詢中提供欄位名稱（在此範例中為 `passage_text`）及查詢文字。您不需要指定 `model_id`。OpenSearch 會從欄位對應中讀取模型 ID，並對嵌入欄位執行查詢：

```json
GET /my-nlp-index/_search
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
  "took": 48,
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
    "max_score": 0.75643647,
    "hits": [
      {
        "_index": "my-nlp-index",
        "_id": "1",
        "_score": 0.75643647,
        "_source": {
          "passage_text": "Hello world",
          "id": "s1"
        }
      }
    ]
  }
}
```

## 後續步驟

- 若要將搜尋結果限制為符合特定條件的文件，請參閱[篩選向量搜尋結果]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/index/)。
- 若要了解如何建置 AI 搜尋應用程式，請參閱[語意搜尋教學]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/)。
