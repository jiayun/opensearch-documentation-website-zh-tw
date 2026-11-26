---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "恢復匯入"
parent: Pull-based ingestion management
grand_parent: Index APIs
nav_order: 20
---

# 恢復匯入 API
**3.0 版推出**
{: .label .label-purple }

為一個或多個已使用 [Pause Ingestion API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pause-ingestion/) 暫停的索引恢復匯入。恢復後，OpenSearch 會針對指定索引中的所有分片，繼續從串流來源取用資料。

在恢復操作中，您可以選擇重設串流取用者，使其從特定位移或時間戳記開始讀取。如果指定了重設設定，則在對索引套用恢復操作之前，所選分片的所有取用者都會先重設。重設取用者也會觸發內部排清，以保存變更。

## 端點

```json
POST /{index}/ingestion/_resume
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要/選用 | 說明 |
| :--- | :--- | :--- | :--- |
| `index` | 字串 | 必要 | 要恢復匯入的索引。可以是以逗號分隔的多個索引名稱清單。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `cluster_manager_timeout` | 時間單位 | 等待連線至叢集管理員節點的時間長度。預設為 `30s`。 |
| `timeout` | 時間單位 | 等待叢集回應的時間長度。預設為 `30s`。 |

## 請求本文欄位

下表列出可用的請求本文欄位。

| 欄位 | 資料類型 | 必要/選用 | 說明 |
| :--- | :--- | :--- | :--- |
| `reset_settings` | 物件陣列 | 選用 | 重設設定的清單，每個要重設的分片各一項。若未提供，OpenSearch 會針對指定索引中的每個分片，從目前位置恢復匯入。請參閱[重設設定](#reset-settings)。 |

### 重設設定

`reset_settings` 陣列中的每個物件都包含下列欄位。

| 欄位 | 資料類型 | 必要/選用 | 說明 |
| :--- | :--- | :--- | :--- |
| `shard` | 整數 | 必要 | 要重設的分片。 |
| `mode` | 字串 | 必要 | 重設模式。有效值為 `offset`（正整數位移）和 `timestamp`（以毫秒為單位的 Unix 時間戳記）。 |
| `value` | 字串 | 必要 | &ensp;&#x2022; `offset`：Apache Kafka 位移或 Amazon Kinesis 序號<br>&ensp;&#x2022; `timestamp`：以毫秒為單位的 Unix 時間戳記。 |

## 範例請求：從目前位置恢復匯入

若要在不指定重設設定的情況下恢復匯入，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: POST /my-index/ingestion/_resume
-->
{% capture step1_rest %}
POST /my-index/ingestion/_resume
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.resume(
  index = "my-index"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例回應

```json
{
  "acknowledged": true,
  "shards_acknowledged": true
}
```

## 範例請求：從特定位移恢復匯入

若要在恢復匯入時將分片 `0` 重設至位移 `1`，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: POST /my-index/ingestion/_resume
body: |
{
  "reset_settings": [
    {
      "shard": 0,
      "mode": "offset",
      "value": "1"
    }
  ]
}
-->
{% capture step1_rest %}
POST /my-index/ingestion/_resume
{
  "reset_settings": [
    {
      "shard": 0,
      "mode": "offset",
      "value": "1"
    }
  ]
}
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.resume(
  index = "my-index",
  body =   {
    "reset_settings": [
      {
        "shard": 0,
        "mode": "offset",
        "value": "1"
      }
    ]
  }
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
| `acknowledged` | 布林值 | 恢復請求是否已獲確認。 |
| `shards_acknowledged` | 布林值 | 恢復請求是否已獲各個分片確認。 |
| `failures` | 物件陣列 | 分片層級失敗的清單。請參閱[失敗](#failures)。 |
| `error` | 字串 | 請求層級的錯誤訊息（如有）。 |

### 失敗

`failures` 陣列中的每個物件都包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `shard` | 整數 | 分片編號。 |
| `error` | 字串 | 分片層級的錯誤訊息。 |
