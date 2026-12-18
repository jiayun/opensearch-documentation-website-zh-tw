---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "重新排名"
nav_order: 110
has_children: false
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
---

# 重新排名處理器
2.12 版引入
{: .label .label-purple }

`rerank` 搜尋回應處理器會攔截搜尋結果並重新排名。此處理器會依據文件的新分數，排列搜尋結果中文件的順序。

OpenSearch 支援下列重新排名類型。

類型 | 說明 | 最早可用版本
:--- | :--- | :---
[`ml_opensearch`](#the-ml_opensearch-rerank-type) | 套用 OpenSearch 提供的交叉編碼器 (cross-encoder) 模型。 | 2.12
[`by_field`](#the-by_field-rerank-type) | 依據使用者提供的欄位進行重新排名。 | 2.18

## 請求本文欄位

下表列出所有可用的請求欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`rerank_type` | 物件 | 必要 | 用於文件重新排名的重新排名類型。有效值為 `ml-opensearch` 和 `by_field`。
`context` | 物件 |  `ml_opensearch` 重新排名類型為必要。對於 `by_field` 重新排名類型為選用，且不影響結果。 | 為 `rerank` 處理器提供在查詢時進行重新排名所需的資訊。
`tag` | 字串 | 選用 | 處理器的識別碼。
`description` | 字串 | 選用 | 處理器的說明。
`ignore_failure` | 布林值 | 選用 | 若為 `true`，OpenSearch 會[忽略此處理器的任何失敗]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/creating-search-pipeline/#ignoring-processor-failures)，並繼續執行搜尋管線中其餘的處理器。預設為 `false`。

<!-- vale off -->
## ml_opensearch 重新排名類型
<!-- vale on -->
2.12 版引入
{: .label .label-purple }

若要使用交叉編碼器模型重新排名結果，請指定 `ml_opensearch` 重新排名類型。

### 先決條件

使用 `ml_opensearch` 重新排名類型之前，您必須先設定交叉編碼器模型。如需使用 OpenSearch 提供之模型的相關資訊，請參閱[交叉編碼器模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/#cross-encoder-models)。如需使用自訂模型的相關資訊，請參閱[自訂本機模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/custom-local-models/)。

`ml_opensearch` 重新排名類型支援下列欄位。所有欄位皆為必要。

欄位  | 資料類型 | 說明
:--- | :---  | :--- 
`ml_opensearch.model_id` | 字串 | 用於重新排名之交叉編碼器模型的模型 ID。如需更多資訊，請參閱[使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)。
`context.document_fields` | 陣列 | 文件欄位的陣列，用於指定要從哪些欄位擷取交叉編碼器模型所需的脈絡。

### 範例 

下列範例示範如何使用搜尋管線，其中包含以 `ml_opensearch` 重新排名類型實作的 `rerank` 處理器。如需完整範例，請參閱[使用交叉編碼器模型重新排名]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/rerank-cross-encoder/)。

### 建立搜尋管線

下列請求會建立包含 `rerank` 回應處理器的搜尋管線：

```json
PUT /_search/pipeline/rerank_pipeline
{
  "response_processors": [
    {
      "rerank": {
        "ml_opensearch": {
          "model_id": "gnDIbI0BfUsSoeNT_jAw"
        },
        "context": {
          "document_fields": [ "title", "text_representation"]
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 使用搜尋管線

將 OpenSearch 查詢與 `ext` 物件結合，該物件包含提供給大型語言模型 (LLM) 的查詢脈絡。請提供將用於重新排名結果的 `query_text`：

```json
POST /_search?search_pipeline=rerank_pipeline
{
  "query": {
    "match": {
      "text_representation": "Where is Albuquerque?"
    }
  },
  "ext": {
    "rerank": {
      "query_context": {
        "query_text": "Where is Albuquerque?"
      }
    }
  }
}
```
{% include copy-curl.html %}

您可以不指定 `query_text`，而改為提供包含重新排名所用文字之欄位的完整路徑。例如，若您在 `text_representation` 物件中指定子欄位 `query`，請在 `query_text_path` 參數中指定其路徑：

```json
POST /_search?search_pipeline=rerank_pipeline
{
  "query": {
    "match": {
      "text_representation": {
        "query": "Where is Albuquerque?"
      }
    }
  },
  "ext": {
    "rerank": {
      "query_context": {
        "query_text_path": "query.match.text_representation.query"
      }
    }
  }
}
```
{% include copy-curl.html %}

`query_context` 物件包含下列欄位。您必須提供 `query_text` 或 `query_text_path` 其中之一，但不能同時提供兩者。

欄位名稱 | 必要/選用 | 說明
:--- | :--- | :---  
`query_text` | `query_text` 或 `query_text_path` 必須恰好提供其中一個。 | 您要用來重新排名搜尋結果之問題的自然語言文字。
`query_text_path` | `query_text` 或 `query_text_path` 必須恰好提供其中一個。 | 您要用來重新排名搜尋結果之問題文字的完整 JSON 路徑。路徑允許的最大字元數為 `1000`。


<!-- vale off -->
## by_field 重新排名類型
<!-- vale on -->
2.18 版引入
{: .label .label-purple }

若要依文件欄位重新排名結果，請指定 `by_field` 重新排名類型。

`by_field` 物件支援下列欄位。

欄位  | 資料類型 | 必要/選用 | 說明
:--- | :---  | :--- | :--- 
`target_field` | 字串 | 必要 |  指定包含重新排名所用分數之欄位的欄位名稱或點路徑。
`remove_target_field` | 布林值 | 選用 | 若為 `true`，回應中不會包含用於執行重新排名的 `target_field`。預設為 `false`。
`keep_previous_score` | 布林值 | 選用 | 若為 `true`，回應中會包含一個欄位，內含重新排名前計算的分數。欄位名稱由 `previous_score_field` 指定。這在除錯時很有用。預設為 `false`。
`previous_score_field` | 字串 | 選用 | 當 `keep_previous_score` 為 `true` 時，用於儲存重新排名前計算之分數的欄位名稱。預設為 `previous_score`。僅在 `keep_previous_score` 為 `true` 時使用。

若您的索引已定義 `previous_score` 文件欄位，請將 `previous_score_field` 設為其他名稱（例如 `original_query_score`），以免覆寫搜尋結果中現有的欄位值。
{: .note}


### 範例 

下列範例示範如何使用搜尋管線，其中包含以 `by_field` 重新排名類型實作的 `rerank` 處理器。如需完整範例，請參閱[依文件欄位重新排名]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/rerank-by-field/)。

### 建立搜尋管線

下列請求會建立搜尋管線，其中包含 `by_field` 重新排名類型的回應處理器，該處理器會依 `reviews.stars` 欄位排列文件，並指定傳回原始文件分數：

```json
PUT /_search/pipeline/rerank_byfield_pipeline
{
  "response_processors": [
    {
      "rerank": {
        "by_field": {
          "target_field": "reviews.stars",
          "keep_previous_score" : true
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 使用搜尋管線

若要將搜尋管線套用至查詢，請在查詢參數中提供搜尋管線名稱：

```json
POST /book-index/_search?search_pipeline=rerank_byfield_pipeline
{
  "query": {
     "match_all": {}
  }
}
```
{% include copy-curl.html %}

## 後續步驟

- 進一步了解[重新排名搜尋結果]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/reranking-search-results/)。
- 參閱[使用交叉編碼器模型重新排名]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/rerank-cross-encoder/)的完整範例。
- 參閱[依文件欄位重新排名]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/rerank-by-field/)的完整範例。
- 參閱[使用外部託管的交叉編碼器模型依欄位重新排名]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/rerank-by-field-cross-encoder/)的綜合範例。
- 如需使用 Amazon Bedrock、Amazon SageMaker 和 Cohere 上託管之模型重新排名結果的教學，請參閱[重新排名搜尋結果教學]({{site.url}}{{site.baseurl}}/tutorials/reranking/)。