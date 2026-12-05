---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "關鍵字搜尋"
has_children: false
nav_order: 10
---

# 關鍵字搜尋

OpenSearch 預設使用 [Okapi BM25](https://en.wikipedia.org/wiki/Okapi_BM25) 演算法計算文件分數。BM25 是一種以關鍵字為基礎的演算法，會針對查詢中出現的字詞執行詞彙搜尋（lexical search）。

在判定文件的相關性時，BM25 會根據[詞頻／逆向文件頻率 (TF/IDF)](https://en.wikipedia.org/wiki/Tf%E2%80%93idf) 考量下列因素：

- _詞頻_ 規定搜尋詞彙出現次數越多的文件，相關性越高。

- _逆向文件頻率_ 會對語料庫中所有文件都常出現的字詞（例如「the」之類的冠詞）給予較低的權重。

- _欄位長度正規化_ 會對較短欄位中的相符項目給予較高的權重。出現在簡短標題中的詞彙，比出現在冗長描述中的相同詞彙更具意義。

## 範例

下列範例查詢會在 `shakespeare` 索引中搜尋字詞 `long live king`：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": "long live king"
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件，每份文件的相關性分數位於 `_score` 欄位中。下列回應已縮減為兩份文件：

```json
{
  "took": 7,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2352,
      "relation": "eq"
    },
    "max_score": 8.537016,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "32437",
        "_score": 8.537016,
        "_source": {
          "type": "line",
          "line_id": 32438,
          "play_name": "Hamlet",
          "speech_number": 3,
          "line_number": "1.1.3",
          "speaker": "BERNARDO",
          "text_entry": "Long live the king!"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "83798",
        "_score": 7.510594,
        "_source": {
          "type": "line",
          "line_id": 83799,
          "play_name": "Richard III",
          "speech_number": 42,
          "line_number": "3.7.242",
          "speaker": "BUCKINGHAM",
          "text_entry": "Long live Richard, Englands royal king!"
        }
      }
    ]
  }
}
```

## 相似度演算法

相似度演算法決定 OpenSearch 如何為相符的文件評分。下表列出您可以在欄位對應中依名稱指定的內建相似度演算法。

演算法 | 說明
:--- | :---
`BM25` | 預設的 [Okapi BM25](https://en.wikipedia.org/wiki/Okapi_BM25) 相似度演算法，由 Lucene 的 `BM25Similarity` 實作。
`boolean` | 為詞彙指派等於其提升值 (boost) 的分數。若您希望文件分數僅取決於詞彙是否相符，請使用 `boolean` 相似度。

您也可以在索引設定中，使用 `BM25`、`LegacyBM25`、`DFR`、`DFI`、`IB`、`LMDirichlet`、`LMJelinekMercer` 或 `scripted` 類型設定自訂相似度。如需詳細資訊，請參閱[相似度]({{site.url}}{{site.baseurl}}/im-plugin/similarity/)。

從 OpenSearch 3.0 開始，`BM25` 相似度使用 Lucene 的 `BM25Similarity`。此實作從 BM25 公式的分子中省略了常數因子 `k1 + 1`（請參閱對應的 [Lucene GitHub 問題](https://github.com/apache/lucene/issues/9609)）。因此，分數會比先前版本低；當 `k1` 為預設值 `1.2` 時，分數約為先前版本的 2.2 分之一。由於此常數因子會套用至每份文件，因此結果的順序不會改變。如果您的應用程式會將分數與固定閾值（例如 `min_score` 值）進行比較，請在升級時調整這些閾值。若要保留先前版本的分數，請使用 `LegacyBM25` 相似度。如需詳細資訊，請參閱[設定舊版 BM25 相似度](#configuring-legacy-bm25-similarity)。
{: .note}

## 指定相似度

在欄位層級設定對應時，您可以在 `similarity` 參數中指定相似度演算法。

例如，下列請求為 `boolean_field` 指定 `boolean` 相似度。`bm25_field` 則使用預設的 `BM25` 相似度：

```json
PUT /sample-index
{
  "mappings": {
    "properties": {
      "bm25_field": {
        "type": "text"
      },
      "boolean_field": {
        "type": "text",
        "similarity": "boolean"
      }
    }
  }
}
```
{% include copy-curl.html %}

將一份在兩個欄位中都包含相同文字的文件編製索引：

```json
PUT /sample-index/_doc/1
{
  "bm25_field": "Wireless noise-canceling headphones with wireless charging case",
  "boolean_field": "Wireless noise-canceling headphones with wireless charging case"
}
```
{% include copy-curl.html %}

在 `boolean_field` 中搜尋兩個字詞：

```json
GET /sample-index/_search
{
  "query": {
    "match": {
      "boolean_field": "wireless headphones"
    }
  }
}
```
{% include copy-curl.html %}

每個相符的詞彙都會為分數貢獻其提升值 `1`，因此文件的分數為 `2`。詞彙在欄位中出現的次數以及欄位的長度都不會影響分數：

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
    "max_score": 2.0,
    "hits": [
      {
        "_index": "sample-index",
        "_id": "1",
        "_score": 2.0,
        "_source": {
          "bm25_field": "Wireless noise-canceling headphones with wireless charging case",
          "boolean_field": "Wireless noise-canceling headphones with wireless charging case"
        }
      }
    ]
  }
}
```

## 設定 BM25 相似度

若要變更 BM25 參數，請在索引設定中定義 `BM25` 類型的自訂相似度，然後將其套用至對應中的欄位：

```json
PUT /sample-index
{
  "settings": {
    "index": {
      "similarity": {
        "custom_similarity": {
          "type": "BM25",
          "k1": 1.2,
          "b": 0.75,
          "discount_overlaps": true
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "title": {
        "type": "text",
        "similarity": "custom_similarity"
      }
    }
  }
}
```
{% include copy-curl.html %}

`BM25` 相似度支援下列參數。

參數 | 資料類型 | 說明
:--- | :--- | :---
`k1` | 浮點數 | 決定非線性詞頻正規化（飽和）的特性。必須為 `0` 或更大。預設值為 `1.2`。
`b` | 浮點數 | 決定文件長度對詞頻值進行正規化的程度。有效值介於 `0` 與 `1` 之間。預設值為 `0.75`。
`discount_overlaps` | 布林值 | 決定計算正規化值 (norm) 時是否忽略重疊詞元（位置增量為零的詞元）。預設值為 `true`（計算正規化值時不計入重疊詞元）。

若要將相似度套用至索引中的所有欄位，請將其命名為 `default`。如需詳細資訊，請參閱[相似度]({{site.url}}{{site.baseurl}}/im-plugin/similarity/)。

## 設定舊版 BM25 相似度

`LegacyBM25` 相似度已淘汰，並將在未來版本中移除。
{: .warning}

`LegacyBM25` 相似度使用 OpenSearch 3.0 之前版本的 BM25 實作，其分數中包含常數因子 `k1 + 1`。若要保留先前版本的分數，請定義 `LegacyBM25` 類型的相似度。下列請求將相似度命名為 `default`，使其套用至索引中的所有欄位：

```json
PUT /sample-index
{
  "settings": {
    "index": {
      "similarity": {
        "default": {
          "type": "LegacyBM25",
          "k1": 1.2,
          "b": 0.75
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

## 後續步驟

- 了解[查詢與篩選脈絡]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)。
- 了解 OpenSearch 支援的[查詢類型]({{site.url}}{{site.baseurl}}/query-dsl/index/)。
