---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Multi-match 查詢"
parent: Full-text queries
nav_order: 50
---

# Multi-match 查詢

`multi_match` 查詢會同時對多個欄位執行 [`match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/) 查詢，並將各欄位的結果合併為單一分數。`type` 參數控制欄位的合併方式。

在下列情境中使用 `multi_match` 查詢：

- 搜尋標題欄位與內文欄位，且標題中的相符項目應有較高權重。
- 搜尋以多個分析器編製索引的相同文字，例如經過詞幹提取與未經詞幹提取的子欄位。
- 搜尋將單一概念拆分到多個欄位的結構化資料，例如名字與姓氏。
- 使用 `phrase_prefix` 或 `bool_prefix` 類型，跨多個欄位建立隨打即搜 (search-as-you-type) 體驗。

使用 `^` 運算子提高特定欄位的權重。權重提升值是乘數，可讓某個欄位中的相符項目比其他欄位中的相符項目更具份量。在下列範例中，title 欄位中「wind」的相符項目對 `_score` 的影響，是 plot 欄位中相符項目的四倍：

```json
GET _search
{
  "query": {
    "multi_match": {
      "query": "wind",
      "fields": ["title^4", "plot"]
    }
  }
}
```
{% include copy-curl.html %}

因此，在 `title` 欄位中包含 `wind` 的文件，排名會高於僅在 `plot` 欄位中包含 `wind` 的文件。

您可以在欄位名稱中使用萬用字元。例如，下列查詢會搜尋 `speaker` 欄位，以及所有以 `play_` 開頭的欄位，例如 `play_name` 或 `play_title`：

```json
GET _search
{
  "query": {
    "multi_match": {
      "query": "hamlet",
      "fields": ["speaker", "play_*"]
    }
  }
}
```
{% include copy-curl.html %}

若您未提供 `fields` 參數，`multi_match` 查詢會搜尋 `index.query.default_field` 設定中指定的欄位，該設定預設為 `*`。`*` 值會選取對應中所有適用於[詞彙層級查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/index/)的欄位（中繼資料欄位除外），而查詢會搜尋所有這些欄位。當欄位包含 `*` 值且您未設定 `lenient` 參數時，查詢會在 `lenient` 設為 `true` 的情況下執行，因此無法轉換為欄位類型的查詢字串（例如數值欄位中的文字）不會造成錯誤。

每個欄位至少會在查詢中新增一個子句，而子句總數受 `indices.query.bool.max_clause_count` 設定限制，該設定預設為 1,024。無論是明確指定欄位，或是使用 `*` 等萬用字元模式，搜尋大量欄位都可能超過此限制。
{: .note}

## Multi-match 查詢類型

`type` 參數接受下列值，每個值都以不同方式建構查詢並計算分數：

- [`best_fields`](#best-fields)（預設）：傳回符合任一欄位的文件。使用最佳相符欄位的 `_score`。
- [`most_fields`](#most-fields)：傳回符合任一欄位的文件。使用所有相符欄位的分數總和。
- [`cross_fields`](#cross-fields)：將使用相同分析器的欄位視為單一欄位，並在其中任一欄位中搜尋每個詞彙。
- [`phrase`](#phrase)：在每個欄位上執行 `match_phrase` 查詢。使用最佳相符欄位的 `_score`。
- [`phrase_prefix`](#phrase-prefix)：在每個欄位上執行 `match_phrase_prefix` 查詢。使用最佳相符欄位的 `_score`。
- [`bool_prefix`](#boolean-prefix)：在每個欄位上執行 `match_bool_prefix` 查詢。使用所有相符欄位的分數總和。

`best_fields` 和 `most_fields` 類型以欄位為中心：它們會為每個欄位建構一個查詢，再合併各欄位的分數。`cross_fields` 類型以詞彙為中心：它會在所有欄位中一併查找每個查詢詞彙。並非每個參數都適用於每種類型。如需更多資訊，請參閱[各類型支援的參數](#parameter-support-by-type)。

## 最佳欄位

當查詢詞彙同時出現在同一個欄位中時最具意義，請使用 `best_fields` 類型。例如，單一欄位中的 `northern lights`，比一個欄位中出現 `northern`、另一個欄位中出現 `lights` 的相符程度更高。

例如，假設某個索引包含下列科學文章：

```json
PUT /articles/_doc/1
{
  "title": "Aurora borealis",
  "description": "Northern lights, or aurora borealis, explained"
}
```
{% include copy-curl.html %}

```json
PUT /articles/_doc/2
{
  "title": "Sun deprivation in the Northern countries",
  "description": "Using fluorescent lights for therapy"
}
```
{% include copy-curl.html %}

下列查詢會在 `title` 和 `description` 欄位中搜尋詞彙 `northern` 和 `lights`：

```json
GET articles/_search
{
  "query": {
    "multi_match" : {
      "query": "northern lights",
      "type": "best_fields",
      "fields": [ "title", "description" ],
      "tie_breaker": 0.3
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會以下列 [`dis_max`]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/) 查詢執行，其中每個欄位各有一個 `match` 查詢：

```json
GET /articles/_search
{
  "query": {
    "dis_max": {
      "queries": [
        { "match": { "title": "northern lights" }},
        { "match": { "description": "northern lights" }}
      ],
      "tie_breaker": 0.3
    }
  }
}
```

結果包含兩份文件，但文件 1 的分數較高，因為兩個字詞都出現在 `description` 欄位中：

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.38367155,
    "hits": [
      {
        "_index": "articles",
        "_id": "1",
        "_score": 0.38367155,
        "_source": {
          "title": "Aurora borealis",
          "description": "Northern lights, or aurora borealis, explained"
        }
      },
      {
        "_index": "articles",
        "_id": "2",
        "_score": 0.2873873,
        "_source": {
          "title": "Sun deprivation in the Northern countries",
          "description": "Using fluorescent lights for therapy"
        }
      }
    ]
  }
}
```

`best_fields` 查詢使用最佳相符欄位的分數。若您指定 `tie_breaker` 參數，OpenSearch 也會加上其他每個相符欄位的分數乘以 `tie_breaker` 值的結果。如需更多資訊，請參閱 [`tie_breaker` 參數](#the-tie_breaker-parameter)。

## 最多欄位

對於包含相同文字但以不同方式分析的多個欄位，請使用 `most_fields` 查詢。例如，原始欄位可能包含以 `standard` 分析器分析的文字，而另一個欄位可能包含以 `english` 分析器分析的相同文字，該分析器會執行詞幹提取。經過詞幹提取的欄位能比對到最多文件，而未經詞幹提取的欄位則會將最接近的相符項目移至結果頂端。

下列請求會建立 `recipes` 索引，其中 `title` 欄位具有 `english` 子欄位：

```json
PUT /recipes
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

假設下列兩份文件已編製索引至 `recipes` 索引中：

```json
PUT /recipes/_doc/1
{
  "title": "Buttered toasts"
}
```
{% include copy-curl.html %}

```json
PUT /recipes/_doc/2
{
  "title": "Buttering a toast"
}
```
{% include copy-curl.html %}

`standard` 分析器會將標題 `Buttered toasts` 分析為 [`buttered`, `toasts`]，並將標題 `Buttering a toast` 分析為 [`buttering`, `a`, `toast`]。`english` 分析器會為兩個標題產生相同的詞元清單 [`butter`, `toast`]，因為它會套用詞幹提取並移除停用詞 `a`。

下列 `most_fields` 查詢會同時搜尋 `title` 欄位及其 `english` 子欄位：

```json
GET /recipes/_search
{
  "query": {
    "multi_match": {
      "query": "buttered toast",
      "fields": [ 
        "title",
        "title.english"
      ],
      "type": "most_fields" 
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會以下列布林查詢執行：

```json
GET recipes/_search
{
  "query": {
    "bool": {
      "should": [
        { "match": { "title": "buttered toast" }},
        { "match": { "title.english": "buttered toast" }}
      ]
    }
  }
}
```

為了計算相關性分數，OpenSearch 會將所有符合該文件的 `match` 子句分數相加。

兩份文件在 `title.english` 欄位中的相符程度相同，因為它們經詞幹提取後的詞元完全相同。在 `title` 欄位中，文件 1 符合詞彙 `buttered`，文件 2 符合詞彙 `toast`。每個詞彙都只出現在一份文件中，但文件 1 的 `title` 欄位包含的詞元較少，因此其相符分數較高。若沒有 `title.english` 欄位，使用不同字詞形式（例如 `buttering`）的文件只會比對到其餘詞彙：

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
    "max_score": 0.508889,
    "hits": [
      {
        "_index": "recipes",
        "_id": "1",
        "_score": 0.508889,
        "_source": {
          "title": "Buttered toasts"
        }
      },
      {
        "_index": "recipes",
        "_id": "2",
        "_score": 0.4569852,
        "_source": {
          "title": "Buttering a toast"
        }
      }
    ]
  }
}
```

文件 1 在 `title` 欄位得分 `0.34314215`，在 `title.english` 欄位得分 `0.16574687`，最終分數為兩者總和 `0.508889`。

## 運算子與最少應符合數量

`best_fields` 與 `most_fields` 查詢會以欄位為單位產生 match 查詢（每個欄位一個）。因此，`minimum_should_match` 與 `operator` 參數會套用至每個欄位，而這通常不是預期的結果。

例如，假設有一個 `customers` 索引包含下列文件：

```json
PUT customers/_doc/1
{
  "first_name": "John",
  "last_name": "Doe"
}
```
{% include copy-curl.html %}

```json
PUT customers/_doc/2
{
  "first_name": "Jane",
  "last_name": "Doe"
}
```
{% include copy-curl.html %}

如果您要在 `customers` 索引中搜尋 `John Doe`，可能會建構下列查詢：

```json
GET customers/_search
{
  "query": {
    "multi_match" : {
      "query": "John Doe",
      "type": "best_fields",
      "fields": [ "first_name", "last_name" ],
      "operator": "and" 
    }
  }
}
```
{% include copy-curl.html %}

此查詢中 `and` 運算子的用意是尋找同時符合 `John` 與 `Doe` 的文件。然而，此查詢不會傳回任何結果。若要查看查詢的執行方式，請執行 [Validate Query API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/validate/)：

```json
GET customers/_validate/query?explain
{
  "query": {
    "multi_match" : {
      "query":      "John Doe",
      "type":       "best_fields",
      "fields":     [ "first_name", "last_name" ],
      "operator":   "and" 
    }
  }
}
```
{% include copy-curl.html %}

從回應中可以看出，此查詢嘗試讓 `John` 與 `Doe` 兩者同時符合 `first_name` 或 `last_name` 其中一個欄位：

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
      "index": "customers",
      "valid": true,
      "explanation": "((+last_name:john +last_name:doe) | (+first_name:john +first_name:doe))"
    }
  ]
}
```

由於兩個欄位都不同時包含這兩個字詞，因此不會傳回任何結果。

跨欄位搜尋較好的替代方式是使用 [`cross_fields`](#cross-fields) 查詢。與以欄位為中心的 `best_fields` 和 `most_fields` 查詢不同，`cross_fields` 查詢以詞彙為中心。

## 跨欄位

使用 `cross_fields` 查詢可跨多個欄位搜尋資料。例如，若索引包含客戶資料，客戶的名字與姓氏會位於不同欄位。當您搜尋 `John Doe` 時，會希望取得 `John` 位於 `first_name` 欄位且 `Doe` 位於 `last_name` 欄位的文件。

在此情況下，`most_fields` 查詢會因下列問題而無法發揮作用：

- [`operator` 與 `minimum_should_match`](#operator-and-minimum-should-match) 參數會分別套用至每個欄位。
- `first_name` 與 `last_name` 欄位中的詞彙頻率可能導致非預期的結果。例如，若某人的名字是 `Doe`，由於 `Doe` 在 `first_name` 欄位中很少見，包含此名字的文件會獲得較高的分數。

避免這兩個問題的一種方式，是在編製索引時使用 [`copy_to`]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/copy-to/) 對應參數，將 `first_name` 與 `last_name` 的值複製到單一 `full_name` 欄位，然後搜尋該欄位。`cross_fields` 查詢則在查詢時解決相同的問題，不需要變更對應。

`cross_fields` 查詢會將查詢字串分析為個別詞彙，然後在任一欄位中搜尋每個詞彙，就如同這些欄位是同一個欄位。

以下是針對 `John Doe` 的 `cross_fields` 查詢：

```json
GET /customers/_search
{
  "query": {
    "multi_match" : {
      "query": "John Doe",
      "type": "cross_fields",
      "fields": [ "first_name", "last_name" ],
      "operator": "and"
    }
  }
}
```
{% include copy-curl.html %}

回應中包含唯一同時出現 `John` 與 `Doe` 的文件：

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
    "max_score": 0.3979403,
    "hits": [
      {
        "_index": "customers",
        "_id": "1",
        "_score": 0.3979403,
        "_source": {
          "first_name": "John",
          "last_name": "Doe"
        }
      }
    ]
  }
}
```

