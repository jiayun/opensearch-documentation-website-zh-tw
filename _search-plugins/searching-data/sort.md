---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "排序結果"
parent: Customizing search results
nav_order: 30
redirect_from:
  - /opensearch/search/sort/
---

# 排序結果

全文查詢預設會依相關性分數排序結果。若要依對使用者最有意義的順序排序結果，請在搜尋請求的 `sort` 陣列中指定一或多個排序欄位。

您可以將 `order` 參數設定為 `asc` 或 `desc`，依任何欄位值以遞增或遞減順序排序結果。若未指定 `order`，依 `_score` 排序時，結果會以遞減順序排序；依其他任何欄位排序時，結果則以遞增順序排序。

例如，若要依 `line_id` 值的遞減順序排序結果，請使用下列查詢：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "play_name": {
        "value": "Henry IV"
      }
    }
  },
  "sort": [
    {
      "line_id": {
        "order": "desc"
      }
    }
  ]
}
```
{% include copy-curl.html %}

結果會依 `line_id` 以遞減順序排序：

```json
{
  "took" : 22,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 3205,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "shakespeare",
        "_id" : "3204",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3205,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Exeunt"
        },
        "sort" : [
          3205
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3203",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3204,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.45",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Let us not leave till all our own be won."
        },
        "sort" : [
          3204
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3202",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3203,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.44",
          "speaker" : "KING HENRY IV",
          "text_entry" : "And since this business so fair is done,"
        },
        "sort" : [
          3203
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3201",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3202,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.43",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Meeting the cheque of such another day:"
        },
        "sort" : [
          3202
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3200",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3201,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.42",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Rebellion in this land shall lose his sway,"
        },
        "sort" : [
          3201
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3199",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3200,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.41",
          "speaker" : "KING HENRY IV",
          "text_entry" : "To fight with Glendower and the Earl of March."
        },
        "sort" : [
          3200
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3198",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3199,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.40",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Myself and you, son Harry, will towards Wales,"
        },
        "sort" : [
          3199
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3197",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3198,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.39",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Who, as we hear, are busily in arms:"
        },
        "sort" : [
          3198
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3196",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3197,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.38",
          "speaker" : "KING HENRY IV",
          "text_entry" : "To meet Northumberland and the prelate Scroop,"
        },
        "sort" : [
          3197
        ]
      },
      {
        "_index" : "shakespeare",
        "_id" : "3195",
        "_score" : null,
        "_source" : {
          "type" : "line",
          "line_id" : 3196,
          "play_name" : "Henry IV",
          "speech_number" : 8,
          "line_number" : "5.5.37",
          "speaker" : "KING HENRY IV",
          "text_entry" : "Towards York shall bend you with your dearest speed,"
        },
        "sort" : [
          3196
        ]
      }
    ]
  }
}
```

`sort` 參數是陣列，因此您可以依優先順序指定多個欄位值。

若兩份文件的 `line_id` 值相同，OpenSearch 會依第二個排序欄位 `speech_number` 排序：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "play_name": {
        "value": "Henry IV"
      }
    }
  },
  "sort": [
    {
      "line_id": {
        "order": "desc"
      }
    },
    {
      "speech_number": {
        "order": "desc"
      }
    }
  ]
}
```
{% include copy-curl.html %}

您可以依任意數量的欄位值排序。排序欄位不一定要是數值。例如，您也可以依日期或時間戳記欄位排序：

```json
"sort": [
  {
    "date": {
      "order": "desc"
    }
  }
]
```

您可以只依欄位名稱排序，也可以依將欄位名稱對應至排序順序的物件排序。特殊欄位 `_score` 會依相關性分數排序結果，特殊欄位 `_doc` 則會依索引順序排序結果。依 `_doc` 排序是效率最高的排序順序，因此當您需要所有結果且不在意其順序時（例如[捲動搜尋]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/#scroll-search)時），請使用此方式。下列請求會將包含 `crown` 一詞的台詞先依演說者以遞增順序排序，再依演說編號以遞減順序排序，最後依相關性分數排序：

