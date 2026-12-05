---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "比對片語"
parent: Full-text queries
nav_order: 20
---

# 比對片語查詢

使用 `match_phrase` 查詢比對依指定順序包含確切片語的文件。若要允許片語詞彙之間出現其他字詞，或允許不同的詞彙順序，請設定 `slop` 參數。

`match_phrase` 查詢會建立比對一連串詞彙的[片語查詢](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/PhraseQuery.html)。

以下範例顯示基本的 `match_phrase` 查詢：

```json
GET _search
{
  "query": {
    "match_phrase": {
      "title": "the wind"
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
    "match_phrase": {
      "title": {
        "query": "the wind",
        "analyzer": "stop"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 範例

假設索引包含下列文件：

```json
PUT testindex/_doc/1
{
  "title": "The wind rises"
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

下列 `match_phrase` 查詢會搜尋片語 `wind rises`，其中字詞 `wind` 後接字詞 `rises`：

```json
GET testindex/_search
{
  "query": {
    "match_phrase": {
      "title": "wind rises"
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.42264006,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.42264006,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```
</details>

## 分析器

根據預設，當您對 `text` 欄位執行查詢時，OpenSearch 會使用該欄位對應的搜尋分析器來分析搜尋文字。若要使用其他分析器，請在 `analyzer` 參數中指定。例如，下列查詢使用 `english` 分析器：

```json
GET testindex/_search
{
  "query": {
    "match_phrase": {
      "title": {
        "query": "the winds",
        "analyzer": "english"
      }
    }
  }
}
```
{% include copy-curl.html %}

`english` 分析器會移除停用詞 `the` 並執行詞幹擷取，產生詞元 `wind`。兩份文件都符合此詞元，因此都會在結果中傳回：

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
    "max_score": 0.08801731,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.08801731,
        "_source": {
          "title": "The wind rises"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.0782976,
        "_source": {
          "title": "Gone with the wind"
        }
      }
    ]
  }
}
```

## 詞距

`slop` 參數指定查詢詞彙可以移動多少個位置，仍能與片語相符。查詢詞彙之間的其他字詞與不同的詞彙順序都會計入詞距。例如，在下列查詢中，搜尋文字的順序與文件文字不同：

```json
GET testindex/_search
{
  "query": {
    "match_phrase": {
      "title": {
        "query": "wind rises the",
        "slop": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

此查詢仍會傳回相符的文件：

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
    "max_score": 0.20012248,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.20012248,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```

交換兩個相鄰詞彙需要的詞距為 2。例如，只有在 `slop` 參數設為 `2` 或更大值時，查詢 `rises wind` 才會與文件 1 相符。

## 空白查詢

若分析器移除了查詢字串中的所有詞元，`zero_terms_query` 參數會決定查詢比對所有文件或不比對任何文件。如需詳細資訊，請參閱[空白查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/#empty-query)。

## 參數

此查詢接受欄位名稱（`<field>`）作為頂層參數：

```json
GET _search
{
  "query": {
    "match_phrase": {
      "<field>": {
        "query": "text to search for",
        ... 
      }
    }
  }
}
```

`<field>` 接受下列參數。除了 `query` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的查詢字串。必要。
`analyzer` | 字串 | 用來將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為 `<field>` 對應的搜尋分析器。若 `<field>` 未對應任何分析器，則使用索引的預設分析器。
`boost` | 浮點數 | 以指定的乘數提升子句的權重。適用於在複合查詢中衡量子句的權重。介於 [0, 1) 範圍的值會降低相關性，大於 1 的值會提高相關性。預設為 `1`。
`slop` | 非負整數 | 查詢詞彙為了與片語相符而可以移動的最大位置數。查詢詞彙之間的其他字詞與不同的詞彙順序都會計入詞距。例如，交換兩個相鄰詞彙需要的詞距為 2。預設為 `0`，表示詞彙必須依查詢順序彼此相鄰出現。
`zero_terms_query` | 字串 | 在某些情況下，分析器會移除查詢字串中的所有詞彙。例如，`stop` 分析器會移除字串 `an but this` 中的所有詞彙。在這些情況下，`zero_terms_query` 會指定不比對任何文件（`none`）或比對所有文件（`all`）。有效值為 `none` 和 `all`。預設為 `none`。