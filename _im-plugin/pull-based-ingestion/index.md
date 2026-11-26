---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "拉取式匯入"
nav_order: 33
has_children: true
has_toc: false
redirect_from:
  - /im-plugin/pull-based-ingestion/
  - /api-reference/document-apis/pull-based-ingestion/
---

# 拉取式匯入
**3.0 版推出**
{: .label .label-purple }

拉取式匯入（pull-based ingestion）可讓 OpenSearch 從 Apache Kafka 或 Amazon Kinesis 等串流來源匯入資料，或從物件儲存空間中的檔案匯入資料。在傳統匯入方法中，用戶端會透過 REST API 主動將資料推送至 OpenSearch。拉取式匯入則不同，它讓 OpenSearch 直接從來源擷取資料，藉此控制資料流。此方法提供原生的背壓（backpressure）處理，有助於在流量尖峰期間防止伺服器過載。拉取式匯入保證至少一次（at-least-once）的匯入語意，並使用外部版本控制來確保資料一致性。

## 支援的來源

OpenSearch 支援下列拉取式匯入來源。每個來源都需要各自的外掛程式。

| 來源 | 外掛程式 | `type` 值 |
| :--- | :--- | :--- |
| [Apache Kafka]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/kafka/) | `ingestion-kafka` | `kafka` |
| [Amazon Kinesis]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/kinesis/) | `ingestion-kinesis` | `kinesis` |
| [物件儲存區]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/object-store/) | `ingestion-object-store` | `object_store` |

若要暫停匯入、繼續匯入或檢查匯入狀態，請使用[拉取式匯入管理 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pull-based-ingestion-management/)。

## 先決條件

使用拉取式匯入之前，請確認符合下列先決條件：

