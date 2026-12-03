---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "依查詢刪除"
parent: Document APIs
nav_order: 50
redirect_from:
 - /opensearch/rest-api/document-apis/delete-by-query/
---

# 依查詢刪除 API
**於 1.0 版推出**
{: .label .label-purple}

依查詢刪除 API 會從索引中移除所有符合指定查詢的文件。此 API 不需逐一刪除文件，而是讓您根據搜尋條件，在單一請求中刪除多份文件。

您可以在下列情境中使用此 API：

- 根據日期範圍或其他條件，從時間序列索引中移除過時的資料。
- 清除符合特定模式的測試資料或無效文件。
- 刪除超過特定時間的文件，以實作資料保留政策。
- 刪除包含敏感資訊的文件。

當您提交依查詢刪除請求時，OpenSearch 會在作業開始時建立索引的捲動搜尋脈絡 (scroll context)，並使用內部版本控制（序號與主要分片任期）刪除相符的文件。此作業會依序執行多個搜尋請求以找出所有相符的文件，接著針對每個批次執行大量刪除請求。如果文件在建立快照之後、刪除作業處理該文件之前發生變更，就會產生版本衝突，且該文件的刪除會失敗，除非您將 `conflicts` 參數設為 `proceed`。即使批次中後續的作業失敗，已成功刪除的文件也不會回復。

OpenSearch 會以指數退避方式重試被拒絕的搜尋或大量請求，最多 11 次。如果達到重試次數上限，作業會停止，並在回應中傳回所有失敗的請求。

**注意：** OpenSearch 無法使用此 API 刪除版本為 `0` 的文件。內部版本控制系統要求版本號碼必須大於 0，才能正確追蹤和處理刪除作業。
{: .note}

<!-- spec_insert_start
api: delete_by_query
component: endpoints
-->
## 端點
```json
POST /{index}/_delete_by_query
```
<!-- spec_insert_end -->

<!-- spec_insert_start
api: delete_by_query
component: path_parameters
-->
## 路徑參數

下表列出可用的路徑參數。

| 參數 | 必要 | 資料類型 | 說明 |
| :--- | :--- | :--- | :--- |
| `index` | **必要** | 清單或字串 | 以逗號分隔的要搜尋的資料串流、索引和別名清單。支援萬用字元（`*`）。若要搜尋所有資料串流或索引，請省略此參數，或使用 `*` 或 `_all`。 |

<!-- spec_insert_end -->

