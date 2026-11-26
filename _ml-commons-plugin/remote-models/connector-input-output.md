---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "連接器輸入與輸出"
has_children: false
nav_order: 15
parent: Connectors
grand_parent: Connecting to externally hosted models
great_grand_parent: Integrating ML models
---

# 連接器輸入與輸出
**2.9 版新增**
{: .label .label-purple }

連接器會建構 OpenSearch 傳送至模型 API 的請求，並將模型回應轉換為 OpenSearch 所需的格式。

## 請求本文範本

以下連接器節錄內容顯示決定請求本文的欄位。`actions` 陣列中的每個物件都定義了連接器支援的一項作業。`request_body` 欄位是請求本文的範本。範本包含格式為 `${parameters.<parameter_name>}` 的預留位置。在此範例中，範本包含 `model` 與 `messages` 預留位置：

```json
{
  "parameters": {
    "model": "gpt-4o-mini"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.openai.com/v1/chat/completions",
      "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": ${parameters.messages} }"
    }
  ]
}
```

當您傳送 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 請求時，OpenSearch 會將每個預留位置替換為對應的參數值，並將結果傳送至模型。OpenSearch 會從 Predict API 請求取得參數值；若請求未提供該值，則會從連接器的 `parameters` 物件取得。在此範例中，`model` 預設為 `gpt-4o-mini`，因此 Predict API 請求只需提供 `messages`。

OpenSearch 會將每個值插入範本中，而不會加上引號。若預留位置的值為字串，請將預留位置加上引號，如前述範例中的 `model`。若預留位置的值為數字、布林值，或 JSON 陣列或物件，則請勿將預留位置加上引號，如 `messages`。OpenSearch 會跳脫 Predict API 請求中所提供字串值內的特殊字元（例如引號）。如需了解例外情況，請參閱 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/#request-body-fields) 中的 `parameters` 欄位。

`url` 欄位也可以包含參數預留位置，例如 `"url": "https://${parameters.endpoint}/v1/chat/completions"`，其中連接器的 `parameters` 物件會提供 `endpoint` 的值。若要在標頭中使用參數預留位置，請參閱[動態標頭替換]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/dynamic-header-substitution/)。

若要向模型平台進行驗證，連接器動作可以將 `${credential.<credential_name>}` 預留位置包含在其 `headers` 物件中，例如 `"Authorization": "Bearer ${credential.openAI_key}"`。OpenSearch 會使用連接器 `credential` 物件中的值來填入這些預留位置。認證資訊預留位置僅會填入標頭中，且 Predict API 請求無法提供認證資訊值。

## 輸入格式

OpenSearch 接受以下其中一種格式的輸入。當您直接呼叫模型時，請以參數形式提供輸入。部分 OpenSearch 功能一律會以不同的格式傳送輸入，並由連接器的前置處理函式將其轉換為參數。若要測試其中一項功能所使用的連接器，請以相同格式傳送 Predict API 請求。

