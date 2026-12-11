---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "代理式搜尋"
parent: AI search
nav_order: 75
has_children: true
has_toc: false
redirect_from:
  - /vector-search/ai-search/agentic-search/
---

# 代理式搜尋
**3.2 版引入**
{: .label .label-purple }

代理式搜尋（agentic search）可讓您以自然語言提出問題，並由 OpenSearch 自動規劃與執行檢索。預先設定的代理程式會讀取問題、規劃搜尋，並傳回相關結果。

您可以使用 API 或 OpenSearch Dashboards 設定代理式搜尋。本指南說明如何使用 API 設定代理式搜尋。若要了解如何在 OpenSearch Dashboards 中設定，請參閱[設定代理式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/building-agentic-search-flows/)。

## 代理程式類型

代理式搜尋支援下列代理程式類型。

代理程式類型 | 工具 | 對話記憶 | 適用情況
:--- | :--- | :--- | :---
`conversational` | `QueryPlanningTool` 及其他工具，例如用於探索索引、擷取索引對應及存取外部資料的工具 | 支援。若要延續對話，請在下一個查詢中提供記憶 ID。 | 您需要多步驟推理、自動選取索引、對話脈絡，或需要針對複雜或語意模糊的問題提供詳細的推理追蹤。
`flow` | 僅 `QueryPlanningTool` | 不支援 | 您需要較低的延遲與成本、問題較為直接，且您會在請求中指定目標索引。

流程代理程式（flow agent）呼叫大型語言模型（LLM）的次數較少，因此回應速度較快且執行成本較低。下列教學使用對話式代理程式。若要了解流程代理程式，請參閱[將流程代理程式用於代理式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/flow-agent/)。

## 先決條件

