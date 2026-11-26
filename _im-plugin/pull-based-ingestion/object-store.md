---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "物件儲存區來源"
parent: Pull-based ingestion
has_children: false
nav_order: 30
redirect_from:
  - /api-reference/document-apis/pull-based-ingestion-object-store/
---

# 拉取式匯入（pull-based ingestion）的物件儲存區來源
**於 3.10 版推出**
{: .label .label-purple }

這是實驗性功能，不建議在生產環境中使用。如需此功能進度的最新消息，或想提供意見回饋，請加入 [OpenSearch 論壇](https://forum.opensearch.org/)上的討論。
{: .warning}

`object_store` 來源可讓索引直接從 Amazon Simple Storage Service（Amazon S3）、Google Cloud Storage、Azure Blob Storage 或共用檔案系統等物件儲存空間，拉取以換行分隔的 JSON（NDJSON）檔案。每個分片會讀取屬於自己的那部分檔案，因此進行一次性載入時，您不需要另外的串流系統或載入工具。

此來源會透過已註冊的[快照儲存庫]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/)讀取物件，因此儲存貯體、端點與認證資訊都儲存在儲存庫組態中，絕不會出現在索引設定中。

## 先決條件

在建立使用物件儲存區來源的索引之前，請確認已符合下列先決條件：

* 使用 `bin/opensearch-plugin install ingestion-object-store` 在每個節點上安裝 `ingestion-object-store` 外掛程式。
* 註冊類型為 `s3`、`gcs`、`azure` 或 `fs` 的儲存庫，並將 `readonly` 設為 `true`。此來源會拒絕非唯讀的儲存庫，因此無法修改或刪除您儲存空間中的物件。
* 請在建立索引之前，先將檔案放入儲存庫。匯入期間檔案不得變更。

下列請求會註冊唯讀的 S3 儲存庫：

```json
PUT /_snapshot/ingest-repo
{
  "type": "s3",
  "settings": {
    "bucket": "my-bucket",
    "base_path": "exports",
    "readonly": true
  }
}
```
{% include copy-curl.html %}

## 建立索引

下列請求會建立一個讀取五個 NDJSON 檔案的索引，並將每個檔案指派給三個分片中的其中一個：

```json
PUT /events
{
  "settings": {
    "index.number_of_shards": 3,
    "index.number_of_replicas": 0,
    "index.replication.type": "SEGMENT",
    "index.ingestion_source.type": "object_store",
    "index.ingestion_source.pointer.init.reset": "earliest",
    "index.ingestion_source.mapper_type": "raw_payload",
    "index.ingestion_source.param.repository": "ingest-repo",
    "index.ingestion_source.param.shard_split": "whole_files",
    "index.ingestion_source.param.source_prefix": "events/part-",
    "index.ingestion_source.param.manifest": "[{\"key\":\"events/part-0001.ndjson\",\"size\":76},{\"key\":\"events/part-0002.ndjson\",\"size\":50},{\"key\":\"events/part-0003.ndjson\",\"size\":52},{\"key\":\"events/part-0004.ndjson\",\"size\":26},{\"key\":\"events/part-0005.ndjson\",\"size\":50}]"
  },
  "mappings": {
    "properties": {
      "name": { "type": "keyword" },
      "age": { "type": "integer" }
    }
  }
}
```
{% include copy-curl.html %}

物件儲存區來源要求下列 `ingestion_source` 設定必須使用非預設值：

* `pointer.init.reset` 設定必須為 `earliest` 或 `none`。預設值 `latest` 會從資料末端開始讀取，因此此來源會拒絕該值。此來源也會拒絕 `reset_by_timestamp`，且僅在單一分片索引中接受 `reset_by_offset`。如需詳細資訊，請參閱[串流位置]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#stream-position)。
* `mapper_type` 設定必須為 `raw_payload`。檔案的每一行都會編製索引為一份文件，並以該行作為文件本文。如需詳細資訊，請參閱[訊息格式]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#message-format)。

## 來源參數

下表列出來源參數。請以 `index.ingestion_source.param.<name>` 的形式指定每個參數。