<!-- spec_insert_start
api: delete_by_query
component: query_parameters
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設值 |
| :--- | :--- | :--- | :--- |
| `_source` | 布林值或清單或字串 | 設為 `true` 或 `false` 以決定是否傳回 `_source` 欄位，或指定要傳回的欄位清單。 | N/A |
| `_source_excludes` | 清單 | 要從傳回的 `_source` 欄位中排除的欄位清單。 | N/A |
| `_source_includes` | 清單 | 要從 `_source` 欄位中擷取並傳回的欄位清單。 | N/A |
| `allow_no_indices` | 布林值 | 若為 `false`，當任何萬用字元運算式、索引別名或 `_all` 值僅指向遺失或已關閉的索引時，請求會傳回錯誤。即使請求也指向其他開啟的索引，此行為仍然適用。例如，若有索引以 `foo` 開頭，但沒有索引以 `bar` 開頭，則指向 `foo*,bar*` 的請求會傳回錯誤。 | N/A |
| `analyze_wildcard` | 布林值 | 若為 `true`，則會分析萬用字元查詢和前綴查詢。 | `false` |
| `analyzer` | 字串 | 用於查詢字串的分析器。 | N/A |
| `conflicts` | 字串 | 依查詢刪除遇到版本衝突時的處理方式：`abort` 或 `proceed`。<br> 有效值為：<br> - `abort`：發生版本衝突時中止作業。<br> - `proceed`：發生版本衝突時繼續執行作業。 | N/A |
| `default_operator` | 字串 | 查詢字串查詢的預設運算子：`AND` 或 `OR`。<br> 有效值為：`and`、`AND`、`or` 和 `OR`。 | N/A |
| `df` | 字串 | 當查詢字串中未提供欄位前綴時，作為預設使用的欄位。 | N/A |
| `expand_wildcards` | 清單或字串 | 萬用字元模式可比對的索引類型。如果請求可以指向資料串流，此引數會決定萬用字元運算式是否比對隱藏的資料串流。支援以逗號分隔的值，例如 `open,hidden`。有效值為：`all`、`open`、`closed`、`hidden`、`none`。<br> 有效值為：<br> - `all`：比對任何索引，包括隱藏索引。<br> - `closed`：比對已關閉的非隱藏索引。<br> - `hidden`：比對隱藏索引。必須與 `open`、`closed` 或兩者合併使用。<br> - `none`：不接受萬用字元運算式。<br> - `open`：比對開啟的非隱藏索引。 | N/A |
| `from` | 整數 | 起始位移。 | `0` |
| `ignore_unavailable` | 布林值 | 若為 `false`，當請求指向遺失或已關閉的索引時，會傳回錯誤。 | N/A |
| `lenient` | 布林值 | 若為 `true`，將忽略查詢字串中因格式而導致的查詢失敗（例如對數值欄位提供文字）。 | N/A |
| `max_docs` | 整數 | 要處理的文件數上限。預設為所有文件。 | N/A |
| `preference` | 字串 | 指定執行作業的節點或分片。預設為隨機。 | `random` |
| `q` | 字串 | 使用 Lucene 查詢字串語法的查詢。 | N/A |
| `refresh` | 布林值或字串 | 若為 `true`，OpenSearch 會在請求完成後重新整理依查詢刪除所涉及的所有分片。<br> 有效值為：<br> - `false`：不重新整理受影響的分片。<br> - `true`：立即重新整理受影響的分片。<br> - `wait_for`：等待變更可見後再回覆。 | N/A |
| `request_cache` | 布林值 | 若為 `true`，此請求會使用請求快取。預設為索引層級的設定。 | N/A |
| `requests_per_second` | 浮點數 | 此請求的節流值，以每秒子請求數表示。 | `0` |
| `routing` | 清單或字串 | 用於將作業路由至特定分片的自訂值。 | N/A |
| `scroll` | 字串 | 為捲動保留搜尋脈絡的時間長度。 | N/A |
| `scroll_size` | 整數 | 驅動此作業的捲動請求大小。 | `100` |
| `search_timeout` | 字串 | 每個搜尋請求的明確逾時時間。預設為不設逾時。 | N/A |
| `search_type` | 字串 | 搜尋作業的類型。可用選項：`query_then_fetch`、`dfs_query_then_fetch`。<br> 有效值為：<br> - `dfs_query_then_fetch`：使用所有分片的全域詞彙頻率與文件頻率為文件評分。通常速度較慢，但較準確。<br> - `query_then_fetch`：使用該分片的本機詞彙頻率與文件頻率為文件評分。通常速度較快，但準確度較低。 | N/A |
| `size` | 整數 | 已棄用，請改用 `max_docs`。 | N/A |
| `slices` | 整數或字串 | 此工作應分割成的切片數量。<br> 有效值為：<br> - `auto`：自動決定切片數量。 | N/A |
| `sort` | 清單 | 以逗號分隔的 <field>:<direction> 配對清單。 | N/A |
| `stats` | 清單 | 請求的特定 `tag`，用於記錄與統計目的。 | N/A |
| `terminate_after` | 整數 | 每個分片要收集的文件數上限。如果查詢達到此限制，OpenSearch 會提早終止查詢。OpenSearch 會在排序之前收集文件。請謹慎使用。OpenSearch 會將此參數套用至處理請求的每個分片。可能的話，請讓 OpenSearch 自動執行提早終止。若請求指向的資料串流在多個資料層之間擁有後端索引，請避免指定此參數。 | N/A |
| `timeout` | 字串 | 每個刪除請求等待作用中分片的時間長度。 | N/A |
| `version` | 布林值 | 若為 `true`，會在命中結果中傳回文件版本。 | N/A |
| `wait_for_active_shards` | 整數或字串或 NULL 或字串 | 繼續執行作業前必須處於作用中狀態的分片複本數量。可設為 all，或任何不超過索引中分片總數的正整數（`number_of_replicas+1`）。<br> 有效值為：<br> - `all`：等待所有分片皆處於作用中狀態。 | N/A |
| `wait_for_completion` | 布林值 | 若為 `true`，請求會封鎖，直到作業完成為止。 | `true` |

