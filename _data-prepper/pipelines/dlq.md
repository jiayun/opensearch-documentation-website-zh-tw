---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "死信佇列"
parent: Pipelines
nav_order: 15
---

# 死信佇列

死信佇列（DLQ）會儲存 OpenSearch Data Prepper 無法處理或傳遞的事件，讓您稍後可以分析並重新處理這些事件。例如，當 `opensearch` 接收器（sink）因文件與索引對應衝突而無法將文件編製索引時，Data Prepper 可以將失敗的事件傳送至 DLQ。

Data Prepper 支援下列類型的 DLQ：

- [DLQ 管線](#dlq-pipeline)：名為 `dlq_pipeline` 的管線，會接收來自所有其他管線的失敗事件。DLQ 管線是建議使用的 DLQ 類型。
- [接收器層級 S3 DLQ](#sink-level-s3-dlq)：外掛程式（例如 `opensearch` 接收器）中的 `dlq` 設定，會將該外掛程式的失敗事件寫入 Amazon Simple Storage Service (Amazon S3) 儲存貯體。

## DLQ 管線

DLQ 管線是一種管線，會接收 Data Prepper 執行個體中所定義其他管線的失敗事件。由於 DLQ 管線是一般管線，您可以使用處理器轉換失敗事件、使用[條件式路由]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/pipelines/#conditional-routing)將它們傳送至不同的接收器，並使用任何接收器來儲存它們。您只需定義一次 DLQ 管線，所有支援它的外掛程式都會使用它。

Data Prepper 2.13 及更新版本提供 DLQ 管線。

### 定義 DLQ 管線

若要定義 DLQ 管線，請在管線組態檔案中新增名為 `dlq_pipeline` 的管線。此名稱是固定的，無法變更。DLQ 管線有下列需求：

- DLQ 管線不得包含 `source`。Data Prepper 會將失敗事件直接傳送至該管線的緩衝區。如果您在名為 `dlq_pipeline` 的管線中定義來源，Data Prepper 會啟動該管線，但不會將失敗事件傳送給它。
- DLQ 管線必須至少包含一個接收器。它也可以包含處理器、路由和緩衝區。

Data Prepper 會將所有其他管線的失敗事件傳送至 DLQ 管線。在 DLQ 管線本身中失敗的事件不會再傳回該管線。

以下範例會將來自 `http` 來源的事件傳送至名為 `orders` 的 OpenSearch 索引。`opensearch` 接收器無法編製索引的事件會傳送至 DLQ 管線，該管線會將它們寫入名為 `failed-events` 的索引：

```yaml
orders-pipeline:
  source:
    http:
      path: "/orders"
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        username: admin
        password: "<custom-admin-password>"
        insecure: true
        index: orders

dlq_pipeline:
  sink:
    - opensearch:
        hosts: ["https://opensearch:9200"]
        username: admin
        password: "<custom-admin-password>"
        insecure: true
        index: failed-events
```
{% include copy.html %}

如果 `orders` 索引將 `quantity` 欄位對應為 `integer`，則下列文件會編製索引失敗並傳送至 DLQ 管線：

```bash
curl -X POST "http://localhost:2021/orders" \
  -H "Content-Type: application/json" \
  -d '[{"order_id": "1002", "quantity": "three"}]'
```
{% include copy.html %}

接著，`failed-events` 索引會包含下列文件：

```json
{
  "order_id": "1002",
  "quantity": "three",
  "_failure_metadata": {
    "pluginId": "opensearch",
    "pluginName": "opensearch",
    "pipelineName": "orders-pipeline",
    "errorMessage": "failed to parse field [quantity] of type [integer] in document with id 'R3lw0qEBhbLHJMWz3ZGw'. Preview of field's value: 'three' caused by For input string: \"three\"",
    "status": 400,
    "index": "orders",
    "indexId": null
  }
}
```

如果 DLQ 管線寫入的 OpenSearch 叢集與失敗的接收器相同，則叢集中斷會使接收器和 DLQ 管線都無法寫入事件。若要在叢集無法使用時儲存失敗事件，請將它們寫入不同的目的地，例如 S3 儲存貯體。
{: .tip}

### 失敗事件格式

DLQ 管線接收的是原始事件，而不是失敗請求的副本。在傳送事件之前，外掛程式會在事件資料中新增 `_failure_metadata` 物件。由於 `_failure_metadata` 是事件資料的一部分，您可以在處理器和路由條件中存取它，例如 `/_failure_metadata/pluginName == "opensearch"`。

下表列出 `_failure_metadata` 物件中的欄位。每個外掛程式只會新增其中部分欄位。

欄位 | 資料類型 | 說明 | 新增者
:--- | :--- | :--- | :---
`pluginId` | 字串 | 無法處理該事件的外掛程式 ID。 | `opensearch` 接收器、`sqs` 接收器、`rds` 來源
`pluginName` | 字串 | 無法處理該事件的外掛程式名稱。 | 所有支援的外掛程式
`pipelineName` | 字串 | 事件失敗所在的管線名稱。 | 所有支援的外掛程式
`errorMessage` | 字串 | 描述失敗原因的錯誤訊息。 | 所有支援的外掛程式
`status` | 整數 | OpenSearch 針對失敗文件傳回的 HTTP 狀態碼。 | `opensearch` 接收器
`index` | 字串 | 接收器嘗試寫入文件的目標索引名稱。 | `opensearch` 接收器
`indexId` | 字串 | 失敗的大量操作中使用的文件 ID；如果文件 ID 由 OpenSearch 產生，則為 `null`。 | `opensearch` 接收器
`statusCode` | 整數 | 目的地端點傳回的 HTTP 狀態碼。 | `http` 接收器、`prometheus` 接收器
`sqsSinkQueueUrl` | 字串 | 接收器嘗試傳送事件的目標 Amazon Simple Queue Service (Amazon SQS) 佇列 URL。 | `sqs` 接收器

### 支援的外掛程式

下表列出會將失敗事件傳送至 DLQ 管線的外掛程式。

外掛程式 | 傳送至 DLQ 管線的事件 | Data Prepper 版本
:--- | :--- | :---
處理器 | 當任何處理器擲回例外狀況時，該處理器正在處理的事件批次。這些事件不包含 `_failure_metadata`。 | 2.13 及更新版本
[`opensearch` 接收器]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/configuration/sinks/opensearch/) | OpenSearch 拒絕的文件，或接收器在達到 [`max_retries`]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/configuration/sinks/opensearch/#configure-max_retries) 後仍無法寫入的文件。 | 2.13 及更新版本
[`prometheus` 接收器]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/configuration/sinks/prometheus/) | 接收器無法傳送至 Prometheus 端點的事件，以及非指標的事件。 | 2.14 及更新版本
`sqs` 接收器 | 接收器無法傳送至 Amazon SQS 佇列的事件。 | 2.15 及更新版本
`http` 接收器 | 接收器無法傳送至 HTTP 端點的事件。 | 2.16 及更新版本
[`rds` 來源]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/configuration/sources/rds/) | 在匯出期間或串流變更時處理失敗的記錄，例如因資料類型轉換錯誤而失敗的記錄。來源無法寫入緩衝區的串流變更事件。 | 2.16 及更新版本

