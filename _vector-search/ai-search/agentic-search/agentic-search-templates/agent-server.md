---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在代理伺服器中填入範本"
parent: Filling search templates
grand_parent: Agentic search
great_grand_parent: AI search
nav_order: 20
---

<!-- vale off -->
# 在代理伺服器中填入範本
**自 3.10 起推出**
{: .label .label-purple }
<!-- vale on -->

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想留下意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

[OpenSearch Agent Server](https://github.com/opensearch-project/opensearch-agent-server) 是一項獨立服務。其 `agentic_search` 代理程式會將自然語言問題轉換為 query DSL。當對代理程式的請求指名一或多個已註冊範本時，代理程式會填入範本，而不會撰寫完整查詢。

## 先決條件

開始之前，請先完成下列步驟：

1. 啟用代理式搜尋 (agentic search) 範本，然後按照 [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/) 的說明儲存並註冊搜尋範本。
1. 執行可存取您的叢集與 LLM 的代理伺服器。設定說明請參閱 [OpenSearch Agent Server 儲存庫](https://github.com/opensearch-project/opensearch-agent-server)。

代理伺服器使用強制工具呼叫來填入範本，且僅支援 Amazon Bedrock 模型。對於所有其他模型提供者，每個請求都會改為撰寫完整查詢。
{: .note}

## 步驟 1：建立連至代理伺服器的連接器

建立會呼叫代理伺服器 `/invoke` 端點的連接器。請求本文會指名 `agentic_search` 代理程式，並在 `context` 中傳遞索引名稱與範本 ID。將 `response_format` 設為 `inference_results`、將 `post_process_function` 設為 `connector.post_process.mlcommons.passthrough`，會以流程代理程式 (flow agent) 所需的格式傳回產生的查詢：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Agentic search template fill connector",
  "description": "Calls the agent server /invoke endpoint in template mode",
  "version": "1",
  "protocol": "http",
  "parameters": {
    "endpoint": "<agent_server_host>:<port>",
    "template_id": "product_search"
  },
  "credential": {
    "token": "<token>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "http://${parameters.endpoint}/invoke",
      "headers": {
        "Content-Type": "application/json",
        "Authorization": "Bearer ${credential.token}"
      },
      "request_body": "{ \"query\": \"${parameters.question}\", \"agent\": \"agentic_search\", \"context\": { \"index_name\": \"${parameters.index_name}\", \"template_id\": \"${parameters.template_id}\" }, \"response_format\": \"inference_results\" }",
      "post_process_function": "connector.post_process.mlcommons.passthrough"
    }
  ]
}
```
{% include copy-curl.html %}

代理伺服器對叢集的所有呼叫都使用 `Authorization` 標頭中的 bearer 權杖，因此這些呼叫會以該權杖的使用者身分執行。啟用 Security 外掛程式時，該使用者需要下列權限：

- `indices:data/read/search/template/render` 權限，這是轉譯搜尋範本的必要權限。請在 `cluster_permissions` 中將其授予為叢集權限。即使是在 `*` 索引模式上，將其授予為索引權限也不允許轉譯。
- `.plugins-ml-agentic-search-templates` 系統索引上的 `read` 權限，此索引儲存參數結構描述。因為這是系統索引，角色也必須對其授予 `system:admin/system_index`，且 `plugins.security.system_indices.permission.enabled` 必須為 `true`。如需詳細資訊，請參閱 [系統索引權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/#system-index-permissions)。
- 所搜尋索引上的 `indices:admin/mappings/get` 與 `read` 權限。當代理程式改為撰寫完整查詢時，會讀取索引對應，並在索引中搜尋範例文件。若沒有 `read`，此備援會在沒有範例文件的情況下撰寫查詢。

如果代理程式無法讀取範本的參數結構描述或加以轉譯，就會在不傳回錯誤的情況下改為撰寫完整查詢，因此若代理程式從不填入範本，請檢查這些權限。

若要讓代理程式在多個範本中選擇，請將 `request_body` 的 `context` 物件中的 `template_id` 替換為 `template_ids` 陣列，例如 `\"template_ids\": [\"product_search\", \"similar_search\"]`。當請求指名兩個或更多不同的範本 ID（橫跨 `template_id` 與 `template_ids`）時，代理程式會略過並非正好為 `index_name` 索引註冊的範本（別名與索引模式不相符），且最多使用八個候選範本。當請求只指名單一範本時，代理程式不會驗證為該範本指定的索引。

如果代理伺服器或叢集位於私人 IP 位址，請將 `plugins.ml_commons.connector.private_ip_enabled` 設為 `true`。如果端點不符合 `plugins.ml_commons.trusted_connector_endpoints_regex`，請將其加入該設定。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。
{: .note}

## 步驟 2：使用 ConnectorTool 註冊流程代理程式

使用連接器，註冊含有 [`ConnectorTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/connector-tool/) 的流程代理程式：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "agent-server-template-fill-agent",
  "type": "flow",
  "tools": [
    {
      "type": "ConnectorTool",
      "name": "remote_dsl_generator",
      "description": "Generates OpenSearch DSL from a natural language question.",
      "parameters": {
        "connector_id": "<connector_id>",
        "connector_action": "predict"
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 3：建立搜尋管線並執行代理式搜尋

按照 [在 OpenSearch 中填入範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/opensearch/) 的 [步驟 3 與 4]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/opensearch/#step-3-create-a-search-pipeline) 所述，建立使用該代理程式的搜尋管線並執行代理式搜尋。

## 改為使用 LLM 撰寫的查詢

只要填入範本因任何原因失敗，代理程式就會使用自己的 LLM 撰寫完整查詢，原因包括範本未註冊或無法讀取、LLM 呼叫失敗、LLM 拒絕填入範本、填入的值未通過驗證，或範本未轉譯出有效查詢。不同於 `SearchTemplateFillTool` 會在讀取範本或呼叫 LLM 失敗時傳回錯誤，代理伺服器不會傳回這些錯誤，也沒有等同於 `fallback_enabled` 的設定。如果查詢產生完全失敗，代理程式會傳回 `{"size":10,"query":{"match_all":{}}}`。

代理伺服器可能會拒絕 `SearchTemplateFillTool` 會填入的某些問題，並改為撰寫完整查詢。LLM 輸出在各次執行之間會有差異，因此同一個問題可能在某次請求中被填入，在另一次請求中被拒絕。

代理伺服器會將每個範本的參數結構描述快取 60 秒，因此結構描述更新最多可能需要 60 秒才會生效。

## 相關文件

- [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)
- [Search Template Fill 工具]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/)
- [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)