| 輸入格式 | 請求本文欄位 | 使用時機 |
| :--- | :--- | :--- |
| [參數](#providing-input-as-parameters) | `parameters` | 直接呼叫任何外部代管模型。`ml_inference` 處理器也使用此格式。 |
| [文字文件](#providing-input-as-text-documents) | `text_docs` | 測試 `text_embedding` 資料匯入處理器或 `neural` 查詢所使用的嵌入模型連接器。 |
| [文字相似度輸入](#providing-input-for-text-similarity) | `query_text` 與 `text_docs` | 測試 `rerank` 搜尋處理器所使用的重新排名模型連接器。 |

## 以參數形式提供輸入

在 Predict 請求中，`parameters` 物件會將預留位置名稱對應至值：每個索引鍵代表一個預留位置名稱，而其值會替換該預留位置。請為連接器 `parameters` 物件中沒有預設值的每個預留位置提供一個值。

以下範例使用[建立獨立連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/#creating-a-standalone-connector)中所示的 OpenAI 聊天連接器。連接器的 `parameters` 物件為 `endpoint` 與 `model` 提供預設值。`request_body` 範本包含 `model` 與 `messages` 預留位置。由於 `messages` 沒有預設值，因此每個 Predict 請求都必須提供該值。

使用此連接器[註冊模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#step-2-register-an-externally-hosted-model)後，請在 Predict API 請求中提供 `messages` 的值：

```json
POST /_plugins/_ml/models/{model_id}/_predict
{
  "parameters": {
    "messages": [
      {
        "role": "user",
        "content": "Hello"
      }
    ]
  }
}
```
{% include copy-curl.html %}

OpenSearch 會使用來自請求的 `messages` 值與來自連接器的 `model` 值填入範本，並將以下請求本文傳送至模型：

```json
{ "model": "gpt-4o-mini", "messages": [{"role":"user","content":"Hello"}] }
```

Predict API 回應中的 `dataAsMap` 物件包含模型回應：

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
            ]
          }
        }
      ],
      "status_code": 200
    }
  ]
}
```

若要覆寫連接器的預設值，請在請求中提供該參數。例如，以下請求會將模型設定為 `gpt-4o`：

```json
POST /_plugins/_ml/models/{model_id}/_predict
{
  "parameters": {
    "model": "gpt-4o",
    "messages": [
      {
        "role": "user",
        "content": "Hello"
      }
    ]
  }
}
```
{% include copy-curl.html %}

`ml_inference` 資料匯入處理器也會以參數形式提供輸入。其 `input_map` 會將文件欄位對應至參數名稱。如需詳細資訊，請參閱 [ML 推論處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/ml-inference/)。

## 以文字文件形式提供輸入

嵌入功能（例如 `text_embedding` 資料匯入處理器與 `neural` 查詢）會將其輸入作為由字串組成的 `text_docs` 陣列傳送。嵌入模型的連接器會使用以下函式在此格式與模型 API 之間進行轉換：

- 前置處理函式會將 `text_docs` 陣列轉換為填入請求本文範本的參數。
- 後置處理函式會將模型回應轉換為 OpenSearch 所需的嵌入格式。

例如，以下連接器使用內建的 OpenAI 前置與後置處理函式：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "OpenAI embedding connector",
  "description": "The connector to the OpenAI embeddings API",
  "version": 1,
  "protocol": "http",
  "parameters": {
    "model": "text-embedding-3-small"
  },
  "credential": {
    "openAI_key": "<openai_key>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.openai.com/v1/embeddings",
      "headers": {
        "Authorization": "Bearer ${credential.openAI_key}"
      },
      "request_body": "{ \"input\": ${parameters.input}, \"model\": \"${parameters.model}\" }",
      "pre_process_function": "connector.pre_process.openai.embedding",
      "post_process_function": "connector.post_process.openai.embedding"
    }
  ]
}
```
{% include copy-curl.html %}

若要使用這些功能所傳送的輸入來測試連接器，請在 Predict API 請求中提供 `text_docs` 陣列。將 `algorithm` 查詢參數設定為 `text_embedding`，讓 OpenSearch 讀取 `text_docs` 欄位：

```json
POST /_plugins/_ml/models/{model_id}/_predict?algorithm=text_embedding
{
  "text_docs": ["red shoes", "blue hat"]
}
```
{% include copy-curl.html %}

前置處理函式會將字串轉換為 `input` 參數，而 OpenSearch 會將以下請求本文傳送至模型：

```json
{ "input": ["red shoes","blue hat"], "model": "text-embedding-3-small" }
```

若連接器未定義前置處理函式，OpenSearch 會使用 `connector.pre_process.default.embedding`，這同樣會將字串轉換為 `input` 參數。