<!-- spec_insert_end -->


## 請求本文欄位

除非您使用 `q` 查詢參數提供查詢，否則請求本文必須包含一個查詢，用於指定要刪除的文件。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`query` | 物件 | 用於選取要刪除之文件的查詢。除非已指定 `q` 查詢參數，否則為必要。若要刪除目標索引中的所有文件，請使用 `match_all` 查詢。如需查詢類型的詳細資訊，請參閱 [Query DSL]({{site.url}}{{site.baseurl}}/query-dsl/)。
`slice` | 物件 | 手動指定切片 ID 與最大切片數，以進行平行處理。包含 `id`（整數，切片編號）與 `max`（整數，切片總數）。選用。
`max_docs` | 整數 | 要處理的最大文件數。選用。

## 重新整理分片

指定 `refresh` 參數會在請求完成後，重新整理依查詢刪除操作所涉及的所有分片。此行為與 Delete Document API 的 `refresh` 參數不同，後者只會重新整理接收刪除請求的分片。Delete by Query API 不支援將 `refresh` 參數設為 `wait_for` 值。

## 以非同步方式執行依查詢刪除

若要以非同步方式執行依查詢刪除操作，請將 `wait_for_completion` 查詢參數設為 `false`。OpenSearch 會執行預檢、啟動請求，並傳回一個工作 ID，您可以使用此 ID 監控進度或取消操作。以非同步方式執行時，OpenSearch 會將工作記錄以文件形式儲存在 `.tasks` 索引中。工作完成後，請使用 [Delete Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/delete-task/) 刪除工作記錄，讓 OpenSearch 能夠回收空間。

## 等待作用中的分片

`wait_for_active_shards` 參數控制在處理請求前，必須有多少個分片複本處於作用中狀態。`timeout` 參數控制每個寫入請求等待無法使用的分片變為可用的時間長度。這些參數的運作方式與 Bulk API 中相同。由於 Delete by Query 使用捲動搜尋，您可以指定 `scroll` 參數，以控制搜尋脈絡保持作用中的時間長度。預設的捲動時間為 5 分鐘。

## 節流刪除請求

若要控制依查詢刪除發出批次刪除操作的速率，請將 `requests_per_second` 設為任意正十進位數。這會在每個批次中加入等待時間以節流速率。將 `requests_per_second` 設為 `-1` 即可停用節流。

節流會在批次之間使用等待時間，讓內部捲動請求可獲得已將請求填補時間納入考量的逾時。填補時間是批次大小除以 `requests_per_second` 的結果與寫入所花費時間之間的差值。預設批次大小為 1,000，因此若 `requests_per_second` 設為 500：

```
target_time = 1,000 / 500 per second = 2 seconds
wait_time = target_time - write_time = 2 seconds - 0.5 seconds = 1.5 seconds
```

由於每個批次都會以單一大量請求發出，較大的批次大小會導致 OpenSearch 建立許多請求，然後在開始下一個批次前等待。這會造成不均勻的處理模式，即一段高度活動期之後接著閒置等待。

## 切片以進行平行處理

您可以使用切片，在多個執行緒之間平行執行刪除操作。此方法會將刪除操作分成多個獨立的部分，以提升大規模刪除的效能。

將 `slices` 設為 `auto` 可讓 OpenSearch 為大多數索引選擇合理的數量。使用自動切片或手動調整時，請考量以下因素：