使用 Validate Query API 查看前述查詢的執行方式：

```json
GET /customers/_validate/query?explain
{
  "query": {
    "multi_match" : {
      "query": "John Doe",
      "type": "cross_fields",
      "fields": [ "first_name", "last_name" ],
      "operator": "and"
    }
  }
}
```
{% include copy-curl.html %}

從回應中可以看出，每個詞彙都必須出現在至少一個欄位中：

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
      "index": "customers",
      "valid": true,
      "explanation": "+blended(terms:[last_name:john, first_name:john]) +blended(terms:[last_name:doe, first_name:doe])"
    }
  ]
}
```

每個 `blended` 子句在為詞彙評分時，會將其所有欄位視為同一個欄位。為此，OpenSearch 會調整詞彙在每個欄位中的文件頻率。詞彙最常出現的欄位會保留其文件頻率，其他每個欄位則會取得該頻率加一。例如，若 `doe` 出現在 3 份文件的 `last_name` 欄位與 1 份文件的 `first_name` 欄位中，[Explain API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/explain/) 會回報 `last_name:doe` 的文件頻率為 3，`first_name:doe` 的文件頻率為 4。因此，`doe` 在 `first_name` 欄位中的少見出現，不再比在 `last_name` 欄位中的常見出現獲得更高分數，而在最可能包含 `doe` 的欄位 `last_name` 中的相符項目，分數會略高一些。

`cross_fields` 查詢通常只在 `boost` 為 1 的短字串欄位上有用。在其他情況下，由於加權（boost）、詞彙頻率與長度正規化對分數的影響方式，分數無法產生有意義的詞彙統計混合結果。
{: .note}

`cross_fields` 查詢不支援 `fuzziness` 參數。如需詳細資訊，請參閱[各類型的參數支援](#parameter-support-by-type)。
{: .note}

### 分析

`cross_fields` 查詢只會在使用相同搜尋分析器的欄位之間混合詞彙，因為只有這些欄位會從查詢字串產生相同的詞彙。OpenSearch 會依分析器將欄位分組，為每個群組建立一組 `blended` 子句，然後在 [`dis_max`]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/) 查詢中合併這些群組。分數由得分最高的群組決定，而 `tie_breaker` 參數則控制其他群組的貢獻程度。

例如，下列請求會建立 `customer-names` 索引，其中 `first_name` 與 `last_name` 欄位使用預設的 `standard` 分析器，而其 `edge` 子欄位則使用 edge n-gram 分析器：

```json
PUT customer-names
{
  "settings": {
    "analysis": {
      "analyzer": {
        "my_analyzer": {
          "tokenizer": "my_tokenizer"
        }
      },
      "tokenizer": {
        "my_tokenizer": {
          "type": "edge_ngram",
          "min_gram": 2,
          "max_gram": 10
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "first_name": { 
        "type": "text",
        "fields": {
          "edge": { 
            "type": "text",
            "analyzer": "my_analyzer"
          }
        }
      },
      "last_name": { 
        "type": "text",
        "fields": {
          "edge": { 
            "type": "text",
            "analyzer": "my_analyzer"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將一份文件編製索引至 `customer-names` 索引：

```json
PUT /customer-names/_doc/1
{
  "first_name": "John",
  "last_name": "Doe"
}
```
{% include copy-curl.html %}

下列 `cross_fields` 查詢會在全部四個欄位中搜尋 `John`：

```json
GET /customer-names/_search
{
  "query": {
    "multi_match" : {
      "query": "John",
      "type": "cross_fields",
      "fields": [
        "first_name", "first_name.edge",
        "last_name",  "last_name.edge"
      ]
    }
  }
}
```
{% include copy-curl.html %}

若要查看查詢的執行方式，請執行 Validate Query API：

```json
GET /customer-names/_validate/query?explain
{
  "query": {
    "multi_match" : {
      "query": "John",
      "type": "cross_fields",
      "fields": [
        "first_name", "first_name.edge",
        "last_name",  "last_name.edge"
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應顯示以 `|`（`dis_max`）運算子分隔的兩個群組。`last_name` 與 `first_name` 欄位組成一個群組，`last_name.edge` 與 `first_name.edge` 欄位組成另一個群組。在第二個群組中，edge n-gram 分析器會將 `John` 拆分為詞彙 `Jo`、`Joh` 與 `John`。由於自訂分析器沒有 `lowercase` 篩選器，這些詞彙會保留原本的大小寫：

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
      "index": "customer-names",
      "valid": true,
      "explanation": "(blended(terms:[last_name:john, first_name:john]) | (blended(terms:[last_name.edge:Jo, first_name.edge:Jo]) blended(terms:[last_name.edge:Joh, first_name.edge:Joh]) blended(terms:[last_name.edge:John, first_name.edge:John])))"
    }
  ]
}
```

`operator` 與 `minimum_should_match` 參數會分別套用至每個欄位群組。當各群組產生的詞彙數量不同時，可能導致 [`operator` 與 `minimum_should_match`](#operator-and-minimum-should-match) 中所述的問題。例如，使用 `"operator": "and"` 時，查詢 `John Doe` 會要求 `edge` 群組符合 `John Doe` 的每個 n-gram，包括從未出現在索引中的 `John D` 與 `John Do`。如此一來，文件只能透過 `standard` 群組相符。

若要個別控制每個群組，請將查詢改寫為在 `bool` 查詢中合併的兩個 `cross_fields` 子查詢，並僅對其中一個子查詢套用 `minimum_should_match`：

```json
GET /customer-names/_search
{
  "query": {
    "bool": {
      "should": [
        {
          "multi_match": {
            "query": "John Doe",
            "type": "cross_fields",
            "fields": [
              "first_name",
              "last_name"
            ],
            "minimum_should_match": "1"
          }
        },
        {
          "multi_match": {
            "query": "John Doe",
            "type": "cross_fields",
            "fields": [
              "first_name.edge",
              "last_name.edge"
            ]
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

此文件符合兩個子查詢，其分數為兩者分數的總和：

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
    "max_score": 0.6538229,
    "hits": [
      {
        "_index": "customer-names",
        "_id": "1",
        "_score": 0.6538229,
        "_source": {
          "first_name": "John",
          "last_name": "Doe"
        }
      }
    ]
  }
}
```

或者，若要將所有欄位放在同一個群組中，請在查詢中指定 `analyzer`。OpenSearch 接著會使用該分析器分析查詢字串一次，並在每個欄位中搜尋產生的詞彙：

```json
GET customer-names/_search
{
  "query": {
   "multi_match" : {
      "query": "John Doe",
      "type": "cross_fields",
      "analyzer": "standard", 
      "fields": [ "first_name", "last_name", "*.edge" ]
    }
  }
}
```
{% include copy-curl.html %}

如果您將上述查詢傳送至 Validate Query API，說明中會為每個詞彙包含一個 `blended` 子句，涵蓋全部四個欄位：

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
      "index": "customer-names",
      "valid": true,
      "explanation": "blended(terms:[last_name.edge:john, last_name:john, first_name:john, first_name.edge:john]) blended(terms:[last_name.edge:doe, last_name:doe, first_name:doe, first_name.edge:doe])"
    }
  ]
}
```

當您覆寫分析器時，查詢詞彙將不再符合子欄位編製索引的方式。在此範例中，`standard` 分析器會為查詢 `Jo` 產生小寫詞彙 `jo`，但 `edge` 子欄位僅包含 `Jo`。因此，使用 `"analyzer": "standard"` 搜尋 `Jo` 不會傳回任何文件，而不使用 `analyzer` 參數的相同搜尋，則會透過 `edge` 子欄位比對到文件 1。請只在所有分組欄位都能比對該分析器所產生的詞彙時，才覆寫分析器。
{: .important}

## 片語

`phrase` 查詢的行為與 [`best_fields`](#best-fields) 查詢類似，但使用 `match_phrase` 查詢，而非 `match` 查詢。

以下是針對 [`best_fields`](#best-fields) 一節所述索引的 `phrase` 查詢範例：

```json
GET articles/_search
{
  "query": {
    "multi_match" : {
      "query": "northern lights",
      "type": "phrase",
      "fields": [ "title", "description" ]
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會以下列 [`dis_max`]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/) 查詢的形式執行，並為每個欄位使用一個 `match_phrase` 查詢：

```json
GET articles/_search
{
  "query": {
    "dis_max": {
      "queries": [
        { "match_phrase": { "title": "northern lights" }},
        { "match_phrase": { "description": "northern lights" }}
      ]
    }
  }
}
```

預設情況下，`phrase` 查詢只有在詞彙以相同順序相鄰出現時才會相符。文件 2 包含這兩個詞彙，但並非以片語形式出現，因此結果中只會傳回文件 1：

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
    "max_score": 0.38367155,
    "hits": [
      {
        "_index": "articles",
        "_id": "1",
        "_score": 0.38367155,
        "_source": {
          "title": "Aurora borealis",
          "description": "Northern lights, or aurora borealis, explained"
        }
      }
    ]
  }
}
```

使用 `slop` 參數，可允許查詢片語中的字詞之間出現其他字詞。例如，若 `fluorescent` 與 `therapy` 之間最多有兩個字詞，下列查詢會將該文字視為相符：

```json
GET articles/_search
{
  "query": {
    "multi_match" : {
      "query": "fluorescent therapy",
      "type": "phrase",
      "fields": [ "title", "description" ],
      "slop": 2
    }
  }
}
```
{% include copy-curl.html %}

回應中包含文件 2：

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
    "max_score": 0.31835568,
    "hits": [
      {
        "_index": "articles",
        "_id": "2",
        "_score": 0.31835568,
        "_source": {
          "title": "Sun deprivation in the Northern countries",
          "description": "Using fluorescent lights for therapy"
        }
      }
    ]
  }
}
```

當 `slop` 值小於 2 時，不會傳回任何文件。

`phrase` 查詢不支援 `fuzziness` 參數。如需詳細資訊，請參閱[各類型的參數支援](#parameter-support-by-type)。
{: .note}

## 片語前綴

`phrase_prefix` 查詢的行為與 [`phrase`](#phrase) 查詢類似，但使用 `match_phrase_prefix` 查詢，而非 `match_phrase` 查詢。

以下是針對 [`best_fields`](#best-fields) 一節所述索引的 `phrase_prefix` 查詢範例：

```json
GET articles/_search
{
  "query": {
    "multi_match" : {
      "query": "northern light",
      "type": "phrase_prefix",
      "fields": [ "title", "description" ]
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會以下列 [`dis_max`]({{site.url}}{{site.baseurl}}/query-dsl/compound/disjunction-max/) 查詢的形式執行，並為每個欄位使用一個 `match_phrase_prefix` 查詢：

```json
GET articles/_search
{
  "query": {
    "dis_max": {
      "queries": [
        { "match_phrase_prefix": { "title": "northern light" }},
        { "match_phrase_prefix": { "description": "northern light" }}
      ]
    }
  }
}
```

文件 1 包含 `northern`，其後接著一個以 `light` 開頭的詞彙，因此它是唯一傳回的文件：

```json
{
  "took": 20,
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
    "max_score": 0.38367155,
    "hits": [
      {
        "_index": "articles",
        "_id": "1",
        "_score": 0.38367155,
        "_source": {
          "title": "Aurora borealis",
          "description": "Northern lights, or aurora borealis, explained"
        }
      }
    ]
  }
}
```

`phrase_prefix` 類型接受 `slop` 參數，其運作方式與 `phrase` 類型相同。它也接受 `max_expansions` 參數，用於限制查詢中最後一個詞彙可展開成的詞彙數量。預設值為 `50`。

`phrase_prefix` 查詢不支援 `fuzziness` 參數。如需詳細資訊，請參閱[各類型的參數支援](#parameter-support-by-type)。
{: .note}

## 布林前綴

`bool_prefix` 查詢為文件評分的方式與 [`most_fields`](#most-fields) 查詢類似，但使用 [`match_bool_prefix`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-bool-prefix/) 查詢，而非 `match` 查詢。`match_bool_prefix` 查詢會精確比對除最後一個詞彙以外的所有詞彙，並將最後一個詞彙視為前綴，因此適用於邊輸入邊搜尋（search-as-you-type）的體驗。

以下是針對 [`best_fields`](#best-fields) 一節所述索引的 `bool_prefix` 查詢範例：

```json
GET articles/_search
{
  "query": {
    "multi_match" : {
      "query": "northern li",
      "type": "bool_prefix",
      "fields": [ "title", "description" ]
    }
  }
}
```
{% include copy-curl.html %}

上述查詢會以下列布林查詢的形式執行，並為每個欄位使用一個 `match_bool_prefix` 查詢。所有相符子句的分數會相加：

```json
GET articles/_search
{
  "query": {
    "bool": {
      "should": [
        { "match_bool_prefix": { "title": "northern li" }},
        { "match_bool_prefix": { "description": "northern li" }}
      ]
    }
  }
}
```

兩份文件都會傳回。文件 1 在 `description` 欄位中比對到 `northern` 和前綴 `li`（`lights`）。文件 2 在 `title` 欄位中比對到 `northern`，並在 `description` 欄位中比對到前綴 `li`：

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
    "max_score": 1.3037697,
    "hits": [
      {
        "_index": "articles",
        "_id": "1",
        "_score": 1.3037697,
        "_source": {
          "title": "Aurora borealis",
          "description": "Northern lights, or aurora borealis, explained"
        }
      },
      {
        "_index": "articles",
        "_id": "2",
        "_score": 1.261565,
        "_source": {
          "title": "Sun deprivation in the Northern countries",
          "description": "Using fluorescent lights for therapy"
        }
      }
    ]
  }
}
```

`fuzziness`、`prefix_length`、`max_expansions`、`fuzzy_rewrite` 和 `fuzzy_transpositions` 參數適用於用來建構詞彙查詢（term query）的詞彙，但對於由最後一個詞彙所建構的前綴查詢沒有作用。`bool_prefix` 查詢不支援 `slop` 參數。
{: .note}

## 參數

此查詢接受下列參數。除了 `query` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的查詢字串。必要。
`auto_generate_synonyms_phrase_query` | 布林值 | 指定是否針對多詞彙同義詞自動建立[比對片語查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)。例如，若您將 `ba,batting average` 指定為同義詞並搜尋 `ba`，OpenSearch 會搜尋 `ba OR "batting average"`（若此選項為 `true`）或 `ba OR (batting AND average)`（若此選項為 `false`）。預設為 `true`。
`analyzer` | 字串 | 用於將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為各欄位所對應的搜尋分析器。若欄位未對應任何分析器，則使用索引的預設分析器。對於 `cross_fields` 類型，指定分析器會將所有欄位置於同一個群組中。如需更多資訊，請參閱[分析](#analysis)。
`boost` | 浮點數 | 以指定的乘數提升子句的權重。適用於在複合查詢中衡量子句的權重。介於 [0, 1) 範圍內的值會降低相關性，大於 1 的值則會提高相關性。預設為 `1`。
`fields` | 字串陣列 | 要搜尋的欄位清單。欄位名稱可包含萬用字元及 `^<boost>` 後綴，例如 `title^4`。若您未提供 `fields` 參數，`multi_match` 查詢會搜尋 `index.query.default_field` 設定中指定的欄位，該設定的預設值為 `*`。
`fuzziness` | 字串 | 比對每個詞彙時允許的最大編輯次數，可指定為 `0`、`1`、`2`、`AUTO` 或 `AUTO:<low>,<high>`。若未指定，詞彙必須完全相符。`cross_fields`、`phrase` 和 `phrase_prefix` 類型不支援此參數。如需更多資訊，請參閱[模糊度]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)。
`fuzzy_rewrite` | 字串 | 決定 OpenSearch 如何重寫模糊查詢。有效值為 `constant_score`、`scoring_boolean`、`constant_score_boolean`、`top_terms_N`、`top_terms_boost_N` 和 `top_terms_blended_freqs_N`。若 `fuzziness` 參數設為 `0` 以外的值，則預設為 `top_terms_blended_freqs_<max_expansions>`，其中 `<max_expansions>` 為 `max_expansions` 參數的值。如需更多資訊，請參閱[重寫參數]({{site.url}}{{site.baseurl}}/query-dsl/rewrite-parameter/)。
`fuzzy_transpositions` | 布林值 | 若為 `true`，除了 `fuzziness` 參數的插入、刪除與替換操作之外，交換兩個相鄰字元也計為一次編輯。例如，若 `fuzzy_transpositions` 為 `true`，`wind` 與 `wnid` 之間的距離為 1（交換 `n` 與 `i`）；若為 `false`，則距離為 2（刪除 `n`，插入 `n`）。預設為 `true`。
`lenient` | 布林值 | 若為 `true`，無法轉換為欄位類型的查詢字串（例如針對數值欄位的文字）不會造成錯誤，且該查詢不會比對到該欄位中的任何文件。例如，除非 `lenient` 為 `true`，否則針對 `float` 欄位使用 `eight` 查詢字串會傳回錯誤。預設為 `false`。若 `fields` 參數（或在未提供 `fields` 時的 `index.query.default_field` 設定）包含 `*`，則預設為 `true`。
`max_expansions` | 正整數 | 每個模糊查詢詞彙（或 `phrase_prefix` 查詢的最後一個詞彙）可擴展的最大詞彙數。預設為 `50`。
`minimum_should_match` | 正或負整數、正或負百分比、組合 | 若查詢字串包含多個搜尋詞彙且您使用 `or` 運算子，此參數指定文件必須比對到多少個詞彙才會被視為相符。例如，若 `minimum_should_match` 為 2，`wind often rising` 不會比對到 `The Wind Rises.`；若 `minimum_should_match` 為 `1`，則會比對到。如需詳細資訊，請參閱[最少應相符數]({{site.url}}{{site.baseurl}}/query-dsl/minimum-should-match/)。
`operator` | 字串 | 若查詢字串包含多個搜尋詞彙，此參數指定文件需要所有詞彙都相符（`AND`），或只需一個詞彙相符（`OR`），才會被視為相符。有效值為：<br>- `OR`：字串 `to be` 會被解譯為 `to OR be`<br>- `AND`：字串 `to be` 會被解譯為 `to AND be`<br> 預設為 `OR`。
`prefix_length` | 非負整數 | 在模糊度中不納入考量的前導字元數。預設為 `0`。
`slop` | 非負整數 | 查詢詞彙為比對片語所能移動的最大位置數。查詢詞彙之間的其他字詞以及不同的詞彙順序，都會計入詞距（slop）。例如，交換兩個相鄰詞彙需要詞距為 2。適用於 `phrase` 和 `phrase_prefix` 類型。預設為 `0`。
`tie_breaker` | 浮點數 | 介於 0 和 1.0 之間的係數，用於為比對到多個查詢子句的文件提供更高的權重。如需更多資訊，請參閱[`tie_breaker` 參數](#the-tie_breaker-parameter)。
`type` | 字串 | 多重比對查詢類型。有效值為 `best_fields`、`most_fields`、`cross_fields`、`phrase`、`phrase_prefix` 和 `bool_prefix`。預設為 `best_fields`。如需更多資訊，請參閱[多重比對查詢類型](#multi-match-query-types)。
`zero_terms_query` | 字串 | 在某些情況下，分析器會移除查詢字串中的所有詞彙。例如，`stop` 分析器會移除字串 `an but this` 中的所有詞彙。在這些情況下，`zero_terms_query` 指定不比對任何文件（`none`）或比對所有文件（`all`）。有效值為 `none` 和 `all`。預設為 `none`。

### 各類型支援的參數

並非每個參數都適用於每種查詢類型。若請求為 `cross_fields`、`phrase` 或 `phrase_prefix` 類型設定 `fuzziness` 參數，或為 `bool_prefix` 類型設定 `slop` 參數，OpenSearch 會拒絕該請求。

查詢類型未使用的其他參數會被忽略，且不會產生錯誤。例如，`slop` 參數對 `best_fields` 或 `most_fields` 查詢沒有作用。下表列出對各查詢類型有作用的參數；此外，`query`、`fields`、`type`、`analyzer`、`boost`、`lenient` 和 `zero_terms_query` 適用於所有類型。

查詢類型 | 其他支援的參數
:--- | :---
`best_fields` | `auto_generate_synonyms_phrase_query`, `fuzziness`, `fuzzy_rewrite`, `fuzzy_transpositions`, `max_expansions`, `minimum_should_match`, `operator`, `prefix_length`, `tie_breaker`
`most_fields` | `auto_generate_synonyms_phrase_query`, `fuzziness`, `fuzzy_rewrite`, `fuzzy_transpositions`, `max_expansions`, `minimum_should_match`, `operator`, `prefix_length`, `tie_breaker`
`cross_fields` | `auto_generate_synonyms_phrase_query`, `minimum_should_match`, `operator`, `tie_breaker`
`phrase` | `slop`, `tie_breaker`
`phrase_prefix` | `max_expansions`, `slop`, `tie_breaker`
`bool_prefix` | `auto_generate_synonyms_phrase_query`, `fuzziness`, `fuzzy_rewrite`, `fuzzy_transpositions`, `max_expansions`, `minimum_should_match`, `operator`, `prefix_length`, `tie_breaker`

對於 `bool_prefix` 類型，模糊參數適用於最後一個詞彙以外的所有詞彙，最後一個詞彙一律以前綴方式比對。

### tie_breaker 參數

`tie_breaker` 參數決定如何合併相符欄位的分數。對於 `cross_fields` 類型，此參數也決定如何合併每個 `blended` 子句內各欄位的分數以及各欄位群組的分數。`tie_breaker` 參數接受下列值：

- 0.0（`best_fields`、`cross_fields`、`phrase` 和 `phrase_prefix` 查詢的預設值）：取群組中任一欄位傳回的單一最佳分數。
- 1.0（`most_fields` 和 `bool_prefix` 查詢的預設值）：將群組中所有欄位的分數相加。
- 介於 (0, 1) 範圍內的浮點數值：取最相符欄位的單一最佳分數，再為所有其他相符欄位加上 (`tie_breaker` * `_score`)。