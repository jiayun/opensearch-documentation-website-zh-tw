---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "截斷搜尋結果"
nav_order: 150
has_children: false
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
---

# 截斷搜尋結果處理器
於 2.12 版推出
{: .label .label-purple }

`truncate_hits` 回應處理器會在達到指定的命中數後，捨棄其餘傳回的搜尋命中結果。`truncate_hits` 處理器的設計是搭配 [`oversample` 請求處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/oversample-processor/) 使用，但也可以單獨使用。

`target_size` 參數（用於指定截斷位置）為選用。如果未指定，OpenSearch 會使用由
`oversample` 處理器設定的 `original_size` 變數（如果有的話）。

以下是常見的使用模式：

1. 將 `oversample` 處理器新增至請求管線，以擷取較大的結果集。
1. 在回應管線中，套用重新排名處理器（可能會將原本請求的前 N 筆以外的結果提升排名）或 `collapse` 處理器（可能會在去除重複項後捨棄部分結果）。
1. 套用 `truncate` 處理器，以傳回（最多）原本請求的命中數。

## 請求本文欄位

下表列出所有請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`target_size` | 整數 | 要傳回的搜尋命中結果數量上限（>=0）。如果未指定，處理器會嘗試讀取 `original_size` 變數，若該變數不存在則會失敗。選用。
`context_prefix` | 字串 | 可用於從特定範圍讀取 `original_size` 變數，以避免衝突。選用。
`tag` | 字串 | 處理器的識別碼。選用。
`description` | 字串 | 處理器的說明。選用。
`ignore_failure` | 布林值 | 如果為 `true`，OpenSearch 會[忽略此處理器的任何失敗]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/creating-search-pipeline/#ignoring-processor-failures)，並繼續執行搜尋管線中的其餘處理器。選用。預設為 `false`。

## 範例

以下範例示範如何使用包含 `truncate` 處理器的搜尋管線。

### 設定

建立名為 `my_index` 且包含許多文件的索引：

```json
POST /_bulk
{ "create":{"_index":"my_index","_id":1}}
{ "doc": { "title" : "document 1" }}
{ "create":{"_index":"my_index","_id":2}}
{ "doc": { "title" : "document 2" }}
{ "create":{"_index":"my_index","_id":3}}
{ "doc": { "title" : "document 3" }}
{ "create":{"_index":"my_index","_id":4}}
{ "doc": { "title" : "document 4" }}
{ "create":{"_index":"my_index","_id":5}}
{ "doc": { "title" : "document 5" }}
{ "create":{"_index":"my_index","_id":6}}
{ "doc": { "title" : "document 6" }}
{ "create":{"_index":"my_index","_id":7}}
{ "doc": { "title" : "document 7" }}
{ "create":{"_index":"my_index","_id":8}}
{ "doc": { "title" : "document 8" }}
{ "create":{"_index":"my_index","_id":9}}
{ "doc": { "title" : "document 9" }}
{ "create":{"_index":"my_index","_id":10}}
{ "doc": { "title" : "document 10" }}
```
{% include copy-curl.html %}

### 建立搜尋管線

以下請求會建立名為 `my_pipeline` 的搜尋管線，其中包含 `truncate_hits` 回應處理器，會捨棄前五筆之後的命中結果：

```json
PUT /_search/pipeline/my_pipeline 
{
  "response_processors": [
    {
      "truncate_hits" : {
        "tag" : "truncate_1",
        "description" : "This processor will discard results after the first 5.",
        "target_size" : 5
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 使用搜尋管線

在不使用搜尋管線的情況下，搜尋 `my_index` 中的文件：

```json
POST /my_index/_search
{
  "size": 8
}
```
{% include copy-curl.html %}

回應包含八筆命中結果：

<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took" : 13,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 10,
      "relation" : "eq"
    },
    "max_score" : 1.0,
    "hits" : [
      {
        "_index" : "my_index",
        "_id" : "1",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 1"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "2",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 2"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "3",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 3"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "4",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 4"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "5",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 5"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "6",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 6"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "7",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 7"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "8",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 8"
          }
        }
      }
    ]
  }
}
```
</details>

若要使用管線進行搜尋，請在 `search_pipeline` 查詢參數中指定管線名稱：

```json
POST /my_index/_search?search_pipeline=my_pipeline
{
  "size": 8
}
```
{% include copy-curl.html %}

儘管請求了 8 筆且有 10 筆可用，回應仍只包含 5 筆命中結果：

