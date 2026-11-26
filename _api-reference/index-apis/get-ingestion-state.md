---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "取得匯入狀態"
parent: Pull-based ingestion management
grand_parent: Index APIs
nav_order: 30
---

# 取得匯入狀態 API
**於 3.0 版推出**
{: .label .label-purple }

傳回使用[拉取式匯入（pull-based ingestion）]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/)的一或多個索引中，每個分片目前的匯入狀態。此 API 支援分頁。

## 端點

```json
GET /{index}/ingestion/_state
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要/選用 | 說明 |
| :--- | :--- | :--- | :--- |
| `index` | 字串 | 必要 | 要傳回其匯入狀態的索引。可以是以逗號分隔的多個索引名稱清單。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `size` | 整數 | 每頁要傳回的結果數量。 |
| `next_token` | 字串 | 用於擷取下一頁結果的權杖。請使用前一個回應中的 `next_page_token` 值。 |
| `timeout` | 時間單位 | 等待叢集回應的時間長度。預設為 `30s`。 |

## 請求範例：擷取匯入狀態

若要取得 `my-index` 的匯入狀態，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /my-index/ingestion/_state
-->
{% capture step1_rest %}
GET /my-index/ingestion/_state
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.get_state(
  index = "my-index"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

回應包含 `my-index` 中每個分片的匯入狀態。如果某個分片無法傳回其狀態，該失敗會列在 `_shards.failures` 中：

```json
{
  "_shards": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "ingestion_state": {
    "my-index": [
      {
        "shard": 0,
        "poller_state": "POLLING",
        "error_policy": "DROP",
        "poller_paused": false,
        "write_block_enabled": false,
        "batch_start_pointer": "KafkaOffset{offset=17735361}",
        "is_primary": true,
        "node": "node-a"
      }
    ]
  }
}
```

## 請求範例：將結果分頁

若要每頁傳回 20 筆結果，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /my-index/ingestion/_state?size=20
-->
{% capture step1_rest %}
GET /my-index/ingestion/_state?size=20
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.get_state(
  index = "my-index",
  params = { "size": "20" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

如果還有更多結果，回應會包含 `next_page_token` 欄位。若要擷取下一頁，請在 `next_token` 查詢參數中提供該欄位的值：

<!-- spec_insert_start
component: example_code
rest: GET /my-index/ingestion/_state?size=20&next_token=<next_page_token>
-->
{% capture step1_rest %}
GET /my-index/ingestion/_state?size=20&next_token=<next_page_token>
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.get_state(
  index = "my-index",
  params = { "size": "20", "next_token": "<next_page_token>" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應本文欄位

下表列出所有回應本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `_shards` | 物件 | 已傳回或無法傳回其匯入狀態的分片數量。請參閱[分片](#shards)。 |
| `ingestion_state` | 物件 | 每個所請求索引的匯入狀態。每個鍵是索引名稱，其值是一個陣列，包含該索引中每個分片的狀態。請參閱[分片匯入狀態](#shard-ingestion-state)。 |
| `next_page_token` | 字串 | 用於擷取下一頁結果的權杖。請在 `next_token` 查詢參數中傳遞此值。僅在還有更多結果時傳回。 |

### 分片

`_shards` 物件包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `total` | 整數 | 請求匯入狀態的分片總數。 |
| `successful` | 整數 | 已傳回其匯入狀態的分片數量。 |
| `failed` | 整數 | 無法傳回其匯入狀態的分片數量。 |
| `failures` | 物件陣列 | 分片失敗清單。僅在至少一個分片失敗時傳回。請參閱[分片失敗](#shard-failures)。 |

### 分片失敗

`_shards.failures` 陣列中的每個物件包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `shard` | 整數 | 分片編號。 |
| `index` | 字串 | 包含該分片的索引名稱。 |
| `status` | 字串 | 失敗的 HTTP 狀態，例如 `INTERNAL_SERVER_ERROR`。 |
| `reason` | 物件 | 失敗的原因，包含錯誤 `type`（例如 `timeout_exception`）以及 `reason` 中的錯誤訊息。 |

### 分片匯入狀態

`ingestion_state` 陣列中的每個物件包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `shard` | 整數 | 分片編號。 |
| `poller_state` | 字串 | 分片輪詢器目前的狀態。有效值為 `NONE`、`POLLING`、`PROCESSING`、`PAUSED` 和 `CLOSED`。 |
| `error_policy` | 字串 | 處理失敗訊息的政策：`DROP` 或 `BLOCK`。請參閱[更新錯誤政策]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#updating-the-error-policy)。 |
| `poller_paused` | 布林值 | 該分片的匯入是否已暫停。 |
| `write_block_enabled` | 布林值 | 該分片是否已啟用寫入封鎖。 |
| `batch_start_pointer` | 字串 | 分片復原期間，輪詢器在來源中繼續讀取的位置，例如 Kafka 位移或 Kinesis 序號。 |
| `is_primary` | 布林值 | 該分片副本是否為主要分片。 |
| `node` | 字串 | 託管該分片副本的節點名稱。 |
