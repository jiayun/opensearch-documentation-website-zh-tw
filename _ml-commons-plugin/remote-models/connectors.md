---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "連接器"
has_children: true
has_toc: false
nav_order: 61
parent: Connecting to externally hosted models 
grand_parent: Integrating ML models
redirect_from: 
  - /ml-commons-plugin/extensibility/connectors/
---

# 第三方機器學習平台的連接器
**於 2.9 版推出**
{: .label .label-purple }

連接器定義 OpenSearch 如何呼叫託管於外部平台的模型，例如 Amazon Bedrock、Amazon SageMaker、OpenAI、Cohere 或 Google Cloud Vertex AI。連接器包含模型端點 URL、認證資訊，以及 OpenSearch 傳送給模型之請求本文的範本。

## 連接器藍圖

若要建立連接器，請從 _連接器藍圖_ (connector blueprint) 著手。連接器藍圖是針對特定模型的連接器定義，您可以複製該定義並填入您自己的值。您可以使用下列其中一種藍圖：

- OpenSearch 提供的藍圖。若要尋找適用於您模型的藍圖，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
- 如果 OpenSearch 未提供適用於您模型的藍圖，可使用您自己的藍圖。如需詳細資訊，請參閱[建立自訂藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/blueprints/)。

連接器的 `protocol` 欄位決定 OpenSearch 向模型平台進行驗證的方式。如需詳細資訊，請參閱[連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)。

## 建立連接器

您可以透過下列其中一種方式建立連接器。

| 連接器類型 | 建立方式 | 可使用的模型 | 使用所需的存取權 |
| :--- | :--- | :--- | :--- |
| [獨立連接器](#creating-a-standalone-connector) | 傳送 Create Connector API 請求。 | 以相同組態呼叫相同模型端點的任意數量模型。 | 連接器及模型的存取權。 |
| [特定模型專用的連接器](#creating-a-connector-for-a-specific-model) | 在 Register Model API 請求的 `connector` 物件中提供連接器定義。 | 僅限於同一請求中註冊的模型。 | 模型的存取權。 |

上述存取權要求適用於已啟用連接器存取控制及模型存取控制的情況。如需詳細資訊，請參閱[設定連接器存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#configuring-connector-access-control)。

如果您需要連線至不同的外部模型（例如從 `gpt-4o-mini` 切換至 `gpt-4o`），建議您另外建立一個獨立連接器。或者，如果連接器的請求本文範本對模型名稱使用預留位置，您可以在每個 Predict 請求中覆寫模型名稱。如需詳細資訊，請參閱[以參數形式提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-parameters)。
{: .note}

如果您使用 Python，可以使用 [`opensearch-py-ml`](https://github.com/opensearch-project/opensearch-py-ml) 用戶端 CLI 建立連接器。此 CLI 可自動完成許多組態步驟，讓設定更快速並降低發生錯誤的機會。如需使用此 CLI 的詳細資訊，請參閱 [CLI 文件](https://opensearch-project.github.io/opensearch-py-ml/cli/index.html#)。
{: .tip}

### 建立獨立連接器

若要建立獨立連接器，請傳送請求至 `connectors/_create` 端點，並提供 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields) 中所述的所有參數：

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
        "openAI_key": "<openai_key>"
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

### 建立特定模型專用的連接器

若要建立特定模型專用的連接器，請在傳送至 `models/_register` 端點之請求的 `connector` 物件中，提供 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields) 中所述的所有參數：

```json
POST /_plugins/_ml/models/_register
{
    "name": "openAI-gpt-4o-mini",
    "function_name": "remote",
    "description": "OpenAI gpt-4o-mini model with a connector",
    "connector": {
        "name": "OpenAI Chat Connector",
        "description": "The connector to public OpenAI model service for gpt-4o-mini",
        "version": 1,
        "protocol": "http",
        "parameters": {
            "endpoint": "api.openai.com",
            "model": "gpt-4o-mini"
        },
        "credential": {
            "openAI_key": "<openai_key>"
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
}
```
{% include copy-curl.html %}

## 更新連接器認證資訊

您可能需要更新 OpenSearch 用來連線至外部託管模型的認證資訊，例如在 API 金鑰到期時。更新請求取決於[連接器類型](#creating-a-connector)。

### 特定模型專用的連接器

若要更新為特定模型建立之連接器的認證資訊，請在 [Update Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/update-model/) 請求中提供新的認證資訊。您不需要先解除部署模型：

```json
PUT /_plugins/_ml/models/{model_id}
{
  "connector": {
    "credential": {
      "openAI_key": "<new_openai_key>"
    }
  }
}
```
{% include copy-curl.html %}

### 獨立連接器

只有在沒有任何已部署的模型使用獨立連接器時，您才能更新該連接器。請先解除部署使用該連接器的模型，傳送下列 [Update Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/update-connector/) 請求，然後再重新部署這些模型：

```json
PUT /_plugins/_ml/connectors/{connector_id}
{
  "credential": {
    "openAI_key": "<new_openai_key>"
  }
}
```
{% include copy-curl.html %}

## 後續步驟

- 若要了解連接器如何建構傳送給模型的請求以及如何處理模型回應，請參閱[連接器輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。
- 若要尋找適用於您平台及模型的藍圖與通訊協定，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
- 若要在連接器標頭中傳遞各請求專屬的值，請參閱[動態標頭替換]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/dynamic-header-substitution/)。
- 若要進一步了解如何連線至外部模型，請參閱[連線至外部託管的模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/)。
- 若要進一步了解模型存取控制及模型群組，請參閱[模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control/)。
