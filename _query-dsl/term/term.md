---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "詞彙"
parent: Term-level queries
nav_order: 10
---

# 詞彙查詢

使用 `term` 查詢搜尋欄位中的確切詞彙。只有當欄位包含與您指定內容完全相同的詞彙（包括大小寫、空格和標點符號）時，文件才會相符。

例如，下列查詢會搜尋行 ID 為 `61809` 的那一行：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "line_id": {
        "value": "61809"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件：

```json
{
  "took": 9,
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
        "_index": "shakespeare",
        "_id": "61808",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 61809,
          "play_name": "Merchant of Venice",
          "speech_number": 33,
          "line_number": "1.3.115",
          "speaker": "SHYLOCK",
          "text_entry": "Go to, then; you come to me, and you say"
        }
      }
    ]
  }
}
```

如果除了詞彙之外不需要指定任何參數，您可以使用下列較簡短的語法：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "line_id": "61809"
    }
  }
}
```
{% include copy-curl.html %}

## 搜尋文字欄位

將文件編製索引時，`text` 欄位的值會經過[分析]({{site.url}}{{site.baseurl}}/analyzers/index/)。分析通常會將文字分割成詞元、將詞元轉換為小寫，並移除標點符號。`term` 查詢不會分析搜尋詞彙，因此對 `text` 欄位的原始文字執行 `term` 查詢時，通常不會傳回任何結果。若要搜尋 `text` 欄位，請使用 [`match`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match/) 查詢，該查詢會以與欄位相同的方式分析查詢文字。如需詳細資訊，請參閱[詞彙層級查詢與全文查詢的比較]({{site.url}}{{site.baseurl}}/query-dsl/term-vs-full-text/)。

## 相關性分數

根據預設，對 `keyword` 欄位執行的 `term` 查詢會為每份相符的文件指派相同的相關性分數 `1.0`。若要使用索引相似度演算法為 `keyword` 欄位上的相符結果評分，請將該欄位的 `use_similarity` 對應參數設為 `true`。如需詳細資訊，請參閱 [use_similarity 參數]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/#the-use_similarity-parameter)。

## 不區分大小寫的搜尋

若要不論大小寫都比對詞彙，請將 `case_insensitive` 參數設為 `true`。例如，即使搜尋詞彙為小寫，下列查詢仍會比對 `speaker` 欄位為 `HAMLET` 的文件：

```json
GET shakespeare/_search
{
  "query": {
    "term": {
      "speaker": {
        "value": "hamlet",
        "case_insensitive": true
      }
    }
  }
}
```
{% include copy-curl.html %}

儘管大小寫不同，回應仍包含相符的文件：

```json
{
  "took": 176,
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
      }
    ]
  }
}
```

若未使用 `case_insensitive`，相同的查詢不會傳回任何結果。

如果您經常在不區分大小寫的情況下搜尋某個欄位，請考慮在欄位對應中新增包含 `lowercase` 篩選器的[正規化器]({{site.url}}{{site.baseurl}}/analyzers/normalizers/)。正規化器會將已編製索引的值和搜尋詞彙都轉換為小寫，因此一般的 `term` 查詢不論大小寫都能相符。
{: .tip}

## 參數

此查詢接受欄位名稱（`<field>`）作為最上層參數：

```json
GET _search
{
  "query": {
    "term": {
      "<field>": {
        "value": "sample",
        ...
      }
    }
  }
}
```
{% include copy-curl.html %}

`<field>` 接受下列參數。除了 `value` 之外，所有參數皆為選用。

參數 | 資料類型 | 說明
:--- | :--- | :---
`value` | 字串、數字、布林值或日期 | 要在 `<field>` 所指定欄位中搜尋的詞彙。只有當文件的欄位值與該詞彙完全相符（包括正確的間距和大小寫）時，該文件才會出現在結果中。
`boost` | 浮點數 | 浮點數值，用於指定此欄位對相關性分數的權重。大於 1.0 的值會提高欄位的相關性。介於 0.0 與 1.0 之間的值會降低欄位的相關性。預設值為 1.0。
`case_insensitive` | 布林值 | 若為 `true`，則不論大小寫，將該值與已編製索引的欄位值進行比對。預設值為 `false`。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。
