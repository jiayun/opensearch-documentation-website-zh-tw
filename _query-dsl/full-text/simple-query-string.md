---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "簡易查詢字串"
parent: Full-text queries
nav_order: 70
---

# 簡易查詢字串查詢

`simple_query_string` 查詢會使用[簡易語法](#simple-query-string-syntax)剖析查詢字串，此語法支援 `+`、`|` 和 `-` 等運算子。簡易查詢字串查詢的語法比[查詢字串查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)寬鬆，因為它會捨棄字串中任何無效的部分，且不會因語法無效而傳回錯誤。因此，它適合用於搜尋方塊應用程式。

此查詢會根據運算子將查詢字串分割為詞彙。剖析完成後，查詢會個別分析每個詞彙，然後傳回相符的文件。

下列範例使用 `testindex` 索引，其中包含具有 `title` 欄位的文件。若要建立此索引，請依照[查詢字串查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/#query-string-syntax)中的步驟操作。此查詢會在 `title` 欄位中搜尋詞距為 2 的片語 `rises wind`（也會比對順序相反的字詞），或搜尋與 `ctiy` 的編輯距離在 1 以內的詞彙：

```json
GET testindex/_search
{
  "query": {
    "simple_query_string": {
      "query": "\"rises wind\"~2 | ctiy~1",
      "fields": ["title"]
    }
  }
}
```
{% include copy-curl.html %}

回應包含與模糊詞彙相符的文件 3（`Windy city`），以及與片語相符的文件 1（`The wind rises`）：

```json
{
  "took": 11,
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
    "max_score": 0.38716945,
    "hits": [
      {
        "_index": "testindex",
        "_id": "3",
        "_score": 0.38716945,
        "_source": {
          "title": "Windy city"
        }
      },
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.31539845,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

## 簡易查詢字串語法

查詢字串由 _詞彙_ 和 _運算子_ 組成。詞彙是單一字詞（例如，在查詢 `wind rises` 中，詞彙為 `wind` 和 `rises`）。若多個詞彙以引號括住，則會被視為一個片語，其中的字詞會依照出現的順序比對（例如 `"wind rises"`）。`+`、`|` 和 `-` 等運算子用於指定解讀查詢字串中文字時所使用的布林邏輯。

簡易查詢字串語法不支援在查詢字串中使用欄位名稱。若要指定要搜尋的欄位，請使用 `fields` 參數。

## 運算子

簡易查詢字串語法支援下列運算子。

運算子 | 說明
:--- | :---
`+` | 作用等同 `AND` 運算子。
`|` | 作用等同 `OR` 運算子。
`*` | 用於詞彙結尾時，表示前綴查詢。
`"` | 將多個詞彙包裝成片語（例如 `"wind rises"`）。
`(`, `)` | 包住子句以設定優先順序（例如 `wind + (rises | rising)`）。
`~n` | 用於詞彙之後時（例如 `wnid~2`），設定比對時的編輯距離（`fuzziness`）。若未指定 `n`，編輯距離為 `2`。如需詳細資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。用於片語之後時，則設定 `slop`，也就是相符字詞之間允許的最大位置數。
`-` | 否定該詞彙。

上述所有運算子都是保留字元。若要將它們視為原始字元而非運算子，請以反斜線逸出。傳送 JSON 請求時，請使用 `\\` 逸出保留字元（由於反斜線字元本身也是保留字元，您必須以另一個反斜線逸出反斜線）。

在簡易查詢字串語法中，`AND`、`OR` 和 `NOT` 這些字詞不是運算子。查詢會將它們視為搜尋詞彙。
{: .note}

## 預設運算子

預設運算子為 `OR`（除非您將 `default_operator` 設為 `AND`）。預設運算子決定整體的查詢行為。例如，假設有一個包含下列文件的索引：

```json
PUT /customers/_doc/1
{
  "first_name":"Amber",
  "last_name":"Duke",
  "address":"880 Holmes Lane"
}
```
{% include copy-curl.html %}

```json
PUT /customers/_doc/2
{
  "first_name":"Hattie",
  "last_name":"Bond",
  "address":"671 Bristol Street"
}
```
{% include copy-curl.html %}

```json
PUT /customers/_doc/3
{
  "first_name":"Nanette",
  "last_name":"Bates",
  "address":"789 Madison St"
}
```
{% include copy-curl.html %}

```json
PUT /customers/_doc/4
{
  "first_name":"Dale",
  "last_name":"Amber",
  "address":"467 Hutchinson Court"
}
```
{% include copy-curl.html %}

下列查詢嘗試尋找地址包含 `street` 或 `st` 字詞，且不包含 `madison` 字詞的文件：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string": {
      "fields": [ "address" ],
      "query": "street st -madison"
    }
  }
}
```
{% include copy-curl.html %}

然而，結果不只包含預期的文件，而是包含全部四份文件：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 1.5472603,
    "hits": [
      {
        "_index": "customers",
        "_id": "2",
        "_score": 1.5472603,
        "_source": {
          "first_name": "Hattie",
          "last_name": "Bond",
          "address": "671 Bristol Street"
        }
      },
      {
        "_index": "customers",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "first_name": "Amber",
          "last_name": "Duke",
          "address": "880 Holmes Lane"
        }
      },
      {
        "_index": "customers",
        "_id": "4",
        "_score": 1.0,
        "_source": {
          "first_name": "Dale",
          "last_name": "Amber",
          "address": "467 Hutchinson Court"
        }
      },
      {
        "_index": "customers",
        "_id": "3",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Nanette",
          "last_name": "Bates",
          "address": "789 Madison St"
        }
      }
    ]
  }
}
```
</details>

