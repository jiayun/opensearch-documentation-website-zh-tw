---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用預先篩選的混合搜尋"
parent: Hybrid search
grand_parent: AI search
has_children: false
nav_order: 38
---

# 使用預先篩選的混合搜尋
**自 3.0 版起提供**
{: .label .label-purple }

您可以在 `hybrid` 查詢中提供頂層的 `filter` 參數，對混合搜尋結果執行預先篩選。

`filter` 會在查詢執行期間套用到每個子查詢，因此只有符合篩選條件的文件會被評分。預先篩選適合將相同的篩選條件套用到所有子查詢，而不必在每個子查詢中重複定義。

當混合查詢以[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)執行時，預先篩選的運作方式相同：`filter` 會在分數正規化並合併之前，套用到每個子查詢。

`filter` 必須是單一查詢物件。
{: .note}

若要在擷取最終結果之後再篩選，而不是在執行期間篩選每個子查詢，請使用後置篩選。如需詳細資訊，請參閱[使用後置篩選的混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/post-filtering/)。

## 範例

下列範例請求結合 `match` 查詢與 `knn` 查詢，並套用共同的 `filter`，將兩個子查詢都限制在 `shoes` 類別：

```json
POST /products/_search?search_pipeline=nlp-search-pipeline
{
  "query": {
    "hybrid": {
      "filter": {
        "term": { "category": "shoes" }
      },
      "queries": [
        {
          "match": { "description": "running shoes" }
        },
        {
          "knn": {
            "embedding": {
              "vector": [1.23, 0.45, 0.67, ...],
              "k": 10
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

OpenSearch 會將 `category: shoes` 篩選條件套用到 `match` 與 `knn` 子查詢，這等同於下列將篩選條件分別套用到每個子查詢的查詢：

```json
POST /products/_search?search_pipeline=nlp-search-pipeline
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "bool": {
            "must": {
              "match": { "description": "running shoes" }
            },
            "filter": {
              "term": { "category": "shoes" }
            }
          }
        },
        {
          "knn": {
            "embedding": {
              "vector": [1.23, 0.45, 0.67, ...],
              "k": 10,
              "filter": {
                "term": { "category": "shoes" }
              }
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

## 依多個條件篩選

因為 `filter` 必須是單一查詢物件，請使用[布林查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/bool/)合併多個條件。下列範例只篩選有庫存的鞋子：

```json
"filter": {
  "bool": {
    "must": [
      { "term": { "category": "shoes" }},
      { "term": { "in_stock": true }}
    ]
  }
}
```

## 結合共同篩選條件與子查詢篩選條件

子查詢除了共同篩選條件之外，也可以定義自己的篩選條件。在此情況下，OpenSearch 會使用邏輯 `AND` 合併兩者，進一步縮小該子查詢的結果範圍。

在下列範例中，共同篩選條件將所有子查詢限制在 `shoes` 類別，而 `match` 子查詢會再進一步縮小到 `nike` 品牌：

```json
POST /products/_search?search_pipeline=nlp-search-pipeline
{
  "query": {
    "hybrid": {
      "filter": {
        "term": { "category": "shoes" }
      },
      "queries": [
        {
          "bool": {
            "must": {
              "match": { "description": "running shoes" }
            },
            "filter": {
              "term": { "brand": "nike" }
            }
          }
        },
        {
          "knn": {
            "embedding": {
              "vector": [1.23, 0.45, 0.67, ...],
              "k": 10
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}
