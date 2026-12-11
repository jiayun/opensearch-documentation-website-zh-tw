---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "連接外部託管的模型"
parent: Integrating ML models
has_children: true
has_toc: false
nav_order: 60
redirect_from: 
  - /ml-commons-plugin/extensibility/index/
  - /ml-commons-plugin/remote-models/
---

# 連接外部託管的模型
**於 2.9 版推出**
{: .label .label-purple }

OpenSearch 可以使用託管於您叢集外部的機器學習（ML）模型，例如 Amazon Bedrock、Amazon SageMaker、OpenAI 或 Cohere 上的嵌入模型與大型語言模型（LLM）。每當 OpenSearch 需要結果時，就會呼叫模型 API，例如在匯入期間為文件產生嵌入、為語意搜尋查詢產生嵌入、對搜尋結果重新排名，或在對話式搜尋與代理程式中產生答案。

為了呼叫模型，OpenSearch 會使用 _連接器_，其中儲存了模型端點 URL、認證資訊及請求本文的範本。建立連接器後，您可以註冊模型，並在搜尋請求、資料匯入管線及代理程式中使用該模型。如需詳細資訊，請參閱[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。

## 先決條件

建立連接器之前，請確認模型已部署在其平台上，且您擁有可呼叫模型 API 的認證資訊。

如果您的模型平台需要驗證，請在連接器的 `credential` 物件中提供認證資訊。視平台而定，OpenSearch 會使用這些認證資訊簽署請求，或在參照這些認證資訊的請求標頭中傳送它們，例如 `"Authorization": "Bearer ${credential.openAI_key}"`。如需詳細資訊，請參閱[連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)。

### 新增受信任的端點

只有當連接器的端點 URL 符合 `plugins.ml_commons.trusted_connector_endpoints_regex` 設定中的模式時，OpenSearch 才會建立該連接器。此設定值是 Java 規則運算式的清單。預設情況下，清單包含 Amazon SageMaker、OpenAI、Cohere、DeepSeek、Google Gemini、Google Cloud Vertex AI、Amazon Bedrock、Amazon Textract、Amazon Comprehend 及 Amazon Rekognition 端點的模式。

您設定的值會取代預設清單。若要信任其他端點，請包含預設模式，並為新端點新增模式。下列請求會設定預設的受信任端點清單：

```json
PUT /_cluster/settings
{
    "persistent": {
        "plugins.ml_commons.trusted_connector_endpoints_regex": [
          "^https://runtime\\.sagemaker\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com/.*$",
          "^https://api\\.sagemaker\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com/.*$",
          "^https://api\\.openai\\.com/.*$",
          "^https://api\\.cohere\\.ai/.*$",
          "^https://api\\.deepseek\\.com/.*$",
          "^https://generativelanguage\\.googleapis\\.com/.*$",
          "^https://([a-z0-9][a-z0-9-]*-)?aiplatform\\.googleapis\\.com/.*$",
          "^https://bedrock-runtime\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com/.*$",
          "^https://bedrock-agent-runtime\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com/.*$",
          "^https://bedrock\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com/.*$",
          "^https://textract\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com$",
          "^https://comprehend\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com$",
          "^https://rekognition(-fips)?\\.[a-z]{2,4}-[a-z]+(-[a-z]+)?-[0-9]+\\.amazonaws\\.com$"
        ]
    }
}
```
{% include copy-curl.html %}

在模式中，請使用 `[a-z0-9-]+` 等字元類別比對主機名稱。如果模式在主機名稱中使用 `.*` 等萬用字元，OpenSearch 會記錄一則警告，因為萬用字元也可能比對到路徑和查詢字元。
{: .note}

如果您的模型在私人網路上執行，例如由 Ollama 在同一部主機或內部伺服器上提供服務的模型，也請將 `plugins.ml_commons.connector.private_ip_enabled` 設為 `true`。如果您在部署模型後變更此設定，請重新部署模型以套用變更。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。

從 OpenSearch 3.10 開始，無論設定為何，某些位址一律會遭到拒絕。如需所有端點位址限制，請參閱[重大變更]({{site.url}}{{site.baseurl}}/breaking-changes/#ml-commons-plugin-1)。
{: .important}

### 設定連接器存取控制

若要控制哪些使用者可以存取連接器，請啟用 Security 外掛程式及連接器存取控制。若未啟用 Security 外掛程式，OpenSearch 不會限制連接器存取，因此任何能向叢集傳送請求的用戶端都可以使用所有連接器。

若要啟用連接器存取控制，請更新下列叢集設定：

```json
PUT /_cluster/settings
{
    "persistent": {
        "plugins.ml_commons.connector_access_control_enabled": true
    }
}
```
{% include copy-curl.html %}

若成功，OpenSearch 會傳回下列回應：

```json
{
  "acknowledged": true,
  "persistent": {
    "plugins": {
      "ml_commons": {
        "connector_access_control_enabled": "true"
      }
    }
  },
  "transient": {}
}
```

當 [Security 外掛程式]({{site.url}}{{site.baseurl}}/security/index/)與連接器存取控制都已啟用時，您可以在建立連接器時提供 `backend_roles`、`add_all_backend_roles` 或 `access_mode` 選項，以控制對該連接器的存取。如果您未提供上述任何選項，連接器即為私人連接器。如果 Security 外掛程式或連接器存取控制其中之一已停用，Create Connector API 會拒絕包含這些選項的請求。

## 步驟 1：建立連接器

OpenSearch 提供連接器藍圖，您可以使用這些藍圖連接不同的模型與平台。若要找到適用於您模型的連接器，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。

若要建立連接器，請傳送包含您模型藍圖中連接器定義的 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/) 請求。下列請求會建立連接 OpenAI `gpt-4o-mini` 聊天模型的連接器。連接器 `parameters` 物件中的 `endpoint` 和 `model` 值會填入 `url` 和 `request_body` 範本中的預留位置：

```json
POST /_plugins/_ml/connectors/_create
{
    "name": "OpenAI Chat Connector",
    "description": "The connector to public OpenAI model service for gpt-4o-mini",
    "version": 1,
    "protocol": "http",
    "parameters": {
        "endpoint": "api.openai.com",
        "model": "gpt-4o-mini"
    },
    "credential": {
        "openAI_key": "<openai_api_key>"
    },
    "actions": [
        {
            "action_type": "predict",
            "method": "POST",
            "url": "https://${parameters.endpoint}/v1/chat/completions",
            "headers": {
                "Authorization": "Bearer ${credential.openAI_key}"
            },
            "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": ${parameters.messages} }"
        }
    ]
}
```
{% include copy-curl.html %}

回應包含新建立連接器的連接器 ID：

```json
{
  "connector_id": "a1eMb4kBJ1eYAeTMAljY"
}
```

上述請求會建立一個獨立連接器，可供多個模型使用。若要建立只能由一個模型使用的連接器，請在註冊模型時提供連接器定義。如需詳細資訊，請參閱[建立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#creating-a-connector)。

## 步驟 2：註冊外部託管的模型

若要註冊外部託管的模型，請在下列請求中提供步驟 1 取得的連接器 ID。您必須將 `function_name` 指定為 `remote`：

```json
POST /_plugins/_ml/models/_register
{
    "name": "openAI-gpt-4o-mini",
    "function_name": "remote",
    "description": "test model",
    "connector_id": "a1eMb4kBJ1eYAeTMAljY"
}
```
{% include copy-curl.html %}

OpenSearch 會傳回註冊作業的任務 ID 及已註冊模型的模型 ID：

```json
{
  "task_id": "cVeMb4kBJ1eYAeTMFFgj",
  "status": "CREATED",
  "model_id": "cleMb4kBJ1eYAeTMFFg4"
}
```

OpenSearch 會為該模型建立模型群組。模型群組控制哪些使用者可以存取模型。啟用 Security 外掛程式與模型存取控制時，新的模型群組預設為私人。如需詳細資訊，請參閱[模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control/)。

若要檢查作業狀態，請將任務 ID 提供給 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/cVeMb4kBJ1eYAeTMFFgj
```
{% include copy-curl.html %}

作業完成後，狀態會變更為 `COMPLETED`：

```json
{
  "model_id": "cleMb4kBJ1eYAeTMFFg4",
  "task_type": "REGISTER_MODEL",
  "function_name": "REMOTE",
  "state": "COMPLETED",
  "worker_node": [
    "XPcXLV7RQoi5m8NI_jEOVQ"
  ],
  "create_time": 1689793598499,
  "last_update_time": 1689793598530,
  "is_async": false
}
```

請記下傳回的 `model_id`，您需要它才能使用模型。

當您第一次針對模型傳送 Predict API 請求時，OpenSearch 會自動部署該模型。如果已使用 `plugins.ml_commons.model_auto_deploy.enable` 設定關閉自動部署，請先使用 [Deploy API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/deploy-model/) 部署模型，再向其傳送請求。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。

## 步驟 3（選用）：測試模型

若要測試模型，請傳送 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 請求。在 `parameters` 物件中，為連接器請求本文範本中的預留位置提供值。對於此連接器，只需提供 `messages`，因為連接器的 `parameters` 物件已為 `model` 提供預設值。如需詳細資訊，請參閱[以參數提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-parameters)：

```json
POST /_plugins/_ml/models/cleMb4kBJ1eYAeTMFFg4/_predict
{
  "parameters": {
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Hello!"
      }
    ]
  }
}
```
{% include copy-curl.html %}

若要深入了解 OpenAI 中的聊天功能，請參閱 [OpenAI Chat API](https://platform.openai.com/docs/api-reference/chat)。

回應中的 `dataAsMap` 物件包含 OpenAI 的回應：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "dataAsMap": {
            "id": "chatcmpl-7e6s5DYEutmM677UZokF9eH40dIY7",
            "object": "chat.completion",
            "created": 1689793889,
            "model": "gpt-4o-mini",
            "choices": [
              {
                "index": 0,
                "message": {
                  "role": "assistant",
                  "content": "Hello! How can I assist you today?"
                },
                "finish_reason": "stop"
              }
            ],
            "usage": {
              "prompt_tokens": 19,
              "completion_tokens": 9,
              "total_tokens": 28
            }
          }
        }
      ],
      "status_code": 200
    }
  ]
}
```