```json
GET shakespeare/_search
{
  "size": 3,
  "_source": ["speaker", "speech_number"],
  "query": {
    "match": {
      "text_entry": "crown"
    }
  },
  "sort": [
    "speaker",
    { "speech_number": "desc" },
    "_score"
  ]
}
```
{% include copy-curl.html %}

由於 `_score` 是其中一個排序欄位，OpenSearch 會計算相關性分數，並在每個命中結果的 `sort` 陣列中傳回這些分數：

```json
{
  ...
  "hits": {
    ...
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "92325",
        "_score": 3.0044527,
        "_source": {
          "speech_number": 117,
          "speaker": "ANTONIO"
        },
        "sort": [
          "ANTONIO",
          117,
          3.0044527
        ]
      },
      {
        "_index": "shakespeare",
        "_id": "47893",
        "_score": 2.8340793,
        "_source": {
          "speech_number": 30,
          "speaker": "ANTONY"
        },
        "sort": [
          "ANTONY",
          30,
          2.8340793
        ]
      },
      {
        "_index": "shakespeare",
        "_id": "56014",
        "_score": 2.8340793,
        "_source": {
          "speech_number": 42,
          "speaker": "BANQUO"
        },
        "sort": [
          "BANQUO",
          42,
          2.8340793
        ]
      }
    ]
  }
}
```

經過分析的 `text` 欄位無法用來排序文件，因為反向索引只包含經斷詞的個別詞彙，而不包含完整字串。例如，依 `text_entry` 欄位排序的請求會失敗。

若要依文字欄位排序，請對應該欄位的 `keyword` 版本。`keyword` 欄位不會經過分析，因此會包含完整的原始字串。在 `shakespeare` 索引中，`text_entry` 欄位有一個可用於排序的 `text_entry.keyword` 子欄位：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "play_name": {
        "value": "Henry IV"
      }
    }
  },
  "sort": [
    {
      "text_entry.keyword": {
        "order": "desc"
      }
    }
  ]
}
```
{% include copy-curl.html %}

結果會依 `text_entry` 欄位以遞減順序排序。

若要將已排序的結果分頁，請搭配 [`search_after` 參數]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/#the-search_after-parameter)使用 `sort`。結果會從您在 `search_after` 陣列中指定的排序值之後的文件開始。

`search_after` 陣列包含的值數量必須與 `sort` 陣列相同，且順序也必須相同。
在此範例中，您請求的結果會從 `line_id = 3202` 和 `speech_number = 8` 之後的文件開始：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "play_name": {
        "value": "Henry IV"
      }
    }
  },
  "sort": [
    {
      "line_id": {
        "order": "desc"
      }
    },
    {
      "speech_number": {
        "order": "desc"
      }
    }
  ],
  "search_after": [
    3202,
    8
  ]
}
```
{% include copy-curl.html %}

## 排序模式

排序模式適用於依陣列或多值欄位排序。它指定要使用哪一個陣列值來排序文件。對於包含數字陣列的數值欄位，您可以依 `avg`、`sum` 或 `median` 模式排序。若要依最小值或最大值排序，請使用 `min` 或 `max` 模式，這兩種模式同時適用於數值欄位與字串欄位。

遞增排序順序的預設模式為 `min`，遞減排序順序的預設模式為 `max`。

下列範例說明如何使用排序模式依陣列欄位排序。

假設有一個儲存學生成績的索引。將兩份文件編製索引至該索引：

```json
PUT students/_doc/1
{
   "name": "John Doe",
   "grades": [70, 90]
}
```
{% include copy-curl.html %}

```json
PUT students/_doc/2
{
   "name": "Mary Major",
   "grades": [80, 100]
}
```
{% include copy-curl.html %}

使用 `avg` 模式，依最高平均成績排序所有學生：

```json
GET students/_search
{
   "query" : {
      "match_all": {}
   },
   "sort" : [
      {"grades" : {"order" : "desc", "mode" : "avg"}}
   ]
}
```
{% include copy-curl.html %}

