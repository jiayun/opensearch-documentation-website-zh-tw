---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立向量索引"
nav_order: 20
redirect_from:
  - /vector-search/creating-a-vector-db/
  - /search-plugins/knn/knn-index/
---

# 建立向量索引

向量索引會將向量儲存在 `knn_vector` 欄位中，讓您能對這些向量執行向量搜尋。所有向量索引都具有相同的核心組態。其餘組態則取決於您是匯入自行產生的向量，還是讓 OpenSearch 在匯入期間從您的資料產生嵌入。

開始之前，請先檢視產生嵌入的各種選項，以協助您決定適合您使用案例的選項。如需詳細資訊，請參閱[準備向量]({{site.url}}{{site.baseurl}}/vector-search/getting-started/vector-search-options/)。
{: .tip}

## 基本向量索引

若要建立向量索引，請在索引 `settings` 中將 `index.knn` 設定設為 `true`，並定義 `knn_vector` 欄位：

```json
PUT /test-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 3,
        "space_type": "l2",
        "compression_level": "32x",
        "method": {
          "name": "hnsw"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

上述請求會設定向量索引的下列元素：

1. `index.knn` 索引設定會為該索引啟用 k 最近鄰 (k-NN) 搜尋。
1. `knn_vector` 欄位會儲存向量資料。根據預設，`knn_vector` 欄位會儲存浮點數向量。若要減少儲存空間，您可以將該欄位的 `data_type` 設為 `half_float`、`byte` 或 `binary`。如需詳細資訊，請參閱 [k-NN 向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/)。
1. `dimension` 參數必須與您匯入之向量的維度數相符。
1. 選用的 `space_type` 參數會指定用於相似度比較的距離度量，例如 `l2`（歐氏距離）或 `cosinesimil`。如需詳細資訊，請參閱[空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)。
1. 選用的 `compression_level` 參數可減少向量所使用的記憶體。如需詳細資訊，請參閱[最佳化向量儲存空間]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/)。
1. 選用的 `method` 參數會指定編製索引的演算法，例如 HNSW 或 IVF。這是進階設定。如需詳細資訊，請參閱[方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)。

## 實作選項

請根據您產生向量的方式，選擇下列其中一個實作選項：

- [儲存原始向量或在 OpenSearch 外部產生的嵌入](#storing-raw-vectors-or-embeddings-generated-outside-of-opensearch)：將預先產生的嵌入或原始向量匯入您的索引，以進行原始向量搜尋。
- [在匯入期間將資料轉換為嵌入](#converting-data-to-embeddings-during-ingestion)：匯入文字，並在 OpenSearch 中將其轉換為向量嵌入，以便使用機器學習 (ML) 模型執行語意搜尋。

下表摘要說明各支援使用案例在索引組態上的主要差異。

| 選項 | 向量欄位類型 | 資料匯入管線 | 轉換 | 使用案例 |
| :--- | :--- | :--- | :--- | :--- |
| 儲存原始向量或在 OpenSearch 外部產生的嵌入 | [`knn_vector`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/) | 非必要 | 直接匯入 | 原始向量搜尋 |
| 在匯入期間將資料轉換為嵌入 | [`knn_vector`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/) | 必要 | 自動產生的向量 | AI 搜尋。在 OpenSearch 中產生嵌入可減少您需要執行的資料預先處理工作。 |

## 儲存原始向量或在 OpenSearch 外部產生的嵌入

若要將原始向量匯入索引，請設定向量欄位（在此請求中為 `my_vector`）並指定其 `dimension`：

```json
PUT /my-raw-vector-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

## 在匯入期間將資料轉換為嵌入

若要在匯入期間自動產生嵌入，請設定包含嵌入模型之模型 ID 的[資料匯入管線]({{site.url}}{{site.baseurl}}/ingest-pipelines/)。如需設定模型的詳細資訊，請參閱[整合 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/)。

請指定 `field_map`，以定義輸入文字的來源欄位，以及用於儲存嵌入的目標欄位。在此範例中，`input_text` 欄位中的文字會轉換為嵌入，並儲存在 `output_embedding` 中：

```json
PUT /_ingest/pipeline/auto-embed-pipeline
{
  "description": "AI search ingest pipeline that automatically converts text to embeddings",
  "processors": [
    {
      "text_embedding": {
        "model_id": "<model_id>",
        "field_map": {
          "input_text": "output_embedding"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱[文字嵌入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/text-embedding/)。

建立索引時，請將該管線指定為 `default_pipeline`。將 `dimension` 參數設為模型所產生之嵌入的維度數。下列範例使用會產生 768 維嵌入的模型：

```json
PUT /my-ai-search-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "auto-embed-pipeline"
  },
  "mappings": {
    "properties": {
      "input_text": {
        "type": "text"
      },
      "output_embedding": {
        "type": "knn_vector",
        "dimension": 768
      }
    }
  }
}
```
{% include copy-curl.html %}

## 使用稀疏向量

OpenSearch 也支援稀疏向量，您可以將其儲存在 `rank_features` 或 `sparse_vector` 欄位中。如需詳細資訊，請參閱[神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-search/)。

## 後續步驟

- [將資料匯入向量索引]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/)
- [k-NN 向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/)
- [方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)