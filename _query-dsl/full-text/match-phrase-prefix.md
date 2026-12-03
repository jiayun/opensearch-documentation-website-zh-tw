---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "比對片語前綴"
parent: Full-text queries
nav_order: 30
---

# 比對片語前綴查詢

使用 `match_phrase_prefix` 查詢來搜尋包含片語中各詞彙，且詞彙順序與您指定順序相同的文件。片語中的最後一個詞彙會被解讀為前綴。因此，只要片語以前面的詞彙開頭，接著是一個以最後一個詞彙開頭的單字，查詢就會比對該片語。例如，`chocolate chip c` 會比對 `chocolate chip cookies` 和 `mint chocolate chip cake`，但不會比對 `cookies with chocolate chip`。

`match_phrase_prefix` 查詢的運作方式與[比對片語]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/)查詢類似，但會以查詢字串中的最後一個詞彙建立[前綴查詢](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/PrefixQuery.html)。如果查詢字串只包含一個詞彙，則此查詢就是針對該詞彙的前綴查詢。

在下列情境中使用 `match_phrase_prefix` 查詢：

- 尋找包含已知片語的文件，但只知道該片語最後一個單字的開頭部分。
- 在不變更對應的情況下，為文字欄位新增基本的邊輸入邊搜尋（search-as-you-type）功能。

如需了解 `match_phrase_prefix` 與 `match_bool_prefix` 查詢之間的差異，請參閱 [`match_bool_prefix` 與 `match_phrase_prefix` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-bool-prefix/#the-match_bool_prefix-and-match_phrase_prefix-queries)。

下列範例顯示基本的 `match_phrase_prefix` 查詢：

```json
GET _search
{
  "query": {
    "match_phrase_prefix": {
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
    "match_phrase_prefix": {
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

下列 `match_phrase_prefix` 查詢會搜尋完整單字 `wind`，且其後接著一個以 `ri` 開頭的單字：

```json
GET testindex/_search
{
  "query": {
    "match_phrase_prefix": {
      "title": "wind ri"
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

## 參數

此查詢接受欄位名稱（`<field>`）作為最上層參數：

```json
GET _search
{
  "query": {
    "match_phrase_prefix": {
      "<field>": {
        "query": "text to search for",
        ... 
      }
    }
  }
}
```
{% include copy-curl.html %}

`<field>` 接受下列參數。除了 `query` 以外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`query` | 字串 | 用於搜尋的查詢字串。OpenSearch 會將查詢字串分析為詞彙，並將最後一個詞彙視為前綴。必要。
`analyzer` | 字串 | 用於將查詢字串斷詞的[分析器]({{site.url}}{{site.baseurl}}/analyzers/index/)。預設為 `<field>` 所對應的搜尋分析器。如果未對應任何分析器，則會使用索引的預設分析器。
`max_expansions` | 正整數 | 查詢字串中最後一個詞彙可展開的詞彙數量上限。如需更多資訊，請參閱[使用比對片語前綴查詢實作自動完成](#using-the-match-phrase-prefix-query-for-autocomplete)。預設為 `50`。
`slop` | `0`（預設）或正整數 | 控制查詢中的單字可以錯置到何種程度，仍被視為相符。引用 [Lucene 文件](https://lucene.apache.org/core/{{site.lucene_version}}/core/org/apache/lucene/search/PhraseQuery.html#getSlop%28%29)：「查詢片語中各單字之間允許出現的其他單字數量。例如，要交換兩個單字的順序需要移動兩次（第一次移動會讓兩個單字重疊在同一位置），因此若要允許片語重新排列，slop 至少必須為 2。值為 0 時需要完全相符。」例如，只有在 `slop` 至少為 `2` 時，查詢 `wind the` 才會比對標題 `Gone with the wind`。
`zero_terms_query` | 字串 | 在某些情況下，分析器會移除查詢字串中的所有詞彙。例如，`stop` 分析器會移除字串 `the` 中的所有詞彙。在這些情況下，`zero_terms_query` 會指定不比對任何文件（`none`）或比對所有文件（`all`）。有效值為 `none` 和 `all`。預設為 `none`。

`match_phrase_prefix` 查詢不支援 `fuzziness` 參數。 
{: .note}

## 使用比對片語前綴查詢實作自動完成

`match_phrase_prefix` 查詢不需要特殊的對應，因此是為搜尋方塊新增自動完成功能的快速方式。不過，由於它展開最後一個詞彙的方式，可能會傳回不完整的結果。

對於查詢 `chocolate chip c`，OpenSearch 會建立一個片語查詢，要求 `chocolate` 後面接著 `chip`，然後將前綴 `c` 展開為欄位詞彙字典中前 `max_expansions` 個以 `c` 開頭的詞彙。這些詞彙是依字母順序選取，而非依相關性選取。因此，如果有許多以 `c` 開頭的詞彙排序在 `cookies` 之前，包含 `chocolate chip cookies` 的文件就不會被傳回。

在邊輸入邊搜尋的體驗中，這通常可以接受，因為每多輸入一個字母都會縮小前綴範圍，直到缺少的詞彙出現為止。增加 `max_expansions` 會傳回更多相符結果，但會讓查詢的執行成本更高。

若要實作既完整又有效率的自動完成，請使用下列其中一種在編製索引時預先準備前綴的方法：

- [完成建議器（completion suggester）]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/autocomplete/#completion-suggester)，它使用 [`completion`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/completion/) 欄位類型，從記憶體內的資料結構快速傳回建議。
- [`search_as_you_type`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/search-as-you-type/) 欄位類型，它會為文字欄位的詞組（shingle）和邊緣 n-gram 編製索引，因此在查詢時不需要展開前綴比對。

如需比較各種自動完成方法，請參閱[自動完成]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/autocomplete/)。
