---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "正規化"
nav_order: 70
has_children: false
has_math: true
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
---

# 正規化處理器
於 2.10 版推出
{: .label .label-purple }

`normalization-processor` 是一種搜尋階段結果處理器，會在搜尋執行的查詢階段與擷取階段之間執行。它會攔截查詢階段的結果，接著將來自不同查詢子句的文件分數正規化並加以組合，然後再將文件傳遞至擷取階段。

您也可以不使用搜尋管線，改以[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)執行 `hybrid` 查詢，套用相同的正規化與組合技術。此模式會直接在查詢本身中設定這些技術。

## 分數正規化與組合

許多應用程式同時需要關鍵字比對與語意理解。例如，BM25 能為包含關鍵字的查詢準確提供相關的搜尋結果，而神經網路則在查詢需要自然語言理解時表現良好。因此，您可能會想將 BM25 搜尋結果與向量搜尋結果組合。然而，BM25 與向量搜尋在計算相符文件的相關性分數時使用不同的尺度。實驗資料顯示，在組合多個查詢的分數之前，先將分數正規化至相同尺度會有所助益。如需進一步了解分數正規化與組合，包括基準測試與各種技術，請參閱[這篇語意搜尋部落格文章](https://opensearch.org/blog/semantic-science-benchmarks/)。

## 正規化技術

OpenSearch 會獨立正規化每個查詢子句。對於特定子句，OpenSearch 只會從該子句自身的結果計算技術所需的統計資料，然後重新調整該子句中的每個分數。子句未傳回的文件不會對其統計資料產生任何影響。

由於統計資料是從傳回的結果推導而來，而不是從整個索引推導，因此正規化後的分數取決於每個子句傳回的結果數量。如需更多資訊，請參閱[搜尋調整建議](#search-tuning-recommendations)。

### 最小-最大正規化

最小-最大正規化會將每個分數減去子句的最低分數，再除以子句的分數範圍，藉此將查詢子句的分數重新調整至 [0.0, 1.0] 範圍：

$$\text{n_score} = \frac {\text{score} - \text{min_score}} {\text{max_score} - \text{min_score}}$$

子句中分數最高的文件會獲得 `1.0` 的分數。由於分數 `0.0` 具有 `match_none` 的特殊意義，OpenSearch 會將剛好為 `0.0` 的正規化分數替換為 `0.001`，因此子句中分數最低的文件會獲得 `0.001`。如果子句中每份文件的分數都相同（包括只傳回一份文件的子句），則該子句的最低與最高分數相等，子句中的每份文件都會獲得 `1.0`。

由於只有剛好為 `0.0` 的分數會被替換，此替換可能會改變子句中低分文件的排序。正規化分數小於 `0.001` 的任何文件，都會排在分數最低的文件之後，而該文件的分數剛好為 `0.001`。例如，若某個子句傳回的原始分數為 `10000`、`9` 與 `8`，正規化後分別為 `1.0`、`0.00010008` 與 `0.001`，因此分數為 `8` 的文件會排在分數為 `9` 的文件之前。當文件的分數超出子句最低分數的幅度小於子句分數範圍的 0.1% 時，該文件就會受到影響；這種情況會在子句中某個分數約比其他分數大 1,000 倍時發生。

若要依據固定閾值，而非傳回結果的最低與最高分數進行正規化，請設定 `lower_bounds` 與 `upper_bounds` 參數。如需更多資訊，請參閱[請求本文欄位](#request-body-fields)。

### L2 正規化

L2 正規化會將查詢子句中的每個分數，除以該子句中所有分數的歐幾里得範數：

$$\text{n_score}_i = \frac {\text{score}_i} {\sqrt{\text{score}_1^2 + \text{score}_2^2 + \dots + \text{score}_n^2}}$$

正規化後的分數會保留原始分數之間的比例，因此在同一個子句中，若某份文件的分數是另一份文件的兩倍，正規化後仍會是兩倍。由於每個分數都除以相同的範數，且任何單一分數都不會超過範數，因此正規化後的分數會落在 [0.0, 1.0] 範圍內。與最小-最大正規化不同，L2 正規化不會將 `1.0` 指派給分數最高的文件。子句每多傳回一筆結果，範數就會增加，進而降低子句中其他每份文件的正規化分數。只有在子句只傳回單一文件時，範數才會等於該文件的分數，此時該文件會獲得 `1.0`。

### Z 分數正規化

Z 分數正規化會將每個分數減去查詢子句分數的平均值，再將結果除以這些分數的樣本標準差：

$$\text{n_score} = \frac {\text{score} - \text{mean}} {\text{sd}}$$

分數低於其子句平均值的文件會產生負的 Z 分數。由於負值不是有效的相關性分數，OpenSearch 會將所有小於或等於 `0.0` 的正規化分數替換為 `0.001`。因此，查詢子句中分數低於平均值的所有文件都會獲得相同的正規化分數，且這些文件在該子句中的相對順序會遺失。分數高於平均值的文件不受固定範圍限制，其正規化分數可能大於 `1.0`。

分數剛好等於其子句平均值的文件屬於特殊情況：該文件會獲得子句中最高的原始分數，而不是 Z 分數。如果子句中每份文件的分數都相同（包括只傳回一份文件的子句），則每份文件都等於平均值，因此該子句的分數完全不會重新調整。

`z_score` 技術僅支援 `arithmetic_mean` 組合技術。

### 選擇正規化技術

請使用下表比較這三種技術。

| | `min_max` | `l2` | `z_score` |
| :--- | :--- | :--- | :--- |
| 輸出範圍 | [0.0, 1.0]，其中 `0.0` 會替換為 `0.001` | [0.0, 1.0] | 無固定範圍，所有小於或等於 `0.0` 的值都會替換為 `0.001` |
| 子句中分數最高文件的分數 | 一律為 `1.0` | 小於 `1.0`，除非子句只傳回單一文件 | 不固定，且可能超過 `1.0` |
| 子句內的分數比例 | 不保留 | 保留 | 不保留 |
| 使用的統計資料 | 最低與最高分數 | 所有分數 | 所有分數 |
| 單一離群值對子句中其他文件的影響 | 壓縮其分數，但仍保持區別 | 壓縮其分數，但仍保持區別 | 將其推至子句平均值以下，使其全部降為 `0.001` |
| 子句內的文件排序 | 保留，但正規化分數低於 `0.001` 的文件會排在分數最低的文件之後 | 保留 | 分數低於子句平均值的每份文件都會失去排序 |
| 支援的組合技術 | 全部 | 全部 | `arithmetic_mean` |

以下指引適用於各項技術：

- 若您希望正規化分數位於可預測且可直接推論的尺度上，或希望透過 `lower_bounds` 與 `upper_bounds` 參數依據固定閾值進行正規化，請使用預設的 `min_max`。
- 當查詢子句內分數之間的比例帶有最終排名應反映的資訊時，請使用 `l2`。請注意，`l2` 拉開其餘文件差距的程度不會超過 `min_max`：由於子句的 L2 範數一律大於或等於其分數範圍，`l2` 拉開任兩份文件的差距，一律小於或等於 `min_max` 拉開兩者的差距。
- 當查詢子句產生的分數分布主要差異在於離散程度時，請使用 `z_score`。當子句傳回的結果很少或包含離群值時，請避免使用，因為分數低於子句平均值的每份文件都會降為 `0.001`。單一偏高的離群值可能會將平均值拉高到所有其餘分數之上，並抹除子句中其他每份文件的排序。

### 範例：比較正規化技術

下列範例將三種技術套用至相同的資料，讓您比較其輸出。此範例使用直接在各文件中指定的二維向量，讓您可以手動驗證計算結果；並使用單一分片，讓分數可以重現。

此範例使用與[倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)相同的索引和查詢，因此您也可以將這些結果與以排名為基礎的組合結果進行比較。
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

單獨執行時，這兩個查詢子句產生的分數尺度不同。針對 `running shoes` 的 `match` 子句傳回兩份文件，而針對 `[0.9, 0.1]` 且 `k` 設為 `3` 的 `knn` 子句傳回三份文件。

| 文件 ID | `item_name` | 關鍵字分數 | 向量分數 |
| :--- | :--- | :--- | :--- |
| `1` | `kids running shoes` | 0.8167638 | -- |
| `2` | `mens lightweight running shoes for road racing` | 0.5356597 | 1.0 |
| `3` | `trail runners` | -- | 0.98039216 |
| `4` | `athletic socks` | -- | 0.7575758 |

為每種正規化技術各建立一個搜尋管線。將 `min_max` 替換為 `l2` 和 `z_score`，即可建立另外兩個管線：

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

在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)中組合兩個查詢子句，並套用其中一個管線：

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

由於省略了 `weights` 參數，`arithmetic_mean` 會對兩個子句給予相同的權重。如果某個子句未傳回某份文件，該文件在分子中的貢獻為 `0`，但仍會計入分母。因此，只符合兩個子句其中之一的文件，其正規化分數會減半。

使用 `min_max` 時，文件 `1` 會正規化為 `1.0`，因為它是關鍵字子句中分數最高的文件；文件 `2` 會正規化為 `0.001`，因為它是該子句中分數最低的文件。文件 `2` 的整體排名仍居第一，但領先幅度很小。

| 文件 ID | 關鍵字正規化分數 | 向量正規化分數 | `_score` |
| :--- | :--- | :--- | :--- |
| `2` | 0.001 | 1.0 | 0.5005 |
| `1` | 1.0 | -- | 0.5 |
| `3` | -- | 0.9191176 | 0.4595588 |
| `4` | -- | 0.001 | 0.0005 |

使用 `l2` 時，每個子句會除以其本身的範數：關鍵字子句的範數為 0.97674686，向量子句的範數為 1.5921966。沒有任何分數會被強制設為端點值，因此文件 `2` 保留了較大比例的關鍵字貢獻，它領先文件 `1` 的差距也隨之擴大。

| 文件 ID | 關鍵字正規化分數 | 向量正規化分數 | `_score` |
| :--- | :--- | :--- | :--- |
| `2` | 0.54841197 | 0.62806314 | 0.5882375 |
| `1` | 0.8362083 | -- | 0.41810414 |
| `3` | -- | 0.61574817 | 0.30787408 |
| `4` | -- | 0.47580546 | 0.23790273 |

使用 `z_score` 時，文件 `2` 和 `4` 的分數分別等於或低於各自子句的平均值，因此兩者在各自的子句中都會得到 `0.001`。結果，文件 `2` 失去了大部分的關鍵字貢獻，而文件 `1` 則排名第一。

| 文件 ID | 關鍵字正規化分數 | 向量正規化分數 | `_score` |
| :--- | :--- | :--- | :--- |
| `1` | 0.70710695 | -- | 0.35355347 |
| `2` | 0.001 | 0.6486226 | 0.32481128 |
| `3` | -- | 0.5030134 | 0.2515067 |
| `4` | -- | 0.001 | 0.0005 |

這三種技術從相同的輸入產生了三種不同的排名，且 `z_score` 會將另一份文件提升至首位。請根據您自己的資料和判斷清單評估這些技術，而不是依據這些結果選擇其中一種。如需詳細資訊，請參閱[最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)。

## 先查詢後擷取 (query then fetch)

OpenSearch 支援兩種搜尋類型：`query_then_fetch` 和 `dfs_query_then_fetch`。下圖概述了先查詢後擷取的流程，其中包含正規化處理器。

![正規化處理器流程圖]({{site.url}}{{site.baseurl}}/images/normalization-processor.png)

當您將搜尋請求傳送至某個節點時，該節點會成為 _協調節點_。在搜尋的第一個階段，也就是 _查詢階段_，協調節點會將搜尋請求路由至索引中的所有分片，包括主要分片和副本分片。接著，每個分片會在本機執行搜尋查詢，並傳回符合文件的中繼資料，其中包括文件 ID 和相關性分數。然後，`normalization-processor` 會將來自不同查詢子句的分數正規化並加以組合。協調節點會合併並排序各分片的本機結果清單，彙整出符合查詢的前幾名文件全域清單。之後，搜尋執行會進入 _擷取階段_，此時協調節點會向全域清單中各文件所在的分片請求這些文件。每個分片會將文件的 `_source` 傳回給協調節點。最後，協調節點會將包含結果的搜尋回應傳回給您。

## 請求本文欄位

下表列出所有可用的請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`normalization.technique` | 字串 | 用於正規化分數的技術。有效值為 [`min_max`](https://en.wikipedia.org/wiki/Feature_scaling#Rescaling_(min-max_normalization))、[`l2`](https://en.wikipedia.org/wiki/Cosine_similarity#L2-normalized_Euclidean_distance) 和 [`z_score`](https://en.wikipedia.org/wiki/Standard_score)。選用。預設為 `min_max`。
 `normalization.parameters.lower_bounds` | 物件陣列 | 為每個查詢定義下限值（最小閾值分數）。陣列包含的物件數量必須與查詢數量相同。選用。僅在正規化技術為 [`min_max`](https://en.wikipedia.org/wiki/Feature_scaling#Rescaling_(min-max_normalization)) 時適用。若未提供，OpenSearch 不會對任何子查詢套用下限，而是使用擷取結果中的實際最低分數進行正規化。
`normalization.parameters.lower_bounds.mode` | 字串 | 指定如何將下限套用至查詢。有效值如下：<br> - `apply`：使用 `min_score` 進行正規化，但不修改原始分數。公式：`min_max_score = if (score < lowerBoundScore) then (score - minScore) / (maxScore - minScore) else (score - lowerBoundScore) / (maxScore - lowerBoundScore)`。<br> - `clip`：將低於下限的分數取代為 `min_score`。公式：`min_max_score = if (score < lowerBoundScore) then 0.0 else (score - lowerBoundScore) / (maxScore - lowerBoundScore)`。<br> - `ignore`：不對此查詢套用下限，改用標準的 `min_max` 公式。<br> 選用。預設為 `apply`。 
`normalization.parameters.lower_bounds.min_score` | 浮點數 | 下限閾值。有效值範圍為 [-10000.0, 10000.0]。若 `mode` 設為 `ignore`，則此值沒有作用。選用。預設為 `0.0`。
`normalization.parameters.upper_bounds` | 物件陣列 | 為每個查詢定義上限值（最大閾值分數）。陣列包含的物件數量必須與查詢數量相同。選用。僅在 `normalization.technique` 設為 `min_max` 時適用。若未提供，OpenSearch 不會對任何子查詢套用上限，而是使用擷取結果中的實際最高分數進行正規化。
`normalization.parameters.upper_bounds.mode` | 字串 | 指定如何將上限套用至查詢。有效值如下：<br> - `apply`：使用 `max_score` 進行正規化，但不修改原始分數。公式：`min_max_score = if (score > upperBoundScore) then (score - minScore) / (maxScore - minScore) else (score - minScore) / (upperBoundScore - minScore)`。<br> - `clip`：將高於上限的分數取代為 `max_score`。公式：`min_max_score = if (score > upperBoundScore) then 1.0 else (score - minScore) / (upperBoundScore - minScore)`。<br> - `ignore`：不對此查詢套用上限，改用標準的 `min_max` 公式。<br> 選用。預設為 `apply`。 
`normalization.parameters.upper_bounds.max_score` | 浮點數 | 上限閾值。有效值範圍為 [-10000.0, 10000.0]。若 `mode` 設為 `ignore`，則此值沒有作用。選用。預設為 `1.0`。 
`combination.technique` | 字串 | 用於組合分數的技術。有效值為 [`arithmetic_mean`](https://en.wikipedia.org/wiki/Arithmetic_mean)、[`geometric_mean`](https://en.wikipedia.org/wiki/Geometric_mean) 和 [`harmonic_mean`](https://en.wikipedia.org/wiki/Harmonic_mean)。選用。預設為 `arithmetic_mean`。`z_score` 僅支援 `arithmetic_mean`。
`combination.parameters.weights` | 浮點數陣列 | 指定每個查詢所使用的權重。有效值範圍為 [0.0, 1.0]，代表小數形式的百分比。權重越接近 1.0，該查詢獲得的權重就越高。`weights` 陣列中的值數量必須等於查詢數量。陣列中各值的總和必須等於 1.0。選用。若未提供，所有查詢會獲得相同的權重。若要針對單一請求覆寫這些權重，請在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)中指定 `weights` 參數。
`tag` | 字串 | 處理器的識別碼。選用。
`description` | 字串 | 處理器的說明。選用。
`ignore_failure` | 布林值 | 對此處理器而言，此值會被忽略。如果處理器失敗，管線一律會失敗並傳回錯誤。 

`lower_bounds` 和 `upper_bounds` 參數僅在搜尋管線中受到支援。以[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)執行的 `hybrid` 查詢不支援這些參數。若要使用分數界限，請依本頁所述，在搜尋管線中設定正規化。
{: .note}

## 範例

下列範例示範如何搭配 `normalization-processor` 使用搜尋管線。

如需完整範例，請參閱[語意搜尋與混合搜尋入門]({{site.url}}{{site.baseurl}}/ml-commons-plugin/semantic-search#tutorial)。

### 建立搜尋管線

下列請求會建立一個搜尋管線，其中包含一個 `normalization-processor`，該處理器使用 `min_max` 正規化技術與 `arithmetic_mean` 組合技術。此組合技術為第一個查詢指派 30% 的權重，為第二個查詢指派 70% 的權重：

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

下列範例示範如何將 `lower_bounds` 與 `upper_bounds` 參數搭配 `min_max` 正規化技術使用。此範例在組合技術中省略 `weights` 參數，因此各查詢預設會獲得相同的權重。在此範例中，`lower_bounds` 參數用於為混合搜尋中的每個查詢設定不同的下限，`upper_bounds` 參數則用於設定不同的上限。對於第一個查詢，會套用 0.5 的下限，並以 0.8 的上限進行截斷。對於第二個查詢，下限與上限皆會被忽略。這讓您可以針對混合搜尋中的每個個別查詢微調正規化程序：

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

在 `hybrid` 查詢中提供您要組合的查詢子句，並套用上一節建立的搜尋管線，讓分數使用所選的技術進行組合：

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

若要提升搜尋相關性，建議您增加樣本大小。

如果混合查詢未傳回某些預期的結果，可能是因為子查詢傳回的文件太少。`normalization-processor` 只會轉換每個子查詢傳回的結果，不會執行任何額外的取樣。在我們的實驗中，我們使用 [nDCG@10](https://en.wikipedia.org/wiki/Discounted_cumulative_gain) 來衡量資訊檢索品質如何隨傳回的文件數量（size）而變化。我們發現，對於最多 1,000 萬份文件的資料集，size 在 [100, 200] 範圍內的效果最佳。我們不建議將 size 增加到超過建議值，因為較高的 size 值不會提升搜尋相關性，反而會增加搜尋延遲。
