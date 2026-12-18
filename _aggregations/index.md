---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "彙總"
has_children: false
nav_order: 5
nav_exclude: true
permalink: /aggregations/
redirect_from:
  - /query-dsl/aggregations/aggregations/
  - /opensearch/aggregations/
  - /query-dsl/aggregations/
  - /aggregations/index/
---

# 彙總

OpenSearch 不只能用於搜尋。透過彙總，您可以運用 OpenSearch 強大的分析引擎來分析資料，並從中擷取統計資訊。

彙總的使用案例相當廣泛，從即時分析資料以採取特定動作，到使用 OpenSearch Dashboards 建立視覺化儀表板都有。

OpenSearch 能在數毫秒內對大量資料集執行彙總。與查詢相比，彙總會耗用較多的 CPU 週期與記憶體。

## 一般彙總結構

彙總查詢的結構如下：

```json
GET _search
{
  "size": 0,
  "aggs": {
    "<aggregation_name>": {
      "<aggregation_type>": {}
    }
  }
}
```
{% include copy-curl.html %}

如果您只需要彙總結果，而不需要查詢結果，請將 `size` 設為 `0`。

在 `aggs` 屬性中（您也可以視需要改用 `aggregations`），您可以定義任意數量的彙總。每個彙總都由其名稱以及 OpenSearch 支援的其中一種彙總類型來定義。

彙總的名稱可協助您在回應中區分不同的彙總。`<aggregation_type>` 預留位置用於指定彙總類型，例如 `sum` 或 `min`。

## 彙總範例

下列範例使用 OpenSearch Dashboards 的電子商務範例資料。若要新增範例資料，請登入 OpenSearch Dashboards，選擇 **Home**，然後選擇 **Try our sample data**。在 **Sample eCommerce orders** 中，選擇 **Add data**。

此範例使用 `avg` 彙總來找出 `taxful_total_price` 欄位的平均值：

