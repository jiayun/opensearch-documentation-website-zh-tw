---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "中位數絕對偏差"
parent: Metric aggregations
nav_order: 65
redirect_from:
  - /query-dsl/aggregations/metric/median-absolute-deviation/
---

# 中位數絕對偏差彙總

`median_absolute_deviation` 彙總是單一值的指標彙總。中位數絕對偏差是一種變異性指標，用於衡量資料相對於中位數的離散程度。

標準差依賴平方誤差項。與標準差相比，中位數絕對偏差較不受離群值影響，適合用來描述非常態分布的資料。

中位數絕對偏差的計算方式如下：

```
median_absolute_deviation = median( | x<sub>i</sub> - median(x<sub>i</sub>) | )
```


由於記憶體限制，OpenSearch 會估算 `median_absolute_deviation`，而非直接計算。此估算的運算成本很高。您可以調整估算準確度與效能之間的取捨。如需詳細資訊，請參閱[調整估算準確度](#adjusting-estimation-accuracy)。

## 參數

`median_absolute_deviation` 彙總接受下列參數。

| 參數 | 必要/選用 | 資料類型      | 說明 |
| :--       | :--               | :--            | :--         |
| `field`   | 必要          | 字串         | 要計算中位數絕對偏差的數值欄位名稱。 |
| `missing` | 選用          | 數值        | 當欄位值缺失時要指派的值。若未提供，具有缺失值的文件會從估算中省略。 |
| `compression` | 選用          | 數值        | 用於[調整估算準確度與效能之間平衡](#adjusting-estimation-accuracy)的參數。`compression` 的值必須大於 `0`。預設值為 `1000`。 |

## 範例

下列範例計算 `opensearch_dashboards_sample_data_flights` 資料集中 `DistanceMiles` 欄位的中位數絕對偏差：

```json
GET opensearch_dashboards_sample_data_flights/_search
{
  "size": 0,
  "aggs": {
    "median_absolute_deviation_DistanceMiles": {
      "median_absolute_deviation": {
        "field": "DistanceMiles"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 回應範例

如下列回應範例所示，此彙總會在 `median_absolute_deviation_DistanceMiles` 變數中傳回中位數絕對偏差的估計值：

```json
{
  "took": 490,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 10000,
      "relation": "gte"
    },
    "max_score": null,
    "hits": []
  },
  "aggregations": {
    "median_absolute_deviation_DistanceMiles": {
      "value": 1830.917892238693
    }
  }
}
```

## 缺失值

OpenSearch 在計算 `median_absolute_deviation` 時會忽略缺失值和 null 值。

您可以為彙總欄位的缺失值指派一個值。如需詳細資訊，請參閱[缺失值彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/missing/)。

## 調整估算準確度

中位數絕對偏差是使用 [t-digest](https://github.com/tdunning/t-digest/tree/main) 資料結構計算而得，此結構接受 `compression` 參數，用以平衡效能與估算準確度。較低的 `compression` 值可提升效能，但可能降低估算準確度，如下列請求所示：

```json
GET opensearch_dashboards_sample_data_flights/_search
{
  "size": 0,
  "aggs": {
    "median_absolute_deviation_DistanceMiles": {
      "median_absolute_deviation": {
        "field": "DistanceMiles",
        "compression": 10
      }
    }
  }
}
```
{% include copy-curl.html %}

估算誤差取決於資料集，但通常低於 5%，即使 `compression` 值低至 `100` 亦然。（此處使用 `10` 這個較低的範例值，是為了說明取捨效果，不建議實際使用。）

請注意，在下列回應中，計算時間（`took` 時間）有所減少，而估計參數的值準確度則略為降低。

供您參考，OpenSearch 對 `DistanceMiles` 中位數絕對偏差的最佳估計值（將 `compression` 設為任意高的值）為 `1831.076904296875`：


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
      "value": 10000,
      "relation": "gte"
    },
    "max_score": null,
    "hits": []
  },
  "aggregations": {
    "median_absolute_deviation_DistanceMiles": {
      "value": 1836.265614211182
    }
  }
}
```
