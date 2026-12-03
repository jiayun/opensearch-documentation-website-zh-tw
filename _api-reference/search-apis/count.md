---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "計數"
parent: Search APIs
nav_order: 35
redirect_from:
 - /opensearch/rest-api/count/
 - /api-reference/count/
---

# Count API
**1.0 版推出**
{: .label .label-purple }

Count API 會傳回符合查詢的文件數量。您可以使用它來擷取索引、資料串流或叢集的文件數量。常見使用案例包括：

- 擷取索引或資料串流中的文件總數，而無需擷取實際文件。
- 計算符合特定條件的文件數量，以驗證資料是否已正確編製索引。
- 追蹤不同時段的文件數量，以監控資料隨時間的成長。
- 在執行耗費資源的搜尋作業之前，先擷取符合的文件數量，以驗證查詢結果。

當您只需要文件數量時，Count API 比使用搭配 `size: 0` 的 Search API 更有效率，因為它專為計數作業最佳化。為了提升效能，OpenSearch 會將計數查詢平行分散到所有分片。每個分片會使用其中一個可用副本來處理請求，因此可隨副本數量增加而水平擴展。

或者，您也可以使用 [CAT Indices API]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-indices/) 或 [CAT Count API]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-count/) 來擷取每個索引或資料串流中的文件數量。
{: .note }

<!-- spec_insert_start
api: count
component: endpoints
-->
## 端點
```json
GET  /_count
POST /_count
GET  /{index}/_count
POST /{index}/_count
```
<!-- spec_insert_end -->

<!-- spec_insert_start
api: count
component: path_parameters
-->
## 路徑參數

下表列出可用的路徑參數。所有路徑參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `index` | 清單或字串 | 以逗號分隔的資料串流、索引及別名清單，用於指定搜尋目標。支援萬用字元（`*`）。若要搜尋所有資料串流和索引，請省略此參數，或使用 `*` 或 `_all`。 |

<!-- spec_insert_end -->

<!-- spec_insert_start
api: count
component: query_parameters
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設值 |
| :--- | :--- | :--- | :--- |
| `allow_no_indices` | 布林值 | 若為 `false`，當任何萬用字元運算式、索引別名或 `_all` 值僅指向遺失或已關閉的索引時，請求會傳回錯誤。即使請求也指向其他開啟的索引，此行為仍然適用。 | N/A |
| `analyze_wildcard` | 布林值 | 若為 `true`，則會分析萬用字元查詢和前綴查詢。此參數僅能在指定 `q` 查詢字串參數時使用。 | `false` |
| `analyzer` | 字串 | 用於查詢字串的分析器。此參數僅能在指定 `q` 查詢字串參數時使用。 | N/A |
| `default_operator` | 字串 | 查詢字串查詢的預設運算子：`AND` 或 `OR`。此參數僅能在指定 `q` 查詢字串參數時使用。<br> 有效值為：`and`、`AND`、`or` 和 `OR`。 | N/A |
| `df` | 字串 | 當查詢字串中未指定欄位前綴時，作為預設值使用的欄位。此參數僅能在指定 `q` 查詢字串參數時使用。 | N/A |
| `expand_wildcards` | 清單或字串 | 指定萬用字元運算式可比對的索引類型。支援以逗號分隔的值。<br> 有效值為：<br> - `all`：比對任何索引，包括隱藏索引。<br> - `closed`：比對已關閉的非隱藏索引。<br> - `hidden`：比對隱藏索引。必須與 `open`、`closed` 或兩者合併使用。<br> - `none`：不接受萬用字元運算式。<br> - `open`：比對開啟的非隱藏索引。 | N/A |
| `ignore_throttled` | 布林值 | 若為 `true`，則凍結的具體索引、展開索引或別名索引會被忽略。 | N/A |
| `ignore_unavailable` | 布林值 | 若為 `false`，當請求指向遺失或已關閉的索引時會傳回錯誤。 | N/A |
| `lenient` | 布林值 | 若為 `true`，則會忽略查詢字串中以格式為基礎的查詢失敗（例如將文字提供給數值欄位）。 | N/A |
| `min_score` | 浮點數 | 設定文件必須具備的最低 `_score` 值，才能納入結果中。 | N/A |
| `preference` | 字串 | 指定應在哪個節點或分片上執行作業。預設為隨機。 | `random` |
| `q` | 字串 | 使用 Lucene 查詢字串語法的查詢。 | N/A |
| `routing` | 清單或字串 | 用於將作業路由至特定分片的自訂值。 | N/A |
| `terminate_after` | 整數 | 每個分片要收集的最大文件數量。若查詢達到此限制，OpenSearch 會提前終止查詢。OpenSearch 會在排序之前收集文件。 | N/A |

