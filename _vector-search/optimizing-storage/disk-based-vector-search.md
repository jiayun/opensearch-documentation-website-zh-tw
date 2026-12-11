---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "磁碟式向量搜尋"
nav_order: 20
parent: Optimizing vector storage
has_children: false
redirect_from:
  - /search-plugins/knn/disk-based-vector-search/
---

# 磁碟式向量搜尋
**於 2.17 版推出**
{: .label .label-purple}

針對記憶體有限的環境，OpenSearch 提供 _磁碟式向量搜尋_，可大幅降低向量工作負載的營運成本。磁碟式向量搜尋支援 [純量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/)（預設量化類型）與 [二進位量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/binary-quantization/)，以壓縮向量並降低記憶體需求。這項記憶體最佳化能節省大量記憶體，代價是搜尋延遲略為增加，但仍能維持良好的召回率。

若要使用磁碟式向量搜尋，請將向量欄位的 [`compression_level`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#compression-levels) 參數設為 `4x` 或更高。這些壓縮等級會將索引設定為在記憶體中保留量化向量，並在磁碟上保留完整精確度的向量。如需詳細資訊，請參閱 [記憶體內搜尋與磁碟式搜尋]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#in-memory-and-disk-based-search)。

## 建立磁碟式向量搜尋的索引

若要建立磁碟式向量搜尋的索引，請傳送下列請求：

```json
PUT my-vector-index
{
  "settings" : {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "my_vector_field": {
        "type": "knn_vector",
        "dimension": 8,
        "space_type": "innerproduct",
        "data_type": "float",
        "compression_level": "32x"
      }
    }
  }
}
```
{% include copy-curl.html %}

此請求會將索引設定為使用 `faiss` 引擎與 `hnsw` 方法。`32x` 壓縮等級可將向量所需的記憶體量減少為原來的 32 分之 1。為維持搜尋召回率，預設會啟用重新評分。在經磁碟最佳化的索引上執行的搜尋分為兩個階段：先搜尋壓縮後的索引，再使用從磁碟載入的完整精確度向量對結果重新評分。

若要降低壓縮等級，請在建立索引對應時將 `compression_level` 參數設為較低的值：

```json
PUT my-vector-index
{
  "settings" : {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "my_vector_field": {
        "type": "knn_vector",
        "dimension": 8,
        "space_type": "innerproduct",
        "data_type": "float",
        "compression_level": "16x"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需 `compression_level` 參數的詳細資訊，請參閱 [壓縮等級]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#compression-levels)。若使用 `4x` 壓縮，OpenSearch 會使用 `lucene` 引擎。
{: .note}

若您需要更精細的調整，可以在方法定義中覆寫其他 k-NN 參數。例如，若要提升召回率，請增加 `ef_construction` 參數的值：

```json
PUT my-vector-index
{
  "settings" : {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "my_vector_field": {
        "type": "knn_vector",
        "dimension": 8,
        "space_type": "innerproduct",
        "data_type": "float",
        "compression_level": "32x",
        "method": {
          "name": "hnsw",
          "parameters": {
            "ef_construction": 512
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

磁碟式向量搜尋僅適用於 `float` 與 `half_float` 資料類型。
{: .note}

## 匯入

您可以使用與一般向量索引相同的方式，將文件匯入經磁碟最佳化的向量索引。若要大量將多份文件編製索引，請傳送下列請求：

```json
POST _bulk
{ "index": { "_index": "my-vector-index", "_id": "1" } }
{ "my_vector_field": [1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5], "price": 12.2 }
{ "index": { "_index": "my-vector-index", "_id": "2" } }
{ "my_vector_field": [2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5], "price": 7.1 }
{ "index": { "_index": "my-vector-index", "_id": "3" } }
{ "my_vector_field": [3.5, 3.5, 3.5, 3.5, 3.5, 3.5, 3.5, 3.5], "price": 12.9 }
{ "index": { "_index": "my-vector-index", "_id": "4" } }
{ "my_vector_field": [4.5, 4.5, 4.5, 4.5, 4.5, 4.5, 4.5, 4.5], "price": 1.2 }
{ "index": { "_index": "my-vector-index", "_id": "5" } }
{ "my_vector_field": [5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5, 5.5], "price": 3.7 }
{ "index": { "_index": "my-vector-index", "_id": "6" } }
{ "my_vector_field": [6.5, 6.5, 6.5, 6.5, 6.5, 6.5, 6.5, 6.5], "price": 10.3 }
{ "index": { "_index": "my-vector-index", "_id": "7" } }
{ "my_vector_field": [7.5, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5], "price": 5.5 }
{ "index": { "_index": "my-vector-index", "_id": "8" } }
{ "my_vector_field": [8.5, 8.5, 8.5, 8.5, 8.5, 8.5, 8.5, 8.5], "price": 4.4 }
{ "index": { "_index": "my-vector-index", "_id": "9" } }
{ "my_vector_field": [9.5, 9.5, 9.5, 9.5, 9.5, 9.5, 9.5, 9.5], "price": 8.9 }
```
{% include copy-curl.html %}

## 搜尋

搜尋的執行方式也與其他索引組態相同。主要差異在於，對於 `32x` 壓縮等級，rescore 參數的預設 `oversample_factor` 為 `2.0`。如需詳細資訊，請參閱 [將量化結果重新評分為完整精確度]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#rescoring-quantized-results-to-full-precision)。若要在經磁碟最佳化的索引上執行向量搜尋，請提供搜尋向量：

```json
GET my-vector-index/_search
{
  "query": {
    "knn": {
      "my_vector_field": {
        "vector": [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5],
        "k": 5
      }
    }
  }
}
```
{% include copy-curl.html %}

與其他索引組態相同，您可以在搜尋請求中覆寫 k-NN 參數：

```json
GET my-vector-index/_search
{
  "query": {
    "knn": {
      "my_vector_field": {
        "vector": [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5],
        "k": 5,
        "method_parameters": {
            "ef_search": 512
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

[徑向搜尋]({{site.url}}{{site.baseurl}}/search-plugins/knn/radial-search-knn/) 不支援使用 `4x` 壓縮的磁碟式向量搜尋。
{: .note}

## 以模型為基礎的索引

對於 [以模型為基礎的索引]({{site.url}}{{site.baseurl}}/search-plugins/knn/approximate-knn/#building-a-vector-index-from-a-model)，您可以在訓練請求中指定 `compression_level` 參數，方式與建立索引時指定此參數相同。若您未指定 `method`，訓練會使用 [Faiss IVF 方法]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#ivf-parameters)。若要執行 Train API，請傳送下列請求：

```json
POST /_plugins/_knn/models/test-model/_train
{
    "training_index": "train-index-name",
    "training_field": "train-field-name",
    "dimension": 8,
    "max_training_vector_count": 1200,
    "search_size": 100,
    "description": "My model",
    "space_type": "innerproduct",
    "compression_level": "32x"
}
```
{% include copy-curl.html %}

此命令假設訓練資料已匯入 `train-index-name` 索引。如需詳細資訊，請參閱 [從模型建置向量索引]({{site.url}}{{site.baseurl}}/search-plugins/knn/approximate-knn/#building-a-vector-index-from-a-model)。
{: .note}


## 後續步驟

- [二進位量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/binary-quantization/)
- [記憶體最佳化向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/)
- [k-NN 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/)