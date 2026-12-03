---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "多重搜尋"
parent: Search APIs
nav_order: 20
redirect_from: 
 - /opensearch/rest-api/multi-search/
 - /api-reference/multi-search/
---

# 多重搜尋 API
**1.0 版引入**
{: .label .label-purple }

顧名思義，多重搜尋操作可讓您將多個搜尋請求合併為單一請求。接著 OpenSearch 會平行執行這些搜尋，因此相較於每次搜尋各傳送一個請求，您可以更快取得回應。OpenSearch 會獨立執行每個搜尋，因此其中一個搜尋失敗不會影響其他搜尋。


<!-- spec_insert_start
api: msearch
component: endpoints
-->
## 端點
```json
GET  /_msearch
POST /_msearch
GET  /{index}/_msearch
POST /{index}/_msearch
```
<!-- spec_insert_end -->

在路徑中指定索引，會為中繼資料行未包含 `index` 欄位的所有搜尋設定預設目標。如果您省略路徑參數，且搜尋的中繼資料行也未指定 `index`，該搜尋會針對所有索引執行。


## 查詢參數與中繼資料選項

所有參數皆為選用。部分參數也可以在每個中繼資料行中依個別搜尋套用。

參數 | 類型 | 說明 | 中繼資料行是否支援
:--- | :--- | :--- | :---
`allow_no_indices` | 布林值 | 是否忽略不符合任何索引的萬用字元。預設為 `true`。 | 是
`cancel_after_time_interval` | 時間 | 搜尋請求被取消前的時間。父請求與子請求層級皆支援。優先順序為：<br> 1. 子層級參數<br> 2. 父層級參數<br> 3. [叢集設定]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/)。<br>預設為 -1。 | 是
`ccs_minimize_roundtrips` | 布林值 | OpenSearch 是否應嘗試將協調節點與遠端叢集之間的網路往返次數降至最低（僅適用於跨叢集搜尋請求）。預設為 `true`。 | 是
`expand_wildcards` | 列舉 | 將萬用字元運算式展開為具體索引。以逗號組合多個值。支援的值為 `all`、`open`、`closed`、`hidden` 和 `none`。預設為 `open`。 | 是
`ignore_unavailable` | 布林值 | 如果索引清單中的某個索引或分片不存在，是否忽略該索引或分片，而不是讓查詢失敗。預設為 `false`。 | 是
`max_concurrent_searches` | 整數 | 並行搜尋的最大數量。預設值取決於您的節點數量和搜尋執行緒集區大小。較高的值可以提升效能，但有使叢集過載的風險。 | 否
`max_concurrent_shard_requests` | 整數 | 每個搜尋在每個節點上執行的並行分片請求數量上限。預設為 5。較高的值可以提升效能，但有使叢集過載的風險。 | 否
`pre_filter_shard_size` | 整數 | 觸發預先篩選往返的閾值，用於排除無法符合查詢的分片（例如，因為日期範圍篩選條件落在分片的界限之外）。未指定時，如果請求的目標超過 128 個分片、目標為唯讀索引，或依已編製索引的欄位排序，就會執行預先篩選階段。預設為 `128`。 | 否
`rest_total_hits_as_int` | 布林值 | `hits.total` 屬性要以整數（`true`）還是物件（`false`）傳回。預設為 `false`。 | 否
`routing` | 字串 | 以逗號分隔的自訂路由值，用於將請求中的所有搜尋路由至特定分片。若要為個別搜尋設定路由，請改用中繼資料行中的 `routing` 選項。 | 否
`search_type` | 字串 | 影響相關性分數。有效選項為 `query_then_fetch` 和 `dfs_query_then_fetch`。`query_then_fetch` 會使用分片的詞彙頻率和文件頻率為文件評分（較快、較不準確），而 `dfs_query_then_fetch` 則使用所有分片的詞彙頻率和文件頻率（較慢、較準確）。預設為 `query_then_fetch`。 | 是
`typed_keys` | 布林值 | 是否在回應中的彙總名稱前加上其內部類型作為前置詞。預設為 `false`。 | 否


## 僅限中繼資料的選項

部分選項無法以參數形式套用至整個請求。您可以改為在每個中繼資料行中依個別搜尋套用這些選項。所有選項皆為選用。

