---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "連線至外部託管的模型"
parent: Integrating ML models
has_children: true
has_toc: false
nav_order: 60
redirect_from: 
  - /ml-commons-plugin/extensibility/index/
  - /ml-commons-plugin/remote-models/
---

# 連線至外部託管的模型
**自 2.9 版導入**
{: .label .label-purple }

OpenSearch 可以使用託管在叢集外部的機器學習 (ML) 模型，例如 Amazon Bedrock、Amazon SageMaker、OpenAI 或 Cohere 上的嵌入模型與大型語言模型 (LLM)。每當 OpenSearch 需要結果時，就會呼叫模型 API，例如在匯入期間為文件產生嵌入、為語意搜尋查詢產生嵌入、重新排名搜尋結果，或在對話式搜尋與代理程式中產生回答。

若要呼叫模型，OpenSearch 會使用 _連接器_，其中儲存模型端點 URL、認證資訊，以及請求本文的範本。建立連接器之後，您可以註冊模型，並在搜尋請求、資料匯入管線與代理程式中使用它。如需詳細資訊，請參閱 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。 

## 先決條件

建立連接器之前，請確認模型已部署在其平台上，且您擁有可呼叫模型 API 的認證資訊。

如果模型平台需要驗證，請在連接器 `credential` 物件中提供認證資訊。視平台而定，OpenSearch 會使用這些認證資訊簽署請求，或將它們放在參照它們的請求標頭中傳送，例如 `"Authorization": "Bearer ${credential.openAI_key}"`。如需詳細資訊，請參閱 [連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)。

### 新增受信任端點

若要在 OpenSearch 中設定連接器，請使用 `plugins.ml_commons.trusted_connector_endpoints_regex` 設定，將受信任端點新增至叢集設定。此設定支援 Java 規則運算式。下列請求會設定預設的受信任端點清單。若要信任另一個端點，請將其模式新增至此清單：

```json
PUT /_cluster/settings
{
    "persistent": {
        "plugins.ml_commons.trusted_connector_endpoints_regex": [
          "^https://runtime\\.sagemaker\\..*[a-z0-9-]\\.amazonaws\\.com/.*$",
          "^https://api\\.sagemaker\\..*[a-z0-9-]\\.amazonaws\\.com/.*$",
          "^https://api\\.openai\\.com/.*$",
          "^https://api\\.cohere\\.ai/.*$",
          "^https://api\\.deepseek\\.com/.*$",
          "^https://generativelanguage\\.googleapis\\.com/.*$",
          "^https://([a-z0-9][a-z0-9-]*-)?aiplatform\\.googleapis\\.com/.*$",
          "^https://bedrock-runtime\\..*[a-z0-9-]\\.amazonaws\\.com/.*$",
          "^https://bedrock-agent-runtime\\..*[a-z0-9-]\\.amazonaws\\.com/.*$",
          "^https://bedrock\\..*[a-z0-9-]\\.amazonaws\\.com/.*$",
          "^https://textract\\..*[a-z0-9-]\\.amazonaws\\.com$",
          "^https://comprehend\\..*[a-z0-9-]\\.amazonaws\\.com$",
          "^https://rekognition(-fips)?\\..*[a-z0-9-]\\.amazonaws\\.com$"
        ]
    }
}
```
{% include copy-curl.html %}

此設定會取代整份受信任端點清單，因此請納入叢集需要的每個模式。
{: .note}

如果模型在私人網路上執行，例如由同一主機或內部伺服器上的 Ollama 提供服務的模型，也請將 `plugins.ml_commons.connector.private_ip_enabled` 設為 `true`。如果在部署模型之後變更此設定，請重新部署模型以套用變更。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。

從 OpenSearch 3.10 開始，無論設定為何，某些位址一律會被拒絕。如需所有端點位址限制，請參閱 [重大變更]({{site.url}}{{site.baseurl}}/breaking-changes/#ml-commons-plugin-1)。
{: .important}

### 設定連接器存取控制

若要控制哪些使用者可以存取連接器，請啟用 Security 外掛程式與連接器存取控制。若沒有 Security 外掛程式，OpenSearch 不會限制連接器存取：任何可以向叢集傳送請求的用戶端都能使用所有連接器。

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

如果成功，OpenSearch 會傳回下列回應：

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

同時啟用 [Security 外掛程式]({{site.url}}{{site.baseurl}}/security/index/) 與連接器存取控制時，您可以在建立連接器時提供 `backend_roles`、`add_all_backend_roles` 或 `access_mode` 選項，以控制對連接器的存取。如果您未提供任何這些選項，連接器即為私人。如果 Security 外掛程式或連接器存取控制任一項已停用，Create Connector API 會拒絕包含這些選項的請求。

## 步驟 1：建立連接器

OpenSearch 提供連接器藍圖，您可以用來連線至不同的模型與平台。若要尋找適用於您模型的連接器，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。 

若要建立連接器，請傳送包含模型藍圖中連接器定義的 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/) 請求。下列請求會建立連至 OpenAI `gpt-4o-mini` 聊天模型的連接器。連接器 `parameters` 物件中的 `endpoint` 與 `model` 值會填入 `url` 與 `request_body` 範本中的預留位置：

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

