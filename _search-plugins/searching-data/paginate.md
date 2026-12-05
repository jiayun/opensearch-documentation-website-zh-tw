---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "分頁顯示結果"
parent: Customizing search results
nav_order: 10
redirect_from:
  - /opensearch/search/paginate/
---

# 分頁顯示結果

您可以使用下列方法在 OpenSearch 中將搜尋結果分頁：

- [`from` 和 `size` 參數](#the-from-and-size-parameters)
- [捲動搜尋](#scroll-search)操作
- [`search_after` 參數](#the-search_after-parameter)
- [搭配 `search_after` 使用時間點](#point-in-time-with-search_after)

## `from` 和 `size` 參數

`from` 和 `size` 參數會一次傳回一頁結果。

`from` 參數是您要開始顯示結果的文件編號。`size` 參數是您要顯示的結果數量。兩者搭配使用，可讓您傳回搜尋結果的子集。

例如，如果 `size` 的值為 10，且 `from` 的值為 0，您會看到前 10 筆結果。如果將 `from` 的值改為 10，您會看到接下來的 10 筆結果（因為結果從零開始編號）。因此，如果您想從第 11 筆結果開始查看，`from` 必須為 10。

```json
GET shakespeare/_search
{
  "from": 0,
  "size": 10,
  "query": {
    "match": {
      "play_name": "Hamlet"
    }
  }
}
```
{% include copy-curl.html %}

使用下列公式，根據頁碼計算 `from` 參數：

```
from = size * (page_number - 1)
```

每次使用者選擇結果的下一頁時，您的應用程式都需要以遞增後的 `from` 值執行相同的搜尋查詢。

您也可以在搜尋 URI 中指定 `from` 和 `size` 參數：

```json
GET shakespeare/_search?from=0&size=10
```
{% include copy-curl.html %}

如果您未指定 `size`，搜尋會傳回 10 筆命中結果。如果您只指定 `size` 參數，`from` 參數預設為 0。

查詢結果中較深的頁面成本很高。若要從 `from` 開始傳回結果，每個分片都必須找出並排序其前 `from` + `size` 筆結果，然後協調節點必須合併並排序所有分片的結果。因此，記憶體用量與延遲會隨著 `from` 的值增加。為了保護叢集，OpenSearch 會拒絕 `from` + `size` 超過 `index.max_result_window` 索引設定的請求。預設值為 `10000`。若要瀏覽更多結果，請使用 [`search_after`](#the-search_after-parameter) 或[捲動](#scroll-search)。

如果多份文件具有相同的排序值（例如相同的相關性分數），它們在不同請求之間的順序可能不同。這是因為請求可能由不同的分片複本處理，而這些複本以不同的內部順序儲存文件。如此一來，某份文件可能同時出現在兩個頁面上，或完全不出現。若要維持穩定的順序，請新增一個每份文件都具有唯一值的欄位作為最後一個排序欄位，或使用 [`preference`]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search/#the-preference-query-parameter) 參數並搭配使用者工作階段 ID 等值，將同一使用者的所有請求傳送至相同的分片複本。

`from` 和 `size` 參數是無狀態的，因此結果會根據最新可用的資料。
這可能導致分頁不一致。
例如，假設使用者停留在結果的第一頁，然後瀏覽至第二頁。在此期間，有一份與使用者搜尋相關的新文件被編製索引，並出現在第一頁。在此情況下，第一頁的最後一筆結果會被推到第二頁，使用者會看到重複的結果（也就是第一頁和第二頁都顯示該筆最後結果）。

若要一致地分頁，請使用[搭配 `search_after` 的時間點](#point-in-time-with-search_after)。時間點 (Point in Time，PIT) 會在指定期間內保持搜尋脈絡開啟，因此在這段期間內資料的變更不會影響結果。

## 捲動搜尋

`from` 和 `size` 參數無法傳回超過 `index.max_result_window` 限制（預設為 10,000）的結果。若要擷取更大的結果集，例如匯出所有符合查詢的文件，或在批次作業中處理這些文件，請使用 `scroll` 操作。`scroll` 操作可以傳回任意數量的結果。

若要使用捲動操作，請在搜尋請求中新增 `scroll` 查詢參數。`scroll` 參數指定 OpenSearch 保持搜尋脈絡開啟的時間長度。此期間必須足以處理單一批次的結果。

若要設定每個批次要傳回的結果數量，請使用 `size` 參數：

```json
GET shakespeare/_search?scroll=10m
{
  "size": 10000
}
```

OpenSearch 會快取結果並傳回捲動 ID，您可以使用該 ID 分批存取結果：

```json
"_scroll_id" : "DXF1ZXJ5QW5kRmV0Y2gBAAAAAAAAAAUWdmpUZDhnRFBUcWFtV21nMmFwUGJEQQ=="
```

將此捲動 ID 傳遞給 `scroll` 操作，以取得下一批結果。請勿在路徑中包含索引名稱：捲動 ID 已識別初始搜尋的索引，且 OpenSearch 會拒絕傳送至 `<index>/_search/scroll` 的請求：

```json
GET _search/scroll
{
  "scroll": "10m",
  "scroll_id": "DXF1ZXJ5QW5kRmV0Y2gBAAAAAAAAAAUWdmpUZDhnRFBUcWFtV21nMmFwUGJEQQ=="
}
```

使用此捲動 ID，只要搜尋脈絡仍處於開啟狀態，您就能以每批 10,000 筆的方式取得結果。通常捲動 ID 在請求之間不會變更，但它*可能*變更，因此請務必一律使用最新的捲動 ID。如果您未在設定的搜尋脈絡期間內傳送下一個捲動請求，`scroll` 操作就不會傳回任何結果。

持續傳送捲動請求，直到回應包含空的 `hits.hits` 陣列為止，這表示所有結果都已傳回。如果初始搜尋請求包含彙總，彙總只會在第一個回應中傳回。

每個捲動請求都會將搜尋脈絡的到期時間重設為該請求中指定的 `scroll` 值，因此該值只需涵蓋處理一個批次所需的時間。如果捲動請求不包含 `scroll` 值，OpenSearch 會傳回該批次，然後關閉搜尋脈絡。`scroll` 值不得超過 `search.max_keep_alive` 叢集設定。預設值為 `24h`。

如果您需要所有符合的文件且不在意其順序，請依 `_doc` 排序。這是捲動時最有效率的排序方式：

```json
GET shakespeare/_search?scroll=10m
{
  "size": 10000,
  "sort": ["_doc"]
}
```
{% include copy-curl.html %}

若要更快擷取大型結果集，請使用切片捲動 (sliced scroll)。切片會將一個捲動拆分為數個獨立的捲動，稱為「_切片_」(slices)，您可以平行處理這些切片。在每個請求中，將 `slice.max` 設定為切片總數，並將 `slice.id` 設定為該請求要擷取的切片，範圍從 `0` 到 `max` 減 1。下列請求會擷取兩個切片中的第一個：

```json
GET shakespeare/_search?scroll=10m
{
  "slice": {
    "id": 0,
    "max": 2
  },
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

若要擷取第二個切片，請傳送相同的請求，並將 `id` 設定為 `1`：

```json
GET shakespeare/_search?scroll=10m
{
  "slice": {
    "id": 1,
    "max": 2
  },
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

每個請求都會傳回各自的捲動 ID，您可以使用該 ID 逐頁瀏覽該切片。所有切片合計包含與未切片捲動相同的文件，且每份文件都只屬於一個切片。在 `shakespeare` 索引中，兩個切片分別包含 111,396 份文件中的 55,635 份和 55,761 份。

依預設，OpenSearch 會先依分片將文件指派給切片，然後在每個分片內依文件 `_id` 的雜湊值指派。如果您請求的切片數多於分片數，每個切片的最初幾個請求會很慢，且會使用與分片中文件數量成正比的記憶體，直到 OpenSearch 快取切片篩選器為止。請限制您平行查詢的切片數量。

為避免此成本，您可以在 `slice.field` 中指定另一個欄位，依據該欄位的 doc values 將文件指派給切片。該欄位必須符合下列需求：

- 該欄位必須是已啟用 [doc values]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/doc-values/) 的數值欄位。OpenSearch 會拒絕以 `keyword`、`text` 或其他非數值欄位，或以停用 doc values 的欄位進行切片的請求。
- 每份文件都必須只包含一個值。若文件的該欄位包含多個值，該文件可能會在多個切片中傳回。
- 文件編製索引後，該值不得變更，如此每份文件在捲動期間都會留在同一個切片中。
- 該欄位應具有許多不同的值，讓文件平均分配到各個切片。例如，在只會新增文件的索引中，時間戳記是不錯的選擇。

下列請求會根據 `line_id` 欄位將結果拆分為兩個切片：

```json
GET shakespeare/_search?scroll=10m
{
  "slice": {
    "field": "line_id",
    "id": 0,
    "max": 2
  },
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

您也可以使用相同的 `slice` 物件，對[時間點]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/) (PIT) 搜尋進行切片。若搜尋既未使用捲動也未使用 PIT，OpenSearch 會拒絕其中的 `slice`。

切片數量上限由捲動的 `index.max_slices_per_scroll` 索引設定和 PIT 搜尋的 `index.max_slices_per_pit` 索引設定控制。兩項設定的預設值皆為 `1024`。OpenSearch 會拒絕 `slice.max` 值超過上限的請求。如需詳細資訊，請參閱[索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/)。

完成捲動後請關閉搜尋脈絡，因為它在逾時之前會持續耗用運算資源：

```json
DELETE _search/scroll/DXF1ZXJ5QW5kRmV0Y2gBAAAAAAAAAAcWdmpUZDhnRFBUcWFtV21nMmFwUGJEQQ==
```

回應包含已關閉的搜尋脈絡數量：

```json
{
  "succeeded": true,
  "num_freed": 1
}
```

若要一次關閉多個捲動搜尋脈絡，請在請求本文中以陣列指定其 ID：

```json
DELETE _search/scroll
{
  "scroll_id": [
    "<scroll_id_1>",
    "<scroll_id_2>"
  ]
}
```

您也可以在 `scroll_id` 欄位中指定單一 ID，或在請求路徑中提供以逗號分隔的 ID 清單，例如 `DELETE _search/scroll/<scroll_id_1>,<scroll_id_2>`。

使用下列請求關閉叢集中所有開啟的捲動搜尋脈絡，包括其他使用者和應用程式開啟的捲動搜尋脈絡：

```json
DELETE _search/scroll/_all
```

`scroll` 操作對應特定的時間戳記。它不會將該時間戳記之後新增的文件視為可能的結果。

開啟的搜尋脈絡會持續耗用資源，直到關閉或到期為止。捲動開啟期間，OpenSearch 無法刪除已合併至新分段的舊分段，因為捲動仍在讀取它們。這會使用更多磁碟空間和檔案控制碼。在持續接收更新或刪除的索引上，開啟的捲動也會使用更多堆積記憶體。每個節點最多允許 `search.max_open_scroll_context` 個開啟的捲動搜尋脈絡。預設值為 `500`。若要檢查開啟的捲動搜尋脈絡數量，請使用 Nodes Stats API 並查看 `scroll_current` 值：

```json
GET _nodes/stats/indices/search
```
{% include copy-curl.html %}

由於此成本，請勿將 `scroll` 操作用於頻繁的使用者查詢。對於面向使用者的分頁，請將 `sort` 參數與 `search_after` 參數搭配使用。如果使用者必須在各頁面間看到一致的結果，請將 `search_after` 與[時間點](#point-in-time-with-search_after) (PIT) 結合使用。PIT 也會保持搜尋脈絡開啟，因此請將其 `keep_alive` 設定為您的應用程式所需的最短期間，並在不再需要 PIT 時將其刪除。

## `search_after` 參數

`search_after` 參數提供即時游標，使用上一頁的結果來取得下一頁的結果。`search_after` 參數不會讓搜尋脈絡保持開啟，因此您可以將其用於面向使用者的分頁。只有在套用排序時，您才能使用 `search_after`。

例如，下列查詢會依台詞編號，再依行 ID，排序劇作「Hamlet」中的所有行，並擷取前三筆結果：

```json
GET shakespeare/_search
{
  "size": 3,
  "query": {
    "match": {
      "play_name": "Hamlet"
    }
  },
  "sort": [
    { "speech_number": "asc" },
    { "line_id": "asc" }
  ]
}
```
{% include copy-curl.html %}

回應中包含每份文件的 `sort` 值陣列：

```json
{
  "took" : 7,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 4244,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "shakespeare",
        "_id" : "32435",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 32436,
          "play_name" : "Hamlet",
          "speech_number" : 1,
          "line_number" : "1.1.1",
          "speaker" : "BERNARDO",
          "text_entry" : "Whos there?"
        },
        "sort" : [
          1,
          32436
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "32634",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 32635,
          "play_name" : "Hamlet",
          "speech_number" : 1,
          "line_number" : "1.2.1",
          "speaker" : "KING CLAUDIUS",
          "text_entry" : "Though yet of Hamlet our dear brothers death"
        },
        "sort" : [
          1,
          32635
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "32635",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 32636,
          "play_name" : "Hamlet",
          "speech_number" : 1,
          "line_number" : "1.2.2",
          "speaker" : "KING CLAUDIUS",
          "text_entry" : "The memory be green, and that it us befitted"
        },
        "sort" : [
          1,
          32636
        ]
      }
    ]
  }
}
```

您可以使用最後一筆結果的 `sort` 值，透過 `search_after` 參數擷取下一筆結果：

```json
GET shakespeare/_search
{
  "size": 10,
  "query": {
    "match": {
      "play_name": "Hamlet"
    }
  },
  "search_after": [1, 32636],
  "sort": [
    { "speech_number": "asc" },
    { "line_id": "asc" }
  ]
}
```
{% include copy-curl.html %}

與 `scroll` 操作不同，`search_after` 參數是無狀態的，因此文件順序可能會因為文件被編製索引或刪除而改變。由於每個請求都依賴上一頁的 `sort` 值，`search_after` 一次只能往前移動一頁。您無法使用它跳到任意頁面。

使用 `search_after` 時，`from` 參數必須為 `0` 或省略。OpenSearch 會拒絕指定任何其他值的請求。

請將每份文件都具有唯一值的欄位，作為 `sort` 陣列中的最後一個欄位。此欄位可作為「_決勝欄位_」（tiebreaker）：若沒有此欄位，所有其他排序欄位值都相同的文件將沒有明確的順序，分頁時可能會略過或重複這些文件。在上述範例中，`line_id` 對每一行而言都是唯一的，因此可作為 `speech_number` 相同之文件的決勝欄位。

請避免使用 `_id` 欄位作為決勝欄位。`_id` 欄位沒有 doc values，因此對其排序會將所有文件 ID 載入記憶體。此外，它只在單一索引內具有唯一性，因此無法為來自不同索引的文件決定順序。建議您在將文件編製索引時，透過您的應用程式或使用 [`set` 匯入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/set/)，將文件 ID 複製到 `keyword` 欄位，並依該欄位排序。如果您使用時間點（Point in Time）進行分頁，則可以使用 `_shard_doc` 欄位作為決勝欄位。如需詳細資訊，請參閱[使用 `_shard_doc` 作為決勝欄位]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/#using-_shard_doc-as-a-tiebreaker)。

## 搭配 `search_after` 的時間點

搭配 `search_after` 的 PIT 是 OpenSearch 中建議使用的分頁方法，特別適用於深度分頁。PIT 作用於凍結在特定時間點的資料集，且不受限於查詢，因此所有頁面彼此之間都會保持一致。如需詳細資訊，請參閱[時間點]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/)。