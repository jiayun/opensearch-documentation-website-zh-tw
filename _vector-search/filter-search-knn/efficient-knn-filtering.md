---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "高效率 k-NN 篩選"
parent: Filtering data
nav_order: 10
---

# 高效率 k-NN 篩選

您可以使用 `lucene`、`faiss` 或 `jvector` 引擎執行高效率 k-NN 篩選。

## Lucene k-NN 篩選器實作

Lucene 引擎支援在使用 HNSW 圖的 k-NN 搜尋中使用 Lucene 篩選器。

當您為 k-NN 搜尋指定 Lucene 篩選器時，Lucene 演算法會決定要執行搭配預先篩選的精確 k-NN 搜尋，或是執行搭配修改後之後續篩選的近似搜尋。此演算法使用下列變數：

- N：索引中的文件數量。
- P：套用篩選器後，文件子集中的文件數量 (P <= N)。
- k：回應中傳回的向量數量上限。

下列流程圖概述 Lucene 演算法。

![用於篩選的 Lucene 演算法]({{site.url}}{{site.baseurl}}/images/lucene-algorithm.png)

如需 Lucene 篩選實作及底層 `KnnFloatVectorQuery` 的詳細資訊，請參閱 [Apache Lucene 文件](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/KnnFloatVectorQuery.html)。

## 使用 Lucene k-NN 篩選器

假設有一個資料集，其中包含 12 份含有飯店資訊的文件。下圖依位置將所有飯店顯示在 xy 座標平面上。此外，評分介於 8 到 10 之間（含）的飯店以橘色點表示，提供停車位的飯店以綠色圓圈表示。搜尋點以紅色標示：

![含篩選條件的文件圖表]({{site.url}}{{site.baseurl}}/images/knn-doc-set-for-filtering.png)

在此範例中，您將建立索引，並搜尋距離搜尋位置最近、評分高且提供停車位的三間飯店。

### 步驟 1：建立新索引

在執行含篩選器的 k-NN 搜尋之前，您需要建立含有 `knn_vector` 欄位的索引。針對此欄位，您需要在對應中將 `lucene` 指定為引擎，並將 `hnsw` 指定為 `method`。

下列請求會建立名為 `hotels-index` 的新索引，其中包含名為 `location` 的 `knn_vector` 欄位：

