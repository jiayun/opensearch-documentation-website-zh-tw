---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "時間點 (Point in Time)"
parent: Customizing search results
nav_order: 20
redirect_from:
  - /opensearch/point-in-time/
  - /search-plugins/point-in-time/
---

# 時間點 (Point in Time)

時間點 (Point in Time，PIT) 可讓您針對固定在某個時間點的資料集執行不同的查詢。

通常，如果您對某個索引多次執行查詢，由於文件會持續被編製索引、更新和刪除，相同的查詢可能會傳回不同的結果。如果您需要針對相同的資料執行查詢，可以建立 PIT 來保留該資料的狀態。PIT 功能的主要用途是搭配 `search_after` 功能，對搜尋結果進行深度分頁。

## 搜尋結果分頁

除了 PIT 功能之外，OpenSearch 還有三種[搜尋結果分頁]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/)方式：使用 scroll 操作、為搜尋指定 `from` 和 `size` 參數，以及使用 `search_after` 參數。不過，這三種方式都有其限制：

- scroll 搜尋結果會凍結在請求當下，但會綁定特定查詢。此外，scroll 在搜尋中只能向前移動，因此如果某一頁的請求失敗，後續請求會略過該頁並傳回下一頁。
- 如果您為搜尋指定 `from` 和 `size` 參數，搜尋結果不會凍結在某個時間點，因此可能會因文件被編製索引或刪除而不一致。不建議將 `from` 和 `size` 參數用於深度分頁，因為每個分頁請求都需要處理所有結果，並篩選出所請求的頁面。
- `search_after` 搜尋結果不會凍結在某個時間點，因此可能會因同時進行的文件編製索引或刪除而不一致。

PIT 功能沒有其他分頁方式的限制，因為 PIT 搜尋不會綁定查詢，而且支援向前和向後的一致分頁。如果您已看過結果的第一頁，目前位於第二頁，返回時會看到相同的第一頁。

## PIT 搜尋

PIT 搜尋具備與一般搜尋相同的功能，差別在於 PIT 搜尋作用於較舊的資料集，而一般搜尋作用於即時的資料集。PIT 搜尋不會綁定查詢，因此您可以對凍結在某個時間點的同一資料集執行不同的查詢。

