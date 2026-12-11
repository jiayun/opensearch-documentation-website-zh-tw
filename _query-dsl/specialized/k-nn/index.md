---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: k-NN
parent: AI and vector search queries
has_children: true
nav_order: 15
redirect_from:
  - /query-dsl/specialized/k-nn/
---

# k-NN 查詢

使用 `knn` 查詢對向量欄位執行最近鄰搜尋。您也可以使用 [k-NN (gRPC) API]({{site.url}}{{site.baseurl}}/api-reference/grpc-apis/knn/) 執行 k-NN 查詢。

## 請求本文欄位

在 `knn` 查詢中提供向量欄位，並在向量欄位物件中指定其他請求欄位：

```json
"knn": {
  "<vector_field>": {
    "vector": [<vector_values>],
    "k": <k_value>,
    ...
  }
}
```

最上層的 `vector_field` 指定要對其執行搜尋查詢的向量欄位。下表列出所有支援的請求欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`vector` | 浮點數或位元組陣列 | 必要 | 用於向量搜尋的查詢向量。向量元素的資料類型必須與所搜尋之 [`knn_vector` 欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/)中已編製索引之向量的資料類型相符。
`k` | 整數 | 選用 | 要傳回的最近鄰數量。有效值範圍為 [1, 10,000]。`k`、`max_distance` 或 `min_score` 必須只指定其中一個。
`max_distance` | 浮點數 | 選用 | 搜尋結果的最大距離閾值。除非欄位使用 `innerproduct` 空間類型，否則必須大於或等於 0。`k`、`max_distance` 或 `min_score` 必須只指定其中一個。如需詳細資訊，請參閱[半徑搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/radial-search-knn/)。
`min_score` | 浮點數 | 選用 | 搜尋結果的最低分數閾值。必須大於 0。除非欄位使用 `innerproduct` 空間類型，否則必須小於或等於 1。`k`、`max_distance` 或 `min_score` 必須只指定其中一個。如需詳細資訊，請參閱[半徑搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/radial-search-knn/)。
`filter` | 物件 | 選用 | 要套用至 k-NN 搜尋的篩選條件。篩選條件只能搭配 `faiss` 和 `lucene` 引擎使用。如需詳細資訊，請參閱[使用篩選條件進行向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/)。
`method_parameters` | 物件 | 選用 | 用於微調搜尋的其他參數：<br>- `ef_search`（整數）：要檢查的向量數量（適用於 `hnsw` 方法）<br>- `nprobes`（整數）：要檢查的桶 (bucket) 數量（適用於 `ivf` 方法）。如需詳細資訊，請參閱[在查詢中指定方法參數](#specifying-method-parameters-in-the-query)。
`rescore` | 物件或布林值 | 選用 | 用於設定重新評分功能的參數：<br>- `oversample_factor`（浮點數）：控制重新評分前要擷取多少候選向量。有效值範圍為 `[1.0, 100.0]`。對於 `compression_level` 為 `4x` 或更高的欄位，預設會啟用重新評分，且預設的 `oversample_factor` 由 `compression_level` 決定。`compression_level` 為 `1x` 或 `2x` 的欄位預設不會重新評分。如需詳細資訊，請參閱[壓縮層級表]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#rescoring-quantized-results-to-full-precision)。若您將 `rescore` 設為 `true`，則 `oversample_factor` 由向量維度決定：少於 768 維時為 `3.0`，768--999 維時為 `2.0`，1,000 維或以上時為 `1.0`。如需詳細資訊，請參閱[重新評分結果](#rescoring-results)。
`expand_nested_docs` | 布林值 | 選用 | 為 `true` 時，擷取每個父文件內所有巢狀欄位文件的分數。搭配巢狀查詢使用。如需詳細資訊，請參閱[使用巢狀欄位進行向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/nested-search-knn/)。
`ignore_unmapped` | 布林值 | 選用 | 若為 `true`，查詢對未對應向量欄位的索引不會傳回任何結果。若為 `false`，查詢會在任何未對應向量欄位的索引上失敗。預設為 `false`。
`boost` | 浮點數 | 選用 | 套用至查詢相關性分數的乘數。預設為 `1.0`。
`_name` | 字串 | 選用 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

## 範例資料

本頁的範例使用下列索引。`my_vector` 欄位儲存二維向量，`nested_field` 欄位則儲存巢狀物件，每個物件包含一個三維向量和一個顏色：

```json
PUT /my-vector-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 2,
        "space_type": "l2",
        "method": {
          "name": "hnsw",
          "engine": "faiss"
        }
      },
      "nested_field": {
        "type": "nested",
        "properties": {
          "my_vector": {
            "type": "knn_vector",
            "dimension": 3,
            "space_type": "l2",
            "method": {
              "name": "hnsw",
              "engine": "faiss"
            }
          },
          "color": {
            "type": "keyword"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將下列文件編製索引：

```json
POST /my-vector-index/_bulk?refresh
{ "index": { "_id": "1" } }
{ "my_vector": [1.5, 2.5], "nested_field": [{ "my_vector": [1, 1, 1], "color": "blue" }, { "my_vector": [2, 2, 2], "color": "yellow" }, { "my_vector": [3, 3, 3], "color": "white" }] }
{ "index": { "_id": "2" } }
{ "my_vector": [2.5, 3.5], "nested_field": [{ "my_vector": [10, 10, 10], "color": "red" }, { "my_vector": [20, 20, 20], "color": "green" }] }
{ "index": { "_id": "3" } }
{ "my_vector": [3.5, 4.5], "nested_field": [{ "my_vector": [5, 5, 5], "color": "black" }] }
{ "index": { "_id": "4" } }
{ "my_vector": [5.5, 6.5] }
{ "index": { "_id": "5" } }
{ "my_vector": [7.0, 8.2] }
{ "index": { "_id": "6" } }
{ "my_vector": [7.6, 8.8] }
```
{% include copy-curl.html %}

## 範例請求

下列請求會傳回查詢向量的三個最近鄰：

```json
GET /my-vector-index/_search
{
  "_source": false,
  "query": {
    "knn": {
      "my_vector": {
        "vector": [1.5, 2.5],
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

對於 `l2` 空間類型，分數的計算方式為 `1 / (1 + d)`，其中 `d` 是歐氏距離的平方。文件 1 包含查詢向量本身，因此其分數為 `1.0`：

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
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "1",
        "_score": 1.0
      },
      {
        "_index": "my-vector-index",
        "_id": "2",
        "_score": 0.33333334
      },
      {
        "_index": "my-vector-index",
        "_id": "3",
        "_score": 0.11111111
      }
    ]
  }
}
```

## 範例請求：巢狀欄位

下列請求會搜尋 `nested_field` 物件中的向量，並傳回包含最接近之巢狀向量的兩份文件。由於 `expand_nested_docs` 為 `true`，內部命中結果 (inner hits) 會包含每份傳回文件中所有巢狀物件的分數：

```json
GET /my-vector-index/_search
{
  "_source": false,
  "query": {
    "nested": {
      "path": "nested_field",
      "query": {
        "knn": {
          "nested_field.my_vector": {
            "vector": [1, 1, 1],
            "k": 2,
            "expand_nested_docs": true
          }
        }
      },
      "inner_hits": {
        "_source": false,
        "fields": ["nested_field.color"]
      },
      "score_mode": "max"
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 `1` 和 `3`。每份文件的 `inner_hits` 物件包含其相符的巢狀物件：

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
    "max_score": 1.0,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "1",
        "_score": 1.0,
        "inner_hits": {
          "nested_field": {
            "hits": {
              "total": {
                "value": 3,
                "relation": "eq"
              },
              "max_score": 1.0,
              "hits": [
                {
                  "_index": "my-vector-index",
                  "_id": "1",
                  "_nested": {
                    "field": "nested_field",
                    "offset": 0
                  },
                  "_score": 1.0,
                  "fields": {
                    "nested_field.color": [
                      "blue"
                    ]
                  }
                },
                {
                  "_index": "my-vector-index",
                  "_id": "1",
                  "_nested": {
                    "field": "nested_field",
                    "offset": 1
                  },
                  "_score": 0.25,
                  "fields": {
                    "nested_field.color": [
                      "yellow"
                    ]
                  }
                },
                {
                  "_index": "my-vector-index",
                  "_id": "1",
                  "_nested": {
                    "field": "nested_field",
                    "offset": 2
                  },
                  "_score": 0.07692308,
                  "fields": {
                    "nested_field.color": [
                      "white"
                    ]
                  }
                }
              ]
            }
          }
        }
      },
      {
        "_index": "my-vector-index",
        "_id": "3",
        "_score": 0.020408163,
        "inner_hits": {
          "nested_field": {
            "hits": {
              "total": {
                "value": 1,
                "relation": "eq"
              },
              "max_score": 0.020408163,
              "hits": [
                {
                  "_index": "my-vector-index",
                  "_id": "3",
                  "_nested": {
                    "field": "nested_field",
                    "offset": 0
                  },
                  "_score": 0.020408163,
                  "fields": {
                    "nested_field.color": [
                      "black"
                    ]
                  }
                }
              ]
            }
          }
        }
      }
    ]
  }
}
```
</details>

## 請求範例：使用 max_distance 進行半徑搜尋

下列範例示範使用 `max_distance` 執行的半徑搜尋。此請求會傳回向量與查詢向量之間的歐幾里得距離平方在 `2` 以內的所有文件：

```json
GET /my-vector-index/_search
{
  "_source": false,
  "query": {
    "knn": {
      "my_vector": {
        "vector": [7.1, 8.3],
        "max_distance": 2
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 `5` 和 `6`，這些文件與查詢向量的距離都在最大距離以內：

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
    "max_score": 0.98039204,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "5",
        "_score": 0.98039204
      },
      {
        "_index": "my-vector-index",
        "_id": "6",
        "_score": 0.6666667
      }
    ]
  }
}
```

## 請求範例：使用 min_score 進行半徑搜尋

下列範例示範使用 `min_score` 執行的半徑搜尋：

```json
GET /my-vector-index/_search
{
  "_source": false,
  "query": {
    "knn": {
      "my_vector": {
        "vector": [7.1, 8.3],
        "min_score": 0.95
      }
    }
  }
}
```
{% include copy-curl.html %}

只有文件 5 的分數至少為 `0.95`：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.98039204,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "5",
        "_score": 0.98039204
      }
    ]
  }
}
```

