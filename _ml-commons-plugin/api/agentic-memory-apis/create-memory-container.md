---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立記憶容器"
parent: Agentic memory APIs
grand_parent: ML APIs
nav_order: 10
---

# 建立記憶容器 API
**自 3.3 版導入**
{: .label .label-purple }

使用此 API 建立[記憶容器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/#memory-containers)（memory container），以儲存代理記憶（agentic memory）。此容器可以關聯兩種模型類型：

- 文字嵌入模型，用於將訊息向量化以便搜尋。密集向量嵌入請使用文字嵌入模型，稀疏向量格式請使用稀疏編碼模型。若未指定嵌入模型，訊息仍會儲存，但無法用於以向量為基礎的搜尋。
- 大型語言模型 (LLM)，用於對訊息進行推理，以產生事實性或經過處理的內容。若未指定 LLM，訊息會直接儲存，而不套用推論。長期記憶必須同時設定 LLM 模型與嵌入模型。

如需詳細資訊，請參閱[整合 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/)。

LLM 連接器必須支援 `system_prompt` 與 `user_prompt` 參數，才能處理代理記憶。預設的 `llm_result_path` 是 Amazon Bedrock Converse API 回應路徑（`"$.output.message.content[0].text"`）。若使用 OpenAI GPT 模型，請將 `llm_result_path` 設為 `$.choices[0].message.content`。
{: .note}

建立記憶容器後，請將其 `memory_container_id` 提供給其他 API。

## 建立的索引

為記憶容器建立的索引取決於您提供的 `configuration`。下表摘要說明此行為。

組態 | 建立的索引 | 功能
:--- | :--- | :---
無 `configuration` 或無 `strategies` | 工作記憶 + 工作階段（除非 `disable_session` 為 `true`） | 原始訊息的儲存與擷取。無語意搜尋、無長期記憶、無事實擷取。
具有 `strategies`（需要 `llm_id`、`embedding_model_id` 與 `embedding_model_type`） | 工作記憶 + 工作階段 + 長期記憶 + 歷程（除非 `disable_session` 為 `true`） | 語意搜尋、事實擷取、記憶整合（ADD/UPDATE/DELETE 決策），以及所有長期記憶變更的稽核軌跡。

每種索引類型都有特定用途：

- **工作記憶**：依接收時的原樣儲存原始訊息。一律會建立。
- **工作階段**：追蹤對話工作階段及其中繼資料。預設會建立。若要停用工作階段追蹤，請將 `disable_session` 設為 `true`。
- **長期記憶**：儲存由策略產生的擷取事實與持久知識。僅在已設定策略時建立。
- **歷程**：記錄長期記憶每一次 ADD、UPDATE 與 DELETE 操作的稽核軌跡。僅在已設定策略時建立。將 `disable_history` 設為 `true` 即可選擇不建立。

## 先決條件

若要使用其中一種模型類型來處理記憶，請在 OpenSearch 中註冊模型。

### 嵌入模型

請註冊本機或外部託管的嵌入模型。OpenSearch 支援文字嵌入模型與稀疏編碼模型。

如需在本機使用模型的詳細資訊，請參閱[在 OpenSearch 中使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)。如需支援模型的清單，請參閱[OpenSearch 提供的預訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/#supported-pretrained-models)。


如需使用外部託管模型的詳細資訊，請參閱[連線至外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/)。例如，若要註冊外部託管的 Amazon Titan Embeddings 模型，請傳送下列請求：

```json
POST /_plugins/_ml/models/_register
{
    "name": "Bedrock embedding model",
    "function_name": "remote",
    "description": "test model",
    "connector": {
        "name": "Amazon Bedrock Connector: embedding",
        "description": "The connector to bedrock Titan embedding model",
        "version": 1,
        "protocol": "aws_sigv4",
        "parameters": {
              "region": "us-east-1",
              "service_name": "bedrock",
              "model": "amazon.titan-embed-text-v2:0",
              "dimensions": 1024,
             "normalize": true,
             "embeddingTypes": [
              "float"
            ]
        },
        "credential": {
             "access_key": "...",
             "secret_key": "...",
             "session_token": "..."
        },
        "actions": [
            {
                "action_type": "predict",
                "method": "POST",
                "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/invoke",
                "headers": {
                    "content-type": "application/json",
                    "x-amz-content-sha256": "required"
                },
                "request_body": """{ "inputText": "${parameters.inputText}", "dimensions": ${parameters.dimensions}, "normalize": ${parameters.normalize}, "embeddingTypes": ${parameters.embeddingTypes} }""",
                "pre_process_function": "connector.pre_process.bedrock.embedding",
                "post_process_function": "connector.post_process.bedrock.embedding"
            }
        ]
    }
}
```
{% include copy-curl.html %}

### LLM


若要註冊 Anthropic Claude 模型，請傳送下列請求：

```json
POST /_plugins/_ml/models/_register
{
    "name": "Bedrock infer model",
    "function_name": "remote",
    "description": "test model",
    "connector": {
        "name": "Amazon Bedrock Connector: Chat",
        "description": "The connector to bedrock Claude Sonnet 4.6 model",
        "version": 1,
        "protocol": "aws_sigv4",
        "parameters": {
            "region": "us-east-1",
            "service_name": "bedrock",
            "max_tokens": 8000,
            "temperature": 1,
            "model": "us.anthropic.claude-sonnet-4-6"
        },
        "credential": {
            "access_key": "...",
            "secret_key": "...",
            "session_token": "..."
            },
        "actions": [
            {
            "action_type": "predict",
            "method": "POST",
            "headers": {
                "content-type": "application/json"
            },
            "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/converse",
            "request_body": "{ \"inferenceConfig\": { \"maxTokens\": ${parameters.max_tokens}, \"temperature\": ${parameters.temperature} }, \"system\": [{\"text\": \"${parameters.system_prompt}\"}], \"messages\": [ { \"role\": \"user\", \"content\": [ {\"text\": \"${parameters.user_prompt}\" }] }]}"
            }
        ]
    }
}
```
{% include copy-curl.html %}

Claude 模型必須提供 `system_prompt` 參數。
{: .note}

若要讓 LLM 以固定的 JSON 結構描述傳回擷取的事實，請在連接器的 `predict` 動作中將 `supports_structured_output` 設為 `true`。如需詳細資訊，請參閱 [actions 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-actions-object)。

如需使用外部託管模型的詳細資訊，請參閱[連線至外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/)。

## 端點

```json
POST /_plugins/_ml/memory_containers/_create
```

## 請求本文欄位

下表列出可用的請求本文欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`name` | 字串 | 必要 | 記憶容器的名稱。
`memory_container_id` | 字串 | 選用 | 記憶容器的唯一識別碼。若省略，OpenSearch 會自動產生一個。 |
`description` | 字串 | 選用 | 記憶容器的說明。
`configuration` | 物件 | 選用 | 記憶容器組態。若未提供，則使用預設組態，建立僅含工作記憶、不具備 AI 功能的容器。若要使用完整功能（包含語意搜尋與長期記憶），請提供含有模型 ID 與策略的組態。請參閱 [`configuration` 物件](#the-configuration-object)。
`backend_roles` | 陣列 | 選用 | 用於存取控制的後端角色清單。每個角色最多 128 個字元，且只能包含英數字元與 `:+=,.@-_/`。

### 組態物件

`configuration` 物件支援下列欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`embedding_model_type` | 字串 | 選用 | 嵌入模型類型。支援的類型為 `TEXT_EMBEDDING` 與 `SPARSE_ENCODING`。若提供 `embedding_model_id`，則此欄位為必要。
`embedding_model_id` | 字串 | 選用 | 嵌入模型 ID。若提供 `embedding_model_type`，則此欄位為必要。
`embedding_dimension` | 整數 | 選用 | 嵌入模型的維度。若 `embedding_model_type` 為 `TEXT_EMBEDDING`，則此欄位為必要。若 `embedding_model_type` 為 `SPARSE_ENCODING`，則不允許此欄位。
`llm_id` | 字串 | 選用 | 用於處理與推論的 LLM 模型 ID。
`index_prefix` | 字串 | 選用 | 記憶索引的自訂前置詞。若未指定，則使用預設前置詞：當 `use_system_index` 為 `true` 時為 `default`，當 `use_system_index` 為 `false` 時則為 8 個字元的隨機 UUID。
`use_system_index` | 布林值 | 選用 | 是否使用系統索引（以 `.plugins-ml-am-` 為前置詞的隱藏索引）。預設為 `true`。
`disable_history`  | 布林值 | 選用 | 是否停用歷程稽核軌跡索引。預設為 `false`。此設定僅在已設定策略時生效，因為歷程索引會記錄長期記憶的變更。若沒有策略，無論此設定為何，都不會建立長期記憶或歷程索引。
`disable_session`  | 布林值 | 選用 | 是否停用工作階段追蹤索引。預設為 `false`（預設會啟用工作階段）。設為 `true` 可停用工作階段追蹤。
`max_infer_size`   | 整數 | 選用 | 在記憶合併期間，為了做出 ADD/UPDATE/DELETE 決策而擷取的相似既有記憶數量上限。預設為 `5`。最大值為 `10`。
`index_settings`   | 物件 | 選用 | 將為此容器建立的記憶儲存索引的自訂 OpenSearch 索引設定。每種記憶類型（`sessions`、`working`、`long_term` 與 `history`）各使用自己的索引。請參閱 [`index_settings` 物件](#the-index_settings-object)。
`strategies` | 陣列 | 選用 | [記憶處理策略]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/#memory-processing-strategies)的陣列。提供策略時，`llm_id` 與嵌入模型欄位（`embedding_model_id`、`embedding_model_type`）皆為必要。請參閱 [`strategies` 陣列](#the-strategies-array)。
`parameters` | 物件 | 選用 | 記憶容器的全域參數。請參閱 [`parameters` 物件](#the-parameters-object)。
`retention_policy` | 物件 | 選用 | 每種記憶類型的保留限制。需要 `plugins.ml_commons.memory.retention_enabled` 為 `true`。如需詳細資訊，請參閱 [代理記憶（agentic memory）保留]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory-retention/)。

### index_settings 物件

您可以自訂將建立以儲存記憶資料的儲存索引的 OpenSearch 索引設定。每種記憶類型使用專屬索引，您可以設定分片與副本數量等設定，以最佳化效能。

索引設定僅在建立索引時套用。若另一個記憶容器已使用相同的 `index_prefix`，則會重複使用既有索引，並忽略指定的設定。
{: .note}

下列範例說明如何在 `configuration` 物件中指定自訂索引設定：

```json
POST /_plugins/_ml/memory_containers/_create
{
  "name": "my-memory-container",
  "configuration": {
    "embedding_model_type": "TEXT_EMBEDDING",
    "embedding_model_id": "your-model-id",
    "embedding_dimension": 1024,
    "index_settings": {
      "session_index": {
        "index": {
          "number_of_shards": "2",
          "number_of_replicas": "2"
        }
      },
      "working_memory_index": {
        "index": {
          "number_of_shards": "2",
          "number_of_replicas": "2"
        }
      },
      "long_term_memory_index": {
        "index": {
          "number_of_shards": "2",
          "number_of_replicas": "2"
        }
      },
      "long_term_memory_history_index": {
        "index": {
          "number_of_shards": "2",
          "number_of_replicas": "2"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

### strategies 陣列

`strategies` 陣列中的每個策略支援下列欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`type` | 字串 | 必要 | 策略類型。有效值為 `SEMANTIC`、`USER_PREFERENCE` 與 `SUMMARY`。
`namespace` | 陣列 | 必要 | 用於組織記憶的 [命名空間]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/#namespaces) 維度陣列（例如 `["user_id"]` 或 `["agent_id", "session_id"]`）。
`configuration` | 物件 | 選用 | 策略專屬組態。請參閱 [`strategies.configuration` 物件](#the-strategies-configuration-object)。
`enabled`       | 布林值             | 選用 | 是否在記憶容器中啟用此策略。預設為 `true`。

### strategies 組態物件

`strategies.configuration` 物件支援下列欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`llm_result_path` | 字串 | 選用 | 用來從回應擷取 LLM 結果的 JSONPath 運算式。預設為 Amazon Bedrock Converse API 回應路徑（`"$.output.message.content[0].text"`）。
`system_prompt` | 字串 | 選用 | 用來覆寫預設策略提示的自訂系統提示。提示必須包含 `JSON` 這個字，以及加上引號的鍵 `"facts"`，並且必須指示 LLM 傳回包含 `facts` 字串陣列的 JSON 物件。否則，事實擷取會失敗，並在歷程索引中記錄錯誤。
`llm_id` | 字串 | 選用 | 此策略的 LLM 模型 ID。會覆寫全域 LLM 設定。

### parameters 物件

`parameters` 物件支援下列欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`llm_result_path` | 字串 | 選用 | 用來從回應擷取 LLM 結果的全域 JSONPath 運算式。預設為 Amazon Bedrock Converse API 回應路徑（`"$.output.message.content[0].text"`）。
`session` | 物件 | 選用 | 新增對話記憶時若未提供 `session_id`，LLM 所產生的工作階段摘要參數。請參閱 [`session` 物件](#the-session-object)。

### session 物件

`session` 物件支援下列欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`max_summary_size` | 整數 | 選用 | 工作階段摘要的字數上限。預設為 `10`。
`system_prompt` | 字串 | 選用 | 用來取代預設工作階段摘要提示的自訂系統提示。

OpenSearch 會將 `session` 物件中的任何其他欄位，作為摘要請求的連接器參數傳遞給 LLM。例如，若連接器的請求本文使用 `${parameters.max_tokens}`，在 `session` 物件中設定 `max_tokens` 即可限制工作階段摘要的 LLM 回應長度。

## 範例請求：最小記憶容器

下列請求會建立僅包含工作記憶（原始訊息儲存）的最小記憶容器。未設定任何 AI 模型或策略：

```json
POST /_plugins/_ml/memory_containers/_create
{
  "name": "simple-message-store"
}
```
{% include copy-curl.html %}

此請求會建立包含工作記憶與工作階段索引的容器。訊息可以依 ID 儲存與擷取，但無法使用語意搜尋與長期記憶功能。

## 範例請求：具備策略的基本記憶容器

```json
POST /_plugins/_ml/memory_containers/_create
{
  "name": "agentic memory test",
  "description": "Store conversations with semantic search and summarization",
  "configuration": {
    "embedding_model_type": "TEXT_EMBEDDING",
    "embedding_model_id": "<embedding_model_id>",
    "embedding_dimension": 1024,
    "llm_id": "<llm_id>",
    "strategies": [
      {
        "type": "SEMANTIC",
        "namespace": ["user_id"]
      }
    ]
  }
}
```
{% include copy-curl.html %}

此請求會建立包含工作記憶、工作階段、長期記憶與歷史索引的容器。`SEMANTIC` 策略會使用 LLM 從訊息擷取事實，並使用嵌入模型，讓這些事實能夠進行以向量為基礎的語意搜尋。

## 範例請求：具備多個策略的進階記憶容器

```json
POST /_plugins/_ml/memory_containers/_create
{
  "name": "agentic memory test",
  "description": "Store conversations with semantic search and summarization",
  "configuration": {
    "embedding_model_type": "TEXT_EMBEDDING",
    "embedding_model_id": "<embedding_model_id>",
    "embedding_dimension": 1024,
    "llm_id": "<llm_id>",
    "index_prefix": "my_custom_prefix",
    "use_system_index": false,
    "strategies": [
      {
        "type": "SEMANTIC",
        "namespace": ["agent_id"],
        "configuration": {
          "llm_result_path": "$.output.message.content[0].text",
          "system_prompt": "Extract semantic information from user conversations. Return only a JSON object in the format {\"facts\": [\"<fact>\"]}.",
          "llm_id": "<custom_llm_id>"
        }
      },
      {
        "type": "USER_PREFERENCE",
        "namespace": ["agent_id"],
        "configuration": {
          "llm_result_path": "$.output.message.content[0].text"
        }
      },
      {
        "type": "SUMMARY",
        "namespace": ["agent_id"],
        "configuration": {
          "llm_result_path": "$.output.message.content[0].text"
        }
      }
    ],
    "parameters": {
      "llm_result_path": "$.output.message.content[0].text"
    }
  }
}
```
{% include copy-curl.html %}

## 範例回應

回應包含 `memory_container_id`，您可以用它來擷取或刪除容器：

```json
{
    "memory_container_id": "SdjmmpgBOh0h20Y9kWuN",
    "status": "created"
}
```
