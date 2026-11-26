---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用流程代理程式"
parent: Agentic search
grand_parent: AI search
nav_order: 20
has_children: false
---

# 使用流程代理程式進行代理式搜尋

流程代理程式（flow agent）提供比對話式代理程式更精簡的替代方案。對話式代理程式使用多種工具進行彈性且具備脈絡感知的搜尋，而流程代理程式僅專注於查詢規劃。這可減少大型語言模型 (LLM) 呼叫次數、縮短回應時間並降低成本。

流程代理程式足以應付大多數使用情境。當低延遲與成本效益為優先考量、查詢較簡單，且不需要對話記憶時，請使用流程代理程式。若需複雜搜尋、多工具工作流程、持續的脈絡，或最高的查詢品質，請使用對話式代理程式。

流程代理程式與對話式代理程式的差異如下：

- 流程代理程式只使用一種工具——`QueryPlanningTool`。
- 您必須在搜尋請求中明確指定目標索引名稱。
- 流程代理程式不提供代理程式步驟摘要或推理追蹤（只有在使用 `agentic_context` 回應處理器時，才能取得產生的查詢領域特定語言 [DSL] 查詢）。
- 流程代理程式沒有對話記憶，無法在多次互動之間維持脈絡。

若要使用流程代理程式設定代理式搜尋，請依照下列步驟進行。

## 步驟 1：建立產品索引

建立包含產品資料的範例索引，其中包含名稱、價格、顏色與類別等各種屬性：

