---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立規劃-執行-反思代理程式"
parent: Agentic AI
grand_parent: Generative AI
nav_order: 20
---

# 建立規劃-執行-反思代理程式

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想留下意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/ml-commons/issues/3745)。    
{: .warning}

本教學說明如何建立並使用 _規劃-執行-反思_ 代理程式（plan-execute-reflect agent）。此代理程式可用來解決適合多步驟執行與推理的複雜問題。在此範例中，您會要求代理程式分析 OpenSearch 索引中的航班資料。如需此代理程式的詳細資訊，請參閱[規劃-執行-反思代理程式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/plan-execute-reflect/)。

請將開頭為前綴 `your_` 的預留位置替換為您自己的值。
{: .note}

## 先決條件

登入 OpenSearch Dashboards 首頁，選取 **Add sample data**，然後新增 **Sample Flight data**。 

## 步驟 1：準備 LLM

規劃-執行-反思代理程式需要大型語言模型 (LLM) 才能運作。本教學使用[託管於 Amazon Bedrock 的 Anthropic Claude Sonnet 4.6 模型](https://aws.amazon.com/bedrock/claude/)。您也可以[使用其他支援的 LLM]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/plan-execute-reflect/#supported-llms)。

### 步驟 1(a)：建立連接器

為模型建立連接器：

```json
POST /_plugins/_ml/connectors/_create
{
    "name": "Amazon Bedrock Claude Sonnet 4.6 connector",
    "description": "Connector to Amazon Bedrock service for the Claude model",
    "version": 1,
    "protocol": "aws_sigv4",
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "us.anthropic.claude-sonnet-4-6"
    },
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "actions": [
      {
        "action_type": "predict",
        "method": "POST",
        "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/converse",
        "headers": {
          "content-type": "application/json"
        },
        "request_body": "{ \"system\": [{\"text\": \"${parameters.system_prompt}\"}], \"messages\": [${parameters._chat_history:-}{\"role\":\"user\",\"content\":[{\"text\":\"${parameters.prompt}\"}]}${parameters._interactions:-}]${parameters.tool_configs:-} }"
      }
    ]
}
```
{% include copy-curl.html %}

請記下連接器 ID；您會用它來註冊模型。

### 步驟 1(b)：註冊模型

註冊模型：

```json
POST /_plugins/_ml/models/_register
{
    "name": "Bedrock Claude Sonnet model",
    "function_name": "remote",
    "description": "Bedrock Claude Sonnet 4.6 model for Plan, Execute and Reflect Agent",
    "connector_id": "your_connector_id"
}
```
{% include copy-curl.html %}

請記下模型 ID；後續步驟會用到它。

### 步驟 1(c)：設定重試原則

因為此代理程式是會執行多個步驟的長時間執行代理程式，我們強烈建議為連接器設定重試原則。如需詳細資訊，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields) 中的 `client_config` 欄位。例如，若要設定無限制重試，請將 `max_retry_times` 設為 `-1`：

```json
PUT /_plugins/_ml/connectors/{connector_id}
{
  "client_config": {
    "max_retry_times": -1,
    "retry_backoff_millis": 300,
    "retry_backoff_policy": "exponential_full_jitter"
  }
}
```
{% include copy-curl.html %}

如果您已部署模型，或已發出 predict 呼叫，則必須先解除部署模型，才能更新 `client_config`。如需詳細資訊，請參閱 [Undeploy Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/undeploy-model/)。

如需部署模型的詳細資訊，請參閱 [Deploy Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/deploy-model/)。


## 步驟 2：建立代理程式

建立已設定下列資訊的 `plan_execute_and_reflect` 代理程式：

- 中繼資訊：`name`、`type`、`description`。
- LLM 資訊：代理程式使用 LLM 進行推理、擬定完成任務的計畫、使用適當的工具執行計畫中的步驟，並反思中間結果，以最佳化計畫。
- 工具：工具是代理程式可以執行的函式。每個工具都可以定義自己的 `name`、`description`、`parameters` 與 `attributes`。
- 記憶：儲存聊天訊息。OpenSearch 支援一種記憶類型：`conversation_index`。

