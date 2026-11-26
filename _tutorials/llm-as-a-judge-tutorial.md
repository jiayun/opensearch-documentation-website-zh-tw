---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: LLM-as-a-Judge
has_children: false
nav_order: 70
---

# 使用 LLM-as-a-Judge 評估搜尋相關性

LLM-as-a-Judge 是一種使用大型語言模型（LLM）自動評估搜尋結果相關性的技術。手動標註搜尋結果既耗時，不同標註人員之間的結果也不一致。LLM-as-a-Judge 將此流程自動化，讓您能經常且可重複地評估搜尋品質。

完成本教學後，您可以使用 LLM 產生的判斷結果[執行實驗以評估搜尋品質]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/evaluate-search-quality/#creating-a-pointwise-experiment)。

## 先決條件

本教學需要外部 LLM 提供者（OpenAI、Amazon Bedrock）的 API 金鑰。

使用外部 LLM 會依所評估的查詢與結果數量產生 API 費用。
{: .note}

啟用 Search Relevance Workbench，並設定下列設定：

```json
PUT /_cluster/settings
{
  "persistent": {
    "plugins.search_relevance.workbench_enabled": true,
    "plugins.ml_commons.only_run_on_ml_node": "false"
  }
}
```
{% include copy-curl.html %}

## 步驟 1：設定模型

首先，建立連至外部託管 LLM 的連接器。本教學使用 OpenAI，但您可以調整以適用其他提供者，例如 Amazon Bedrock。可用的藍圖清單，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/#llm-judgment-blueprints-for-search-relevance-workbench)。請將 `<YOUR_API_KEY>` 替換為您的 OpenAI API 金鑰：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "OpenAI Chat Connector",
  "description": "Connector to OpenAI Chat API for LLM judgments",
  "version": "1",
  "protocol": "http",
  "parameters": {
    "endpoint": "api.openai.com",
    "model": "gpt-4o-mini"
  },
  "credential": {
    "openAI_key": "<YOUR_API_KEY>"
  },
  "client_config": {
    "max_retry_times": 3,
    "retry_backoff_policy": "exponential_full_jitter"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://${parameters.endpoint}/v1/chat/completions",
      "headers": {
        "Authorization": "Bearer ${credential.openAI_key}",
        "Content-Type": "application/json"
      },
      "request_body": "{\"model\":\"${parameters.model}\",\"messages\":[{\"role\":\"system\",\"content\":\"${parameters.system_prompt}\"},{\"role\":\"user\",\"content\":\"${parameters.user_prompt}\"}]}",
      "post_process_function": "def text = params.choices[0].message.content; return '{\"name\":\"response\",\"dataAsMap\":{\"response\":\"' + escape(text) + '\"}}'"
    }
  ]
}
```
{% include copy-curl.html %}

`client_config` 區塊會針對暫時性的速率限制或伺服器錯誤，啟用具有指數退避與抖動的自動重試。若文件在重試後仍然失敗，判斷執行會回報該文件，而不會將其捨棄。詳細資訊請參閱 [檢視判斷清單]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/judgments/#viewing-a-judgment-list)。

`request_body` 與 `post_process_function` 會將 `system_prompt`、`user_prompt` 與 `response` 參數對應到各提供者的請求與回應格式，因此各提供者的判斷 API 呼叫維持相同。關於這些欄位的資訊，請參閱 [actions 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-actions-object)。

接著註冊並部署模型。請將 `{connector_id}` 替換為前一個回應所傳回的 ID：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "openai_gpt-4o-mini",
  "function_name": "remote",
  "description": "External LLM model via OpenAI",
  "connector_id": "{connector_id}"
}
```
{% include copy-curl.html %}

回應包含後續步驟會用到的 `model_id`。註冊是非同步作業。若要確認工作狀態，請使用 [Get ML task]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/) API，並傳入回應中的 `task_id`。當 `state` 為 `COMPLETED` 時，模型即可使用。

## 步驟 2：建立搜尋索引