由於預設運算子為 `OR`，此查詢會包含含有 `street` 或 `st` 字詞的文件（文件 2 和 3），以及不含 `madison` 字詞的文件（文件 1 和 4）。

若要正確表達查詢意圖，請在 `-madison` 前面加上 `+`：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string": {
      "fields": [ "address" ],
      "query": "street st +-madison"
    }
  }
}
```
{% include copy-curl.html %}

回應包含文件 2：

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
    "max_score": 1.5472603,
    "hits": [
      {
        "_index": "customers",
        "_id": "2",
        "_score": 1.5472603,
        "_source": {
          "first_name": "Hattie",
          "last_name": "Bond",
          "address": "671 Bristol Street"
        }
      }
    ]
  }
}
```

或者，將 `AND` 指定為預設運算子，並以析取方式組合 `street` 和 `st` 這兩個字詞：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string": {
      "fields": [ "address" ],
      "query": "st|street -madison",
      "default_operator": "AND"
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會傳回文件 2：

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
    "max_score": 1.5472603,
    "hits": [
      {
        "_index": "customers",
        "_id": "2",
        "_score": 1.5472603,
        "_source": {
          "first_name": "Hattie",
          "last_name": "Bond",
          "address": "671 Bristol Street"
        }
      }
    ]
  }
}
```

## 限制運算子

若要限制簡單查詢字串剖析器支援的運算子，請在 `flags` 參數中加入您要支援的運算子，並以 `|` 分隔。例如，下列查詢僅啟用 `OR`、`AND` 和 `FUZZY` 運算子：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string": {
      "fields": [ "address" ],
      "query": "bristol | madison +stre~2",
      "flags": "OR|AND|FUZZY"
    }
  }
}
```
{% include copy-curl.html %}

此查詢會比對包含 `bristol` 或 `madison`，且包含與 `stre` 編輯距離在 2 以內之詞彙（`street` 或 `st`）的文件：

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.82089055,
    "hits": [
      {
        "_index": "customers",
        "_id": "2",
        "_score": 0.82089055,
        "_source": {
          "first_name": "Hattie",
          "last_name": "Bond",
          "address": "671 Bristol Street"
        }
      },
      {
        "_index": "customers",
        "_id": "3",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Nanette",
          "last_name": "Bates",
          "address": "789 Madison St"
        }
      }
    ]
  }
}
```

若您從 `flags` 參數中移除 `FUZZY`，查詢會將 `~` 視為一般字元。分析器會將 `stre~2` 拆分為詞彙 `stre` 和 `2`，而查詢不會傳回任何文件。

下表列出所有可用的運算子旗標。

旗標 | 說明
:--- | :--- 
`ALL`（預設） | 啟用所有運算子。 
`AND` | 啟用 `+`（`AND`）運算子。 
`ESCAPE` | 啟用 `\` 作為逸出字元。 
`FUZZY` | 啟用字詞後的 `~n` 運算子，其中 `n` 為表示比對時所允許編輯距離的整數。
`NEAR` | 啟用片語後的 `~n` 運算子，其中 `n` 為相符詞元之間允許的最大位置數。與 `SLOP` 相同。 
`NONE` | 停用所有運算子。 
`NOT` | 啟用 `-`（`NOT`）運算子。 
`OR` | 啟用 `|`（`OR`）運算子。 
`PHRASE` | 啟用用於片語搜尋的 `"`（引號）。 
`PRECEDENCE` | 啟用用於設定運算子優先順序的 `(` 和 `)`（括號）運算子。 
`PREFIX` | 啟用 `*`（前綴）運算子。 
`SLOP` | 啟用片語後的 `~n` 運算子，其中 `n` 為相符詞元之間允許的最大位置數。與 `NEAR` 相同。 
`WHITESPACE` | 啟用空白字元作為分割文字的字元。 