## 步驟 4：使用模型

在此範例中，您已連線至 OpenAI 聊天模型，可用來根據搜尋結果產生答案。如需使用聊天模型的相關資訊，請參閱[使用 RAG 進行對話式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/conversational-search/)。

若要了解如何使用其他類型的模型（例如嵌入模型與重新排名模型），請參閱 [AI 搜尋方法]({{site.url}}{{site.baseurl}}/vector-search/ai-search/#ai-search-methods)。

若要使用嵌入模型為大量文件產生嵌入，請參閱[使用外部託管的 ML 模型進行批次匯入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/batch-ingestion/)。

## 步驟 5（選用）：取消部署模型

您可以在模型設定中定義存留時間 (TTL) 以自動取消部署模型，或使用 Undeploy API 手動取消部署模型。如需詳細資訊，請參閱 [Undeploy API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/undeploy-model/)。

## 後續步驟

- 如需連接器的詳細資訊（包括連接器範例），請參閱[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。
- 若要了解連接器如何建置傳送給模型的請求並處理模型回應，請參閱[連接器的輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。
- 如需連接器欄位的詳細資訊，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。
- 若要在單一請求中建立連接器並註冊及部署模型，請使用工作流程範本。如需詳細資訊，請參閱[模型部署範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#model-deployment-templates)。
- 如需在 OpenSearch 中管理 ML 模型的詳細資訊，請參閱[在 OpenSearch 中使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)。
- 如需在 OpenSearch 中與 ML 模型互動的詳細資訊，請參閱[在 OpenSearch Dashboards 中管理 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/ml-dashboard/)。
- 若要設定模型防護機制，請參閱[防護機制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/guardrails/)。
