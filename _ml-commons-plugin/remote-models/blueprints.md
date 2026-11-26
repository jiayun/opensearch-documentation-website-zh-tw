---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立自訂藍圖"
has_children: false
nav_order: 20
parent: Connectors
grand_parent: Connecting to externally hosted models
great_grand_parent: Integrating ML models
redirect_from:
  - /ml-commons-plugin/extensibility/blueprints/
---

# 建立自訂藍圖
**2.9 版導入**
{: .label .label-purple }

如果 OpenSearch 未針對您的模型提供[連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)，請自行建立。藍圖是特定模型的連接器定義，其中包含模型端點、認證資訊，以及 OpenSearch 傳送至模型的請求本文範本。

若要建立自訂藍圖，請依照下列步驟操作：

1. [確認模型 API 格式](#step-1-identify-the-model-api-format)。
1. [定義連接器動作](#step-2-define-the-connector-action)。
1. [選擇前置與後置處理函式](#step-3-choose-pre--and-post-processing-functions)。
1. [建立並測試連接器](#step-4-create-and-test-the-connector)。

本頁的範例會連線至位於 `https://embeddings.example.com` 的假設嵌入服務，OpenSearch 並未針對該服務提供藍圖。

## 步驟 1：確認模型 API 格式

請從模型提供者的說明文件中確認下列資訊：

- 端點 URL 與 HTTP 方法
- API 驗證請求的方式，例如在標頭中使用 API 金鑰
- 請求本文格式
- 回應本文格式

例如，該嵌入服務接受 `POST` 請求（位於 `https://embeddings.example.com/v1/embed`），使用 `Authorization: Bearer <api_key>` 標頭進行驗證，並接受下列請求本文：

```json
{
  "texts": ["red shoes", "blue hat"],
  "model": "my-embedding-model"
}
```

該服務會在下列回應本文中，針對每個字串傳回一個嵌入：

```json
{
  "vectors": [[0.1, 0.2, 0.3], [0.2, 0.2, 0.3]],
  "model": "my-embedding-model"
}
```

OpenSearch 僅會將連接器請求傳送至受信任的端點。請將端點的模式（例如 `^https://embeddings\.example\.com/.*$`）新增至 `plugins.ml_commons.trusted_connector_endpoints_regex` 設定中。如需詳細資訊，請參閱[新增受信任的端點]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#adding-trusted-endpoints)。

## 步驟 2：定義連接器動作

在連接器的 `actions` 陣列中，定義描述對模型 API 發出請求的 `predict` 動作：

- 在 `url` 與 `method` 中，指定端點與 HTTP 方法。
- 在 `headers` 中，指定驗證標頭。使用 `${credential.<credential_name>}` 預留位置參照認證資訊，並在連接器的 `credential` 物件中提供認證資訊的值。
- 在 `request_body` 中，指定請求本文的範本。針對隨每次請求變動的值使用 `${parameters.<parameter_name>}` 預留位置，並在連接器的 `parameters` 物件中提供預設值。

針對該嵌入服務，其動作與相關連接器欄位如下：

```json
{
  "parameters": {
    "model": "my-embedding-model"
  },
  "credential": {
    "api_key": "<api_key>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://embeddings.example.com/v1/embed",
      "headers": {
        "Authorization": "Bearer ${credential.api_key}"
      },
      "request_body": "{ \"texts\": ${parameters.texts}, \"model\": \"${parameters.model}\" }"
    }
  ]
}
```

`texts` 預留位置未加上引號，因為其值為陣列。如需預留位置的詳細資訊，請參閱[請求本文範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#request-body-templates)。如需所有連接器欄位的說明，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。

## 步驟 3：選擇前置與後置處理函式

嵌入與重新排名功能（例如 `text_embedding` 資料匯入處理器、`neural` 查詢，以及 `rerank` 搜尋處理器）會以固定格式傳送輸入，並要求特定的輸出格式。若要搭配這些功能使用模型，連接器必須定義一個將輸入轉換為參數的前置處理函式，以及一個將模型回應轉換為 OpenSearch 所需格式的後置處理函式。如果您僅使用以參數提供輸入的 Predict API 請求或 `ml_inference` 處理器來呼叫模型，請略過此步驟。

首先，檢查內建函式是否支援該模型格式。如需詳細資訊，請參閱[內建前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#built-in-pre--and-post-processing-functions)。該嵌入服務的請求本文包含 `texts` 陣列，而內建的 `connector.pre_process.cohere.embedding` 函式可產生此陣列。由於沒有內建的後置處理函式可讀取 `vectors` 欄位，因此連接器使用下列自訂後置處理函式：

```js
def sb = new StringBuilder("[");
for (int i = 0; i < params.vectors.size(); i++) {
  if (i > 0) { sb.append(","); }
  def v = params.vectors[i];
  sb.append("{\"name\":\"sentence_embedding\",\"data_type\":\"FLOAT32\",\"shape\":[" + v.size() + "],\"data\":" + v + "}");
}
sb.append("]");
return sb.toString();
```

此函式會讀取模型回應的 `vectors` 欄位（來自 `params`），並針對每個嵌入傳回一個輸出物件。如需詳細資訊，請參閱[自訂前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#custom-pre--and-post-processing-functions)。

## 步驟 4：建立並測試連接器

下列請求會使用完整藍圖建立連接器。自訂後置處理函式是以字串形式提供：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Embedding service connector",
  "description": "The connector to a custom embedding service",
  "version": 1,
  "protocol": "http",
  "parameters": {
    "model": "my-embedding-model"
  },
  "credential": {
    "api_key": "<api_key>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://embeddings.example.com/v1/embed",
      "headers": {
        "Authorization": "Bearer ${credential.api_key}"
      },
      "request_body": "{ \"texts\": ${parameters.texts}, \"model\": \"${parameters.model}\" }",
      "pre_process_function": "connector.pre_process.cohere.embedding",
      "post_process_function": "def sb = new StringBuilder(\"[\");\nfor (int i = 0; i < params.vectors.size(); i++) {\n  if (i > 0) { sb.append(\",\"); }\n  def v = params.vectors[i];\n  sb.append(\"{\\\"name\\\":\\\"sentence_embedding\\\",\\\"data_type\\\":\\\"FLOAT32\\\",\\\"shape\\\":[\" + v.size() + \"],\\\"data\\\":\" + v + \"}\");\n}\nsb.append(\"]\");\nreturn sb.toString();"
    }
  ]
}
```
{% include copy-curl.html %}

如果您使用 Python，也可以使用 [`opensearch-py-ml`](https://github.com/opensearch-project/opensearch-py-ml) CLI 的自訂連接器選項，從您的藍圖建立連接器。如需詳細資訊，請參閱 [CLI 說明文件](https://opensearch-project.github.io/opensearch-py-ml/cli/index.html#)。
{: .tip}

使用該連接器註冊模型。如需詳細資訊，請參閱[步驟 2：註冊外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#step-2-register-an-externally-hosted-model)。接著，使用嵌入功能傳送的輸入格式來測試模型：

```json
POST /_plugins/_ml/models/{model_id}/_predict?algorithm=text_embedding
{
  "text_docs": ["red shoes", "blue hat"]
}
```
{% include copy-curl.html %}

前置處理函式會將字串轉換為 `texts` 參數，而 OpenSearch 會將下列請求本文傳送至模型：

```json
{ "texts": ["red shoes","blue hat"], "model": "my-embedding-model" }
```

後置處理函式會轉換模型回應。Predict API 回應會針對每個字串包含一個嵌入：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "sentence_embedding",
          "data_type": "FLOAT32",
          "shape": [3],
          "data": [0.1, 0.2, 0.3]
        },
        {
          "name": "sentence_embedding",
          "data_type": "FLOAT32",
          "shape": [3],
          "data": [0.2, 0.2, 0.3]
        }
      ],
      "status_code": 200
    }
  ]
}
```

如果回應包含 `sentence_embedding` 輸出物件，您就可以搭配 `text_embedding` 資料匯入處理器與 `neural` 查詢使用該模型。

## 後續步驟

- 如需所有連接器欄位的說明，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。
- 若要瞭解連接器如何建構傳送至模型的請求並處理模型回應，請參閱[連接器輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。
- 若要尋找 OpenSearch 提供的藍圖，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
