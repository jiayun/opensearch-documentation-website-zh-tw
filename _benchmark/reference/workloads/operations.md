---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "操作"
parent: Anatomy of a workload
nav_order: 30
---

<!-- vale off -->
# operations 元素
<!-- vale on -->

`operations` 元素會列出工作負載執行的 OpenSearch API 操作，以及這些操作的參數化方式。例如，您可以定義名為 `create-index` 的操作，在基準測試叢集中建立索引，供 OpenSearch Benchmark 寫入文件。接著，[`schedule`]({{site.url}}{{site.baseurl}}/benchmark/reference/workloads/schedule/) 元素會依名稱參照這些操作，以指定其執行順序。

<!-- vale off -->
## bulk
<!-- vale on -->

`bulk` 操作類型可讓您將 [bulk]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/) 請求作為任務執行。

### 使用方式

下列範例顯示 `bulk-size` 為 `5000` 份文件的 `bulk` 操作類型：

```yml
{
  "name": "index-append",
  "operation-type": "bulk",
  "bulk-size": 5000
}
```
{% include copy.html %}

### 在用戶端之間分割文件

當您有多個 `clients` 時，OpenSearch Benchmark 會依據設定的用戶端數量分割每份文件。使用多個 `clients` 可將大量索引操作平行化，但不會保留每份文件的匯入順序。例如，若 `clients` 設為 `2`，一個用戶端會從文件開頭開始編製索引，另一個用戶端則從文件中間開始編製索引。

若有多份文件或語料庫，OpenSearch Benchmark 會嘗試以下列兩種方式平行為所有文件編製索引：

1. 每個用戶端從語料庫中的不同位置開始。例如，在具有 2 個語料庫和 5 個用戶端的工作負載中，用戶端 1、3 和 5 從第一個語料庫開始，而用戶端 2 和 4 則從第二個語料庫開始。
2. 每個用戶端會被指派至多份文件。用戶端 1 從第一個語料庫中第一份文件的第一個分割開始，接著移至第二個語料庫中第一份文件的第一個分割，依此類推。

### 組態選項

