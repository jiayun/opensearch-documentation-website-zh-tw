---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立連接器"
parent: Connector APIs
grand_parent: ML APIs
nav_order: 10
---

# 建立連接器 API

建立獨立的連接器。如需詳細資訊，請參閱 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。如需了解 `request_body` 範本以及前置與後置處理函式如何建立請求並處理回應，請參閱 [連接器輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。若要為沒有 OpenSearch 提供藍圖的模型撰寫連接器定義，請參閱 [建立自訂藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/blueprints/)。

## 端點

```json
POST /_plugins/_ml/connectors/_create
```

## 請求本文欄位

下表列出建立連接器 API 請求中的欄位。

| 欄位                                            | 資料類型 | 是否必要 | 說明                                                                                                                                                                                                                                                                                                                                                                          |
|:-------------------------------------------------|:---|:------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `name`                                           | 字串 | 是         | 連接器的名稱。                                                                                                                                                                                                                                                                                                                                                           |
| `connector_id`                                   | 字串 | 否          | 連接器的唯一識別碼。若省略，OpenSearch 會自動產生一個。 |
| `description`                                    | 字串 | 否          | 連接器的說明。                                                                                                                                                                                                                                                                                                                                                      |
| `version`                                        | 字串 | 是         | 連接器版本。                                                                                                                                                                                                                                                                                                                                                        |
| `protocol`                                       | 字串 | 是         | 連線所用的通訊協定，決定 OpenSearch 如何向平台進行驗證。對於 AWS 服務（例如 Amazon SageMaker 與 Amazon Bedrock），請使用 `aws_sigv4`。對於 Google Cloud Vertex AI，請使用 `google_cloud`。對於所有其他平台，請使用 `http`。如需詳細資訊，請參閱 [連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)。                                                                                                                                                                                                                                  |
| `parameters` | JSON 物件 | 否 | 連接器動作的 `url` 與 `request_body` 範本中，預留位置的預設值。在 Predict API 請求中提供的值會覆寫預設值。OpenSearch 插入預設值時不會逸出特殊字元，因此這些值必須以所寫形式在範本中有效。如需詳細資訊，請參閱 [連接器輸入與輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/)。 |
| `parameters.skip_validating_missing_parameters` | 布林值 | 否 | 若為 `true`，即使請求本文包含沒有值的預留位置，OpenSearch 仍會將請求傳送給模型。若為 `false`，OpenSearch 會拒絕該請求。預設為 `false`。 |
| `credential`                                     | JSON 物件 | 視 `protocol` 而定 | 定義 OpenSearch 用來向您的端點進行驗證的認證資訊變數。除了處於 Application Default Credentials 模式（`auth_mode` 設為 `adc`）的 `google_cloud`，以及在連接器外部解析認證資訊的 `mcp_sse` 與 `mcp_streamable_http` 通訊協定之外，所有通訊協定都必須提供此物件。對於包括 `http` 在內的所有其他通訊協定，省略此物件或將其留空會傳回 `400` 錯誤。此物件接受的欄位取決於 `protocol`。如需詳細資訊，請參閱 [連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)。 |
| `actions` | JSON 陣列 | 是 | 連接器支援的作業。每個物件定義 OpenSearch 為一項作業（例如 `predict`）傳送的 HTTP 請求。關於每個物件的欄位，請參閱 [`actions` 物件](#the-actions-object)。 |
| `backend_roles`                                  | JSON 陣列  | 否          | OpenSearch 後端角色的清單。如需設定後端角色的詳細資訊，請參閱 [將後端角色指派給使用者]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control#assigning-backend-roles-to-users)。                                                                                                                                               |
| `access_mode`                                    | 字串 | 否          | 設定連接器的存取模式，可為 `public`、`restricted` 或 `private`。預設為 `private`。如需 `access_mode` 的詳細資訊，請參閱 [模型群組]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control#model-groups)。                                                                                                                               |
| `add_all_backend_roles`                          | 布林值  | 否          | 若為 `true`，建立連接器的使用者之所有後端角色都會加入連接器。若您將此參數設為 `true` 而未指定 `access_mode`，存取模式會設為 `restricted`。只能與 `restricted` 存取模式搭配使用，且使用者必須至少有一個後端角色。不能與 `backend_roles` 同時指定。管理員使用者不能將此參數設為 `true`。 |
| `client_config`                                  | JSON 物件 | 否          | 用戶端組態物件，提供連接器所用用戶端連線的設定。這些設定可讓您管理連線限制、逾時與 TLS 選項，以確保通訊有效且可靠。如需詳細資訊，請參閱 [`client_config` 物件](#the-client_config-object)。                                                                                                                               |
| `provisioned_by`                                     | 字串 | 否          | 選用的歸因標籤，用來識別佈建此連接器的外掛程式或用戶端（例如 `flow-framework`）。會納入 ML 統計指標。只能在建立時設定；更新連接器 API 會忽略此欄位。                                                                                                                                                            |

### actions 物件

`actions` 物件支援下列欄位。

| 欄位 | 資料類型 | 說明 |
|:---|:---|:---|
| `action_type` | 字串 | 必要。指定連線時要使用的 ML API 操作。有效值為 `predict`、`batch_predict`、`batch_predict_status`、`cancel_batch_predict` 與 `execute`。 |
| `method`  | 字串 | 必要。定義 API 呼叫的 HTTP 方法。支援 `POST` 與 `GET`。 |
| `url` | 字串 | 必要。OpenSearch 針對此動作傳送請求的端點 URL。可包含 `${parameters.<parameter_name>}` 預留位置。URL 必須符合其中一個受信任端點模式。如需詳細資訊，請參閱[新增受信任端點]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#adding-trusted-endpoints)。自 OpenSearch 3.10 起，無論設定為何，某些位址一律會被拒絕。如需所有端點位址限制，請參閱[重大變更]({{site.url}}{{site.baseurl}}/breaking-changes/#ml-commons-plugin-1)。 |
| `request_body` | 字串 | 選用。OpenSearch 針對此動作傳送至模型端點的請求本文範本。使用 `${parameters.<parameter_name>}` 預留位置插入參數值，例如 `${parameters.inputText}`。如需詳細資訊，請參閱[請求本文範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#request-body-templates)。 |
| `pre_process_function` | 字串 | 選用。內建前置處理函式或自訂 Painless 指令碼的名稱，用來將 `text_docs` 輸入或文字相似度輸入轉換為填入 `request_body` 範本的參數。如需詳細資訊，請參閱[內建前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#built-in-pre--and-post-processing-functions)與[自訂前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#custom-pre--and-post-processing-functions)。 |
| `post_process_function` | 字串 | 選用。內建後置處理函式或自訂 Painless 指令碼的名稱，用來將模型回應轉換為 OpenSearch 所需的格式。如需詳細資訊，請參閱[內建前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#built-in-pre--and-post-processing-functions)與[自訂前置與後置處理函式]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#custom-pre--and-post-processing-functions)。 |
| `headers` | JSON 物件 | 選用。OpenSearch 隨此動作的請求一併傳送的 HTTP 標頭。若要驗證，請使用 `${credential.<credential_name>}` 預留位置參照 `credential` 物件中的值，例如 `"Authorization": "Bearer ${credential.openAI_key}"`。如果您未指定 `Content-Type` 標頭，OpenSearch 會傳送 `Content-Type: application/json`。 |
| `supports_structured_output` | 布林值 | 選用。僅適用於用於[代理記憶]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/)（agentic memory）事實擷取的 LLM 連接器 `predict` 動作。如果為 `true`，OpenSearch 會在事實擷取期間將結構化輸出欄位加入請求本文，讓模型以固定的 JSON 結構描述傳回擷取的事實（受限解碼）。OpenSearch 會依據動作 `url` 中的提供者選擇欄位：Amazon Bedrock Converse API 使用 `toolConfig`，Google Gemini 使用 `generationConfig`，OpenAI、Azure OpenAI、DeepSeek、Cohere v2 Chat API，以及其他路徑包含 `/v1/chat/completions` 的端點則使用 `response_format`。只有在 `request_body` 為 JSON 物件時才會加入此欄位。如果為 `false`，或 OpenSearch 無法辨識提供者，OpenSearch 會將格式指示加入事實擷取提示。預設為 `false`。 |

### client_config 物件

`client_config` 物件支援下列欄位。

| 欄位  | 資料類型 | 說明 |
|:---|:---|:---|
| `max_connection` | 整數   | 用戶端可與伺服器建立的並行連線數目上限。某些遠端服務（例如 SageMaker）會限制並行連線數目上限，若並行連線數目超過閾值，便會擲出調節例外狀況。OpenSearch 並行連線數目上限為 `max_connection`*`node_number_for_connector`。若要緩解此問題，請嘗試降低此參數的值，並修改 `client_config` 中的重試設定。預設為 `30`。 |
| `connection_timeout` | 整數 | 用戶端在嘗試與伺服器建立連線時等待的時間上限（以秒為單位）。逾時可避免用戶端無限期等待，並讓用戶端在遇到無法連線的網路端點時能夠復原。預設為 `30`。 |
| `read_timeout` | 整數 | 用戶端在傳送請求後等待伺服器回應的時間上限（以秒為單位）。當伺服器回應緩慢，或在處理請求時遇到問題，此設定很有用。預設為 `30`。 |
| `retry_backoff_policy`  | 字串   | 對遠端連接器重試的退避原則。當流量突增而導致調節例外狀況時，此設定很有用。支援的原則為 `constant`、`exponential_equal_jitter` 與 `exponential_full_jitter`。預設為 `constant`。 |
| `max_retry_times`  | 整數   | 單一遠端推論請求的重試次數上限。當流量突增而導致調節例外狀況時，此設定很有用。設為 `0` 時，會停用重試。設為 `-1` 時，OpenSearch 不會限制 `retry_times` 的次數。將此值設為正整數會指定重試嘗試次數上限。預設為 `0`。       |
| `retry_backoff_millis` | 整數   | 重試原則的基本退避時間（以毫秒為單位）。兩次重試之間的暫停時間由此參數與 `retry_backoff_policy` 決定。預設為 `200`。 |
| `retry_timeout_seconds` | 整數   | 重試的逾時值（以秒為單位）。如果重試無法在指定時間內成功，連接器會停止重試並擲出例外狀況。預設為 `30`。 |
| `skip_ssl_verification` | 布林值   | 若設為 `true`，會停用連接器的 SSL 憑證驗證，允許連線至使用自我簽署或其他無效憑證的端點。僅限在開發或測試環境中使用。若設為 `false`，SSL 憑證驗證會維持啟用（建議用於生產環境）。預設為 `false`。 |
| `mutual_tls_enabled` | 布林值 | 若設為 `true`，連接器會使用相互 TLS（mTLS）向端點出示用戶端憑證。請在連接器的 `credential` 物件中提供憑證材料。僅支援使用 `http` 通訊協定的連接器。無法與 `skip_ssl_verification` 同時啟用。預設為 `false`。如需詳細資訊，請參閱[用戶端憑證驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/http-authentication/#client-certificate-authentication)。 |
| `keystore_type` | 字串 | 在 `credential` 物件中提供的用戶端憑證材料格式。有效值為 `PEM` 與 `PKCS12`（不區分大小寫）。僅在 `mutual_tls_enabled` 為 `true` 時適用。預設為 `PEM`。 |

## 範例請求

以下請求會建立一個連線至 OpenAI `gpt-4o-mini` 聊天模型的獨立連接器：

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
        "openAI_key": "..."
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

## 範例回應

```json
{
  "connector_id": "a1eMb4kBJ1eYAeTMAljY"
}
```