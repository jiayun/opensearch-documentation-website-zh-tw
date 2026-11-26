---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "註冊模型"
parent: Model APIs
grand_parent: ML APIs
nav_order: 10
---

# 註冊模型 API

特定模型的所有版本都保存在模型群組中。您可以先[註冊模型群組]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-group-apis/register-model-group/)，再將模型註冊到該群組，也可以註冊模型的第一個版本，藉此建立群組。叢集中的每個模型群組名稱都必須全域唯一。 

如果您在尚未先註冊模型群組的情況下註冊模型的第一個版本，系統會自動建立新的模型群組，其名稱與存取層級如下：

- 名稱：新模型群組的名稱會與模型相同。因為模型群組名稱必須唯一，請確認您的模型名稱與叢集中任何模型群組的名稱都不相同。 
- 存取層級：新模型群組的存取層級由您在請求中傳入的 `access_mode`、`backend_roles` 和 `add_all_backend_roles` 參數決定。如果您未提供這三個參數中的任何一個，則當叢集已啟用模型存取控制時，新模型群組會是 `private`；當模型存取控制已停用時，則會是 `public`。新註冊的模型是指派給該模型群組的第一個模型版本。 

建立模型群組後，請提供其 `model_group_id`，以便將新的模型版本註冊到該模型群組。在此情況下，模型名稱不需要唯一。