| 參數 | 必要 | 預設 | 說明 |
| :--- | :--- | :--- | :--- |
| `repository` | 是 | | 已註冊之唯讀 `s3`、`gcs`、`azure` 或 `fs` 儲存庫的名稱。若儲存庫尚未註冊，分片會每 10 秒重試一次，因此您可以在建立索引後再註冊儲存庫。 |
| `source_url` | 視情況 | | 單一物件的鍵，相對於儲存庫基礎路徑。`source_url` 或 `source_prefix` 必須擇一提供。當 `shard_split` 為 `equal_bytes` 時為必要。 |
| `source_prefix` | 視情況 | | 要讀取之物件的鍵前置詞，相對於儲存庫基礎路徑。`source_url` 或 `source_prefix` 必須擇一提供。當 `shard_split` 為 `whole_files` 或 `shard_prefixes` 時為必要。 |
| `shard_split` | 是 | | 在分片之間分配物件的方法。有效值為 `whole_files`、`shard_prefixes` 和 `equal_bytes`。如需詳細資訊，請參閱[在分片之間分配物件](#dividing-objects-among-shards)。 |
| `discovery` | 否 | `manifest` | 分片用來尋找物件的方法。有效值為 `manifest` 和 `list`。如需詳細資訊，請參閱[尋找物件](#finding-objects)。 |
| `manifest` | 視情況 | | 物件清單及其確切大小（以位元組為單位），以字串中的 JSON 陣列提供：`[{"key":"<key>","size":<size>}, ...]`。當 `discovery` 為 `manifest` 時為必要。大小上限為 1 MB。 |
| `format` | 否 | `ndjson` | 檔案格式。僅支援 `ndjson`。 |
| `max_record_bytes` | 否 | `10485760`（10 MB） | 記錄大小上限，以位元組為單位。超過此大小的行會使分片暫停。 |
| `max_objects` | 否 | `1000000` | 資訊清單可列出或分片可探索的物件數量上限。 |
| `max_list_requests` | 否 | 無限制 | 分片可傳送至物件儲存區的列出請求數量上限。 |
| `max_get_requests` | 否 | 無限制 | 分片可傳送至物件儲存區的讀取請求數量上限。 |
| `max_bytes` | 否 | 無限制 | 分片可從物件儲存區讀取的位元組數上限。 |

所有鍵都相對於儲存庫基礎路徑。鍵不得以 `/` 開頭；不得包含 `//`、`*` 或 `?`；也不得包含 `.` 或 `..` 路徑區段。

物件儲存空間供應商可能會依請求次數及傳輸的位元組數計費。若 `max_list_requests`、`max_get_requests` 或 `max_bytes` 未設上限，OpenSearch 會記錄警告。限制以每個分片為單位計算，並會在分片重新啟動或重新配置時重設。
{: .note}

## 尋找物件

`discovery` 參數決定每個分片如何尋找要讀取的物件。它支援 `manifest` 和 `list` 方法。

### 資訊清單（manifest）

當 `discovery` 為 `manifest`（預設值）時，您需在 `manifest` 參數中列出每個物件及其確切大小。每個分片都會讀取相同的清單，因此此來源不會向物件儲存區傳送任何列出請求。每個鍵都必須以 `source_prefix` 值開頭。由於資訊清單儲存在叢集狀態中，因此大小限制為 1 MB。若物件集較大，請使用 `list` 方法。

在索引建立後才新增至物件儲存區的物件不會被讀取。若物件在完整讀取前遭到移除、截斷或擴大，分片會暫停。

### 列出（list）

當 `discovery` 為 `list` 時，每個分片會在啟動時列出其專屬資料夾中的物件。此方法需要將 `shard_split` 設為 `shard_prefixes`，並省略 `manifest` 參數。分片 `N` 會讀取 `<source_prefix>/N/` 中的物件。例如，若 `source_prefix` 為 `listed/` 且索引有兩個分片，分片 0 會讀取 `listed/0/`，分片 1 會讀取 `listed/1/`。列出範圍包含最多 64 層深的巢狀資料夾。

分片每次啟動時都會列出其資料夾，包括重新啟動、重新配置或設定更新之後。請在建立索引之前將所有物件放入資料夾，並且在匯入期間不要變更這些物件。若物件在兩次列出之間有所變更，分片會依下列方式處理：

* 在前一次列出後新增的物件，只有在其名稱排序位於分片正在讀取的物件之後時，才會被讀取。
* 已移除的未讀取物件會被略過。
* 大小變更的物件會讀取至其新大小為止。
* 若分片正在讀取的物件已被移除，且資料夾中仍有其他物件，分片會暫停。
* 若資料夾中已無任何物件，分片不會讀取任何內容，並回報延遲為 `0`。

不在任何分片資料夾中的物件不會被讀取。

## 在分片之間分配物件

每個分片會根據相同的設定決定自己負責的物件部分，因此每筆記錄都恰好由一個分片讀取。`shard_split` 參數支援下列值：

* `whole_files`：每個物件會根據其鍵的雜湊值指派給一個分片。此方法會平衡每個分片的物件數量，但不考慮物件大小。
* `shard_prefixes`：`<source_prefix>/N/` 中的物件會指派給分片 `N`。
* `equal_bytes`：`source_url` 中指定的單一物件會被分割成每個分片各一個位元組範圍。每個範圍邊界都會向前移至下一行的開頭，因此不會有記錄被拆分到不同分片。資訊清單必須僅包含這一個物件，且其大小必須大於 0。

## 恰好一次（exactly-once）匯入

每個文件 ID 由分片編號、物件鍵，以及記錄起始處的位元組位移所組成。若記錄在當機或重新啟動後再次被讀取，它會取得相同的 ID 並覆寫先前寫入的文件，因此每筆記錄只會產生恰好一份文件。

## 監控匯入進度

`consumer_stats.pointer_based_lag` 指標會回報分片尚未讀取的位元組數。當每個分片上的此指標皆為 `0` 時，匯入即完成。如需詳細資訊，請參閱[拉取式匯入指標]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#pull-based-ingestion-metrics)。

## 錯誤

下列錯誤會使分片暫停：

* 組態錯誤。原因會寫入記錄檔。
* 讀取錯誤，例如物件遺失或已達成本限制。
* 物件大小不符。此來源會驗證每個物件是否符合其宣告的大小。若物件比宣告的大小更短或更長，或宣告為空卻包含資料，分片會暫停，以避免將不完整的資料編製索引。

無法剖析的行會依照 `error_strategy` 設定處理。如需詳細資訊，請參閱[更新錯誤政策]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#updating-the-error-policy)。

## 限制

物件儲存區來源有下列限制：

* 不支援壓縮檔案，例如 gzip 檔案。
* 您無法在既有索引上變更 `manifest`、`source_url`、`source_prefix`、`shard_split` 或 `discovery` 參數。若要變更這些參數，請建立新索引。

## 相關文件

* [拉取式匯入]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/)
* [拉取式匯入管理 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pull-based-ingestion-management/)
