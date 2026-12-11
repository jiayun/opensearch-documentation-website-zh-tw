---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用 RAG 的對話式搜尋"
parent: AI search
has_children: false
nav_order: 70
redirect_from:
  - /ml-commons-plugin/conversational-search/
  - /search-plugins/conversational-search/
---

# 使用 RAG 的對話式搜尋

對話式搜尋可讓您以自然語言提出問題，並透過後續提問來修正答案。對話會成為您與大型語言模型 (LLM) 之間的互動。為了回答後續問題，模型必須記住整段對話的脈絡。

對話式搜尋是透過下列元件實作：

- [對話歷程](#conversation-history)可讓 LLM 記住目前對話的脈絡，並理解後續問題。
- [檢索增強生成 (RAG)](#rag)可讓 LLM 以專有或最新資訊補充其靜態知識庫。

## 對話歷程

對話歷程使用兩種資源儲存：_記憶_ (memory) 與_訊息_ (message)。一個記憶會儲存一段對話的所有訊息。一則訊息代表一組問答：一個由人類輸入的問題與一個 AI 答案。每則訊息都屬於一個記憶。如需更多資訊，請參閱[記憶 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/memory-apis/index/)。

啟用 Security 外掛程式後，每個記憶都是私有的。只有建立該記憶的使用者才能存取它。
{: .note}

## RAG

RAG 會從索引與對話歷程中擷取資料，並將所有資訊作為脈絡傳送給 LLM。接著，LLM 會以擷取到的資料補充其靜態知識庫。在 OpenSearch 中，RAG 是透過包含[檢索增強生成處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/rag-processor/)的搜尋管線實作。此處理器會攔截 OpenSearch 查詢結果，從對話記憶中擷取該對話先前的訊息，並將提示傳送給 LLM。處理器收到 LLM 的回應後，會將回應儲存到對話記憶中，並同時傳回原始的 OpenSearch 查詢結果與 LLM 回應。

RAG 處理器為 OpenAI、Amazon Bedrock 與 Cohere 模型提供內建的請求與回應格式。若要使用其他模型，請設定 `llm_response_field` 參數。如需更多資訊，請參閱[步驟 6：將管線用於 RAG](#step-6-use-the-pipeline-for-rag)。
{: .note}

將 Cohere Command 模型設定用於 RAG 時，需要一個轉換模型輸出的後處理函式。如需更多資訊，請參閱[使用 Cohere Command 的對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-cohere/)。

## 設定對話式搜尋

若要設定對話式搜尋，請依照下列步驟操作：

1. [為模型建立連接器](#step-1-create-a-connector-for-a-model)。
1. [註冊並部署模型](#step-2-register-and-deploy-the-model)。
1. [建立搜尋管線](#step-3-create-a-search-pipeline)。
1. [將 RAG 資料匯入索引](#step-4-ingest-rag-data-into-an-index)。
1. [建立對話記憶](#step-5-create-a-conversation-memory)。
1. [將管線用於 RAG](#step-6-use-the-pipeline-for-rag)。

### 步驟 1：為模型建立連接器

RAG 需要 LLM。若要連線至 LLM，請建立[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。下列請求會為 OpenAI gpt-4o-mini 模型建立連接器：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "OpenAI Chat Connector",
  "description": "The connector to public OpenAI model service for gpt-4o-mini",
  "version": 2,
  "protocol": "http",
  "parameters": {
    "endpoint": "api.openai.com",
    "model": "gpt-4o-mini",
    "temperature": 0
  },
  "credential": {
    "openAI_key": "<YOUR_OPENAI_KEY>"
  },
  "actions": [
    {
      "action_type": "predict",
      "method": "POST",
      "url": "https://${parameters.endpoint}/v1/chat/completions",
      "headers": {
        "Authorization": "Bearer ${credential.openAI_key}"
      },
      "request_body": "{ \"model\": \"${parameters.model}\", \"messages\": ${parameters.messages}, \"temperature\": ${parameters.temperature} }"
    }
  ]
}
```
{% include copy-curl.html %}

回應包含連接器 ID：

```json
{
  "connector_id": "u3DEbI0BfUsSoeNTti-1"
}
```

如需連線至其他服務與模型的請求範例，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
{: .tip}

### 步驟 2：註冊並部署模型

註冊您在上一個步驟中為其建立連接器的 LLM。在請求中，提供上一個步驟傳回的 `connector_id`：

```json
POST /_plugins/_ml/models/_register
{
  "name": "openAI-gpt-4o-mini",
  "function_name": "remote",
  "description": "test model",
  "connector_id": "u3DEbI0BfUsSoeNTti-1"
}
```
{% include copy-curl.html %}

OpenSearch 會傳回註冊任務的任務 ID，以及已註冊模型的模型 ID：

```json
{
  "task_id": "gXDIbI0BfUsSoeNT_jAb",
  "status": "CREATED",
  "model_id": "gnDIbI0BfUsSoeNT_jAw"
}
```

若要確認註冊已完成，請呼叫 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/gXDIbI0BfUsSoeNT_jAb
```
{% include copy-curl.html %}

註冊完成後，回應中的 `state` 為 `COMPLETED`：

```json
{
  "model_id": "gnDIbI0BfUsSoeNT_jAw",
  "task_type": "REGISTER_MODEL",
  "function_name": "REMOTE",
  "state": "COMPLETED",
  "worker_node": [
    "kYv-Z5-mQ4uCUy_cRC6LXA"
  ],
  "create_time": 1706927128091,
  "last_update_time": 1706927128125,
  "is_async": false
}
```

若要部署模型，請將 `model_id` 提供給 Deploy API：

```json
POST /_plugins/_ml/models/gnDIbI0BfUsSoeNT_jAw/_deploy
```
{% include copy-curl.html %}

回應顯示模型已部署：

```json
{
  "task_id": "cnDObI0BfUsSoeNTDzGd",
  "task_type": "DEPLOY_MODEL",
  "status": "COMPLETED"
}
```

### 步驟 3：建立搜尋管線

建立包含 `retrieval_augmented_generation` 處理器的搜尋管線：

```json
PUT /_search/pipeline/rag-pipeline
{
  "response_processors": [
    {
      "retrieval_augmented_generation": {
        "tag": "openai_pipeline_demo",
        "description": "Demo pipeline Using OpenAI Connector",
        "model_id": "gnDIbI0BfUsSoeNT_jAw",
        "context_field_list": ["text"],
        "system_prompt": "You are a helpful assistant",
        "user_instructions": "Generate a concise and informative answer in less than 100 words for the given question"
      }
    }
  ]
}
```
{% include copy-curl.html %}

如需處理器欄位的相關資訊，請參閱[檢索增強生成處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/rag-processor/)。

### 步驟 4：將 RAG 資料匯入索引

RAG 會以儲存在索引中的資料補充 LLM 的知識。

首先，為這些資料建立索引：

```json
PUT /my-rag-test-data
{
  "mappings": {
    "properties": {
      "text": {
        "type": "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

接著，將補充資料匯入索引：

```json
POST _bulk
{"index": {"_index": "my-rag-test-data", "_id": "1"}}
{"text": "Abraham Lincoln was born on February 12, 1809, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky. His family later moved to Knob Creek Farm and then to Indiana."}
{"index": {"_index": "my-rag-test-data", "_id": "2"}}
{"text": "Population of the New York City metro area by year:\n2023: 18,937,000, a 0.37% increase from 2022.\n2022: 18,867,000, a 0.23% increase from 2021.\n2021: 18,823,000, a 0.1% increase from 2020.\n2020: 18,804,000, a 0.01% decline from 2019."}
```
{% include copy-curl.html %}

### 步驟 5：建立對話記憶

建立對話記憶，以儲存對話中的所有訊息。為了方便識別此記憶，請在選用的 `name` 欄位中提供名稱：

```json
POST /_plugins/_ml/memory/
{
  "name": "Conversation about NYC population"
}
```
{% include copy-curl.html %}

回應包含記憶 ID：

```json
{
  "memory_id": "znCqcI0BfUsSoeNTntd7"
}
```

您需要在 RAG 搜尋請求中提供此 `memory_id`，才能將訊息儲存在記憶中。

### 步驟 6：使用管線進行 RAG

若要使用 RAG 管線，請將查詢傳送至 OpenSearch，在 `search_pipeline` 查詢參數中指定管線，並在 `ext` 物件內的 `generative_qa_parameters` 物件中提供其他參數。

`generative_qa_parameters` 物件支援下列參數。

參數 | 必要 | 說明
:--- | :--- | :---
`llm_question` | 視情況 | LLM 必須回答的問題。若未提供 `llm_messages`，則為必要。
`llm_model` | 視情況 | 要使用的 LLM（例如 `gpt-4o-mini`）。若處理器組態中未設定 `llm_model`，則為必要。若兩處皆有設定，請求中的值會覆寫處理器中的值。值的前綴決定處理器使用的請求與回應格式：`bedrock/` 用於 Amazon Bedrock 模型，`bedrock-converse/` 用於 Amazon Bedrock Converse API，`cohere/` 用於 Cohere 模型，OpenAI 模型則不加前綴。
`llm_response_field` | 否 | 模型回應中包含 LLM 答案的最上層欄位名稱。若模型的請求與回應格式不在 `llm_model` 前綴涵蓋範圍內，請使用此參數。設定此參數時，處理器會忽略 `llm_model` 前綴，並以單一字串的形式在 `inputs` 連接器參數中傳送提示，因此連接器請求本文必須參照 `${parameters.inputs}`。
`llm_messages` | 視情況 | 在搜尋結果與對話歷程之後傳送給 LLM 的訊息陣列。每則訊息都是一個包含 `role` 和 `content` 陣列的物件。每個 `content` 元素包含下列其中一個物件：`text`（字串）、`image`（包含 `format` 以及 `data` 或 `url` 其中之一的物件），或 `document`（包含 `format`、`name` 和 `data` 的物件）。僅支援 OpenAI 模型，以及使用 Amazon Bedrock Converse API（`bedrock-converse/` 前綴）的模型。若未提供 `llm_question`，則為必要。
`system_prompt` | 否 | 此請求傳送給 LLM 的系統提示。會覆寫處理器中設定的 `system_prompt`。
`user_instructions` | 否 | 此請求傳送給 LLM 的使用者指示。會覆寫處理器中設定的 `user_instructions`。
`memory_id` | 否 | 儲存對話之記憶的 ID。若您提供 `memory_id`，管線會擷取指定記憶中最近的訊息（數量由 `message_size` 設定）、將這些訊息加入 LLM 提示，並將新訊息儲存在記憶中。若您未提供 `memory_id`，提示中將不包含任何對話歷程。
`context_size` | 否 | 傳送給 LLM 的搜尋結果數量。使用此參數可確保不超出模型的詞元上限。或者，您也可以在搜尋請求中使用 `size` 參數，控制傳送給 LLM 的搜尋結果數量。
`message_size` | 否 | 從對話歷程傳送給 LLM 的訊息數量。與搜尋結果數量相同，此值會影響 LLM 接收的詞元總數。預設為 `10`。
`timeout` | 否 | 管線等待遠端模型回應的秒數。預設為 `30`。

若您的 LLM 有詞元上限，請在查詢中設定 `size` 欄位，以限制搜尋回應中的文件數量。RAG 管線會將搜尋結果中的每份文件都傳送給 LLM。
{: .note}

LLM 無法回答在其訓練資料收集之後所發生事件的相關問題。若您將最新資訊加入作為脈絡，LLM 便能產生回應。例如，您可以詢問 LLM 紐約市都會區在 2023 年的人口數。下列請求包含 `match` 查詢與 LLM 問題，並提供 `memory_id`，以便將訊息儲存在記憶中：

```json
GET /my-rag-test-data/_search?search_pipeline=rag-pipeline
{
  "query": {
    "match": {
      "text": "What's the population of NYC metro area in 2023"
    }
  },
  "ext": {
    "generative_qa_parameters": {
      "llm_model": "gpt-4o-mini",
      "llm_question": "What's the population of NYC metro area in 2023",
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "context_size": 5,
      "message_size": 5,
      "timeout": 15
    }
  }
}
```
{% include copy-curl.html %}

由於脈絡中包含一份載有紐約市人口數的文件，LLM 能正確回答問題。回應包含符合的文件與 LLM 的答案：

```json
{
  "took": 1,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.8150723,
    "hits": [
      {
        "_index": "my-rag-test-data",
        "_id": "2",
        "_score": 1.8150723,
        "_source": {
          "text": "Population of the New York City metro area by year:\n2023: 18,937,000, a 0.37% increase from 2022.\n2022: 18,867,000, a 0.23% increase from 2021.\n2021: 18,823,000, a 0.1% increase from 2020.\n2020: 18,804,000, a 0.01% decline from 2019."
        }
      },
      {
        "_index": "my-rag-test-data",
        "_id": "1",
        "_score": 0.32870898,
        "_source": {
          "text": "Abraham Lincoln was born on February 12, 1809, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky. His family later moved to Knob Creek Farm and then to Indiana."
        }
      }
    ]
  },
  "ext": {
    "retrieval_augmented_generation": {
      "answer": "The population of the New York City metro area in 2023 was 18,937,000.",
      "message_id": "x3CecI0BfUsSoeNT9tV9"
    }
  }
}
```

接著，在同一個對話中提出後續問題。請在請求中提供相同的 `memory_id`：

```json
GET /my-rag-test-data/_search?search_pipeline=rag-pipeline
{
  "query": {
    "match": {
      "text": "What was it in 2022"
    }
  },
  "ext": {
    "generative_qa_parameters": {
      "llm_model": "gpt-4o-mini",
      "llm_question": "What was it in 2022",
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "context_size": 5,
      "message_size": 5,
      "timeout": 15
    }
  }
}
```
{% include copy-curl.html %}

LLM 正確辨識出對話主題，並傳回相關的回應：

```json
{
  ...
  "ext": {
    "retrieval_augmented_generation": {
      "answer": "The population of the New York City metro area in 2022 was 18,867,000.",
      "message_id": "p3CvcI0BfUsSoeNTj9iH"
    }
  }
}
```

若要確認兩則訊息皆已加入記憶，請將 `memory_id` 提供給 [Get Message API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/memory-apis/get-message/)：

```json
GET /_plugins/_ml/memory/znCqcI0BfUsSoeNTntd7/messages
```
{% include copy-curl.html %}

回應包含這兩則訊息：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "messages": [
    {
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "message_id": "x3CecI0BfUsSoeNT9tV9",
      "create_time": "2024-02-03T20:33:50.754708446Z",
      "updated_time": "2024-02-03T20:33:50.754708446Z",
      "input": "What's the population of NYC metro area in 2023",
      "prompt_template": "[{\"role\":\"system\",\"content\":\"You are a helpful assistant\"},{\"role\":\"user\",\"content\":\"Generate a concise and informative answer in less than 100 words for the given question\"}]",
      "response": "The population of the New York City metro area in 2023 was 18,937,000.",
      "origin": "retrieval_augmented_generation",
      "additional_info": {
        "metadata": "[\"Population of the New York City metro area by year:\\n2023: 18,937,000, a 0.37% increase from 2022.\\n2022: 18,867,000, a 0.23% increase from 2021.\\n2021: 18,823,000, a 0.1% increase from 2020.\\n2020: 18,804,000, a 0.01% decline from 2019.\",\"Abraham Lincoln was born on February 12, 1809, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky. His family later moved to Knob Creek Farm and then to Indiana.\"]"
      }
    },
    {
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "message_id": "p3CvcI0BfUsSoeNTj9iH",
      "create_time": "2024-02-03T20:36:10.24453505Z",
      "updated_time": "2024-02-03T20:36:10.24453505Z",
      "input": "What was it in 2022",
      "prompt_template": "[{\"role\":\"system\",\"content\":\"You are a helpful assistant\"},{\"role\":\"user\",\"content\":\"Generate a concise and informative answer in less than 100 words for the given question\"}]",
      "response": "The population of the New York City metro area in 2022 was 18,867,000.",
      "origin": "retrieval_augmented_generation",
      "additional_info": {
        "metadata": "[\"Abraham Lincoln was born on February 12, 1809, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky. His family later moved to Knob Creek Farm and then to Indiana.\",\"Population of the New York City metro area by year:\\n2023: 18,937,000, a 0.37% increase from 2022.\\n2022: 18,867,000, a 0.23% increase from 2021.\\n2021: 18,823,000, a 0.1% increase from 2020.\\n2020: 18,804,000, a 0.01% decline from 2019.\"]"
      }
    }
  ]
}
```
</details>

若要一次建立連接器、模型和搜尋管線，您可以使用[對話式搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#conversational-search-using-an-llm)。
{: .tip}

## 後續步驟

- 若要了解如何建置 AI 搜尋應用程式，請參閱[教學]({{site.url}}{{site.baseurl}}/tutorials/)。
- 如需使用特定模型設定對話式搜尋的教學，請參閱[使用 OpenAI 進行對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-openai/)、[使用 Amazon Bedrock 上的 Anthropic Claude 進行對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-claude-bedrock/)及[使用 Ollama 進行對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-ollama/)。
- 如需使用 DeepSeek 模型設定 RAG 的教學，請參閱[使用 DeepSeek Chat API 進行 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-chat/)、[使用 Amazon Bedrock 上的 DeepSeek-R1 進行 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-r1-bedrock/)及[在 Amazon SageMaker 中使用 DeepSeek-R1 進行 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-r1-sagemaker/)。