後置處理函式會從模型回應中擷取嵌入。Predict API 回應會針對每個字串包含一個嵌入：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "sentence_embedding",
          "data_type": "FLOAT32",
          "shape": [1536],
          "data": [-0.0147, 0.0362, ...]
        },
        {
          "name": "sentence_embedding",
          "data_type": "FLOAT32",
          "shape": [1536],
          "data": [0.0081, -0.0215, ...]
        }
      ],
      "status_code": 200
    }
  ]
}
```

若您未指定演算法，OpenSearch 只會讀取 `parameters` 物件，因此範本預留位置不會有任何值，且請求將會失敗。您也可以將演算法指定為路徑參數。如需詳細資訊，請參閱 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/)。

若連接器未定義後置處理函式，Predict API 回應會包含未變更的模型回應。如需了解每個內建函式所接受的輸入及其產生的輸出，請參閱[內建前置與後置處理函式](#built-in-pre--and-post-processing-functions)。若要撰寫您自己的函式，請參閱[自訂前置與後置處理函式](#custom-pre--and-post-processing-functions)。

若連接器使用內建的前置處理函式，您也可以在 `parameters` 物件中提供輸入。例如，傳送 `{"parameters": {"input": ["red shoes", "blue hat"]}}` 會產生與前述 `text_docs` 請求相同的模型請求本文。
{: .note}

## 為文字相似度提供輸入

`rerank` 搜尋處理器會將其輸入作為一個 `query_text` 字串以及一個包含每筆搜尋結果文字的 `text_docs` 陣列傳送。重新排名模型的連接器必須定義前置處理函式，將此輸入轉換為參數，因為 OpenSearch 未針對文字相似度輸入提供預設的前置處理函式。

例如，以下連接器使用內建的 Cohere Rerank 函式：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Cohere rerank connector",
  "description": "The connector to the Cohere Rerank API",
  "version": 1,
  "protocol": "http",
  "parameters": {
    "model": "rerank-english-v3.0"
  },
  "credential": {
    "cohere_key": "<cohere_key>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://api.cohere.ai/v1/rerank",
      "headers": {
        "Authorization": "Bearer ${credential.cohere_key}"
      },
      "request_body": "{ \"documents\": ${parameters.documents}, \"query\": \"${parameters.query}\", \"top_n\": ${parameters.top_n}, \"model\": \"${parameters.model}\" }",
      "pre_process_function": "connector.pre_process.cohere.rerank",
      "post_process_function": "connector.post_process.cohere.rerank"
    }
  ]
}
```
{% include copy-curl.html %}

若要使用 `rerank` 處理器傳送的輸入來測試連接器，請在 Predict API 請求中提供 `query_text` 與 `text_docs`。將 `algorithm` 查詢參數設為 `text_similarity`，讓 OpenSearch 讀取這些欄位：

```json
POST /_plugins/_ml/models/{model_id}/_predict?algorithm=text_similarity
{
  "query_text": "Which shoes are waterproof?",
  "text_docs": ["Waterproof hiking boots", "Canvas sneakers"]
}
```
{% include copy-curl.html %}

前置處理函式會將輸入轉換為 `query`、`documents` 與 `top_n` 參數，而 OpenSearch 會將以下請求本文傳送至模型：

```json
{ "documents": ["Waterproof hiking boots","Canvas sneakers"], "query": "Which shoes are waterproof?", "top_n": 2, "model": "rerank-english-v3.0" }
```