回應包含依 `grades` 遞減排序的學生：

```json
{
  "took" : 1,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "students",
        "_id" : "2",
        "_score" : null,
        "_source" : {
          "name" : "Mary Major",
          "grades" : [
            80,
            100
          ]
        },
        "sort" : [
          90
        ]
      },
      {
        "_index" : "students",
        "_id" : "1",
        "_score" : null,
        "_source" : {
          "name" : "John Doe",
          "grades" : [
            70,
            90
          ]
        },
        "sort" : [
          80
        ]
      }
    ]
  }
}
```

## 跨索引排序數值欄位

當您搜尋多個索引時，同一個欄位在各索引中可能對應為不同的數值或日期類型。使用 `numeric_type` 選項，將所有索引的排序值轉換為同一種類型。有效值為 `double`、`long`、`date` 和 `date_nanos`。

例如，`prices-eu` 索引將 `price` 對應為 `double`，而 `prices-us` 索引將其對應為 `long`：

```json
PUT /prices-eu
{
  "mappings": {
    "properties": {
      "product": { "type": "keyword" },
      "price": { "type": "double" }
    }
  }
}
```
{% include copy-curl.html %}

```json
PUT /prices-us
{
  "mappings": {
    "properties": {
      "product": { "type": "keyword" },
      "price": { "type": "long" }
    }
  }
}
```
{% include copy-curl.html %}

將文件編製索引至這兩個索引：

```json
POST /_bulk?refresh=true
{ "index": { "_index": "prices-eu", "_id": "1" } }
{ "product": "tent", "price": 129.5 }
{ "index": { "_index": "prices-eu", "_id": "2" } }
{ "product": "lantern", "price": 24.99 }
{ "index": { "_index": "prices-us", "_id": "1" } }
{ "product": "stove", "price": 60 }
{ "index": { "_index": "prices-us", "_id": "2" } }
{ "product": "backpack", "price": 95 }
```
{% include copy-curl.html %}

若未使用 `numeric_type`，每個命中結果的排序值都會保留其所屬索引的類型，例如來自 `prices-eu` 的 `24.99` 和來自 `prices-us` 的 `60`。下列請求會將所有排序值轉換為 `double`：

```json
GET /prices-eu,prices-us/_search
{
  "sort": [
    {
      "price": {
        "order": "asc",
        "numeric_type": "double"
      }
    }
  ]
}
```
{% include copy-curl.html %}

`prices-us` 文件的排序值會以 `60.0` 和 `95.0` 傳回：

```json
{
  ...
  "hits": {
    ...
    "hits": [
      {
        "_index": "prices-eu",
        "_id": "2",
        "_score": null,
        "_source": {
          "product": "lantern",
          "price": 24.99
        },
        "sort": [
          24.99
        ]
      },
      {
        "_index": "prices-us",
        "_id": "1",
        "_score": null,
        "_source": {
          "product": "stove",
          "price": 60
        },
        "sort": [
          60.0
        ]
      },
      {
        "_index": "prices-us",
        "_id": "2",
        "_score": null,
        "_source": {
          "product": "backpack",
          "price": 95
        },
        "sort": [
          95.0
        ]
      },
      {
        "_index": "prices-eu",
        "_id": "1",
        "_score": null,
        "_source": {
          "product": "tent",
          "price": 129.5
        },
        "sort": [
          129.5
        ]
      }
    ]
  }
}
```

若您指定 `long`，小數值會被截斷。例如，`129.5` 和 `24.99` 會以 `129` 和 `24` 傳回，而僅小數部分不同的文件在排序時會視為相等。

### 排序日期與日期奈秒欄位

`date` 欄位以毫秒儲存值，而 `date_nanos` 欄位以奈秒儲存值。若排序欄位在某個索引中對應為 `date`，在另一個索引中對應為 `date_nanos`，OpenSearch 會直接比較原始值，而不會將其轉換為相同的解析度。因此，在遞增排序中，無論時間戳記為何，來自 `date_nanos` 索引的文件都會排在 `date` 索引的所有文件之後。

