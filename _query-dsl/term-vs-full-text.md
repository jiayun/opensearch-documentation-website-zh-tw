---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "詞彙層級查詢與全文查詢比較"
nav_order: 10
redirect_from:
  - /query-dsl/query-dsl/term-vs-full-text/
  - /opensearch/query-dsl/term-vs-full-text/
---

# 詞彙層級查詢與全文查詢比較

您可以使用詞彙層級查詢和全文查詢來搜尋文字。詞彙層級查詢通常用於搜尋結構化資料，而全文查詢則用於全文搜尋。兩者的主要差異在於，詞彙層級查詢會搜尋您指定的確切詞彙，而全文查詢則會[分析]({{site.url}}{{site.baseurl}}/analyzers/)查詢字串。下表摘要說明詞彙層級查詢與全文查詢之間的差異。

| | 詞彙層級查詢 | 全文查詢
:--- | :--- | :---
*說明* | 詞彙層級查詢回答哪些文件符合查詢。 | 全文查詢回答文件與查詢的符合程度。
*分析器* | 搜尋詞彙不會經過分析。查詢會完全依照您指定的詞彙進行搜尋。 | 搜尋詞彙會使用欄位的搜尋分析器進行分析。該分析器預設與將欄位編製索引時所使用的分析器相同。您的搜尋詞彙會經過與欄位值相同的分析程序。
*相關性* | 大多數詞彙層級查詢會為每份符合的文件指派相同的相關性分數，因此結果的順序無法反映各文件的符合程度。 | 全文查詢會為每個符合項目計算相關性分數，並依相關性由高至低排序結果。
*使用案例* | 當您想要比對數字、日期或標籤等確切值，且不需要依相關性排序符合項目時，請使用詞彙層級查詢。 | 使用全文查詢來比對文字欄位，並在考量大小寫與詞幹變化形式等因素後依相關性排序。

OpenSearch 使用 BM25 排名演算法計算相關性分數。如需深入了解，請參閱 [Okapi BM25](https://en.wikipedia.org/wiki/Okapi_BM25)。
{: .note }

## 在詞彙層級查詢與全文查詢之間做選擇

為了釐清全文查詢與詞彙層級查詢之間的差異，請參考下列兩個搜尋 `shakespeare` 索引的範例。該索引包含莎士比亞全集。在此索引中，`text_entry` 是 `text` 欄位，而 `speaker` 是 `keyword` 欄位。

### 範例：片語搜尋

在此範例中，您將在莎士比亞全集的 `text_entry` 欄位中搜尋片語「To be, or not to be」。

首先，使用詞彙層級查詢進行此搜尋：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "text_entry": "To be, or not to be"
    }
  }
}
```
{% include copy-curl.html %}

回應中沒有任何符合項目，以零筆 `hits` 表示：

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
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  }
}
```

這是因為詞彙「To be, or not to be」會在反向索引中依字面進行搜尋，而反向索引只儲存文字欄位經過分析後的值。詞彙層級查詢不適合用於搜尋經過分析的文字欄位，因為通常會產生非預期的結果。處理文字資料時，請僅對對應為 `keyword` 的欄位使用詞彙層級查詢。

現在使用全文查詢搜尋相同的片語：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": "To be, or not to be"
    }
  }
}
```
{% include copy-curl.html %}

搜尋查詢「To be, or not to be」會以與文件的 `text_entry` 欄位相同的方式分析為詞元。全文查詢會比對包含任一詞元的文件，並依相關性分數排序結果：

```json
{
  "took": 49,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 10000,
      "relation": "gte"
    },
    "max_score": 7.9178953,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "34229",
        "_score": 7.9178953,
        "_source": {
          "type": "line",
          "line_id": 34230,
          "play_name": "Hamlet",
          "speech_number": 19,
          "line_number": "3.1.64",
          "speaker": "HAMLET",
          "text_entry": "To be, or not to be: that is the question:"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "109930",
        "_score": 6.765011,
        "_source": {
          "type": "line",
          "line_id": 109931,
          "play_name": "A Winters Tale",
          "speech_number": 23,
          "line_number": "4.4.153",
          "speaker": "PERDITA",
          "text_entry": "Not like a corse; or if, not to be buried,"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "103117",
        "_score": 6.7194295,
        "_source": {
          "type": "line",
          "line_id": 103118,
          "play_name": "Twelfth Night",
          "speech_number": 53,
          "line_number": "1.3.95",
          "speaker": "SIR ANDREW",
          "text_entry": "will not be seen; or if she be, its four to one"
        }
      }
    ]
  }
}
```

如需所有全文查詢的清單，請參閱[全文查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/index/)。

### 範例：確切詞彙搜尋

如果您想要在 `speaker` 欄位中搜尋「HAMLET」等確切詞彙，且不需要依相關性分數排序結果，則詞彙層級查詢的效率較高：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "speaker": "HAMLET"
    }
  }
}
```
{% include copy-curl.html %}

回應包含符合的文件。所有符合項目都具有相同的相關性分數：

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
      "value": 1582,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "32700",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 32701,
          "play_name": "Hamlet",
          "speech_number": 9,
          "line_number": "1.2.66",
          "speaker": "HAMLET",
          "text_entry": "[Aside]  A little more than kin, and less than kind."
        }
      },
      {
        "_index": "shakespeare",
        "_id": "32702",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 32703,
          "play_name": "Hamlet",
          "speech_number": 11,
          "line_number": "1.2.68",
          "speaker": "HAMLET",
          "text_entry": "Not so, my lord; I am too much i the sun."
        }
      },
      {
        "_index": "shakespeare",
        "_id": "32709",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 32710,
          "play_name": "Hamlet",
          "speech_number": 13,
          "line_number": "1.2.75",
          "speaker": "HAMLET",
          "text_entry": "Ay, madam, it is common."
        }
      }
    ]
  }
}
```

詞彙層級查詢提供完全符合的結果。如果您搜尋「Hamlet」，將不會得到任何符合項目，因為 `speaker` 是 `keyword` 欄位。這類欄位會完全依照編製索引時的原樣儲存值，且不會對其進行分析。搜尋詞彙「Hamlet」也會依字面進行搜尋，因此若要取得符合項目，您必須輸入與已編製索引的值完全相同的字元。
