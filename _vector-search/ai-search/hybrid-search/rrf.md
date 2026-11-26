---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "倒數排名融合"
parent: Hybrid search
grand_parent: AI search
has_children: false
has_math: true
nav_order: 5
---

# 倒數排名融合
**2.19 版導入**
{: .label .label-purple }

倒數排名融合（RRF）會結合多個查詢子句的結果，依據每份文件在各結果清單中的位置，而不是其相關性分數。出現在多份結果清單接近頂端的文件，其合併分數會高於只出現在一份清單頂端的文件。

由於 RRF 只使用排名，個別查詢子句產生的相關性分數不必彼此可比。BM25 分數 `12.4` 與向量相似度 `0.87` 以不同尺度衡量不同的量，但排名 `1` 在兩份清單中都代表最前面的結果。因此，當您尚未決定如何在關鍵字相關性與語意相關性之間加權時，RRF 是混合搜尋合理的起點。

您可以在搜尋管線中設定 RRF，也可以不使用管線，直接以 [融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/) 執行 `hybrid` 查詢，並將正規化與組合技術都設為 `rrf`。本頁範例使用搜尋管線。

OpenSearch 會以下列方式計算文件 $$d$$ 的 RRF 分數：

$$score(d) = \sum_{q \in Q} \frac{1}{k + rank_q(d)}$$

此公式使用下列變數：

- $$Q$$ 是 `hybrid` 查詢中的查詢子句集合。
- $$rank_q(d)$$ 是 $$d$$ 在查詢子句 $$q$$ 結果中的位置，從 `1` 起算。$$d$$ 未出現的查詢子句不會有任何貢獻。
- $$k$$ 是排名常數，由 `rank_constant` 參數設定。

## 選擇組合方法

混合搜尋提供兩種搜尋階段結果處理器，用來合併子查詢結果。請使用下表決定要設定哪一種。

| | 分數排名處理器（以排名為基礎） | 正規化處理器（以分數為基礎） |
| :--- | :--- | :--- |
| 組合輸入 | 文件排名 | 文件相關性分數 |
| 技術 | `rrf` | `arithmetic_mean`、`geometric_mean`、`harmonic_mean`，在 `min_max`、`l2` 或 `z_score` 正規化之後套用 |
| 分數幅度 | 捨棄，因此一份文件以很小差距高於下一筆結果，與以很大差距高於下一筆結果的處理方式相同 | 保留，因此兩份文件之間的差距會影響合併分數 |
| 調整參數 | `rank_constant` 與選用的 `weights` | 正規化技術、組合技術、`weights`，以及選用的分數界限 |
| 可用自 | 2.19 | 2.10 |

若您希望組態不需先衡量查詢子句的分數分布就能運作，請從 RRF 開始。在下列情況中，RRF 通常是較佳選擇：

- 查詢子句產生的分數尺度無法直接比較，例如多模態管線中，文字相關性涵蓋很寬的數值範圍，而視覺相似度涵蓋很窄的範圍。
- 資料含有異常值，或分數變異很高，科學語料庫與記錄資料經常如此。Min-max 與 L2 正規化對極端值敏感，而排名彙總可避免單一異常值扭曲合併排名。
- 相關性訊號稀疏，例如電子商務型錄中的點擊與購買資料。依位置排名可保留具有強烈語意或中繼資料相關性的利基商品位置。
- 資料持續變動。正規化取決於目前結果集的分數分布，因此串流資料需要重新校正，而 RRF 不需要。
- 您想獎勵在多個查詢子句中排名都很好的文件。L2 正規化沒有機制可優先處理出現在多份結果清單中的文件。

當分數差距含有必須保留在最終排名中的資訊時，請使用正規化處理器，例如某個查詢子句傳回單一強力相符，其後是弱相符，而最終排名必須反映該差異。三種正規化技術以不同方式保留這些差距。如需詳細資訊，請參閱 [正規化技術]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/#normalization-techniques)。