```json
GET opensearch_dashboards_sample_data_ecommerce/_search
{
  "size": 0,
  "aggs": {
    "avg_taxful_total_price": {
      "avg": {
        "field": "taxful_total_price"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應中包含一個 `aggregations` 區塊，其中含有計算出的平均值：

```json
{
  "took" : 1,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 4675,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [ ]
  },
  "aggregations" : {
    "avg_taxful_total_price" : {
      "value" : 75.05542864304813
    }
  }
}
```

## 彙總類型

彙總主要分為三種類型：

- [指標彙總](#metric-aggregations) -- 對數值欄位計算 `sum`、`min`、`max` 和 `avg` 等指標。
- [桶彙總](#bucket-aggregations) -- 依據特定條件將查詢結果分組。
- [管線彙總](#pipeline-aggregations) -- 將某個彙總的輸出作為另一個彙總的輸入。

### 指標彙總

指標彙總會對數值欄位值計算統計資訊：

- [`avg`]({{site.url}}{{site.baseurl}}/aggregations/metric/average/) -- 計算平均值。
- [`cardinality`]({{site.url}}{{site.baseurl}}/aggregations/metric/cardinality/) -- 計算不重複值的數量。
- [`extended_stats`]({{site.url}}{{site.baseurl}}/aggregations/metric/extended-stats/) -- 取得包含標準差在內的完整統計資訊。
- [`max`]({{site.url}}{{site.baseurl}}/aggregations/metric/maximum/) -- 找出最大值。
- [`min`]({{site.url}}{{site.baseurl}}/aggregations/metric/minimum/) -- 找出最小值。
- [`multivalue_doc_count`]({{site.url}}{{site.baseurl}}/aggregations/metric/multivalue-doc-count/) -- 計算指定欄位含有兩個以上值的文件數量。
- [`percentile`]({{site.url}}{{site.baseurl}}/aggregations/metric/percentile/) -- 計算百分位數（例如中位數、第 95 百分位數）。
- [`stats`]({{site.url}}{{site.baseurl}}/aggregations/metric/stats/) -- 取得基本統計資訊（`count`、`sum`、`min`、`max` 和 `avg`）。
- [`sum`]({{site.url}}{{site.baseurl}}/aggregations/metric/sum/) -- 計算值的總和。
- [`value_count`]({{site.url}}{{site.baseurl}}/aggregations/metric/value-count/) -- 計算非 null 值的數量。

如需完整的指標彙總清單，請參閱[指標彙總]({{site.url}}{{site.baseurl}}/aggregations/metric/)。

### 桶彙總

桶彙總會依據欄位值、範圍或其他條件，將文件分組到桶 (bucket) 中：

- [`terms`]({{site.url}}{{site.baseurl}}/aggregations/bucket/terms/) -- 依不重複的欄位值分組。
- [`date_histogram`]({{site.url}}{{site.baseurl}}/aggregations/bucket/date-histogram/) -- 依時間間隔分組。
- [`histogram`]({{site.url}}{{site.baseurl}}/aggregations/bucket/histogram/) -- 依數值間隔分組。
- [`range`]({{site.url}}{{site.baseurl}}/aggregations/bucket/range/) -- 依數值範圍分組。
- [`filter`]({{site.url}}{{site.baseurl}}/aggregations/bucket/filter/) -- 建立單一個符合篩選條件的桶。
- [`filters`]({{site.url}}{{site.baseurl}}/aggregations/bucket/filters/) -- 建立多個桶，每個篩選條件各對應一個桶。
- [`missing`]({{site.url}}{{site.baseurl}}/aggregations/bucket/missing/) -- 將缺少欄位值的文件分組。
- [`significant_terms`]({{site.url}}{{site.baseurl}}/aggregations/bucket/significant-terms/) -- 找出資料集中不尋常或值得注意的詞彙。

如需完整的桶彙總清單，請參閱[桶彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/)。

### 管線彙總

管線彙總會處理其他彙總的輸出：

- [`avg_bucket`]({{site.url}}{{site.baseurl}}/aggregations/pipeline/avg-bucket/) -- 計算跨桶的平均值。
- [`cumulative_sum`]({{site.url}}{{site.baseurl}}/aggregations/pipeline/cumulative-sum/) -- 計算跨桶的累計總和。
- [`bucket_sort`]({{site.url}}{{site.baseurl}}/aggregations/pipeline/bucket-sort/) -- 排序並限制傳回的桶數量。

如需完整的管線彙總清單，請參閱[管線彙總]({{site.url}}{{site.baseurl}}/aggregations/pipeline/)。

## 巢狀彙總

彙總中的彙總稱為_巢狀彙總_或_子彙總_。

指標彙總產生的是簡單結果，因此無法包含巢狀彙總。

桶彙總會產生文件桶，您可以將其巢狀置於其他彙總中。透過在桶彙總中巢狀放置指標彙總與桶彙總，您可以對資料執行複雜的分析。

### 一般巢狀彙總語法

```json
{
  "aggs": {
    "name": {
      "type": {
        "data"
      },
      "aggs": {
        "nested": {
          "type": {
            "data"
          }
        }
      }
    }
  }
}
```

內層的 `aggs` 關鍵字會開始一個新的巢狀彙總。父彙總與巢狀彙總的語法相同。巢狀彙總會在其前方父彙總的範圍內執行。

### 巢狀彙總範例

下列範例使用 OpenSearch Dashboards 的電子商務範例資料，依類別將訂單分組，並計算每個類別內的平均價格。此查詢會傳回依字母順序遞減排序的前 5 個類別：

```json
GET opensearch_dashboards_sample_data_ecommerce/_search
{
  "size": 0,
  "aggs": {
    "categories": {
      "terms": {
        "field": "category.keyword",
        "size": 5,
        "order": {
          "_key": "desc"
        }
      },
      "aggs": {
        "avg_price": {
          "avg": {
            "field": "taxful_total_price"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應中包含每個類別的桶，這些桶依字母順序遞減排序，且每個桶內都有計算出的平均價格：

```json
{
  "took" : 22,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 4675,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [ ]
  },
  "aggregations" : {
    "categories" : {
      "doc_count_error_upper_bound" : 0,
      "sum_other_doc_count" : 572,
      "buckets" : [
        {
          "key" : "Women's Shoes",
          "doc_count" : 1136,
          "avg_price" : {
            "value" : 92.8513836927817
          }
        },
        {
          "key" : "Women's Clothing",
          "doc_count" : 1903,
          "avg_price" : {
            "value" : 70.99312352207042
          }
        },
        {
          "key" : "Women's Accessories",
          "doc_count" : 830,
          "avg_price" : {
            "value" : 73.28953313253012
          }
        },
        {
          "key" : "Men's Shoes",
          "doc_count" : 944,
          "avg_price" : {
            "value" : 97.24356130826271
          }
        },
        {
          "key" : "Men's Clothing",
          "doc_count" : 2024,
          "avg_price" : {
            "value" : 73.81122043292984
          }
        }
      ]
    }
  }
}
```

如需更多巢狀彙總範例，請參閱[管線彙總]({{site.url}}{{site.baseurl}}/aggregations/pipeline/#buckets-path)。

您也可以將彙總與搜尋查詢搭配使用，在彙總之前先縮小要分析的資料範圍。如果您沒有加入查詢，OpenSearch 會隱含使用 `match_all` 查詢。

## 使用彙總

您可以透過 OpenSearch API 或 OpenSearch Dashboards 使用彙總。

### 使用彙總 API

您可以使用 cURL 等工具從命令列執行彙總請求，也可以從 OpenSearch Dashboards 的 Dev Tools 主控台執行。如需使用 Dev Tools 主控台的詳細資訊，請參閱[在 Dev Tools 主控台中執行查詢]({{site.url}}{{site.baseurl}}/dashboards/visualize/run-queries/)。

如需 API 請求與回應範例，請參閱[彙總範例](#example-aggregation)與[巢狀彙總範例](#nested-aggregation-example)章節。如需各彙總類型的詳細語法與參數，請參閱[彙總類型](#aggregation-types)章節所列的各類型專屬文件頁面。如需對範例資料集執行彙總的實作教學，請參閱[使用彙總摘要資料]({{site.url}}{{site.baseurl}}/getting-started/analyze-data/#summarize-data-using-aggregations)。

### 在 OpenSearch Dashboards 中使用彙總

OpenSearch Dashboards 中的許多視覺化類型都以彙總為基礎。當您建立視覺化時，OpenSearch Dashboards 會根據您的選擇自動產生彙總查詢。如果您是 OpenSearch Dashboards 新手，請參閱 [OpenSearch Dashboards 入門]({{site.url}}{{site.baseurl}}/dashboards/getting-started/)。

您在 **Visualize** 應用程式中看到的指標與桶 (bucket) 選項，對應本頁所述的彙總類型。`Count` 是預設的 Y 軸指標，會顯示每個桶中的文件數量（`doc_count`），且不需要選取欄位。

**Visualize** 應用程式提供下列指標：`Count`、`Average`、`Max`、`Median`、`Min`、`Percentile Ranks`、`Percentiles`、`Standard Deviation`、`Sum`、`Top Hit`、`Unique Count`、`Cumulative Sum`、`Derivative`、`Moving Avg`、`Serial Diff`、`Average Bucket`、`Max Bucket`、`Min Bucket` 和 `Sum Bucket`。

**Visualize** 應用程式提供下列桶彙總：`Date Histogram`、`Date Range`、`Filters`、`Histogram`、`IPv4 Range`、`Range`、`Significant Terms` 和 `Terms`。

如需各選項的說明，以及這些選項如何對應至 Aggregations API，請參閱[設定視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/configuring-viz/#data-tab)。如需實作教學，請參閱[建立以彙總為基礎的視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/aggregation-based-viz/)。

## 文字欄位上的彙總

根據預設，OpenSearch 不支援對 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 欄位進行彙總。由於 `text` 欄位會經過斷詞，對 `text` 欄位進行彙總時，必須將斷詞過程反轉回原始字串，再據此建立彙總。這類操作會耗用大量記憶體，並降低叢集效能。

雖然您可以在對應中將 [`fielddata`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/#parameters) 參數設定為 `true`，以啟用 `text` 欄位上的彙總，但彙總仍是以斷詞後的字詞為基礎，而非原始文字。

建議您將 `text` 欄位的原始版本保留為可用於彙總的 [`keyword`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/) 欄位。

以下範例會建立一個 `product_name` 欄位，其中包含名為 `raw` 的 `keyword` 子欄位。您可以對 `product_name.raw` 而非 `product_name` 執行彙總：

```json
PUT products
{
  "mappings": {
    "properties": {
      "product_name": {
        "type": "text",
        "fielddata": true,
        "fields": {
          "raw": {
            "type": "keyword"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

如需對應的詳細資訊，請參閱[對應]({{site.url}}{{site.baseurl}}/mappings/)。

## 限制

由於彙總器處理所有值時都使用 `double` 資料類型，因此大於或等於 2<sup>53</sup> 的 `long` 值會是近似值。

## 後續步驟

- 探索[指標彙總]({{site.url}}{{site.baseurl}}/aggregations/metric/)，以計算資料的統計數值。
- 了解[桶彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/)，以依類別、範圍或時間間隔將資料分組並加以分析。
- 探索[管線彙總]({{site.url}}{{site.baseurl}}/aggregations/pipeline/)，使用其他彙總的輸出進行進階分析。
- 使用彙總建立 [OpenSearch Dashboards 中的視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/viz-index/)。
- 如需使用彙總與後置篩選器 (post filter) 建置多面向搜尋的教學，請參閱[在 OpenSearch 中實作多面向搜尋]({{site.url}}{{site.baseurl}}/tutorials/faceted-search/)。
