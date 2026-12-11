---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "k-NN 向量"
nav_order: 90
has_children: true
parent: Supported field types
redirect_from:
  - /field-types/supported-field-types/knn-vector/
  - /mappings/supported-field-types/vector-field-types/
has_math: true
---

# k-NN 向量
**1.0 版推出**
{: .label .label-purple }

`knn_vector` 資料類型可讓您將向量匯入 OpenSearch 索引，並執行各種向量搜尋。`knn_vector` 欄位具備高度可設定性，可支援許多不同的向量工作負載。一般而言，您可以透過[提供方法定義](#method-definitions)或[指定模型 ID](#model-ids) 來建立 `knn_vector` 欄位。

## 範例

若要將 `my_vector` 對應為 `knn_vector`，請使用下列請求：

```json
PUT /test-index
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 3,
        "space_type": "l2"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 最佳化向量儲存空間

若要最佳化向量儲存空間，請指定 [`compression_level`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#compression-levels)。`1x` 和 `2x` 等級使用記憶體內搜尋，以最低延遲為最佳化目標。`4x` 以上的等級使用磁碟式搜尋，可減少記憶體使用量，並以最低成本為最佳化目標。如需更多資訊，請參閱[記憶體內與磁碟式搜尋]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#in-memory-and-disk-based-search)。下列請求會建立一個將向量壓縮 16 倍的欄位：


```json
PUT test-index
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "my_vector": {
        "type": "knn_vector",
        "dimension": 3,
        "space_type": "l2",
        "compression_level": "16x"
      }
    }
  }
}
```
{% include copy-curl.html %}


## 方法定義

[方法定義]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)適用於底層[近似 k-NN (ANN)]({{site.url}}{{site.baseurl}}/search-plugins/knn/approximate-knn/) 演算法不需要訓練的情況。例如，下列 `knn_vector` 欄位指定 ANN 搜尋應使用 HNSW 的 Faiss 實作。在編製索引期間，Faiss 會建立對應的 HNSW 分段檔案：

```json
PUT test-index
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
        "dimension": 1024,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "faiss",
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

您也可以在最上層指定 `space_type`：

```json
PUT test-index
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
        "dimension": 1024,
        "space_type": "l2",
        "method": {
          "name": "hnsw",
          "engine": "faiss",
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

## 模型 ID

當底層 ANN 演算法需要訓練步驟時，則使用模型 ID。先決條件是，必須使用 [Train API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#train-a-model) 建立模型。模型包含初始化原生程式庫分段檔案所需的資訊。若要為向量欄位設定模型，請指定 `model_id`：

```json
"my_vector": {
  "type": "knn_vector",
  "model_id": "my-model"
}
```

不過，如果您打算使用 [Painless]({{site.url}}{{site.baseurl}}/scripting/painless/) 指令碼或 k-NN 分數指令碼，則只需傳入 `dimension`：

```json
"my_vector": {
   "type": "knn_vector",
   "dimension": 128
 }