RRF 的取捨是相關性略為降低。在六個 BEIR 資料集的基準測試中，RRF 的 NDCG@10 平均比以分數為基礎的混合管線低 3.86%，搜尋延遲與協調節點的 CPU 使用率則相當。完整結果請參閱 [為混合搜尋導入倒數排名融合](https://opensearch.org/blog/introducing-reciprocal-rank-fusion-hybrid-search/)。若要在您自己的資料與判斷清單上比較這兩種處理器，請使用 [搜尋相關性工作台]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)，它會在一系列參數值上評估兩者。

`score-ranker-processor` 請求欄位的完整清單，請參閱 [分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)。

## 範例：合併關鍵字與向量結果

下列範例會建立產品索引，分別執行關鍵字查詢子句與向量查詢子句以顯示各自的排名，然後以 RRF 融合它們。

此範例使用二維向量，並直接在每份文件中指定向量，以便您手動驗證運算。在正式環境索引中，請使用機器學習模型產生嵌入。如需詳細資訊，請參閱 [自動產生嵌入]({{site.url}}{{site.baseurl}}/vector-search/getting-started/auto-generated-embeddings/)。
{: .note}

此索引使用單一分片，以便排名可重現。如需分片數量如何影響 RRF 的詳細資訊，請參閱 [分片數量對 RRF 結果的影響](#the-effect-of-shard-count-on-rrf-results)。
{: .note}

### 步驟 1：建立索引

建立索引，其中包含用於關鍵字比對的文字欄位，以及用於語意比對的向量欄位：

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

### 步驟 2：匯入文件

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

### 步驟 3：分別執行每個查詢子句

單獨執行關鍵字查詢子句：

```json
GET /products/_search
{
  "_source": ["item_name"],
  "query": {
    "match": {
      "item_name": "running shoes"
    }
  }
}
```
{% include copy-curl.html %}

有兩份文件同時包含這兩個詞彙。文件 `1` 排名第一，因為其較短的 `item_name` 欄位產生較高的 BM25 分數：

| 排名 | 文件 ID | `item_name` | 分數 |
| :--- | :--- | :--- | :--- |
| 1 | `1` | kids running shoes | 0.81676 |
| 2 | `2` | mens lightweight running shoes for road racing | 0.53566 |

單獨執行向量查詢子句：

```json
GET /products/_search
{
  "_source": ["item_name"],
  "query": {
    "knn": {
      "item_vector": {
        "vector": [0.9, 0.1],
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

因為 `k` 為 `3`，此查詢子句會傳回三份文件：

| 排名 | 文件 ID | `item_name` | 分數 |
| :--- | :--- | :--- | :--- |
| 1 | `2` | mens lightweight running shoes for road racing | 1.0 |
| 2 | `3` | trail runners | 0.98039 |
| 3 | `4` | athletic socks | 0.75758 |

文件 `2` 是兩個查詢子句都傳回的唯一文件，且兩者都未將它排在第一。

### 步驟 4：建立搜尋管線

建立包含 `score-ranker-processor` 的搜尋管線，並使用 `rrf` 組合技術。此範例將 `rank_constant` 設為 `1`，讓產生的分數更容易閱讀；預設值為 `60`：

```json
PUT /_search/pipeline/rrf-pipeline
{
  "description": "Post processor for hybrid RRF search",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf",
          "rank_constant": 1
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 步驟 5：執行混合查詢

在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/) 中結合兩個查詢子句，並套用搜尋管線：

```json
GET /products/_search?search_pipeline=rrf-pipeline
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

回應包含合併後的排名：

```json
{
  "took": 5,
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
    "max_score": 0.8333334,
    "hits": [
      {
        "_index": "products",
        "_id": "2",
        "_score": 0.8333334,
        "_source": {
          "item_name": "mens lightweight running shoes for road racing"
        }
      },
      {
        "_index": "products",
        "_id": "1",
        "_score": 0.5,
        "_source": {
          "item_name": "kids running shoes"
        }
      },
      {
        "_index": "products",
        "_id": "3",
        "_score": 0.33333334,
        "_source": {
          "item_name": "trail runners"
        }
      },
      {
        "_index": "products",
        "_id": "4",
        "_score": 0.25,
        "_source": {
          "item_name": "athletic socks"
        }
      }
    ]
  }
}
```

每個 `_score` 都是該文件倒數排名的總和：

| 文件 ID | 關鍵字排名 | 向量排名 | RRF 計算 | `_score` |
| :--- | :--- | :--- | :--- | :--- |
| `2` | 2 | 1 | 1 / (1 + 2) + 1 / (1 + 1) | 0.8333334 |
| `1` | 1 | -- | 1 / (1 + 1) | 0.5 |
| `3` | -- | 2 | 1 / (1 + 2) | 0.33333334 |
| `4` | -- | 3 | 1 / (1 + 3) | 0.25 |

文件 `2` 排名第一，因為它是唯一同時由兩個查詢子句傳回的文件，儘管它在關鍵字相關性中排名第二，而且它相對文件 `3` 的向量分數領先幅度很小。文件 `5` 未出現在回應中，因為兩個查詢子句都沒有傳回它；RRF 只對子查詢結果的聯集進行排名。

## 控制融合深度

只有當文件出現在各結果清單中會進入融合步驟的那一部分時，RRF 才能因為文件出現在多份結果清單中而給予加分。有兩項設定會限制這一部分：

- `knn` 查詢子句中的 `k` 值會限制該子句在每個分片傳回的文件數量，因此也會限制獲得向量排名的文件數量。在上一個範例中，`k` 為 `3`，所以文件 `1` 與 `5` 沒有向量排名。
- `size` 會限制每個查詢子句在每個分片貢獻的結果數量。預設情況下，每個查詢子句在融合前都會截斷為 `size` 筆結果。

`size` 這項上限最常產生非預期的結果。將 `size` 設為 `1` 後重新執行[先前的查詢](#step-5-run-the-hybrid-query)，傳回的是文件 `1`，而不是文件 `2`：

```json
GET /products/_search?search_pipeline=rrf-pipeline
{
  "size": 1,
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

每個查詢子句只貢獻第一筆結果，因此關鍵字子句提供文件 `1`，向量子句提供文件 `2`。這兩份文件都沒有同時出現在兩份截斷後的清單中，兩者分數都是 1 / (1 + 1) = 0.5，平手時判定由文件 `1` 勝出。兩個子句在 `size: 10` 時都將文件 `2` 排在第一的一致結果，不再進入融合步驟。

若要將融合深度與頁面大小分離，請在 `hybrid` 查詢中設定 `pagination_depth`。它定義每個查詢子句在每個分片貢獻多少筆結果，與 `size` 無關。下列查詢只傳回一筆結果，但會融合每個子句的前 10 筆結果，使文件 `2` 恢復為最符合的結果：

```json
GET /products/_search?search_pipeline=rrf-pipeline
{
  "size": 1,
  "_source": {
    "excludes": ["item_vector"]
  },
  "query": {
    "hybrid": {
      "pagination_depth": 10,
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

當應用程式只要求少量結果時，請將 `pagination_depth` 設為高於應用程式使用的最大 `size` 值。較大的值可提升合併排名的品質，但 OpenSearch 必須在每個分片保留並處理更多結果。如需詳細資訊，請參閱[混合查詢結果的分頁]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pagination/)。

## 解讀 RRF 分數

RRF 的 `_score` 是倒數排名的總和，因此只反映文件在查詢子句結果中所佔的位置，與底層查詢子句的相關性分數沒有關係。文件能獲得的最高分數，是各查詢子句權重的總和除以 (`rank_constant` + 1)；文件在每個查詢子句都排名第一時，即可獲得此分數。在預設的 `rank_constant` 為 `60` 時，排名最前面的結果分數因此會落在接近 1 / 61 的狹窄區間，如[排名常數](#tuning-the-rank-constant)表格所示。由此會有兩項影響：

- 避免使用 `min_score` 閾值來排除 RRF 結果。OpenSearch 會將 `min_score` 套用到 RRF 分數，但該值取決於查詢子句的數量與排名常數，而不是文件與查詢的相符程度。
- 避免跨查詢比較 RRF 分數。相同的分數對某個查詢可能代表高度相符，對另一個查詢則可能代表相符程度較低。

若要查看每個查詢子句對文件貢獻了哪個排名，請將 [`hybrid_score_explanation` 回應處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/explanation-processor/) 加入搜尋管線，並以 `explain=true` 執行查詢：

```json
PUT /_search/pipeline/rrf-explain-pipeline
{
  "description": "RRF pipeline with score explanation",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf",
          "rank_constant": 1
        }
      }
    }
  ],
  "response_processors": [
    {
      "hybrid_score_explanation": {}
    }
  ]
}
```
{% include copy-curl.html %}

文件 `2` 的說明會針對每個查詢子句回報一項貢獻，以及決定其在該子句中排名的原始子查詢分數：

```json
{
  "_id": "2",
  "_score": 0.8333334,
  "_explanation": {
    "value": 0.8333334,
    "description": "rrf combination of:",
    "details": [
      {
        "value": 0.33333334,
        "description": "rrf, rank_constant [1] normalization of:",
        "details": [
          {
            "value": 0.5356597,
            "description": "sum of:"
          }
        ]
      },
      {
        "value": 0.5,
        "description": "rrf, rank_constant [1] normalization of:",
        "details": [
          {
            "value": 1.0,
            "description": "within top 3 docs"
          }
        ]
      }
    ]
  }
}
```

若沒有 `hybrid_score_explanation` 回應處理器，`_explanation` 物件會回報原始的 Lucene 分數，這些分數加總後並不等於 `_score`。如需詳細資訊，請參閱[混合搜尋說明]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/explain/)。

## 分片數量對 RRF 結果的影響

OpenSearch 會在合併每個查詢子句的分片層級結果之後才指派排名，但該合併有兩項輸入是依分片計算，因此相同的資料與相同的查詢，在分片數量不同的索引上可能產生不同的 RRF 分數：

- BM25 統計資料是依分片計算，因此關鍵字查詢子句排列文件的順序，可能會因每份文件所在的分片而不同。
- `knn` 查詢子句中的 `k` 值會套用到每個分片，因此具有三個分片的索引從向量查詢子句傳回的文件數量，最多可達單一分片索引的三倍。每多一份文件都會取得排名並進入融合。

在具有三個分片的索引上，對相同的五份文件執行[先前的範例](#step-5-run-the-hybrid-query)，會傳回五筆結果，而不是四筆，且文件 `1` 與 `2` 的關鍵字排名會對調：

| 文件 ID | 關鍵字排名 | 向量排名 | RRF 計算 | `_score` |
| :--- | :--- | :--- | :--- | :--- |
| `2` | 1 | 1 | 1 / (1 + 1) + 1 / (1 + 1) | 1.0 |
| `1` | 2 | 4 | 1 / (1 + 2) + 1 / (1 + 4) | 0.53333336 |
| `3` | -- | 2 | 1 / (1 + 2) | 0.33333334 |
| `4` | -- | 3 | 1 / (1 + 3) | 0.25 |
| `5` | -- | 5 | 1 / (1 + 5) | 0.16666667 |

隨著每個分片的文件數量增加，BM25 的影響會減弱，因為各分片的詞項統計會收斂至整個索引的數值。`k` 的影響則不會減弱：向量查詢子句一律最多為每個分片貢獻 `k` 份文件。調整 `rank_constant` 或 `weights` 時，請以分片數量與您的正式環境索引相同的索引來執行實驗。

## 調整排名常數

`rank_constant` 參數控制文件的貢獻隨排名下降而衰減的速度。有效值位於 [1, 10000] 範圍內。預設為 `60`。

較小的排名常數會在連續排名之間產生較大的差距，使影響力集中在每個查詢子句的前幾筆結果。較大的排名常數會縮小這些差距，因此排名較低的結果幾乎與排名最高的結果具有相同權重。以上一個範例搭配預設 `rank_constant` `60` 執行，會得到相同的排序，但分數較為壓縮，因為 1 / 61、1 / 62 與 1 / 63 的差異遠小於 1 / 2、1 / 3 與 1 / 4：

| 文件 ID | RRF 計算 | `_score` |
| :--- | :--- | :--- |
| `2` | 1 / (60 + 2) + 1 / (60 + 1) | 0.032522473 |
| `1` | 1 / (60 + 1) | 0.016393442 |
| `3` | 1 / (60 + 2) | 0.016129032 |
| `4` | 1 / (60 + 3) | 0.015873017 |

若要為您自己的資料選擇數值，請執行混合搜尋實驗，以判斷清單評估數個排名常數。如需詳細資訊，請參閱[最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)。

## 為查詢子句加權

預設情況下，RRF 對所有查詢子句給予相等權重。若要讓某個子句優於另一個子句，請指定 `combination.parameters.weights`。權重的數量必須與查詢子句的數量相同，且權重的總和必須為 `1.0`。每個權重會乘以對應子句的倒數排名：

$$score(d) = \sum_{q \in Q} w_q \cdot \frac{1}{k + rank_q(d)}$$

下列管線將 30% 的權重分配給關鍵字查詢子句，並將 70% 分配給向量查詢子句：

```json
PUT /_search/pipeline/rrf-pipeline
{
  "description": "Post processor for hybrid RRF search",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf",
          "rank_constant": 1,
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

使用這些權重重新執行[步驟 5](#step-5-run-the-hybrid-query)中的查詢後，文件 `1` 會排在最後，因為它唯一的貢獻來自關鍵字子句，而該子句現在的權重較低：

| 文件 ID | RRF 計算 | `_score` |
| :--- | :--- | :--- |
| `2` | 0.3 &times; 1 / (1 + 2) + 0.7 &times; 1 / (1 + 1) | 0.45 |
| `3` | 0.7 &times; 1 / (1 + 2) | 0.23333333 |
| `4` | 0.7 &times; 1 / (1 + 3) | 0.175 |
| `1` | 0.3 &times; 1 / (1 + 1) | 0.15 |

加權會重新帶來未加權 RRF 所避免的調整工作，因此只有在您能衡量對相關性的影響時，才變更權重。若要在不變更管線的情況下嘗試不同權重，請在 `hybrid` 查詢的 `weights` 參數中指定這些權重；該參數只會取代此請求所使用的管線權重。如需詳細資訊，請參閱[為子查詢加權]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)。

## 後續步驟

- [分數排名處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/score-ranker-processor/)
- [正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)
- [最佳化混合搜尋]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)