如需所有請求欄位的詳細資訊，請參閱 [Register Agent API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agent-apis/register-agent/#request-body-fields)。

若要註冊代理程式，請傳送下列請求。在此範例中，您會建立具備 `ListIndexTool`、`SearchIndexTool` 與 `IndexMappingTool` 的代理程式：

```json
POST _plugins/_ml/agents/_register
{
  "name": "My Plan Execute and Reflect agent with Claude Sonnet 4.6",
  "type": "plan_execute_and_reflect",
  "description": "this is a test agent",
  "llm": {
    "model_id": "your_llm_model_id_from_step1",
    "parameters": {
      "prompt": "${parameters.question}"
  }},
  "memory": {
    "type": "conversation_index"
  },
  "parameters": {
    "_llm_interface": "bedrock/converse/claude"
  },
  "tools": [
    {
      "type": "ListIndexTool"
    },
    {
      "type": "SearchIndexTool"
    },
    {
      "type": "IndexMappingTool"
    }
  ]
}
```
{% include copy-curl.html %}

請記下代理程式 ID；下一步會用到它。

您可以視需要設定與使用案例相關的其他工具。若要設定其他工具，請務必提供該工具的 `attributes` 欄位。這非常重要，因為 `attributes` 會用來告知 LLM 執行工具時預期的輸入結構描述。

`ListIndexTool`、`SearchIndexTool`、`IndexMappingTool` 與 `WebSearchTool` 包含預先定義的屬性。例如，`ListIndexTool` 提供下列屬性：

```json
tools: [{
    "type": "ListIndexTool",
    "attributes": {
        "input_schema": {
            "type": "object",
            "properties": {
                "indices": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "OpenSearch index name list, separated by comma. for example: [\"index1\", \"index2\"], use empty array [] to list all indices in the cluster"
                }
            },
        },
        "strict": false
    }
}]
```

### 測試代理程式

請使用下列提示，有效測試您的 `plan_execute_and_reflect` 代理程式：

- **追蹤代理程式執行**：使用 Get Message Traces API 檢視詳細的執行步驟：
  ```http
  GET _plugins/_ml/memory/message/your_message_id/traces
  ```

- **減輕幻覺**：LLM 可能會產生「幻覺」，也就是選錯工具或誤解任務，尤其是代理程式設定了太多工具時。若要避免幻覺，請嘗試下列做法：
  - 限制代理程式中設定的工具數量。
  - 為每個工具提供清楚且具體的說明。
  - 確保代理程式能使用任務所需的全部工具。
  - 在提示中納入與叢集相關的脈絡；例如，`Can you identify the error in my cluster by analyzing the "spans" and "logs" indexes?`

- **設定重試**：LLM 呼叫有時會失敗。請設定重試以提高可靠性。如需詳細資訊，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields) 中的 `client_config` 欄位。

若要測試代理程式，請使用 [Execute Agent API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agent-apis/execute-agent/) 執行。因為此代理程式會執行長時間執行的任務，我們建議以非同步方式執行，以避免逾時。請使用 `async=true` 查詢參數，將代理程式作為獨立任務執行：

```json
POST _plugins/_ml/agents/your_agent_id/_execute?async=true
{
  "parameters": {
    "question": "How many flights from Beijing to Seattle?"
  }
}
```
{% include copy-curl.html %}

請記下回應中的 `task_id` 與 `memory_id`。您會用它們來追蹤進度並檢視結果。

使用下列請求檢查任務是否仍在執行，或已經完成：

```json
GET _plugins/_ml/tasks/your_task_id
```
{% include copy-curl.html %}

任務完成後，會傳回代理程式的回應：

