---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "正規化"
nav_order: 70
has_children: false
has_math: true
parent: User-defined search processors
grand_parent: Search pipelines
---

# 正規化處理器
自 2.10 版導入
{: .label .label-purple }

`normalization-processor` 是搜尋階段結果處理器，會在搜尋執行過程的查詢階段與擷取階段之間執行。它會攔截查詢階段的結果，然後正規化並組合來自不同查詢子句的文件分數，再將文件傳送到擷取階段。

您可以不使用搜尋管線，改以 [融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/) 執行 `hybrid` 查詢，套用相同的正規化與組合技術。融合模式會在查詢本身設定這些技術。

## 分數正規化與組合

許多應用程式同時需要關鍵字比對與語意理解。例如，對於包含關鍵字的查詢，BM25 能準確提供相關的搜尋結果；當查詢需要自然語言理解時，類神經網路則表現良好。因此，您可能想將 BM25 搜尋結果與向量搜尋結果加以組合。不過，BM25 與向量搜尋使用不同的尺度來計算相符文件的相關性分數。在組合多個查詢的分數之前，先將它們正規化到相同尺度會有所幫助，實驗資料也顯示了這一點。如需進一步了解分數正規化與組合（包括基準測試與各種技術），請參閱 [這篇語意搜尋部落格文章](https://opensearch.org/blog/semantic-science-benchmarks/)。

## 正規化技術

OpenSearch 會獨立正規化每個查詢子句。對於給定的子句，它只根據該子句自己的結果，計算該技術所需的統計值，然後重新縮放該子句中的每個分數。該子句未傳回的文件，對其統計值沒有任何貢獻。

由於統計值來自傳回的結果，而不是整個索引，正規化後的分數取決於每個子句傳回多少結果。如需詳細資訊，請參閱 [搜尋調校建議](#search-tuning-recommendations)。

### 最小-最大正規化

最小-最大正規化會將查詢子句的分數重新縮放到 [0.0, 1.0] 範圍，作法是減去該子句的最低分數，再除以該子句的分數範圍：

$$\text{n_score} = \frac {\text{score} - \text{min_score}} {\text{max_score} - \text{min_score}}$$

該子句中得分最高的文件會得到 `1.0` 的分數。OpenSearch 會把恰好為 `0.0` 的正規化分數替換為 `0.001`，因為 `0.0` 這個分數具有 `match_none` 的特殊意義，所以該子句中得分最低的文件會得到 `0.001`。如果子句中每份文件的分數都相同（包括只傳回一份文件的子句），則該子句的最低分數與最高分數相等，子句中的每份文件都會得到 `1.0`。

由於只有恰好為 `0.0` 的值會被替換，此替換可能會重新排列子句中低分文件的順序。任何正規化分數低於 `0.001` 的文件，排名都會低於得分最低的文件，而後者得到的分數恰好是 `0.001`。例如，傳回原始分數 `10000`、`9` 與 `8` 的子句，會將它們正規化為 `1.0`、`0.00010008` 與 `0.001`，因此得分為 `8` 的文件排名會高於得分為 `9` 的文件。當文件分數超出子句最低分數的幅度小於該子句分數範圍的 0.1% 時，該文件就會受到影響；這種情況發生在子句中某個分數大約是其他分數的 1,000 倍時。

若要依固定閾值（而不是傳回結果的最低與最高分數）進行正規化，請設定 `lower_bounds` 與 `upper_bounds` 參數。如需詳細資訊，請參閱 [請求本文欄位](#request-body-fields)。

### L2 正規化

L2 正規化會將查詢子句中的每個分數，除以該子句所有分數的歐幾里得範數：

$$\text{n_score}_i = \frac {\text{score}_i} {\sqrt{\text{score}_1^2 + \text{score}_2^2 + \dots + \text{score}_n^2}}$$

正規化後的分數會保留原始分數的比值，因此在同一子句中得分為另一份文件兩倍的文件，正規化後得分仍為兩倍。由於每個分數都除以相同的範數，且沒有任何單一分數能超過該範數，正規化後的分數會落在 [0.0, 1.0] 範圍。與最小-最大正規化不同，L2 正規化不會把 `1.0` 指定給得分最高的文件。子句每多傳回一筆結果，範數就會增加，因而降低該子句中其他每份文件的正規化分數。只有當子句只傳回一份文件時，範數才會等於該文件的分數，該文件也才會得到 `1.0`。

### Z 分數正規化

Z 分數正規化會先從每個分數減去查詢子句分數的平均數，再將結果除以這些分數的樣本標準差：

$$\text{n_score} = \frac {\text{score} - \text{mean}} {\text{sd}}$$

得分低於其所屬子句平均數的文件會產生負的 Z 分數。由於負值不是有效的相關性分數，OpenSearch 會將每個小於或等於 `0.0` 的正規化分數替換為 `0.001`。因此，所有得分低於查詢子句平均數的文件都會得到相同的正規化分數，它們在該子句內的相對順序也會消失。得分高於平均數的文件不受固定範圍限制，正規化分數可以大於 `1.0`。

得分恰好等於其所屬子句平均數的文件是特殊情況：它得到的是該子句中最高的原始分數，而不是 Z 分數。如果子句中每份文件的分數都相同（包括只傳回一份文件的子句），則每份文件都與平均數相符，因此該子句的分數完全不會重新縮放。

`z_score` 技術只支援 `arithmetic_mean` 組合技術。

### 選擇正規化技術

請使用下表比較這三種技術。

| | `min_max` | `l2` | `z_score` |
| :--- | :--- | :--- | :--- |
| 輸出範圍 | [0.0, 1.0]，且 `0.0` 會被 `0.001` 取代 | [0.0, 1.0] | 不是固定範圍，所有小於或等於 `0.0` 的值都會被 `0.001` 取代 |
| 子句中得分最高文件的分數 | 一律為 `1.0` | 小於 `1.0`，除非該子句只傳回一份文件 | 會變動，且可以超過 `1.0` |
| 子句內的分數比值 | 不保留 | 保留 | 不保留 |
| 使用的統計值 | 最低與最高分數 | 所有分數 | 所有分數 |
| 單一離群值對子句中其他文件的影響 | 會壓縮它們的分數，但仍保持彼此不同 | 會壓縮它們的分數，但仍保持彼此不同 | 把它們推到子句平均數以下，因此全都會變成 `0.001` |
| 子句內文件的排序 | 會保留，但正規化分數低於 `0.001` 的文件排名會低於得分最低的文件 | 會保留 | 得分低於子句平均數的每份文件都會失去排序 |
| 支援的組合技術 | 全部 | 全部 | `arithmetic_mean` |

以下指引適用於每種技術：

- 當您希望正規化分數落在可預測、能直接推理的尺度上，或想透過 `lower_bounds` 與 `upper_bounds` 參數依固定閾值進行正規化時，請使用預設的 `min_max`。
- 當查詢子句內各分數之間的比值帶有最終排名應反映的資訊時，請使用 `l2`。請注意，`l2` 並不會比 `min_max` 更大幅度地拉開其餘文件：因為子句的 L2 範數一律大於或等於其分數範圍，`l2` 分開任意兩份文件的幅度，會小於或等於 `min_max` 分開它們的幅度。
- 當各查詢子句產生的分數分布主要差異在於分散程度時，請使用 `z_score`。如果子句傳回的結果很少，或含有離群值，請避免使用它，因為每份得分低於子句平均數的文件都會變成 `0.001`。單一偏高的離群值可能把平均數拉高到所有其餘分數之上，並消除該子句中其他每份文件的排序。

### 範例：比較正規化技術

下列範例將三種技術套用至相同的資料，以便您比較其輸出。範例在每份文件中直接指定二維向量，讓您可以手動驗證計算，並使用單一一個分片，使分數可以重現。

此範例使用與 [倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/) 相同的索引與查詢，因此您也可以將這些結果與以排名為基礎的組合互相比較。
{: .note}

建立一個索引，其中包含用於關鍵字比對的文字欄位，以及用於語意比對的向量欄位：

```json
PUT /products
{
  "settings": {
    "index.knn": true,
    "number_of_shards": 1
  },
  "mappings": {
    "properties": {
      "item_name": {
        "type": "text"
      },
      "item_vector": {
        "type": "knn_vector",
        "dimension": 2,
        "space_type": "l2",
        "method": {
          "name": "hnsw",
          "engine": "lucene"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將五項產品編製索引：

```json
POST /_bulk?refresh=true
{ "index": { "_index": "products", "_id": "1" } }
{ "item_name": "kids running shoes", "item_vector": [0.2, 0.8] }
{ "index": { "_index": "products", "_id": "2" } }
{ "item_name": "mens lightweight running shoes for road racing", "item_vector": [0.9, 0.1] }
{ "index": { "_index": "products", "_id": "3" } }
{ "item_name": "trail runners", "item_vector": [0.8, 0.2] }
{ "index": { "_index": "products", "_id": "4" } }
{ "item_name": "athletic socks", "item_vector": [0.5, 0.5] }
{ "index": { "_index": "products", "_id": "5" } }
{ "item_name": "winter parka", "item_vector": [0.0, 1.0] }
```
{% include copy-curl.html %}

分開執行時，兩個查詢子句會產生不同尺度的分數。針對 `running shoes` 的 `match` 子句會傳回兩份文件，而針對 `[0.9, 0.1]`、且將 `k` 設為 `3` 的 `knn` 子句會傳回三份文件：

| 文件 ID | `item_name` | 關鍵字分數 | 向量分數 |
| :--- | :--- | :--- | :--- |
| `1` | `kids running shoes` | 0.8167638 | -- |
| `2` | `mens lightweight running shoes for road racing` | 0.5356597 | 1.0 |
| `3` | `trail runners` | -- | 0.98039216 |
| `4` | `athletic socks` | -- | 0.7575758 |

為每種正規化技術各建立一個搜尋管線，將 `min_max` 替換為 `l2` 與 `z_score`，以建立另外兩個管線：

```json
PUT /_search/pipeline/min-max-pipeline
{
  "description": "Normalize with min_max and combine with arithmetic_mean",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/) 中合併兩個查詢子句，並套用其中一個管線：

```json
GET /products/_search?search_pipeline=min-max-pipeline
{
  "_source": {
    "excludes": ["item_vector"]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "item_name": "running shoes"
          }
        },
        {
          "knn": {
            "item_vector": {
              "vector": [0.9, 0.1],
              "k": 3
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

因為省略了 `weights` 參數，`arithmetic_mean` 會給予兩個子句相同的權重。某個子句未傳回的文件會在分子中貢獻 `0`，但仍會計入分母，因此只符合兩個子句其中之一的文件，其正規化分數會減半。

使用 `min_max` 時，文件 `1` 會正規化為 `1.0`，因為它是關鍵字子句中分數最高的文件；文件 `2` 會正規化為 `0.001`，因為它是該子句中分數最低的文件。文件 `2` 的整體排名仍是第一，但僅以些微差距領先：

| 文件 ID | 關鍵字正規化 | 向量正規化 | `_score` |
| :--- | :--- | :--- | :--- |
| `2` | 0.001 | 1.0 | 0.5005 |
| `1` | 1.0 | -- | 0.5 |
| `3` | -- | 0.9191176 | 0.4595588 |
| `4` | -- | 0.001 | 0.0005 |

使用 `l2` 時，每個子句都會除以自己的範數：關鍵字子句為 0.97674686，向量子句為 1.5921966。沒有任何分數被強制設為端點，因此文件 `2` 保留了較大比例的關鍵字貢獻，其領先文件 `1` 的差距也隨之擴大：

| 文件 ID | 關鍵字正規化 | 向量正規化 | `_score` |
| :--- | :--- | :--- | :--- |
| `2` | 0.54841197 | 0.62806314 | 0.5882375 |
| `1` | 0.8362083 | -- | 0.41810414 |
| `3` | -- | 0.61574817 | 0.30787408 |
| `4` | -- | 0.47580546 | 0.23790273 |

使用 `z_score` 時，文件 `2` 與 `4` 落在各自子句的平均值或以下，因此兩者在該子句中都會得到 `0.001`。結果，文件 `2` 失去大部分關鍵字貢獻，而文件 `1` 排名第一：

| 文件 ID | 關鍵字正規化 | 向量正規化 | `_score` |
| :--- | :--- | :--- | :--- |
| `1` | 0.70710695 | -- | 0.35355347 |
| `2` | 0.001 | 0.6486226 | 0.32481128 |
| `3` | -- | 0.5030134 | 0.2515067 |
| `4` | -- | 0.001 | 0.0005 |

這三種技術從相同的輸入產生三種不同的排名，而 `z_score` 會把另一份文件提升至首位。請根據您自己的資料與判斷清單評估這些技術，不要只依這些結果選擇其中一種。如需更多資訊，請參閱 [最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)。

## 先查詢再擷取

OpenSearch 支援兩種搜尋類型：`query_then_fetch` 與 `dfs_query_then_fetch`。下圖概述先查詢再擷取的流程，其中包含正規化處理器。

![正規化處理器流程圖]({{site.url}}{{site.baseurl}}/images/normalization-processor.png)

當您將搜尋請求傳送到某個節點時，該節點會成為_協調節點_。在搜尋的第一個階段，也就是_查詢階段_，協調節點會將搜尋請求路由到索引中的所有分片，包括主要分片與副本分片。接著，每個分片會在本機執行搜尋查詢，並傳回相符文件的中繼資料，其中包括文件 ID 與相關性分數。`normalization-processor` 接著會正規化並組合來自不同查詢子句的分數。協調節點會合併並排序各分片的本機結果清單，彙整出符合查詢的全域前列文件清單。之後，搜尋執行會進入_擷取階段_，協調節點會向這些文件所在的分片要求全域清單中的文件。每個分片會將文件的 `_source` 傳回協調節點。最後，協調節點會將包含結果的搜尋回應傳送給您。

## 請求本文欄位

下表列出所有可用的請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`normalization.technique` | 字串 | 正規化分數的技術。有效值為 [`min_max`](https://en.wikipedia.org/wiki/Feature_scaling#Rescaling_(min-max_normalization))、[`l2`](https://en.wikipedia.org/wiki/Cosine_similarity#L2-normalized_Euclidean_distance) 與 [`z_score`](https://en.wikipedia.org/wiki/Standard_score)。選用。預設為 `min_max`。
 `normalization.parameters.lower_bounds` | 物件陣列 | 定義每個查詢的下限值（最低閾值分數）。陣列中的物件數量必須與查詢數量相同。選用。僅當正規化技術為 [`min_max`](https://en.wikipedia.org/wiki/Feature_scaling#Rescaling_(min-max_normalization)) 時適用。若未提供，OpenSearch 不會對任何子查詢套用下限，並使用擷取結果中的實際最低分數進行正規化。
`normalization.parameters.lower_bounds.mode` | 字串 | 指定如何將下限套用至查詢。有效值為：<br> - `apply`：使用 `min_score` 進行正規化，而不修改原始分數。公式：`min_max_score = if (score < lowerBoundScore) then (score - minScore) / (maxScore - minScore) else (score - lowerBoundScore) / (maxScore - lowerBoundScore)`。<br> - `clip`：將低於下限的分數替換為 `min_score`。公式：`min_max_score = if (score < lowerBoundScore) then 0.0 else (score - lowerBoundScore) / (maxScore - lowerBoundScore)`。<br> - `ignore`：不對此查詢套用下限，改用標準的 `min_max` 公式。<br> 選用。預設為 `apply`。
`normalization.parameters.lower_bounds.min_score` | 浮點數 | 下限閾值。有效值範圍為 [-10000.0, 10000.0]。若 `mode` 設為 `ignore`，則此值沒有作用。選用。預設為 `0.0`。
`normalization.parameters.upper_bounds` | 物件陣列 | 定義每個查詢的上限值（最高閾值分數）。陣列中的物件數量必須與查詢數量相同。選用。僅當 `normalization.technique` 設為 `min_max` 時適用。若未提供，OpenSearch 不會對任何子查詢套用上限，並使用擷取結果中的實際最高分數進行正規化。
`normalization.parameters.upper_bounds.mode` | 字串 | 指定如何將上限套用至查詢。有效值為：<br> - `apply`：使用 `max_score` 進行正規化，而不修改原始分數。公式：`min_max_score = if (score > upperBoundScore) then (score - minScore) / (maxScore - minScore) else (score - minScore) / (upperBoundScore - minScore)`。<br> - `clip`：將高於上限的分數替換為 `max_score`。公式：`min_max_score = if (score > upperBoundScore) then 1.0 else (score - minScore) / (upperBoundScore - minScore)`。<br> - `ignore`：不對此查詢套用上限，改用標準的 `min_max` 公式。<br> 選用。預設為 `apply`。
`normalization.parameters.upper_bounds.max_score` | 浮點數 | 上限閾值。有效值範圍為 [-10000.0, 10000.0]。若 `mode` 設為 `ignore`，則此值沒有作用。選用。預設為 `1.0`。
`combination.technique` | 字串 | 組合分數的技術。有效值為 [`arithmetic_mean`](https://en.wikipedia.org/wiki/Arithmetic_mean)、[`geometric_mean`](https://en.wikipedia.org/wiki/Geometric_mean) 與 [`harmonic_mean`](https://en.wikipedia.org/wiki/Harmonic_mean)。選用。預設為 `arithmetic_mean`。`z_score` 僅支援 `arithmetic_mean`。
`combination.parameters.weights` | 浮點數值陣列 | 指定每個查詢要使用的權重。有效值範圍為 [0.0, 1.0]，代表以小數表示的百分比。權重越接近 1.0，給予該查詢的權重就越高。`weights` 陣列中的值數量必須等於查詢數量。陣列中各值的總和必須等於 1.0。選用。若未提供，所有查詢會獲得相同權重。若要針對單次請求覆寫這些權重，請在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries) 中指定 `weights` 參數。
`tag` | 字串 | 處理器的識別碼。選用。
`description` | 字串 | 處理器的說明。選用。
`ignore_failure` | 布林值 | 對此處理器而言，此值會被忽略。若處理器失敗，管線一律會失敗並傳回錯誤。

`lower_bounds` 與 `upper_bounds` 參數僅在搜尋管線中受到支援。在 [融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/) 中執行的 `hybrid` 查詢不支援這些參數。若要使用分數界限，請依照本頁所述，在搜尋管線中設定正規化。
{: .note}

## 範例

以下範例示範如何在搜尋管線中使用 `normalization-processor`。

如需完整範例，請參閱[語意搜尋與混合搜尋入門]({{site.url}}{{site.baseurl}}/ml-commons-plugin/semantic-search#tutorial)。

### 建立搜尋管線

以下請求會建立一條搜尋管線，其中包含使用 `min_max` 正規化技術與 `arithmetic_mean` 組合技術的 `normalization-processor`。此組合技術會將 30% 的權重指派給第一個查詢，並將 70% 的權重指派給第二個查詢：

```json
PUT /_search/pipeline/nlp-search-pipeline
{
  "description": "Post processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean",
          "parameters": {
            "weights": [
              0.3,
              0.7
            ]
          }
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

以下範例示範如何搭配 `min_max` 正規化技術使用 `lower_bounds` 與 `upper_bounds` 參數。此範例在組合技術中省略 `weights` 參數，因此查詢預設會以相同權重加權。在此範例中，`lower_bounds` 參數用來為混合搜尋中的每個查詢設定不同的下限，`upper_bounds` 參數則用來設定不同的上限。對於第一個查詢，會套用 0.5 的下限，並將上限裁剪為 0.8。對於第二個查詢，下限與上限都會被忽略。這可讓您針對混合搜尋中的每個個別查詢微調正規化程序：

```json
PUT /_search/pipeline/nlp-search-pipeline
{
  "description": "Post processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max",
          "parameters": {
            "lower_bounds": [
                {
                  "mode": "apply",
                  "min_score": 0.5
                },
                {
                  "mode": "ignore"
                }
              ],
            "upper_bounds": [
              {
                "mode": "clip",
                "max_score": 0.8
              },
              {
                "mode": "ignore"
              }
            ]
          }
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 使用搜尋管線

在 `hybrid` 查詢中提供您要組合的查詢子句，並套用上一節建立的搜尋管線，以便使用所選技術組合分數：

```json
GET /my-nlp-index/_search?search_pipeline=nlp-search-pipeline
{
  "_source": {
    "exclude": [
      "passage_embedding"
    ]
  },
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "text": {
              "query": "horse"
            }
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "wild west",
              "model_id": "aVeif4oB5Vm0Tdw8zYO2",
              "k": 5
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

如需設定混合搜尋的詳細資訊，請參閱[混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/hybrid-search/)。

## 搜尋調校建議

為了改善搜尋相關性，我們建議增加樣本大小。

若混合查詢未傳回部分預期結果，可能是因為子查詢傳回的文件太少。`normalization-processor` 只會轉換每個子查詢傳回的結果，不會執行任何額外取樣。在我們的實驗中，我們使用 [nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain) 依傳回的文件數量（即 size）衡量資訊檢索品質。我們發現，對於最多 10M 份文件的資料集，size 落在 [100, 200] 範圍時效果最好。我們不建議將 size 提高到建議值以上，因為較高的 size 值不會改善搜尋相關性，卻會增加搜尋延遲。
