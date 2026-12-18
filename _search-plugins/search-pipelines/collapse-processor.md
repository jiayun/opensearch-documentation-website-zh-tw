---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Collapse
nav_order: 10
has_children: false
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
---

# Collapse 處理器
於 2.12 版推出
{: .label .label-purple }

`collapse` 回應處理器會捨棄特定欄位值與結果集中先前文件相同的命中結果。
這類似於在搜尋請求中傳遞 `collapse` 參數，但此回應處理器是在從所有分片擷取結果後，才套用至
回應。`collapse` 回應處理器可以搭配 `rescore` 搜尋
請求參數使用，也可以在重新排名回應處理器之後套用。

使用 `collapse` 回應處理器時，傳回的結果可能會少於 `size` 筆，因為命中結果是從大小已經小於或等於 `size` 的集合中捨棄的。若要提高傳回 `size` 筆命中結果的可能性，請使用
`oversample` 請求處理器與 `truncate_hits` 回應處理器，如[此範例]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/truncate-hits-processor/#oversample-collapse-and-truncate-hits)所示。

## 請求本文欄位

下表列出所有請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`field` | 字串 | 要從每個傳回的搜尋命中結果中讀取其值的欄位。每個欄位值只會在搜尋回應中傳回第一筆命中結果。必要。
`context_prefix` | 字串 | 可用於從特定範圍讀取 `original_size` 變數，以避免衝突。選用。
`tag` | 字串 | 處理器的識別碼。選用。
`description` | 字串 | 處理器的說明。選用。
`ignore_failure` | 布林值 | 若為 `true`，OpenSearch 會[忽略此處理器的任何失敗]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/creating-search-pipeline/#ignoring-processor-failures)，並繼續執行搜尋管線中其餘的處理器。選用。預設為 `false`。

## 範例

下列範例示範如何使用含有 `collapse` 處理器的搜尋管線。

### 設定

建立多份文件，其中包含用於摺疊的欄位：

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

建立僅依 `color` 欄位摺疊的管線：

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

### 使用搜尋管線

在此範例中，您會在依 `color` 欄位摺疊之前，請求前三份文件。由於前兩份文件的 `color` 相同，第二份文件會被捨棄，
因此請求會傳回第一份和第三份文件：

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
