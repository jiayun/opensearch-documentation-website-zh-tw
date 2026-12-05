---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Match
parent: Full-text queries
nav_order: 10
---

# Match 查詢

使用 `match` 查詢對特定文件欄位執行全文搜尋。如果您對 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 欄位執行 `match` 查詢，`match` 查詢會[分析]({{site.url}}{{site.baseurl}}/analyzers/index/)所提供的搜尋字串，並傳回符合該字串中任一詞彙的文件。如果您對精確值欄位執行 `match` 查詢，則會傳回與該精確值相符的文件。若要搜尋精確值欄位，請在篩選情境中使用 [`term`]({{site.url}}{{site.baseurl}}/query-dsl/term/term/) 查詢，這種方式不會計算相關性分數。如需詳細資訊，請參閱[查詢與篩選情境]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)。

下列範例顯示在 `title` 中搜尋字詞 `wind` 的基本 `match` 查詢：

```json
GET _search
{
  "query": {
    "match": {
      "title": "wind"
    }
  }
}
```
{% include copy-curl.html %}

若要傳遞其他參數，您可以使用展開語法：

```json
GET _search
{
  "query": {
    "match": {
      "title": {
        "query": "wind",
        "analyzer": "stop"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 範例

在下列範例中，您將使用包含下列文件的索引：

```json
PUT testindex/_doc/1
{
  "title": "Let the wind rise"
}
```
{% include copy-curl.html %}

```json
PUT testindex/_doc/2
{
  "title": "Gone with the wind"
  
}
```
{% include copy-curl.html %}

```json
PUT testindex/_doc/3
{
  "title": "Rise is gone"
}
```
{% include copy-curl.html %}

## 運算子

當您對 `text` 欄位執行 `match` 查詢時，OpenSearch 會使用 `analyzer` 參數中指定的分析器來分析查詢字串，接著使用 `operator` 參數中指定的運算子，將產生的詞元組合成布林查詢。預設運算子為 `OR`，因此查詢 `wind rise` 會轉換為 `wind OR rise`。在此範例中，由於每份文件都有符合查詢的詞彙，因此此查詢會傳回文件 1--3。若要求所有詞彙都必須相符，請將 `operator` 參數設為 `and`：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "wind rise",
        "operator": "and"
      }
    }
  }
}
```
{% include copy-curl.html %}

此查詢會建構為 `wind AND rise`，並傳回文件 1 作為相符的文件：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.41195536,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.41195536,
        "_source": {
          "title": "Let the wind rise"
        }
      }
    ]
  }
}
```

</details>

### 最少應符合數

您可以指定 [`minimum_should_match`]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/) 參數，控制文件至少必須符合多少個詞彙，才會在結果中傳回：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "wind rise",
        "operator": "or",
        "minimum_should_match": 2
      }
    }
  }
}
```
{% include copy-curl.html %}

現在文件必須同時符合兩個詞彙，因此只會傳回文件 1（這等同於使用 `and` 運算子）：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.41195536,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.41195536,
        "_source": {
          "title": "Let the wind rise"
        }
      }
    ]
  }
}
```
</details>

## 分析器

由於此範例中您並未明確指定分析器，因此會使用預設的 `standard` 分析器。預設分析器不會執行詞幹提取，因此搭配 `and` 運算子時，查詢 `the wind rises` 不會傳回任何結果，因為詞元 `rises` 與詞元 `rise` 不相符。若要變更搜尋分析器，請在 `analyzer` 欄位中指定。例如，下列查詢使用 `english` 分析器：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "the wind rises",
        "operator": "and",
        "analyzer": "english"
      }
    }
  }
}
```
{% include copy-curl.html %}