```json
PUT /hotels-index
{
  "settings": {
    "index": {
      "knn": true,
      "knn.algo_param.ef_search": 100,
      "number_of_shards": 1,
      "number_of_replicas": 0
    }
  },
  "mappings": {
    "properties": {
      "location": {
        "type": "knn_vector",
        "dimension": 2,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "lucene",
          "parameters": {
            "ef_construction": 100,
            "m": 16
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 2：將資料新增至索引

接著，將資料新增至您的索引。

下列請求會新增 12 份文件，其中包含飯店位置、評分及停車資訊：

```json
POST /_bulk
{ "index": { "_index": "hotels-index", "_id": "1" } }
{ "location": [5.2, 4.4], "parking" : "true", "rating" : 5 }
{ "index": { "_index": "hotels-index", "_id": "2" } }
{ "location": [5.2, 3.9], "parking" : "false", "rating" : 4 }
{ "index": { "_index": "hotels-index", "_id": "3" } }
{ "location": [4.9, 3.4], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-index", "_id": "4" } }
{ "location": [4.2, 4.6], "parking" : "false", "rating" : 6}
{ "index": { "_index": "hotels-index", "_id": "5" } }
{ "location": [3.3, 4.5], "parking" : "true", "rating" : 8 }
{ "index": { "_index": "hotels-index", "_id": "6" } }
{ "location": [6.4, 3.4], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-index", "_id": "7" } }
{ "location": [4.2, 6.2], "parking" : "true", "rating" : 5 }
{ "index": { "_index": "hotels-index", "_id": "8" } }
{ "location": [2.4, 4.0], "parking" : "true", "rating" : 8 }
{ "index": { "_index": "hotels-index", "_id": "9" } }
{ "location": [1.4, 3.2], "parking" : "false", "rating" : 5 }
{ "index": { "_index": "hotels-index", "_id": "10" } }
{ "location": [7.0, 9.9], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-index", "_id": "11" } }
{ "location": [3.0, 2.3], "parking" : "false", "rating" : 6 }
{ "index": { "_index": "hotels-index", "_id": "12" } }
{ "location": [5.0, 1.0], "parking" : "true", "rating" : 3 }
```
{% include copy-curl.html %}

### 步驟 3：使用篩選器搜尋資料

現在您可以建立含篩選器的 k-NN 搜尋。在 k-NN 查詢子句中，請包含用來搜尋最近鄰的興趣點、要傳回的最近鄰數量 (`k`)，以及含有限制條件的篩選器。視您希望篩選器的限制程度而定，您可以在單一請求中加入多個查詢子句。

下列請求會建立 k-NN 查詢，搜尋座標 `[5, 4]` 附近、評分介於 8 到 10 之間（含）且提供停車位的前三間飯店：

```json
POST /hotels-index/_search
{
  "size": 3,
  "query": {
    "knn": {
      "location": {
        "vector": [
          5,
          4
        ],
        "k": 3,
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

回應會傳回距離搜尋點最近且符合篩選條件的三間飯店：

```json
{
  "took": 47,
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
    "max_score": 0.72992706,
    "hits": [
      {
        "_index": "hotels-index",
        "_id": "3",
        "_score": 0.72992706,
        "_source": {
          "location": [4.9, 3.4],
          "parking": "true",
          "rating": 9
        }
      },
      {
        "_index": "hotels-index",
        "_id": "6",
        "_score": 0.3012048,
        "_source": {
          "location": [6.4, 3.4],
          "parking": "true",
          "rating": 9
        }
      },
      {
        "_index": "hotels-index",
        "_id": "5",
        "_score": 0.24154587,
        "_source": {
          "location": [3.3, 4.5],
          "parking": "true",
          "rating": 8
        }
      }
    ]
  }
}
```

如需建構篩選器的其他方式，請參閱[建構篩選器](#constructing-a-filter)。

## Faiss k-NN 篩選器實作

在 k-NN 搜尋中，您可以搭配 HNSW 演算法（OpenSearch 2.9 版及更新版本）或 IVF 演算法（OpenSearch 2.10 版及更新版本）使用 `faiss` 篩選器。

當您為 k-NN 搜尋指定 Faiss 篩選器時，Faiss 演算法會決定要執行搭配預先篩選的精確 k-NN 搜尋，或是執行搭配修改後之後續篩選的近似搜尋。此演算法使用下列變數：

- N：索引中的文件數量。
- P：套用篩選器後，文件子集中的文件數量 (P <= N)。
- k：回應中傳回的向量數量上限。
- R：執行經篩選的近似最近鄰搜尋後傳回的結果數量。
- FT（篩選閾值）：在 [`knn.advanced.filtered_exact_search_threshold` 設定]({{site.url}}{{site.baseurl}}/search-plugins/knn/settings/)中定義的索引層級閾值，用於指定何時切換為精確搜尋。
- MDC（距離計算次數上限）：若未設定 `FT`（篩選閾值），精確搜尋中允許的距離計算次數上限。此值無法變更。

下列流程圖概述 Faiss 演算法。

![用於篩選的 Faiss 演算法]({{site.url}}{{site.baseurl}}/images/faiss-algorithm.jpg)

### 停用精確搜尋備援機制

**3.5 版推出**
{: .label .label-purple }

當 Faiss 高效篩選 ANN 搜尋傳回的結果少於 `k` 個（R < k），但符合篩選條件的文件超過 `k` 份（P ≥ k）時，演算法會改為對篩選後的文件 ID 執行精確搜尋，以確保傳回 `k` 個結果。

對於延遲敏感且可接受少於 `k` 個結果的工作負載，您可以將 `index.knn.faiss.efficient_filter.disable_exact_search` 索引設定設為 `true`，以停用此備援機制。啟用此設定時，搜尋只會傳回近似結果，並略過額外的精確搜尋。
如需此設定的詳細資訊，請參閱[向量搜尋設定]({{site.url}}{{site.baseurl}}/vector-search/settings/)。

## 使用 Faiss 高效篩選器

假設有一個索引，其中包含電子商務應用程式中各種襯衫的資訊。您想找出與您已有的襯衫相似且評分最高的襯衫，但希望依襯衫尺寸限制結果。

在此範例中，您將建立索引，並搜尋與您提供的襯衫相似的襯衫。

### 步驟 1：建立新索引

在執行含篩選條件的 k-NN 搜尋之前，您需要建立含有 `knn_vector` 欄位的索引。對於此欄位，您需要在對應中將 `faiss` 和 `hnsw` 指定為 `method`。

下列請求會建立包含襯衫向量表示法的索引：

```json
PUT /products-shirts
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "item_vector": {
        "type": "knn_vector",
        "dimension": 3,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "faiss"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 2：將資料新增至索引

接下來，將資料新增至您的索引。

下列請求會新增 12 份包含襯衫資訊的文件，包括其向量表示法、尺寸和評分：

```json
POST /_bulk?refresh
{ "index": { "_index": "products-shirts", "_id": "1" } }
{ "item_vector": [5.2, 4.4, 8.4], "size" : "large", "rating" : 5 }
{ "index": { "_index": "products-shirts", "_id": "2" } }
{ "item_vector": [5.2, 3.9, 2.9], "size" : "small", "rating" : 4 }
{ "index": { "_index": "products-shirts", "_id": "3" } }
{ "item_vector": [4.9, 3.4, 2.2], "size" : "xlarge", "rating" : 9 }
{ "index": { "_index": "products-shirts", "_id": "4" } }
{ "item_vector": [4.2, 4.6, 5.5], "size" : "large", "rating" : 6}
{ "index": { "_index": "products-shirts", "_id": "5" } }
{ "item_vector": [3.3, 4.5, 8.8], "size" : "medium", "rating" : 8 }
{ "index": { "_index": "products-shirts", "_id": "6" } }
{ "item_vector": [6.4, 3.4, 6.6], "size" : "small", "rating" : 9 }
{ "index": { "_index": "products-shirts", "_id": "7" } }
{ "item_vector": [4.2, 6.2, 4.6], "size" : "small", "rating" : 5 }
{ "index": { "_index": "products-shirts", "_id": "8" } }
{ "item_vector": [2.4, 4.0, 3.0], "size" : "small", "rating" : 8 }
{ "index": { "_index": "products-shirts", "_id": "9" } }
{ "item_vector": [1.4, 3.2, 9.0], "size" : "small", "rating" : 5 }
{ "index": { "_index": "products-shirts", "_id": "10" } }
{ "item_vector": [7.0, 9.9, 9.0], "size" : "xlarge", "rating" : 9 }
{ "index": { "_index": "products-shirts", "_id": "11" } }
{ "item_vector": [3.0, 2.3, 2.0], "size" : "large", "rating" : 6 }
{ "index": { "_index": "products-shirts", "_id": "12" } }
{ "item_vector": [5.0, 1.0, 4.0], "size" : "large", "rating" : 3 }

```
{% include copy-curl.html %}

### 步驟 3：使用篩選條件搜尋資料

現在您可以建立含篩選條件的 k-NN 搜尋。在 k-NN 查詢子句中，納入用於搜尋相似襯衫的襯衫向量表示法、要傳回的最近鄰數量（`k`），以及依尺寸和評分設定的篩選條件。

下列請求會搜尋評分介於 7 到 10（含）之間的小尺寸襯衫：

```json
POST /products-shirts/_search
{
  "size": 2,
  "query": {
    "knn": {
      "item_vector": {
        "vector": [
          2, 4, 3
        ],
        "k": 10,
        "filter": {
          "bool": {
            "must": [
              {
                "range": {
                  "rating": {
                    "gte": 7,
                    "lte": 10
                  }
                }
              },
              {
                "term": {
                  "size": "small"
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

回應會傳回兩份相符的文件：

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
    "max_score": 0.8620689,
    "hits": [
      {
        "_index": "products-shirts",
        "_id": "8",
        "_score": 0.8620689,
        "_source": {
          "item_vector": [2.4, 4, 3],
          "size": "small",
          "rating": 8
        }
      },
      {
        "_index": "products-shirts",
        "_id": "6",
        "_score": 0.029691212,
        "_source": {
          "item_vector": [6.4, 3.4, 6.6],
          "size": "small",
          "rating": 9
        }
      }
    ]
  }
}
```

如需建構篩選條件的更多方式，請參閱[建構篩選條件](#constructing-a-filter)。

## 使用 JVector 高效篩選器

[`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)支援搭配 `disk_ann` 方法使用 `jvector` 引擎進行篩選。`knn` 查詢子句中的內嵌 `filter` 會在圖形走訪期間限制候選項目。系統也支援使用 `post_filter` 參數進行後置篩選，但在篩選條件較嚴格時，傳回的結果可能少於 `k` 個。

在此範例中，您將使用 `jvector` 引擎建立索引，並搜尋評分高且提供停車位的三間最近飯店。

### 步驟 1：建立新索引

建立含有 `knn_vector` 欄位的索引，並將 `jvector` 指定為引擎、將 `disk_ann` 指定為方法：

```json
PUT /hotels-jvector-index
{
  "settings": {
    "index": {
      "knn": true,
      "number_of_shards": 1,
      "number_of_replicas": 0
    }
  },
  "mappings": {
    "properties": {
      "location": {
        "type": "knn_vector",
        "dimension": 2,
        "method": {
          "name": "disk_ann",
          "space_type": "l2",
          "engine": "jvector",
          "parameters": {
            "ef_construction": 100,
            "m": 16
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 2：將資料新增至索引

新增 12 份包含飯店位置、評分和停車資訊的文件：

```json
POST /_bulk
{ "index": { "_index": "hotels-jvector-index", "_id": "1" } }
{ "location": [5.2, 4.4], "parking" : "true", "rating" : 5 }
{ "index": { "_index": "hotels-jvector-index", "_id": "2" } }
{ "location": [5.2, 3.9], "parking" : "false", "rating" : 4 }
{ "index": { "_index": "hotels-jvector-index", "_id": "3" } }
{ "location": [4.9, 3.4], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-jvector-index", "_id": "4" } }
{ "location": [4.2, 4.6], "parking" : "false", "rating" : 6}
{ "index": { "_index": "hotels-jvector-index", "_id": "5" } }
{ "location": [3.3, 4.5], "parking" : "true", "rating" : 8 }
{ "index": { "_index": "hotels-jvector-index", "_id": "6" } }
{ "location": [6.4, 3.4], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-jvector-index", "_id": "7" } }
{ "location": [4.2, 6.2], "parking" : "true", "rating" : 5 }
{ "index": { "_index": "hotels-jvector-index", "_id": "8" } }
{ "location": [2.4, 4.0], "parking" : "true", "rating" : 8 }
{ "index": { "_index": "hotels-jvector-index", "_id": "9" } }
{ "location": [1.4, 3.2], "parking" : "false", "rating" : 5 }
{ "index": { "_index": "hotels-jvector-index", "_id": "10" } }
{ "location": [7.0, 9.9], "parking" : "true", "rating" : 9 }
{ "index": { "_index": "hotels-jvector-index", "_id": "11" } }
{ "location": [3.0, 2.3], "parking" : "false", "rating" : 6 }
{ "index": { "_index": "hotels-jvector-index", "_id": "12" } }
{ "location": [5.0, 1.0], "parking" : "true", "rating" : 3 }
```
{% include copy-curl.html %}

### 步驟 3：使用篩選條件搜尋資料

將 `filter` 放在 `knn` 查詢子句內，即可在圖形走訪期間限制候選項目。以下請求會搜尋 `[5, 4]` 附近評分介於 8 到 10 之間且提供停車服務的前三家飯店：

```json
POST /hotels-jvector-index/_search
{
  "size": 3,
  "query": {
    "knn": {
      "location": {
        "vector": [5, 4],
        "k": 3,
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

### 步驟 4：使用後置篩選搜尋資料

您也可以使用 `post_filter`，在 ANN 搜尋之後套用篩選。由於 `post_filter` 是在 ANN 擷取之後執行，當篩選條件較嚴格時，最終結果數量可能少於 `k`。為了彌補這一點，請將 `k` 設為大於您所需結果數量的值。

以下請求會擷取最近的 20 家飯店，接著將結果限制為評分 8 以上且提供停車服務的飯店：

```json
POST /hotels-jvector-index/_search
{
  "size": 3,
  "query": {
    "knn": {
      "location": {
        "vector": [5, 4],
        "k": 20
      }
    }
  },
  "post_filter": {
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
```
{% include copy-curl.html %}

## 建構篩選條件

針對相同條件，有多種方式可以建構篩選條件。例如，您可以使用下列建構方式，建立傳回提供停車服務之飯店的篩選條件：

- 在 `should` 子句中使用 `term` 查詢子句
- 在 `should` 子句中使用 `wildcard` 查詢子句
- 在 `should` 子句中使用 `regexp` 查詢子句
- 使用 `must_not` 子句排除 `parking` 設為 `false` 的飯店。

以下請求示範搜尋提供停車服務之飯店的這四種不同方式：

```json
POST /hotels-index/_search
{
  "size": 3,
  "query": {
    "knn": {
      "location": {
        "vector": [ 5.0, 4.0 ],
        "k": 3,
        "filter": {
          "bool": {
            "must": {
              "range": {
                "rating": {
                  "gte": 1,
                  "lte": 6
                }
              }
            },
            "should": [
            {
              "term": {
                "parking": "true"
              }
            },
            {
              "wildcard": {
                "parking": {
                  "value": "t*e"
                }
              }
            },
            {
              "regexp": {
                "parking": "[a-zA-Z]rue"
              }
            }
            ],
            "must_not": [
            {
              "term": {
                  "parking": "false"
              }
            }
            ],
            "minimum_should_match": 1
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}