後置處理函式會從模型回應中擷取相關性分數。Predict API 回應會依相同順序，針對 `text_docs` 中的每個字串包含一個分數：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [1],
          "data": [0.9]
        },
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [1],
          "data": [0.6]
        }
      ],
      "status_code": 200
    }
  ]
}
```

如需重新排名搜尋結果的詳細資訊，請參閱[重新排名搜尋結果]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/reranking-search-results/)。

## 內建的前置與後置處理函式

前置處理函式會將 `text_docs` 輸入或文字相似度輸入轉換為用於填入連接器請求本文範本的參數。後置處理函式會將模型回應轉換為 OpenSearch 所需的格式。若要使用內建函式，請在連接器 `actions` 陣列元素的 `pre_process_function` 或 `post_process_function` 欄位中指定其名稱。如需輸入格式的詳細資訊，請參閱[輸入格式](#input-formats)。

如果輸入為 `text_docs` 且連接器未定義前置處理函式，OpenSearch 會使用 `connector.pre_process.default.embedding` 函式。文字相似度輸入需要前置處理函式。如果輸入為 `parameters` 物件，OpenSearch 會使用該物件中的值來填入請求本文範本。

下表列出內建的前置處理函式。

| 函式 | 適用對象 | 輸入 | 傳回的參數 |
| :--- | :--- | :--- | :--- |
| `connector.pre_process.default.embedding` | Amazon SageMaker 模型或其他接受字串陣列的嵌入模型 | `text_docs` | 傳回包含 `text_docs` 陣列的 `input` 參數。 |
| `connector.pre_process.openai.embedding` | OpenAI 與 Azure OpenAI 嵌入模型 | `text_docs` | 傳回包含 `text_docs` 陣列的 `input` 參數。 |
| `connector.pre_process.cohere.embedding` | Cohere Embed 模型，包括 Amazon Bedrock 中的 Cohere Embed 模型 | `text_docs` | 傳回包含 `text_docs` 陣列的 `texts` 參數。 |
| `connector.pre_process.cohere.multimodal_embedding` | Cohere Embed 模型（適用於圖片輸入） | 包含圖片資料 URI 的 `text_docs` | 傳回包含 `text_docs` 陣列的 `images` 參數。 |
| `connector.pre_process.bedrock.embedding` | Amazon Bedrock 中的 Amazon Titan Text Embeddings 模型 | `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputText` 參數。 |
| `connector.pre_process.bedrock.multimodal_embedding` | Amazon Bedrock 中的 Amazon Titan Multimodal Embeddings | 包含文字（後面可視需要接著一張圖片）的 `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputText` 參數；如果 `text_docs` 包含第二個字串，則會一併傳回包含該字串的 `inputImage` 參數。 |
| `connector.pre_process.bedrock.nova.embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings | 第一個字串為純文字或包含 `text`、`image`、`video` 或 `audio` 欄位的 JSON 物件的 `text_docs` | 傳回包含相符欄位值的 `text`、`image`、`video` 或 `audio` 參數。純文字輸入會傳回 `text` 參數。 |
| `connector.pre_process.bedrock.nova.text_embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings（適用於文字輸入） | `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputText` 參數。 |
| `connector.pre_process.bedrock.nova.image_embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings（適用於圖片輸入） | `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputImage` 參數。 |
| `connector.pre_process.bedrock.nova.video_embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings（適用於影片輸入） | `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputVideo` 參數。 |
| `connector.pre_process.bedrock.nova.audio_embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings（適用於音訊輸入） | `text_docs` | 傳回包含 `text_docs` 中第一個字串的 `inputAudio` 參數。 |
| `connector.pre_process.default.rerank` | 接受查詢、文件陣列以及要傳回結果數量的重新排名模型（例如您在 Amazon SageMaker 上部署的模型） | `query_text` 與 `text_docs`（文字相似度輸入，例如來自 `rerank` 搜尋處理器的輸入） | 傳回包含查詢文字的 `query` 參數、包含 `text_docs` 陣列的 `documents` 參數，以及包含 `text_docs` 中字串數量的 `top_n` 參數。 |
| `connector.pre_process.cohere.rerank` | Cohere Rerank 模型 | `query_text` 與 `text_docs`（文字相似度輸入，例如來自 `rerank` 搜尋處理器的輸入） | 傳回包含查詢文字的 `query` 參數、包含 `text_docs` 陣列的 `documents` 參數，以及包含 `text_docs` 中字串數量的 `top_n` 參數。 |
| `connector.pre_process.bedrock.rerank` | 透過 Amazon Bedrock Rerank API 存取的重新排名模型，例如 Amazon Rerank。如需範例，請參閱[使用 Amazon Bedrock 模型重新排名搜尋結果]({{site.url}}{{site.baseurl}}/tutorials/reranking/reranking-bedrock/)。 | `query_text` 與 `text_docs`（文字相似度輸入，例如來自 `rerank` 搜尋處理器的輸入） | 以 Amazon Bedrock Rerank API 的格式傳回 `queries`、`sources` 與 `numberOfResults` 參數。 |