代理式搜尋需要一個已設定 [`QueryPlanningTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/) 的代理程式。下列步驟會建立此代理程式。

## 步驟 1：建立索引

為您要搜尋的文件建立索引：

```json
PUT /iris-index
{
  "mappings": {
    "properties": {
      "petal_length_in_cm": {
        "type": "float"
      },
      "petal_width_in_cm": {
        "type": "float"
      },
      "sepal_length_in_cm": {
        "type": "float"
      },
      "sepal_width_in_cm": {
        "type": "float"
      },
      "species": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 2：將文件匯入索引

若要將文件匯入上一個步驟建立的索引，請傳送下列請求：

```json
POST _bulk
{ "index": { "_index": "iris-index", "_id": "1" } }
{ "petal_length_in_cm": 1.4, "petal_width_in_cm": 0.2, "sepal_length_in_cm": 5.1, "sepal_width_in_cm": 3.5, "species": "setosa" }
{ "index": { "_index": "iris-index", "_id": "2" } }
{ "petal_length_in_cm": 4.5, "petal_width_in_cm": 1.5, "sepal_length_in_cm": 6.4, "sepal_width_in_cm": 2.9, "species": "versicolor" }
```
{% include copy-curl.html %}

## 步驟 3：為代理程式與 QueryPlanningTool 建立模型

為對話式代理程式與 `QueryPlanningTool` 註冊一個模型。此模型會分析自然語言問題、協調工具的使用，並產生 OpenSearch Query DSL（查詢領域特定語言）。如需其他模型組態，請參閱[模型組態]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agent-customization/#model-configuration)。

下列請求會註冊 OpenAI GPT-5 模型：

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
            "openAI_key": "<OPENAI_API_KEY>"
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

回應包含模型 ID：

```json
{
  "task_id": "2g_FPKIB_goH4sf39bgS",
  "status": "CREATED",
  "model_id": "2w_FPKIB_goH4sf39rg5"
}
```

## 步驟 4：建立代理程式

建立一個包含 `QueryPlanningTool` 的 `conversational` 代理程式，此工具為必要項目。您可以視需要新增其他工具。代理程式可以使用對話索引記憶或代理記憶。

### 建立使用對話索引記憶的代理程式

下列請求會建立使用 `conversation_index` 記憶的 `conversational` 代理程式：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "GPT 5 Agent for Agentic Search",
  "type": "conversational",
  "description": "Use this for Agentic Search",
  "llm": {
    "model_id": "<model ID from step 3>",
    "parameters": {
      "max_iteration": 15
    }
  },
  "memory": {
    "type": "conversation_index"
  },
  "parameters": {
    "_llm_interface": "openai/v1/chat/completions"
  },
  "tools": [
    {
      "type": "QueryPlanningTool"
    }
  ],
  "app_type": "os_chat"
}
```
{% include copy-curl.html %}

### 建立使用代理記憶的代理程式

若要將記憶與互動儲存在記憶容器中，請將代理程式設定為使用[代理記憶（agentic memory）]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/)。下列請求會建立使用 `agentic_memory` 記憶的 `conversational` 代理程式。請提供現有記憶容器的 ID：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "GPT 5 Agent for Agentic Search",
  "type": "conversational",
  "description": "Use this for Agentic Search",
  "llm": {
    "model_id": "<model ID from step 3>",
    "parameters": {
      "max_iteration": 15
    }
  },
  "memory": {
    "type": "agentic_memory",
    "memory_container_id": "<memory container ID>"
  },
  "parameters": {
    "_llm_interface": "openai/v1/chat/completions"
  },
  "tools": [
    {
      "type": "QueryPlanningTool"
    }
  ],
  "app_type": "os_chat"
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱[使用代理記憶]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-memory/)。

兩個請求都會傳回代理程式 ID：

```json
{
  "agent_id": "4w_GPKIB_goH4sf3LLiV"
}
```

## 步驟 5：建立搜尋管線

建立包含 [`agentic_query_translator`]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/agentic-query-translator-processor/) 搜尋請求處理器的搜尋管線，並提供上一個步驟取得的代理程式 ID。`embedding_model_id` 參數為選用。若您希望代理程式產生語意（`neural`）查詢，請提供此參數：

```json
PUT _search/pipeline/agentic-pipeline
{
  "request_processors": [
    {
      "agentic_query_translator": {
        "agent_id": "<Agent ID from Step 4>",
        "embedding_model_id": "<embedding model ID for semantic search>"
      }
    }
  ]
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱[設定代理程式以進行語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/neural-search/)。

## 步驟 6：搜尋索引

若要執行代理式搜尋，請使用 [`agentic` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/agentic/)。`query_text` 參數包含自然語言問題（最多 1,000 個字元）。選用的 `query_fields` 參數會列出代理程式在產生搜尋查詢時應考量的欄位，最多 25 個：

```json
GET iris-index/_search?search_pipeline=agentic-pipeline
{
  "query": {
    "agentic": {
      "query_text": "List all the flowers present",
      "query_fields": ["species", "petal_length_in_cm"]
    }
  }
}
```
{% include copy-curl.html %}

搜尋管線會執行代理程式，該代理程式會使用 `QueryPlanningTool` 將自然語言問題、索引對應及預設提示傳送至 LLM。LLM 會產生以 Query DSL 撰寫的查詢，接著 OpenSearch 會在索引上執行此查詢。`agentic` 查詢必須是最上層查詢，且您無法在同一個請求中將其與彙總、排序、醒目提示、後置篩選器（post filter）、建議器（suggester）、重新評分（rescoring）或欄位摺疊（field collapsing）結合使用。

回應包含相符的文件：

```json
"hits": {
  "total": {
    "value": 2,
    "relation": "eq"
  },
  "max_score": 1.0,
  "hits": [
    {
      "_index": "iris-index",
      "_id": "1",
      "_score": 1.0,
      "_source": {
        "petal_length_in_cm": 1.4,
        "petal_width_in_cm": 0.2,
        "sepal_length_in_cm": 5.1,
        "sepal_width_in_cm": 3.5,
        "species": "setosa"
      }
    },
    {
      "_index": "iris-index",
      "_id": "2",
      "_score": 1.0,
      "_source": {
        "petal_length_in_cm": 4.5,
        "petal_width_in_cm": 1.5,
        "sepal_length_in_cm": 6.4,
        "sepal_width_in_cm": 2.9,
        "species": "versicolor"
      }
    }
  ]
}
```

## 進階組態

設定基本的代理式搜尋後，您可以新增下列功能：

- [設定代理式搜尋代理程式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agent-customization/)：使用不同的模型、工具與提示設定您的代理程式。

- [使用流程代理程式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/flow-agent/)：當您不需要對話記憶或多個工具時，可使用流程代理程式進行更快速、成本更低的查詢規劃。

- [設定語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/neural-search/)：設定代理程式，使其根據問題在關鍵字搜尋與語意搜尋之間做選擇。

- [將搜尋範本作為範例]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/search-templates/)：提供搜尋範本，讓 LLM 將其作為難以穩定產生之查詢模式的範例。

- [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)：讓 LLM 填入 OpenSearch 或 OpenSearch Agent Server 中已註冊搜尋範本的參數。

- [連接外部 MCP 伺服器]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/mcp-server/)：透過 Model Context Protocol（MCP）伺服器，讓代理程式存取外部工具與資料來源。

- [建置代理式搜尋流程]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/building-agentic-search-flows/)：在 OpenSearch Dashboards 中使用 AI 搜尋流程設定代理程式並執行代理式搜尋。

- [重新排名代理式搜尋結果]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/rerank-agentic-search-results/)：在您的代理式搜尋管線中新增重新排名搜尋回應處理器。

- [使用代理記憶]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-memory/)：將記憶與互動儲存在記憶容器中，以便跨對話保留脈絡。

## 後續步驟

- [檢查代理式搜尋並延續對話]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agent-converse/)：檢視代理程式的推理步驟與產生的 Query DSL，並使用記憶 ID 延續對話。