使用下列選項自訂 `bulk` 操作。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`bulk-size` | 是 | 數字 | 指定 bulk 請求中要匯入的文件數量。
`ingest-percentage` | 否 | 範圍 [0, 100] | 定義文件語料庫中要編製索引的比例。有效值為 0 到 100 之間的數字。
`corpora` | 否 | 清單 | 定義 bulk 操作應鎖定哪些文件語料庫名稱。僅在 `corpora` 區段包含多個文件語料庫，且您不想在 bulk 請求期間為所有語料庫編製索引時才需要。
`indices` | 否 | 清單 | 定義大量索引操作中應使用哪些索引。OpenSearch Benchmark 只會選取具有相符 `target-index` 的文件檔案。
`batch-size` | 否 | 數字 | 定義 OpenSearch Benchmark 同時讀取的文件數量。這是專家設定，僅用於避免在 bulk 大小非常小時意外產生瓶頸。若您想以 `1` 的 `bulk-size` 進行基準測試，應設定較高的 `batch-size`。
`pipeline` | 否 | 字串 | 定義要使用哪個現有的資料匯入管線。
`conflicts` | 否 | 字串 | 定義要模擬的索引 `conflicts` 類型。若未指定，則不進行任何模擬。有效值為「sequential」，會以依序遞增的文件 ID 取代文件 ID；以及「random」，會以隨機文件 ID 取代文件 ID。
`conflict-probability` | 否 | 百分比 | 定義發生衝突時要取代多少文件。結合 `conflicts=sequential` 與 `conflict-probability=0` 會讓 OpenSearch Benchmark 自行產生索引 ID，而不使用 OpenSearch 的自動 ID 產生功能。有效值為 0 到 100 之間的數字。預設為 `25%`。
`on-conflict` | 否 | 字串 |  決定 OpenSearch 在 ID 衝突時應使用 `index` 或 `update` 索引動作。預設為 `index`，會在 ID 衝突時建立新索引。
`recency` | 否 | 數字 | 使用 0 到 1 之間的數字表示新近程度。新近程度越接近 `1`，衝突 ID 越偏向較新的 ID。新近程度越接近 0，則會將所有 ID 納入 ID 衝突的考量。
`detailed-results` | 否 | 布林值 | 為 bulk 請求記錄更詳細的[中繼資料](#metadata)。由於 OpenSearch Benchmark 會更詳細地分析對應的 bulk 回應，可能產生額外負擔，進而使測量結果失準。此屬性必須設為 `true`，OpenSearch Benchmark 才會記錄個別 bulk 請求的失敗。
`timeout` | 否 | 持續時間 | 定義 OpenSearch 每個動作等待的時間（以分鐘為單位），直到完成下列操作的處理：自動建立索引、動態對應更新，以及等待作用中分片。預設為 `1m`。
`refresh` | 否 | 字串 | 控制使用 `refresh` Bulk API 查詢參數之 bulk 請求的 OpenSearch 重新整理行為。有效值為 `true`，會在背景重新整理目標分片；`wait_for`，會封鎖 bulk 請求，直到受影響的分片完成重新整理；以及 `false`，會使用預設的重新整理行為。

### 中繼資料

`bulk` 操作一律傳回下列中繼資料：

- `index`：受影響索引的名稱。若無法推導出索引，則傳回 `null`。
- `weight`：與操作無關的 bulk 大小表示法，以 `units` 表示。
- `unit`：用於解讀 `weight` 的單位。
- `success`：表示 `bulk` 請求是否成功的布林值。
- `success-count`：該請求中成功處理的 bulk 項目數量。此值會在發生錯誤或文件中已指定 `bulk-size` 時決定。
- `error-count`：該請求中失敗的 bulk 項目數量。
- `took`：bulk 回應中 `took` 屬性的值。

若 `detailed-results` 為 `true`，則會傳回下列中繼資料：

- `ops`：巢狀文件，以操作名稱為鍵，例如 `index`、`update` 或 `delete`，並以各種計數為值。`item-count` 包含此鍵的項目總數。此外，OpenSearch Benchmark 會為每種結果傳回個別的計數器，例如已建立項目數量或已刪除項目數量的結果。
- `shards_histogram`：雜湊陣列，每個雜湊都有兩個鍵。`item-count` 鍵包含套用某種分片分布的項目數量。`shards` 鍵包含一個雜湊，內含 `total`、`successful` 與 `failed` 分片的實際分布。
- `bulk-request-size-bytes`：bulk 請求本文的總大小，以位元組為單位。
- `total-document-size-bytes`：bulk 請求本文中所有文件的總大小，以位元組為單位。

<!-- vale off -->
## create-index
<!-- vale on -->

`create-index` 操作會執行 [Create Index API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/create-index/)。它支援下列兩種索引建立模式：

- 建立工作負載 `indices` 區段中指定的所有索引
- 建立在操作本身中定義的單一特定索引

### 使用方式

下列範例會建立工作負載 `indices` 區段中定義的所有索引。它會使用工作負載中定義的所有索引設定，但覆寫分片數量：

```yml
{
  "name": "create-all-indices",
  "operation-type": "create-index",
  "settings": {
    "index.number_of_shards": 1
  },
  "request-params": {
    "wait_for_active_shards": "true"
  }
}
```
{% include copy.html %}

下列範例會建立新索引，並使用操作本文中指定的所有索引設定：

```yml
{
  "name": "create-an-index",
  "operation-type": "create-index",
  "index": "people",
  "body": {
    "settings": {
      "index.number_of_shards": 0
    },
    "mappings": {
      "docs": {
        "properties": {
          "name": {
            "type": "text"
          }
        }
      }
    }
  }
}
```
{% include copy.html %}

### 組態選項

從工作負載的 `indices` 區段建立所有索引時，請使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`settings` | 否 | 陣列 |  指定要與工作負載 `indices` 區段中所指定索引設定合併的其他索引設定。
`request-params` | 否 | 設定清單 | 包含 Create Index API 所允許的任何請求參數。OpenSearch Benchmark 不會嘗試序列化這些參數，而是依其目前狀態直接傳遞。

在操作中建立單一索引時，請使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 是 | 字串 | 索引名稱。
`body` | 否 | 請求本文 | Create Index API 的請求本文。如需詳細資訊，請參閱 [Create Index API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/create-index/)。
`request-params` | 否 | 設定清單 | 包含 Create Index API 所允許的任何請求參數。OpenSearch Benchmark 不會嘗試序列化這些參數，而是依其目前狀態直接傳遞。

### 中繼資料

`create-index` 操作會傳回下列中繼資料：

- `weight`：此操作所建立的索引數量。
- `unit`：一律為 `ops`，表示工作負載內的操作數量。
- `success`：表示操作是否成功的布林值。

<!-- vale off -->
## delete-index
<!-- vale on -->

`delete-index` 操作會執行 [Delete Index API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/delete-index/)。與 [`create-index`](#create-index) 操作相同，您可以刪除工作負載 `indices` 區段中的所有索引，或根據 `index` 設定中傳入的字串刪除一或多個索引。

### 用法

下列範例會刪除工作負載 `indices` 區段中的所有索引：

```yml
{
  "name": "delete-all-indices",
  "operation-type": "delete-index"
}
```
{% include copy.html %}

下列範例會刪除所有 `logs_*` 索引：

```yml
{
  "name": "delete-logs",
  "operation-type": "delete-index",
  "index": "logs-*",
  "only-if-exists": false,
  "request-params": {
    "expand_wildcards": "all",
    "allow_no_indices": "true",
    "ignore_unavailable": "true"
  }
}
```
{% include copy.html %}

### 組態選項

刪除工作負載 `indices` 區段中所列的所有索引時，請使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`only-if-exists` | 否 | 布林值 | 決定是否應刪除既有索引。預設為 `true`。
`request-params` | 否 | 設定清單 | 包含 Create Index API 所允許的任何請求參數。OpenSearch Benchmark 不會嘗試序列化這些參數，而是依其目前狀態直接傳遞。

若您要根據 `index` 選項中指定的模式刪除一或多個索引，請使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 是 | 字串 | 您要刪除的一或多個索引。
`only-if-exists` | 否 | 布林值 | 決定索引存在時是否應將其刪除。預設為 `true`。
`request-params` | 否 | 設定清單 | 包含 Create Index API 所允許的任何請求參數。OpenSearch Benchmark 不會嘗試序列化這些參數，而是依其目前狀態直接傳遞。

### 中繼資料

`delete-index` 操作會傳回下列中繼資料：

- `weight`：此操作所建立的索引數量。
- `unit`：一律為 `ops`，代表工作負載內的操作數量。
- `success`：表示操作是否成功的布林值。

<!-- vale off -->
## cluster-health
<!-- vale on -->

`cluster-health` 操作會執行 [Cluster Health API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-health/)，此 API 會檢查叢集健康狀態，並根據為 `request-params` 設定的參數傳回預期狀態。若傳回非預期的叢集健康狀態，此操作便會回報失敗。您可以在 OpenSearch Benchmark 的 `run` 命令中使用 `--on-error` 選項，控制健康檢查失敗時 OpenSearch Benchmark 的行為。


### 用法

下列範例會建立一個 `cluster-health` 操作，檢查所有 `log-*` 索引是否為 `green` 健康狀態：

```yml
{
  "name": "check-cluster-green",
  "operation-type": "cluster-health",
  "index": "logs-*",
  "request-params": {
    "wait_for_status": "green",
    "wait_for_no_relocating_shards": "true"
  },
  "retry-until-success": true
}

```
{% include copy.html %}

### 組態選項

請搭配 `cluster-health` 操作使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 是 | 字串 | 您要評估的一或多個索引。
`request-params` | 否 | 設定清單 | 包含 Cluster Health API 所允許的任何請求參數。OpenSearch Benchmark 不會嘗試序列化這些參數，而是依其目前狀態直接傳遞。

### 中繼資料

`cluster-health` 操作會傳回下列中繼資料：

- `weight`：`cluster-health` 操作所評估的索引數量。一律為 `1`，因為此操作會對每個索引執行一次。
- `unit`：一律為 `ops`，代表工作負載內的操作數量。
- `success`：表示操作是否成功的布林值。
- `cluster-status`：目前的叢集狀態。
- `relocating-shards`：目前正在重新配置至其他節點的分片數量。

<!-- vale off -->
## refresh
<!-- vale on -->

`refresh` 操作會執行 Refresh API。`operation` 不會傳回任何中繼資料。

### 用法

下列範例會重新整理所有 `logs-*` 索引：

```yml
{
 "name": "refresh",
 "operation-type": "refresh",
 "index": "logs-*"
}
```
{% include copy.html %}

### 組態選項

`refresh` 操作使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 否 | 字串 | 要重新整理的索引或資料串流名稱。

<!-- vale off -->
## search
<!-- vale on -->

`search` 操作會執行 [Search API]({{site.url}}{{site.baseurl}}/api-reference/search/)，您可以用它在 OpenSearch Benchmark 索引中執行查詢。

### 用法

下列範例會在 `search` 操作中執行 `match_all` 查詢：

```yml
{
  "name": "default",
  "operation-type": "search",
  "body": {
    "query": {
      "match_all": {}
    }
  },
  "request-params": {
    "_source_include": "some_field",
    "analyze_wildcard": "false"
  }
}
```
{% include copy.html %}

### 組態選項

`search` 操作使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 否 | 字串 | 查詢所針對的索引或資料串流。僅在 `indices` 區段包含兩個以上索引時才需要此選項。否則，OpenSearch Benchmark 會自動推導要使用的索引或資料串流。指定 `"index": "_all"` 即可對工作負載中的所有索引執行查詢。
`cache` | 否 | 布林值 | 指定是否使用查詢請求快取。OpenSearch Benchmark 未定義任何值。預設值取決於基準測試候選目標的設定與 OpenSearch 版本。
`request-params` | 否 | 設定清單 | 包含 Search API 所允許的任何請求參數。
`body` | 是 | 請求本文 | 指出要使用的查詢與查詢參數。
`detailed-results` | 否 | 布林值 | 記錄更詳細的查詢中繼資料。設為 `true` 時可能產生額外負擔，進而使測量結果失準。此選項不適用於 `scroll` 查詢。
`results-per-page` | 否 | 整數 | 指定每頁要擷取的文件數量。此選項對應至 Search API 的 `size` 參數，可用於捲動搜尋與非捲動搜尋。預設為 `10`。

### 中繼資料

一律會傳回下列中繼資料：

- `weight`：作業的「權重」。一般查詢一律為 `1`，捲動查詢則為擷取的頁數。
- `unit`：用於解讀權重的單位，一般查詢為 `ops`，捲動查詢為 `pages`。
- `success`：表示查詢是否成功的布林值。

若 `detailed-results` 設為 `true`，也會傳回下列中繼資料：

- `hits`：查詢的命中總數。
- `hits_relation`：命中數是精確值（`eq`），還是實際命中數的下限（`gte`）。
- `timed_out`：查詢是否逾時。對於捲動查詢，只要所發出的任一查詢的旗標為 `true`，此旗標即為 `true`。
 - `took`：查詢回應中 `took` 屬性的值。對於捲動查詢，此值為所有查詢回應中所有 `took` 值的總和。

<!-- vale off -->
## paginated-search
<!-- vale on -->

`paginated-search` 作業會使用 [`search_after`]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/#the-search_after-parameter) 參數執行一系列分頁搜尋請求。此作業接受與 `search` 相同的選項，另外還有 `pages`，用於控制要擷取的頁數。

### 組態選項

除了 [`search`](#search) 中列出的選項之外，還可使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`pages` | 是 | 整數 | 要擷取的最大頁數。若查詢傳回的相符結果少於請求的頁數，作業會提早終止。

### 中繼資料

除了 `search` 傳回的中繼資料之外，還會傳回：

- `pages`：擷取的總頁數。

<!-- vale off -->
## scroll-search
<!-- vale on -->

`scroll-search` 作業會執行[捲動搜尋]({{site.url}}{{site.baseurl}}/api-reference/scroll/)。此作業接受與 `search` 相同的選項，另外還有 `pages`，用於控制要擷取的捲動頁數。

### 組態選項

除了 [`search`](#search) 中列出的選項之外，還可使用下列選項。

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`pages` | 是 | 整數 | 要擷取的最大捲動頁數。若捲動在達到此數目之前即已用盡，作業會提早終止。

### 中繼資料

除了 `search` 傳回的中繼資料之外，還會傳回：

- `pages`：擷取的捲動頁面總數。

<!-- vale off -->
## force-merge
<!-- vale on -->

`force-merge` 作業會執行 [Force Merge API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/force-merge/)。

### 用法

```yml
{
  "name": "force-merge",
  "operation-type": "force-merge",
  "index": "_all",
  "request-params": {
    "max_num_segments": 1
  }
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 否 | 字串 | 要強制合併的一或多個索引。若省略，呼叫會沿用底層用戶端的預設行為，也就是以所有索引為目標。
`max-num-segments` | 否 | 整數 | 每個分片的目標分段數。會以 `max_num_segments` 傳遞給 Force Merge API。
`mode` | 否 | 字串 | 設為 `polling` 可非同步發出強制合併，並輪詢 Tasks API 直到完成。若省略，呼叫會同步等待，且在大型索引上可能逾時。
`poll-period` | 條件式 | 數字 | 當 `mode` 為 `polling` 時為必要：兩次狀態輪詢之間的間隔時間（秒）。若設定了 `mode: polling` 卻未提供此值，作業會引發錯誤。
`request-params` | 否 | 物件 | 傳遞給 Force Merge API 的其他請求參數。

這是管理作業。預設不會回報指標。將 `include-in-reporting` 設為 `true` 即可強制回報。

<!-- vale off -->
## index-stats
<!-- vale on -->

`index-stats` 作業會執行 [Index Stats API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/stats/)。

### 用法

```yml
{
  "name": "index-stats",
  "operation-type": "index-stats",
  "index": "_all",
  "condition": {
    "path": "_all.total.merges.current",
    "expected-value": 0
  },
  "retry-until-success": true
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 否 | 字串 | 要擷取統計資料的一或多個索引。預設為 `_all`。
`condition` | 否 | 物件 | 要在回應中檢查的條件。包含 `path`（回應中以點號表示法表示的路徑）和 `expected-value`。
`request-params` | 否 | 物件 | 傳遞給 Stats API 的請求參數。

<!-- vale off -->
## node-stats
<!-- vale on -->

`node-stats` 作業會執行 [Nodes Stats API]({{site.url}}{{site.baseurl}}/api-reference/nodes-apis/nodes-stats/)。

### 用法

```yml
{
  "name": "node-stats",
  "operation-type": "node-stats"
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`request-timeout` | 否 | 數字 | Nodes Stats 請求的用戶端逾時時間（秒）。

<!-- vale off -->
## vector-search
<!-- vale on -->

`vector-search` 作業會執行 k-NN 向量搜尋查詢，並可選擇將結果與真實最近鄰（ground truth neighbors）進行比較，以計算召回率指標。

### 用法

```yml
{
  "name": "knn-search",
  "operation-type": "vector-search",
  "index": "vectors",
  "k": 100,
  "body": {
    "query": {
      "knn": {
        "embedding": {
          "vector": [0.1, 0.2, 0.3],
          "k": 100
        }
      }
    }
  }
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 是 | 字串 | 目標索引。必要：若省略，底層的 `search` 執行器會發生錯誤。
`body` | 是 | 物件 | 包含 k-NN 查詢的搜尋請求本文。
`k` | 否 | 整數 | 要擷取的最近鄰數量。用於計算召回率。
`detailed-results` | 否 | 布林值 | 是否記錄詳細的中繼資料。
`calculate-recall` | 否 | 布林值 | 是否根據真實最近鄰計算 recall@k 和 recall@1。預設為 `true`。
`neighbors` | 否 | 陣列 | 用於計算召回率的真實最近鄰 ID。通常由工作負載在執行階段提供。

### 中繼資料

- `weight`：一律為 `1`。
- `unit`：一律為 `ops`。
- `success`：搜尋是否成功。
- `recall@k`：前 k 個結果的召回率（若有提供真實最近鄰）。
- `recall@1`：前 1 個結果的召回率（若有提供真實最近鄰）。

<!-- vale off -->
## bulk-vector-data-set
<!-- vale on -->

`bulk-vector-data-set` 作業會從 HDF5 或 BigANN 資料集檔案大量將向量資料編製索引。支援在部分失敗時重試個別文件。

### 用法

```yml
{
  "name": "bulk-vectors",
  "operation-type": "bulk-vector-data-set",
  "bulk-size": 500,
  "index": "vectors"
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`bulk-size` | 否 | 整數 | 每個大量請求的文件數。
`index` | 否 | 字串 | 目標索引。
`retries` | 否 | 整數 | 初始請求失敗後的重試次數。預設為 `0`（不重試）。重試時會重新提交每個失敗的文件；連線逾時也會觸發重試。
`retry-wait-period` | 否 | 數字 | 兩次重試之間的初始等待時間（秒）。預設為 `0.5`。
`retry-max-wait-period` | 否 | 數字 | 兩次重試之間的最長等待時間（秒），指數退避會以此值為上限。預設為 `60`。
`detailed-results` | 否 | 布林值 | 記錄每份文件詳細的成功/失敗中繼資料。預設為 `true`。
`action-metadata-present` | 否 | 布林值 | 大量請求本文是否包含動作中繼資料行。預設為 `true`。
`unit` | 否 | 字串 | `weight` 的回報單位。預設為 `docs`。

<!-- vale off -->
## put-pipeline
<!-- vale on -->

`put-pipeline` 操作會建立或更新[資料匯入管線]({{site.url}}{{site.baseurl}}/ingest-pipelines/)。

### 用法

```yml
{
  "name": "define-pipeline",
  "operation-type": "put-pipeline",
  "id": "my-pipeline",
  "body": {
    "description": "My ingest pipeline",
    "processors": [
      {
        "set": {
          "field": "ingest_time",
          "value": {% raw %}"{{_ingest.timestamp}}"{% endraw %}
        }
      }
    ]
  }
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`id` | 是 | 字串 | 管線 ID。
`body` | 是 | 物件 | 管線定義。

這是管理操作。預設不會回報指標。

<!-- vale off -->
## delete-pipeline
<!-- vale on -->

`delete-pipeline` 操作會刪除資料匯入管線。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`id` | 是 | 字串 | 要刪除的管線 ID。

這是管理操作。預設不會回報指標。

<!-- vale off -->
## create-search-pipeline
<!-- vale on -->

`create-search-pipeline` 操作會建立[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`id` | 是 | 字串 | 搜尋管線 ID。
`body` | 是 | 物件 | 搜尋管線定義。

這是管理操作。預設不會回報指標。

<!-- vale off -->
## update-concurrent-segment-search-settings
<!-- vale on -->

`update-concurrent-segment-search-settings` 操作會切換[並行分段搜尋]({{site.url}}{{site.baseurl}}/search-plugins/concurrent-segment-search/)叢集設定，並可選擇性地切換最大切片數。此操作會將 `search.concurrent_segment_search.enabled`（若有提供，也包括 `search.concurrent.max_slice_count`）更新為永久叢集設定。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`enable` | 否 | 布林值 | 是否啟用並行分段搜尋。預設為 `false`。
`max_slice_count` | 否 | 整數 | 每個分片的最大切片數。若省略，則不變更此設定。

<!-- vale off -->
## put-settings
<!-- vale on -->

`put-settings` 操作會更新[叢集設定]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/)。

### 用法

```yml
{
  "name": "increase-watermarks",
  "operation-type": "put-settings",
  "body": {
    "transient": {
      "cluster.routing.allocation.disk.watermark.low": "95%"
    }
  }
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`body` | 是 | 物件 | 要套用的叢集設定。

這是管理操作。預設不會回報指標。

<!-- vale off -->
## create-data-stream
<!-- vale on -->

`create-data-stream` 操作會建立一或多個[資料串流]({{site.url}}{{site.baseurl}}/opensearch/data-streams/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`data-streams` | 是 | 清單 | 要建立的資料串流名稱清單。
`request-params` | 是 | 物件 | 轉送至 Create Data Stream API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## delete-data-stream
<!-- vale on -->

`delete-data-stream` 操作會刪除一或多個資料串流。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`data-streams` | 是 | 清單 | 要刪除的資料串流名稱清單。
`only-if-exists` | 是 | 布林值 | 若為 `true`，則只刪除已存在的資料串流；若為 `false`，則會嘗試刪除每個資料串流，並忽略 HTTP 404 回應。
`request-params` | 是 | 物件 | 轉送至 Delete Data Stream API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## create-composable-template
<!-- vale on -->

`create-composable-template` 操作會建立一或多個[可組合索引範本]({{site.url}}{{site.baseurl}}/im-plugin/index-templates/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | 要建立的 `[template-name, body]` 配對清單。
`request-params` | 是 | 物件 | 轉送至 API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## delete-composable-template
<!-- vale on -->

`delete-composable-template` 操作會刪除一或多個可組合索引範本，並可選擇性地刪除這些範本所符合的索引。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | `[template-name, delete-matching-indices, index-pattern]` 三元組清單。當 `delete-matching-indices` 為 `true` 且 `index-pattern` 不為空時，也會刪除符合該模式的索引。
`only-if-exists` | 是 | 布林值 | 若為 `true`，則只刪除已存在的範本；若為 `false`，則會嘗試刪除每個範本，並忽略 HTTP 404 回應。
`request-params` | 是 | 物件 | 轉送至 API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## create-component-template
<!-- vale on -->

`create-component-template` 操作會建立一或多個[元件範本]({{site.url}}{{site.baseurl}}/api-reference/index-apis/component-template/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | 要建立的 `[template-name, body]` 配對清單。
`request-params` | 是 | 物件 | 轉送至 API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## delete-component-template
<!-- vale on -->

`delete-component-template` 操作會刪除一或多個元件範本。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | 要刪除的元件範本名稱清單。
`only-if-exists` | 是 | 布林值 | 若為 `true`，則只刪除已存在的範本；若為 `false`，則會嘗試刪除每個範本，並忽略 HTTP 404 回應。
`request-params` | 是 | 物件 | 轉送至 API 的請求參數。若不需要任何參數，請傳入空物件（`{}`）。

<!-- vale off -->
## create-index-template
<!-- vale on -->

`create-index-template` 操作會建立一或多個舊版索引範本。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | 要建立的 `[template-name, body]` 配對清單。
`request-params` | 否 | 物件 | 其他請求參數。

<!-- vale off -->
## delete-index-template
<!-- vale on -->

`delete-index-template` 操作會刪除一或多個舊版索引範本，並可選擇性地刪除這些範本所符合的索引。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`templates` | 是 | 清單 | `[template-name, delete-matching-indices, index-pattern]` 三元組清單。
`only-if-exists` | 否 | 布林值 | 若為 `true`，則只刪除已存在的範本。預設為 `false`。
`request-params` | 否 | 物件 | 其他請求參數。

<!-- vale off -->
## shrink-index
<!-- vale on -->

`shrink-index` 操作使用 [Shrink Index API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/shrink-index/) 來減少索引中的主要分片數量。

### 用法

```yml
{
  "name": "shrink-index",
  "operation-type": "shrink-index",
  "source-index": "my-index",
  "target-index": "my-index-shrunk",
  "target-body": {
    "settings": {
      "index.number_of_shards": 1,
      "index.codec": "best_compression"
    }
  }
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`source-index` | 是 | 字串 | 要縮減的來源索引（或萬用字元模式）。
`target-index` | 是 | 字串 | 縮減後索引的名稱。當 `source-index` 符合多個索引時，會將符合的後綴附加至此名稱。
`target-body` | 是 | 物件 | 目標索引的設定與對應。
`shrink-node` | 否 | 字串 | 縮減前要將來源分片配置到的節點。若省略，則會隨機選擇一個資料節點。

<!-- vale off -->
## create-snapshot-repository
<!-- vale on -->

`create-snapshot-repository` 操作會建立[快照儲存庫]({{site.url}}{{site.baseurl}}/opensearch/snapshots/snapshot-restore/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`repository` | 是 | 字串 | 儲存庫名稱。
`body` | 是 | 物件 | 儲存庫定義（類型、設定）。
`request-params` | 否 | 物件 | 其他請求參數。

<!-- vale off -->
## delete-snapshot-repository
<!-- vale on -->

`delete-snapshot-repository` 操作會刪除快照儲存庫。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`repository` | 是 | 字串 | 要刪除的儲存庫名稱。

<!-- vale off -->
## create-snapshot
<!-- vale on -->

`create-snapshot` 操作會建立[快照]({{site.url}}{{site.baseurl}}/opensearch/snapshots/snapshot-restore/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`repository` | 是 | 字串 | 儲存庫名稱。
`snapshot` | 是 | 字串 | 快照名稱。
`body` | 是 | 物件 | 快照定義。
`wait-for-completion` | 否 | 布林值 | 是否等待快照完成後再傳回。預設為 `false`。若要準確地對快照持續時間進行基準測試，請將此參數保留為 `false`，並接著使用 `wait-for-snapshot-create`。
`request-params` | 否 | 物件 | 其他請求參數。

<!-- vale off -->
## wait-for-snapshot-create
<!-- vale on -->

`wait-for-snapshot-create` 操作會輪詢快照狀態，直到快照達到 `SUCCESS`。若快照最終為 `FAILED`，此操作會引發斷言錯誤 (assertion error)。回報的指標包括快照大小（位元組）、輸送量及持續時間。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`repository` | 是 | 字串 | 儲存庫名稱。
`snapshot` | 是 | 字串 | 快照名稱。
`completion-recheck-wait-period` | 否 | 數字 | 狀態輪詢之間的間隔秒數。預設為 `1`。

<!-- vale off -->
## restore-snapshot
<!-- vale on -->

`restore-snapshot` 操作會還原快照。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`repository` | 是 | 字串 | 儲存庫名稱。
`snapshot` | 是 | 字串 | 快照名稱。
`body` | 否 | 物件 | 還原請求本文。
`wait-for-completion` | 否 | 布林值 | 是否等待還原完成後再傳回。預設為 `false`。請搭配 `wait-for-recovery` 使用，以對還原持續時間進行基準測試。
`request-params` | 否 | 物件 | 其他請求參數。

<!-- vale off -->
## wait-for-recovery
<!-- vale on -->

`wait-for-recovery` 操作會輪詢 [Index Recovery API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/recover/)，等待索引復原完成。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`index` | 是 | 字串 | 要監視復原狀態的索引。
`completion-recheck-wait-period` | 否 | 數字 | 復原輪詢之間的間隔秒數。預設為 `1`。

<!-- vale off -->
## submit-async-search
<!-- vale on -->

`submit-async-search` 操作會提交[非同步搜尋]({{site.url}}{{site.baseurl}}/search-plugins/async/)請求，並將傳回的非同步搜尋 ID 儲存在操作 `name` 之下，讓同一個複合操作中的後續操作可以擷取或刪除該搜尋。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`name` | 是 | 字串 | 操作名稱。其他操作會參照此名稱來查詢產生的非同步搜尋 ID。
`body` | 是 | 物件 | 搜尋請求本文。
`index` | 否 | 字串 | 目標索引。
`request-params` | 否 | 物件 | 轉送至 Asynchronous Search API 的其他請求參數。

<!-- vale off -->
## get-async-search
<!-- vale on -->

`get-async-search` 操作會擷取一或多個先前提交之非同步搜尋的結果。只有當所有參照的搜尋皆已完成（`is_running: false`）時，此操作才會成功。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`retrieve-results-for` | 是 | 字串或清單 | 要擷取其結果的 `submit-async-search` 操作名稱（或名稱清單）。
`request-params` | 否 | 物件 | 轉送至 Asynchronous Search Get API 的其他請求參數。

<!-- vale off -->
## delete-async-search
<!-- vale on -->

`delete-async-search` 操作會刪除一或多個非同步搜尋結果。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`delete-results-for` | 是 | 字串或清單 | 要刪除其結果的 `submit-async-search` 操作名稱（或名稱清單）。

<!-- vale off -->
## create-point-in-time
<!-- vale on -->

`create-point-in-time` 操作會為索引建立[時間點 (Point in Time，PIT)]({{site.url}}{{site.baseurl}}/search-plugins/point-in-time/)。產生的 PIT ID 會儲存在操作 `name` 之下，讓同一個複合操作中的後續操作可以參照它。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`name` | 是 | 字串 | 操作名稱。其他操作會參照此名稱來重複使用產生的 PIT ID。
`index` | 是 | 字串 | 目標索引。
`keep-alive` | 否 | 字串 | PIT 保持有效的時間長度（例如 `5m`）。預設為 `1m`。
`request-params` | 否 | 物件 | 轉送至 Create PIT API 的其他請求參數。

<!-- vale off -->
## delete-point-in-time
<!-- vale on -->

`delete-point-in-time` 操作會刪除一或多個 PIT。若已設定 `with-point-in-time-from`，則只會刪除由該名稱所指操作建立的 PIT；否則會刪除叢集上的所有 PIT。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`with-point-in-time-from` | 否 | 字串 | 要刪除其 PIT 的 `create-point-in-time` 操作名稱。若省略，則會刪除所有 PIT。
`request-params` | 否 | 物件 | 轉送至 Delete PIT API 的其他請求參數。

<!-- vale off -->
## list-all-point-in-time
<!-- vale on -->

`list-all-point-in-time` 操作會列出叢集上所有作用中的 PIT。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`request-params` | 否 | 物件 | 轉送至 List PIT API 的其他請求參數。

<!-- vale off -->
## create-transform
<!-- vale on -->

`create-transform` 操作會建立[索引轉換]({{site.url}}{{site.baseurl}}/im-plugin/index-transforms/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`transform-id` | 是 | 字串 | 轉換 ID。
`body` | 是 | 物件 | 轉換定義。

<!-- vale off -->
## start-transform
<!-- vale on -->

`start-transform` 操作會啟動先前建立的轉換。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`transform-id` | 是 | 字串 | 要啟動的轉換 ID。
`timeout` | 否 | 數字 | 啟動請求的選用用戶端逾時。

<!-- vale off -->
## wait-for-transform
<!-- vale on -->

`wait-for-transform` 操作會輪詢轉換狀態，直到轉換到達下一個檢查點為止（或視選項而定，直到轉換停止為止）。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`transform-id` | 是 | 字串 | 要監控的轉換 ID。
`force` | 否 | 布林值 | 輪詢完成時強制停止轉換。預設為 `false`。
`wait-for-checkpoint` | 否 | 布林值 | 等待所有資料都處理至下一個檢查點為止。預設為 `true`。
`wait-for-completion` | 否 | 布林值 | 持續等待，直到轉換完全停止。預設為 `true`。
`transform-timeout` | 否 | 數字 | 轉換整體執行時間的逾時（以秒為單位）。預設為 `3600`。
`poll-interval` | 否 | 數字 | 輪詢轉換統計資料的頻率（以秒為單位）。預設為 `0.5`。

<!-- vale off -->
## delete-transform
<!-- vale on -->

`delete-transform` 操作會刪除先前建立的轉換。不存在的轉換（HTTP 404）會被忽略，因此您可以放心將此操作作為清理步驟使用。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`transform-id` | 是 | 字串 | 要刪除的轉換 ID。
`force` | 否 | 布林值 | 若為 `true`，即使轉換目前正在執行，也會將其刪除。預設為 `false`。

<!-- vale off -->
## train-knn-model
<!-- vale on -->

`train-knn-model` 操作會使用 [Train Model API]({{site.url}}{{site.baseurl}}/vector-search/api/knn/#train-a-model) 訓練 k-NN 模型，並持續輪詢直到訓練完成。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`body` | 是 | 物件 | 訓練請求本文。如需本文參數，請參閱 [Train Model API]({{site.url}}{{site.baseurl}}/vector-search/api/knn/#train-a-model)。
`model_id` | 是 | 字串 | 要訓練的模型 ID。
`retries` | 否 | 整數 | 放棄前輪詢重試的最大次數。預設為 `1000`。
`poll_period` | 否 | 數字 | 每次狀態輪詢之間的間隔秒數。預設為 `0.5`。

<!-- vale off -->
## delete-knn-model
<!-- vale on -->

`delete-knn-model` 操作會刪除已訓練的 k-NN 模型。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`model_id` | 是 | 字串 | 要刪除的模型 ID。
`ignore-if-model-does-not-exist` | 否 | 布林值 | 若為 `true`，則將不存在的模型（HTTP 404）視為成功。預設為 `false`。

<!-- vale off -->
## register-ml-model
<!-- vale on -->

`register-ml-model` 操作會使用 [ML Commons API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/register-model/) 註冊機器學習模型。執行器會先搜尋名稱相符的模型；若已有相符的模型，則重複使用現有的模型 ID。否則，執行器會提交新的註冊請求，並持續輪詢直到註冊完成。產生的模型 ID 會寫入工作目錄中的 `model_id.json`，供後續操作使用。

您可以透過下列兩種方式之一提供請求本文：將 `model-config-file` 設定為磁碟上的路徑，或設定 `model-name`、`model-version` 和 `model-format`，由 OpenSearch Benchmark 為您組合本文。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`model-config-file` | 否 | 字串 | 包含完整註冊本文的 JSON 檔案路徑。若已設定，則會忽略其他本文欄位。
`model-name` | 否 | 字串 | 模型名稱。未設定 `model-config-file` 時，用於組合本文。
`model-version` | 否 | 字串 | 模型版本。
`model-format` | 否 | 字串 | 模型格式（例如 `TORCH_SCRIPT`）。
`timeout` | 否 | 數字 | 等待註冊任務完成的最長秒數。預設為 `120`。

<!-- vale off -->
## deploy-ml-model
<!-- vale on -->

`deploy-ml-model` 操作會部署（載入）先前註冊的 ML 模型。模型 ID 會從工作目錄中的 `model_id.json` 讀取（通常由先前的 `register-ml-model` 操作寫入），因此此操作沒有必要參數。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`timeout` | 否 | 數字 | 等待部署任務完成的最長秒數。預設為 `120`。

<!-- vale off -->
## create-ml-connector
<!-- vale on -->

`create-ml-connector` 操作會建立用於整合遠端模型的 [ML 連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`body` | 是 | 物件 | 連接器定義。

<!-- vale off -->
## delete-ml-connector
<!-- vale on -->

`delete-ml-connector` 操作會依名稱查詢 ML 連接器並將其刪除。若沒有與所提供名稱相符的連接器，此操作不會執行任何動作。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`connector_name` | 是 | 字串 | 要查詢並刪除的連接器名稱。

<!-- vale off -->
## register-remote-ml-model
<!-- vale on -->

`register-remote-ml-model` 操作會註冊以 [ML 連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/) 為後端的遠端 ML 模型。此操作會輪詢註冊任務直到完成，然後將產生的模型 ID 寫入工作目錄中的 `model_id.json`，供後續操作使用。

若請求本文中未設定 `connector_id`，OpenSearch Benchmark 會從工作目錄中的 `connector_id.json` 讀取該值（通常由先前的 `create-ml-connector` 操作寫入）。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`body` | 是 | 物件 | 模型註冊請求本文。若省略 `connector_id`，則會從 `connector_id.json` 載入。

<!-- vale off -->
## delete-ml-model
<!-- vale on -->

`delete-ml-model` 操作會依名稱查詢模型，將目前已部署的模型取消部署，然後將其刪除。名稱相同的多個模型（例如不同版本的模型）都會被刪除。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`model-name` | 是 | 字串 | 要查詢並刪除的模型名稱。
`number-of-hits-to-return` | 否 | 整數 | 從搜尋查詢中擷取的相符模型數量上限。預設值為 `1000`。
`undeploy-timeout` | 否 | 數字 | 刪除前等待每個模型完全解除部署的秒數。預設值為 `10`。

<!-- vale off -->
## raw-request
<!-- vale on -->

`raw-request` 操作會將任意 HTTP 請求傳送至 OpenSearch。對於沒有專用操作類型的操作，請使用此操作。

### 用法

```yml
{
  "name": "check-shard-count",
  "operation-type": "raw-request",
  "method": "GET",
  "path": "/_cat/shards?v",
  "body": {}
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`method` | 否 | 字串 | HTTP 方法（`GET`、`POST`、`PUT`、`DELETE`）。預設值為 `GET`。
`path` | 是 | 字串 | URL 路徑。必須以 `/` 開頭。
`body` | 否 | 物件 | 請求本文。
`request-params` | 否 | 物件 | 查詢字串參數。
`headers` | 否 | 物件 | 要包含的 HTTP 標頭。
`ignore` | 否 | 清單 | 要忽略的 HTTP 狀態碼（例如 `[404]`）。

<!-- vale off -->
## sleep
<!-- vale on -->

`sleep` 操作會暫停執行一段指定的時間。

### 用法

```yml
{
  "name": "wait-before-search",
  "operation-type": "sleep",
  "duration": 30
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`duration` | 是 | 數字 | 暫停時間長度，以秒為單位。

<!-- vale off -->
## composite
<!-- vale on -->

`composite` 操作會將一組結構化的內部操作視為單一測量單位來執行，並可選擇使用平行子串流。當多個請求需要共用狀態（例如建立 PIT、使用該 PIT 進行搜尋，然後將其刪除），或您想測量一個小型工作流程的端對端時間時，此操作相當實用。

`composite` 內只能使用部分操作類型：`create-point-in-time`、`delete-point-in-time`、`list-all-point-in-time`、`search`、`paginated-search`、`raw-request`、`sleep`、`submit-async-search`、`get-async-search` 和 `delete-async-search`。巢狀的 `stream` 區塊會平行執行。

### 用法

```yml
{
  "name": "pit-search-workflow",
  "operation-type": "composite",
  "requests": [
    { "operation-type": "create-point-in-time", "name": "pit", "index": "my-index" },
    { "operation-type": "search", "body": { "query": { "match_all": {} } } },
    { "operation-type": "delete-point-in-time", "with-point-in-time-from": "pit" }
  ]
}
```
{% include copy.html %}

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`requests` | 是 | 清單 | 要執行的內部操作或 `stream` 區塊清單。
`max-connections` | 否 | 整數 | 整個 composite 操作中同時進行中的請求數量上限。預設為不設上限。

<!-- vale off -->
## produce-stream-message
<!-- vale on -->

`produce-stream-message` 操作會將訊息發布至已設定的 `message-producer`（例如 Kafka 生產者），用於串流匯入基準測試。`body` 會依換行字元分割，每一行非中繼資料的內容都會作為個別訊息傳送。生產者是在工作負載或叢集層級設定的---執行器本身只接收生產者參照與訊息酬載。

### 組態選項

參數 | 必要 | 類型 | 說明
:--- | :--- | :--- | :---
`message-producer` | 是 | Producer | 用於傳送訊息的生產者執行個體（由工作負載於執行階段解析）。
`body` | 是 | 字串或位元組 | 以換行字元分隔的訊息酬載。索引中繼資料行（`{"index": {"_index": ...}}`）會被略過。

<!-- vale off -->
## proto-bulk
<!-- vale on -->

`proto-bulk` 操作會使用 gRPC 傳輸（而非 HTTP REST）傳送大量索引請求。目標叢集必須已啟用 gRPC。

### 組態選項

與 `bulk` 相同，但使用 gRPC 序列化（Protocol Buffers），而非透過 HTTP 傳送 JSON。請使用 `--grpc-target-hosts` 指定 gRPC 端點。

<!-- vale off -->
## proto-search
<!-- vale on -->

`proto-search` 操作會使用 gRPC 傳輸傳送搜尋請求。

### 組態選項

與 `search` 相同，但使用 gRPC。請使用 `--grpc-target-hosts` 指定 gRPC 端點。

<!-- vale off -->
## proto-vector-search
<!-- vale on -->

`proto-vector-search` 操作會使用 gRPC 傳輸傳送向量搜尋請求。

### 組態選項

與 `vector-search` 相同，但使用 gRPC。請使用 `--grpc-target-hosts` 指定 gRPC 端點。

<!-- vale off -->
## proto-bulk-vector-data-set
<!-- vale on -->

`proto-bulk-vector-data-set` 操作會使用 gRPC 傳輸，以大量方式將向量資料集編製索引。它是 `bulk-vector-data-set` 的 gRPC 對應版本。

### 組態選項

與 `bulk-vector-data-set` 相同，但使用 gRPC 序列化（Protocol Buffers），而非透過 HTTP 傳送 JSON。請使用 `--grpc-target-hosts` 指定 gRPC 端點。