<!-- spec_insert_end -->

## 請求本文欄位

請求本文為選用。您可以使用它，透過以 Query DSL 定義的查詢來限制結果。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`query` | 物件 | 用於篩選文件的查詢。若未指定，則會使用 `match_all` 查詢來計算目標中的所有文件。如需 OpenSearch 查詢的詳細資訊，請參閱 [Query DSL]({{site.url}}{{site.baseurl}}/query-dsl/)。

## 範例：計算叢集中的所有文件

下列範例請求會傳回整個叢集中所有文件的總數：

<!-- spec_insert_start
component: example_code
rest: GET /_count
-->
{% capture step1_rest %}
GET /_count
{% endcapture %}

{% capture step1_python %}

response = client.count()
{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：計算多個索引中的所有文件

下列範例請求會傳回 `movies` 和 `tv_shows` 索引中所有文件的總數：

<!-- spec_insert_start
component: example_code
rest: GET /movies,tv_shows/_count
-->
{% capture step1_rest %}
GET /movies,tv_shows/_count
{% endcapture %}

{% capture step1_python %}


response = client.count(
  index = "movies,tv_shows"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：計算符合查詢的文件

下列範例請求會計算 `movies` 索引中 `genre` 欄位為 `drama` 的文件數量：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_count
body: |
{
  "query": {
    "term": {
      "genre": "drama"
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_count
{
  "query": {
    "term": {
      "genre": "drama"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.count(
  index = "movies",
  body =   {
    "query": {
      "term": {
        "genre": "drama"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：使用查詢字串計算文件

下列範例請求使用 `q` 查詢參數，計算 `genre` 欄位為 `drama` 的文件數量：

<!-- spec_insert_start
component: example_code
rest: GET /movies/_count?q=genre:drama
-->
{% capture step1_rest %}
GET /movies/_count?q=genre:drama
{% endcapture %}

{% capture step1_python %}


response = client.count(
  index = "movies",
  params = { "q": "genre:drama" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：提前終止計數

下列範例請求使用 `terminate_after` 參數，在找到三份符合的文件後停止計數：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_count?terminate_after=3
body: |
{
  "query": {
    "match_all": {}
  }
}
-->
{% capture step1_rest %}
POST /movies/_count?terminate_after=3
{
  "query": {
    "match_all": {}
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.count(
  index = "movies",
  params = { "terminate_after": "3" },
  body =   {
    "query": {
      "match_all": {}
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

下列範例回應顯示文件數量和分片資訊：

```json
{
  "count" : 7,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  }
}
```

使用 `terminate_after` 參數時，回應會包含 `terminated_early` 欄位：

```json
{
  "terminated_early" : true,
  "count" : 7,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  }
}
```

在此回應中，`count` 大於 `terminate_after` 值。對於 `match_all` 和 `term` 等查詢，OpenSearch 可以從索引統計資料取得符合的文件數量，而無需收集每份文件，因此即使 `terminated_early` 為 `true`，計數仍然準確。

## 回應本文欄位

Count API 回應包含下列欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`count` | 整數 | 符合查詢的文件總數。若未提供查詢，則代表指定目標中的所有文件。
`_shards` | 物件 | 包含計數作業所涉及分片的相關資訊。
`_shards.total` | 整數 | 計數作業所查詢的分片總數。
`_shards.successful` | 整數 | 成功執行計數作業的分片數量。
`_shards.skipped` | 整數 | 計數作業期間略過的分片數量。若分片不包含任何符合查詢的文件，則可能會被略過。
`_shards.failed` | 整數 | 執行計數作業失敗的分片數量。若此值大於 0，請檢查叢集健康狀態和分片配置。
`terminated_early` | 布林值 | 僅在使用 `terminate_after` 查詢參數時出現。若為 `true`，表示計數作業在計算完所有符合的文件之前就已終止。

## 必要權限

如果您使用 Security 外掛程式，請確認您具有適當的權限：`indices:data/read/search`。
