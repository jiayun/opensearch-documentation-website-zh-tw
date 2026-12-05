---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "範圍"
parent: Term-level queries
nav_order: 50
---

# 範圍查詢

使用 `range` 查詢來搜尋欄位值落在指定範圍內的文件。

例如，下列查詢會搜尋 `line_id` 值大於或等於 10 且小於或等於 20 的文件：

```json
GET shakespeare/_search
{
  "query": {
    "range": {
      "line_id": {
        "gte": 10,
        "lte": 20
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 11 份相符的文件：

```json
{
  "took": 14,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 11,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "9",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 10,
          "play_name": "Henry IV",
          "speech_number": 1,
          "line_number": "1.1.7",
          "speaker": "KING HENRY IV",
          "text_entry": "Nor more shall trenching war channel her fields,"
        }
      }
    ]
  }
}
```

## 運算子

`<field>` 物件接受下列運算子。每個運算子皆為選用，但您最多只能指定一個下限（`gt` 或 `gte`）和一個上限（`lt` 或 `lte`）：

- `gt`：大於
- `gte`：大於或等於
- `lt`：小於
- `lte`：小於或等於

如果您省略某個界限，該側的範圍即不設限。

## 日期欄位

您可以對 [`date`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/) 欄位執行範圍查詢。本節範例使用包含 `created` 日期欄位的 `products` 索引。

建立索引：

```json
PUT products
{
  "mappings": {
    "properties": {
      "name": { "type": "text" },
      "price": { "type": "float" },
      "created": { "type": "date" }
    }
  }
}
```
{% include copy-curl.html %}

將範例文件編製索引：

```json
POST products/_bulk
{ "index": { "_id": "1" } }
{ "name": "Ceramic mug", "price": 12.5, "created": "2019-03-14T09:30:00Z" }
{ "index": { "_id": "2" } }
{ "name": "Wool blanket", "price": 64.0, "created": "2019-12-31T22:15:00Z" }
{ "index": { "_id": "3" } }
{ "name": "Desk lamp", "price": 38.99, "created": "2022-01-01T00:00:00Z" }
{ "index": { "_id": "4" } }
{ "name": "Water bottle", "price": 19.0, "created": "2022-04-17T08:00:00Z" }
{ "index": { "_id": "5" } }
{ "name": "Notebook set", "price": 9.75, "created": "2022-12-31T18:45:00Z" }
{ "index": { "_id": "6" } }
{ "name": "Travel pillow", "price": 24.0, "created": "2018-12-30T12:00:00Z" }
```
{% include copy-curl.html %}

下列查詢會搜尋於 2019 年新增的產品：

```json
GET products/_search
{
  "query": {
    "range": {
      "created": {
        "gte": "2019-01-01",
        "lte": "2019-12-31"
      }
    }
  }
}
```
{% include copy-curl.html %}

產品 2 雖然是在 12 月 31 日深夜新增，但仍然相符，因為 OpenSearch 會將 `lte` 日期中缺少的時間設為當天結束時間。如需更多資訊，請參閱[缺少的日期組成部分](#missing-date-components)。回應包含於 2019 年新增的兩項產品：

```json
{
  "took": 4,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Ceramic mug",
          "price": 12.5,
          "created": "2019-03-14T09:30:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Wool blanket",
          "price": 64.0,
          "created": "2019-12-31T22:15:00Z"
        }
      }
    ]
  }
}
```

### 格式

根據預設，OpenSearch 會使用欄位對應中的格式來剖析範圍查詢中的日期。若要使用其他格式，請在 `format` 參數中指定。如需支援的日期格式的更多資訊，請參閱[格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#formats)。

例如，`created` 欄位使用預設的 `strict_date_optional_time||epoch_millis` 格式。下列查詢以 `dd/MM/yyyy` 格式指定日期：

```json
GET /products/_search
{
  "query": {
    "range": {
      "created": {
        "gte": "01/01/2022",
        "lte": "31/12/2022",
        "format": "dd/MM/yyyy"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含於 2022 年新增的產品：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "Desk lamp",
          "price": 38.99,
          "created": "2022-01-01T00:00:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "4",
        "_score": 1.0,
        "_source": {
          "name": "Water bottle",
          "price": 19.0,
          "created": "2022-04-17T08:00:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "5",
        "_score": 1.0,
        "_source": {
          "name": "Notebook set",
          "price": 9.75,
          "created": "2022-12-31T18:45:00Z"
        }
      }
    ]
  }
}
```
</details>

### 缺少的日期組成部分

如果查詢中的日期省略了部分組成部分，OpenSearch 會依據運算子填入這些部分。對於 `gte` 和 `lt`，OpenSearch 會使用最早的可能值：月份和日期設為 `01`，時間組成部分則設為 `0`。對於 `gt` 和 `lte`，OpenSearch 會使用下列值：

- `MONTH_OF_YEAR`：`01`
- `DAY_OF_MONTH`：`01`
- `HOUR_OF_DAY`：`23`
- `MINUTE_OF_HOUR`：`59`
- `SECOND_OF_MINUTE`：`59`
- `NANO_OF_SECOND`：`999_999_999`

例如，將 `lte` 設為 `2022-12-31` 會解譯為 `2022-12-31T23:59:59.999999999Z`，因此範圍包含一整天。然而，將 `lte` 設為 `2022-12` 會解譯為 `2022-12-01T23:59:59.999999999Z`，因此範圍以 12 月 1 日為結束。若要包含整個月份或整年，請使用[日期數學捨入](#rounding-relative-dates)，例如 `2022-12||/M`。

如果日期省略了年份，OpenSearch 會將年份設為 1970。例如，使用 `MM-dd` 格式時，值 `03-14` 會解譯為 1970 年 3 月 14 日。範圍查詢中的日期請一律包含年份。
{: .note}

下列請求僅在開始日期中指定年份：

```json
GET /products/_search
{
  "query": {
    "range": {
      "created": {
        "gte": "2022",
        "lte": "2022-12-31"
      }
    }
  }
}
```
{% include copy-curl.html %}

OpenSearch 會將 `gte` 解譯為 `2022-01-01T00:00:00.000Z`，並將 `lte` 解譯為 2022 年 12 月 31 日結束時間。回應包含於 2022 年新增的所有產品：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "Desk lamp",
          "price": 38.99,
          "created": "2022-01-01T00:00:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "4",
        "_score": 1.0,
        "_source": {
          "name": "Water bottle",
          "price": 19.0,
          "created": "2022-04-17T08:00:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "5",
        "_score": 1.0,
        "_source": {
          "name": "Notebook set",
          "price": 9.75,
          "created": "2022-12-31T18:45:00Z"
        }
      }
    ]
  }
}
```
</details>

### 相對日期

您可以使用[日期運算]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#date-math)指定相對日期。

若要從指定日期減去 1 年又 1 天，請使用下列查詢：

```json
GET products/_search
{
  "query": {
    "range": {
      "created": {
        "gte": "2020-01-01||-1y-1d"
      }
    }
  }
}
```
{% include copy-curl.html %}

在上述範例中，`2020-01-01` 是日期運算的錨點日期（起始點）。您可以在兩個管線字元（`||`）之後，指定相對於錨點日期的數學運算式。在此範例中，您減去 1 年（`-1y`）和 1 天（`-1d`），因此查詢會比對在 2018 年 12 月 31 日當天或之後加入的產品。回應包含六項產品中的五項（產品 6 於 2018 年 12 月 30 日加入）：

```json
{
  "took": 5,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Ceramic mug",
          "price": 12.5,
          "created": "2019-03-14T09:30:00Z"
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Wool blanket",
          "price": 64.0,
          "created": "2019-12-31T22:15:00Z"
        }
      }
    ]
  }
}
```

您也可以在運算式中加上正斜線及日期或時間單位，以捨入日期。

若要尋找過去一年內加入的產品，並捨入至月份，請使用下列查詢：

```json
GET products/_search
{
  "query": {
    "range": {
      "created": {
        "gte": "now-1y/M"
      }
    }
  }
}
```
{% include copy-curl.html %}

關鍵字 `now` 代表目前的日期和時間。
{: .tip}

### 捨入相對日期

下表說明相對日期的捨入方式。

參數 | 捨入規則 | 範例：值 `2022-05-18||/M` 捨入後為
:--- | :--- | :---
`gt` | 無條件進位至不在捨入區間內的第一個毫秒。 | `2022-06-01T00:00:00.000`
`gte` | 無條件捨去至第一個毫秒。 | `2022-05-01T00:00:00.000`
`lt` | 無條件捨去至捨入日期之前的最後一個毫秒。 | `2022-04-30T23:59:59.999`
`lte` | 無條件進位至捨入區間內的最後一個毫秒。 | `2022-05-31T23:59:59.999`

### 時區

根據預設，日期會視為採用[世界協調時間 (UTC)](https://en.wikipedia.org/wiki/Coordinated_Universal_Time)。如果您在查詢中指定 `time_zone` 參數，所提供的日期值會轉換為 UTC。您可以將 `time_zone` 參數指定為 [UTC 時差](https://en.wikipedia.org/wiki/UTC_offset)（例如 `-04:00`），或指定為 [IANA 時區 ID](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones)（例如 `America/New_York`）。例如，下列查詢指定查詢中提供的 `gte` 日期位於 `-04:00` 時區：

```json
GET /products/_search
{
  "query": {
    "range": {
      "created": {
        "time_zone": "-04:00",
        "gte": "2022-04-17T06:00:00"
      }
    }
  }
}
```
{% include copy-curl.html %}

上述查詢中的 `gte` 參數會轉換為 `2022-04-17T10:00:00 UTC`，也就是 `2022-04-17T06:00:00-04:00` 對應的 UTC 時間。產品 4 於 `2022-04-17T08:00:00Z` 加入，早於此時間，因此回應只包含產品 5：

```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "5",
        "_score": 1.0,
        "_source": {
          "name": "Notebook set",
          "price": 9.75,
          "created": "2022-12-31T18:45:00Z"
        }
      }
    ]
  }
}
```

`time_zone` 參數不會影響 `now` 值，因為 `now` 一律對應 UTC 的目前系統時間。不過，`time_zone` 參數會影響日期運算的捨入。例如，當 `time_zone` 設為 `-04:00` 時，`now/d` 會捨入至 `-04:00` 時區的午夜，也就是 UTC 的 `04:00:00`。
{: .note}

## 參數

此查詢接受欄位名稱（`<field>`）作為最上層參數：

```json
GET _search
{
  "query": {
    "range": {
      "<field>": {
        "gt": 10,
        ...
      }
    }
  }
}
```
{% include copy-curl.html %}

除了[運算子](#operators)之外，您還可以為 `<field>` 指定下列選用參數。

參數 | 資料類型 | 說明
:--- | :--- | :---
`format` | 字串 | 此查詢中日期的[格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#formats)。預設為欄位對應中的格式。
`relation` | 字串 | 指出範圍查詢如何比對 [range]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/range/) 欄位的值。有效值如下：<br> - `INTERSECTS`（預設）：比對 `range` 欄位值與查詢中提供的範圍相交的文件。<br> - `CONTAINS`：比對 `range` 欄位值包含查詢中所提供完整範圍的文件。<br> - `WITHIN`：比對 `range` 欄位值完全位於查詢中所提供範圍內的文件。
`boost` | 浮點數 | 浮點數值，指定此欄位對相關性分數的權重。大於 1.0 的值會提高欄位的相關性。介於 0.0 與 1.0 之間的值會降低欄位的相關性。預設為 1.0。
`time_zone` | 字串 | 用於將查詢中的 [`date`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/) 值轉換為 UTC 的時區。有效值為 ISO 8601 [UTC 時差](https://en.wikipedia.org/wiki/List_of_UTC_offsets)和 [IANA 時區 ID](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones)。如需詳細資訊，請參閱[時區](#time-zone)。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。

如果 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/index/#expensive-queries) 設為 `false`，則不會執行對 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 和 [`keyword`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/) 欄位的範圍查詢。
{: .important}