下表列出內建的後置處理函式。針對每個函式，表中皆提供包含嵌入或結果之模型回應欄位的 JSON 路徑。

| 函式 | 適用對象 | 回應欄位（JSON 路徑） |
| :--- | :--- | :--- |
| `connector.post_process.default.embedding` | Amazon SageMaker 模型或其他傳回二維陣列的嵌入模型 | `$[*]`：最上層陣列的每個項目。 |
| `connector.post_process.openai.embedding` | OpenAI 與 Azure OpenAI 嵌入模型 | `$.data[*].embedding` |
| `connector.post_process.cohere.embedding` | Cohere Embed 模型，包括 Amazon Bedrock 中的 Cohere Embed 模型 | `$.embeddings` |
| `connector.post_process.cohere_v2.embedding.float` | 使用 v2 API 的 Cohere Embed 模型（適用於 `float` 嵌入） | `$.embeddings.float` |
| `connector.post_process.cohere_v2.embedding.int8` | 使用 v2 API 的 Cohere Embed 模型（適用於 `int8` 嵌入） | `$.embeddings.int8` |
| `connector.post_process.cohere_v2.embedding.uint8` | 使用 v2 API 的 Cohere Embed 模型（適用於 `uint8` 嵌入） | `$.embeddings.uint8` |
| `connector.post_process.cohere_v2.embedding.binary` | 使用 v2 API 的 Cohere Embed 模型（適用於 `binary` 嵌入） | `$.embeddings.binary` |
| `connector.post_process.cohere_v2.embedding.ubinary` | 使用 v2 API 的 Cohere Embed 模型（適用於 `ubinary` 嵌入） | `$.embeddings.ubinary` |
| `connector.post_process.bedrock.embedding` | Amazon Bedrock 中的 Amazon Titan Text Embeddings V1 與 Amazon Titan Multimodal Embeddings | `$.embedding` |
| `connector.post_process.bedrock_v2.embedding.float` | Amazon Bedrock 中的 Amazon Titan Text Embeddings V2（適用於 `float` 嵌入） | `$.embeddingsByType.float` |
| `connector.post_process.bedrock_v2.embedding.binary` | Amazon Bedrock 中的 Amazon Titan Text Embeddings V2（適用於 `binary` 嵌入） | `$.embeddingsByType.binary` |
| `connector.post_process.bedrock.nova.embedding` | Amazon Bedrock 中的 Amazon Nova Multimodal Embeddings | `$.embeddings[*].embedding` |
| `connector.post_process.default.rerank` | 傳回最上層結果陣列（每個結果皆包含 `index` 與 `relevance_score`）的重新排名模型，例如您在 Amazon SageMaker 上部署的模型 | `$[*]`：最上層陣列的每個項目。Predict API 回應會依輸入文件的順序，針對每份文件包含一個分數。 |
| `connector.post_process.cohere.rerank` | Cohere Rerank 模型 | `$.results` |
| `connector.post_process.bedrock.rerank` | 透過 Amazon Bedrock Rerank API 存取的重新排名模型，例如 Amazon Rerank。如需範例，請參閱[使用 Amazon Bedrock 模型重新排名搜尋結果]({{site.url}}{{site.baseurl}}/tutorials/reranking/reranking-bedrock/)。 | `$.results` |
| `connector.post_process.mlcommons.passthrough` | 以 Predict API 格式傳回回應的端點，例如另一個 OpenSearch 叢集中的 ML Commons 或 OpenSearch Agent Server。如需範例，請參閱[在代理程式伺服器中填入範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/agent-server/)。 | `$`：完整回應。如果回應包含 `inference_results` 陣列，函式會從陣列中傳回 `output` 物件，因此 Predict API 回應不會將一個 `inference_results` 陣列巢狀包在另一個陣列內。 |