## 萬用字元運算式

您可以使用 `*` 特殊字元指定萬用字元運算式，此字元可取代零個或多個字元。例如，下列查詢會在所有以 `name` 結尾的欄位中搜尋：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string" : {
      "query":    "Amber Bond",
      "fields": [ "*name" ] 
    }
  }
}
```
{% include copy-curl.html %}

此查詢會搜尋 `first_name` 和 `last_name` 欄位。回應包含含有 `Amber` 的文件 1 和 4，以及含有 `Bond` 的文件 2：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 3,
      "relation": "eq"
    },
    "max_score": 0.54726034,
    "hits": [
      {
        "_index": "customers",
        "_id": "1",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Amber",
          "last_name": "Duke",
          "address": "880 Holmes Lane"
        }
      },
      {
        "_index": "customers",
        "_id": "2",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Hattie",
          "last_name": "Bond",
          "address": "671 Bristol Street"
        }
      },
      {
        "_index": "customers",
        "_id": "4",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Dale",
          "last_name": "Amber",
          "address": "467 Hutchinson Court"
        }
      }
    ]
  }
}
```
</details>

## 提升權重

使用插入號（`^`）提升運算子，以乘數提升欄位的相關性分數。介於 [0, 1) 範圍的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。 

例如，下列查詢會搜尋 `first_name` 和 `last_name` 欄位，並將 `first_name` 欄位中的相符項目提升 2 倍：

```json
GET /customers/_search
{
  "query": {
    "simple_query_string" : {
      "query":    "Amber",
      "fields": [ "first_name^2", "last_name" ] 
    }
  }
}
```
{% include copy-curl.html %}

在 `first_name` 欄位中包含 `Amber` 的文件 1，其相關性分數高於在 `last_name` 欄位中包含 `Amber` 的文件 4：

```json
{
  "took": 0,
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
    "max_score": 1.0945207,
    "hits": [
      {
        "_index": "customers",
        "_id": "1",
        "_score": 1.0945207,
        "_source": {
          "first_name": "Amber",
          "last_name": "Duke",
          "address": "880 Holmes Lane"
        }
      },
      {
        "_index": "customers",
        "_id": "4",
        "_score": 0.54726034,
        "_source": {
          "first_name": "Dale",
          "last_name": "Amber",
          "address": "467 Hutchinson Court"
        }
      }
    ]
  }
}
```

## 多位置詞元

對於多位置詞元，簡易查詢字串會建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。因此，若您將 `ml, machine learning` 指定為同義詞並搜尋 `ml`，OpenSearch 會搜尋 `ml OR "machine learning"`。 

或者，您也可以使用合取比對多位置詞元。若您將 `auto_generate_synonyms_phrase_query` 設為 `false`，OpenSearch 會搜尋 `ml OR (machine AND learning)`。 

例如，下列查詢會搜尋文字 `ml models`，並指定不要為每個同義詞自動產生比對片語查詢。此查詢假設 `title` 欄位的搜尋分析器包含將 `ml, machine learning` 定義為同義詞的 [`synonym_graph` 詞元篩選器]({{site.url}}{{site.baseurl}}/analyzers/token-filters/synonym-graph/)：

```json
GET /testindex/_search
{
  "query": {
    "simple_query_string": {
      "fields": ["title"],
      "query": "ml models",
      "auto_generate_synonyms_phrase_query": false
    }
  }
}
```
{% include copy-curl.html %}

