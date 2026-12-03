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

`query_string` 查詢會根據[查詢字串語法](#query-string-syntax)剖析查詢字串。您可以用它建立功能強大又簡潔的查詢，這些查詢可以包含萬用字元，也可以搜尋多個欄位。

使用 `query_string` 查詢進行的搜尋不會傳回巢狀文件。若要搜尋巢狀欄位，請使用 [`nested` 查詢]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/)。
{: .note}

查詢字串查詢的語法很嚴格，語法無效時會傳回錯誤。因此，它不適合用於搜尋方塊應用程式。如需較不嚴格的替代方案，請考慮使用 [`simple_query_string` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/simple-query-string/)。如果您不需要查詢語法支援，請使用 [`match` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/)。
{: .important}

## 查詢字串語法

查詢字串語法以 [Apache Lucene 查詢語法](https://lucene.apache.org/core/{{site.lucene_version}}/queryparser/org/apache/lucene/queryparser/classic/package-summary.html#package-description)為基礎。

您可以在下列情況中使用查詢字串語法：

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

1. 在 OpenSearch Dashboards 的 Discover 或 Dashboard 應用程式中關閉 DQL 時，如下圖所示。
  ![在 OpenSearch Dashboards Discover 中使用查詢字串語法]({{site.url}}{{site.baseurl}}/images/discover-lucene-syntax.png)
  
    DQL 和 Query string query (Lucene) 是 Discover 和 Dashboards 搜尋列中的兩種語言選項。若要比較這兩種語言選項，請參閱 [DQL 與查詢字串查詢快速參考]({{site.url}}{{site.baseurl}}/dashboards/dql/#dql-and-query-string-query-quick-reference)。
    {: .tip}

1. 使用 HTTP 請求查詢參數進行搜尋時，例如：
  ```json
    GET _search?q=wind
  ```

查詢字串由 _詞彙_ 和 _運算子_ 組成。詞彙是單一字詞（例如，在查詢 `wind rises` 中，詞彙為 `wind` 和 `rises`）。若多個詞彙以引號括住，系統會將它們視為一個片語，並依字詞出現的順序比對（例如 `"wind rises"`）。運算子（例如 `OR`、`AND` 和 `NOT`）指定用來解讀查詢字串中文字的布林邏輯。

本節的範例使用一個包含下列對應和文件的索引：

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

請使用反斜線（`\`）跳脫保留字元。傳送 JSON 請求時，請使用雙反斜線（`\\`）跳脫保留字元（由於反斜線字元本身也是保留字元，您必須以另一個反斜線跳脫反斜線）。
{: .tip}

例如，若要搜尋運算式 `2*3`，請指定查詢字串：`2\\*3`：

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

`>` 和 `<` 符號無法跳脫，它們會被解讀為範圍查詢。
{: .important}

## 空白字元與空查詢

空白字元不會被視為運算子。如果查詢字串為空，或僅包含空白字元，查詢不會傳回任何結果。

## 欄位名稱

請在冒號之前指定欄位名稱。下表列出包含欄位名稱的範例查詢。

`query_string` 查詢中的查詢 | Discover 中的查詢 | 文件符合的條件 | `testindex` 索引中符合的文件
:--- | :--- | :--- | :---
`title: wind` | `title: wind` | `title` 欄位包含字詞 `wind`。 | 1, 2
`title: (wind OR windy)` | `title: (wind OR windy)` | `title` 欄位包含字詞 `wind` 或字詞 `windy`。 | 1, 2, 3
`title: \"wind rises\"` | `title: "wind rises"` | `title` 欄位包含片語 `wind rises`。請使用反斜線跳脫引號。 | 1
`article\\ title: wind` | `article\ title: wind` | `article title` 欄位包含字詞 `wind`。請使用反斜線跳脫空格字元。 | 4
`title.\\*: rise` | `title.\*: rise` | 每個以 `title.` 開頭的欄位（在此範例中為 `title.english`）都包含字詞 `rise`。請使用反斜線跳脫萬用字元。 | 1
`_exists_: description` | `_exists_: description` | 欄位 `description` 存在。 | 2

## 萬用字元運算式

您可以使用特殊字元指定萬用字元運算式：`?` 代表單一字元，`*` 代表零個或多個字元。

#### 範例

下列查詢會搜尋標題包含字詞 `gone`，且描述包含以 `hist` 開頭之字詞的文件：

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

萬用字元查詢可能會使用大量記憶體，進而降低效能。位於字詞開頭的萬用字元（例如 `*cal`）成本最高，因為使用這類萬用字元比對文件時，必須檢查索引中的所有詞彙。若要停用前置萬用字元，請將 `allow_leading_wildcard` 設為 `false`。
{: .warning}

為了提高效率，`*` 這類純萬用字元會被改寫為 `exists` 查詢。因此，`description: *` 萬用字元會比對 `description` 欄位含有空字串的文件，但不會比對 `description` 欄位不存在或其值為 `null` 的文件。

如果您將 `analyze_wildcard` 設為 `true`，OpenSearch 會分析以 `*` 結尾的查詢（例如 `hist*`）。OpenSearch 接著會以分析產生的詞元建立布林查詢：前 n-1 個詞元採用完全比對，最後一個詞元採用前綴比對。

## 規則運算式

若要在查詢字串中指定規則運算式模式，請用正斜線（`/`）括住模式，例如 `title: /w[a-z]nd/`。

`allow_leading_wildcard` 參數不適用於規則運算式。例如，`/.*d/` 這樣的查詢字串會檢查索引中的所有詞彙。
{: .important}

## 模糊比對

您可以使用 `~` 運算子執行模糊查詢，例如 `title: rise~`。

此查詢會搜尋包含相似詞彙的文件，也就是與搜尋詞彙的差異在允許的最大編輯距離之內。編輯距離的定義是 [Damerau-Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)，用來計算將一個詞彙變更為另一個詞彙所需的單一字元變更次數（插入、刪除、替換或換位）。

預設編輯距離 2 應可涵蓋 80% 的拼字錯誤。若要變更預設編輯距離，請在 `~` 運算子之後指定新的編輯距離。例如，若要將編輯距離設為 `1`，請使用查詢 `title: rise~1`。

請勿混用模糊運算子和萬用字元運算子。如果您同時指定模糊運算子和萬用字元運算子，其中一個運算子不會套用。例如，如果您搜尋 `wnid*~1`，系統會套用萬用字元運算子 `*`，但不會套用模糊運算子 `~1`。
{: .important}

## 鄰近查詢

鄰近查詢（proximity query）不要求搜尋片語依照指定的順序出現。它允許片語中的字詞以不同的順序出現，或由其他字詞分隔。鄰近查詢會指定片語中字詞的最大編輯距離。例如，下列查詢在比對指定片語中的字詞時，允許編輯距離為 4：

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

當 OpenSearch 比對文件時，文件中的字詞越接近查詢中指定的字詞順序（編輯距離越小），該文件的相關性分數就越高。  

## 範圍

若要為數值、字串或日期欄位指定範圍，請使用方括號（`[min TO max]`）表示包含邊界的範圍，使用大括號（`{min TO max}`）表示不包含邊界的範圍。您也可以混用方括號與大括號，以包含或排除下限與上限（例如 `{min TO max]`）。 

日期範圍中的日期必須以您對應包含該日期的欄位時所使用的格式提供。如需支援的日期格式詳細資訊，請參閱[格式]({{site.url}}{{site.baseurl}}/opensearch/supported-field-types/date/#formats)。

下表提供範圍語法範例。

資料類型 | 查詢 | 查詢字串
:--- | :--- | :---
數值 | 帳號為 1 到 15（含）的文件。 | `account_number: [1 TO 15]` 或 <br> `account_number: (>=1 AND <=15)` 或 <br> `account_number: (+>=1 +<=15)`
| 帳號為 15 以上的文件。 | `account_number: [15 TO *]` 或 <br> `account_number: >=15`（注意 `>=` 符號後面沒有空格）
字串 | 姓氏介於 Bates（含）到 Duke（不含）之間的文件。 | `lastname: [Bates TO Duke}` 或 <br> `lastname: (>=Bates AND <Duke)`
| 姓氏依字母順序排在 Bates 之前的文件。 | `lastname: {* TO Bates}` 或 <br> `lastname: <Bates`（注意 `<` 符號後面沒有空格）
日期 | 發行日期介於 03/21/2023 與 09/25/2023 之間（含）的文件。 | `release_date: [03/21/2023 TO 09/25/2023]`

除了在查詢字串中指定範圍之外，您也可以使用[範圍查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/range/)，其語法更為可靠。
{: .tip}

## 提升權重

使用插入符號（`^`）提升運算子，以倍數提升文件的相關性分數。[0, 1) 範圍內的值會降低相關性，大於 1 的值則會提高相關性。預設值為 `1`。 

下表提供提升權重範例。

類型 | 說明 | 查詢字串
:--- | :--- | :---
字詞提升 | 尋找所有包含字詞 `street` 的地址，並提升包含字詞 `Madison` 的地址。 | `address: Madison^2 street`
片語提升 | 尋找標題包含片語 `wind rises` 的文件，並將其提升 2 倍。 | `title: \"wind rises\"^2` 
| 尋找標題包含字詞 `wind rises` 的文件，並將包含片語 `wind rises` 的文件提升 2 倍。 | `title: (wind rises)^2`

## 布林運算子

當您在查詢中提供搜尋詞彙時，查詢預設會傳回至少包含其中一個所提供詞彙的文件。您可以使用 `default_operator` 參數為所有詞彙指定運算子。因此，如果您將 `default_operator` 設定為 `AND`，則所有詞彙都是必要的；如果您將其設定為 `OR`，則所有詞彙都是選用的。 

### `+` 與 `-` 運算子

如果您想更精細地控制必要與選用的詞彙，可以使用 `+` 與 `-` 運算子。`+` 運算子會使其後的詞彙成為必要詞彙，而 `-` 運算子則會排除其後的詞彙。

例如，查詢字串 `title: (gone +wind -turbines)` 指定在相符文件的標題中，詞彙 `gone` 為選用，詞彙 `wind` 必須出現，而詞彙 `turbines` 不得出現：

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

此查詢傳回兩份相符的文件：

```json
{
  "_index": "testindex",
  "_id": "2",
  "_score": 1.3159468,
  "_source": {
    "title": "Gone with the wind",
    "description": "A 1939 American epic historical film"
  }
},
{
  "_index": "testindex",
  "_id": "1",
  "_score": 0.3438858,
  "_source": {
    "title": "The wind rises"
  }
}
```

前述查詢等同於下列布林查詢：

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

### 傳統布林運算子

或者，您也可以使用下列布林運算子：`AND`、`&&`、`OR`、`||`、`NOT`、`!`。但是，這些運算子不遵循優先順序規則，因此使用多個布林運算子時，您必須使用括號來指定優先順序。例如，查詢字串 `title: (gone +wind -turbines)` 可以使用布林運算子改寫如下：

`title: ((gone AND wind) OR wind) AND NOT turbines`

執行下列包含改寫後查詢字串的查詢：

```json
GET testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: ((gone AND wind) OR wind) AND NOT turbines"
    }
  }
}
```
{% include copy-curl.html %}

此查詢傳回的結果與使用 `+` 和 `-` 運算子的查詢相同。但請注意，相符文件的相關性分數與先前結果中的不同：

```json
{
  "_index": "testindex",
  "_id": "2",
  "_score": 1.6166971,
  "_source": {
    "title": "Gone with the wind",
    "description": "A 1939 American epic historical film"
  }
},
{
  "_index": "testindex",
  "_id": "1",
  "_score": 0.3438858,
  "_source": {
    "title": "The wind rises"
  }
}
```
{% include copy-curl.html %}

### 分組

使用括號將多個子句或詞彙分組為子查詢。例如，下列查詢會搜尋包含字詞 `gone` 或 `rises`，且標題中必須包含字詞 `wind` 的文件：

```json
GET testindex/_search
{
 "query": {
    "query_string": {
      "query": "title: (gone OR rises) AND wind"
    }
  }
}
```

結果包含兩份相符的文件：

```json
{
  "_index": "testindex",
  "_id": "1",
  "_score": 1.5046883,
  "_source": {
    "title": "The wind rises"
  }
},
{
  "_index": "testindex",
  "_id": "2",
  "_score": 1.3159468,
  "_source": {
    "title": "Gone with the wind",
    "description": "A 1939 American epic historical film"
  }
}
```

您也可以使用分組來提升子查詢結果，或針對指定的欄位，例如 `title:(gone AND wind) description:(historical film)^2`。

## 搜尋多個欄位

若要搜尋多個欄位，請使用 `fields` 參數。當您提供 `fields` 參數時，查詢會被改寫為 `field_1: query OR field_2: query ...`。 

例如，下列查詢會在 `title` 和 `description` 欄位中搜尋詞彙 `wind` 或 `film`：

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

前述查詢等同於下列未提供 `fields` 參數的查詢：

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

### 搜尋欄位的多個子欄位

若要搜尋某個欄位的所有內部欄位，您可以使用萬用字元。例如，若要搜尋 `address` 欄位內的所有子欄位，請使用下列查詢：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "fields" : ["address.*"],
      "query" : "New AND (York OR Jersey)"
    }
  }
}
```
{% include copy-curl.html %}

上述查詢等同於下列未提供 `fields` 參數的查詢（請注意，`*` 是以 `\\` 逸出）：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "query" : "address.\\*: New AND (York OR Jersey)"
    }
  }
}
```