## 預設嵌入函式

當您使用[語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)時，OpenSearch 會將文字傳送至模型，並要求傳回嵌入。[OpenSearch 提供的預先訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/)接受並傳回這些格式。然而，託管於外部平台上的模型可能會預期不同的格式。例如，部署在 Amazon SageMaker 上的模型可能會接受字串陣列，並針對每個字串傳回一個嵌入。預設嵌入函式 `connector.pre_process.default.embedding` 與 `connector.post_process.default.embedding` 會在這些格式之間進行轉換。

下列範例請求會建立一個使用預設函式的 Amazon SageMaker 文字嵌入連接器。此連接器未定義前處理函式，因此 OpenSearch 會使用 `connector.pre_process.default.embedding`：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Sagemaker text embedding connector",
  "description": "The connector to Sagemaker",
  "version": 1,
  "protocol": "aws_sigv4",
  "credential": {
    "access_key": "<YOUR SAGEMAKER ACCESS KEY>",
    "secret_key": "<YOUR SAGEMAKER SECRET KEY>",
    "session_token": "<YOUR AWS SECURITY TOKEN>"
  },
  "parameters": {
    "region": "ap-northeast-1",
    "service_name": "sagemaker"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://runtime.sagemaker.ap-northeast-1.amazonaws.com/endpoints/<endpoint_name>/invocations",
      "headers": {
        "content-type": "application/json"
      },
      "post_process_function": "connector.post_process.default.embedding",
      "request_body": "${parameters.input}"
    }
  ]
}
```
{% include copy-curl.html %}

將 `request_body` 範本設為 `${parameters.input}`，讓 OpenSearch 將該字串陣列作為整個請求本文傳送。
{: .important}

### 前處理函式

`connector.pre_process.default.embedding` 函式會將 `text_docs` 輸入轉換為 `input` 參數。例如，下列輸入包含兩個字串：

```json
{
  "text_docs": ["hello", "world"]
}
```

此函式會將該輸入轉換為下列參數：

```json
{
  "parameters": {
    "input": ["hello", "world"]
  }
}
```

接著，`${parameters.input}` 請求本文範本會將此清單傳送至模型，因此模型輸入格式必須是字串清單，例如：

```json
["hello", "world"]
```

### 後處理函式

`connector.post_process.default.embedding` 函式會剖析模型回應，並將其轉換為 OpenSearch 所需的嵌入格式。

遠端文字嵌入模型的輸出必須是二維浮點數陣列，其中每個元素代表輸入清單中一個字串的嵌入。例如，下列二維陣列對應於清單 `["hello", "world"]` 的嵌入：

```json
[
  [
    -0.048237994,
    -0.07612697,
    ...
  ],
  [
    0.32621247,
    0.02328475,
    ...
  ]
]
```

## 自訂前處理與後處理函式

如果內建函式不支援您模型 API 的請求或回應格式，請以 [Painless]({{site.url}}{{site.baseurl}}/scripting/painless/) 指令碼撰寫您自己的函式。

自訂前處理函式會從 `params`（例如 `params.text_docs`）讀取輸入，並傳回包含 `parameters` 物件的 JSON 字串。`parameters` 物件中的值會填入 `request_body` 範本。

自訂後處理函式會從 `params` 讀取模型回應。如果回應是 JSON 物件，`params` 會包含其欄位，例如 `params.embedding`。如果回應是 JSON 陣列，`params.result` 會包含該陣列。此函式會傳回包含一個輸出物件或輸出物件陣列的 JSON 字串。每個輸出物件皆包含 `name` 欄位，以及用於嵌入的 `data_type`、`shape` 與 `data` 欄位，或用於其他輸出的 `dataAsMap` 物件。若要跳脫插入至傳回 JSON 的字串中的特殊字元，請呼叫內建的 `escape()` 函式。如果此函式傳回的字串不是有效的 JSON，Predict API 回應會在 `dataAsMap.response` 中包含該字串。

例如，下列前處理函式會透過 `inputText` 參數，將 `text_docs` 中的第一個字串傳送至 Amazon Bedrock Titan 嵌入模型：

```js
StringBuilder builder = new StringBuilder();
builder.append("\"");
String first = params.text_docs[0];
builder.append(first);
builder.append("\"");
def parameters = "{" + "\"inputText\":" + builder + "}";
return "{" + "\"parameters\":" + parameters + "}";
```

下列後處理函式會將模型回應的 `embedding` 欄位轉換為輸出物件：

```js
def name = "sentence_embedding";
def dataType = "FLOAT32";
if (params.embedding == null || params.embedding.length == 0) {
  return params.message;
}
def shape = [params.embedding.length];
def json = "{" +
  "\"name\":\"" + name + "\"," +
  "\"data_type\":\"" + dataType + "\"," +
  "\"shape\":" + shape + "," +
  "\"data\":" + params.embedding +
  "}";
