---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "比對片語"
parent: Full-text queries
nav_order: 20
---

# 比對片語查詢

使用 `match_phrase` 查詢來比對依指定順序包含完全相符片語的文件。您可以透過提供 `slop` 參數，讓片語比對更具彈性。

`match_phrase` 查詢會建立一個比對詞彙序列的[片語查詢](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/PhraseQuery.html)。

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

例如，假設有一個包含下列文件的索引：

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

下列 `match_phrase` 查詢會搜尋片語 `wind rises`，其中單字 `wind` 後面接著單字 `rises`：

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
  "took": 30,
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
    "max_score": 0.92980814,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.92980814,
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

根據預設，當您對 `text` 欄位執行查詢時，系統會使用與該欄位相關聯的索引分析器來分析搜尋文字。您可以在 `analyzer` 參數中指定不同的搜尋分析器。例如，下列查詢使用 `english` 分析器：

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

`english` 分析器會移除停用詞 `the` 並執行詞幹提取，產生詞元 `wind`。兩份文件都符合此詞元，因此都會在結果中傳回：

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
      "value": 2,
      "relation": "eq"
    },
    "max_score": 0.19363807,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.19363807,
        "_source": {
          "title": "The wind rises"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 0.17225474,
        "_source": {
          "title": "Gone with the wind"
        }
      }
    ]
  }
}
```
</details>

## 詞距（slop）

若您提供 `slop` 參數，查詢便能容許搜尋詞彙的順序重新排列。Slop 指定查詢片語中各單字之間允許出現的其他單字數量。例如，在下列查詢中，搜尋文字的順序與文件文字相比經過重新排列：

```json
GET _search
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

此查詢仍會傳回相符的文件：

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
    "max_score": 0.44026947,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 0.44026947,
        "_source": {
          "title": "The wind rises"
        }
      }
    ]
  }
}
```
</details>

## 空查詢

如需可能出現空查詢的相關資訊，請參閱對應的[比對查詢章節]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/#empty-query)。

## 參數

此查詢接受欄位名稱 (`<field>`) 作為最上層參數：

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
{% include copy-curl.html %}

`<field>` 接受下列參數。除了 `query` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的查詢字串。必要。
`analyzer` | 字串 | 用於將查詢字串文字斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為針對 `default_field` 指定的索引時分析器。若未針對 `default_field` 指定分析器，則 `analyzer` 即為該索引的預設分析器。如需有關 `index.query.default_field` 的詳細資訊，請參閱[動態索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/#dynamic-index-settings)。
`slop` | `0`（預設）或正整數 | 控制查詢中的單字可以錯置到何種程度仍被視為相符。引用自 [Lucene 文件](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/PhraseQuery.html#getSlop%28%29)：「查詢片語中各單字之間允許出現的其他單字數量。例如，要對調兩個單字的順序需要移動兩次（第一次移動會讓兩個單字重疊在一起），因此若要允許片語重新排列順序，slop 必須至少為 2。值為 0 則要求完全相符。」
`zero_terms_query` | 字串 | 在某些情況下，分析器會移除查詢字串中的所有詞彙。例如，`stop` 分析器會移除字串 `an but this` 中的所有詞彙。在這些情況下，`zero_terms_query` 指定要不比對任何文件 (`none`) 還是比對所有文件 (`all`)。有效值為 `none` 和 `all`。預設為 `none`。