您可以使用 [Create PIT API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#create-a-pit) 建立 PIT。當您為一組索引建立 PIT 時，OpenSearch 會鎖定這些索引的一組分段，將其凍結在該時間點。在較低的層級上，此 PIT 所需的任何資源都不會被修改或刪除。如果屬於某個 PIT 的分段被合併，OpenSearch 會保留這些分段的副本，直到 PIT 依 `keep_alive` 參數所指定的時間到期為止。

建立 PIT 操作會傳回 PIT ID，您可以使用此 ID 對凍結的資料集執行多個查詢。即使索引持續匯入資料並修改或刪除文件，PIT 所參照的仍是自 PIT 建立以來未曾變更的資料。使用 PIT ID 的搜尋會在建立該 PIT 的索引上執行，因此請勿在搜尋請求路徑中指定索引。OpenSearch 會拒絕指定了索引的 PIT 搜尋。使用 PIT ID 的搜尋在多次執行時會產生完全相同的結果。

若發生叢集或節點故障，所有 PIT 資料都會遺失。
{: .note}

### SQL 中的 PIT

[SQL 外掛程式]({{site.url}}{{site.baseurl}}/sql-and-ppl/)在內部使用 PIT 來對 SQL 查詢結果進行分頁。如需詳細資訊，請參閱[結果分頁]({{site.url}}{{site.baseurl}}/sql-and-ppl/sql-and-ppl-api/#paginating-results)。

## 使用 PIT 和 search_after 進行分頁

當您使用 PIT ID 執行查詢時，可以使用 `search_after` 參數擷取下一頁結果。這可讓您控制結果各頁中的文件順序。

例如，建立一個客戶訂單的索引。將 `order_id` 欄位對應為 `keyword`，以便依此欄位排序：

```json
PUT /customer-orders
{
  "mappings": {
    "properties": {
      "order_id": { "type": "keyword" },
      "customer_id": { "type": "keyword" },
      "status": { "type": "keyword" },
      "total": { "type": "double" },
      "@timestamp": { "type": "date" }
    }
  }
}
```
{% include copy-curl.html %}

將五筆訂單編製索引。其中兩筆訂單的時間戳記相同：

```json
POST /_bulk
{ "index": { "_index": "customer-orders" } }
{ "order_id": "ord-1001", "customer_id": "c-17", "status": "shipped", "total": 42.50, "@timestamp": "2026-11-02T09:15:00Z" }
{ "index": { "_index": "customer-orders" } }
{ "order_id": "ord-1002", "customer_id": "c-17", "status": "shipped", "total": 18.00, "@timestamp": "2026-11-03T14:40:00Z" }
{ "index": { "_index": "customer-orders" } }
{ "order_id": "ord-1003", "customer_id": "c-22", "status": "shipped", "total": 73.25, "@timestamp": "2026-11-03T14:40:00Z" }
{ "index": { "_index": "customer-orders" } }
{ "order_id": "ord-1004", "customer_id": "c-31", "status": "pending", "total": 9.99, "@timestamp": "2026-11-04T08:05:00Z" }
{ "index": { "_index": "customer-orders" } }
{ "order_id": "ord-1005", "customer_id": "c-22", "status": "shipped", "total": 120.00, "@timestamp": "2026-11-05T17:30:00Z" }
```
{% include copy-curl.html %}

為您要搜尋的索引建立 PIT。`keep_alive` 查詢參數指定 PIT 的保留時間：

```json
POST /customer-orders/_search/point_in_time?keep_alive=10m
```
{% include copy-curl.html %}

回應中包含 PIT ID：

```json
{
  "pit_id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA",
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "creation_time": 1796392047847
}
```

使用 PIT ID 執行搜尋查詢。指定 `sort` 陣列，並將包含每份文件唯一值的欄位作為最後一個排序欄位，讓時間戳記相同的文件能以一致的順序傳回。下列請求會傳回依時間戳記排序的已出貨訂單第一頁：

```json
GET /_search
{
  "size": 2,
  "query": {
    "term": {
      "status": "shipped"
    }
  },
  "pit": {
    "id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA",
    "keep_alive": "10m"
  },
  "sort": [
    { "@timestamp": { "order": "asc" } },
    { "order_id": { "order": "asc" } }
  ]
}
```
{% include copy-curl.html %}

回應中包含 PIT ID 以及每份文件的 `sort` 值：

```json
{
  "pit_id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA",
  "took": 63,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 4,
      "relation": "eq"
    },
    "max_score": null,
    "hits": [
      {
        "_index": "customer-orders",
        "_id": "4kZKQaIBplciwjEnqwiH",
        "_score": null,
        "_source": {
          "order_id": "ord-1001",
          "customer_id": "c-17",
          "status": "shipped",
          "total": 42.50,
          "@timestamp": "2026-11-02T09:15:00Z"
        },
        "sort": [
          1793610900000,
          "ord-1001"
        ]
      },
      {
        "_index": "customer-orders",
        "_id": "40ZKQaIBplciwjEnqwiH",
        "_score": null,
        "_source": {
          "order_id": "ord-1002",
          "customer_id": "c-17",
          "status": "shipped",
          "total": 18.00,
          "@timestamp": "2026-11-03T14:40:00Z"
        },
        "sort": [
          1793716800000,
          "ord-1002"
        ]
      }
    ]
  }
}
```

若要取得下一頁，請執行相同的查詢，並在 `search_after` 參數中填入最後一份文件的排序值，同時保持相同的 `sort` 和 `pit.id`。請一律使用最新回應中的 PIT ID。您可以使用選用的 `keep_alive` 參數延長 PIT 的時間：

```json
GET /_search
{
  "size": 2,
  "query": {
    "term": {
      "status": "shipped"
    }
  },
  "pit": {
    "id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA",
    "keep_alive": "10m"
  },
  "sort": [
    { "@timestamp": { "order": "asc" } },
    { "order_id": { "order": "asc" } }
  ],
  "search_after": [1793716800000, "ord-1002"]
}
```
{% include copy-curl.html %}

回應中包含接下來的兩筆訂單：`ord-1003` 和 `ord-1005`。請持續請求分頁，直到回應中包含空的 `hits.hits` 陣列為止。當您不再需要 PIT 時，請將其刪除以釋放資源。如需詳細資訊，請參閱[刪除 PIT]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#delete-pits)。

### 使用 `_shard_doc` 作為決勝排序欄位
**於 3.3 版引入**
{: .label .label-purple }

如果您的文件中沒有每份文件都具有唯一值的欄位，請使用特殊的 `_shard_doc` 排序欄位作為最後一個排序欄位。`_shard_doc` 欄位會依文件所在的分片及其在分片內的位置排序文件，因此 PIT 中的每份文件都有唯一值。您只能在使用 PIT 的搜尋中使用 `_shard_doc`，而且在 `sort` 陣列中只能指定一次：

```json
GET /_search
{
  "size": 2,
  "query": {
    "term": {
      "status": "shipped"
    }
  },
  "pit": {
    "id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA",
    "keep_alive": "10m"
  },
  "sort": [
    { "@timestamp": { "order": "asc" } },
    { "_shard_doc": "asc" }
  ]
}
```
{% include copy-curl.html %}

每個命中結果的 `sort` 陣列中，最後一個值就是 `_shard_doc` 值。請將此值傳入 `search_after` 陣列以取得下一頁，方式與其他排序值相同。

## 搜尋切片

搭配 PIT 使用 `search_after` 進行分頁，可讓您控制結果的排序。如果您不需要以特定順序取得結果，或希望能從某一頁跳至不連續的頁面，可以使用搜尋切片。搜尋切片會將 PIT 搜尋分割成多個切片，供用戶端應用程式各自獨立讀取。

例如，符合 1,000,000 份文件的 PIT 搜尋可以分割成 2 個切片，每個切片約有 500,000 份文件，讓用戶端應用程式中的兩個執行緒平行讀取。每個執行緒使用 `search_after` 逐頁瀏覽自己的切片。所有切片都使用相同的 PIT ID。

若要使用搜尋切片，請在 `slice` 物件中指定下列參數：

- `slice.max` 是要將搜尋分割成的切片數量。此值不得超過 `index.max_slices_per_pit` 索引設定（預設為 `1024`）。
- `slice.id` 是您所請求切片的 ID，範圍從 `0` 到 `slice.max` - 1。

OpenSearch 會依據文件所在的分片和文件 ID 將每份文件指派給某個切片，因此各切片所含的文件數量大致相同，但不會完全相同。

下列請求會傳回兩個切片中的第一個：

```json
GET /_search
{
  "slice": {
    "id": 0,
    "max": 2
  },
  "query": {
    "term": {
      "status": "shipped"
    }
  },
  "pit": {
    "id": "p5y9QQEPY3VzdG9tZXItb3JkZXJzFkdyU2hvdkJIU0VpVWU5N3doNkdBQXcAFjZJdDB1UTFBUjA2SURDNG5Nc3RQUXcAAAAAAAAAEPIWUnhUcXRiZEJUdi1GaWNqUGFrZXpDZwEWR3JTaG92QkhTRWlVZTk3d2g2R0FBdwAA"
  }
}
```
{% include copy-curl.html %}

每個請求會傳回一個切片。若要請求第二個切片，請傳送相同的請求，並將 `slice.id` 設為 `1`。

每個切片的分頁方式與其他搜尋相同。使用 `from` 和 `size` 逐頁瀏覽切片時，會受到 `index.max_result_window` 索引設定（預設為 `10000`）的限制：`from` 與 `size` 的總和不得超過此值。因此，在所有切片中使用 `from` 和 `size` 可讀取的文件數量，上限為切片數量乘以 `index.max_result_window`。若要從切片讀取更多文件，請在請求中加入 `sort`，並使用 `search_after` 進行分頁，如[搭配 PIT 和 `search_after` 進行分頁](#pagination-with-pit-and-search_after)中所述。如需索引設定的詳細資訊，請參閱[索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/)。

## API

下表列出所有 [Point in Time API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/) 函式。

函式 | API | 說明
:--- | :--- | :---
[建立 PIT]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#create-a-pit) | `POST /<target_indexes>/_search/point_in_time?keep_alive=1h` | 建立 PIT。
[列出 PIT]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#list-all-pits) | `GET /_search/point_in_time/_all` | 列出所有 PIT。
[刪除 PIT]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#delete-pits) | `DELETE /_search/point_in_time`<br> `DELETE /_search/point_in_time/_all` | 刪除一個 PIT 或所有 PIT。
[CAT PIT 分段]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-pit-segments/) | `GET /_cat/pit_segments/_all` | 透過描述 PIT 的 Lucene 分段，提供該 PIT 磁碟使用量的相關資訊。

如需必要權限，請參閱[安全性模型]({{site.url}}{{site.baseurl}}/api-reference/search-apis/point-in-time-api/#security-model)。

## PIT 設定

下列設定用於控制 PIT。這兩項設定都是動態設定。

設定 | 說明 | 預設值
:--- | :--- | :---
`point_in_time.max_keep_alive` | `keep_alive` 參數的最大值。 | `24h`
`search.max_open_pit_context` | 每個節點可開啟的 PIT 脈絡數量上限。 | `300`