```json
{
  "task_type": "AGENT_EXECUTION",
  "function_name": "AGENT",
  "state": "COMPLETED",
  "worker_node": [
    "q5yAqa75RM-rv0I67V1VVQ"
  ],
  "create_time": 1746148548710,
  "last_update_time": 1746148706345,
  "is_async": false,
  "response": {
    "memory_id": "bzWQjpYBKhItn1nNYHtu",
    "inference_results": [
      {
        "output": [
          {
            "result": "bzWQjpYBKhItn1nNYHtu",
            "name": "memory_id"
          },
          {
            "result": "cDWQjpYBKhItn1nNYHuS",
            "name": "parent_interaction_id"
          },
          {
            "result": "dTWQjpYBKhItn1nNbHsw",
            "name": "executor_agent_memory_id"
          },
          {
            "result": "YjWQjpYBKhItn1nN6oYk",
            "name": "executor_agent_parent_interaction_id"
          },
          {
            "name": "response",
            "dataAsMap": {
              "response": """# Comprehensive Analysis Report: Flights from Beijing to Seattle

## Executive Summary
After analyzing the OpenSearch sample flight dataset, I found that there are 0 direct flights from Beijing to Seattle in the dataset.

## Analysis Process

### Step 1: Identify Available Data Sources
I began by examining the indices available in the OpenSearch cluster to locate flight-related data. This search revealed one relevant index: `opensearch_dashboards_sample_data_flights`, which contains 13,059 flight records with comprehensive information including origin and destination cities, flight numbers, carriers, and other flight details.

### Step 2: Data Schema Analysis
I analyzed the index structure and confirmed it contains the necessary fields for this investigation, including:
- Origin/destination city names (`OriginCityName`, `DestCityName`) 
- Airport codes (`Origin`, `Dest`)
- Airport IDs (`OriginAirportID`, `DestAirportID`)
- Geographic information for origins and destinations

### Step 3: Query Construction and Execution
I created and executed a search query to find flights where:
- Origin city is Beijing (also checked for "Beijing Capital International Airport" and airport code "PEK")
- Destination city is Seattle (also checked for "Seattle Tacoma International Airport" and airport code "SEA")

### Step 4: Result Verification
To ensure the search was properly constructed, I verified that:
1. Flights from Beijing to other destinations exist in the dataset
2. Flights to Seattle from other origins exist in the dataset

This confirmed that both cities are represented in the data, but no flights connect them directly.

## Key Findings
- Beijing appears as an origin city in the dataset, with flights to destinations including Warsaw, Pittsburgh, Xi'an, Vienna, and Chicago/Rockford
- Seattle appears as both origin and destination in the dataset, with connections to cities like Vienna, Istanbul, New Orleans, St Louis, and Treviso
- The dataset contains 0 flights from Beijing to Seattle

## Conclusion
Based on a comprehensive search of the OpenSearch flight sample dataset, there are 0 flights from Beijing to Seattle in this dataset. While both cities appear in the dataset with connections to other locations, this specific route is not represented in the sample data."""
            }
          }
        ]
      }
    ]
  }
}
```

代理程式執行回應包含數個重要欄位：

- `memory_id`：儲存 `plan_execute_and_reflect` 代理程式與 LLM 之間所有往來訊息的記憶 ID。
- `parent_interaction_id`：在規劃代理程式中啟動對話的父訊息的 `message_id`。
- `executor_agent_memory_id`：儲存內部執行器代理程式與 LLM 之間往來訊息的記憶 ID。
- `executor_agent_parent_interaction_id`：執行器代理程式對話中父訊息的 `message_id`。
- `response`：代理程式執行完所有步驟後產生的最終結果。

當您以非同步方式執行規劃-執行-反思代理程式（plan-execute-reflect agent）時，API 會在代理程式啟動後傳回規劃代理程式的 `memory_id` 與 `parent_interaction_id`。

在最終回應中，API 也會傳回 `executor_agent_memory_id` 與 `executor_agent_parent_interaction_id`，這兩者對應負責執行計畫中每個步驟的內部執行器代理程式。`executor_agent_memory_id` 與 `executor_agent_parent_interaction_id` 會在可用時立即更新到任務中，即使代理程式尚未完成執行。這可讓您即時追蹤執行過程。

若要檢查代理程式的訊息歷程，請使用 Get Memory API：

```json
GET _plugins/_ml/memory/your_memory_id/messages
```
{% include copy-curl.html %}

如需詳細資訊，請參閱 [記憶 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/memory-apis/)。

請記下相關訊息的 `message_id`，並用它來取得逐步執行追蹤：

```json
GET _plugins/_ml/memory/message/your_message_id/traces
```
{% include copy-curl.html %}

如需詳細資訊，請參閱 [Get Message Traces API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/memory-apis/get-message-traces/)。

### 測試對話記憶

若要延續同一段對話，請在執行代理程式時指定該對話的 `memory_id`。先前的訊息會被擷取，並作為脈絡提供給模型。請使用規劃代理程式的 `memory_id` 來延續對話：

```json
POST _plugins/_ml/agents/your_agent_id/_execute?async=true
{
  "parameters": {
    "question": "your_question",
    "memory_id": "your_memory_id"
  }
}
```
{% include copy-curl.html %}

## 後續步驟

- 如需使用其他模型的資訊，請參閱 [支援的 LLM]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/plan-execute-reflect/#supported-llms)。
- 如需使用自訂提示建立代理程式的資訊，請參閱 [修改預設提示]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/plan-execute-reflect/#modifying-default-prompts)。

## 相關文件

- [規劃-執行-反思代理程式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/plan-execute-reflect/)
- [Register Agent API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agent-apis/register-agent/)
- [Execute Agent API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agent-apis/execute-agent/)
- [搜尋索引工具]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-index-tool/)
