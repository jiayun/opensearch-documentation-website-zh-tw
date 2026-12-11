---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "方法與引擎"
parent: k-NN vector
grand_parent: Supported field types
redirect_from:
  - /field-types/supported-field-types/knn-methods-engines/
nav_order: 20
---

# 方法與引擎

_方法_ 定義了在[近似 k-NN 搜尋]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/approximate-knn/)中，於編製索引時用來組織向量資料、於搜尋時用來搜尋該資料的演算法。

OpenSearch 支援下列方法：

- **Hierarchical Navigable Small World (HNSW)**（階層式可導覽小世界）會在向量之間建立連線的階層式圖形結構。如需此演算法的詳細資訊，請參閱[使用階層式可導覽小世界圖進行高效率且穩健的近似最近鄰搜尋](https://arxiv.org/abs/1603.09320)。
- **Inverted File Index (IVF)**（反向檔案索引）會根據分群結果將向量組織到多個桶 (bucket) 中，並在搜尋時只搜尋其中一部分桶。

_引擎_ 是實作這些方法的程式庫。不同的引擎可以實作相同的方法，有時會具有不同的最佳化或特性。例如，所有支援的引擎都實作了 HNSW，且各有其優勢。

OpenSearch 支援下列引擎：
- [**Lucene**](#lucene-engine)：原生搜尋程式庫，提供具備高效篩選功能的 HNSW 實作
- [**Faiss**](#faiss-engine)（Facebook AI Similarity Search）：完整的程式庫，同時實作 HNSW 與 IVF 方法，並提供額外的向量壓縮選項
- [**NMSLIB**](#nmslib-engine-deprecated)（Non-Metric Space Library）：HNSW 的舊版實作（現已棄用）
- [**JVector**](#jvector-engine)：以純 Java 實作的 DiskANN 式搜尋，使用 `disk_ann` 方法，支援並行插入、增量合併及原生乘積量化（product quantization, PQ），可透過 [`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)取得

## 方法定義範例

方法定義包含下列元件：

- 方法的 `name`（例如 `hnsw` 或 `ivf`）
- 建置該方法所針對的 `space_type`（例如 `l2` 或 `cosinesimil`）
- 將實作該方法的 `engine`（例如 `faiss` 或 `lucene`）
- 該實作專屬 `parameters` 的對照表

下列範例設定了一個 `hnsw` 方法，使用 `l2` 空間類型、`faiss` 引擎及方法專屬參數：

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
            "ef_construction": 128,
            "m": 24
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

並非每種方法／引擎組合都支援每一種空間。如需支援的空間清單，請參閱特定引擎的章節。
{: .note}

## 通用參數

下列參數適用於所有方法定義。

對應參數 | 必要 | 預設 | 建立索引後可更新 | 說明
:--- | :--- | :--- | :--- | :---
`name` | 是 | N/A | 否 | 最近鄰方法。有效值為 `hnsw`、`ivf`、`flat` 和 `disk_ann`。並非每種引擎組合都支援每一種方法。如需支援的方法清單，請參閱特定引擎的章節。
`space_type` | 否 | `l2` | 否 | 用於計算向量之間距離的向量空間。有效值為 `l1`、`l2`、`linf`、`cosinesimil`、`innerproduct`、`hamming` 和 `hammingbit`。並非每種方法／引擎組合都支援每一種空間。如需支援的空間清單，請參閱特定引擎的章節。注意：此值也可以在對應的最上層指定。如需詳細資訊，請參閱[空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)。
`engine` | 否 | `faiss`  | 否 | 用於編製索引與搜尋的近似 k-NN 程式庫。有效值為 `faiss`、`lucene`、`nmslib`（已棄用）及 `jvector`（需要 [`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)）。
`parameters` | 否 | `null` | 否 | 最近鄰方法使用的參數。如需詳細資訊，請參閱特定引擎的章節。

## Lucene 引擎

Lucene 引擎直接在 Lucene 中提供向量搜尋的原生實作。它提供高效的篩選功能，非常適合規模較小的部署。

### 支援的方法

Lucene 引擎支援下列方法。

方法名稱 | 需要訓練 | 支援的空間 
:--- | :--- |:---
[`hnsw`](#hnsw-parameters) | 否 | `l2`、`cosinesimil`、`innerproduct`（OpenSearch 2.13 及更新版本支援） 
[`flat`](#flat-parameters) | 否 | `l2`、`cosinesimil`、`innerproduct`（OpenSearch 3.6 及更新版本支援） 

#### HNSW 參數

HNSW 方法支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可更新 | 說明
:--- | :--- | :--- | :--- | :---
`ef_construction` | 否 | 100 | 否 | 建立 k-NN 圖形時所使用的動態清單大小。值越高，圖形越精確，但編製索引的速度越慢。<br>注意：Lucene 內部使用 `beam_width` 一詞，但 OpenSearch 文件為了保持一致而使用 `ef_construction`。
`m` | 否 | 16 | 否 | 為每個新元素建立的雙向連結數量。會大幅影響記憶體耗用量。請將值保持在 `2` 到 `100` 之間。<br>注意：Lucene 內部使用 `max_connections` 一詞，但 OpenSearch 文件為了保持一致而使用 `m`。

Lucene HNSW 實作會忽略 `ef_search`，並將其動態設定為搜尋請求中「k」的值。因此，使用 Lucene 引擎時，不需要為 `ef_search` 進行任何設定。
{: .note}

在 OpenSearch 2.11 或更早版本中建立的索引，仍會使用先前的 `ef_construction` 值（`512`）。
{: .note}

### 組態範例

```json
"method": {
    "name": "hnsw",
    "engine": "lucene",
    "parameters": {
        "m": 2048,
        "ef_construction": 245
    }
}
```

#### Flat 參數

`flat` 方法不支援任何方法層級的參數。若要選取套用至向量的純量量化，請在 `knn_vector` 對應上設定 `compression_level` 欄位。`flat` 方法支援 `32x`、`16x` 及 `8x` 壓縮等級，分別對應 1 位元、2 位元及 4 位元純量量化。若未指定 `compression_level`，`flat` 預設為 `32x`。

`flat` 方法與引擎無關，且不接受 `engine` 參數。若在 `flat` 方法的方法層級或欄位層級指定 `engine`，將導致索引建立失敗。在 OpenSearch 3.8 或更早版本中建立的索引不受影響。
{: .important}

如需詳細資訊，請參閱[使用純量量化進行精確搜尋]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/exact-search-scalar-quantization/)。

### 組態範例

```json
"method": {
    "name": "flat"
}
```

## Faiss 引擎

Faiss 引擎提供進階的向量索引功能，支援多種方法與編碼選項，可最佳化記憶體使用量與搜尋效能。

### 支援的方法

Faiss 引擎支援下列方法。

方法名稱 | 需要訓練 | 支援的空間 
:--- | :--- |:---
[`hnsw`](#hnsw-parameters-1) | 否 | `l2`、`innerproduct`（使用 [PQ](#pq-parameters) 時無法使用）、`hamming` 及 `cosinesimil`（OpenSearch 2.19 及更新版本支援）。
[`ivf`](#ivf-parameters) | 是 | `l2`、`innerproduct`、`hamming`（OpenSearch 2.16 版及更新版本支援二進位向量。如需詳細資訊，請參閱[二進位 k-NN 向量]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized#binary-vectors)）、`cosinesimil`（OpenSearch 2.19 及更新版本支援）。

搭配 Faiss 引擎使用 `cosinesimil` 時，由於 Faiss 在內部會對正規化後的向量使用內積，因此向量會在編製索引期間自動正規化為單位長度。因此，儲存的向量值會與輸入值不同。
{: .important}

#### HNSW 參數

`hnsw` 方法支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可否更新 | 說明
:--- | :--- | :--- | :--- | :---
`ef_search` | 否 | 100 | 否 | k-NN 搜尋期間所使用的動態清單大小。值越高，搜尋越準確但速度越慢。對於 `compression_level` 為 `8x`、`16x` 或 `32x` 的欄位，預設值為 `256`。如需詳細資訊，請參閱[壓縮層級]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#compression-levels)。
`ef_construction` | 否 | 100 | 否 | 建立 k-NN 圖形期間所使用的動態清單大小。值越高，圖形越準確，但編製索引的速度越慢。對於 `compression_level` 為 `8x`、`16x` 或 `32x` 的欄位，預設值為 `256`。如需詳細資訊，請參閱[壓縮層級]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#compression-levels)。
`m` | 否 | 16 | 否 | 外掛程式為每個新元素建立的雙向連結數量。增加或減少此值可能會對記憶體使用量造成很大的影響。請將此值保持在 `2` 到 `100` 之間。
`encoder` | 否 | flat | 否 | 用於編碼向量的編碼器定義。編碼器可以減少索引的記憶體使用量，但會犧牲搜尋準確度。

在 OpenSearch 2.11 版或更早版本中建立的索引，仍會使用先前的 `ef_construction` 值（`512`）。
{: .note}

#### IVF 參數

IVF 方法支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可否更新 | 說明
:--- | :--- | :--- | :--- | :---
`nlist` | 否 | 4 | 否 | 要將向量分割到的桶 (bucket) 數量。值越高可能會提高準確度，但也會增加記憶體使用量和訓練延遲。
`nprobes` | 否 | 1 | 否 | 查詢期間要搜尋的桶數量。值越高，搜尋越準確但速度越慢。
`encoder` | 否 | flat | 否 | 用於編碼向量的編碼器定義。

如需這些參數的詳細資訊，請參閱 [Faiss 文件](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)。

### IVF 訓練需求

IVF 演算法需要訓練步驟。若要建立使用 IVF 的索引，您需要使用 [Train API]({{site.url}}{{site.baseurl}}/vector-search/api/knn#train-a-model) 訓練模型，並傳入 IVF 方法定義。IVF 至少需要 `nlist` 個訓練資料點，但我們建議[您使用更多資料點](https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index#how-big-is-the-dataset)。訓練資料可以與您打算編製索引的資料相同，也可以來自另一個資料集。

如果該方法使用 `pq` 編碼器，訓練資料也必須至少包含 2<sup>`code_size`</sup> 個向量，例如，`code_size` 為 `8` 時需要 256 個向量。如果您未指定 `code_size`，訓練資料必須包含超過 1,000 個向量。Train API 會拒絕不符合 `pq` 最低要求的請求。如果訓練向量少於 `nlist`，訓練會開始，但模型會進入 `failed` 狀態。

### 支援的編碼器

您可以使用編碼器來減少向量索引的記憶體使用量，但會犧牲搜尋準確度。

OpenSearch 支援 Faiss 程式庫中的下列編碼器。

編碼器名稱 | 需要訓練 | 說明
:--- | :--- | :---
`flat`（預設） | 否 | 將向量編碼為浮點數陣列。此編碼不會減少記憶體使用量。
[`pq`](#pq-parameters) | 是 | PQ 是 _乘積量化_（product quantization）的縮寫，是一種有損壓縮技術，使用分群將向量編碼為固定的位元組大小，目標是盡可能減少 k-NN 搜尋準確度的下降。概括而言，向量會被分割為 `m` 個子向量，然後每個子向量會以一個 `code_size` 位元的編碼表示，該編碼取自訓練期間產生的編碼簿。如需乘積量化的詳細資訊，請參閱[這篇部落格文章](https://medium.com/dotstar/understanding-faiss-part-2-79d90b1e5388)。
[`sq`](#sq-parameters) | 否 | _純量量化_（scalar quantization）的縮寫。使用 `sq` 編碼器將 32 位元浮點數向量量化為較低位元的表示法。對於 16 位元量化，`fp16` 類型會使用 SQFP16 Faiss 編碼器將向量量化為 16 位元浮點數，而 `bf16` 類型會將向量量化為 bfloat16 值。此編碼器能以極小的精確度損失減少記憶體使用量，並透過 SIMD 最佳化（在 x86 架構上使用 AVX2，或在 ARM64 架構上使用 Neon）提升效能。如需詳細資訊，請參閱 [Faiss 純量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/)。

#### PQ 參數

`pq` 編碼器支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可否更新 | 說明
:--- | :--- | :--- | :--- | :---
`m` | 否 | `1` | 否 |  決定要將向量分割成的子向量數量。子向量會彼此獨立編碼。此向量維度必須可被 `m` 整除。最大值為 1,024。
`code_size` | 否 | `8` | 否 | 決定要將子向量編碼成的位元數。最大值為 `8`。對於 `ivf`，此值必須小於或等於 `8`。對於 `hnsw`，此值必須為 `8`。

`hnsw` 方法在 OpenSearch 2.10 版及更新版本中支援 `pq` 編碼器。搭配 `hnsw` 方法使用的 `pq` 編碼器，其 `code_size` 參數必須為 **8**。
{: .important}

#### SQ 參數

`sq` 編碼器支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可否更新 | 說明
:--- |:---------|:--------| :--- | :---
`type` | 否       | `fp16`  | 否 |  用於將 32 位元浮點數向量編碼為對應類型的純量量化類型。有效值為 `fp16` 和 `bf16`。對於 `fp16` 編碼器，向量值必須在 [-65504.0, 65504.0] 範圍內。`bf16` 編碼器接受任何有限的 32 位元浮點數值。僅支援 16 位元量化。
`clip` | 否       | `false` | 否 | 對於 `fp16` 編碼器類型，若為 `true`，超出支援範圍的向量值會經過捨入，使其落在範圍內。若為 `false`，只要有任何向量值超出支援範圍，請求就會遭到拒絕。將 `clip` 設定為 `true` 可能會降低召回率。對於 `bf16`，將 `clip` 設定為 `true` 會遭到拒絕；設定為 `false` 則沒有作用。僅支援 16 位元量化。
`bits` | 是      | 無    | 否 | 用於量化每個 32 位元浮點數向量維度的位元數。有效值為 `1`、`2`、`4` 和 `16`。

如需詳細資訊與範例，請參閱[使用 Faiss 純量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/)。

### SIMD 最佳化

如果底層硬體支援 SIMD 指令，OpenSearch 即支援[單一指令多重資料 (SIMD)](https://en.wikipedia.org/wiki/Single_instruction,_multiple_data) 處理。SIMD 預設僅在 Linux 機器上、且僅針對 Faiss 引擎提供支援。SIMD 架構可提升編製索引的輸送量並降低搜尋延遲，進而提升整體效能。OpenSearch 使用下列指令集：

- ARM64 架構上的 Neon。
- x64 架構上的 AVX2 和 AVX-512。
- Intel Sapphire Rapids 或更新世代處理器上的進階 AVX-512 指令，可提升漢明距離計算的效能。在這些處理器上，OpenSearch 也會使用 AVX-512 BF16 指令，加速以 [`bf16` 編碼器類型]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/#the-bf16-encoder)量化之向量的內積計算，並使用 AVX-512 FP16 指令，加速以 [`fp16` 編碼器類型]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/#the-fp16-encoder)量化之向量的餘弦相似度計算。

僅當向量維度為 8 的倍數時，才適用 SIMD 最佳化。
{: .note}

<!-- vale off -->
#### x64 架構
<!-- vale on -->

對於 x64 架構，下列版本的 Faiss 程式庫會隨成品一起建置與發行：

- `libopensearchknn_faiss_avx512_spr.so`：包含適用於較新世代處理器之進階 AVX-512 SIMD 指令的 Faiss 程式庫，可在 AWS 等公有雲的 c/m/r 7i 或更新執行個體上使用。
- `libopensearchknn_faiss_avx512.so`：包含 AVX-512 SIMD 指令的 Faiss 程式庫。
- `libopensearchknn_faiss_avx2.so`：包含 AVX2 SIMD 指令的 Faiss 程式庫。
- `libopensearchknn_faiss.so`：不含 SIMD 指令的未最佳化 Faiss 程式庫。

使用 Faiss 程式庫時，效能排名如下：進階 AVX-512 > AVX-512 > AVX2 > 未最佳化。
{: .note }

如果您的硬體支援進階 AVX-512 (spr)，OpenSearch 會在執行階段載入 `libopensearchknn_faiss_avx512_spr.so` 程式庫。

如果您的硬體支援 AVX-512，OpenSearch 會在執行階段載入 `libopensearchknn_faiss_avx512.so` 程式庫。

如果您的硬體支援 AVX2 但不支援 AVX-512，OpenSearch 會在執行階段載入 `libopensearchknn_faiss_avx2.so` 程式庫。

若要停用進階 AVX-512（適用於 Sapphire Rapids 或更新世代處理器）、AVX-512 及 AVX2 SIMD 指令，並載入未最佳化的 Faiss 程式庫（`libopensearchknn_faiss.so`），請在 `opensearch.yml` 中將 `knn.faiss.avx512_spr.disabled`、`knn.faiss.avx512.disabled` 和 `knn.faiss.avx2.disabled` 靜態設定指定為 `true`（預設情況下，這些設定皆為 `false`）。

請注意，若要更新靜態設定，您必須停止叢集、變更設定，然後重新啟動叢集。如需詳細資訊，請參閱[靜態設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/#static-settings)。

#### ARM64 架構

對於 ARM64 架構，僅建置與發行一個可提升效能的 Faiss 程式庫（`libopensearchknn_faiss.so`）。此程式庫包含 Neon SIMD 指令，且無法停用。

### 組態範例

下列範例使用 `ivf` 方法，但未指定編碼器（預設情況下，OpenSearch 使用 `flat` 編碼器）：

```json
"method": {
  "name":"ivf",
  "engine":"faiss",
  "parameters":{
    "nlist": 4,
    "nprobes": 2
  }
}
```

下列範例使用搭配 `pq` 編碼器的 `ivf` 方法：

```json
"method": {
  "name":"ivf",
  "engine":"faiss",
  "parameters":{
    "encoder":{
      "name":"pq",
      "parameters":{
        "code_size": 8,
        "m": 8
      }
    }
  }
}
```

下列範例使用 `hnsw` 方法，但未指定編碼器（預設情況下，OpenSearch 使用 `flat` 編碼器）：

```json
"method": {
  "name":"hnsw",
  "engine":"faiss",
  "parameters":{
    "ef_construction": 256,
    "m": 8
  }
}
```

下列範例示範如何設定搭配 `sq` 編碼器的 `ivf` 方法，使用 16 位元量化並停用裁剪：

```json
"method": {
  "name":"ivf",
  "engine":"faiss",
  "parameters":{
    "encoder": {
      "name": "sq",
      "parameters": {
        "bits": 16,
        "clip": false
      }
    },
    "nprobes": 2
  }
}
```

下列範例示範如何設定搭配 `sq` 編碼器的 `hnsw` 方法，使用 1 位元量化：

```json
"method": {
  "name":"hnsw",
  "engine":"faiss",
  "parameters":{
    "encoder": {
      "name": "sq",
      "parameters": {
        "bits": 1
      }
    },
    "ef_construction": 512,
    "m": 16
  }
}
```

下列範例示範如何設定搭配 `sq` 編碼器的 `hnsw` 方法，使用 16 位元量化並啟用裁剪：

```json
"method": {
  "name":"hnsw",
  "engine":"faiss",
  "parameters":{
    "encoder": {
      "name": "sq",
      "parameters": {
        "bits": 16,
        "clip": true
      }  
    },    
    "ef_construction": 256,
    "m": 8
  }
}
```

## NMSLIB 引擎（已淘汰）

Non-Metric Space Library (NMSLIB) 引擎是 OpenSearch 中最早的向量搜尋實作之一。此引擎雖然仍受支援，但已淘汰，建議改用 Faiss 和 Lucene 引擎。

### 支援的方法

NMSLIB 引擎支援下列方法。

方法名稱 | 需要訓練 | 支援的空間
:--- | :--- | :---
[`hnsw`](#hnsw-parameters-2) | 否 | `l2`、`innerproduct`、`cosinesimil`、`l1`、`linf`

#### HNSW 參數

HNSW 方法支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可更新 | 說明
:--- | :--- | :--- | :--- | :---
`ef_construction` | 否 | 100 | 否 | 建立 k-NN 圖形期間所使用之動態清單的大小。值越高，圖形越精確，但編製索引的速度越慢。
`m` | 否 | 16 | 否 | 為每個新元素建立的雙向連結數目。會大幅影響記憶體使用量。請保持在 `2` 與 `100` 之間。

對於 NMSLIB（已淘汰），*ef_search* 是在[索引設定]({{site.url}}{{site.baseurl}}/vector-search/settings/#index-settings)中設定。
{: .note}

在 OpenSearch 2.11 版或更早版本中建立的索引，仍會使用先前的 `ef_construction` 值（`512`）。
{: .note}

### 組態範例

```json
"method": {
    "name": "hnsw",
    "engine": "nmslib",
    "space_type": "l2",
    "parameters": {
        "ef_construction": 100,
        "m": 16
    }
}
```

## JVector 引擎

`jvector` 引擎以純 Java 實作 DiskANN 風格的近似最近鄰搜尋，不依賴 Java Native Interface (JNI)。此引擎未包含在任何 OpenSearch 發行版本中，而是由 `opensearch-jvector` 外掛程式提供，且該外掛程式無法與 `opensearch-knn` 安裝在同一個叢集中。如需安裝說明，請參閱 [OpenSearch JVector 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/#installation)。

### 支援的方法

`jvector` 引擎支援下列方法。

方法名稱 | 需要訓練 | 支援的空間
:--- | :--- | :---
[`disk_ann`](#diskann-parameters) | 否 | `l2`、`cosinesimil`、`innerproduct`

#### DiskANN 參數

`disk_ann` 方法支援下列參數。

參數名稱 | 必要 | 預設 | 建立索引後可否更新 | 說明
:--- | :--- | :--- | :--- | :---
`m` | 否 | `16` | 否 | 每個節點的雙向連結數。值越高可提升召回率，但會增加索引大小。
`ef_construction` | 否 | `100` | 否 | 建構圖形期間使用的候選清單大小。值越高可提升召回率，但會減慢匯入速度。
`advanced.alpha` | 否 | `1.2` | 否 | 鄰居選擇的多樣性因子。
`advanced.neighbor_overflow` | 否 | `1.2` | 否 | 鄰居清單的溢位因子。
`advanced.hierarchy_enabled` | 否 | `false` | 否 | 是否啟用階層式圖形結構。
`advanced.num_pq_subspaces` | 否 | 依向量維度而定（請參閱[下表](#num-pq-subspaces)） | 否 | PQ 子空間的數量。不得超過向量維度數，且設為維度的因數時效果最佳。值越高，壓縮程度越低，但可提升召回率。
`advanced.min_batch_size_for_quantization` | 否 | `1024` | 否 | 訓練量化前所需的文件數。
`advanced.leading_segment_merge_disabled` | 否 | `false` | 是 | 是否防止前導分段在強制合併期間被重建。

<p id="num-pq-subspaces"> </p>

下表列出各向量維度對應的 `advanced.num_pq_subspaces` 預設值。

向量維度 | 預設 PQ 子空間數量
:--- | :---
`384` | `96`
`768` | `192`
`1536` | `192`
`3072` | `384`

### 空間類型

`space_type` 參數決定用來比較向量的距離度量。下表列出 `jvector` 引擎支援的空間類型。如需更多資訊，請參閱[空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)。

空間類型 | 距離度量 | 使用案例
:--- | :--- | :---
`l2`（預設） | 歐氏距離（L2 範數） | 對原始座標進行一般用途搜尋
`cosinesimil` | 餘弦相似度 | 文字嵌入，其方向比大小更重要
`innerproduct` | 點積（內積） | 大小具有意義的嵌入，例如由雙編碼器模型產生的嵌入

### 組態範例

```json
"method": {
  "name": "disk_ann",
  "engine": "jvector",
  "space_type": "l2",
  "parameters": {
    "m": 16,
    "ef_construction": 100
  }
}
```

## 選擇合適的方法與引擎

建置 `knn_vector` 欄位時，有多種選項可供選擇。若要選取正確的方法與參數，您應先了解工作負載的需求，以及您願意做出哪些取捨。需要考量的因素包括 (1) 查詢延遲、(2) 查詢品質、(3) 記憶體限制，以及 (4) 編製索引延遲。

如果記憶體不是問題，HNSW 能在查詢延遲與查詢品質之間取得良好的平衡。

如果您希望在維持相近查詢品質的同時，使用比 HNSW 更少的記憶體並提升編製索引速度，則應評估 IVF。

如果記憶體是考量因素，請考慮在 HNSW 或 IVF 索引中加入 PQ 編碼器。由於 PQ 是有損編碼，查詢品質會下降。

如果您的資料集持續成長或超出可用記憶體，請考慮使用由 [`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)提供的 [JVector 引擎](#jvector-engine)。它支援並行插入、無須完整重建圖形的增量合併，以及在較高壓縮比下仍具有較佳召回率的原生 PQ。

使用 [`fp_16` 編碼器]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-scalar-quantization/#16-bit-quantization)，可將記憶體使用量減少為二分之一，且搜尋品質的損失極小。如果您的向量維度值在 [-128, 127] 位元組範圍內，建議使用[位元組量化器]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#byte-vectors)，將記憶體使用量減少為四分之一。若要進一步了解向量量化選項，請參閱 [k-NN 向量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/knn-vector-quantization/)。

## 引擎建議

一般而言，大規模使用案例請選擇 Faiss。Lucene 適合較小規模的部署，並提供智慧篩選等優點，可視情況自動套用最佳的篩選策略——預先篩選、後置篩選或精確 k-NN。對於高更新量的工作負載或記憶體受限的大規模部署，請考慮使用 JVector。下表摘要說明各選項之間的差異。

| |   Faiss/HNSW |  Faiss/IVF |  Lucene/HNSW | JVector/DiskANN |
|:---|:---|:---|:---|:---|
|  最大維度 |    16,000 |  16,000 |  16,000 | 16,000 |
|  篩選 |    後置篩選 |  後置篩選 |  搜尋期間篩選 | 搜尋期間篩選 <br><br> 後置篩選 |
|  需要訓練 |    否（PQ 需要） |  是 |  否 | 否 |
|  相似度度量 | `l2`, `innerproduct`, `cosinesimil` |  `l2`, `innerproduct`, `cosinesimil` |  `l2`, `cosinesimil` | `l2`, `cosinesimil`, `innerproduct` |
|  向量數量   |    數百億 |  數百億 |  少於 1,000 萬 | 數十億 |
|  編製索引延遲 |   低  |  最低  |  低  | 低（並行插入） |
|  查詢延遲與品質  |    低延遲且高品質  |  低延遲且低品質  |  高延遲且高品質  | 低延遲且高品質 |
|  向量壓縮  |   Flat <br><br>PQ |  Flat <br><br>PQ |  Flat  | Flat <br><br> PQ（原生，無須訓練） |
|  記憶體耗用量 |   高 <br><br> 使用 PQ 時低 |  中 <br><br> 使用 PQ 時低 |  高  | 低（DiskANN） <br><br> 使用 PQ 時極低 |
|  需要外掛程式 | 否 | 否 | 否 | 是（[`opensearch-jvector`]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)） |

## 記憶體估算

在典型的 OpenSearch 叢集中，會保留一部分 RAM 給 JVM 堆積。OpenSearch 會將原生程式庫索引配置到剩餘 RAM 的一部分。這部分的大小由 `circuit_breaker_limit` 叢集設定決定。預設的限制為 50%。

使用副本會使向量總數加倍。
{: .note }

如需搭配向量量化使用記憶體估算的相關資訊，請參閱[向量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/knn-vector-quantization/)。
{: .note }

### HNSW 記憶體估算

HNSW 所需的記憶體估計為 `1.1 * (4 * dimension + 8 * m)` 位元組/向量。

舉例來說，假設您有 100 萬個向量，其 `dimension` 為 256，`m` 為 16。記憶體需求可估算如下：

```r
1.1 * (4 * 256 + 8 * 16) * 1,000,000 ~= 1.267 GB
```

### IVF 記憶體估算

IVF 所需的記憶體估計為 `1.1 * (((4 * dimension) * num_vectors) + (4 * nlist * d))` 位元組。

舉例來說，假設您有 100 萬個向量，其 `dimension` 為 `256`，`nlist` 為 `128`。記憶體需求可估算如下：

```r
1.1 * (((4 * 256) * 1,000,000) + (4 * 128 * 256))  ~= 1.126 GB
```

## 後續步驟

- [效能調整]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning/)
- [最佳化向量儲存空間]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/)
- [向量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/knn-vector-quantization/)
