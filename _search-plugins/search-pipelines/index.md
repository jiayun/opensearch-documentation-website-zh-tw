---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋管線"
nav_order: 10
parent: Modifying searches
has_children: true
has_toc: false
redirect_from:
  - /search-plugins/search-pipelines/
---

# 搜尋管線

您可以使用_搜尋管線_來建置新的或重複使用現有的結果重新排名器、查詢改寫器，以及其他對查詢或結果進行操作的元件。搜尋管線可讓您更輕鬆地在 OpenSearch 中處理搜尋查詢與搜尋結果。將部分應用程式功能移至 OpenSearch 搜尋管線中，可降低應用程式的整體複雜度。您可以在搜尋管線中指定一份搜尋處理器清單，由這些處理器執行模組化的工作。接著，您可以新增這些處理器或調整其順序，為您的應用程式自訂搜尋結果。

定義完成後，搜尋管線就是整合至 OpenSearch 中、依序排列的搜尋處理器清單。下圖所示的管線會攔截查詢、對查詢進行處理、將查詢傳送至 OpenSearch、攔截結果、對結果進行處理，然後將結果傳回給呼叫的應用程式。

![搜尋處理器示意圖]({{site.url}}{{site.baseurl}}/images/search-pipelines.png)

管線的請求處理與回應處理皆在協調節點上執行，因此不會進行分片層級的處理。
{: .note}

## 搜尋處理器

搜尋處理器依其執行的階段分類：

- [搜尋請求處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-request-processors)：_搜尋請求處理器_會攔截搜尋請求（請求中傳入的查詢與中繼資料），利用搜尋請求或對搜尋請求執行操作，然後將搜尋請求提交至索引。
- [搜尋回應處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-response-processors)：_搜尋回應處理器_會攔截搜尋回應與搜尋請求（請求中傳入的查詢、結果與中繼資料），利用搜尋回應或對搜尋回應執行操作，然後傳回搜尋回應。
- [搜尋階段結果處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/#search-phase-results-processors)：_搜尋階段結果處理器_會在協調節點層級的各搜尋階段之間執行。它會攔截從某一搜尋階段擷取的結果，並在將結果傳遞至下一個搜尋階段之前進行轉換。

## 範例

若要建立搜尋管線，請將請求傳送至搜尋管線端點，並指定依序排列的處理器清單。處理器會依照列出的順序執行：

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

您也可以在請求中使用暫時性管線，或為索引設定預設管線。如需詳細資訊，請參閱[使用搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/using-search-pipeline/)。

如需擷取現有搜尋管線詳細資料的相關資訊，請參閱[擷取搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/retrieving-search-pipeline/)。

如需搜尋管線疑難排解的相關資訊，請參閱[偵錯搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/debugging-search-pipeline/)。

如需刪除搜尋管線的相關資訊，請參閱[刪除搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/deleting-search-pipeline/)。

## 使用者定義處理器與系統產生處理器

您在搜尋管線中設定的處理器（如前述[範例](#example)所示）稱為_使用者定義處理器_。如需所有使用者定義處理器的清單，請參閱[使用者定義搜尋處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/)。

當搜尋請求使用特定功能時，OpenSearch 也可以自動建立處理器。這些系統產生的處理器會在管線中的使用者定義處理器之前或之後執行。如需詳細資訊，請參閱[依據請求自動處理]({{site.url}}{{site.baseurl}}/search-plugins/modifying-searches/automatic-processing/)。

## 搜尋管線指標

如需擷取搜尋管線統計資料的相關資訊，請參閱[搜尋管線指標]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-pipeline-metrics/)。