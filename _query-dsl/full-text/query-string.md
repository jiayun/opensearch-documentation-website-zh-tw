---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "查詢字串"
parent: Full-text queries
nav_order: 80
redirect_from:
  - /opensearch/query-dsl/full-text/query-string/
  - /query-dsl/query-dsl/full-text/query-string/
---

# 查詢字串查詢

`query_string` 查詢會根據[查詢字串語法](#query-string-syntax)剖析查詢字串。您可以使用它撰寫簡潔的查詢，結合布林運算子、萬用字元、模糊比對、範圍，以及跨多個欄位的搜尋。

使用 `query_string` 查詢進行的搜尋不會傳回巢狀文件。若要搜尋巢狀欄位，請使用 [`nested` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/joining/nested/)。
{: .note}

查詢字串查詢的語法嚴格，若語法無效便會傳回錯誤。因此，它不太適合用於搜尋方塊應用程式。若需要較不嚴格的替代方案，請考慮使用 [`simple_query_string` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/simple-query-string/)。如果您不需要查詢語法支援，請使用 [`match` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/)。
{: .important}

## 查詢字串語法

查詢字串語法以 [Apache Lucene 查詢語法](https://lucene.apache.org/core/{{site.lucene_version}}/queryparser/org/apache/lucene/queryparser/classic/package-summary.html#package-description)為基礎。

您可以在下列情況使用查詢字串語法：

1. 在 `query_string` 查詢中，例如：

    ```json
    GET _search
    {
      "query": {
        "query_string": {
          "query": "the wind AND (rises OR rising)"
        }
      }
    }
    ```
    {% include copy-curl.html %}

1. 在 OpenSearch Dashboards 的 Discover 或 Dashboards 應用程式中，若您關閉 DQL，如下圖所示。

    ![在 OpenSearch Dashboards Discover 中使用查詢字串語法]({{site.url}}{{site.baseurl}}/images/discover-lucene-syntax.png)

    DQL 和 Query string query (Lucene) 語言是 Discover 與 Dashboards 中的兩種搜尋列語言選項。若要比較這些語言選項，請參閱 [DQL 與查詢字串查詢快速參考]({{site.url}}{{site.baseurl}}/dashboards/dql/#dql-and-query-string-query-quick-reference)。
    {: .tip}

1. 在搜尋請求的 `q` 查詢參數中，例如：

    ```json
    GET _search?q=wind
    ```
    {% include copy-curl.html %}

查詢字串由 _詞彙_ 與 _運算子_ 組成。詞彙是單一字詞（例如，在查詢 `wind rises` 中，詞彙為 `wind` 和 `rises`）。若多個詞彙以引號括住，就會被視為一個片語，其中的字詞會依出現順序比對（例如 `"wind rises"`）。運算子（例如 `OR`、`AND` 和 `NOT`）指定用於解讀查詢字串中文字的布林邏輯。

本節範例使用的索引包含下列對應與文件：

```json
PUT /testindex
{
  "mappings": {
    "properties": {
      "title": { 
        "type": "text",
        "fields": {
          "english": { 
            "type": "text",
            "analyzer": "english"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/1
{
  "title": "The wind rises"
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/2
{
  "title": "Gone with the wind",
  "description": "A 1939 American epic historical film"
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/3
{
  "title": "Windy city"
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/4
{
  "article title": "Wind turbines"
}
```
{% include copy-curl.html %}

## 保留字元

以下是查詢字串查詢的保留字元清單：

`+`, `-`, `=`, `&&`, `||`, `>`, `<`, `!`, `(`, `)`,`{`, `}`, `[`, `]`, `^`, `"`, `~`, `*`, `?`, `:`, `\`, `/`

請使用反斜線（`\`）跳脫保留字元。傳送 JSON 請求時，請使用雙反斜線（`\\`）跳脫保留字元（由於反斜線字元本身也是保留字元，因此您必須以另一個反斜線跳脫反斜線）。
{: .tip}

例如，若要搜尋運算式 `2*3`，請指定查詢字串 `2\\*3`：

```json
GET /testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: 2\\*3"
    }
  }
}
```
{% include copy-curl.html %}

經跳脫的 `*` 會被視為字面字元，因此查詢不會執行萬用字元搜尋。`title` 欄位使用標準分析器，該分析器會移除 `*`，並將文字拆分為詞彙 `2` 和 `3`。沒有任何文件包含這些詞彙，因此查詢不會傳回任何結果：

```json
{
  "took": 8,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  }
}
```

若要將查詢字串中的所有保留字元視為字面字元，請將 `escape` 參數設為 `true`。

`>` 和 `<` 符號無法跳脫。它們會被解讀為範圍查詢。
{: .important}

## 空白字元與空查詢

空白字元不會被視為運算子。若查詢字串為空或僅包含空白字元，查詢不會傳回結果。

## 欄位名稱

請在冒號前指定欄位名稱。下表包含含有欄位名稱的查詢範例。

`query_string` 查詢中的查詢 | Discover 中的查詢 | 文件符合的條件 | `testindex` 索引中符合的文件
:--- | :--- | :--- | :---
`title: wind` | `title: wind` | `title` 欄位包含字詞 `wind`。 | 1, 2
`title: (wind OR windy)` | `title: (wind OR windy)` | `title` 欄位包含字詞 `wind` 或字詞 `windy`。 | 1, 2, 3
`title: \"wind rises\"` | `title: "wind rises"` | `title` 欄位包含片語 `wind rises`。請使用反斜線跳脫引號。 | 1
`article\\ title: wind` | `article\ title: wind` | `article title` 欄位包含字詞 `wind`。請使用反斜線跳脫空格字元。 | 4
`title.\\*: rise` | `title.\*: rise` | 每個以 `title.` 開頭的欄位（在此範例中為 `title.english`）都包含字詞 `rise`。請使用反斜線跳脫萬用字元。 | 1
`_exists_: description` | `_exists_: description` | 欄位 `description` 存在。 | 2