<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took" : 3,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 10,
      "relation" : "eq"
    },
    "max_score" : 1.0,
    "hits" : [
      {
        "_index" : "my_index",
        "_id" : "1",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 1"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "2",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 2"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "3",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 3"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "4",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 4"
          }
        }
      },
      {
        "_index" : "my_index",
        "_id" : "5",
        "_score" : 1.0,
        "_source" : {
          "doc" : {
            "title" : "document 5"
          }
        }
      }
    ]
  }
}
```
</details>

## 過度取樣、摺疊與截斷搜尋結果

以下是更貼近實際情況的範例：您使用 `oversample` 請求許多候選文件，使用 `collapse` 移除特定欄位重複的文件（以取得更多樣化的結果），然後使用 `truncate` 傳回原本請求的文件數量（以避免從叢集傳回大量結果酬載）。


### 設定

建立許多包含要用於摺疊之欄位的文件：

```json
POST /_bulk
{ "create":{"_index":"my_index","_id":1}}
{ "title" : "document 1", "color":"blue" }
{ "create":{"_index":"my_index","_id":2}}
{ "title" : "document 2", "color":"blue" }
{ "create":{"_index":"my_index","_id":3}}
{ "title" : "document 3", "color":"red" }
{ "create":{"_index":"my_index","_id":4}}
{ "title" : "document 4", "color":"red" }
{ "create":{"_index":"my_index","_id":5}}
{ "title" : "document 5", "color":"yellow" }
{ "create":{"_index":"my_index","_id":6}}
{ "title" : "document 6", "color":"yellow" }
{ "create":{"_index":"my_index","_id":7}}
{ "title" : "document 7", "color":"orange" }
{ "create":{"_index":"my_index","_id":8}}
{ "title" : "document 8", "color":"orange" }
{ "create":{"_index":"my_index","_id":9}}
{ "title" : "document 9", "color":"green" }
{ "create":{"_index":"my_index","_id":10}}
{ "title" : "document 10", "color":"green" }
``` 
{% include copy-curl.html %}

建立僅依 `color` 欄位進行摺疊的管線：

```json
PUT /_search/pipeline/collapse_pipeline
{
  "response_processors": [
    {
      "collapse" : {
        "field": "color"
      }
    }
  ]
}
```
{% include copy-curl.html %}

建立另一個會先過度取樣、再摺疊，然後截斷結果的管線：

```json
PUT /_search/pipeline/oversampling_collapse_pipeline
{
  "request_processors": [
    {
      "oversample": {
        "sample_factor": 3
      }
    }
  ],
  "response_processors": [
    {
      "collapse" : {
        "field": "color"
      }
    },
    {
      "truncate_hits": {
        "description": "Truncates back to the original size before oversample increased it."
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 不使用過度取樣的摺疊

在此範例中，您會先請求前三個文件，再依 `color` 欄位進行摺疊。由於前兩個文件具有相同的 `color`，第二個文件會被捨棄，因此請求會傳回第一個和第三個文件：

```json
POST /my_index/_search?search_pipeline=collapse_pipeline
{
  "size": 3
}
```
{% include copy-curl.html %}


<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took" : 2,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 10,
      "relation" : "eq"
    },
    "max_score" : 1.0,
    "hits" : [
      {
        "_index" : "my_index",
        "_id" : "1",
        "_score" : 1.0,
        "_source" : {
          "title" : "document 1",
          "color" : "blue"
        }
      },
      {
        "_index" : "my_index",
        "_id" : "3",
        "_score" : 1.0,
        "_source" : {
          "title" : "document 3",
          "color" : "red"
        }
      }
    ]
  },
  "profile" : {
    "shards" : [ ]
  }
}
```
</details>


### 過度取樣、摺疊與截斷

現在您將使用 `oversampling_collapse_pipeline`，它會請求前 9 個文件（將大小乘以 3），依 `color` 去除重複項，然後傳回前 3 筆命中結果：

```json
POST /my_index/_search?search_pipeline=oversampling_collapse_pipeline
{
  "size": 3
}
```
{% include copy-curl.html %}


<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took" : 2,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 10,
      "relation" : "eq"
    },
    "max_score" : 1.0,
    "hits" : [
      {
        "_index" : "my_index",
        "_id" : "1",
        "_score" : 1.0,
        "_source" : {
          "title" : "document 1",
          "color" : "blue"
        }
      },
      {
        "_index" : "my_index",
        "_id" : "3",
        "_score" : 1.0,
        "_source" : {
          "title" : "document 3",
          "color" : "red"
        }
      },
      {
        "_index" : "my_index",
        "_id" : "5",
        "_score" : 1.0,
        "_source" : {
          "title" : "document 5",
          "color" : "yellow"
        }
      }
    ]
  },
  "profile" : {
    "shards" : [ ]
  }
}
```
</details>