### 提升權重

從每個搜尋詞彙產生的子查詢會使用帶有 `tie_breaker` 的 [`dis_max` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/)加以結合。若要提升個別欄位的權重，請使用 `^` 運算子。例如，下列查詢會將 `title` 欄位的權重提升 2 倍：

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

若要提升某個欄位所有子欄位的權重，請在萬用字元之後指定提升運算子：

```json
GET /testindex/_search
{
  "query": {
    "query_string" : {
      "fields" : ["work_address", "address.*^2"],
      "query" : "New AND (York OR Jersey)"
    }
  }
}
```

### 多欄位搜尋的參數

搜尋多個欄位時，您可以將額外的選用 `type` 參數傳遞給 `query_string` 查詢。

參數 | 資料類型 | 說明
:--- | :--- | :---
`type` | 字串 | 決定 OpenSearch 執行查詢及為結果計分的方式。有效值為 `best_fields`、`bool_prefix`、`most_fields`、`cross_fields`、`phrase` 和 `phrase_prefix`。預設為 `best_fields`。如需有效值的說明，請參閱[多重比對查詢類型]({{site.url}}{{site.baseurl}}/query-dsl/full-text/multi-match/#multi-match-query-types)。

## `query_string` 查詢中的同義詞

`query_string` 查詢支援使用 `synonym_graph` 詞元篩選器進行多詞彙同義詞擴充。如果您使用 `synonym_graph` 詞元篩選器，OpenSearch 會為每個同義詞建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。

`auto_generate_synonyms_phrase_query` 參數指定是否要為多詞彙同義詞自動建立比對片語查詢。預設情況下，`auto_generate_synonyms_phrase_query` 為 `true`，因此如果您將 `ml, machine learning` 指定為同義詞並搜尋 `ml`，OpenSearch 會搜尋 `ml OR "machine learning"`。

或者，您也可以使用連接詞比對多詞彙同義詞。如果您將 `auto_generate_synonyms_phrase_query` 設為 `false`，OpenSearch 會搜尋 `ml OR (machine AND learning)`。

例如，下列查詢會搜尋文字 `ml models`，並指定不為每個同義詞自動產生比對片語查詢：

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

對於此查詢，OpenSearch 會建立下列布林查詢：`(ml OR (machine AND learning)) models`。

## 最少應比對數

`query_string` 查詢會依每個運算子分割查詢，並為整個輸入建立布林查詢。[`minimum_should_match` 參數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)指定文件必須比對的最少詞彙數，才會在搜尋結果中傳回。例如，下列查詢指定每個搜尋結果的 `description` 欄位必須至少比對兩個詞彙：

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

對於此查詢，OpenSearch 會建立下列布林查詢：`(description:historical description:epic description:film)~2`。

### 多欄位的最少應比對數

如果您在 `query_string` 查詢中指定多個欄位，OpenSearch 會為指定的欄位建立 [`dis_max` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/)。如果您未明確為查詢詞彙指定運算子，整個查詢文字會被視為一個子句。OpenSearch 會使用這個單一子句為每個欄位建立查詢。最終的布林查詢包含單一子句，對應所有欄位的 `dis_max` 查詢，因此不會套用 `minimum_should_match` 參數。

例如，在下列查詢中，`historical epic heroic` 會被視為單一子句：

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

對於此查詢，OpenSearch 會建立下列布林查詢：`((title:historical title:epic title:heroic) | (description:historical description:epic description:heroic))`。

如果您在查詢詞彙中加入明確的運算子（`AND` 或 `OR`），每個詞彙都會被視為個別子句，並可對其套用 `minimum_should_match` 參數。例如，在下列查詢中，`historical`、`epic` 和 `heroic` 會被視為個別子句：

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

對於此查詢，OpenSearch 會建立下列布林查詢：`((title:historical | description:historical) (description:epic | title:epic) (description:heroic | title:heroic))~2`。此查詢會比對三個子句中的至少兩個。每個子句代表針對每個詞彙，在 `title` 和 `description` 兩個欄位上執行的 `dis_max` 查詢。

或者，若要確保可以套用 `minimum_should_match`，您可以將 `type` 參數設為 `cross_fields`。這表示在分析輸入文字時，使用相同分析器的欄位應該分組在一起：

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

對於此查詢，OpenSearch 會建立下列布林查詢：`((title:historical | description:historical) (description:epic | title:epic) (description:heroic | title:heroic))~2`。

然而，如果您使用不同的分析器，就必須在查詢中使用明確的運算子，以確保 `minimum_should_match` 參數會套用至每個詞彙。

## 參數

下表列出 `query_string` 查詢支援的參數。除了 `query` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的文字，可包含[查詢字串語法](#query-string-syntax)中的運算式。必要。
`allow_leading_wildcard` | 布林值 | 指定是否允許 `*` 和 `?` 作為搜尋詞彙的第一個字元。預設為 `true`。
`analyze_wildcard` | 布林值 | 指定 OpenSearch 是否應嘗試分析萬用字元詞彙。預設為 `false`。
`analyzer` | 字串 | 用於將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為針對 `default_field` 指定的索引時間分析器。若未針對 `default_field` 指定分析器，則 `analyzer` 為索引的預設分析器。如需 `index.query.default_field` 的詳細資訊，請參閱[動態索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/#dynamic-index-settings)。
`auto_generate_synonyms_phrase_query` | 布林值 | 指定是否為多詞彙同義詞自動建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。例如，若您將 `ba, batting average` 指定為同義詞並搜尋 `ba`，OpenSearch 會搜尋 `ba OR "batting average"`（若此選項為 `true`）或 `ba OR (batting AND average)`（若此選項為 `false`）。預設為 `true`。
`boost` | 浮點數 | 依指定的乘數提升子句的權重。適用於在複合查詢中衡量子句的權重。[0, 1) 範圍內的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。 
`default_field` | 字串 | 查詢字串中未指定欄位時要搜尋的欄位。支援萬用字元。預設為 `index.query. Default_field` 索引設定中指定的值。預設情況下，`index.query. Default_field` 為 `*`，表示擷取所有適用詞彙查詢的欄位，並篩除中繼資料欄位。若未指定 `prefix`，擷取出的欄位會合併為一個查詢。適用的欄位不包含巢狀文件。搜尋所有適用的欄位可能會耗用大量資源。`indices.query.bool.max_clause_count` 搜尋設定定義了一次可查詢的欄位數與詞彙數乘積的最大值。`indices.query.bool.max_clause_count` 的預設值為 1,024。
`default_operator`| 字串 | 若查詢字串包含多個搜尋詞彙，此參數決定文件需符合所有詞彙（`AND`）或僅需符合一個詞彙（`OR`）才會被視為相符。有效值為：<br>- `OR`：字串 `to be` 會被解譯為 `to OR be`<br>- `AND`：字串 `to be` 會被解譯為 `to AND be`<br> 預設為 `OR`。
`enable_position_increments` | 布林值 | 若為 `true`，產生的查詢會考量位置增量。當移除停用詞後在詞彙之間留下不需要的「間隙」時，此設定很有用。預設為 `true`。
`fields` | 字串陣列 | 要搜尋的欄位清單（例如 `"fields": ["title^4", "description"]`）。支援萬用字元。若未指定，則預設為 `index.query. Default_field` 設定，該設定的預設值為 `["*"]`。
`fuzziness` | 字串 | 後接 `~` 運算子的詞彙所允許的最大編輯次數，可指定為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。預設為 `AUTO`。如需詳細資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`fuzzy_max_expansions` | 正整數 | 查詢可擴展到的最大詞彙數。模糊查詢會「擴展」為多個相符詞彙，這些詞彙須在 `fuzziness` 指定的距離內。接著 OpenSearch 會嘗試比對這些詞彙。預設為 `50`。
`fuzzy_transpositions` | 布林值 | 將 `fuzzy_transpositions` 設為 `true`（預設）時，會在 `fuzziness` 選項的插入、刪除和替換操作之外，加入相鄰字元互換。例如，若 `fuzzy_transpositions` 為 true，`wind` 與 `wnid` 之間的距離為 1（互換「n」和「i」）；若為 false，距離則為 2（刪除「n」，再插入「n」）。若 `fuzzy_transpositions` 為 false，`rewind` 和 `wnid` 與 `wind` 的距離相同（2），儘管從人的角度來看，`wnid` 顯然是錯字。預設值適合大多數使用案例。
`lenient` | 布林值 | 將 `lenient` 設為 `true` 會忽略查詢與文件欄位之間的資料類型不符。例如，查詢字串 `"8.2"` 可以比對類型為 `float` 的欄位。預設為 `false`。
`max_determinized_states` | 正整數 | Lucene 可為包含規則運算式（例如 `"query": "/wind.+?/"`）的查詢字串建立的「[狀態](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/util/automaton/Operations.html#DEFAULT_DETERMINIZE_WORK_LIMIT)」（一種複雜度衡量指標）最大數量。數值越大，允許查詢使用越多記憶體。預設為 10,000。
`minimum_should_match` | 正整數或負整數、正百分比或負百分比、組合 | 若查詢字串包含多個搜尋詞彙且您使用 `or` 運算子，此參數為文件需符合的詞彙數，文件才會被視為相符。例如，若 `minimum_should_match` 為 2，`wind often rising` 不符合 `The Wind Rises.`。若 `minimum_should_match` 為 `1`，則會符合。如需詳細資訊，請參閱[最低應符合數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`phrase_slop` | 整數 | 相符字詞之間允許的最多詞數。若 `phrase_slop` 為 2，則片語中相符字詞之間最多允許兩個詞。順序互換的字詞，其詞距為 2。預設為 `0`（精確片語比對，相符字詞必須彼此相鄰）。
`quote_analyzer` | 字串 | 用於將查詢字串中加上引號的文字斷詞的分析器。針對加上引號的文字覆寫 `analyzer` 參數。預設為針對 `default_field` 指定的 `search_quote_analyzer`。 
`quote_field_suffix` | 字串 | 此選項支援使用與非精確比對不同的分析方法，來搜尋精確比對（以引號括住）。例如，若 `quote_field_suffix` 為 `.exact`，且您在 `title` 欄位中搜尋 `\"lightly\"`，OpenSearch 會在 `title.exact` 欄位中搜尋字詞 `lightly`。第二個欄位可能使用不同的類型（例如使用 `keyword` 而非 `text`）或不同的分析器。  
`rewrite` | 字串 | 決定 OpenSearch 如何重寫多詞彙查詢並計算分數。有效值為 `constant_score`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 和 `top_terms_blended_freqs_N`。預設為 `constant_score`。
`time_zone` | 字串 | 指定所需時區相對於 `UTC` 的偏移時數。若查詢字串包含日期範圍，您需要指定時區偏移數。例如，若查詢的日期範圍為 `"query": "wind rises release_date[2012-01-01 TO 2014-01-01]"`，請設定 `time_zone": "-08:00"`。用於指定偏移時數的預設時區格式為 `UTC`。

查詢字串查詢可能會在內部轉換為[前綴查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/prefix/)。若 [`search.allow_expensive_queries`]({{site.url}}{{site.baseurl}}/query-dsl/index/#expensive-queries) 設為 `false`，則不會執行前綴查詢。若啟用 `index_prefixes`，則會忽略 `search.allow_expensive_queries` 設定，並建置及執行最佳化的查詢。
{: .important}