## 在查詢中指定方法參數

您可以在搜尋請求中提供 `method_parameters`：

```json
GET /my-vector-index/_search
{
  "_source": false,
  "size": 2,
  "query": {
    "knn": {
      "my_vector": {
        "vector": [2, 3],
        "k": 2,
        "method_parameters": {
          "ef_search": 100
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 `1` 和 `2`：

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
    "max_score": 0.6666667,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "1",
        "_score": 0.6666667
      },
      {
        "_index": "my-vector-index",
        "_id": "2",
        "_score": 0.6666667
      }
    ]
  }
}
```

這些參數取決於建立索引時所使用的引擎與方法組合。下列各節提供支援的 `method_parameters` 相關資訊。

### ef_search

搜尋以 `hnsw` 方法建立的索引時，您可以提供 `ef_search` 參數。`ef_search` 參數指定為找出前 k 個最近鄰而要檢查的向量數量。`ef_search` 值越高，召回率越好，但搜尋延遲也會增加。此值必須為正數。

下表提供支援的引擎中 `ef_search` 參數的相關資訊。

引擎 | 半徑查詢支援 | 注意事項
:--- | :--- | :---
`faiss` | 是 | 如果查詢中有 `ef_search`，它會覆寫 `index.knn.algo_param.ef_search` 索引設定。
`lucene` | 否 | 建立搜尋查詢時，您必須指定 `k`。如果您同時提供 `k` 和 `ef_search`，則會將較大的值傳遞給引擎。如果 `ef_search` 大於 `k`，您可以提供 `size` 參數，將最終結果數量限制為 `k`。

