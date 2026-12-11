---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "索引彙總 API"
parent: Index rollups
nav_order: 10
---

# 索引彙總 API

使用索引彙總 (index rollup) 操作，以程式設計方式處理索引彙總工作。

---

#### 目錄
- TOC
{:toc}


---

## 建立或更新索引彙總工作
**1.0 版推出**
{: .label .label-purple }

建立或更新索引彙總工作。若要更新現有工作，請提供 `if_seq_no` 和 `if_primary_term` 參數，您可以從[取得索引彙總工作](#get-an-index-rollup-job)的回應中讀取這些參數。更新時若省略這些參數，會傳回 `409 version_conflict_engine_exception`。更新時也必須重複提供該工作目前的 `schedule.interval.start_time`。

#### 請求

若要建立工作，請傳送下列請求：

```json
PUT _plugins/_rollup/jobs/{rollup_id}
{
  "rollup": {
    "source_index": "nyc-taxi-data",
    "target_index": "rollup-nyc-taxi-data",
    "target_index_settings":{
      "index.number_of_shards": 1,
      "index.number_of_replicas": 1,
      "index.codec": "best_compression"
    },
    "schedule": {
      "interval": {
        "period": 1,
        "unit": "Days"
      }
    },
    "description": "Example rollup job",
    "enabled": true,
    "page_size": 200,
    "delay": 0,
    "continuous": false,
    "routing_field": "PULocationID",
    "dimensions": [
      {
        "date_histogram": {
          "source_field": "tpep_pickup_datetime",
          "fixed_interval": "1h",
          "timezone": "America/Los_Angeles"
        }
      },
      {
        "terms": {
          "source_field": "PULocationID"
        }
      }
    ],
    "metrics": [
      {
        "source_field": "passenger_count",
        "metrics": [
          {
            "avg": {}
          },
          {
            "sum": {}
          },
          {
            "max": {}
          },
          {
            "min": {}
          },
          {
            "value_count": {}
          }
        ]
      }
    ]
  }
}
```
{% include copy-curl.html %}

若要更新現有工作，請加入 `if_seq_no` 和 `if_primary_term` 參數，並傳送完整的工作定義，包括其目前的 `start_time`：

```json
PUT _plugins/_rollup/jobs/{rollup_id}?if_seq_no=1&if_primary_term=1
```
{% include copy-curl.html %}

您可以指定下列選項。

選項 | 說明 | 類型 | 必要
:--- |:--- |:--- |:--- |
`source_index` | 彙總工作讀取資料的來源索引。不可包含萬用字元。 | 字串 | 是
`target_index` | 指定要將彙總資料匯入的目標索引。您可以建立新的目標索引，或使用現有索引。目標索引不可混合原始資料與彙總資料。此欄位支援動態產生的索引名稱，例如 {% raw %}`rollup_{{ctx.source_index}}`{% endraw %}，其中 `source_index` 不可包含萬用字元。 | 字串 | 是
`target_index_settings` | 指定要套用至彙總期間所建立之目標索引的任何[索引設定]({{site.url}}{{site.baseurl}}/im-plugin/index-settings/)。 | 物件 | 否
`schedule` | 索引彙總工作的排程，可以是間隔或 [cron 運算式]({{site.url}}{{site.baseurl}}/api-reference/cron-expressions/)。 | 物件 | 是
`schedule.interval` | 指定彙總工作的執行頻率。 | 物件 | 否
`schedule.interval.start_time` | 間隔的開始時間。若建立工作時省略此值，OpenSearch 會將其設為目前時間。更新工作時為必要。 | 時間戳記 | 否
`schedule.interval.period` | 定義間隔週期。 | 字串 | 是
`schedule.interval.unit` | 指定間隔的時間單位。 | 字串 | 是
`schedule.cron` | 指定 cron 運算式來定義彙總頻率，以取代間隔。請指定 `schedule.interval` 或 `schedule.cron` 其中之一，不可同時指定兩者。 | 物件 | 否
`schedule.cron.expression` | 指定 Unix cron 運算式。 | 字串 | 是
`schedule.cron.timezone` | 指定 IANA 時區資料庫所定義的時區。預設為 UTC。 | 字串 | 否
`description` | 描述彙總工作。 | 字串 | 是
`enabled` | 若為 true，則會排程索引彙總工作。預設為 `true`。 | 布林值 | 否
`continuous` | 指定索引彙總工作是要持續不斷地彙總資料，還是對目前資料集執行一次後即停止。預設為 `false`。 | 布林值 | 否
`page_size` | 指定彙總期間每次要分頁處理的桶 (bucket) 數量。 | 數字 | 是
`delay` | 延遲執行索引彙總工作的毫秒數。 | 長整數 | 否
`dimensions` | 指定用於建立彙總時間範圍維度的彙總。支援的群組為 `terms`、`histogram` 和 `date_histogram`。如需詳細資訊，請參閱[桶彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/index/)。 | 陣列 | 是
`routing_field` | 某個 `terms` 維度的 `source_field`，用來作為目標索引中彙總文件的路由值。設定後，每個彙總文件都會使用該維度的值作為其路由值來編製索引。這可確保指定相同 `routing` 值的搜尋會導向正確的分片，並能找到彙總文件。若未設定，彙總文件會依據文件 ID 分散至各分片，而指定 `routing` 值的搜尋可能不會傳回相符的文件。此值必須與 `dimensions` 中所定義的其中一個 `terms` 維度的 `source_field` 相符。此設定不可變更，更新現有彙總工作時無法修改。適用於 OpenSearch 3.7 及更新版本。 | 字串 | 否
`metrics` | 指定物件清單，代表您要計算的欄位與指標。支援的指標為 `sum`、`max`、`min`、`value_count`、`avg` 和 `cardinality`。如需詳細資訊，請參閱[指標彙總]({{site.url}}{{site.baseurl}}/aggregations/metric/index/)。 | 陣列 | 否


#### 回應範例

```json
{
  "_id": "<rollup_id>",
  "_version": 1,
  "_seq_no": 1,
  "_primary_term": 1,
  "rollup": {
    "rollup_id": "<rollup_id>",
    "enabled": true,
    "schedule": {
      "interval": {
        "start_time": 1680159934649,
        "period": 1,
        "unit": "Days",
        "schedule_delay": 0
      }
    },
    "last_updated_time": 1680159934649,
    "enabled_time": 1680159934649,
    "description": "Example rollup job",
    "schema_version": 30,
    "source_index": "nyc-taxi-data",
    "target_index": "rollup-nyc-taxi-data",
    "target_index_settings": {
      "index": {
        "number_of_shards": "1",
        "codec": "best_compression",
        "number_of_replicas": "1"
      }
    },
    "metadata_id": null,
    "page_size": 200,
    "delay": 0,
    "continuous": false,
    "routing_field": "PULocationID",
    "dimensions": [
      {
        "date_histogram": {
          "fixed_interval": "1h",
          "source_field": "tpep_pickup_datetime",
          "target_field": "tpep_pickup_datetime",
          "timezone": "America/Los_Angeles"
        }
      },
      {
        "terms": {
          "source_field": "PULocationID",
          "target_field": "PULocationID"
        }
      }
    ],
    "metrics": [
      {
        "source_field": "passenger_count",
        "metrics": [
          {
            "avg": {}
          },
          {
            "sum": {}
          },
          {
            "max": {}
          },
          {
            "min": {}
          },
          {
            "value_count": {}
          }
        ]
      }
    ]
  }
}
```


## 取得索引彙總工作
**1.0 版推出**
{: .label .label-purple }

根據 `rollup_id` 傳回索引彙總工作的所有資訊。

#### 請求

```json
GET _plugins/_rollup/jobs/{rollup_id}
```


#### 回應範例

```json
{
  "_id": "my_rollup",
  "_version": 3,
  "_seq_no": 1,
  "_primary_term": 1,
  "rollup": { ... }
}
```


---

## 刪除索引彙總工作
**1.0 版推出**
{: .label .label-purple }

根據 `rollup_id` 刪除索引彙總工作。

#### 請求

```json
DELETE _plugins/_rollup/jobs/{rollup_id}
```
{% include copy-curl.html %}

#### 回應範例

```json
{
  "_index": ".opendistro-ism-config",
  "_id": "my_rollup",
  "_version": 4,
  "result": "deleted",
  "forced_refresh": true,
  "_shards": {
    "total": 2,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 15,
  "_primary_term": 1
}
```

針對不存在的工作發出請求時，會傳回 `404`。

---


## 啟動或停止索引彙總工作
**1.0 版推出**
{: .label .label-purple }

啟動或停止索引彙總工作。

#### 請求

```json
POST _plugins/_rollup/jobs/{rollup_id}/_start
POST _plugins/_rollup/jobs/{rollup_id}/_stop
```


#### 回應範例

```json
{
  "acknowledged": true
}
```


---

## 說明索引彙總工作
**1.0 版推出**
{: .label .label-purple }

傳回索引彙總工作的中繼資料資訊。

#### 請求

```json
GET _plugins/_rollup/jobs/{rollup_id}/_explain
```


#### 回應範例：工作尚未執行

當彙總工作尚未執行時，兩個欄位都會傳回 `null`：

```json
{
  "example_rollup": {
    "metadata_id": null,
    "rollup_metadata": null
  }
}
```

#### 回應範例：工作已執行

彙總工作至少執行一次後，回應會包含詳細的中繼資料與統計資料：

```json
{
  "example_rollup": {
    "metadata_id": "GtWGlZwBm3bOohSSvi2r",
    "rollup_metadata": {
      "rollup_id": "example_rollup",
      "last_updated_time": 1772035161995,
      "status": "finished",
      "failure_reason": null,
      "stats": {
        "pages_processed": 2,
        "documents_processed": 3,
        "rollups_indexed": 3,
        "index_time_in_millis": 28,
        "search_time_in_millis": 46
      }
    }
  }
}
```

對於持續性彙總工作，`rollup_metadata` 物件可能會包含其他欄位，例如 `next_window_start_time` 和 `next_window_end_time`，用以表示下一次排程執行的時間範圍。
{: .note}

#### 回應欄位

回應以彙總工作 ID 作為索引鍵，並包含下列欄位。

欄位 | 說明
:--- | :---
`metadata_id` | 儲存在系統索引中的彙總中繼資料的文件 ID。若彙總工作尚未執行，則傳回 `null`。
`rollup_metadata` | 彙總工作執行的中繼資料。若彙總工作尚未執行，則傳回 `null`。有內容時，會包含下列巢狀欄位。
`rollup_metadata.rollup_id` | 彙總工作的 ID。
`rollup_metadata.last_updated_time` | 彙總工作上次更新的時間戳記（自 Epoch 起算的毫秒數）。
`rollup_metadata.status` | 彙總工作的目前狀態。可能的值為 `init`（工作正在初始化）、`started`（工作目前正在執行）、`finished`（工作已成功完成）、`failed`（工作發生錯誤）、`stopped`（工作已停止）或 `retry`（工作在失敗後正在重試）。
`rollup_metadata.failure_reason` | 工作失敗時的失敗原因。若工作成功，則傳回 `null`。
`rollup_metadata.stats` | 彙總工作執行的統計資料。
`rollup_metadata.stats.pages_processed` | 彙總期間處理的頁數。
`rollup_metadata.stats.documents_processed` | 彙總期間處理的文件總數。
`rollup_metadata.stats.rollups_indexed` | 已建立並編製索引的彙總文件數量。
`rollup_metadata.stats.index_time_in_millis` | 為彙總文件編製索引所花費的時間，以毫秒為單位。
`rollup_metadata.stats.search_time_in_millis` | 搜尋來源文件所花費的時間，以毫秒為單位。