`english` 分析器會移除停用詞 `the` 並執行詞幹提取，產生詞元 `wind` 和 `rise`。這兩個詞元都出現在文件 1 中，因此該文件會在結果中傳回：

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
    "max_score": 0.41195536,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.41195536,
        "_source": {
          "title": "Let the wind rise"
        }
      }
    ]
  }
}
```

## 空查詢

在某些情況下，分析器可能會移除查詢中的所有詞元。例如，`english` 分析器會移除停用詞，因此在查詢 `and OR or` 中，所有詞元都會被移除。若要檢查分析器的行為，您可以使用 [Analyze API]({{site.url}}{{site.baseurl}}/api-reference/analyze-apis/#apply-a-built-in-analyzer)：

```json
GET testindex/_analyze
{
  "analyzer" : "english",
  "text" : "and OR or"
}
```
{% include copy-curl.html %}

回應中不包含任何詞元：

```json
{
  "tokens": []
}
```

`zero_terms_query` 參數指定當分析器移除所有詞元時要傳回哪些文件。將其設為 `all` 可傳回索引中的所有文件，設為 `none`（預設）則不傳回任何文件：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "and OR or",
        "analyzer" : "english",
        "zero_terms_query": "all"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應中包含索引中的所有文件：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "title": "Let the wind rise"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "title": "Gone with the wind"
        }
      },
      {
        "_index": "testindex",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "title": "Rise is gone"
        }
      }
    ]
  }
}
```
</details>

## 模糊比對

根據預設，`fuzziness` 參數不會設定，因此查詢詞彙必須與已編製索引的詞彙完全相符。若要容許拼字錯誤，請在查詢中設定 `fuzziness` 參數。如需支援值的相關資訊，請參閱[模糊比對]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。

`AUTO` 值會依詞彙長度設定允許的編輯次數，在大多數情況下效果最佳：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "wnid",
        "fuzziness": "AUTO"
      }
    }
  }
}
```
{% include copy-curl.html %}

詞元 `wnid` 會與 `wind` 相符，且查詢會傳回文件 1 和 2：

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
    "max_score": 0.15448327,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.15448327,
        "_source": {
          "title": "Let the wind rise"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.15448327,
        "_source": {
          "title": "Gone with the wind"
        }
      }
    ]
  }
}
```

### 前綴長度

拼字錯誤很少出現在單字的開頭。`prefix_length` 參數指定必須完全相符的前導字元數。模糊比對只會套用至其餘字元。例如，下列查詢要求前兩個字元必須相符：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "wnid",
        "fuzziness": "AUTO",
        "prefix_length": 2
      }
    }
  }
}
```
{% include copy-curl.html %}

上述查詢不會傳回任何結果，因為 `wnid` 和 `wind` 的前兩個字元不同。若您將 `prefix_length` 參數設為 `1`，則會傳回文件 1 和 2，因為詞元 `wnid` 的第一個字母沒有拼錯。

### 換位

在上述範例中，單字 `wnid` 包含一個換位（`in` 變成 `ni`）。根據預設，模糊比對會將一次換位計為一次編輯。若要將換位計為兩次編輯，請將 `fuzzy_transpositions` 參數設為 `false`：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "title": {
        "query": "wnid",
        "fuzziness": "AUTO",
        "fuzzy_transpositions": false
      }
    }
  }
}
```
{% include copy-curl.html %}

此查詢不會傳回任何結果，因為 `wnid` 現在與 `wind` 相距兩次編輯，而 `AUTO` 設定對於四個字元的詞彙只允許一次編輯。

### 模糊度與同義詞