針對此查詢，OpenSearch 會建立下列布林查詢：`(ml OR (machine AND learning)) models`。

## 參數

下表列出 `simple_query_string` 查詢支援的頂層參數。除了 `query` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query`| 字串 | 用於搜尋的文字，可能包含[簡單查詢字串語法](#simple-query-string-syntax)中的運算式。必要。
`analyze_wildcard` | 布林值 | 指定 OpenSearch 是否應嘗試分析萬用字元詞彙。預設為 `false`。
`analyzer` | 字串 | 用於將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/)。預設為每個搜尋欄位所對應的搜尋分析器。若未對應任何分析器，則使用索引的預設分析器。
`auto_generate_synonyms_phrase_query` | 布林值 | 指定是否自動為多詞彙同義詞建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。預設為 `true`。
`boost` | 浮點數 | 以指定的乘數提升子句權重。適用於在複合查詢中衡量子句的權重。介於 [0, 1) 範圍的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。
`default_operator`| 字串 | 若查詢字串包含多個搜尋詞彙，此參數指定文件須符合所有詞彙（`AND`）或僅須符合一個詞彙（`OR`）才會被視為相符。有效值為：<br>- `OR`：字串 `to be` 會被解譯為 `to OR be`<br>- `AND`：字串 `to be` 會被解譯為 `to AND be`<br> 預設為 `OR`。
`fields` | 字串陣列 | 要搜尋的欄位清單（例如 `"fields": ["title^4", "description"]`）。支援萬用字元。您可以使用插入號（`^`）標記法提升特定欄位中相符項目的相關性。若未指定，查詢預設會使用 `index.query.default_field` 索引設定，其預設值為 `["*"]`（包含所有適用詞彙查詢的欄位，並篩除中繼資料欄位）。一次可搜尋的欄位數上限由 `indices.query.bool.max_clause_count` 設定定義，其預設值為 `1024`。
`flags` | 字串 | 以 `|` 分隔、列出要啟用之[旗標](#limit-operators)的字串（例如 `AND|OR|NOT`）。預設為 `ALL`。 
`fuzzy_max_expansions` | 正整數 | 查詢可擴展的詞彙數上限。模糊查詢會「擴展」為若干相符詞彙，這些詞彙須在 `~` 運算子後所指定的距離內。接著 OpenSearch 會嘗試比對這些詞彙。預設為 `50`。
`fuzzy_prefix_length`| 整數 | 模糊比對時保持不變的開頭字元數。預設為 `0`。 
`fuzzy_transpositions` | 布林值 | 將 `fuzzy_transpositions` 設為 `true`（預設）會在模糊比對的插入、刪除和替換操作之外，加入相鄰字元互換。例如，`wind` 與 `wnid` 之間的距離在 `fuzzy_transpositions` 為 true 時為 1（互換「n」和「i」），為 false 時則為 2（刪除「n」、插入「n」）。若 `fuzzy_transpositions` 為 false，`rewind` 和 `wnid` 與 `wind` 的距離相同（2），儘管從人的角度來看，`wnid` 明顯是錯字。預設值適用於大多數使用案例。
`lenient` | 布林值 | 將 `lenient` 設為 `true` 會忽略查詢與文件欄位之間的資料類型不符。例如，查詢字串 `"8.2"` 可以比對類型為 `float` 的欄位。預設為 `false`。若查詢搜尋所有欄位（`*`），預設為 `true`。
`minimum_should_match` | 正整數或負整數、正百分比或負百分比、組合 | 若查詢字串包含多個搜尋詞彙且您使用 `OR` 運算子，此參數為文件須符合的詞彙數，文件才會被視為相符。例如，若 `minimum_should_match` 為 2，`wind often rising` 不會比對 `The Wind Rises.`；若 `minimum_should_match` 為 `1`，則會比對。如需詳細資訊，請參閱[最少應符合數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`quote_field_suffix` | 字串 | 此選項支援使用與非完全相符不同的分析方法，搜尋完全相符項目（以引號括住）。例如，若 `quote_field_suffix` 為 `.exact`，且您在 `title` 欄位中搜尋 `\"lightly\"`，OpenSearch 會在 `title.exact` 欄位中搜尋字詞 `lightly`。第二個欄位可能使用不同的類型（例如 `keyword` 而非 `text`）或不同的分析器。