如果您使用 OpenSearch 提供的[預先訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models#supported-pretrained-models)，建議您先為這些模型註冊一個名稱唯一的模型群組，再將預先訓練模型作為版本註冊到該模型群組。這樣可確保每個模型群組都具有全域唯一的模型群組名稱。
{: .tip}

如需此 API 的使用者存取資訊，請參閱[模型存取控制考量]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/index/#model-access-control-considerations)。

如果模型大小超過 10 MB，OpenSearch 會將它分割成較小的區塊，並將這些區塊儲存在模型的索引中。

## 端點

```json
POST /_plugins/_ml/models/_register
```

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `deploy` | 布林值 | 是否在註冊模型後部署模型。部署作業是透過呼叫[部署模型 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/deploy-model/) 執行。預設為 `false`。 |

## 請求本文欄位

請求本文欄位取決於模型類型。

### 註冊 OpenSearch 提供的預先訓練模型

OpenSearch 提供數個預先訓練模型。如需詳細資訊，請參閱 [OpenSearch 提供的預先訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/)。

#### 註冊預先訓練的文字嵌入模型

若要註冊預先訓練的文字嵌入模型，唯一必要的參數是 `name`、`version` 和 `model_format`。

下表列出可用的請求欄位。

欄位 | 資料類型 | 必要／選用 | 說明
:---  | :--- | :--- | :---
`name`| 字串 | 必要 | 模型名稱。 |
`model_id` | 字串 | 選用 | 模型的唯一識別碼。如果省略，OpenSearch 會自動產生一個。 |
`version` | 字串 | 必要 | 模型版本。 |
`model_format` | 字串 | 必要 | 模型檔案的可攜格式。有效值為 `TORCH_SCRIPT` 和 `ONNX`。 |
`description` | 字串 | 選用| 模型說明。 |
`model_group_id` | 字串 | 選用 | 要將模型註冊到的模型群組 ID。
`provisioned_by` | 字串 | 選用 | 選用的歸因標籤，用來識別註冊此模型的外掛程式或用戶端（例如 `flow-framework`）。包含在 ML 統計指標中。

#### 註冊預先訓練的稀疏編碼模型

若要註冊預先訓練的稀疏編碼模型，您必須將函式名稱設為 `SPARSE_ENCODING` 或 `SPARSE_TOKENIZE`。

下表列出可用的請求欄位。

欄位 | 資料類型 | 必要／選用 | 說明
:---  | :--- | :--- | :---
`name`| 字串 | 必要 | 模型名稱。 |
`model_id` | 字串 | 選用 | 模型的唯一識別碼。如果省略，OpenSearch 會自動產生一個。 |
`version` | 字串 | 必要 | 模型版本。 |
`model_format` | 字串 | 必要 | 模型檔案的可攜格式。有效值為 `TORCH_SCRIPT` 和 `ONNX`。 |
`function_name` | 字串 | 必要 | 對於文字嵌入模型，請將此參數設為 `TEXT_EMBEDDING`。對於稀疏編碼模型，請將此參數設為 `SPARSE_ENCODING` 或 `SPARSE_TOKENIZE`。對於交叉編碼器模型，請將此參數設為 `TEXT_SIMILARITY`。對於問答模型，請將此參數設為 `QUESTION_ANSWERING`。
`model_content_hash_value` | 字串 | 必要 | 使用 SHA-256 雜湊演算法產生的模型內容雜湊。
`url` | 字串 | 必要 | 包含模型的 URL。 |
`description` | 字串 | 選用| 模型說明。 |
`model_group_id` | 字串 | 選用 | 要將此模型註冊到的模型群組 ID。
`provisioned_by` | 字串 | 選用 | 選用的歸因標籤，用來識別註冊此模型的外掛程式或用戶端（例如 `flow-framework`）。包含在 ML 統計指標中。

### 註冊自訂模型 

若要在 OpenSearch 叢集內於本機使用自訂模型，您需要為該模型提供 URL 與組態物件。如需詳細資訊，請參閱[自訂本機模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/custom-local-models/)。

下表列出可用的請求欄位。

欄位 | 資料類型 | 必要／選用 | 說明
:---  | :--- | :--- | :---
`name`| 字串 | 必要 | 模型名稱。 |
`model_id` | 字串 | 選用 | 模型的唯一識別碼。如果省略，OpenSearch 會自動產生一個。 |
`version` | 字串 | 必要 | 模型版本。 |
`model_format` | 字串 | 必要 | 模型檔案的可攜格式。有效值為 `TORCH_SCRIPT` 和 `ONNX`。 |
`function_name` | 字串 | 必要 | 請將此參數設為 `TEXT_EMBEDDING`、`SPARSE_ENCODING`、`SPARSE_TOKENIZE`、`TEXT_SIMILARITY` 或 `QUESTION_ANSWERING`。
`model_content_hash_value` | 字串 | 必要 | 使用 SHA-256 雜湊演算法產生的模型內容雜湊。
[`model_config`](#the-model_config-object)  | 物件 | 必要 | 模型的組態，包括 `model_type`、`embedding_dimension` 和 `framework_type`。選用的 `all_config` JSON 字串包含所有模型組態。`additional_config` 物件包含預先訓練模型對應的 `space_type`，或自訂模型指定的 `space_type`。請參閱[空間類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/#distance-calculation)。 |
`url` | 字串 | 必要 | 包含模型的 URL。 |
`description` | 字串 | 選用| 模型說明。 |
`model_group_id` | 字串 | 選用 | 要將此模型註冊到的模型群組之模型群組 ID。 
`is_enabled`| 布林值 | 選用 | 指定模型是否已啟用。停用模型後，無論模型的部署狀態為何，都無法用於 Predict API 請求。預設為 `true`。
`rate_limiter` | 物件 | 選用 | 限制任何使用者對此模型呼叫 Predict API 的次數。如需詳細資訊，請參閱[限制推論呼叫的速率]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/#rate-limiting-inference-calls)。
`interface`| 物件 | 選用 | 模型的介面。如需詳細資訊，請參閱[介面](#the-interface-parameter)。|
`provisioned_by` | 字串 | 選用 | 選用的歸因標籤，用來識別註冊此模型的外掛程式或用戶端（例如 `flow-framework`）。包含在 ML 統計指標中。

#### `model_config` 物件

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- 
| `model_type` | 字串 | 模型類型，例如 `bert`。若為 Hugging Face 模型，模型類型指定於 `config.json`。如需範例，請參閱 [`all-MiniLM-L6-v2` Hugging Face 模型 `config.json`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/blob/main/config.json#L15)。必要。 |
| `embedding_dimension` | 整數 | 模型產生之密集向量的維度。若為 Hugging Face 模型，維度指定於模型卡片。例如，在 [`all-MiniLM-L6-v2` Hugging Face 模型卡片](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) 中，敘述 `384 dimensional dense vector space` 將 384 指定為嵌入維度。必要。 |
| `framework_type` | 字串  | 模型使用的框架。OpenSearch 支援 `sentence_transformers` 與 `huggingface_transformers` 框架。`sentence_transformers` 模型會直接輸出文字嵌入，因此 OpenSearch 不會執行任何後處理。對於 `huggingface_transformers`，OpenSearch 會套用平均池化進行後處理，以取得文字嵌入。詳情請參閱範例 [`all-MiniLM-L6-v2` Hugging Face 模型](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)。必要。 |
| `all_config` | 字串 | 此欄位供參考之用。您可以在此欄位中指定所有模型組態。例如，若您使用 Hugging Face 模型，可以將 `config.json` 檔案壓縮成一行，並將其內容儲存在 `all_config` 欄位中。模型上傳後，您可以使用 get model API 作業，取得儲存在此欄位中的所有模型組態。選用。 |
| `additional_config` | 物件 | 其他模型組態。包含 `space_type`，用於指定 k-NN 搜尋的距離度量。對於 OpenSearch 提供的預先訓練模型，此值會自動設定為對應的度量（例如，`huggingface/sentence-transformers/all-distilroberta-v1` 使用 `l2`）。對於自訂模型，請指定您偏好的空間類型。選用。請參閱 [空間類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/#distance-calculation)。 |

您可以使用 `model_config` 物件中的下列選用欄位，進一步自訂預先訓練 sentence transformer 模型的後處理邏輯。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `pooling_mode` | 字串 | 模型輸出的後處理方式，可為 `mean`、`mean_sqrt_len`、`max`、`weightedmean`、`cls`、`lasttoken` 或 `none`。對於僅解碼器模型（例如 Qwen3-Embedding），請使用 `lasttoken`，因為最後一個非填補詞元會透過因果注意力擷取累積脈絡。對於已提供預先池化輸出的模型（例如 `sentence_embedding` 或 `pooler_output`），請使用 `none`，以略過額外池化。|
| `normalize_result` | 布林值 | 設為 `true` 時，會將模型輸出正規化，以縮放至該模型的標準範圍。 |

### 註冊託管於第三方平台的模型

若要註冊託管於第三方平台的模型，您可以先建立獨立連接器並提供該連接器的 ID，或為模型指定內部連接器。如需詳細資訊，請參閱 [為第三方機器學習平台建立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。

下表列出可用的請求欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:---  | :--- | :--- | :---
`name`| 字串 | 必要 | 模型名稱。 |
`function_name` | 字串 | 必要 | 將此參數設為 `remote`。
`connector_id` | 字串 | 必要 | 託管於第三方平台之模型的獨立連接器 ID。如需詳細資訊，請參閱 [獨立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#creating-a-standalone-connector)。您必須提供 `connector_id` 或 `connector` 其中之一。
`connector` | 物件 | 必要 | 包含託管於第三方平台之模型的連接器規格。如需詳細資訊，請參閱 [為特定模型建立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#creating-a-connector-for-a-specific-model)。您必須提供 `connector_id` 或 `connector` 其中之一。
`model_id` | 字串 | 選用 | 模型的唯一識別碼。若省略，OpenSearch 會自動產生。 |
`description` | 字串 | 選用| 模型說明。 |
`model_group_id` | 字串 | 選用 | 要將此模型註冊至其中的模型群組 ID。 
`is_enabled`| 布林值 | 選用 | 指定是否啟用模型。停用模型後，無論模型的部署狀態為何，都無法用於 Predict API 請求。預設為 `true`。
`rate_limiter` | 物件 | 選用 | 限制任何使用者對此模型呼叫 Predict API 的次數。如需詳細資訊，請參閱 [限制推論呼叫的速率]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/#rate-limiting-inference-calls)。
`guardrails`| 物件 | 選用 | 模型輸入的防護機制。如需詳細資訊，請參閱 [防護機制](#the-guardrails-parameter)。|
`interface`| 物件 | 選用 | 模型的介面。如需詳細資訊，請參閱 [介面](#the-interface-parameter)。|
`batch_inference_config` | 物件 | 選用 | 為外部託管的模型設定批次推論。如需詳細資訊，請參閱 [`batch_inference_config` 參數](#the-batch_inference_config-parameter)。 |
`provisioned_by` | 字串 | 選用 | 選用的歸因標籤，用於識別註冊此模型的外掛程式或用戶端（例如 `flow-framework`）。會納入機器學習統計指標。

### 存取控制與部署欄位

下列選用欄位適用於所有模型類型。

欄位 | 資料類型 | 必要/選用 | 說明
:---  | :--- | :--- | :---
`access_mode` | 字串 | 選用 | 為此模型建立之模型群組的存取模式。有效值為 `public`、`private` 和 `restricted`。僅在您註冊模型的第一個版本且未提供 `model_group_id` 時適用。如需詳細資訊，請參閱 [Register Model Group API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-group-apis/register-model-group/)。
`backend_roles` | 陣列 | 選用 | 要加入為此模型建立之模型群組的模型擁有者後端角色清單。僅在未提供 `model_group_id` 時適用。不能與 `add_all_backend_roles` 同時指定。
`add_all_backend_roles` | 布林值 | 選用 | 若為 `true`，會將模型擁有者的所有後端角色加入為此模型建立的模型群組。僅在未提供 `model_group_id` 時適用。不能與 `backend_roles` 同時指定。管理員使用者不能將此參數設為 `true`。
`deploy_setting` | 物件 | 選用 | 模型的部署設定。支援 `model_ttl_minutes` 欄位（Long），用於指定已部署模型在多少分鐘後自動解除部署（預設為 `-1`，表示不會自動解除部署模型），以及 `is_auto_deploy_enabled` 欄位（Boolean），用於指定已解除部署的模型在收到 Predict API 請求時是否自動部署（預設為 `true`）。
`model_node_ids` | 陣列 | 選用 | 註冊後部署模型時，要在其上部署模型的節點 ID 清單（`deploy=true`）。

### `guardrails` 參數

防護機制是大型語言模型 (LLM) 的安全措施。它們提供一組規則與界限，用來控制 LLM 的行為方式，以及它會產生何種輸出。

若要註冊具有防護機制的外部託管模型，請提供 `guardrails` 參數，該參數支援下列欄位。所有欄位皆為選用。

欄位 | 資料類型 | 說明
:---  | :--- | :---
`type` | 字串 | 防護機制類型。有效值為 [`local_regex`](#example-request-regex-and-stopword-validation) 與 [`model`](#example-request-guardrail-model-validation)。使用 `local_regex` 時，您可以指定規則運算式或停用詞。使用 `model` 時，您可以指定防護機制模型。如需詳細資訊，請參閱 [防護機制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/guardrails/)。 
`input_guardrail`| 物件 |  模型輸入的防護機制。 
`output_guardrail`| 物件 |  模型輸出的防護機制。 
`stop_words`| 物件 | 包含用於模型輸入／輸出驗證之停用詞的索引清單。如果模型提示／回應包含任一索引中的停用詞，則對該模型的 predict 請求會遭到拒絕。 
`index_name`| 物件 | 儲存停用詞的索引名稱。 
`source_fields`| 物件 | 儲存停用詞的欄位名稱。 
`regex`| 物件 |  用於輸入／輸出驗證的規則運算式。如果模型提示／回應符合該規則運算式，則對該模型的 predict 請求會遭到拒絕。 
`model_id`| 字串  | 用於驗證使用者輸入與 LLM 輸出的防護機制模型。 
`response_filter`| 字串 | 包含防護機制模型回應之欄位的點記路徑。 
`response_validation_regex`| 字串 | 用於驗證防護機制模型回應的規則運算式。     

### `interface` 參數

模型介面提供高度彈性的方式，能以 JSON schema 語法，為所有本機深度學習模型與外部託管模型加上任意中繼資料註解。此註解會在叫用模型時，對模型的輸入與輸出欄位啟動驗證檢查。驗證檢查可確保在模型執行推論之前與之後，輸入與輸出欄位的格式皆正確。

若要註冊具有模型介面的模型，請提供 `interface` 參數，該參數支援下列欄位。

欄位 | 資料類型 | 說明                         
:---  | :--- |:------------------------------------
`input`| 物件 | 模型輸入的 JSON schema。 |
`output`| 物件 | 模型輸出的 JSON schema。 |

系統會依據所提供的 JSON schema 評估輸入與輸出欄位。您不需要同時提供這兩個欄位。

#### 連接器模型介面

為了簡化工作流程，您可以使用 [連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#connector-blueprints) 格式之一，透過連接器註冊外部託管模型。若您這樣做，系統會在模型註冊期間自動為此連接器產生預先定義的模型介面。預先定義的模型介面是依據連接器藍圖與模型的中繼資料產生，因此您在建立連接器時必須嚴格遵循藍圖，才能避免錯誤。

下列連接器藍圖支援建立預先定義的模型介面：

- [Amazon Comprehend](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/amazon_comprehend_connector_blueprint.md)
- [Amazon Textract](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/amazon_textract_connector_blueprint.md)（請注意，預先定義的模型介面僅適用於 `DetectDocumentText` API；不支援 `DetectEnities` API）。
- [Amazon Bedrock AI21 Labs Jurassic](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_ai21labs_jurassic_blueprint.md)
- [Amazon Bedrock Anthropic Claude 3](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_anthropic_claude3_blueprint.md)
- [Amazon Bedrock Anthropic Claude](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_anthropic_claude_blueprint.md)
- [Amazon Bedrock Cohere Embed English v3](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_cohere_cohere.embed-english-v3_blueprint.md)
- [Amazon Bedrock Cohere Embed Multilingual v3](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_cohere_cohere.embed-multilingual-v3_blueprint.md)
- [Amazon Bedrock Titan Text Embeddings](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_titan_embedding_blueprint.md)
- [Amazon Bedrock Titan Multimodal Embeddings](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_titan_multimodal_embedding_blueprint.md)

若要進一步了解連接器藍圖，請參閱 [連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#connector-blueprints)。

### `batch_inference_config` 參數

使用 `batch_inference_config` 參數，限制 OpenSearch 在單次呼叫中傳送給模型的輸入字串數量與大小，使每次呼叫都維持在外部託管模型的限制之內。您也可以啟用動態批次處理，將個別請求合併，以提升整體吞吐量。您必須將 `max_items_per_request` 與 `max_bytes_per_request` 至少其中一個設為正值。

下表列出 `batch_inference_config` 欄位。

欄位 | 資料類型 | 必要／選用 | 預設 | 說明
:---  | :--- | :--- | :--- | :---
`max_items_per_request` | 整數 | 選用 | `-1`（停用） | 單次呼叫模型時的輸入字串數量上限。省略此參數，或將其設為 `-1`，即可停用此限制。
`max_bytes_per_request` | 長整數 | 選用 | `-1`（停用） | 單次呼叫模型時，輸入字串的合併大小上限（單位為位元組）。此限制不包含連接器請求本文中的其他欄位，因此請將值設得低於端點的承載上限，以便為這些欄位保留空間。省略此參數，或將其設為 `-1`，即可停用此限制。
`dynamic_batching` | 物件 | 選用 | | 設定動態批次處理。
`dynamic_batching.enabled` | 布林值 | 選用 | `false` | 當為 `true` 時，OpenSearch 會在將請求傳送至模型之前，動態地將請求分成批次。動態批次處理需要為 `max_items_per_request` 或 `max_bytes_per_request` 設定正值。
`dynamic_batching.flush_timeout_ms` | 長整數 | 選用 | `50` | 以批次方式叫用模型之前，第一個請求等待其他請求的最長時間（單位為毫秒）。有效值為 1--10,000。如果累積的輸入字串在達到逾時之前已達到 `max_items_per_request` 或 `max_bytes_per_request`，則可能會提早叫用該批次。

## 範例請求

以下範例說明如何註冊不同類型的模型。

### 範例請求：OpenSearch 提供的文字嵌入模型

```json
POST /_plugins/_ml/models/_register
{
  "name": "huggingface/sentence-transformers/msmarco-distilbert-base-tas-b",
  "version": "1.0.3",
  "model_group_id": "Z1eQf4oB5Vm0Tdw8EIP2",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

### 範例請求：OpenSearch 提供的稀疏編碼模型

```json
POST /_plugins/_ml/models/_register
{
    "name": "amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill",
    "version": "1.0.0",
    "model_group_id": "Z1eQf4oB5Vm0Tdw8EIP2",
    "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

### 範例請求：自訂模型

以下範例請求會註冊名為 `all-MiniLM-L6-v2` 的 NLP 句子轉換模型的版本 `1.0.0`。

```json
POST /_plugins/_ml/models/_register
{
    "name": "all-MiniLM-L6-v2",
    "version": "1.0.0",
    "description": "test model",
    "model_format": "TORCH_SCRIPT",
    "function_name": "TEXT_EMBEDDING",
    "model_group_id": "FTNlQ4gBYW0Qyy5ZoxfR",
    "model_content_hash_value": "c15f0d2e62d872be5b5bc6c84d2e0f4921541e29fefbef51d59cc10a8ae30e0f",
    "model_config": {
        "model_type": "bert",
        "embedding_dimension": 384,
        "framework_type": "sentence_transformers",
       "all_config": "{\"_name_or_path\":\"nreimers/MiniLM-L6-H384-uncased\",\"architectures\":[\"BertModel\"],\"attention_probs_dropout_prob\":0.1,\"gradient_checkpointing\":false,\"hidden_act\":\"gelu\",\"hidden_dropout_prob\":0.1,\"hidden_size\":384,\"initializer_range\":0.02,\"intermediate_size\":1536,\"layer_norm_eps\":1e-12,\"max_position_embeddings\":512,\"model_type\":\"bert\",\"num_attention_heads\":12,\"num_hidden_layers\":6,\"pad_token_id\":0,\"position_embedding_type\":\"absolute\",\"transformers_version\":\"4.8.2\",\"type_vocab_size\":2,\"use_cache\":true,\"vocab_size\":30522}"
    },
    "url": "https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.1/torch_script/sentence-transformers_all-MiniLM-L6-v2-1.0.1-torch_script.zip"
}
```
{% include copy-curl.html %}

### 範例請求：使用獨立連接器的外部託管模型

```json
POST /_plugins/_ml/models/_register
{
    "name": "openAI-gpt-4o-mini",
    "function_name": "remote",
    "model_group_id": "1jriBYsBq7EKuKzZX131",
    "description": "test model",
    "connector_id": "a1eMb4kBJ1eYAeTMAljY"
}
```
{% include copy-curl.html %}

### 範例請求：外部託管，並將連接器指定為模型的一部分

```json
POST /_plugins/_ml/models/_register
{
    "name": "openAI-gpt-4o-mini: internal connector",
    "function_name": "remote",
    "model_group_id": "lEFGL4kB4ubqQRzegPo2",
    "description": "test model",
    "connector": {
        "name": "OpenAI Connector",
        "description": "The connector to public OpenAI model service for gpt-4o-mini",
        "version": 1,
        "protocol": "http",
        "parameters": {
            "endpoint": "api.openai.com",
            "max_tokens": 7,
            "temperature": 0,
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
                "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": [{\"role\": \"user\", \"content\": \"${parameters.prompt}\"}], \"max_tokens\": ${parameters.max_tokens}, \"temperature\": ${parameters.temperature} }"
            }
        ]
    }
}
```
{% include copy-curl.html %}

### 範例請求：正規表示式與停用詞驗證

以下範例使用正規表示式與一組停用詞來驗證 LLM 回應：

```json
POST /_plugins/_ml/models/_register
{
  "name": "openAI-gpt-4o-mini",
  "function_name": "remote",
  "model_group_id": "1jriBYsBq7EKuKzZX131",
  "description": "test model",
  "connector_id": "a1eMb4kBJ1eYAeTMAljY",
  "guardrails": {
    "type": "local_regex",
    "input_guardrail": {
      "stop_words": [
        {
          "index_name": "stop_words_input",
          "source_fields": ["title"]
        }
      ],
      "regex": ["regex1", "regex2"]
    },
    "output_guardrail": {
      "stop_words": [
        {
          "index_name": "stop_words_output",
          "source_fields": ["title"]
        }
      ],
      "regex": ["regex1", "regex2"]
    }
  }
}
```
{% include copy-curl.html %}

完整範例請參閱 [使用停用詞與正規表示式驗證輸入／輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/guardrails/#validating-inputoutput-using-stopwords-and-regex)。

### 範例請求：護欄模型驗證

以下範例使用護欄模型來驗證 LLM 回應：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
    "name": "Bedrock Claude Sonnet 4.6 model with guardrails model",
    "function_name": "remote",
    "model_group_id": "ppSmpo8Bi-GZ0tf1i7cD",
    "description": "Bedrock Claude Sonnet 4.6 model with guardrails model",
    "connector_id": "xnJjDZABNFJeYR3IPvTO",
    "guardrails": {
        "input_guardrail": {
            "model_id": "o3JaDZABNFJeYR3I2fRV",
            "response_validation_regex": "^\\s*\"[Aa]ccept\"\\s*$"
        },
        "output_guardrail": {
            "model_id": "o3JaDZABNFJeYR3I2fRV",
            "response_validation_regex": "^\\s*\"[Aa]ccept\"\\s*$"
        },
        "type": "model"
    }
}
```
{% include copy-curl.html %}

完整範例請參閱 [使用護欄模型驗證輸入／輸出]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/guardrails/#validating-inputoutput-using-a-guardrail-model)。

### 範例請求：具有介面的外部託管模型

```json
POST /_plugins/_ml/models/_register
{
    "name": "openAI-gpt-4o-mini",
    "function_name": "remote",
    "description": "test model",
    "connector_id": "A-j7K48BZzNMh1sWVdJu",
    "interface": {
        "input": {
            "properties": {
                "parameters": {
                    "properties": {
                        "messages": {
                            "type": "string",
                            "description": "This is a test description field"
                        }
                    }
                }
            }
        },
        "output": {
            "properties": {
                "inference_results": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "output": {
                                "type": "array",
                                "items": {
                                    "properties": {
                                        "name": {
                                            "type": "string",
                                            "description": "This is a test description field"
                                        },
                                        "dataAsMap": {
                                            "type": "object",
                                            "description": "This is a test description field"
                                        }
                                    }
                                },
                                "description": "This is a test description field"
                            },
                            "status_code": {
                                "type": "integer",
                                "description": "This is a test description field"
                            }
                        }
                    },
                    "description": "This is a test description field"
                }
            }
        }
    }
}
```
{% include copy-curl.html %}

### 範例請求：批次推論組態

請從該模型與提供者的官方文件取得輸入字串數量（`max_items_per_request`）與承載（`max_bytes_per_request`）上限。若為自訂端點，請使用模型伺服器上所設定的上限。如需組態指引，請參閱[將請求批次傳送至外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/batching-requests/)。

下列請求會註冊外部託管模型，並啟用大小上限與動態批次處理：

```json
POST /_plugins/_ml/models/_register
{
  "name": "remote-embedding-model",
  "function_name": "remote",
  "connector_id": "<connector_id>",
  "batch_inference_config": {
    "max_items_per_request": 96,
    "max_bytes_per_request": 4000000,
    "dynamic_batching": {
      "enabled": true,
      "flush_timeout_ms": 50
    }
  }
}
```
{% include copy-curl.html %}

## 範例回應

OpenSearch 會以 `task_id` 與任務 `status` 回應。若為外部託管模型，回應也會包含 `model_id`。若為本機模型，註冊完成後會在任務中傳回模型 ID：

```json
{
  "task_id" : "ew8I44MBhyWuIwnfvDIH", 
  "status" : "CREATED",
  "model_id": "t8qvDY4BChVAiNVEuo8q"
}
```

## 檢查模型註冊狀態

若要查看模型註冊狀態，並取得為新模型版本建立的模型 ID，請將 `task_id` 作為路徑參數傳遞給 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/{task_id}
```
{% include copy-curl.html %}

回應包含該模型版本的模型 ID：

```json
{
  "model_id": "Qr1YbogBYOqeeqR7sI9L",
  "task_type": "REGISTER_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": [
    "N77RInqjTSq_UaLh1k0BUg"
  ],
  "create_time": 1685478486057,
  "last_update_time": 1685478491090,
  "is_async": true
}
```
