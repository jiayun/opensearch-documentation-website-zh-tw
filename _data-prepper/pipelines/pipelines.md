---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "管線"
has_children: true
nav_order: 10
redirect_from:
  - /data-prepper/pipelines/
  - /clients/data-prepper/pipelines/
  - /data-prepper/pipelines/configuration/processors/routes/
  - /data-prepper/pipelines/pipelines-configuration-options/
---

# Data Prepper 管線

管線是關鍵元件，可簡化從各種來源取得及轉換資料，並將資料載入集中式資料儲存庫或處理系統的流程。下圖說明 OpenSearch Data Prepper 如何將資料匯入 OpenSearch。

![Data Prepper 管線]({{site.url}}{{site.baseurl}}/images/data-prepper-pipeline.png)

## 設定 Data Prepper 管線

管線定義於組態 YAML 檔案中。從 Data Prepper 2.0 開始，您可以將管線定義在多個 YAML 組態檔案中，每個檔案包含一或多個管線的組態。這讓您能彈性地組織並串連複雜的管線組態。為確保正確載入管線組態，請將 YAML 組態檔案放在應用程式主目錄中的 `pipelines` 資料夾，例如 `/usr/share/data-prepper`。

以下是組態範例：

```yml
simple-sample-pipeline:
  workers: 2 # the number of workers
  delay: 5000 # in milliseconds, how long workers wait between read attempts
  source:
    random:
  buffer:
    bounded_blocking:
      buffer_size: 1024 # max number of records the buffer accepts
      batch_size: 256 # max number of records the buffer drains after each read
  processor:
    - string_converter:
        upper_case: true
  sink:
    - stdout:
```
{% include copy.html %}

### 管線元件

下表說明此管線中使用的元件。

選項 | 必要 | 類型        | 說明
:--- | :--- |:------------| :---
`workers` | 否 | 整數 | 應用程式執行緒的數量。請設為 CPU 核心數。預設為 `1`。 
`delay` | 否 | 整數 | `workers` 在兩次緩衝區讀取嘗試之間等待的毫秒數。預設為 `3000`。
`source` | 是 | 字串清單 | `random` 使用通用唯一識別碼 (UUID) 產生器產生隨機數字。 
`bounded_blocking` | 否 | 字串清單 | Data Prepper 中的預設緩衝區。
`processor` | 否 | 字串清單 | 具有 `upper_case` 處理器的 `string_converter`，可將字串轉換為大寫。
`sink` | 是 | `stdout` 會輸出至標準輸出。 	

## 管線概念

以下是與 Data Prepper 管線相關的基本概念。

### 端對端確認

Data Prepper 透過端對端 (E2E) 確認機制，確保資料從來源可靠且持久地傳遞至接收器 (sink)。E2E 確認流程從來源開始：來源會監控管線中的事件批次，並在事件成功傳遞至接收器後等待正面確認。在具有多個接收器的管線中（包括巢狀 Data Prepper 管線），E2E 確認會在事件抵達管線鏈中的最後一個接收器時送出。反之，若事件因任何原因無法傳遞至接收器，來源會送出負面確認。

若管線元件無法處理並傳送事件，來源就不會收到任何確認。發生失敗時，管線的來源會逾時，讓您能採取必要的動作，例如重新執行管線或記錄失敗情形。

### 條件式路由

管線也支援條件式路由，可根據特定條件將事件路由至不同的接收器。若要新增條件式路由，請使用 `route` 元件指定具名路由清單，並使用 `routes` 屬性將特定路由指派給接收器。任何具有 `routes` 屬性的接收器，只會接受符合至少一個路由條件的事件。

在下列管線中，路由定義於管線層級的 `route` 之下。路由使用 [Data Prepper 運算式](https://github.com/opensearch-project/data-prepper/tree/main/examples)定義條件。其中宣告了兩個具名路由：

- `errors: /level == "ERROR"`

- `slow_requests: /latency_ms != null and /latency_ms >= 1000`

每個 OpenSearch 接收器都可以使用 `routes:` 設定選擇加入一或多個路由。符合路由條件的事件會傳遞至參照該路由的接收器。例如，第一個接收器會接收符合 `errors` 的事件，第二個接收器會接收符合 `slow_requests` 的事件。

根據預設，任何沒有 `routes:` 清單的接收器都會接收所有事件，無論這些事件是否符合其他路由。在下列範例中，第三個接收器沒有 `routes:` 設定，因此會接收所有事件，包括已路由至前兩個接收器的事件：

```yml
routes-demo-pipeline:
  source:
    http:
      path: /logs
      ssl: false

  route:
    - errors: '/level == "ERROR"'
    - slow_requests: '/latency_ms != null and /latency_ms >= 1000' 

  sink:
    # 1) Only events matching the "errors" route
    - opensearch:
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: admin
        password: "<custom-admin-password>"
        index_type: custom
        index: routed-errors-%{yyyy.MM.dd}
        routes: [errors]

    # 2) Only events matching the "slow_requests" route
    - opensearch:
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: admin
        password: "<custom-admin-password>"
        index_type: custom
        index: routed-slow-%{yyyy.MM.dd}
        routes: [slow_requests]

    # 3) All events
    - opensearch:
        hosts: ["https://opensearch:9200"]
        insecure: true
        username: admin
        password: "<custom-admin-password>"
        index_type: custom
        index: routed-other-%{yyyy.MM.dd}
```
{% include copy.html %}

您可以使用下列命令測試此管線：

```bash
curl -sS -X POST "http://localhost:2021/logs" \
  -H "Content-Type: application/json" \
  -d '[
    {"level":"ERROR","message":"DB connection failed","latency_ms":120},
    {"level":"INFO","message":"GET /api/items","latency_ms":1500},
    {"level":"INFO","message":"health check ok","latency_ms":42}
  ]'
```
{% include copy.html %}

文件會儲存在對應的索引中：

```
health status index                        uuid                   pri rep docs.count docs.deleted store.size pri.store.size
...
green open   routed-other-2025.10.14      IBZTXO3ySBGky0tIHRaRmg   1   1          3            0      5.4kb          5.4kb
green open   routed-slow-2025.10.14       J-hzZ9m8RkWvpMKC_oQLVQ   1   1          1            0        5kb            5kb
green open   routed-errors-2025.10.14     v3r7JzPfQVOS8dWOBF1o2w   1   1          1            0        5kb            5kb
...
```

### DLQ 管線

死信佇列 (DLQ) 管線是專用管線，用來接收處理器及受支援的外掛程式（例如 `opensearch` 接收器）無法處理或傳遞的事件。您可以使用保留名稱 `dlq_pipeline` 定義此管線，且設定時不得包含來源。

此管線必須包含至少一個接收器，用來將失敗的事件傳送至目的地。與其他管線一樣，DLQ 管線可以使用處理器、路由及多個接收器，將不同事件導向不同目的地。如需詳細資訊，請參閱 [DLQ 管線]({{site.url}}{{site.baseurl}}/data-prepper/pipelines/dlq/#dlq-pipeline)。


## 後續步驟

- 如需組態範例，請參閱[常見使用案例]({{site.url}}{{site.baseurl}}/data-prepper/common-use-cases/common-use-cases/)。