```

如需更多資訊，請參閱[從模型建立向量索引]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/approximate-knn/#building-a-vector-index-from-a-model)。

### 參數

下表列出 k-NN 向量欄位類型接受的參數。

參數 | 資料類型 | 說明 
:--- | :--- 
`type` | 字串 | 向量欄位類型。必須為 `knn_vector`。必要。
`dimension` | 整數 | 所使用向量的大小。有效值範圍為 [1, 16,000]。必要。
`data_type` | 字串 | 向量元素的資料類型。有效值為 `binary`、`byte`、`float` 和 `half_float`。選用。預設為 `float`。
`space_type` | 字串 | 用於計算向量之間距離的向量空間。有效值為 `l1`、`l2`、`linf`、`cosinesimil`、`innerproduct`、`hamming` 和 `hammingbit`。並非每種方法/引擎組合都支援所有空間。如需支援的空間清單，請參閱特定引擎的章節。注意：此值也可以在 `method` 中指定。選用。如需更多資訊，請參閱[空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)。 
`mode` | 字串 | 已棄用。請改為指定 `compression_level`。有效值為 `in_memory` 和 `on_disk`。選用。如需更多資訊，請參閱[`mode` 參數]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#the-mode-parameter)。 
`compression_level` | 字串 | 選取量化編碼器，依指定倍數減少向量的記憶體耗用量。有效值為 `1x`、`2x`、`4x`、`8x`、`16x` 和 `32x`。選用。如需更多資訊，請參閱[記憶體最佳化向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/)。 
`method` | 物件 | 在編製索引時用於組織向量資料、並在搜尋時用於搜尋向量資料的演算法。適用於 ANN 演算法不需要訓練的情況。選用。如需更多資訊，請參閱[方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)。 
`model_id` | 字串 | 已訓練模型的模型 ID。適用於 ANN 演算法需要訓練的情況。請參閱[模型 ID](#model-ids)。選用。

## 動態對應
**3.9 版推出**
{: .label .label-purple }

OpenSearch 可以在沒有明確對應的情況下，自動將欄位對應為 `knn_vector`。動態對應有兩種運作方式：使用 `knn_vector` 作為 `match_mapping_type` 的動態範本，或根據第一個編製索引的值自動推斷。

動態對應適用於任何尚未對應的欄位，新索引與現有索引皆適用。明確對應一律優先：如果欄位已經對應，動態對應就不會套用至該欄位。

`knn_vector` 欄位與所有其他動態對應的欄位一樣，遵循相同的 [`dynamic`]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/dynamic/) 對應參數。如果索引或父物件的 `dynamic` 設為 `strict`，OpenSearch 會拒絕任何包含未對應欄位的文件，因此不會建立 `knn_vector` 欄位。

動態對應預設為停用。若要啟用，請設定 [`knn.dynamic_mapping.enabled`]({{site.url}}{{site.baseurl}}/vector-search/settings/#cluster-settings) 叢集設定：

```json
PUT /_cluster/settings
{
  "persistent": {
    "knn.dynamic_mapping.enabled": true
  }
}
```
{% include copy-curl.html %}

動態對應只會建立 `knn_vector` 欄位，不會啟用近似 k-NN (ANN) 搜尋。支援的搜尋類型取決於您建立索引時 [`index.knn`]({{site.url}}{{site.baseurl}}/vector-search/settings/#index-settings) 設定的值：

- 如果 `index.knn` 為 `true`，OpenSearch 會建立欄位所需的資料結構，且同時支援精確與近似 k-NN 搜尋。
- 如果 `index.knn` 未設定或為 `false`，欄位仍會對應為 `knn_vector`，但僅支援精確 k-NN 搜尋。

如果您打算對動態對應的向量欄位執行 ANN 搜尋，請在建立索引時將 `index.knn` 設為 `true`。您無法在現有索引上啟用 ANN 搜尋。若要使用 ANN 搜尋，請將資料重新編製索引至以 `index.knn: true` 建立的新索引。
{: .warning}

### 動態範本

您可以在[動態範本]({{site.url}}{{site.baseurl}}/mappings/dynamic-templates/)中，將 `knn_vector` 指定為 `match_mapping_type`。當 OpenSearch 首次遇到相符的欄位時，會使用您提供的對應區塊，將該欄位對應為 `knn_vector`：

```json
PUT /knn-dyn-template
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "dynamic_templates": [
      {
        "vectors": {
          "match_mapping_type": "knn_vector",
          "mapping": {
            "type": "knn_vector"
          }
        }
      }
    ]
  }
}
```
{% include copy-curl.html %}

此範本未指定任何比對條件，因此會套用至索引中所有未對應的欄位，而不僅限於向量欄位。如果欄位的值不是數字陣列，OpenSearch 便無法推斷其維度，並會以 `Dimension value missing` 錯誤拒絕該文件。若要將範本限制於您的向量欄位，請加入 `match`、`match_pattern` 或 `path_match` 條件，例如 `"match": "*_vector"`。
{: .warning}

在相符的欄位編製索引之前，對應中只包含動態範本，而沒有 `properties` 物件。將包含 8 維向量的文件編製索引：

```json
POST /knn-dyn-template/_doc/1?refresh=true
{
  "vec_tmpl": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
}
```
{% include copy-curl.html %}

擷取對應，確認 `vec_tmpl` 已對應為維度為 8 的 `knn_vector`：

```json
GET /knn-dyn-template/_mapping
```
{% include copy-curl.html %}

回應現在包含 `vec_tmpl` 欄位：

```json
{
  "knn-dyn-template": {
    "mappings": {
      "dynamic_templates": [
        {
          "vectors": {
            "match_mapping_type": "knn_vector",
            "mapping": {
              "type": "knn_vector"
            }
          }
        }
      ],
      "properties": {
        "vec_tmpl": {
          "type": "knn_vector",
          "dimension": 8
        }
      }
    }
  }
}
```

您可以在 `mapping` 區塊中指定任何 `knn_vector` 參數（例如 `dimension`、`space_type`、`method` 或 `model_id`）。如果您指定了 `dimension`，或指定了可提供維度的 `model_id`，OpenSearch 會使用該值。如果兩者皆省略，OpenSearch 會根據第一個編製索引之向量的長度推斷維度。

由於 `match_mapping_type: "knn_vector"` 已隱含欄位類型，因此在 `mapping` 區塊中，`type: knn_vector` 為選用項目；若您省略，系統會自動加入。例如，下列範本等同於先前所示的 `dynamic_templates` 區塊：

```json
"dynamic_templates": [
  {
    "vectors": {
      "match_mapping_type": "knn_vector",
      "mapping": {}
    }
  }
]
```
{% include copy.html %}

由於範本已確立欄位類型，自動推斷所使用的陣列長度啟發式規則（於下一節說明）並不適用。任何符合範本的扁平數值陣列，無論長度為何，都會對應為 `knn_vector`。

### 自動推斷

當沒有任何動態範本相符時，OpenSearch 仍可根據欄位值推斷 `knn_vector` 對應。當未對應欄位的值為扁平數字陣列，且其長度為 8 的倍數、介於 128 到預設 k-NN 引擎所支援的最大維度（Faiss 為 16,000）之間時，該欄位會對應為 `knn_vector`。無論該欄位最終使用哪個引擎，推斷時都會套用此範圍限制。維度會設為陣列長度。長度超出此範圍或不是 8 的倍數的陣列，會對應為數值陣列。

自動推斷只會指定 `type` 和 `dimension`。其餘所有參數皆採用預設值：`faiss` 引擎、`hnsw` 方法、`l2` 空間類型，以及 `float` 資料類型。

例如，建立一個未對 `embedding` 定義對應、也沒有動態範本的索引。由於自動推斷不會啟用 ANN 搜尋，如果您打算對推斷出的欄位執行 ANN 搜尋，請將 `index.knn` 設為 `true`：

```json
PUT /knn-auto-infer
{
  "settings": {
    "index": {
      "knn": true
    }
  }
}
```
{% include copy-curl.html %}

將包含 768 維向量的文件編製索引。此範例中的陣列已截斷：

```json
POST /knn-auto-infer/_doc/1?refresh=true
{
  "embedding": [0.1, 0.2, 0.3, ..., 0.9]
}
```

擷取對應，確認 `embedding` 已對應為維度為 768 的 `knn_vector`：

```json
GET /knn-auto-infer/_mapping
```
{% include copy-curl.html %}

回應中包含推斷出的欄位：

```json
{
  "knn-auto-infer": {
    "mappings": {
      "properties": {
        "embedding": {
          "type": "knn_vector",
          "dimension": 768
        }
      }
    }
  }
}
```

自動推斷是一種依據資料形狀的啟發式規則，因此非向量的數值陣列（例如大量 ID 或測量值的清單）若長度恰好符合這些條件，也可能被對應為 `knn_vector`。由於維度在第一份文件之後即固定，後續陣列長度不同的文件會遭到拒絕。若要防止欄位被自動推斷為 `knn_vector`，請為其宣告明確的對應，或使用將該欄位對應為其他類型的動態範本。

### 限制

自動推斷與動態範本僅適用於個別的 `knn_vector` 欄位，絕不會建立 [`nested`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/) 父欄位。如果您將物件陣列編製索引至未對應的欄位（例如每個區塊各自的嵌入），該文件會遭到拒絕，因為內部的向量陣列無法在一般 `object` 父欄位下扁平化為單一 `knn_vector` 值：

```json
{
  "chunks": [
    { "my_vector": [0.1, 0.2, ...], "text": "..." },
    { "my_vector": [0.3, 0.4, ...], "text": "..." }
  ]
}
```

若要搜尋個別巢狀物件中的向量，請在建立索引時，將父欄位明確宣告為 `type: nested`。動態對應仍會對應 `nested` 父欄位下的內部 `knn_vector` 欄位。例如，建立索引並將 `chunks` 宣告為 `nested`：

```json
PUT /knn-nested-dyn
{
  "settings": {
    "index": {
      "knn": true
    }
  },
  "mappings": {
    "properties": {
      "chunks": { "type": "nested" }
    }
  }
}
```
{% include copy-curl.html %}

將文件編製索引，其內部 `embedding` 欄位為符合[自動推斷](#auto-inference)要求的扁平數值陣列。此範例中的陣列已截斷：

```json
POST /knn-nested-dyn/_doc/1?refresh=true
{
  "chunks": [
    { "embedding": [0.1, 0.1, ..., 0.1] },
    { "embedding": [0.2, 0.2, ..., 0.2] }
  ]
}
```

擷取對應，確認 `chunks.embedding` 的對應方式：

```json
GET /knn-nested-dyn/_mapping
```
{% include copy-curl.html %}

回應確認 `chunks` 仍為 `nested`，且 `chunks.embedding` 已對應為 `knn_vector`：

```json
{
  "knn-nested-dyn": {
    "mappings": {
      "properties": {
        "chunks": {
          "type": "nested",
          "properties": {
            "embedding": {
              "type": "knn_vector",
              "dimension": 128
            }
          }
        }
      }
    }
  }
}
```

## 後續步驟

- [空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)
- [方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)
- [記憶體最佳化向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/)
- [向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/)
- [k-NN 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/k-nn/)