建立 `products` 索引：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "title": { "type": "text" },
      "description": { "type": "text" },
      "category": { "type": "keyword" },
      "brand": { "type": "keyword" },
      "price": { "type": "float" }
    }
  }
}
```
{% include copy-curl.html %}

將範例文件編製索引至此索引：

```json
POST /products/_bulk
{"index":{"_id":"1"}}
{"title":"Samsung 55-inch 4K Smart TV","description":"Ultra HD Smart TV with HDR and built-in streaming apps","category":"Electronics","brand":"Samsung","price":599.99}
{"index":{"_id":"2"}}
{"title":"LG 65-inch OLED TV","description":"Premium OLED display with perfect blacks and vibrant colors","category":"Electronics","brand":"LG","price":1299.99}
{"index":{"_id":"3"}}
{"title":"Sony Wireless Headphones","description":"Noise-canceling over-ear headphones with 30-hour battery","category":"Electronics","brand":"Sony","price":199.99}
{"index":{"_id":"4"}}
{"title":"Apple MacBook Pro 14-inch","description":"Professional laptop with M2 chip and Retina display","category":"Computers","brand":"Apple","price":1999.99}
{"index":{"_id":"5"}}
{"title":"Dell Gaming Monitor 27-inch","description":"High refresh rate gaming monitor with G-Sync support","category":"Computers","brand":"Dell","price":399.99}
```
{% include copy-curl.html %}

## 步驟 3：建立搜尋組態

_搜尋組態_會定義要評估的搜尋策略。評估期間，`%queryText%` 預留位置會被查詢集中的每個查詢取代：

```json
PUT /_plugins/_search_relevance/search_configurations
{
  "name": "baseline",
  "query": "{\"query\":{\"multi_match\":{\"query\":\"%queryText%\",\"fields\":[\"title\",\"description\",\"category\",\"brand\"]}}}",
  "index": "products"
}
```
{% include copy-curl.html %}

## 步驟 4：建立查詢集

建立包含評估用測試查詢的查詢集：

```json
PUT /_plugins/_search_relevance/query_sets
{
  "name": "Electronics Queries",
  "description": "Test queries for electronics products",
  "sampling": "manual",
  "querySetQueries": [
    {"queryText": "smart tv"},
    {"queryText": "laptop computer"},
    {"queryText": "wireless headphones"}
  ]
}
```
{% include copy-curl.html %}

## 步驟 5：產生 LLM 判斷

建立使用已部署模型來評估搜尋結果的 LLM 判斷。請將 `{model_id}`、`{query_set_id}` 與 `{search_configuration_id}` 替換為先前步驟傳回的 ID：

```json
PUT /_plugins/_search_relevance/judgments
{
  "name": "LLM Judgment via OpenAI",
  "description": "Uses GPT-4o mini to evaluate product search results",
  "type": "LLM_JUDGMENT",
  "modelId": "{model_id}",
  "querySetId": "{query_set_id}",
  "searchConfigurationList": ["{search_configuration_id}"],
  "size": 10,
  "tokenLimit": 4000,
  "contextFields": ["title", "description", "category"],
  "ignoreFailure": false,
  "llmJudgmentRatingType": "SCORE0_1",
  "promptTemplate": "Rate the relevance of these search results {% raw %}{{hits}}{% endraw %} for the query '{% raw %}{{queryText}}{% endraw %}' on a scale of 0-1, where 0 is completely irrelevant and 1 is perfectly relevant. Consider the product title, description, and category."
}
```
{% include copy-curl.html %}

所有請求本文參數的說明，請參閱 [判斷]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/judgments/#request-body-fields)。

判斷程序會以非同步方式執行。若要確認狀態，請以其 ID 擷取判斷：

```json
GET /search-relevance-judgment/_doc/{judgment_id}
```
{% include copy-curl.html %}

當 `status` 欄位為 `COMPLETED` 時，`judgmentRatings` 陣列會包含每個查詢與文件配對所產生的相關性分數。

## 後續步驟

您現在可以使用 LLM 產生的判斷結果[執行實驗以評估搜尋品質]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/evaluate-search-quality/#creating-a-pointwise-experiment)。您在本教學中建立的搜尋組態與查詢集，可作為第一次評估的輸入。

## 相關文件

- [Search Relevance Workbench]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/using-search-relevance-workbench/)
- [使用 LLM-as-a-Judge]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/judgments/#using-llm-as-a-judge)
- [連接到外部託管的模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/)