回應包含新建連接器的連接器 ID：

```json
{
  "connector_id": "a1eMb4kBJ1eYAeTMAljY"
}
```

上述請求會建立獨立連接器，可供多個模型使用。若要建立僅供一個模型使用的連接器，請在註冊模型時提供連接器定義。如需詳細資訊，請參閱 [建立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#creating-a-connector)。

## 步驟 2：註冊外部託管的模型

若要註冊外部託管的模型，請在下列請求中提供步驟 1 的連接器 ID。您必須將 `function_name` 指定為 `remote`：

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

OpenSearch 會傳回註冊作業的任務 ID，以及已註冊模型的模型 ID：

```json
{
  "task_id": "cVeMb4kBJ1eYAeTMFFgj",
  "status": "CREATED",
  "model_id": "cleMb4kBJ1eYAeTMFFg4"
}
```

OpenSearch 會為模型建立模型群組。模型群組控制哪些使用者可以存取模型。啟用 Security 外掛程式與模型存取控制時，新的模型群組預設為私人。如需詳細資訊，請參閱 [模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control/)。

若要檢查作業狀態，請將任務 ID 提供給 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/cVeMb4kBJ1eYAeTMFFgj
```
{% include copy-curl.html %}

作業完成時，狀態會變更為 `COMPLETED`：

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

請記下傳回的 `model_id`；使用模型時會需要它。

當您第一次對模型傳送 Predict API 請求時，OpenSearch 會自動部署模型。如果使用 `plugins.ml_commons.model_auto_deploy.enable` 設定關閉自動部署，請先使用 [Deploy API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/deploy-model/) 部署模型，再向它傳送請求。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。

## 步驟 3（選用）：測試模型

若要測試模型，請傳送 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 請求。在 `parameters` 物件中，為連接器請求本文範本裡的預留位置提供值。對於此連接器，只需提供 `messages`，因為連接器 `parameters` 物件已為 `model` 提供預設值。如需詳細資訊，請參閱 [以參數提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-parameters)：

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

若要進一步了解 OpenAI 中的聊天功能，請參閱 [OpenAI Chat API](https://platform.openai.com/docs/api-reference/chat)。

回應中的 `dataAsMap` 物件包含 OpenAI 回應：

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

在此範例中，您已連接到 OpenAI 聊天模型，可用來從搜尋結果產生答案。如需使用聊天模型的資訊，請參閱 [使用 RAG 的對話式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/conversational-search/)。

若要了解如何使用其他類型的模型（例如嵌入模型與重新排名模型），請參閱 [AI 搜尋方法]({{site.url}}{{site.baseurl}}/vector-search/ai-search/#ai-search-methods)。 

若要使用嵌入模型為大量文件產生嵌入，請參閱 [使用外部託管的 ML 模型進行批次匯入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/batch-ingestion/)。

## 步驟 5（選用）：解除部署模型 

您可以在模型設定中定義存留時間 (TTL)，以自動解除部署模型，也可以使用 Undeploy API 手動解除部署模型。如需詳細資訊，請參閱 [Undeploy API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/undeploy-model/)。

## 後續步驟

- 如需連接器的詳細資訊（包括範例連接器），請參閱 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。
- 若要了解連接器如何建立傳送至模型的請求，以及如何處理模型回應，請參閱 [連接器輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。
- 如需連接器欄位的詳細資訊，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。
- 若要在單一請求中建立連接器，並註冊及部署模型，請使用工作流程範本。如需詳細資訊，請參閱 [模型部署範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#model-deployment-templates)。
- 如需在 OpenSearch 中管理 ML 模型的詳細資訊，請參閱 [在 OpenSearch 中使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-serving-framework/)。
- 如需在 OpenSearch 中與 ML 模型互動的詳細資訊，請參閱 [在 OpenSearch Dashboards 中管理 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/ml-dashboard/)。
- 若要設定模型護欄，請參閱 [護欄]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/guardrails/)。