```json
PUT /products-index
{
  "settings": {
    "number_of_shards": "4",
    "number_of_replicas": "2"
  },
  "mappings": {
    "properties": {
      "product_name": { "type": "text" },
      "description": { "type": "text" },
      "price": { "type": "float" },
      "currency": { "type": "keyword" },
      "rating": { "type": "float" },
      "review_count": { "type": "integer" },
      "in_stock": { "type": "boolean" },
      "color": { "type": "keyword" },
      "size": { "type": "keyword" },
      "category": { "type": "keyword" },
      "brand": { "type": "keyword" },
      "tags": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 2：匯入範例資料

將範例產品文件新增至索引：

```json
POST _bulk
{ "index": { "_index": "products-index", "_id": "1" } }
{ "product_name": "Nike Air Max 270", "description": "Comfortable running shoes with Air Max technology", "price": 150.0, "currency": "USD", "rating": 4.5, "review_count": 1200, "in_stock": true, "color": "white", "size": "10", "category": "shoes", "brand": "Nike", "tags": ["running", "athletic", "comfortable"] }
{ "index": { "_index": "products-index", "_id": "2" } }
{ "product_name": "Adidas Ultraboost 22", "description": "Premium running shoes with Boost midsole", "price": 180.0, "currency": "USD", "rating": 4.7, "review_count": 850, "in_stock": true, "color": "black", "size": "9", "category": "shoes", "brand": "Adidas", "tags": ["running", "premium", "boost"] }
{ "index": { "_index": "products-index", "_id": "3" } }
{ "product_name": "Converse Chuck Taylor", "description": "Classic canvas sneakers", "price": 65.0, "currency": "USD", "rating": 4.2, "review_count": 2100, "in_stock": true, "color": "white", "size": "8", "category": "shoes", "brand": "Converse", "tags": ["casual", "classic", "canvas"] }
{ "index": { "_index": "products-index", "_id": "4" } }
{ "product_name": "Puma RS-X", "description": "Retro-inspired running shoes with modern comfort", "price": 120.0, "currency": "USD", "rating": 4.3, "review_count": 750, "in_stock": true, "color": "black", "size": "9", "category": "shoes", "brand": "Puma", "tags": ["retro", "running", "comfortable"] }
```
{% include copy-curl.html %}

## 步驟 3：為代理程式與 QueryPlanningTool 建立模型

註冊單一模型，供對話式代理程式與 `QueryPlanningTool` 共用。此模型會分析自然語言問題、協調工具使用，並產生 OpenSearch DSL。可用的模型選項請參閱[模型組態]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agent-customization/#model-configuration)：

```json
POST /_plugins/_ml/models/_register
{
  "name": "My OpenAI model: gpt-5",
  "function_name": "remote",
  "description": "test model",
  "connector": {
    "name": "My openai connector: gpt-5",
    "description": "The connector to openai chat model",
    "version": 1,
    "protocol": "http",
    "parameters": {
      "model": "gpt-5"
    },
    "credential": {
      "openAI_key": "<OPEN AI KEY>"
    },
    "actions": [
      {
        "action_type": "predict",
        "method": "POST",
        "url": "https://api.openai.com/v1/chat/completions",
        "headers": {
          "Authorization": "Bearer ${credential.openAI_key}"
        },
        "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": [{\"role\":\"developer\",\"content\":\"${parameters.system_prompt}\"},${parameters._chat_history:-}{\"role\":\"user\",\"content\":\"${parameters.user_prompt}\"}${parameters._interactions:-}], \"reasoning_effort\":\"low\"${parameters.tool_configs:-}}"
      }
    ]
  }
}
```
{% include copy-curl.html %}

## 步驟 4：註冊流程代理程式

接著，註冊流程代理程式。您必須在 `QueryPlanningTool` 參數中加入 `response_filter`，讓代理程式能從模型提供者的回應中正確擷取產生的 DSL：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "Flow Agent for Agentic Search",
  "type": "flow",
  "description": "Flow agent for agentic search",
  "tools": [
    {
      "type": "QueryPlanningTool",
      "parameters": {
        "model_id": "your_model_id_from_step_3",
        "response_filter": "<response-filter-based-on-model-type>"
      }
    }
  ]
}
```
{% include copy-curl.html %}

請依模型提供者使用下列回應篩選器：

- **OpenAI**：`"response_filter": "$.choices[0].message.content"`
- **Anthropic Claude (Amazon Bedrock Converse API)**：`"response_filter": "$.output.message.content[0].text"`

## 步驟 5：使用流程代理程式建立代理式管線

建立搜尋管線，使用流程代理程式將自然語言查詢轉譯為 DSL。您可以選擇加入回應處理器，以檢視產生的 DSL 查詢：

```json
PUT _search/pipeline/agentic-pipeline
{
  "request_processors": [
    {
      "agentic_query_translator": {
        "agent_id": "your_flow_agentId_from_step_4"
      }
    }
  ],
  "response_processors": [
    {
      "agentic_context": {
        "dsl_query": true
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 6：執行代理式搜尋

若要執行代理式搜尋，請使用 `agentic` 查詢子句。流程代理程式*需要索引名稱*，因此您必須在搜尋請求中加入索引名稱。流程代理程式不支援對話記憶，因此無法加入 `memory_id` 參數：

```json
GET products-index/_search?search_pipeline=agentic-pipeline
{
  "query": {
    "agentic": {
      "query_text": "Find me white shoes under 150 dollars"
    }
  }
}
```
{% include copy-curl.html %}

流程代理程式會處理自然語言查詢，並在回應中傳回相符的產品以及產生的 DSL 查詢：

```json
{
  "took": 3965,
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
    "max_score": null,
    "hits": [
      {
        "_index": "products-index",
        "_id": "3",
        "_score": null,
        "_source": {
          "product_name": "Converse Chuck Taylor",
          "description": "Classic canvas sneakers",
          "price": 65.0,
          "currency": "USD",
          "rating": 4.2,
          "review_count": 2100,
          "in_stock": true,
          "color": "white",
          "size": "8",
          "category": "shoes",
          "brand": "Converse",
          "tags": [
            "casual",
            "classic",
            "canvas"
          ]
        },
        "sort": [
          4.2,
          2100
        ]
      }
    ]
  },
  "ext": {
    "dsl_query": "{\"size\":10.0,\"query\":{\"bool\":{\"filter\":[{\"term\":{\"category\":\"shoes\"}},{\"term\":{\"color\":\"white\"}},{\"range\":{\"price\":{\"lt\":150.0}}}]}},\"sort\":[{\"rating\":{\"order\":\"desc\"}},{\"review_count\":{\"order\":\"desc\"}}]}"
  }
}
```

若要一次建立連接器、模型、工具、代理程式與搜尋管線，可以使用[流程代理程式工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#agentic-search-with-a-flow-agent)。
{: .tip}
