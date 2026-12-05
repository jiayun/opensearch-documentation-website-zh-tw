---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Query DSL
nav_order: 2
has_children: true
nav_exclude: true
has_toc: false
permalink: /query-dsl/
redirect_from:
  - /opensearch/query-dsl/
  - /opensearch/query-dsl/index/
  - /docs/opensearch/query-dsl/
  - /query-dsl/query-dsl/
  - /query-dsl/index/
---

{%- comment -%}The `/docs/opensearch/query-dsl/` redirect is specifically to support the UI links in OpenSearch Dashboards 1.0.0.{%- endcomment -%}

# Query DSL

OpenSearch 提供一種稱為*查詢領域特定語言（query domain-specific language，DSL）*的搜尋語言，可讓您用來搜尋資料。Query DSL 是一種具有 JSON 介面的彈性語言。

若要使用 Query DSL 進行搜尋，請在 [Search API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search/) 請求本文的 `query` 欄位中指定查詢。OpenSearch 中最簡單的搜尋之一是使用 `match_all` 查詢，它會比對索引中的所有文件：

```json
GET testindex/_search
{
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

回應包含索引中的所有文件，每份文件的相關性分數皆為 `1.0`：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
      "value": 4,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "testindex",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "title": "The wind rises"
        }
      },
      {
        "_index": "testindex",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "title": "Gone with the wind",
          "description": "A 1939 American epic historical film"
        }
      },
      {
        "_index": "testindex",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "title": "Windy city"
        }
      },
      {
        "_index": "testindex",
        "_id": "4",
        "_score": 1.0,
        "_source": {
          "article title": "Wind turbines"
        }
      }
    ]
  }
}
```
</details>

一個查詢可以由多個查詢子句組成。您可以組合查詢子句以產生複雜的查詢。每個查詢子句會在查詢脈絡或篩選脈絡中執行：查詢脈絡會計算相關性分數，而篩選脈絡只會判斷文件是否相符。如需詳細資訊，請參閱[查詢與篩選脈絡]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)。

## 查詢類型

大致而言，查詢可分為兩類：

- _葉查詢（Leaf queries）_會在特定的一個或多個欄位中搜尋指定的值。您可以單獨使用葉查詢。
- _複合查詢（Compound queries）_作為多個葉子句或複合子句的包裝，用於組合其結果，或變更其比對文件及為文件評分的方式。

下表列出各查詢類別。

類別 | 說明
:--- | :---
[全文查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/index/) | 搜尋經過分析的文字欄位。除非您指定不同的搜尋分析器，否則全文查詢會使用為該欄位編製索引時所用的相同分析器來分析查詢字串。
[詞彙層級查詢]({{site.url}}{{site.baseurl}}/query-dsl/term/index/) | 搜尋包含確切詞彙（例如 ID 或值範圍）的文件。詞彙層級查詢不會分析搜尋詞彙。
[複合查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/index/) | 組合或修改其他查詢。複合查詢包括 Boolean、boosting、constant score、disjunction max、function score 及 hybrid 查詢。
[AI 與向量搜尋查詢]({{site.url}}{{site.baseurl}}/query-dsl/ai-vector-search/) | 搜尋向量嵌入，或使用機器學習模型處理查詢。這類查詢包括 k-NN、neural、neural sparse 及 agentic 查詢。
[特殊查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/index/) | 執行評分、篩選及公用程式操作，例如 `distance_feature`、`more_like_this`、`percolate`、`rank_feature`、`script`、`script_score` 及 `wrapper` 查詢。
[地理與 xy 查詢]({{site.url}}{{site.baseurl}}/query-dsl/geo-and-xy/index/) | 搜尋包含地理資料，或包含二維座標系統中的點與形狀的文件。
[聯結查詢]({{site.url}}{{site.baseurl}}/query-dsl/joining/) | 搜尋巢狀欄位，或傳回符合特定查詢的父文件與子文件。聯結查詢包括 `nested`、`has_child`、`has_parent` 及 `parent_id` 查詢。
[Span 查詢]({{site.url}}{{site.baseurl}}/query-dsl/span/) | 執行精確的位置搜尋。Span 查詢是低階查詢，可控制指定查詢詞彙的順序與鄰近程度。