<!-- vale off -->
### nprobes
<!-- vale on -->

搜尋以 `ivf` 方法建立的索引時，您可以提供 `nprobes` 參數。`nprobes` 參數指定為找出前 k 個最近鄰而要檢查的桶數量。`nprobes` 值越高，召回率越好，但搜尋延遲也會增加。此值必須為正數。

下表提供支援的引擎中 `nprobes` 參數的相關資訊。

引擎 | 注意事項
:--- | :---
`faiss` | 如果查詢中有 `nprobes`，它會覆寫建立索引時所提供的值。

## 重新評分結果

您可以提供 `ef_search` 和 `oversample_factor` 參數來微調搜尋。

`oversample_factor` 參數控制搜尋在排名之前對候選向量進行過度取樣的倍數。使用較高的過度取樣倍數，表示在排名之前會考量更多候選項目，可提升準確度，但也會增加搜尋時間。選擇 `oversample_factor` 值時，請考量準確度與效率之間的取捨。例如，將 `oversample_factor` 設為 `2.0`，會使排名階段考量的候選項目數量加倍，可能有助於獲得更好的結果。

重新評分適用於儲存量化向量的向量欄位，例如使用[磁碟型向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/disk-based-vector-search/)的欄位。下列請求會建立一個索引，其中包含使用 `32x` 壓縮的向量欄位：