選項 | 類型 | 說明
:--- | :--- | :---
`allow_partial_search_results` | 布林值 | 搜尋發生錯誤或逾時時，是否傳回部分結果。預設為 `true`。
`index` | 字串、字串陣列 | 如果您未在 URL 中指定一個或多個索引（或想要針對個別搜尋覆寫 URL 值），可以在此處加入。範例包括 `"logs-*"` 和 `["my-store", "sample_data_ecommerce"]`。
`preference` | 字串 | 您希望用來執行搜尋的節點或分片。此設定在測試時很有用，但在大多數情況下，預設行為可提供最佳的搜尋延遲。選項包括 `_local`、`_only_local`、`_prefer_nodes`、`_only_nodes` 和 `_shards`。最後三個選項接受節點或分片清單。範例包括 `"_only_nodes:data-node1,data-node2"` 和 `"_shards:0,1`。
`request_cache` | 布林值 | 是否快取結果，這可以改善重複搜尋的延遲。預設為使用索引的 `index.requests.cache.enable` 設定（新索引的預設值為 `true`）。
`routing` | 字串 | 以逗號分隔的自訂路由值，例如 `"routing": "value1,value2,value3"`。查詢參數層級的 `routing` 會套用至請求中的所有搜尋，而此選項則僅針對個別搜尋設定路由。

## 請求本文

多重搜尋請求本文使用以換行分隔的 JSON（NDJSON）格式，交替使用中繼資料行與查詢行：

```
Metadata\n
Query\n
Metadata\n
Query\n

```

- 中繼資料行包含選項，例如要搜尋哪些索引以及搜尋類型。如果不需要依個別搜尋覆寫設定，中繼資料行可以是空的（`{}`）。
- 查詢行使用 [Query DSL]({{site.url}}{{site.baseurl}}/opensearch/query-dsl/)。

與 [bulk]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/) 操作相同，JSON 不需要經過壓縮（可以包含空格），但必須寫在同一行。OpenSearch 使用換行字元來剖析多重搜尋請求，並要求請求本文以換行字元結尾。

傳送請求至此端點時，請將 `Content-Type` 標頭設定為 `application/x-ndjson`。
{: .note}

### 查詢本文欄位

每個查詢行接受的參數與 [Search API]({{site.url}}{{site.baseurl}}/api-reference/search/) 請求本文相同。下表列出最常用的欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `query` | 物件 | 要執行的 Query DSL 運算式。請參閱 [Query DSL]({{site.url}}{{site.baseurl}}/opensearch/query-dsl/)。 |
| `aggregations` | 物件 | 與搜尋一起執行的彙總。請參閱[彙總]({{site.url}}{{site.baseurl}}/aggregations/)。 |
| `from` | 整數 | 傳回命中結果的起始偏移量。預設為 `0`。 |
| `size` | 整數 | 要傳回的命中結果數量。預設為 `10`。 |
| `sort` | 陣列或物件 | 用於排序結果的欄位與順序。 |
| `_source` | 布林值、字串或物件 | 控制每個命中結果的 `_source` 中要包含哪些欄位。 |
| `highlight` | 物件 | 相符欄位的醒目提示組態。 |


## 範例：搜尋多個索引

下列範例會對多個索引執行查詢，並在每個中繼資料行中指定目標索引：


<!-- spec_insert_start
component: example_code
rest: GET /_msearch
body: |
{ "index": "opensearch_dashboards_sample_data_logs"}
{ "query": { "match_all": {} }, "from": 0, "size": 10}
{ "index": "opensearch_dashboards_sample_data_ecommerce", "search_type": "dfs_query_then_fetch"}
{ "query": { "match_all": {} } }
-->
{% capture step1_rest %}
GET /_msearch
{ "index": "opensearch_dashboards_sample_data_logs"}
{ "query": { "match_all": {} }, "from": 0, "size": 10}
{ "index": "opensearch_dashboards_sample_data_ecommerce", "search_type": "dfs_query_then_fetch"}
{ "query": { "match_all": {} } }
{% endcapture %}

{% capture step1_python %}


