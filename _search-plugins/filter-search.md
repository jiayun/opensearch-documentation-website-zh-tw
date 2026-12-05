---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "篩選結果"
parent: Customizing search results
nav_order: 36
---

# 篩選搜尋結果

篩選條件會將搜尋結果縮小至符合確切條件的文件，例如產品類別或品牌。篩選條件不會影響相關性分數。如需更多資訊，請參閱[查詢與篩選脈絡]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)。

套用篩選條件的位置，決定該篩選條件會影響搜尋命中結果、彙總，或兩者皆影響：

- 布林查詢中的 `filter` 子句會同時篩選搜尋命中結果與彙總。
- `post_filter` 會篩選搜尋命中結果，但不會篩選彙總。
- `filter` 彙總會篩選單一彙總中的文件，而不會變更其他彙總。

本頁範例使用 `electronics` 索引。若要跟著操作，請建立該索引：

```json
PUT /electronics
{
  "mappings": {
    "properties": {
      "brand": { "type": "keyword" },
      "category": { "type": "keyword" },
      "price": { "type": "float" },
      "features": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

將文件新增至索引：

```json
POST /_bulk?refresh
{ "index": { "_index": "electronics", "_id": "1" } }
{ "brand": "BrandA", "category": "Smartphone", "price": 699.99, "features": ["5G", "Dual Camera"] }
{ "index": { "_index": "electronics", "_id": "2" } }
{ "brand": "BrandA", "category": "Laptop", "price": 1199.99, "features": ["Touchscreen", "16GB RAM"] }
{ "index": { "_index": "electronics", "_id": "3" } }
{ "brand": "BrandB", "category": "Smartphone", "price": 799.99, "features": ["5G", "Triple Camera"] }
{ "index": { "_index": "electronics", "_id": "4" } }
{ "brand": "BrandC", "category": "Smartphone", "price": 349.99, "features": ["Dual Camera"] }
{ "index": { "_index": "electronics", "_id": "5" } }
{ "brand": "BrandA", "category": "Smartphone", "price": 1099.99, "features": ["5G", "Triple Camera"] }
```
{% include copy-curl.html %}

## 篩選搜尋命中結果與彙總

若要同時篩選搜尋命中結果與彙總，請將篩選條件加入 `bool` 查詢的 `filter` 子句。例如，當購物者搜尋 `BrandA` 的智慧型手機時，下列請求只會傳回 `BrandA` 智慧型手機：

```json
GET /electronics/_search
{
  "query": {
    "bool": {
      "filter": [
        { "term": { "brand": "BrandA" }},
        { "term": { "category": "Smartphone" }}
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應包含兩支 `BrandA` 智慧型手機。由於這些文件是在篩選脈絡中比對，因此其 `_score` 為 `0.0`：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
    "max_score": 0.0,
    "hits": [
      {
        "_index": "electronics",
        "_id": "1",
        "_score": 0.0,
        "_source": {
          "brand": "BrandA",
          "category": "Smartphone",
          "price": 699.99,
          "features": [
            "5G",
            "Dual Camera"
          ]
        }
      },
      {
        "_index": "electronics",
        "_id": "5",
        "_score": 0.0,
        "_source": {
          "brand": "BrandA",
          "category": "Smartphone",
          "price": 1099.99,
          "features": [
            "5G",
            "Triple Camera"
          ]
        }
      }
    ]
  }
}
```
</details>

## 僅篩選搜尋命中結果

若要篩選搜尋命中結果而不變更彙總結果，請使用 `post_filter`。OpenSearch 會在計算彙總之後才套用 `post_filter`。此方法適用於分面導覽（faceted navigation），也就是購物者選取某個品牌後，仍需要看到其他可選取的品牌。

下列請求在搜尋命中結果中只會傳回 `BrandA` 智慧型手機，而 `brands` 彙總則會計算所有品牌的智慧型手機數量：

```json
GET /electronics/_search
{
  "query": {
    "bool": {
      "filter": { "term": { "category": "Smartphone" }}
    }
  },
  "aggs": {
    "brands": {
      "terms": { "field": "brand" }
    }
  },
  "post_filter": {
    "term": { "brand": "BrandA" }
  }
}
```
{% include copy-curl.html %}

回應的搜尋命中結果包含兩支 `BrandA` 智慧型手機，而 `brands` 彙總中則包含全部三個品牌：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
    "max_score": 0.0,
    "hits": [
      {
        "_index": "electronics",
        "_id": "1",
        "_score": 0.0,
        "_source": {
          "brand": "BrandA",
          "category": "Smartphone",
          "price": 699.99,
          "features": [
            "5G",
            "Dual Camera"
          ]
        }
      },
      {
        "_index": "electronics",
        "_id": "5",
        "_score": 0.0,
        "_source": {
          "brand": "BrandA",
          "category": "Smartphone",
          "price": 1099.99,
          "features": [
            "5G",
            "Triple Camera"
          ]
        }
      }
    ]
  },
  "aggregations": {
    "brands": {
      "doc_count_error_upper_bound": 0,
      "sum_other_doc_count": 0,
      "buckets": [
        {
          "key": "BrandA",
          "doc_count": 2
        },
        {
          "key": "BrandB",
          "doc_count": 1
        },
        {
          "key": "BrandC",
          "doc_count": 1
        }
      ]
    }
  }
}
```
</details>

若要在使用者套用篩選條件時讓分面選項保持顯示，請將 `post_filter` 與篩選彙總搭配使用。如需更多資訊，請參閱[在篩選期間保留分面選項]({{site.url}}{{site.baseurl}}/tutorials/faceted-search/#maintaining-facet-options-during-filtering)。

## 篩選單一彙總

若要篩選單一彙總中的文件，而不影響搜尋命中結果或其他彙總，請使用 [`filter` 彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/filter/)，並將該彙總巢狀置於其中。

下列請求會計算兩次智慧型手機的價格區間。`price_ranges` 彙總會計算所有智慧型手機的數量，而 `brand_a` 彙總的 `price_ranges` 子彙總只會計算 `BrandA` 智慧型手機的數量：

```json
GET /electronics/_search
{
  "size": 0,
  "query": {
    "bool": {
      "filter": { "term": { "category": "Smartphone" }}
    }
  },
  "aggs": {
    "price_ranges": {
      "range": {
        "field": "price",
        "ranges": [
          { "to": 500 },
          { "from": 500, "to": 1000 },
          { "from": 1000 }
        ]
      }
    },
    "brand_a": {
      "filter": {
        "term": { "brand": "BrandA" }
      },
      "aggs": {
        "price_ranges": {
          "range": {
            "field": "price",
            "ranges": [
              { "to": 500 },
              { "from": 500, "to": 1000 },
              { "from": 1000 }
            ]
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應在 `price_ranges` 中包含全部四支智慧型手機的價格區間，並在 `brand_a` 中包含兩支 `BrandA` 智慧型手機的價格區間：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 1,
  "timed_out": false,
  "terminated_early": true,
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
    "max_score": null,
    "hits": []
  },
  "aggregations": {
    "price_ranges": {
      "buckets": [
        {
          "key": "*-500.0",
          "to": 500.0,
          "doc_count": 1
        },
        {
          "key": "500.0-1000.0",
          "from": 500.0,
          "to": 1000.0,
          "doc_count": 2
        },
        {
          "key": "1000.0-*",
          "from": 1000.0,
          "doc_count": 1
        }
      ]
    },
    "brand_a": {
      "doc_count": 2,
      "price_ranges": {
        "buckets": [
          {
            "key": "*-500.0",
            "to": 500.0,
            "doc_count": 0
          },
          {
            "key": "500.0-1000.0",
            "from": 500.0,
            "to": 1000.0,
            "doc_count": 1
          },
          {
            "key": "1000.0-*",
            "from": 1000.0,
            "doc_count": 1
          }
        ]
      }
    }
  }
}
```
</details>