## 文字欄位中的特殊字元

標準分析器會依照 Unicode 標準所定義的字詞邊界分割文字，因此含有特殊字元（例如連字號）的 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 欄位值不會被編製索引為單一值。例如，標準分析器會將 `User-1` 分割為詞元 `user` 與 `1`。因此，針對某個值的全文查詢可能會比對到包含不同值的文件。這可能導致文件遭到非預期的篩選，並可能危及對文件存取的控制。

例如，假設某個索引的 `user.id` 欄位對應為 `text`，且兩份文件中分別包含值 `User-1` 與 `User-2`。下列查詢會搜尋 `User-1`：

```json
GET users/_search
{
  "query": {
    "match": {
      "user.id": "User-1"
    }
  }
}
```
{% include copy-curl.html %}

兩份文件都會相符，因為它們都包含 `user` 詞元：

```json
{
  "took": 6,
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
    "max_score": 0.3979403,
    "hits": [
      {
        "_index": "users",
        "_id": "1",
        "_score": 0.3979403,
        "_source": {
          "user": {
            "id": "User-1"
          }
        }
      },
      {
        "_index": "users",
        "_id": "2",
        "_score": 0.082873434,
        "_source": {
          "user": {
            "id": "User-2"
          }
        }
      }
    ]
  }
}
```

若要比對確切的值，請使用自訂分析器，或將欄位對應為 `keyword`。如需詳細資訊，請參閱 [Keyword 欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/)。如需被視為字詞邊界的字元清單，請參閱[字詞邊界](https://unicode.org/reports/tr29/#Word_Boundaries)。

## 高成本查詢

高成本查詢可能會耗用大量記憶體，並導致叢集效能下降。下列查詢可能會耗用大量資源：

- [`fuzzy`]({{site.url}}{{site.baseurl}}/query-dsl/term/fuzzy/) 查詢
- [`prefix`]({{site.url}}{{site.baseurl}}/query-dsl/term/prefix/) 查詢
- 針對 [`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 與 [`keyword`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/) 欄位的 [`range`]({{site.url}}{{site.baseurl}}/query-dsl/term/range/) 查詢
- [`regexp`]({{site.url}}{{site.baseurl}}/query-dsl/term/regexp/) 查詢
- [`wildcard`]({{site.url}}{{site.baseurl}}/query-dsl/term/wildcard/) 查詢
- 在內部轉換為前綴查詢的 [`query_string`]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) 查詢
- [聯結查詢]({{site.url}}{{site.baseurl}}/query-dsl/joining/)（`nested`、`has_child`、`has_parent` 及 `parent_id`）
- [`percolate`]({{site.url}}{{site.baseurl}}/query-dsl/specialized/percolate/) 查詢
- [`script`]({{site.url}}{{site.baseurl}}/query-dsl/specialized/script/) 與 [`script_score`]({{site.url}}{{site.baseurl}}/query-dsl/specialized/script-score/) 查詢
- 針對[衍生欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/derived/)的查詢
- 針對以前綴樹儲存形狀之 geoshape 欄位的 [`geo_shape`]({{site.url}}{{site.baseurl}}/query-dsl/geo-and-xy/geoshape/) 查詢

若要禁止高成本查詢，請將 `search.allow_expensive_queries` 叢集設定設為 `false`：

```json
PUT _cluster/settings
{
  "persistent": {
    "search.allow_expensive_queries": false
  }
}
```
{% include copy-curl.html %}

當此設定為 `false` 時，OpenSearch 會拒絕高成本查詢。如需此設定的詳細資訊，請參閱[搜尋設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/search-settings/)。

若要追蹤高成本查詢，請啟用[分片慢速記錄檔]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/logs/#shard-slow-logs)。
{: .tip}