response = client.msearch(
  body = '''
{ "index": "opensearch_dashboards_sample_data_logs"}
{ "query": { "match_all": {} }, "from": 0, "size": 10}
{ "index": "opensearch_dashboards_sample_data_ecommerce", "search_type": "dfs_query_then_fetch"}
{ "query": { "match_all": {} } }
'''
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->


## 範例：使用預設索引

當您在 URL 路徑中指定索引時，對於中繼資料行未包含 `index` 欄位的任何搜尋，該索引會作為預設索引。下列範例會對 `products` 索引執行兩個查詢，而不需在每個中繼資料行中重複索引名稱：

<!-- spec_insert_start
component: example_code
rest: GET /products/_msearch
body: |
{}
{"query": {"match": {"product_name": "headphones"}}, "size": 1}
{}
{"query": {"range": {"price": {"gte": 30, "lte": 50}}}}
-->
{% capture step1_rest %}
GET /products/_msearch
{}
{"query": {"match": {"product_name": "headphones"}}, "size": 1}
{}
{"query": {"range": {"price": {"gte": 30, "lte": 50}}}}
{% endcapture %}

{% capture step1_python %}


response = client.msearch(
  index = "products",
  body = '''
{}
{"query": {"match": {"product_name": "headphones"}}, "size": 1}
{}
{"query": {"range": {"price": {"gte": 30, "lte": 50}}}}
'''
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 使用搜尋範本

多重搜尋 API 透過 `_msearch/template` 端點支援[搜尋範本]({{site.url}}{{site.baseurl}}/search-plugins/search-template/)。這可讓您執行參數化搜尋，將查詢結構與搜尋時傳入的值分開。

### 範例：內嵌範本

下列請求使用內嵌範本，在單一呼叫中執行兩個參數化搜尋：

```json
GET _msearch/template
{"index": "products"}
{"source": {"query": {"match": {"product_name": "{{search_term}}"}}}, "params": {"search_term": "wireless"}}
{"index": "products"}
{"source": {"query": {"range": {"price": {"lte": "{{max_price}}"}}}}, "params": {"max_price": "75"}}

```

### 範例：預存範本

您也可以依 ID 參考預先註冊的範本。首先，建立預存範本：

```json
POST _scripts/product_search_template
{
  "script": {
    "lang": "mustache",
    "source": {
      "query": {
        "multi_match": {
          "query": "{{query_text}}",
          "fields": ["product_name", "description"]
        }
      },
      "size": "{{result_count}}"
    }
  }
}
```
{% include copy-curl.html %}

```json
POST _scripts/price_range_template
{
  "script": {
    "lang": "mustache",
    "source": {
      "query": {
        "range": {
          "price": {
            "gte": "{{min_price}}",
            "lte": "{{max_price}}"
          }
        }
      },
      "size": "{{result_count}}"
    }
  }
}
```
{% include copy-curl.html %}

接著，在多重搜尋請求中使用預存範本：

```json
GET _msearch/template
{"index": "products"}
{"id": "product_search_template", "params": {"query_text": "bluetooth speaker", "result_count": "5"}}
{"index": "products"}
{"id": "price_range_template", "params": {"min_price": "20", "max_price": "100", "result_count": "3"}}

```

## 回應範例

OpenSearch 會傳回一個陣列，其中包含每個搜尋的結果，順序與多重搜尋請求中的順序相同。

```json
{
  "took" : 2150,
  "responses" : [
    {
      "took" : 2149,
      "timed_out" : false,
      "_shards" : {
        "total" : 1,
        "successful" : 1,
        "skipped" : 0,
        "failed" : 0
      },
      "hits" : {
        "total" : {
          "value" : 10000,
          "relation" : "gte"
        },
        "max_score" : 1.0,
        "hits" : [
          {
            "_index" : "opensearch_dashboards_sample_data_logs",
            "_id" : "_fnhBXsBgv2Zxgu9dZ8Y",
            "_score" : 1.0,
            "_source" : {
              "agent" : "Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; SV1; .NET CLR 1.1.4322)",
              "bytes" : 4657,
              "clientip" : "213.116.129.196",
              "extension" : "zip",
              "geo" : {
                "srcdest" : "CN:US",
                "src" : "CN",
                "dest" : "US",
                "coordinates" : {
                  "lat" : 42.35083333,
                  "lon" : -86.25613889
                }
              },
              "host" : "artifacts.opensearch.org",
              "index" : "opensearch_dashboards_sample_data_logs",
              "ip" : "213.116.129.196",
              "machine" : {
                "ram" : 16106127360,
                "os" : "ios"
              },
              "memory" : null,
              "message" : "213.116.129.196 - - [2018-07-30T14:12:11.387Z] \"GET /opensearch_dashboards/opensearch_dashboards-1.0.0-windows-x86_64.zip HTTP/1.1\" 200 4657 \"-\" \"Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1; SV1; .NET CLR 1.1.4322)\"",
              "phpmemory" : null,
              "referer" : "http://twitter.com/success/ellison-onizuka",
              "request" : "/opensearch_dashboards/opensearch_dashboards-1.0.0-windows-x86_64.zip",
              "response" : 200,
              "tags" : [
                "success",
                "info"
              ],
              "timestamp" : "2021-08-02T14:12:11.387Z",
              "url" : "https://artifacts.opensearch.org/downloads/opensearch_dashboards/opensearch_dashboards-1.0.0-windows-x86_64.zip",
              "utc_time" : "2021-08-02T14:12:11.387Z",
              "event" : {
                "dataset" : "sample_web_logs"
              }
            }
          },
          ...
        ]
      },
      "status" : 200
    },
    {
      "took" : 1473,
      "timed_out" : false,
      "_shards" : {
        "total" : 1,
        "successful" : 1,
        "skipped" : 0,
        "failed" : 0
      },
      "hits" : {
        "total" : {
          "value" : 4675,
          "relation" : "eq"
        },
        "max_score" : 1.0,
        "hits" : [
          {
            "_index" : "opensearch_dashboards_sample_data_ecommerce",
            "_id" : "efnhBXsBgv2Zxgu9ap7e",
            "_score" : 1.0,
            "_source" : {
              "category" : [
                "Women's Clothing"
              ],
              "currency" : "EUR",
              "customer_first_name" : "Gwen",
              "customer_full_name" : "Gwen Dennis",
              "customer_gender" : "FEMALE",
              "customer_id" : 26,
              "customer_last_name" : "Dennis",
              "customer_phone" : "",
              "day_of_week" : "Tuesday",
              "day_of_week_i" : 1,
              "email" : "gwen@dennis-family.zzz",
              "manufacturer" : [
                "Tigress Enterprises",
                "Gnomehouse mom"
              ],
              "order_date" : "2021-08-10T16:24:58+00:00",
              "order_id" : 576942,
              "products" : [
                {
                  "base_price" : 32.99,
                  "discount_percentage" : 0,
                  "quantity" : 1,
                  "manufacturer" : "Tigress Enterprises",
                  "tax_amount" : 0,
                  "product_id" : 22182,
                  "category" : "Women's Clothing",
                  "sku" : "ZO0036600366",
                  "taxless_price" : 32.99,
                  "unit_discount_amount" : 0,
                  "min_price" : 14.85,
                  "_id" : "sold_product_576942_22182",
                  "discount_amount" : 0,
                  "created_on" : "2016-12-20T16:24:58+00:00",
                  "product_name" : "Jersey dress - black/red",
                  "price" : 32.99,
                  "taxful_price" : 32.99,
                  "base_unit_price" : 32.99
                },
                {
                  "base_price" : 28.99,
                  "discount_percentage" : 0,
                  "quantity" : 1,
                  "manufacturer" : "Gnomehouse mom",
                  "tax_amount" : 0,
                  "product_id" : 14230,
                  "category" : "Women's Clothing",
                  "sku" : "ZO0234902349",
                  "taxless_price" : 28.99,
                  "unit_discount_amount" : 0,
                  "min_price" : 13.05,
                  "_id" : "sold_product_576942_14230",
                  "discount_amount" : 0,
                  "created_on" : "2016-12-20T16:24:58+00:00",
                  "product_name" : "Blouse - june bug",
                  "price" : 28.99,
                  "taxful_price" : 28.99,
                  "base_unit_price" : 28.99
                }
              ],
              "sku" : [
                "ZO0036600366",
                "ZO0234902349"
              ],
              "taxful_total_price" : 61.98,
              "taxless_total_price" : 61.98,
              "total_quantity" : 2,
              "total_unique_products" : 2,
              "type" : "order",
              "user" : "gwen",
              "geoip" : {
                "country_iso_code" : "US",
                "location" : {
                  "lon" : -118.2,
                  "lat" : 34.1
                },
                "region_name" : "California",
                "continent_name" : "North America",
                "city_name" : "Los Angeles"
              },
              "event" : {
                "dataset" : "sample_ecommerce"
              }
            }
          },
         ...
        ]
      },
      "status" : 200
    }
  ]
}
```

## 回應本文欄位

下表列出最上層的回應本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `took` | 整數 | OpenSearch 處理請求中所有搜尋所花費的總時間，以毫秒為單位。 |
| `responses` | 陣列 | 搜尋回應物件的陣列，傳回順序與請求中對應搜尋的順序相同。如果某個搜尋完全失敗，該搜尋的陣列項目會包含一個 `error` 物件和一個 `status` 狀態碼，而非一般的搜尋回應。 |

下表列出 `responses` 陣列中每個項目內的欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `took` | 整數 | OpenSearch 處理個別搜尋所花費的時間，以毫秒為單位。 |
| `timed_out` | 布林值 | 搜尋是否在完成前逾時。 |
| `_shards` | 物件 | 搜尋所涉及分片數量的相關資訊，包括 `total`、`successful`、`skipped` 和 `failed` 的計數。 |
| `hits` | 物件 | 搜尋結果，包括 `total` 命中數、`max_score`，以及相符 `hits` 的陣列。 |
| `status` | 整數 | 個別搜尋結果的 HTTP 狀態碼。值為 `200` 表示成功。 |

## 部分回應

如果有一或多個分片在執行期間失敗，多重搜尋 API 仍會傳回成功分片的結果。`responses` 陣列中的每個個別搜尋回應都包含一個 `_shards` 物件，其中會回報成功與失敗的分片數量，讓您可以判斷結果是否完整。

## 必要權限

如果您使用 Security 外掛程式，請確認您具有適當的權限：`indices:data/read/msearch`。