例如，建立將 `ts` 對應為 `date` 的 `events-ms` 索引，以及將其對應為 `date_nanos` 的 `events-ns` 索引：

```json
PUT /events-ms
{
  "mappings": {
    "properties": {
      "ts": { "type": "date" }
    }
  }
}
```
{% include copy-curl.html %}

```json
PUT /events-ns
{
  "mappings": {
    "properties": {
      "ts": { "type": "date_nanos" }
    }
  }
}
```
{% include copy-curl.html %}

將三個事件編製索引。`events-ns` 中的 `upload` 事件發生於 11:00，介於 `events-ms` 中的 `login`（10:00）與 `logout`（12:00）事件之間：

```json
POST /_bulk?refresh=true
{ "index": { "_index": "events-ms", "_id": "1" } }
{ "event": "login", "ts": "2026-10-13T10:00:00Z" }
{ "index": { "_index": "events-ms", "_id": "2" } }
{ "event": "logout", "ts": "2026-10-13T12:00:00Z" }
{ "index": { "_index": "events-ns", "_id": "1" } }
{ "event": "upload", "ts": "2026-10-13T11:00:00.123456789Z" }
```
{% include copy-curl.html %}

對 `ts` 進行預設的遞增排序時，會依序傳回 `login`、`logout`，然後是 `upload`。

若要依時間先後順序排序事件，請將 `numeric_type` 設定為 `date` 或 `date_nanos`。`date` 值會將所有值轉換為毫秒，而 `date_nanos` 會將其轉換為奈秒：

```json
GET /events-ms,events-ns/_search
{
  "_source": ["event"],
  "sort": [
    {
      "ts": {
        "order": "asc",
        "numeric_type": "date_nanos"
      }
    }
  ]
}
```
{% include copy-curl.html %}

回應會依時間先後順序傳回事件：

```json
{
  ...
  "hits": {
    ...
    "hits": [
      {
        "_index": "events-ms",
        "_id": "1",
        "_score": null,
        "_source": {
          "event": "login"
        },
        "sort": [
          1791885600000000000
        ]
      },
      {
        "_index": "events-ns",
        "_id": "1",
        "_score": null,
        "_source": {
          "event": "upload"
        },
        "sort": [
          1791889200123456789
        ]
      },
      {
        "_index": "events-ms",
        "_id": "2",
        "_score": null,
        "_source": {
          "event": "logout"
        },
        "sort": [
          1791892800000000000
        ]
      }
    ]
  }
}
```

奈秒值只能表示 1970 年至 2262 年之間的日期。若 `date` 欄位包含超出此範圍的值，則對包含該文件的分片而言，使用 `date_nanos` 進行轉換會失敗。搜尋接著會傳回部分結果，並在回應的 `_shards.failures` 陣列中回報此失敗。若要排序包含此類日期的資料，請使用 `"numeric_type": "date"`。
{: .warning}

## 排序巢狀物件

排序[巢狀]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/)物件時，請提供 `path` 參數，指定要作為排序依據的欄位路徑。

例如，在 `student-semesters` 索引中，將 `first_sem` 欄位對應為 `nested`：

```json
PUT student-semesters
{
  "mappings" : {
    "properties": {
      "first_sem": {
        "type" : "nested"
      }
    }
  }
}
```
{% include copy-curl.html %}

將兩份包含巢狀欄位的文件編製索引：

```json
PUT student-semesters/_doc/1
{
   "name": "John Doe",
   "first_sem" : {
     "grades": [70, 90]
   }
}
```
{% include copy-curl.html %}

```json
PUT student-semesters/_doc/2
{
  "name": "Mary Major",
  "first_sem": {
    "grades": [80, 100]
  }
}
```
{% include copy-curl.html %}

依平均成績排序時，請提供巢狀欄位的路徑：