```json
PUT /my-disk-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "my_vector_field": {
        "type": "knn_vector",
        "dimension": 8,
        "space_type": "l2",
        "compression_level": "32x"
      }
    }
  }
}
```
{% include copy-curl.html %}

將下列文件編製索引：

```json
POST /my-disk-index/_bulk?refresh
{ "index": { "_id": "1" } }
{ "my_vector_field": [1.5, 5.5, 1.5, 5.5, 1.5, 5.5, 1.5, 5.5] }
{ "index": { "_id": "2" } }
{ "my_vector_field": [2.5, 3.5, 2.5, 3.5, 2.5, 3.5, 2.5, 3.5] }
{ "index": { "_id": "3" } }
{ "my_vector_field": [3.5, 4.5, 3.5, 4.5, 3.5, 4.5, 3.5, 4.5] }
{ "index": { "_id": "4" } }
{ "my_vector_field": [5.5, 6.5, 5.5, 6.5, 5.5, 6.5, 5.5, 6.5] }
```
{% include copy-curl.html %}

下列請求指定 `ef_search` 和 `oversample_factor` 參數：

```json
GET /my-disk-index/_search
{
  "_source": false,
  "size": 2,
  "query": {
    "knn": {
      "my_vector_field": {
        "vector": [1.5, 5.5, 1.5, 5.5, 1.5, 5.5, 1.5, 5.5],
        "k": 10,
        "method_parameters": {
          "ef_search": 10
        },
        "rescore": {
          "oversample_factor": 10.0
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應中的分數是使用全精確度向量計算而得：

```json
{
  "took": 6,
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
        "_index": "my-disk-index",
        "_id": "1",
        "_score": 1.0
      },
      {
        "_index": "my-disk-index",
        "_id": "2",
        "_score": 0.04761905
      }
    ]
  }
}
```

## 後續步驟

- [k-NN 向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/)
- [將量化結果重新評分為全精確度]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#rescoring-quantized-results-to-full-precision)
