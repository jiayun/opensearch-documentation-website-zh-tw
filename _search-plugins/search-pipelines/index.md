---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋管線"
nav_order: 100
has_children: true
has_toc: false
redirect_from:
  - /search-plugins/search-pipelines/
---

# 搜尋管線

您可以使用 _搜尋管線_ 來建置新的或重複使用現有的結果重新排名器、查詢重寫器，以及其他對查詢或結果進行操作的元件。搜尋管線可讓您更輕鬆地在 OpenSearch 中處理搜尋查詢與搜尋結果。將部分應用程式功能移至 OpenSearch 搜尋管線，可降低應用程式的整體複雜度。在搜尋管線中，您會指定一份搜尋處理器清單，由這些處理器執行模組化的工作。接著，您可以新增這些處理器或調整其順序，為您的應用程式自訂搜尋結果。

定義後的搜尋管線是整合至 OpenSearch 中、依序排列的搜尋處理器清單。下圖所示的管線會攔截查詢、對查詢進行處理、將查詢傳送至 OpenSearch、攔截結果、對結果進行處理，然後將結果傳回給呼叫端應用程式。

![搜尋處理器示意圖]({{site.url}}{{site.baseurl}}/images/search-pipelines.png)

管線的請求與回應處理都在協調節點上執行，因此不會進行分片層級的處理。
{: .note}

## 搜尋處理器

搜尋處理器依其執行階段分類：

- [搜尋請求處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-request-processors)：_搜尋請求處理器_ 會攔截搜尋請求（請求中傳遞的查詢與中繼資料），使用搜尋請求或對搜尋請求執行操作，然後將搜尋請求提交至索引。
- [搜尋回應處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-response-processors)：_搜尋回應處理器_ 會攔截搜尋回應與搜尋請求（請求中傳遞的查詢、結果與中繼資料），使用搜尋回應或對搜尋回應執行操作，然後傳回搜尋回應。
- [搜尋階段結果處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-phase-results-processors)：_搜尋階段結果處理器_ 會在協調節點層級的搜尋階段之間執行。它會攔截從某個搜尋階段擷取的結果，並在將結果傳遞至下一個搜尋階段之前加以轉換。

## 範例

若要建立搜尋管線，請向搜尋管線端點傳送請求，並指定依序排列的處理器清單。處理器會依照列出的順序執行：

```json
PUT /_search/pipeline/my_pipeline
{
  "request_processors": [
    {
      "filter_query" : {
        "tag" : "tag1",
        "description" : "This processor returns only publicly visible documents",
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

如需建立與更新搜尋管線的詳細資訊，請參閱[建立搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/creating-search-pipeline/)。

若要在查詢中使用管線，請在 `search_pipeline` 查詢參數中指定管線名稱：

```json
GET /my-index/_search?search_pipeline=my_pipeline
```
{% include copy-curl.html %}

您也可以在請求中使用暫時管線，或為索引設定預設管線。如需詳細資訊，請參閱[使用搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/using-search-pipeline/)。

如需擷取現有搜尋管線詳細資料的相關資訊，請參閱[擷取搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/retrieving-search-pipeline/)。

如需搜尋管線疑難排解的相關資訊，請參閱[偵錯搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/debugging-search-pipeline/)。

如需刪除搜尋管線的相關資訊，請參閱[刪除搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/deleting-search-pipeline/)。

## 手動與自動建立處理器

搜尋處理器可以手動或自動建立：

- [使用者定義的處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/)：您在搜尋管線中設定的處理器，如前述[範例](#example)所示。
- [系統產生的處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/system-generated-search-processors/)：OpenSearch 根據搜尋請求參數自動建立的處理器。

## 搜尋管線指標

如需擷取搜尋管線統計資料的相關資訊，請參閱[搜尋管線指標]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-pipeline-metrics/)。