```json
GET student-semesters/_search
{
  "query": {
    "match_all": {}
  },
  "sort": [
    {
      "first_sem.grades": {
        "order": "desc",
        "mode": "avg",
        "nested": {
          "path": "first_sem"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

回應會先列出平均成績為 `90` 的 Mary Major，接著是平均成績為 `80` 的 John Doe。如果您省略 `nested` 物件，OpenSearch 將無法讀取巢狀物件中的成績，兩份文件會得到相同的排序值。

`nested` 物件接受下列參數。

參數 | 說明
:--- | :---
`path` | 包含排序欄位的巢狀物件路徑。必要。
`filter` | 用於選取巢狀物件的查詢，系統會使用這些巢狀物件的值進行排序。不符合篩選條件的巢狀物件會被忽略。您通常會在此重複搜尋查詢中的巢狀條件，讓文件僅依相符巢狀物件的值排序。
`max_children` | 計算排序值時，每份文件要納入考量的巢狀物件數量上限。預設會考量所有巢狀物件。
`nested` | 一個 `nested` 物件，用於依據巢狀物件中的欄位進行排序，而該巢狀物件本身又位於另一個巢狀物件內。請指定內層的 `path`，並可選擇性地指定其專屬的 `filter` 和 `max_children`。

例如，在下列索引中，每項產品都包含一個巢狀的 `offers` 物件，其中含有地區和價格，而每個報價都包含一個巢狀的 `discounts` 物件：

```json
PUT sort-offers
{
  "mappings": {
    "properties": {
      "product": { "type": "keyword" },
      "offers": {
        "type": "nested",
        "properties": {
          "region": { "type": "keyword" },
          "price": { "type": "double" },
          "discounts": {
            "type": "nested",
            "properties": {
              "percent": { "type": "integer" }
            }
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將兩項產品編製索引：

```json
POST _bulk?refresh=true
{ "index": { "_index": "sort-offers", "_id": "1" } }
{ "product": "tent", "offers": [ { "region": "eu", "price": 120, "discounts": [ { "percent": 5 }, { "percent": 15 } ] }, { "region": "us", "price": 90, "discounts": [ { "percent": 10 } ] } ] }
{ "index": { "_index": "sort-offers", "_id": "2" } }
{ "product": "stove", "offers": [ { "region": "eu", "price": 100, "discounts": [ { "percent": 20 } ] }, { "region": "us", "price": 140, "discounts": [ { "percent": 0 } ] } ] }
```
{% include copy-curl.html %}

下列請求會依產品在 `eu` 地區的最低價格排序產品。`filter` 會排除 `us` 報價，因此 `tent` 會依其 `eu` 價格 120 排序，而不是依較低的 `us` 價格 90 排序：

```json
GET sort-offers/_search
{
  "_source": ["product"],
  "sort": [
    {
      "offers.price": {
        "order": "asc",
        "mode": "min",
        "nested": {
          "path": "offers",
          "filter": {
            "term": { "offers.region": "eu" }
          }
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

`stove` 會最先傳回，排序值為 `100.0`，接著是 `tent`，排序值為 `120.0`。

若要依多層巢狀物件中的欄位排序，請在外層 `nested` 物件內指定 `nested` 物件。下列請求會依產品在任一報價中的最高折扣排序產品：

```json
GET sort-offers/_search
{
  "_source": ["product"],
  "sort": [
    {
      "offers.discounts.percent": {
        "order": "desc",
        "mode": "max",
        "nested": {
          "path": "offers",
          "nested": {
            "path": "offers.discounts"
          }
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

`stove` 會最先傳回，排序值為 `20`，接著是 `tent`，排序值為 `15`。

## 處理遺漏值

`missing` 參數指定如何處理遺漏值。內建的有效值為 `_last`（將缺少該值的文件列在最後）和 `_first`（將缺少該值的文件列在最前）。預設值為 `_last`。您也可以指定自訂值，作為缺少值之文件的排序值。

例如，您可以將一份含有 `average` 欄位的文件，以及另一份不含 `average` 欄位的文件編製索引：

```json
PUT students/_doc/1
{
   "name": "John Doe",
   "average": 80
}
```
{% include copy-curl.html %}

```json
PUT students/_doc/2
{
   "name": "Mary Major"
}
```
{% include copy-curl.html %}

排序文件，並將缺少欄位的文件排在最前：

```json
GET students/_search
{
  "query": {
    "match_all": {}
  },
  "sort": [
    {
      "average": {
        "order": "desc",
        "missing": "_first"
      }
    }
  ]
}
```
{% include copy-curl.html %}

回應會先列出文件 2：

```json
{
  "took" : 1,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "students",
        "_id" : "2",
        "_score" : null,
        "_source" : {
          "name" : "Mary Major"
        },
        "sort" : [
          9223372036854775807
        ]
      },
      {
        "_index" : "students",
        "_id" : "1",
        "_score" : null,
        "_source" : {
          "name" : "John Doe",
          "average" : 80
        },
        "sort" : [
          80
        ]
      }
    ]
  }
}
```

## 忽略未對應的欄位

如果欄位未在索引中對應，依此欄位排序的搜尋請求預設會在該索引上失敗。若要避免此情況，請指定 `unmapped_type` 參數。接著，OpenSearch 會將該欄位在未對應它的索引中視為已對應為指定類型，例如 `long`。該索引中的文件在此欄位沒有值，因此會以具有[遺漏值](#handling-missing-values)的文件方式排序。

例如，假設有兩個索引。在第一個索引中，將一份包含 `average` 欄位的文件編製索引：

```json
PUT class-2025/_doc/1
{
   "name": "John Doe",
   "average": 80
}
```
{% include copy-curl.html %}

在第二個索引中，將一份不包含 `average` 欄位的文件編製索引：

```json
PUT class-2026/_doc/2
{
   "name": "Mary Major"
}
```
{% include copy-curl.html %}

搜尋兩個索引中的所有文件，並依 `average` 欄位排序：

```json
GET class-*/_search
{
  "query": {
    "match_all": {}
  },
  "sort": [
    {
      "average": {
        "order": "desc"
      }
    }
  ]
}
```
{% include copy-curl.html %}

預設情況下，第二個索引會產生錯誤，因為 `average` 欄位未對應：

```json
{
  "took" : 5,
  "timed_out" : false,
  "_shards" : {
    "total" : 2,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 1,
    "failures" : [
      {
        "shard" : 0,
        "index" : "class-2026",
        "node" : "6It0uQ1AR06IDC4nMstPQw",
        "reason" : {
          "type" : "query_shard_exception",
          "reason" : "No mapping found for [average] in order to sort on",
          "index" : "class-2026",
          "index_uuid" : "i05T8EXRT6mFzWVRsrCdmQ"
        }
      }
    ]
  },
  "hits" : {
    "total" : {
      "value" : 1,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "class-2025",
        "_id" : "1",
        "_score" : null,
        "_source" : {
          "name" : "John Doe",
          "average" : 80
        },
        "sort" : [
          80
        ]
      }
    ]
  }
}
```

指定 `unmapped_type` 參數，讓搜尋在兩個索引上都能成功：

```json
GET class-*/_search
{
  "query": {
    "match_all": {}
  },
  "sort": [
    {
      "average": {
        "order": "desc",
        "unmapped_type": "long"
      }
    }
  ]
}
```
{% include copy-curl.html %}

回應包含兩份文件：

```json
{
  "took" : 4,
  "timed_out" : false,
  "_shards" : {
    "total" : 2,
    "successful" : 2,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "class-2025",
        "_id" : "1",
        "_score" : null,
        "_source" : {
          "name" : "John Doe",
          "average" : 80
        },
        "sort" : [
          80
        ]
      },
      {
        "_index" : "class-2026",
        "_id" : "2",
        "_score" : null,
        "_source" : {
          "name" : "Mary Major"
        },
        "sort" : [
          -9223372036854775808
        ]
      }
    ]
  }
}
```

## 使用指令碼排序

若要依未儲存在單一欄位中的值排序，請使用指令碼計算該值。在 `sort` 陣列中，指定 `_script` 物件。`_script` 物件接受下列參數。

參數 | 說明
:--- | :---
`type` | 指令碼傳回值的類型。有效值為 `number` 和 `string`。必要。
`script` | 計算排序值的指令碼。如需更多資訊，請參閱[如何使用指令碼]({{site.url}}{{site.baseurl}}/scripting/using-scripts/)。
`order` | 排序順序。有效值為 `asc` 和 `desc`。預設為 `asc`。
`mode` | 指令碼傳回多個值時用於排序的值。若 `type` 為 `string`，有效值為 `min` 和 `max`。如需更多資訊，請參閱[排序模式](#sort-mode)。
`nested` | 當指令碼讀取[巢狀]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/)物件的欄位時，用於執行指令碼的巢狀物件。請在 `nested.path` 中指定巢狀物件的路徑。如需更多資訊，請參閱[排序巢狀物件](#sorting-nested-objects)。

下列請求會依價格排序產品，價格會使用透過 `params` 傳入的匯率轉換為另一種貨幣：

```json
GET /prices-eu,prices-us/_search
{
  "_source": ["product", "price"],
  "sort": {
    "_script": {
      "type": "number",
      "script": {
        "source": "doc['price'].value * params.exchange_rate",
        "params": {
          "exchange_rate": 0.92
        }
      },
      "order": "desc"
    }
  }
}
```
{% include copy-curl.html %}

每個命中結果的 `sort` 陣列包含指令碼計算出的值：

```json
{
  ...
  "hits": {
    ...
    "hits": [
      {
        "_index": "prices-eu",
        "_id": "1",
        "_score": null,
        "_source": {
          "product": "tent",
          "price": 129.5
        },
        "sort": [
          119.14
        ]
      },
      {
        "_index": "prices-us",
        "_id": "2",
        "_score": null,
        "_source": {
          "product": "backpack",
          "price": 95
        },
        "sort": [
          87.4
        ]
      },
      {
        "_index": "prices-us",
        "_id": "1",
        "_score": null,
        "_source": {
          "product": "stove",
          "price": 60
        },
        "sort": [
          55.2
        ]
      },
      {
        "_index": "prices-eu",
        "_id": "2",
        "_score": null,
        "_source": {
          "product": "lantern",
          "price": 24.99
        },
        "sort": [
          22.9908
        ]
      }
    ]
  }
}
```

以指令碼為基礎的排序會為每份相符的文件執行指令碼，因此比依欄位排序慢。若您經常依相同的計算值排序，請考慮在編製索引時計算該值，並將其儲存在欄位中。

## 追蹤分數

依欄位排序時，預設不會計算分數。若要計算並傳回分數，請將 `track_scores` 設為 `true`：

```json
GET students/_search
{
  "query": {
    "match_all": {}
  },
  "sort": [
    {
      "average": {
        "order": "desc"
      }
    }
  ],
  "track_scores": true
}
```
{% include copy-curl.html %}

## 依地理距離排序

若要依文件與參考點之間的距離排序文件，請在 `sort` 陣列中指定 `_geo_distance` 物件。在 `_geo_distance` 物件中，將 `geo_point` 欄位名稱指定為鍵，並將參考點指定為其值。`_geo_distance` 物件接受下列參數。

參數 | 說明
:--- | :---
`distance_type` | 指定計算距離的方法。有效值為 `arc` 和 `plane`。`plane` 方法速度較快，但在長距離或接近兩極時較不精確。預設為 `arc`。
`mode` | 指定如何處理包含多個地理點的欄位。依預設，排序順序為遞增時，文件會依最短距離排序；排序順序為遞減時，則依最長距離排序。有效值為 `min`、`max`、`median` 和 `avg`。
`unit` | 指定用於計算排序值的單位。預設為公尺（`m`）。
`ignore_unmapped` | 指定如何處理未對應的欄位。將 `ignore_unmapped` 設為 `true` 可忽略未對應的欄位，效果與在欄位排序中設定 `unmapped_type` 相同。預設為 `false`（遇到未對應的欄位時產生錯誤）。如需更多資訊，請參閱[忽略未對應的欄位](#ignoring-unmapped-fields)。
`validation_method` | 指定如何處理緯度或經度超出有效範圍的參考點。有效值為 `strict`（拒絕請求）、`ignore_malformed`（略過座標檢查）及 `coerce`（將座標正規化至有效範圍內）。預設為 `strict`。
`nested` | 包含 `geo_point` 欄位的巢狀物件。如需更多資訊，請參閱[排序巢狀物件](#sorting-nested-objects)。

您可以使用任何[地理點格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/geo-point/#formats)指定參考點，例如包含 `lat` 和 `lon` 的物件、`"lat,lon"` 字串、geohash，或 `[lon, lat]` 陣列。

地理距離排序不接受 `missing` 參數。不包含用於計算距離之欄位的文件，其距離會被指定為無限大，因此在遞增順序中會排在最後，在遞減順序中則排在最前。
{: .note}

例如，建立索引並將 `point` 欄位對應為 `geo_point`：

```json
PUT testindex1
{
  "mappings": {
    "properties": {
      "point": {
        "type": "geo_point"
      }
    }
  }
}
```
{% include copy-curl.html %}

將兩份包含地理點的文件編製索引：

```json
PUT testindex1/_doc/1
{
  "point": [74.00, 40.71]
}
```
{% include copy-curl.html %}

```json
PUT testindex1/_doc/2
{
  "point": [73.77, -69.63]
}
```
{% include copy-curl.html %}

搜尋所有文件，並依文件與所提供點之間的距離排序：

```json
GET testindex1/_search
{
  "sort": [
    {
      "_geo_distance": {
        "point": [59, -54],
        "order": "asc",
        "unit": "km",
        "distance_type": "arc",
        "mode": "min",
        "ignore_unmapped": true
      }
    }
  ],
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

回應包含已排序的文件：

```json
{
  "took" : 864,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 2,
      "relation" : "eq"
    },
    "max_score" : null,
    "hits" : [
      {
        "_index" : "testindex1",
        "_id" : "2",
        "_score" : null,
        "_source" : {
          "point" : [
            73.77,
            -69.63
          ]
        },
        "sort" : [
          1891.2667493895767
        ]
      },
      {
        "_index" : "testindex1",
        "_id" : "1",
        "_score" : null,
        "_source" : {
          "point" : [
            74.0,
            40.71
          ]
        },
        "sort" : [
          10628.402240213345
        ]
      }
    ]
  }
}
```

若要將多個地理點傳遞給 `_geo_distance`，請使用陣列：

```json
GET testindex1/_search
{
  "sort": [
    {
      "_geo_distance": {
        "point": [[59, -54], [60, -53]],
        "order": "asc",
        "unit": "km",
        "distance_type": "arc",
        "mode": "min",
        "ignore_unmapped": true
      }
    }
  ],
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

對於每份文件，排序距離會計算為搜尋中提供的所有點到文件中所有點之距離的最小值、最大值或平均值（依 `mode` 的指定）。

## 效能考量

排序時，要排序的欄位值會載入記憶體中。若要盡量減少記憶體用量，請將[數值欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/numeric/)對應至足以容納其值的最小類型，例如 `short`、`integer` 和 `float`。若要依[字串欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/string/)排序，請使用不經分析也不經斷詞的 `keyword` 欄位。

依 `_id` 欄位排序的做法已淘汰。`_id` 欄位不會儲存 doc values，因此依此欄位排序時，會將分片中所有文件 ID 載入記憶體。若要依文件 ID 排序，請在將文件編製索引時，把 ID 值複製到 `keyword` 欄位中。如需詳細資訊，請參閱[依文件 ID 排序與彙總]({{site.url}}{{site.baseurl}}/mappings/metadata-fields/id/#sorting-and-aggregating-on-document-ids)。
{: .note}