* 使用命令 `bin/opensearch-plugin install <plugin-name>` 安裝適用於您來源的匯入外掛程式。如需詳細資訊，請參閱[其他外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/index/)。
* 在[建立索引](#creating-an-index-for-pull-based-ingestion)時設定拉取式匯入。您無法將現有的推送式索引轉換為拉取式索引。

## 建立拉取式匯入的索引

若要從來源匯入資料，請先建立索引，並在 `ingestion_source` 中包含拉取式匯入設定。如需各來源的請求範例，請參閱[支援的來源](#supported-sources)。

### 匯入來源設定

`ingestion_source` 設定控制 OpenSearch 從來源拉取資料的方式。_輪詢_（poll）是指 OpenSearch 主動向來源請求一批資料的操作。下表列出 `ingestion_source` 支援的所有設定。

您可以使用 [Update Settings API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/update-settings/) 更新動態設定，無需重新啟動匯入程序。靜態設定在建立索引後即無法變更。如需靜態與動態設定的詳細資訊，請參閱[設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/)。
{: .note}

| 設定 | 動態 | 說明 |
| :--- | :--- | :--- |
| `type` | 否 | 來源類型。必要。有效值為 `kafka`、`kinesis` 或 `object_store`。 |
| `pointer.init.reset` | 否 | 決定從串流的哪個位置開始讀取。選用。有效值為 `earliest`、`latest`、`reset_by_offset`、`reset_by_timestamp` 或 `none`。請參閱[串流位置](#stream-position)。 |
| `pointer.init.reset.value` | 否 | 僅在使用 `reset_by_offset` 或 `reset_by_timestamp` 時為必要。指定偏移值或以毫秒為單位的時間戳記。請參閱[串流位置](#stream-position)。 |
| `error_strategy` | 是 | 處理失敗訊息的方式。選用。有效值為 `DROP`（略過失敗的訊息並繼續匯入）及 `BLOCK`（訊息失敗時停止匯入）。預設為 `DROP`。 |
| `poll.max_batch_size` | 是 | 每次輪詢操作要擷取的記錄數上限。選用。 |
| `poll.timeout` | 是 | 每次輪詢操作等待資料的最長時間。選用。 |
| `num_processor_threads` | 否 | 處理已匯入資料的執行緒數。選用。預設為 1。 |
| `internal_queue_size` | 否 | 內部封鎖佇列的大小，用於進階調校。有效值為 1 到 100,000（含）。選用。預設為 100。 |
| `all_active` | 否 | 是否啟用全主動（all-active）匯入模式。使用分段複寫模式的索引無法啟用此模式。預設為 `false`。請參閱[匯入模式](#ingestion-modes)。 |
| `pointer_based_lag_update_interval` | 否 | 計算指位器式延遲（pointer-based lag）的間隔。接受時間單位。預設為 `10s`。將此值設為 `0` 會停用指位器式延遲計算。 |
| `warmup.timeout` | 是 | 在節點重新啟動或分片重新配置後的暖機階段，等待分片追上來源進度的最長時間。在暖機完成或逾時之前，分片不會處理查詢。接受時間單位。選用。預設為 `-1`（停用）。 |
| `warmup.lag_threshold` | 是 | 判定暖機完成的可接受指位器式延遲閾值。當延遲小於或等於此值時，暖機即完成。值為 `0` 表示分片已與來源同步。選用。預設為 `100`。 |
| `mapper_type` | 否 | 定義輸入訊息格式的對應器（mapper）。有效值為 `default` 及 `raw_payload`。請參閱[訊息格式](#message-format)。 |
| `param` | 是 | 來源專屬的組態參數。必要。如需各來源的參數，請參閱 [Kafka 來源參數]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/kafka/#source-parameters)、[Kinesis 來源參數]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/kinesis/#source-parameters)或[物件儲存區來源參數]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/object-store/#source-parameters)。 |


### 其他設定

拉取式匯入支援下列 OpenSearch 設定。

| 設定 | 動態 | 說明 |
| :--- | :--- | :--- |
| `index.periodic_flush_interval` | 是 | OpenSearch 觸發排清操作的間隔。拉取式匯入索引的預設值為 `10m`。請參閱[索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/#periodic-flush-interval)。 |

### 匯入模式

拉取式匯入支援下列模式。

#### 分段複寫模式

在分段複寫模式中，主要分片會從來源匯入事件，並將文件編製索引。拉取式索引會設定為使用[分段複寫]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/segment-replication/index/)，將分段檔案從主要分片複製到副本分片，如下圖所示。

![拉取式匯入分段複寫模式]({{site.url}}{{site.baseurl}}/images/pull-based-ingestion/pull-based-segrep-mode.png){: width="50%" }

建議您搭配[遠端後端儲存空間]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/remote-store/index/)使用此模式。
{: .tip}

#### 全主動模式

啟用全主動模式後，主要分片與副本分片都能各自獨立從來源匯入事件並編製索引，如下圖所示。

![拉取式匯入全主動模式]({{site.url}}{{site.baseurl}}/images/pull-based-ingestion/pull-based-all-active-mode.png){: width="50%" }

分片之間不會進行複寫或協調。不過，如果本機沒有可用的複本，副本分片可能會在啟動（bootstrapping）期間從主要分片擷取分段檔案。此模式不支援搭配分段複寫使用。

### 串流位置

建立索引時，您可以在 `ingestion_source` 參數中設定 `pointer.init.reset` 和 `pointer.init.reset.value` 設定，指定 OpenSearch 應從串流的哪個位置開始讀取。對於現有索引，OpenSearch 會從上次提交的位置繼續讀取。

下表列出有效的 `pointer.init.reset` 值及其對應的 `pointer.init.reset.value` 值。

| `pointer.init.reset` | 開始匯入的位置 | `pointer.init.reset.value` | 
| :--- | :--- | :--- | 
| `earliest`           | 串流的開頭 | 無 | 
| `latest`             | 串流目前的結尾 | 無 | 
| `reset_by_offset`    | 串流中的特定位移 | 正整數位移。必要。 | 
| `reset_by_timestamp` | 特定時間戳記 | 以毫秒為單位的 Unix 時間戳記。必要。<br> 對於 Kafka 串流，若找不到指定時間戳記的訊息，則預設採用 Kafka 的 `auto.offset.reset` 原則。 |
| `none`               | 現有索引上次提交的位置 | 無 | 

物件存放區來源僅支援其中部分值。如需詳細資訊，請參閱[建立索引]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/object-store/#creating-an-index)。

### 串流分割區

使用分割的串流（例如 Kafka 主題或 Kinesis 分片）時，請注意串流分割區與 OpenSearch 分片之間的下列關係：

- OpenSearch 分片與串流分割區一對一對應。
- 索引分片數必須大於或等於串流分割區數。
- 超出分割區數的額外分片會保持空白。
- 文件必須傳送至同一個分割區，才能成功更新。

物件存放區來源以不同的方式在分片之間分配物件。如需詳細資訊，請參閱[在分片之間分配物件]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/object-store/#dividing-objects-among-shards)。

使用拉取式匯入 (pull-based ingestion) 時，該索引會停用傳統以 REST API 為基礎的匯入。
{: .note}

### 更新錯誤原則

您可以使用 [Update Settings API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/update-settings/)，將 `index.ingestion_source.error_strategy` 設定為 `DROP` 或 `BLOCK`，以動態更新錯誤原則。 

下列範例示範如何更新錯誤原則：

<!-- spec_insert_start
component: example_code
rest: PUT /my-index/_settings
body: |
{
  "index.ingestion_source.error_strategy": "DROP"
}
-->
{% capture step1_rest %}
PUT /my-index/_settings
{
  "index.ingestion_source.error_strategy": "DROP"
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_settings(
  index = "my-index",
  body =   {
    "index.ingestion_source.error_strategy": "DROP"
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 訊息格式

為了讓 OpenSearch 正確處理，串流來源中的訊息必須採用下列格式：

```json
{"_id":"1", "_version":"1", "_source":{"name": "alice", "age": 30}, "_op_type": "index"}
{"_id":"2", "_version":"2", "_source":{"name": "alice", "age": 30}, "_op_type": "delete"}
```

串流來源中的每個資料單位（Kafka 訊息或 Kinesis 記錄）都必須包含下列欄位，用以指定如何建立或修改 OpenSearch 文件。這是拉取式匯入支援的預設格式。

| 欄位 | 資料類型 | 必要 | 說明 |
| :--- | :--- | :--- | :--- |
| `_id` | 字串 | 否 | 文件的唯一識別碼。若未提供，OpenSearch 會自動產生 ID。更新或刪除文件時為必要。 |
| `_version` | 長整數 | 否 | 文件版本號碼，必須由外部維護。若有提供，OpenSearch 會捨棄版本早於目前文件版本的訊息。若未提供，則不會進行版本檢查。 |
| `_op_type` | 字串 | 否 | 要執行的操作。有效值為：<br>- `index`：建立新文件或更新現有文件。<br>- `create`：以附加模式建立新文件。請注意，這不會更新現有文件。<br>- `delete`：軟刪除文件。 |
| `_source` | 物件 | 是 | 包含文件資料的訊息酬載。 |

由於拉取式匯入提供至少一次（at-least-once）的匯入語意，建議您使用文件的 `_id` 欄位來防止重複。若您的生產者無法保證事件順序，也請設定 `_version` 欄位以確保資料一致性。
{: .tip}

此外，拉取式匯入也支援在僅附加模式下，不經轉換即對原始酬載編製索引。若要啟用此行為，請將 `index.ingestion_source.mapper_type` 設定為 `raw_payload`。請注意，在此模式下，由於不支援動態對應，索引對應必須符合訊息結構。使用 `raw_payload` 時，您必須提供與傳入資料串流中完全相同的原始 JSON 物件，如下列範例所示：

```json
{"name": "alice", "age": 30}
{"name": "bob", "age": 30}
```

## 拉取式匯入指標

拉取式匯入提供可用於監控匯入程序的指標。`polling_ingest_stats` 指標可在分片層級取得。

下表列出可用的 `polling_ingest_stats` 指標。

| 指標 | 說明 |
| :--- | :--- |
| `message_processor_stats.total_processed_count` | 訊息處理器處理的訊息總數。 |
| `message_processor_stats.total_invalid_message_count` | 遇到的無效訊息數。 |
| `message_processor_stats.total_version_conflicts_count` | 版本衝突的次數，舊版本訊息會因這些衝突而遭捨棄。 |
| `message_processor_stats.total_failed_count` | 在處理期間發生錯誤的失敗訊息總數。 |
| `message_processor_stats.total_failures_dropped_count` | 在重試次數用盡後遭捨棄的失敗訊息總數。請注意，只有在使用 DROP 錯誤原則時才會捨棄訊息。 |
| `message_processor_stats.total_processor_thread_interrupt_count` | 表示處理器執行緒上發生執行緒中斷的次數。 |
| `consumer_stats.total_polled_count` | 從串流取用者輪詢的訊息總數。 |
| `consumer_stats.total_consumer_error_count` | 取用者讀取時發生嚴重錯誤的總次數。 |
| `consumer_stats.total_poller_message_failure_count` | 輪詢器上的失敗訊息總數。 |
| `consumer_stats.total_poller_message_dropped_count` | 輪詢器上遭捨棄的失敗訊息總數。 |
| `consumer_stats.lag_in_millis` | 以毫秒為單位的延遲，計算方式為自上次處理之訊息時間戳記以來經過的時間。 |
| `consumer_stats.pointer_based_lag` | 以 Apache Kafka 位移為基礎的延遲，計算方式為最新可用位移與目前訊息位移之間的差值。此指標僅適用於使用 Apache Kafka 作為串流來源的情況。對於[物件存放區來源]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/object-store/)，此值為分片尚待讀取的位元組數。 |

若要擷取分片層級的拉取式匯入指標，請使用 [Nodes Stats API]({{site.url}}{{site.baseurl}}/api-reference/nodes-apis/nodes-stats/)：

<!-- spec_insert_start
component: example_code
rest: GET /_nodes/stats/indices?level=shards&pretty
-->
{% capture step1_rest %}
GET /_nodes/stats/indices?level=shards&pretty
{% endcapture %}

{% capture step1_python %}


response = client.nodes.info(
  metric = "indices",
  node_id = "stats",
  params = { "level": "shards", "pretty": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->


## 限制

使用拉取式匯入時，有下列限制：

* [資料匯入管線]({{site.url}}{{site.baseurl}}/ingest-pipelines/)與拉取式匯入不相容。
* 不支援[動態對應]({{site.url}}{{site.baseurl}}/mappings/)。
* 不支援[索引輪替]({{site.url}}{{site.baseurl}}/api-reference/index-apis/rollover/)。
* 不支援操作監聽器 (operation listener)。