欄位名稱僅套用至緊接其後的詞彙、片語或以括號分組的群組。例如，在查詢字串 `title: gone wind` 中，只有 `gone` 會在 `title` 欄位中搜尋，而 `wind` 會在[預設欄位](#searching-multiple-fields)中搜尋。若要將欄位名稱套用至多個詞彙，請使用括號將它們分組：`title: (gone wind)`。
{: .important}

## 萬用字元運算式

您可以使用特殊字元指定萬用字元運算式：`?` 取代單一字元，`*` 取代零個或多個字元。

下列查詢會搜尋標題包含字詞 `gone` 且描述包含以 `hist` 開頭之字詞的文件：

```json
GET /testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: gone AND description: hist*"
    }
  }
}
```
{% include copy-curl.html %}

回應包含符合的文件：

```json
{
  "took": 10,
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
    "max_score": 1.3923317,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 1.3923317,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

萬用字元查詢可能會使用大量記憶體，進而降低效能。位於字詞開頭的萬用字元（例如 `*cal`）成本最高，因為以這類萬用字元比對文件時，需要檢查索引中的所有詞彙。若要停用前置萬用字元，請將 `allow_leading_wildcard` 參數設為 `false`。
{: .warning}

為了提升效率，像 `*` 這樣的純萬用字元會被改寫為 `exists` 查詢。因此，`description: *` 萬用字元會比對 `description` 欄位含有空字串的文件，但不會比對 `description` 欄位不存在或值為 `null` 的文件。

根據預設，OpenSearch 只會將欄位分析器中字元層級的部分（例如轉換為小寫）套用至萬用字元詞彙。例如，`title.english: Rises*` 會在 `title.english` 欄位中搜尋以 `rises` 開頭的詞彙，而不進行詞幹提取。若您將 `analyze_wildcard` 參數設為 `true`，OpenSearch 會使用完整的分析器分析以 `*` 結尾的詞彙。在上述範例中，`english` 分析器會將 `Rises` 詞幹化為 `rise`，因此查詢會比對以 `rise` 開頭的詞彙。若分析器產生多個詞元，OpenSearch 會建立一個布林查詢，其中包含針對前 n-1 個詞元的 term 查詢，以及針對最後一個詞元的 prefix 查詢。這些子句會使用 `default_operator` 結合。

## 規則運算式

若要在查詢字串中指定規則運算式模式，請以正斜線（`/`）將其括住，例如 `title: /w[a-z]nd/`。如需支援語法的詳細資訊，請參閱[規則運算式語法]({{site.url}}{{site.baseurl}}/query-dsl/regex-syntax/)。

`allow_leading_wildcard` 參數不適用於規則運算式。例如，`/.*d/` 這類查詢字串會檢查索引中的所有詞彙。
{: .important}

## 模糊比對

您可以使用 `~` 運算子執行模糊查詢，例如 `title: rise~`。

此查詢會搜尋包含與搜尋詞彙相似之詞彙的文件，相似程度須在允許的最大編輯距離內。編輯距離定義為 [Damerau-Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)，用於衡量將一個詞彙變更為另一個詞彙所需的單一字元變更次數（插入、刪除、替換或換位）。

若未在 `~` 運算子後方指定編輯距離，查詢會使用 `fuzziness` 參數的值，其預設為 `AUTO`。若要設定某個詞彙的編輯距離，請在 `~` 運算子後方指定。例如，若要將編輯距離設為 `1`，請使用查詢 `title: rise~1`。

請勿混用模糊運算子與萬用字元運算子。若同時指定模糊運算子與萬用字元運算子，其中一個運算子將不會套用。例如，若您搜尋 `wnid*~1`，會套用萬用字元運算子 `*`，但不會套用模糊運算子 `~1`。
{: .important}

## 鄰近查詢

鄰近查詢不要求搜尋片語依照指定的順序出現。它允許片語中的字詞以不同順序出現，或由其他字詞隔開。鄰近查詢會指定片語中字詞的最大編輯距離。例如，下列查詢在比對指定片語中的字詞時，允許編輯距離為 4：

```json
GET /testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: \"wind gone\"~4"
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 2（`Gone with the wind`）：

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
    "max_score": 0.17068624,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.17068624,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

OpenSearch 比對文件時，文件中字詞的順序越接近查詢中指定的字詞順序（編輯距離越小），該文件的相關性分數就越高。

## 範圍

若要為數值、字串或日期欄位指定範圍，請使用方括號（`[min TO max]`）表示包含端點的範圍，使用大括號（`{min TO max}`）表示不包含端點的範圍。您也可以混用方括號與大括號，以包含或排除下限與上限（例如 `{min TO max]`）。

日期範圍中的日期，必須以您為包含該日期的欄位建立對應時所使用的格式提供。如需支援日期格式的詳細資訊，請參閱[格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#formats)。若要將查詢字串中的日期從其他時區轉換為 UTC，請使用 `time_zone` 參數。

下表提供範圍語法範例。

資料類型 | 查詢 | 查詢字串
:--- | :--- | :---
數值 | 帳號為 1 到 15（含）的文件。 | `account_number: [1 TO 15]` 或 <br> `account_number: (>=1 AND <=15)` 或 <br> `account_number: (+>=1 +<=15)`
| 帳號為 15 以上的文件。 | `account_number: [15 TO *]` 或 <br> `account_number: >=15`（請注意 `>=` 符號後方沒有空格）
字串 | 姓氏介於 Bates（含）到 Duke（不含）之間的文件。 | `lastname: [Bates TO Duke}` 或 <br> `lastname: (>=Bates AND <Duke)`
| 姓氏依字母順序排在 Bates 之前的文件。 | `lastname: {* TO Bates}` 或 <br> `lastname: <Bates`（請注意 `<` 符號後方沒有空格）
日期 | 發行日期介於 03/21/2023 到 09/25/2023（含）之間的文件。`release_date` 欄位使用 `MM/dd/yyyy` 格式。 | `release_date: [03/21/2023 TO 09/25/2023]`

除了在查詢字串中指定範圍之外，您也可以使用[範圍查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/range/)，其語法更為可靠。
{: .tip}

## 加權

使用插入符號（`^`）加權運算子，以乘數對文件的相關性分數加權。[0, 1) 範圍內的值會降低相關性，大於 1 的值則會提高相關性。預設值為 `1`。

下表提供加權範例。

類型 | 說明 | 查詢字串
:--- | :--- | :---
字詞加權 | 尋找所有包含字詞 `street` 的地址，並對包含字詞 `Madison` 的地址加權。 | `address: (Madison^2 street)`
片語加權 | 尋找標題包含片語 `wind rises` 的文件，並以 2 加權。 | `title: \"wind rises\"^2`
| 尋找標題包含字詞 `wind rises` 的文件，並將包含片語 `wind rises` 的文件以 2 加權。 | `title: (wind rises)^2`

## 布林運算子

當您在查詢中提供搜尋詞彙時，查詢預設會傳回至少包含其中一個所提供詞彙的文件。您可以使用 `default_operator` 參數為所有詞彙指定運算子。因此，若將 `default_operator` 設為 `AND`，所有詞彙都會是必要的；若設為 `OR`，所有詞彙則都會是選用的。

### `+` 和 `-` 運算子

若要更精細地控制必要與選用詞彙，您可以使用 `+` 和 `-` 運算子。`+` 運算子會使其後的詞彙成為必要詞彙，而 `-` 運算子則會排除其後的詞彙。

例如，查詢字串 `title: (gone +wind -turbines)` 指定在符合文件的標題中，詞彙 `gone` 為選用、詞彙 `wind` 必須出現，而詞彙 `turbines` 不得出現：

```json
GET /testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: (gone +wind -turbines)"
    }
  }
}
```
{% include copy-curl.html %}

此查詢會傳回兩份符合的文件：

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.5803332,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.5803332,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      },
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.21363801,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

上述查詢等同於下列布林查詢：

```json
GET testindex/_search
{
  "query": {
    "bool": {
      "must": {
        "match": {
          "title": "wind"
        }
      },
      "should": {
        "match": {
          "title": "gone"
        }
      },
      "must_not": {
        "match": {
          "title": "turbines"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

此布林查詢會傳回相同的文件，且相關性分數也相同。

### 傳統布林運算子

或者，您也可以使用下列布林運算子：`AND`、`&&`、`OR`、`||`、`NOT`、`!`。不過，這些運算子不遵循優先順序規則，因此在使用多個布林運算子時，您必須使用括號來指定優先順序。例如，查詢字串 `title: (gone +wind -turbines)` 可以使用布林運算子改寫如下：

`title: (((gone AND wind) OR wind) AND NOT turbines)`

執行下列包含改寫後查詢字串的查詢：

```json
GET testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: (((gone AND wind) OR wind) AND NOT turbines)"
    }
  }
}
```
{% include copy-curl.html %}

此查詢傳回的文件，與使用 `+` 和 `-` 運算子的查詢相同。不過，相符文件的相關性分數與先前的結果不同：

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.7683346,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.7683346,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      },
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.21363801,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

### 分組

使用括號將多個子句或詞彙分組為子查詢。例如，下列查詢會搜尋包含 `gone` 或 `rises` 這兩個字，且標題中必須包含 `wind` 這個字的文件：

```json
GET testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: ((gone OR rises) AND wind)"
    }
  }
}
```
{% include copy-curl.html %}

結果包含兩份相符的文件：

```json
{
  "took": 1,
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
    "max_score": 0.6594695,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.6594695,
        "_source": {
          "title": "The wind rises"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.5803332,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

您也可以使用分組來提升子查詢結果的權重，或將查詢目標設為指定的欄位，例如 `title:(gone AND wind) description:(historical film)^2`。

## 搜尋多個欄位

如果查詢字串未指定欄位名稱，查詢會搜尋 `default_field` 或 `fields` 參數中指定的欄位。如果您兩個參數都未提供，查詢會搜尋 `index.query.default_field` 索引設定中指定的欄位。此設定的預設值為 `*`，會搜尋所有適用於詞彙查詢的欄位，但不包括中繼資料欄位。您不能在同一個查詢中同時指定 `default_field` 和 `fields`。

若要搜尋多個欄位，請使用 `fields` 參數。當您提供 `fields` 參數時，查詢會被改寫為 `field_1: query OR field_2: query ...`。

例如，下列查詢會搜尋在 `title` 或 `description` 欄位中同時包含 `wind` 和 `film` 的文件：

```json
GET testindex/_search
{
  "query": {
    "query_string": {
      "fields": [ "title", "description" ],
      "query": "wind AND film"
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
  "took": 3,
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
    "max_score": 0.31876603,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.31876603,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

上述查詢等同於下列未提供 `fields` 參數的查詢：

```json
GET testindex/_search
{
  "query": {
    "query_string": {
      "query": "(title:wind OR description:wind) AND (title:film OR description:film)"
    }
  }
}
```
{% include copy-curl.html %}

查詢可搜尋的欄位數量受 `indices.query.bool.max_clause_count` 設定限制（預設值為 `1024`）。在包含大量欄位的索引中搜尋所有適用欄位，可能會耗用大量資源。如需詳細資訊，請參閱[索引的叢集設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/cluster-settings-for-indexes/#dynamic-settings)。
{: .note}

### 搜尋欄位的多個子欄位

若要搜尋某個欄位的所有內部欄位，您可以使用萬用字元。例如，若要搜尋 `title` 欄位的所有子欄位（在此範例中為 `title.english`），請使用下列查詢：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "fields" : ["title.*"],
      "query" : "rise AND wind"
    }
  }
}
```
{% include copy-curl.html %}

`title.english` 欄位使用 `english` 分析器，會將 `rises` 詞幹化為 `rise`，因此回應包含文件 1：

```json
{
  "took": 1,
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
    "max_score": 0.6594695,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.6594695,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

上述查詢等同於下列未提供 `fields` 參數的查詢（請注意，`*` 已使用 `\\` 逸出）：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "query" : "title.\\*: (rise AND wind)"
    }
  }
}
```
{% include copy-curl.html %}

### 提升欄位權重

由每個搜尋詞彙產生的子查詢，會使用帶有 `tie_breaker` 的 [`dis_max` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/) 加以合併。若要提升個別欄位的權重，請使用 `^` 運算子。例如，下列查詢會將 `title` 欄位的權重提升 2 倍：

```json
GET testindex/_search
{
  "query": {
    "query_string": {
      "fields": [ "title^2", "description" ],
      "query": "wind AND film"
    }
  }
}
```
{% include copy-curl.html %}

請將回應中的分數與前述 `fields` 範例中的分數進行比較：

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
    "max_score": 0.5067675,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.5067675,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

若要提升某個欄位所有子欄位的權重，請在萬用字元之後指定權重提升運算子：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "fields" : ["title", "title.*^2"],
      "query" : "rise AND wind"
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 1：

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
    "max_score": 1.318939,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 1.318939,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

### 多欄位搜尋的參數

搜尋多個欄位時，您可以將額外的選用參數 `type` 傳遞給 `query_string` 查詢。

參數 | 資料類型 | 說明
:--- | :--- | :---
`type` | 字串 | 決定 OpenSearch 如何執行查詢並為結果評分。有效值為 `best_fields`、`bool_prefix`、`most_fields`、`cross_fields`、`phrase` 和 `phrase_prefix`。預設為 `best_fields`。如需有效值的說明，請參閱[多重比對查詢類型]({{site.url}}{{site.baseurl}}/query-dsl/full-text/multi-match/#multi-match-query-types)。
`tie_breaker` | 浮點數 | 介於 0 到 1.0 之間的係數，用來為比對多個欄位的文件賦予更高權重。最佳比對欄位的分數會加上其他比對欄位的分數乘以 `tie_breaker` 的結果。對於 `best_fields`、`cross_fields`、`phrase` 和 `phrase_prefix` 類型，預設為 `0.0`；對於 `most_fields` 和 `bool_prefix` 類型，預設為 `1.0`。

## `query_string` 查詢中的同義詞

`query_string` 查詢支援使用 [`synonym_graph` 詞元篩選器]({{site.url}}{{site.baseurl}}/analyzers/token-filters/synonym-graph/)進行多詞彙同義詞擴展。若您使用 `synonym_graph` 詞元篩選器，OpenSearch 會為每個多詞彙同義詞建立一個[片語比對查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。

`auto_generate_synonyms_phrase_query` 參數指定是否要為多詞彙同義詞自動建立片語比對查詢。根據預設，`auto_generate_synonyms_phrase_query` 為 `true`，因此若您將 `ml, machine learning` 指定為同義詞並搜尋 `ml`，OpenSearch 會搜尋 `ml OR "machine learning"`。

或者，您可以使用連接詞（conjunction）比對多詞彙同義詞。若您將 `auto_generate_synonyms_phrase_query` 設為 `false`，OpenSearch 會搜尋 `ml OR (machine AND learning)`。

例如，以下查詢會搜尋文字 `ml models`，並指定不要為每個同義詞自動產生片語比對查詢。此查詢假設 `title` 欄位的搜尋分析器包含一個將 `ml, machine learning` 定義為同義詞的 `synonym_graph` 詞元篩選器：

```json
GET /testindex/_search
{
  "query": {
    "query_string": {
      "default_field": "title",
      "query": "ml models",
      "auto_generate_synonyms_phrase_query": false
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立以下布林查詢：`(ml OR (machine AND learning)) models`。

## 最少應比對數

`query_string` 查詢會以每個運算子為界分割查詢，並為整個輸入建立一個布林查詢。[`minimum_should_match` 參數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)指定文件必須比對的最少詞彙數，文件才會在搜尋結果中傳回。例如，以下查詢指定每個搜尋結果的 `description` 欄位必須至少比對兩個詞彙：

```json
GET /testindex/_search
{
  "query": {
    "query_string": {
      "fields": [
        "description"
      ],
      "query": "historical epic film",
      "minimum_should_match": 2
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立以下布林查詢：`(description:historical description:epic description:film)~2`。回應包含文件 2：

```json
{
  "took": 3,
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
    "max_score": 0.39229372,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.39229372,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

### 多欄位的最少應比對數

若您在 `query_string` 查詢中指定多個欄位，OpenSearch 會為指定的欄位建立 [`dis_max` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/)。若您未明確為查詢詞彙指定運算子，整個查詢文字會被視為一個子句。OpenSearch 會使用這個單一子句為每個欄位建立查詢。最終的布林查詢只包含一個對應所有欄位之 `dis_max` 查詢的子句，因此不會套用 `minimum_should_match` 參數。

例如，在以下查詢中，`historical epic heroic` 會被視為單一子句：

```json
GET /testindex/_search
{
  "query": {
    "query_string": {
      "fields": [
        "title",
        "description"
      ],
      "query": "historical epic heroic",
      "minimum_should_match": 2
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立以下布林查詢：`((description:historical description:epic description:heroic) | (title:historical title:epic title:heroic))`。文件 2 符合條件，因為其 `description` 欄位至少包含其中一個詞彙：

```json
{
  "took": 1,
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
    "max_score": 0.26152915,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.26152915,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

若您為查詢詞彙加上明確的運算子（`AND` 或 `OR`），每個詞彙都會被視為個別的子句，並可對其套用 `minimum_should_match` 參數。例如，在以下查詢中，`historical`、`epic` 和 `heroic` 會被視為個別的子句：

```json
GET /testindex/_search
{
  "query": {
    "query_string": {
      "fields": [
        "title",
        "description"
      ],
      "query": "historical OR epic OR heroic",
      "minimum_should_match": 2
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立以下布林查詢：`((description:historical | title:historical) (description:epic | title:epic) (description:heroic | title:heroic))~2`。此查詢會比對三個子句中的至少兩個。每個子句代表針對每個詞彙，在 `title` 和 `description` 兩個欄位上執行的 `dis_max` 查詢。文件 2 符合條件，因為其 `description` 欄位包含 `historical` 和 `epic`：

```json
{
  "took": 1,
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
    "max_score": 0.26152915,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.26152915,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

或者，為確保能套用 `minimum_should_match`，您可以將 `type` 參數設為 `cross_fields`。這表示在分析輸入文字時，使用相同分析器的欄位應分組在一起：

```json
GET /testindex/_search
{
  "query": {
    "query_string": {
      "fields": [
        "title",
        "description"
      ],
      "query": "historical epic heroic",
      "type": "cross_fields",
      "minimum_should_match": 2
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立以下布林查詢：`(blended(terms:[description:historical, title:historical]) blended(terms:[description:epic, title:epic]) blended(terms:[description:heroic, title:heroic]))~2`。每個子句都是一個混合查詢，會在兩個欄位中搜尋同一個詞彙，如同它們是單一欄位。回應包含文件 2：

```json
{
  "took": 1,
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
    "max_score": 0.26152915,
    "hits": [
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.26152915,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      }
    ]
  }
}
```

不過，若您使用不同的分析器，則必須在查詢中使用明確的運算子，以確保 `minimum_should_match` 參數會套用至每個詞彙。

## 參數

下表列出 `query_string` 查詢支援的參數。除了 `query` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的文字，其中可包含[查詢字串語法](#query-string-syntax)的運算式。必要。
`allow_leading_wildcard` | 布林值 | 指定是否允許 `*` 和 `?` 作為搜尋詞彙的第一個字元。預設為 `true`。
`analyze_wildcard` | 布林值 | 指定 OpenSearch 是否應使用完整分析器分析萬用字元詞彙。如需更多資訊，請參閱[萬用字元運算式](#wildcard-expressions)。預設為 `false`。
`analyzer` | 字串 | 用於將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/)。預設為每個搜尋欄位所對應的搜尋分析器。如果未對應任何分析器，則使用索引的預設分析器。
`auto_generate_synonyms_phrase_query` | 布林值 | 指定是否自動為多詞彙同義詞建立[片語比對查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。例如，如果您將 `ba, batting average` 指定為同義詞並搜尋 `ba`，OpenSearch 會搜尋 `ba OR "batting average"`（如果此選項為 `true`）或 `ba OR (batting AND average)`（如果此選項為 `false`）。預設為 `true`。
`boost` | 浮點數 | 以指定的乘數提升子句的權重。適用於在複合查詢中衡量子句的權重。[0, 1) 範圍內的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。 
`default_field` | 字串 | 查詢字串中未指定欄位時要搜尋的欄位。支援萬用字元。預設為 `index.query.default_field` 索引設定中指定的值，該設定的預設值為 `*`。`*` 值會搜尋所有適用於詞彙查詢的欄位，但不包括中繼資料欄位。適用的欄位不包括巢狀文件。搜尋所有適用的欄位可能是耗用大量資源的作業。一次可搜尋的欄位數目受 `indices.query.bool.max_clause_count` 設定限制（預設為 `1024`）。不能與 `fields` 一起使用。
`default_operator`| 字串 | 如果查詢字串包含多個搜尋詞彙，此參數決定文件必須符合所有詞彙（`AND`）還是只需符合其中一個詞彙（`OR`），才會被視為相符。有效值為：<br>- `OR`：字串 `to be` 會解譯為 `to OR be`<br>- `AND`：字串 `to be` 會解譯為 `to AND be`<br> 預設為 `OR`。
`enable_position_increments` | 布林值 | 當為 `true` 時，產生的查詢會考量位置增量。當移除停用詞後在詞彙之間留下不需要的「間隙」時，此設定很有用。預設為 `true`。
`escape` | 布林值 | 如果為 `true`，查詢字串中的所有[保留字元](#reserved-characters)都會逸出，因此會被視為字面字元。預設為 `false`。
`fields` | 字串陣列 | 要搜尋的欄位清單（例如 `"fields": ["title^4", "description"]`）。支援萬用字元。如果未指定，預設為 `index.query.default_field` 設定，該設定的預設值為 `["*"]`。不能與 `default_field` 一起使用。
`fuzziness` | 字串 | 當運算子後未指定編輯距離時，後接 `~` 運算子的詞彙所允許的最大編輯次數。有效值為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。預設為 `AUTO`。如需更多資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`fuzzy_max_expansions` | 正整數 | 查詢可擴展到的最大詞彙數目。模糊查詢會「擴展到」位於 `fuzziness` 所指定距離內的多個相符詞彙。接著 OpenSearch 會嘗試比對這些詞彙。預設為 `50`。
`fuzzy_prefix_length` | 整數 | 模糊比對時保持不變的開頭字元數目。預設為 `0`。
`fuzzy_rewrite` | 字串 | 決定 OpenSearch 如何重寫模糊查詢並計算其分數。如需有效值，請參閱[重寫參數]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。預設為 `top_terms_blended_freqs_<fuzzy_max_expansions>`。
`fuzzy_transpositions` | 布林值 | 將 `fuzzy_transpositions` 設為 `true`（預設）會在 `fuzziness` 選項的插入、刪除和替換作業之外，再加入相鄰字元互換。例如，如果 `fuzzy_transpositions` 為 true，`wind` 與 `wnid` 之間的距離為 1（互換「n」和「i」）；如果為 false，則距離為 2（刪除「n」，插入「n」）。如果 `fuzzy_transpositions` 為 false，`rewind` 和 `wnid` 與 `wind` 的距離相同（2），儘管從人的角度來看，`wnid` 明顯是打字錯誤。預設值適用於大多數使用案例。
`lenient` | 布林值 | 將 `lenient` 設為 `true` 會忽略查詢與文件欄位之間的資料類型不符。例如，查詢字串 `"8.2"` 可以符合類型為 `float` 的欄位。預設為 `false`。如果查詢會搜尋所有欄位（`*`），預設為 `true`。
`max_determinized_states` | 正整數 | 對於包含規則運算式的查詢字串（例如 `"query": "/wind.+?/"`），Lucene 可建立的「[狀態](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/util/automaton/Operations.html#DEFAULT_DETERMINIZE_WORK_LIMIT)」（一種複雜度的衡量方式）最大數目。數值越大，就允許使用越多記憶體的查詢。預設為 `10000`。
`minimum_should_match` | 正整數或負整數、正百分比或負百分比、組合 | 如果查詢字串包含多個搜尋詞彙，且您使用 `OR` 運算子，此參數表示文件必須符合的詞彙數目，才會被視為相符。例如，如果 `minimum_should_match` 為 2，`wind often rising` 不符合 `The Wind Rises.` 如果 `minimum_should_match` 為 `1`，則會符合。如需更多資訊，請參閱[最低應符合數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`phrase_slop` | 整數 | 相符字詞之間允許的最大字詞數目。如果 `phrase_slop` 為 2，片語中的相符字詞之間最多允許兩個字詞。位置互換的字詞詞距為 2。預設為 `0`（完全片語比對，相符字詞必須彼此相鄰）。
`quote_analyzer` | 字串 | 用於將查詢字串中加上引號的文字斷詞的分析器。對於加上引號的文字，會覆寫 `analyzer` 參數。預設為每個搜尋欄位所對應的 `search_quote_analyzer`。 
`quote_field_suffix` | 字串 | 此選項支援使用與非完全比對不同的分析方法來搜尋完全比對（以引號括住）。例如，如果 `quote_field_suffix` 為 `.exact`，而您在 `title` 欄位中搜尋 `\"lightly\"`，OpenSearch 會在 `title.exact` 欄位中搜尋字詞 `lightly`。第二個欄位可能使用不同的類型（例如 `keyword` 而非 `text`）或不同的分析器。  
`rewrite` | 字串 | 決定 OpenSearch 如何重寫多詞彙查詢（例如萬用字元、前綴和規則運算式查詢）並計算其分數。有效值為 `constant_score`、`constant_score_blended`、`constant_score_boolean`、`scoring_boolean`、`top_terms_N`、`top_terms_boost_N` 和 `top_terms_blended_freqs_N`。預設為 `constant_score_blended`。如需更多資訊，請參閱[重寫參數]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。
`time_zone` | 字串 | 查詢字串中日期值的時區。OpenSearch 會將這些值轉換為 UTC。請指定 UTC 時差（例如 `-05:00`）或 IANA 時區 ID（例如 `Asia/Tokyo`）。例如，對於包含日期範圍（例如 `"query": "release_date:[2012-01-01 TO 2014-01-01]"`）的查詢，請設定 `"time_zone": "-08:00"`。`time_zone` 參數不會變更[日期運算]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#date-math)中 `now` 的值，該值一律為目前的 UTC 時間。不過，此參數會套用至使用日期運算捨入的日期，例如 `now/d`。

查詢字串查詢可能會在內部轉換為[前綴查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/prefix/)。如果 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/#expensive-queries) 設為 `false`，則不會執行前綴查詢。如果啟用了 `index_prefixes`，則會忽略 `search.allow_expensive_queries` 設定，並建置及執行最佳化的查詢。
{: .important}

查詢字串的最大長度受 `search.query.max_query_string_length` 設定限制。如需更多資訊，請參閱[搜尋設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/search-settings/)。
{: .note}