return json;
```

若要使用這些函式，請在連接器動作的 `pre_process_function` 與 `post_process_function` 欄位中，將各個指令碼以字串形式提供：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "Amazon Bedrock Connector: embedding",
  "description": "The connector to the Bedrock Titan embedding model",
  "version": 1,
  "protocol": "aws_sigv4",
  "parameters": {
    "region": "<YOUR AWS REGION>",
    "service_name": "bedrock"
  },
  "credential": {
    "access_key": "<YOUR AWS ACCESS KEY>",
    "secret_key": "<YOUR AWS SECRET KEY>",
    "session_token": "<YOUR AWS SECURITY TOKEN>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://bedrock-runtime.us-east-1.amazonaws.com/model/amazon.titan-embed-text-v1/invoke",
      "headers": {
        "content-type": "application/json",
        "x-amz-content-sha256": "required"
      },
      "request_body": "{ \"inputText\": \"${parameters.inputText}\" }",
      "pre_process_function": "\n    StringBuilder builder = new StringBuilder();\n    builder.append(\"\\\"\");\n    String first = params.text_docs[0];\n    builder.append(first);\n    builder.append(\"\\\"\");\n    def parameters = \"{\" +\"\\\"inputText\\\":\" + builder + \"}\";\n    return  \"{\" +\"\\\"parameters\\\":\" + parameters + \"}\";",
      "post_process_function": "\n      def name = \"sentence_embedding\";\n      def dataType = \"FLOAT32\";\n      if (params.embedding == null || params.embedding.length == 0) {\n        return params.message;\n      }\n      def shape = [params.embedding.length];\n      def json = \"{\" +\n                 \"\\\"name\\\":\\\"\" + name + \"\\\",\" +\n                 \"\\\"data_type\\\":\\\"\" + dataType + \"\\\",\" +\n                 \"\\\"shape\\\":\" + shape + \",\" +\n                 \"\\\"data\\\":\" + params.embedding +\n                 \"}\";\n      return json;\n    "
    }
  ]
}
```
{% include copy-curl.html %}

## 後續步驟

- 若要為沒有 OpenSearch 提供藍圖的模型撰寫連接器定義，請參閱[建立自訂藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/blueprints/)。
- 如需所有連接器欄位的說明，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。
- 如需所有 Predict API 參數與請求欄位，請參閱 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/)。
