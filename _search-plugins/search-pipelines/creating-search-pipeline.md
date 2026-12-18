---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立搜尋管線"
nav_order: 10
has_children: false
parent: Search pipelines
grand_parent: Modifying searches
---

# 建立搜尋管線

搜尋管線儲存在叢集狀態中。若要建立搜尋管線，您必須在 OpenSearch 叢集中設定一份有序的處理器清單。管線中可以包含多個相同類型的處理器。每個處理器都有一個 `tag` 識別碼，用來與其他處理器區別。為特定處理器加上標記有助於對錯誤訊息進行偵錯，尤其是在您新增多個相同類型的處理器時。

#### 請求範例

下列請求會建立一個搜尋管線，其中包含一個 `filter_query` 請求處理器，該處理器使用詞彙查詢 (term query) 僅傳回公開訊息；另外還包含一個回應處理器，會將欄位 `message` 重新命名為 `notification`：

```json
PUT /_search/pipeline/my_pipeline 
{
  "request_processors": [
    {
      "filter_query" : {
        "tag" : "tag1",
        "description" : "This processor is going to restrict to publicly visible documents",
        "query" : {
          "term": {
            "visibility": "public"
          }
        }
      }
    }
  ],
  "response_processors": [
    {
      "rename_field": {
        "field": "message",
        "target_field": "notification"
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 忽略處理器失敗

根據預設，如果搜尋管線中的某個處理器失敗，管線就會停止。如果您希望在處理器失敗時管線仍繼續執行，可以在建立管線時，將該處理器的 `ignore_failure` 參數設為 `true`：

```json
"filter_query" : {
  "tag" : "tag1",
  "description" : "This processor is going to restrict to publicly visible documents",
  "ignore_failure": true,
  "query" : {
    "term": {
      "visibility": "public"
    }
  }
}
```

如果處理器失敗，OpenSearch 會記錄該失敗，並繼續執行搜尋管線中所有其餘的處理器。若要檢查是否發生任何失敗，您可以使用[搜尋管線指標]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-pipeline-metrics/)。

## 更新搜尋管線

若要動態更新搜尋管線，請使用 Search Pipeline API 取代該搜尋管線。

#### 請求範例

下列請求範例會透過新增一個 `filter_query` 請求處理器和一個 `rename_field` 回應處理器來更新插入 (upsert) `my_pipeline`：

```json
PUT /_search/pipeline/my_pipeline
{
  "request_processors": [
    {
      "filter_query": {
        "tag": "tag1",
        "description": "This processor returns only publicly visible documents",
        "query": {
          "term": {
            "visibility": "public"
          }
        }
      }
    }
  ],
  "response_processors": [
    {
      "rename_field": {
        "field": "message",
        "target_field": "notification"
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 搜尋管線版本

建立管線時，您可以在 `version` 參數中為管線指定版本：

```json
PUT _search/pipeline/my_pipeline
{
  "version": 1234,
  "request_processors": [
    {
      "script": {
        "source": """
           if (ctx._source['size'] > 100) {
             ctx._source['explain'] = false;
           }
         """
      }
    }
  ]
}
```
{% include copy-curl.html %}

之後所有 `get pipeline` 請求的回應中都會提供該版本：

```json
GET _search/pipeline/my_pipeline
```

回應中包含管線版本：

<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "my_pipeline": {
    "version": 1234,
    "request_processors": [
      {
        "script": {
          "source": """
           if (ctx._source['size'] > 100) {
             ctx._source['explain'] = false;
           }
         """
        }
      }
    ]
  }
}
```
</details>
