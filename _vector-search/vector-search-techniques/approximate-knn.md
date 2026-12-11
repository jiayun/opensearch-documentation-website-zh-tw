---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "近似 k-NN 搜尋"
nav_order: 15
parent: Vector search techniques
has_children: false
has_math: true
redirect_from:
  - /search-plugins/knn/approximate-knn/ 
---

# 近似 k-NN 搜尋

精確 k 最近鄰（k-NN）搜尋會將查詢向量與索引中的每個向量逐一比較。這種方式能產生精確的結果，但面對由高維度向量組成的大型資料集時，擴充性不佳。近似 k-NN 搜尋會將向量組織成索引結構（例如圖形或叢集），讓搜尋只需檢查一小部分的向量。這種方式會犧牲部分準確度，換取大幅降低的搜尋延遲。

OpenSearch 中的近似 k-NN 搜尋使用 [Faiss](https://github.com/facebookresearch/faiss) 和 [Lucene](https://lucene.apache.org/) 程式庫中的近似最近鄰（ANN）演算法。在 OpenSearch 提供的三種 k-NN 搜尋方法中，近似 k-NN 搜尋對大型資料集的擴充性最佳。當資料集達到數十萬個向量時，它是首選的方法。

[`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/) 為近似 k-NN 搜尋提供額外的 `jvector` 引擎，以純 Java 實作 DiskANN 風格的索引。此引擎支援執行緒安全的並行匯入、不需完整重建圖形的增量索引更新，以及原生乘積量化（PQ）。當您的資料集持續成長，或資料集大於可用記憶體且您需要在高壓縮比下維持高召回率時，請考慮使用 `jvector`。

如需 OpenSearch 支援的演算法相關資訊，請參閱[方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)。
{: .note}

對於 Faiss 引擎，OpenSearch 會在編製索引期間，為每組 `knn_vector` 欄位與 Lucene 分段的組合建立向量的原生程式庫索引。在搜尋期間，OpenSearch 會使用這些原生程式庫索引來尋找查詢向量的 k 個最近鄰。若要進一步了解 Lucene 分段，請參閱 [Apache Lucene 文件](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/codecs/lucene104/package-summary.html#package-description)。原生程式庫索引會在搜尋期間載入原生記憶體，並由快取管理。若要將原生程式庫索引預先載入記憶體，請使用 [Warmup API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#warmup-operation)。若要查看哪些原生程式庫索引已載入記憶體，請使用 [Stats API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#stats)。

您可以篩選近似 k-NN 搜尋結果。使用高效率 k-NN 篩選時，Faiss 和 Lucene 引擎會在向量搜尋期間套用篩選條件，因此只要至少有 `k` 個文件符合篩選條件，搜尋就會傳回 `k` 個結果。如需更多資訊，請參閱[篩選資料]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/)。

## 近似 k-NN 搜尋入門

若要使用近似 k-NN 搜尋，請先建立向量索引，並將 `index.knn` 設定設為 `true`。此設定會告知 OpenSearch 為該索引建立原生程式庫索引。

接著，新增一或多個 `knn_vector` 資料類型的欄位。下列請求會建立一個索引，其中包含兩個使用 `faiss` 引擎的 `knn_vector` 欄位：

```json
PUT my-knn-index-1
{
  "settings": {
    "index": {
      "knn": true,
      "knn.algo_param.ef_search": 100
    }
  },
  "mappings": {
    "properties": {
        "my_vector1": {
          "type": "knn_vector",
          "dimension": 2,
          "space_type": "l2",
          "method": {
            "name": "hnsw",
            "engine": "faiss",
            "parameters": {
              "ef_construction": 128,
              "m": 24
            }
          }
        },
        "my_vector2": {
          "type": "knn_vector",
          "dimension": 4,
          "space_type": "innerproduct",
          "method": {
            "name": "hnsw",
            "engine": "faiss",
            "parameters": {
              "ef_construction": 256,
              "m": 48
            }
          }
        }
    }
  }
}
```
{% include copy-curl.html %}

在上述範例中，兩個 `knn_vector` 欄位都是使用方法定義來設定。此外，`knn_vector` 欄位也可以使用模型來設定。如需更多資訊，請參閱 [k-NN 向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/)。

對於 Faiss 和 Lucene 引擎，`knn_vector` 欄位最多支援 16,000 個維度的向量。您可以在 `dimension` 對應參數中設定維度數量。

在 OpenSearch 中，編解碼器（codec）負責處理索引的儲存與擷取。OpenSearch 使用自訂編解碼器將向量資料寫入原生程式庫索引，讓底層的 k-NN 搜尋程式庫能夠讀取這些資料。
{: .tip }

建立索引後，將資料新增至索引：

```json
POST _bulk
{ "index": { "_index": "my-knn-index-1", "_id": "1" } }
{ "my_vector1": [1.5, 2.5], "price": 12.2 }
{ "index": { "_index": "my-knn-index-1", "_id": "2" } }
{ "my_vector1": [2.5, 3.5], "price": 7.1 }
{ "index": { "_index": "my-knn-index-1", "_id": "3" } }
{ "my_vector1": [3.5, 4.5], "price": 12.9 }
{ "index": { "_index": "my-knn-index-1", "_id": "4" } }
{ "my_vector1": [5.5, 6.5], "price": 1.2 }
{ "index": { "_index": "my-knn-index-1", "_id": "5" } }
{ "my_vector1": [4.5, 5.5], "price": 3.7 }
{ "index": { "_index": "my-knn-index-1", "_id": "6" } }
{ "my_vector2": [1.5, 5.5, 4.5, 6.4], "price": 10.3 }
{ "index": { "_index": "my-knn-index-1", "_id": "7" } }
{ "my_vector2": [2.5, 3.5, 5.6, 6.7], "price": 5.5 }
{ "index": { "_index": "my-knn-index-1", "_id": "8" } }
{ "my_vector2": [4.5, 5.5, 6.7, 3.7], "price": 4.4 }
{ "index": { "_index": "my-knn-index-1", "_id": "9" } }
{ "my_vector2": [1.5, 5.5, 4.5, 6.4], "price": 8.9 }
```
{% include copy-curl.html %}

若要對資料執行 ANN 搜尋，請使用 `knn` 查詢：

```json
GET my-knn-index-1/_search
{
  "size": 2,
  "query": {
    "knn": {
      "my_vector2": {
        "vector": [2, 3, 5, 6],
        "k": 2
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 `my_vector2` 值最接近查詢向量的兩個文件：

```json
{
  "took": 36,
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
    "max_score": 84.7,
    "hits": [
      {
        "_index": "my-knn-index-1",
        "_id": "7",
        "_score": 84.7,
        "_source": {
          "my_vector2": [2.5, 3.5, 5.6, 6.7],
          "price": 5.5
        }
      },
      {
        "_index": "my-knn-index-1",
        "_id": "8",
        "_score": 82.2,
        "_source": {
          "my_vector2": [4.5, 5.5, 6.7, 3.7],
          "price": 4.4
        }
      }
    ]
  }
}
```

## 傳回的結果數量

在上述查詢中，`k` 是每個圖形的搜尋所傳回的鄰近點數量。`size` 參數指定查詢最終傳回的結果數量。

對於 Faiss 引擎，`k` 是分片中每個分段傳回的文件數量上限。對於 Lucene 引擎，`k` 是每個分片傳回的文件數量。`k` 的最大值為 10,000。

對於這兩種引擎，每個分片最多會將 `size` 個結果傳回給協調節點，因此協調節點最多會收到 `size * number of shards` 個結果。協調節點彙整從所有分片收到的結果後，查詢會傳回前 `size` 個結果。

下表提供在數種情境下，各引擎傳回結果數量的範例。在這些範例中，假設分段和分片中包含的文件數量足以傳回表格中指定的結果數量。

`size` 	| `k` | 主要分片數量 | 	每個分片的分段數量 | 傳回的結果數量（Faiss） | 傳回的結果數量（Lucene）
:--- | :--- | :--- | :--- | :--- | :---
10 |	1 |	1 |	4 |	4 | 1
10 | 10 |	1 |	4 |	10 | 10
10 |	1 |	2 |	4 |	8 | 2

只有在 `k` 小於 `size` 時，Faiss 傳回的結果數量才會與 Lucene 傳回的結果數量不同。若 `k` 與 `size` 相等，兩種引擎會傳回相同數量的結果。

若要傳回位於距離或分數閾值內的所有文件，請指定 `max_distance` 或 `min_score`，而非 `k`。如需更多資訊，請參閱[徑向搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/radial-search-knn/)。

## 從模型建立向量索引

部分演算法（例如 IVF）需要經過訓練的原生程式庫索引。為每個新分段進行訓練的成本很高，因此 OpenSearch 只訓練一次*模型*，再用它初始化每個新分段的原生程式庫索引。若要建立模型，請呼叫 [Train API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#train-a-model)，並傳入訓練資料的來源與模型的方法定義。訓練完成後，OpenSearch 會將模型儲存在 k-NN 模型系統索引中。編製索引期間，OpenSearch 會從該索引讀取模型以初始化分段。

若要訓練模型，您必須先有一個包含訓練資料的索引。訓練資料可以來自任何 `knn_vector` 欄位，只要其維度與您要建立的模型維度相符即可。訓練資料可以與您打算編製索引的資料相同，也可以來自另一個資料集。若要建立訓練索引，請傳送下列請求：

```json
PUT /train-index
{
  "settings": {
    "number_of_shards": 3,
    "number_of_replicas": 0
  },
  "mappings": {
    "properties": {
      "train-field": {
        "type": "knn_vector",
        "dimension": 4
      }
    }
  }
}
```
{% include copy-curl.html %}

請注意，索引設定中並未設定 `index.knn`。這可確保您不會為此索引建立原生程式庫索引。

將資料新增至訓練索引：

```json
POST _bulk
{ "index": { "_index": "train-index", "_id": "1" } }
{ "train-field": [1.5, 5.5, 4.5, 6.4]}
{ "index": { "_index": "train-index", "_id": "2" } }
{ "train-field": [2.5, 3.5, 5.6, 6.7]}
{ "index": { "_index": "train-index", "_id": "3" } }
{ "train-field": [4.5, 5.5, 6.7, 3.7]}
{ "index": { "_index": "train-index", "_id": "4" } }
{ "train-field": [1.5, 5.5, 4.5, 6.4]}
```
{% include copy-curl.html %}

將訓練資料編製索引後，呼叫 Train API：

```json
POST /_plugins/_knn/models/my-model/_train
{
  "training_index": "train-index",
  "training_field": "train-field",
  "dimension": 4,
  "description": "My model description",
  "method": {
    "name": "ivf",
    "engine": "faiss",
    "parameters": {
      "encoder": {
        "name": "pq",
        "parameters": {
          "code_size": 2,
          "m": 2
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含模型 ID：

```json
{
  "model_id": "my-model"
}
```

此範例僅用四個向量就能成功訓練，是因為它使用預設的 `nlist` 值 `4`，以及值為 `2` 的 `code_size`，因此至少需要 2<sup>2</sup> = 4 個訓練向量。如果您省略 `code_size` 或將其調高，就需要更多訓練資料。例如，省略 `code_size` 時需要超過 1,000 個訓練向量。如需方法參數及最少訓練向量數量的詳細資訊，請參閱 [IVF 訓練需求]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#ivf-training-requirements)。

Train API 會在訓練工作開始時立即傳回。若要檢查工作狀態，請使用 [Get Model API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#get-a-model)：

```json
GET /_plugins/_knn/models/my-model?filter_path=state
```
{% include copy-curl.html %}

模型訓練期間，回應會包含 `training` 狀態：

```json
{
  "state": "training"
}
```

訓練完成後，模型狀態會變更為 `created`。接著，您可以建立使用該模型初始化其原生程式庫索引的索引：

```json
PUT /target-index
{
  "settings": {
    "number_of_shards": 3,
    "number_of_replicas": 1,
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "target-field": {
        "type": "knn_vector",
        "model_id": "my-model"
      }
    }
  }
}
```
{% include copy-curl.html %}

最後，將您要搜尋的文件新增至索引：

```json
POST _bulk
{ "index": { "_index": "target-index", "_id": "1" } }
{ "target-field": [1.5, 5.5, 4.5, 6.4]}
{ "index": { "_index": "target-index", "_id": "2" } }
{ "target-field": [2.5, 3.5, 5.6, 6.7]}
{ "index": { "_index": "target-index", "_id": "3" } }
{ "target-field": [4.5, 5.5, 6.7, 3.7]}
{ "index": { "_index": "target-index", "_id": "4" } }
{ "target-field": [1.5, 5.5, 4.5, 6.4]}
```
{% include copy-curl.html %}

您可以用搜尋任何其他 `knn_vector` 欄位的相同方式搜尋 `target-field` 欄位。

IVF 方法會將向量分成 `nlist` 個清單（預設為 `4`），並在搜尋時只檢查每個分片中的 `nprobes` 個清單。由於 `nprobes` 預設為 `1`，搜尋傳回的結果可能少於 `k` 個。若要檢查更多清單，請在查詢的 `method_parameters` 中設定 `nprobes`。下列請求會檢查每個分片中的全部四個清單：

```json
GET /target-index/_search
{
  "query": {
    "knn": {
      "target-field": {
        "vector": [2.5, 3.5, 5.6, 6.7],
        "k": 2,
        "method_parameters": {
          "nprobes": 4
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含三個結果，多於 `k`：

```json
{
  "took": 20,
  "timed_out": false,
  "_shards": {
    "total": 3,
    "successful": 3,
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
        "_index": "target-index",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "target-field": [2.5, 3.5, 5.6, 6.7]
        }
      },
      {
        "_index": "target-index",
        "_id": "4",
        "_score": 0.1369863,
        "_source": {
          "target-field": [1.5, 5.5, 4.5, 6.4]
        }
      },
      {
        "_index": "target-index",
        "_id": "1",
        "_score": 0.1369863,
        "_source": {
          "target-field": [1.5, 5.5, 4.5, 6.4]
        }
      }
    ]
  }
}
```

結果數量超過 `k`，是因為 `k` 會分別限制每個分段的結果，而協調節點會合併所有分片的結果。如需詳細資訊，請參閱[傳回的結果數量](#number-of-returned-results)。

若未設定 `method_parameters`，相同的查詢只會檢查每個分片中的一個清單，且只傳回一個結果。如需詳細資訊，請參閱[在查詢中指定方法參數]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/#specifying-method-parameters-in-the-query)。
