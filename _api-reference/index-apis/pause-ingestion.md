---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "暫停匯入"
parent: Pull-based ingestion management
grand_parent: Index APIs
nav_order: 10
---

# 暫停匯入 API
**3.0 版推出**
{: .label .label-purple }

暫停一或多個索引的匯入。暫停後，OpenSearch 會停止為指定索引中的所有分片從串流來源取用資料。若要重新開始匯入，請使用[恢復匯入 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/resume-ingestion/)。

## 端點

```json
POST /{index}/ingestion/_pause
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要/選用 | 說明 |
| :--- | :--- | :--- | :--- |
| `index` | 字串 | 必要 | 要暫停的索引。可以是以逗號分隔的多個索引名稱清單。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- | 
| `cluster_manager_timeout` | 時間單位 | 等待連線至叢集管理員節點的時間長度。預設為 `30s`。 |
| `timeout` | 時間單位 | 等待叢集回應的時間長度。預設為 `30s`。 |

## 請求範例

<!-- spec_insert_start
component: example_code
rest: POST /my-index/ingestion/_pause
-->
{% capture step1_rest %}
POST /my-index/ingestion/_pause
{% endcapture %}

{% capture step1_python %}


response = client.ingestion.pause(
  index = "my-index"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

```json
{
  "acknowledged": true,
  "shards_acknowledged": true
}
```

## 回應本文欄位

下表列出所有回應本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `acknowledged` | 布林值 | 暫停請求是否已獲確認。 |
| `shards_acknowledged` | 布林值 | 暫停請求是否已獲個別分片確認。 |
| `failures` | 物件陣列 | 分片層級失敗的清單。請參閱[失敗](#failures)。 |
| `error` | 字串 | 請求層級的錯誤訊息（如有）。 |

### 失敗

`failures` 陣列中的每個物件都包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `shard` | 整數 | 分片編號。 |
| `error` | 字串 | 分片層級的錯誤訊息。 |