模糊比對不會套用至具有同義詞的查詢詞彙，也不會套用至分析器在同一位置產生多個詞元的任何其他詞彙。OpenSearch 會將這些詞元組合成同義詞查詢，此查詢會混合這些詞元的詞彙頻率，且不支援模糊擴展。如需範例，請參閱[同義詞](#synonyms)。

## 同義詞

若欄位的搜尋分析器包含 [`synonym_graph`]({{site.url}}{{site.baseurl}}/analyzers/token-filters/synonym-graph/) 詞元篩選器，`match` 查詢會將查詢詞彙擴展為其同義詞。對於多詞彙同義詞，`auto_generate_synonyms_phrase_query` 參數決定同義詞的詞彙是否必須以片語形式一起出現。

下列請求會建立 `furniture` 索引，其 `name` 欄位使用的搜尋分析器包含兩條同義詞規則：`sofa, couch` 以及多詞彙同義詞 `sleeper, sofa bed`：

```json
PUT furniture
{
  "settings": {
    "analysis": {
      "filter": {
        "furniture_synonyms": {
          "type": "synonym_graph",
          "synonyms": [
            "sofa, couch",
            "sleeper, sofa bed"
          ]
        }
      },
      "analyzer": {
        "synonym_search": {
          "tokenizer": "standard",
          "filter": [ "lowercase", "furniture_synonyms" ]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "name": {
        "type": "text",
        "search_analyzer": "synonym_search"
      }
    }
  }
}
```
{% include copy-curl.html %}

將下列文件編製索引：

```json
POST furniture/_bulk?refresh
{ "index": { "_id": "1" } }
{ "name": "Leather sofas" }
{ "index": { "_id": "2" } }
{ "name": "Velvet couch" }
{ "index": { "_id": "3" } }
{ "name": "Convertible sofa bed" }
{ "index": { "_id": "4" } }
{ "name": "Bed frame" }
{ "index": { "_id": "5" } }
{ "name": "Bed with sofa cushions" }
```
{% include copy-curl.html %}

根據預設，`auto_generate_synonyms_phrase_query` 參數為 `true`，因此搜尋 `sleeper` 會比對 `sleeper` 或片語 `"sofa bed"`，並且只傳回文件 3。若要比對多詞彙同義詞中位於任意位置的詞彙，請將 `auto_generate_synonyms_phrase_query` 參數設為 `false`：

```json
GET furniture/_search
{
  "query": {
    "match": {
      "name": {
        "query": "sleeper",
        "auto_generate_synonyms_phrase_query": false
      }
    }
  }
}
```
{% include copy-curl.html %}

此查詢會被改寫為 `sleeper OR (sofa AND bed)`，因此會傳回文件 3 與文件 5；文件 5 同時包含 `sofa` 和 `bed`，但並非以片語形式出現：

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
    "max_score": 0.60487,
    "hits": [
      {
        "_index": "furniture",
        "_id": "3",
        "_score": 0.60487,
        "_source": {
          "name": "Convertible sofa bed"
        }
      },
      {
        "_index": "furniture",
        "_id": "5",
        "_score": 0.5268781,
        "_source": {
          "name": "Bed with sofa cushions"
        }
      }
    ]
  }
}
```

若要查看 OpenSearch 如何改寫查詢，請搭配 `explain` 參數使用 [Validate Query API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/validate/)。對於上述查詢，說明為 `((+name:sofa +name:bed) name:sleeper)`。

由於 `sofa` 有同義詞，因此即使 `sofas` 與 `sofa` 只相差一次編輯，對 `sofa` 的模糊搜尋也不會比對到文件 1 中的複數形 `sofas`：

```json
GET furniture/_validate/query?explain
{
  "query": {
    "match": {
      "name": {
        "query": "sofa",
        "fuzziness": "AUTO"
      }
    }
  }
}
```
{% include copy-curl.html %}

說明中顯示 `sofa` 和 `couch` 的同義詞查詢，且沒有模糊擴展：

```json
{
  "_shards": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "valid": true,
  "explanations": [
    {
      "index": "furniture",
      "valid": true,
      "explanation": "Synonym(name:couch name:sofa)"
    }
  ]
}
```

模糊度仍會套用至查詢中的其他詞彙。例如，在查詢 `leathr sofa` 中，詞彙 `leathr` 會擴展為模糊查詢 `leathr~2`，而 `sofa` 只會擴展為其同義詞。

## 參數

此查詢接受欄位名稱（`<field>`）作為頂層參數：

```json
GET _search
{
  "query": {
    "match": {
      "<field>": {
        "query": "text to search for",
        ... 
      }
    }
  }
}
```

`<field>` 接受下列參數。除了 `query` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的查詢字串。必要。
`auto_generate_synonyms_phrase_query` | 布林值 | 指定是否要為多詞彙同義詞自動建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。例如，若您將 `ba,batting average` 指定為同義詞並搜尋 `ba`，OpenSearch 會搜尋 `ba OR "batting average"`（若此選項為 `true`）或 `ba OR (batting AND average)`（若此選項為 `false`）。預設為 `true`。
`analyzer` | 字串 | 用來將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為 `<field>` 所對應的搜尋分析器。若 `<field>` 沒有對應的分析器，則會使用索引的預設分析器。
`boost` | 浮點數 | 以指定的倍數提升子句權重。適用於在複合查詢中衡量子句權重。[0, 1) 範圍內的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。
`fuzziness` | 字串 | 比對每個詞彙時允許的最大編輯次數，可指定為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。若未指定，詞彙必須完全相符。如需詳細資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`fuzzy_rewrite` | 字串 | 決定 OpenSearch 如何改寫模糊查詢。有效值為 `constant_score`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 和 `top_terms_blended_freqs_N`。若 `fuzziness` 參數設為 `0` 以外的值，預設值為 `top_terms_blended_freqs_<max_expansions>`，其中 `<max_expansions>` 為 `max_expansions` 參數的值。如需詳細資訊，請參閱[改寫參數]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。
`fuzzy_transpositions` | 布林值 | 若為 `true`，除了 `fuzziness` 參數的插入、刪除和替換操作之外，兩個相鄰字元的交換也會計為一次編輯。例如，若 `fuzzy_transpositions` 為 `true`，`wind` 與 `wnid` 之間的距離為 1（交換 `n` 和 `i`）；若為 `false`，則距離為 2（刪除 `n`，插入 `n`）。預設為 `true`。
`lenient` | 布林值 | 若為 `true`，無法轉換為欄位類型的查詢字串（例如數值欄位的文字）不會造成錯誤，且查詢不會比對到該欄位中的任何文件。例如，除非 `lenient` 為 `true`，否則對 `float` 欄位使用查詢字串 `eight` 會傳回錯誤。預設為 `false`。
`max_expansions` | 正整數 | 每個模糊查詢詞彙可擴展成的最大詞彙數。模糊查詢會將每個查詢詞彙擴展為距離在 `fuzziness` 參數指定範圍內的已編製索引詞彙，然後搜尋這些詞彙。預設為 `50`。
`minimum_should_match` | 正整數或負整數、正百分比或負百分比、組合 | 若查詢字串包含多個搜尋詞彙，且您使用 `or` 運算子，此參數指定文件被視為相符所需比對的詞彙數。例如，若 `minimum_should_match` 為 2，`wind often rising` 不會比對 `The Wind Rises.`。若 `minimum_should_match` 為 `1`，則會相符。如需詳細資訊，請參閱[最少應相符數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`operator` | 字串 | 若查詢字串包含多個搜尋詞彙，此參數決定文件被視為相符時，需要所有詞彙都相符（`AND`），或只需一個詞彙相符（`OR`）。有效值為：<br>- `OR`：字串 `to be` 會解譯為 `to OR be`<br>- `AND`：字串 `to be` 會解譯為 `to AND be`<br> 預設為 `OR`。
`prefix_length` | 非負整數 | 不納入模糊度計算的前導字元數。預設為 `0`。
`zero_terms_query` | 字串 | 在某些情況下，分析器會移除查詢字串中的所有詞彙。例如，`stop` 分析器會移除字串 `an but this` 中的所有詞彙。在這些情況下，`zero_terms_query` 指定要不比對任何文件（`none`）或比對所有文件（`all`）。有效值為 `none` 和 `all`。預設為 `none`。