### 確認與斷路器

如果任何管線使用[端對端確認]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/pipelines/#end-to-end-acknowledgments)，Data Prepper 會為 DLQ 管線啟用確認。當 DLQ 管線中的接收器寫入失敗事件時，該事件即獲得確認。如果 Data Prepper 無法將失敗事件寫入 DLQ 管線緩衝區，則會每秒重試一次，直到寫入成功為止。停用確認時，Data Prepper 會在第一次寫入失敗後捨棄該事件，並遞增 `numberOfEventsFailed` 指標。

從 Data Prepper 2.17 開始，[斷路器]({{site.url}}{{site.baseurl}}/data-prepper/managing-data-prepper/configuring-data-prepper/#circuit-breakers)不適用於 DLQ 管線緩衝區，因此當斷路器開啟時，DLQ 管線仍會繼續接受失敗事件。

### DLQ 管線指標

除了其緩衝區、處理器與接收器的標準指標之外，DLQ 管線還提供下列計數器：

- `numberOfEventsSuccessful`：寫入 DLQ 管線緩衝區的失敗事件數量。
- `numberOfEventsFailed`：Data Prepper 無法寫入 DLQ 管線緩衝區而捨棄的失敗事件數量。

在 Prometheus 指標端點中，這些計數器分別命名為 `m__dlq_pipeline_numberOfEventsSuccessful_total` 和 `m__dlq_pipeline_numberOfEventsFailed_total`。

## 接收器層級的 S3 DLQ

接收器 (sink) 層級的 S3 DLQ 會將單一外掛程式的失敗事件寫入 S3 儲存貯體。若要使用接收器層級的 S3 DLQ，請設定支援此功能之外掛程式的 `dlq` 設定，例如 `opensearch` 接收器。

### 設定接收器層級的 S3 DLQ

若要為 `opensearch` 接收器設定 S3 DLQ，請將下列內容新增至您的 `pipelines.yaml` 檔案：

```yaml
sink:
  - opensearch:
      hosts: ["https://opensearch:9200"]
      index: my-index
      username: admin
      password: "<custom-admin-password>"
      insecure: true

      dlq:
        s3:
          bucket: my-dlq-bucket
          key_path_prefix: dlq-files/
          region: us-west-2
          sts_role_arn: arn:aws:iam::123456789012:role/dlq-role
          bucket_owner: 123456789012
```
{% include copy.html %}

根據預設，每個 DLQ 檔案都包含一個 JSON 物件，其中的 `dlqObjects` 陣列包含 DLQ 物件。當 `codec` 為 `ndjson` 時，每個 DLQ 檔案每行包含一個 DLQ 物件。寫入 `s3` DLQ 的任何檔案都具有下列名稱模式：

```
dlq-v${version}-${pipelineName}-${pluginId}-${timestampIso8601}-${uniqueId}.${extension}
```

名稱模式中的下列資訊會被替換：

- `version`：Data Prepper 版本。
- `pipelineName`：`pipelines.yaml` 中指定的管線名稱。
- `pluginId`：與 DLQ 事件關聯的外掛程式 ID。
- `extension`：`codec` 選項的值，為 `json` 或 `ndjson`。

### 搭配 DLQ 管線使用接收器層級的 S3 DLQ

當您同時設定接收器層級的 S3 DLQ 與 DLQ 管線時，由外掛程式決定哪個 DLQ 接收失敗事件：

- `opensearch` 接收器：從 Data Prepper 2.17 開始，此接收器會將失敗的文件寫入接收器層級的 S3 DLQ。若寫入 S3 失敗，此接收器會將這些文件傳送至 DLQ 管線。在 Data Prepper 2.13--2.16 中，此接收器會將失敗的文件傳送至 DLQ 管線，而不使用接收器層級的 S3 DLQ。
- `sqs` 接收器：此接收器會將失敗事件傳送至 DLQ 管線，而不使用接收器層級的 S3 DLQ。

### S3 DLQ 組態

`s3` DLQ 支援下列組態選項。

選項 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`bucket` | 是 | 字串 | DLQ 輸出失敗記錄的目標儲存貯體名稱。
`key_path_prefix` | 否 | 字串 | Amazon S3 儲存貯體中使用的 `key_prefix`。預設為 `""`。支援時間值模式變數，例如 `/%{yyyy}/%{MM}/%{dd}`，包括 [Java DateTimeFormatter](https://docs.oracle.com/javase/8/docs/api/java/time/format/DateTimeFormatter.html) 中列出的任何變數。例如，使用 `/%{yyyy}/%{MM}/%{dd}` 模式時，您可以將 `key_prefix` 設定為 `/2023/01/24`。
`region` | 否 | 字串 | S3 儲存貯體所在的 AWS 區域。預設為 `us-east-1`。
`sts_role_arn` | 否 | 字串 | DLQ 為寫入 AWS S3 儲存貯體而擔任的 STS 角色。預設為 `null`，即採用 SDK 處理認證資訊的標準行為。若要使用此選項，S3 儲存貯體必須已設定 `s3:PutObject` 權限。
`sts_external_id` | 否 | 字串 | 擔任 STS 角色時使用的外部 ID。長度必須介於 2 到 1,224 個字元之間。
`sts_header_overrides` | 否 | Map | 包含要新增至 AWS STS `AssumeRole` 請求之標頭的 Map。
`force_path_style` | 否 | 布林值 | 若為 `true`，DLQ 會使用路徑樣式 URL（`https://s3.<region>.amazonaws.com/<bucket>/<key>`）而非虛擬主機樣式 URL 來存取 S3 儲存貯體。預設為 `false`。
`legacy_md5_checksum` | 否 | 布林值 | 若為 `true`，DLQ 會在每個請求中傳送 `Content-MD5` 標頭，且僅在 S3 操作需要時才計算總和檢查碼。對於不支援較新 AWS SDK 總和檢查碼演算法的 S3 相容儲存空間，請使用此設定。預設為 `false`。
`bucket_owner` | 否 | 字串 | S3 儲存貯體擁有者的 AWS 帳戶 ID。設定後，Data Prepper 會將此值以 `expectedBucketOwner` 傳遞給 S3；若此值與實際的儲存貯體擁有者不符，S3 會拒絕寫入。預設為 `null`，即不執行明確的儲存貯體擁有者檢查。
`codec` | 否 | 字串 | DLQ 檔案的格式。有效值為 `json` 和 `ndjson`。若為 `json`，每個檔案包含一個 JSON 物件，其中的 `dlqObjects` 陣列包含該批次中的所有 DLQ 物件。若為 `ndjson`，每個檔案每行包含一個 DLQ 物件，並使用 `.ndjson` 副檔名。預設為 `json`。

搭配 OpenSearch 接收器使用 DLQ 時，您可以設定 [`max_retries`]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/configuration/sinks/opensearch/#configure-max_retries) 選項，在接收器達到重試次數上限後，將失敗記錄傳送至 DLQ。

### S3 DLQ 指標

`s3` DLQ 支援下列指標。

#### 計數器

- `dlqS3RecordsSuccess`：測量成功傳送至 S3 的記錄數量。
- `dlqS3RecordsFailed`：測量無法傳送至 S3 的記錄數量。
- `dlqS3RequestSuccess`：測量成功的 S3 請求數量。
- `dlqS3RequestFailed`：測量失敗的 S3 請求數量。

#### 分布摘要

- `dlqS3RequestSizeBytes`：測量 S3 請求酬載大小（以位元組為單位）的分布。

#### 計時器

- `dlqS3RequestLatency`：測量傳送每個 S3 請求時的延遲，包括重試。

### DLQ 物件

寫入 `s3` DLQ 的每個物件都包含下列欄位：

- `pluginId`：產生該傳送至 DLQ 之事件的外掛程式 ID。
- `pluginName`：外掛程式的名稱。
- `failedData`：包含失敗物件及其選項的物件。此物件因外掛程式而異。
- `pipelineName`：事件失敗時所在的 Data Prepper 管線名稱。
- `timestamp`：失敗的時間戳記，格式為 `ISO8601`。