- 當切片數與分片數相符時，查詢效能最佳。但對於具有大量分片（500 個以上）的索引，請使用較少的切片，以避免因過度平行化的額外負荷而導致效能下降。將切片數設為高於分片數，通常無法提升效率，反而會增加額外負荷。
- 刪除效能會隨切片數量，在可用資源之間線性擴充。
- 執行時間主要取決於查詢效能還是刪除效能，取決於要刪除的文件以及可用的叢集資源。

## 範例：刪除符合查詢的文件

下列範例請求會從 `movies` 索引中刪除 `year` 欄位小於 2000 的所有文件：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query
body: |
{
  "query": {
    "range": {
      "year": {
        "lt": 2000
      }
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query
{
  "query": {
    "range": {
      "year": {
        "lt": 2000
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  body =   {
    "query": {
      "range": {
        "year": {
          "lt": 2000
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：將衝突設為繼續並刪除

下列範例請求會刪除符合查詢的文件，即使發生版本衝突也會繼續處理：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query?conflicts=proceed
body: |
{
  "query": {
    "match": {
      "status": "archived"
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query?conflicts=proceed
{
  "query": {
    "match": {
      "status": "archived"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  params = { "conflicts": "proceed" },
  body =   {
    "query": {
      "match": {
        "status": "archived"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：從多個索引刪除

下列範例請求會從多個索引中刪除符合查詢的文件：

<!-- spec_insert_start
component: example_code
rest: POST /movies,tv-shows/_delete_by_query
body: |
{
  "query": {
    "match_all": {}
  }
}
-->
{% capture step1_rest %}
POST /movies,tv-shows/_delete_by_query
{
  "query": {
    "match_all": {}
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies,tv-shows",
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

## 範例：使用路由進行目標刪除

下列範例請求會將刪除操作限制在具有特定路由值的分片：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query?routing=user123
body: |
{
  "query": {
    "term": {
      "user_id": "user123"
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query?routing=user123
{
  "query": {
    "term": {
      "user_id": "user123"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  params = { "routing": "user123" },
  body =   {
    "query": {
      "term": {
        "user_id": "user123"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：使用 scroll_size 控制批次大小

下列範例請求使用自訂的捲動批次大小，每批 5,000 份文件：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query?scroll_size=5000
body: |
{
  "query": {
    "term": {
      "genre": "documentary"
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query?scroll_size=5000
{
  "query": {
    "term": {
      "genre": "documentary"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  params = { "scroll_size": "5000" },
  body =   {
    "query": {
      "term": {
        "genre": "documentary"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：手動切片以進行平行處理

下列範例請求以手動方式將刪除作業分成兩個切片，以進行平行處理：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query
body: |
{
  "slice": {
    "id": 0,
    "max": 2
  },
  "query": {
    "range": {
      "rating": {
        "lt": 5
      }
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query
{
  "slice": {
    "id": 0,
    "max": 2
  },
  "query": {
    "range": {
      "rating": {
        "lt": 5
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  body =   {
    "slice": {
      "id": 0,
      "max": 2
    },
    "query": {
      "range": {
        "rating": {
          "lt": 5
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

在另一個請求中處理第二個切片：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query
body: |
{
  "slice": {
    "id": 1,
    "max": 2
  },
  "query": {
    "range": {
      "rating": {
        "lt": 5
      }
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query
{
  "slice": {
    "id": 1,
    "max": 2
  },
  "query": {
    "range": {
      "rating": {
        "lt": 5
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  body =   {
    "slice": {
      "id": 1,
      "max": 2
    },
    "query": {
      "range": {
        "rating": {
          "lt": 5
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：自動切片

下列範例請求使用自動切片，將刪除作業平行分散到 5 個切片：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query?slices=5&refresh=true
body: |
{
  "query": {
    "range": {
      "views": {
        "lt": 100
      }
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query?slices=5&refresh=true
{
  "query": {
    "range": {
      "views": {
        "lt": 100
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  params = { "slices": "5", "refresh": "true" },
  body =   {
    "query": {
      "range": {
        "views": {
          "lt": 100
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若要讓 OpenSearch 自動決定最佳切片數量，請使用 `slices=auto`：

<!-- spec_insert_start
component: example_code
rest: POST /movies/_delete_by_query?slices=auto
body: |
{
  "query": {
    "match": {
      "category": "test"
    }
  }
}
-->
{% capture step1_rest %}
POST /movies/_delete_by_query?slices=auto
{
  "query": {
    "match": {
      "category": "test"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.delete_by_query(
  index = "movies",
  params = { "slices": "auto" },
  body =   {
    "query": {
      "match": {
        "category": "test"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->


## 回應範例

下列回應範例顯示一次成功的依查詢刪除作業，共刪除了 8 份文件：

```json
{
  "took": 88,
  "timed_out": false,
  "total": 8,
  "deleted": 8,
  "batches": 1,
  "version_conflicts": 0,
  "noops": 0,
  "retries": {
    "bulk": 0,
    "search": 0
  },
  "throttled_millis": 0,
  "requests_per_second": -1.0,
  "throttled_until_millis": 0,
  "failures": []
}
```

使用手動切片時，回應會包含 `slice_id` 欄位，指出處理的是哪一個切片：

```json
{
  "took": 13,
  "timed_out": false,
  "slice_id": 0,
  "total": 9,
  "deleted": 9,
  "batches": 1,
  "version_conflicts": 0,
  "noops": 0,
  "retries": {
    "bulk": 0,
    "search": 0
  },
  "throttled_millis": 0,
  "requests_per_second": -1.0,
  "throttled_until_millis": 0,
  "failures": []
}
```

使用指定切片數量的自動切片時，回應會包含 `slices` 陣列，顯示每個切片的結果：

```json
{
  "took": 52,
  "timed_out": false,
  "total": 9,
  "deleted": 9,
  "batches": 4,
  "version_conflicts": 0,
  "noops": 0,
  "retries": {
    "bulk": 0,
    "search": 0
  },
  "throttled_millis": 0,
  "requests_per_second": -1.0,
  "throttled_until_millis": 0,
  "slices": [
    {
      "slice_id": 0,
      "total": 3,
      "deleted": 3,
      "batches": 1,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": -1.0,
      "throttled_until_millis": 0
    },
    {
      "slice_id": 1,
      "total": 2,
      "deleted": 2,
      "batches": 1,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": -1.0,
      "throttled_until_millis": 0
    },
    {
      "slice_id": 2,
      "total": 0,
      "deleted": 0,
      "batches": 0,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": -1.0,
      "throttled_until_millis": 0
    },
    {
      "slice_id": 3,
      "total": 1,
      "deleted": 1,
      "batches": 1,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": -1.0,
      "throttled_until_millis": 0
    },
    {
      "slice_id": 4,
      "total": 3,
      "deleted": 3,
      "batches": 1,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": -1.0,
      "throttled_until_millis": 0
    }
  ],
  "failures": []
}
```

## 回應本文欄位

下表列出所有回應本文欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`took` | 整數 | 整個作業從開始到結束所花費的時間，以毫秒為單位。
`timed_out` | 布林值 | 依查詢刪除作業期間執行的任何請求是否逾時。設為 `true` 時，已成功完成的刪除仍會保留，不會復原。
`total` | 整數 | 已成功處理的文件總數。
`deleted` | 整數 | 已成功刪除的文件數量。
`batches` | 整數 | 依查詢刪除作業所處理的捲動批次數量。
`version_conflicts` | 整數 | 依查詢刪除作業所遇到的版本衝突數量。當文件在擷取快照之後、處理刪除作業之前發生變更時，就會出現版本衝突。
`noops` | 整數 | 無操作請求的數量。對於依查詢刪除，此欄位一律傳回 0。此欄位的存在是為了與 Update by Query 和 Reindex API 維持一致的回應結構。
`retries` | 物件 | 依查詢刪除作業嘗試重試的次數。包含 `bulk`（大量動作重試次數）和 `search`（搜尋動作重試次數）。
`throttled_millis` | 整數 | 為符合 `requests_per_second` 而對請求進行節流的時間，以毫秒為單位。
`requests_per_second` | 浮點數 | 依查詢刪除作業期間實際執行的每秒請求數。
`throttled_until_millis` | 整數 | 距離下一個受節流請求執行前的時間，以毫秒為單位。在已完成的依查詢刪除回應中，此值一律等於 0。只有在使用 Tasks API 監控進行中的作業時，此欄位才有意義，此時它表示下一個受節流請求的執行時間。
`slice_id` | 整數 | 此回應的切片編號。僅在使用手動切片時出現。指出此回應代表作業中的哪一個切片。
`slices` | 陣列 | 使用指定數量的自動切片時，由各切片結果組成的陣列。每個元素都包含與主要回應相同的回應欄位，顯示該個別切片的結果。
`failures` | 陣列 | 若作業期間發生任何無法復原的錯誤，則為失敗項目組成的陣列。若此陣列不為空，表示請求已因這些失敗而中止。依查詢刪除是以批次方式實作，任何失敗都會導致整個程序中止，但目前批次中的所有失敗都會收集在此陣列中。您可以將 `conflicts` 參數設為 `proceed`，以避免作業因版本衝突而中止。

## 管理依查詢刪除任務

當您設定 `wait_for_completion=false` 以非同步方式執行依查詢刪除作業時，OpenSearch 會傳回一個任務 ID，您可以使用該 ID 來監控、修改或取消此作業。

### 擷取依查詢刪除作業的狀態

若要擷取依查詢刪除作業的狀態，請使用 [Tasks API]({{site.url}}{{site.baseurl}}/api-reference/tasks/)：

```json
GET _tasks?detailed=true&actions=*/delete/byquery
```
{% include copy-curl.html %}

回應包含所有正在執行的依查詢刪除作業的狀態。若要擷取特定任務的狀態，請使用任務 ID：

```json
GET _tasks/<task_id>
```
{% include copy-curl.html %}

回應包含作業進度的詳細資訊：

```json
{
  "completed": false,
  "task": {
    "node": "6It0uQ1AR06IDC4nMstPQw",
    "id": 25334,
    "type": "transport",
    "action": "indices:data/write/delete/byquery",
    "status": {
      "total": 90,
      "updated": 0,
      "created": 0,
      "deleted": 10,
      "batches": 1,
      "version_conflicts": 0,
      "noops": 0,
      "retries": {
        "bulk": 0,
        "search": 0
      },
      "throttled_millis": 0,
      "requests_per_second": 1.0,
      "throttled_until_millis": 9943
    },
    "description": "delete-by-query [movies]",
    "start_time_in_millis": 1795624684337,
    "running_time_in_nanos": 93846708,
    "cancellable": true,
    "cancelled": false,
    "headers": {}
  }
}
```

`total` 欄位代表依查詢刪除作業預計執行的作業總數。您可以比較 `deleted` 欄位與 `total` 欄位來估計進度。當 `deleted` 等於 `total` 時，作業即完成。

### 變更執行中作業的節流

若要變更執行中依查詢刪除作業的節流，請搭配任務 ID 使用 Rethrottle Task API：

```json
POST _delete_by_query/<task_id>/_rethrottle?requests_per_second=100
```
{% include copy-curl.html %}

將 `requests_per_second` 設為任意正十進位數值，或設為 `-1` 以停用節流。加快作業速度的重新節流會立即生效。減慢作業速度的重新節流則會在完成目前批次後才生效，以避免捲動逾時。

### 取消依查詢刪除作業

若要取消執行中的依查詢刪除作業，請使用任務取消 API：

```json
POST _tasks/{task_id}/_cancel
```
{% include copy-curl.html %}

取消作業應會很快完成，但可能需要幾秒鐘。在依查詢刪除任務確認自身已被取消並自行終止之前，Tasks API 會持續列出該任務。當您取消使用切片的依查詢刪除作業時，OpenSearch 會取消每個子請求。

## 必要權限

如果您使用 Security 外掛程式，請確認您具備適當的權限：`indices:data/write/delete/byquery`。
