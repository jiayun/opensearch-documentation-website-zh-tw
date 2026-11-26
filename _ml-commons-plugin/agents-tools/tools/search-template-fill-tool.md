---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋範本填入工具"
has_children: false
has_toc: false
nav_order: 105
parent: Tools
grand_parent: Agents and tools
---

<!-- vale off -->
# 搜尋範本填入工具（Search Template Fill tool）
**於 3.10 版引入**
{: .label .label-purple }
<!-- vale on -->

這是一項實驗性功能，不建議在正式環境中使用。如需此功能的進度更新，或想提供意見回饋，請參閱相關的 [GitHub 議題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

`SearchTemplateFillTool` 會透過填入已註冊代理式搜尋範本（agentic search template）的參數，從自然語言問題產生 OpenSearch 查詢領域特定語言（Query DSL）查詢。大型語言模型（LLM）僅會傳回參數值，並由 OpenSearch 將這些值轉譯至已儲存的 Mustache 範本中。在下列情況下，此工具會退回使用負責撰寫完整查詢的 [`QueryPlanningTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/)：

- `template_ids` 中沒有可供該索引使用的範本，例如沒有為該索引註冊任何範本，或是每個範本的參數結構描述（schema）皆為空。
- LLM 設定了 `cannot_express` 以表示沒有任何範本能表達該問題，或是未選擇任何範本。
- LLM 回應未包含工具呼叫、包含不符合參數結構描述的值，或選擇了非候選的範本。
- 轉譯後的範本不是單一 JSON 物件。

如果讀取已註冊範本或呼叫 LLM 失敗，此工具會直接傳回錯誤，而不會退回使用備援工具。

如需包含如何儲存及註冊範本的完整範例，請參閱[填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)。

## 先決條件

在使用此工具之前，請完成下列步驟：

1. 將 `plugins.ml_commons.agentic_search_template_enabled` 設定為 `true`。啟用多租用戶（multi-tenancy）時無法使用此工具。
1. 儲存一或多個搜尋範本，並使用 Register Agentic Search Template API 逐一註冊。如需詳細資訊，請參閱 [Register Agentic Search Template API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/)。
1. 註冊外部託管的模型，且其連接器 `request_body` 須包含 `${parameters.tool_configs:-}`、`${parameters.system_prompt}`，以及 `${parameters.user_prompt}` 或 `${parameters.prompt}` 其中之一。

## 步驟 1：註冊流程代理程式（flow agent）

下列範例會註冊一個執行 `SearchTemplateFillTool` 的 `flow` 代理程式：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "template-fill-agent",
  "type": "flow",
  "tools": [
    {
      "type": "SearchTemplateFillTool",
      "parameters": {
        "model_id": "<model_id>",
        "_llm_interface": "bedrock/converse/claude",
        "response_filter": "$.output.message.content[0].text"
      },
      "config": {
        "template_ids": "[\"product_search\",\"similar_search\"]"
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 2：執行代理程式

傳送下列請求以執行代理程式：

```json
POST /_plugins/_ml/agents/<agent_id>/_execute
{
  "parameters": {
    "question": "the 2 most expensive footwear shoes",
    "index_name": "products"
  }
}
```
{% include copy-curl.html %}

OpenSearch 會傳回轉譯後的查詢：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "result": "{\"query\":{\"bool\":{\"must\":[{\"match\":{\"title\":\"shoes\"}}],\"filter\":[{\"term\":{\"category\":\"footwear\"}}]}},\"sort\":[{\"price\":\"desc\"}],\"size\":2}"
        }
      ]
    }
  ]
}
```

## 註冊參數

下表列出註冊代理程式時，可在工具的 `parameters` 中設定的參數。

參數 | 類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`model_id` | 字串 | 必要 | 用於填入範本的 LLM 模型 ID。備援的 `QueryPlanningTool` 會使用相同的模型。
`_llm_interface` | 字串 | 必要 | 模型的函式呼叫（function calling）介面。有效值為 `bedrock/converse/claude`、`openai/v1/chat/completions` 和 `gemini/v1beta/generatecontent`。
`response_filter` | 字串 | 選用 | 用於從 LLM 回應中擷取所產生查詢的 JSONPath 運算式。僅供備援的 `QueryPlanningTool` 使用。請參閱[回應篩選器組態]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/#response-filter-configuration)。

所有其他參數都會傳遞給備援的 `QueryPlanningTool`。例如，`fallback_query` 和 `query_planner_system_prompt` 可自訂備援行為。如需詳細資訊，請參閱[查詢規劃工具（Query Planning tool）註冊參數]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/#register-parameters)。

下表列出可在工具的 `config` 中設定的欄位。執行請求無法覆寫這些欄位，因此在 `parameters` 中包含任一欄位來註冊代理程式時會傳回錯誤。

欄位 | 類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`template_ids` | 字串 | 必要 | 代理程式可填入的代理式搜尋範本，可為範本 ID 的 JSON 陣列（例如 `"[\"product_search\"]"`）或單一範本 ID。系統會依列出的順序提供範本。系統僅會使用已為所搜尋索引註冊、具有非空參數結構描述，且包含使用者可讀取之已儲存指令碼的範本，最多提供八個範本。
`fallback_enabled` | 字串 | 選用 | 當工具無法填入範本時，是否退回使用 `QueryPlanningTool`。有效值為 `true` 和 `false`。若設為 `false`，工具會改為傳回錯誤。預設為 `true`。

## 執行參數

下表列出執行代理程式時可提供的參數。

參數 | 類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`question` | 字串 | 必要 | 自然語言問題。
`index_name` | 字串 | 必要 | 要搜尋的索引名稱。為其他索引註冊的範本會被略過。

## 權限

啟用 Security 外掛程式時，此工具會以執行搜尋的使用者身分讀取並轉譯每個已儲存的指令碼，因此該使用者需要具備 `cluster:admin/script/get` 權限。如果使用者無法讀取範本的已儲存指令碼，此工具就不會將該範本提供給 LLM。

## 相關文件

- [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)
- [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)
- [查詢規劃工具]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/)
- [代理式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/index/)
