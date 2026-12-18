---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "多值文件計數"
parent: Metric aggregations
nav_order: 75
---

# 多值文件計數彙總
**3.8 版引入**
{: .label .label-purple }

`multivalue_doc_count` 彙總是一種單值指標彙總，用於計算特定欄位中含有兩個以上值的文件數量。無論文件含有多少個值，每份符合條件的文件只會計算一次。若要計算值本身的數量，請使用 [`value_count`]({{site.url}}{{site.baseurl}}/aggregations/metric/value-count/) 彙總。

此彙總適合用來找出含有多值欄位的文件，例如被指派到多個類別的產品。

## 計算重複值

重複值是否計入兩個值的門檻，取決於欄位類型：

- 對於 `keyword` 和 `ip` 欄位，重複值只會儲存一次。含有 `["Books", "Books"]` 的文件只有一個值，因此不會被計入。
- 對於數值、`date` 和 `boolean` 欄位，每個值都會儲存，包括重複值。含有 `[5, 5]` 的文件有兩個值，因此會被計入。

由指令碼產生的值不會去除重複。若指令碼為某份文件傳回 `["Books", "Books"]`，就會產生兩個值，因此該文件會被計入。

## 參數

`multivalue_doc_count` 彙總接受下列參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `field` | 字串 | 要計算值的欄位。必須提供 `field` 或 `script` 其中之一。|
| `script` | 物件 | 為每份文件產生要計算之值的指令碼。必須提供 `field` 或 `script` 其中之一。 |

## 範例

建立 `products` 索引，其中 `categories` 為 `keyword` 欄位：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "name": {
        "type": "text"
      },
      "categories": {
        "type": "keyword"
      }
    }
  }
}
```
{% include copy-curl.html %}

新增三項產品，其中兩項屬於多個類別：

```json
POST /products/_bulk
{ "index": { "_id": "1" } }
{ "name": "Laptop", "categories": ["Electronics", "Computers"] }
{ "index": { "_id": "2" } }
{ "name": "Novel", "categories": ["Books"] }
{ "index": { "_id": "3" } }
{ "name": "USB hub", "categories": ["Electronics", "Accessories", "Computers"] }
```
{% include copy-curl.html %}

下列查詢會計算屬於多個類別的產品數量：

```json
GET /products/_search
{
  "size": 0,
  "aggs": {
    "products_with_multiple_categories": {
      "multivalue_doc_count": {
        "field": "categories"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應顯示有兩份文件含有多個類別：

```json
{
  ...
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "aggregations": {
    "products_with_multiple_categories": {
      "value": 2
    }
  }
}
```

彙總名稱（`products_with_multiple_categories`）同時也是從回應中擷取彙總結果時所使用的鍵。

### 使用指令碼

您可以使用指令碼為每份文件產生值。下列範例使用 Painless 指令碼，計算含有兩個以上類別的文件：

```json
GET /products/_search
{
  "size": 0,
  "aggs": {
    "products_with_multiple_categories": {
      "multivalue_doc_count": {
        "script": {
          "source": "return doc['categories'];"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

此彙總傳回的結果與以欄位為基礎的範例相同：

```json
{
  ...
  "aggregations": {
    "products_with_multiple_categories": {
      "value": 2
    }
  }
}
```

### 使用預存指令碼

若要在多個查詢中重複使用指令碼，請儲存該指令碼並透過 ID 參照。首先，建立一個預存指令碼，讀取透過 `field` 參數傳入的欄位：

```json
PUT /_scripts/my_multivalue_doc_count_script
{
  "script": {
    "lang": "painless",
    "source": "return doc[params.field];"
  }
}
```
{% include copy-curl.html %}

接著透過 ID 參照該預存指令碼，並在 `params` 中傳入欄位名稱：

```json
GET /products/_search
{
  "size": 0,
  "aggs": {
    "products_with_multiple_categories": {
      "multivalue_doc_count": {
        "script": {
          "id": "my_multivalue_doc_count_script",
          "params": {
            "field": "categories"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

此彙總傳回的結果與以欄位為基礎的範例相同：

```json
{
  ...
  "aggregations": {
    "products_with_multiple_categories": {
      "value": 2
    }
  }
}
```
