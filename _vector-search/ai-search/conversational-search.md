---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搭配 RAG 的對話式搜尋"
parent: AI search
has_children: false
nav_order: 70
redirect_from:
  - /ml-commons-plugin/conversational-search/
  - /search-plugins/conversational-search/
---

# 搭配 RAG 的對話式搜尋

對話式搜尋可讓您以自然語言提問，並透過追問來精煉答案。因此，這段對話會成為您與大型語言模型 (LLM) 之間的對談。為了做到這一點，模型不能個別回答每個問題，而必須記住整段對話的脈絡。

對話式搜尋由下列元件實作：

- [對話歷程](#conversation-history)：讓 LLM 記住目前對話的脈絡，並理解後續追問。
- [檢索增強生成 (RAG)](#rag)：讓 LLM 以專有或最新資訊補充其靜態知識庫。

## 對話歷程

對話歷程由類似 CRUD 的簡易 API 組成，包含兩項資源：_memories_ 與 _messages_。目前對話的所有訊息都儲存在同一個對話 _memory_ 中。_message_ 代表一組問答配對：人類輸入的問題與 AI 的答案。訊息無法單獨存在；必須加入某個記憶。

## RAG

RAG 會從索引與歷程擷取資料，並將所有資訊作為脈絡傳送給 LLM。LLM 接著以動態擷取的資料補充其靜態知識庫。在 OpenSearch 中，RAG 是透過包含 [檢索增強生成處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/rag-processor/) 的搜尋管線實作。此處理器會攔截 OpenSearch 查詢結果，從對話記憶擷取對話中先前的訊息，並將提示傳送給 LLM。處理器收到 LLM 的回應後，會將回應儲存到對話記憶，並同時傳回原始的 OpenSearch 查詢結果與 LLM 回應。

RAG 技術支援 OpenAI、Amazon Bedrock 與 Cohere 模型。若要使用其他模型，請設定 `llm_response_field` 參數。如需詳細資訊，請參閱 [步驟 6：使用管線進行 RAG](#step-6-use-the-pipeline-for-rag)。
{: .note}

啟用 Security 外掛程式後，所有記憶都處於 `private` 安全性模式。只有建立該記憶的使用者可以與其互動。任何使用者都無法查看其他使用者的記憶。
{: .note}

## 先決條件

若要開始使用對話式搜尋，請啟用對話記憶與 RAG 管線功能：

```json
PUT /_cluster/settings
{
  "persistent": {
    "plugins.ml_commons.memory_feature_enabled": true,
    "plugins.ml_commons.rag_pipeline_feature_enabled": true
  }
}
```
{% include copy-curl.html %}

## 設定對話式搜尋

若要設定對話式搜尋，請依照下列步驟操作：

1. [為模型建立連接器](#step-1-create-a-connector-for-a-model)。
1. [註冊並部署模型](#step-2-register-and-deploy-the-model)。
1. [建立搜尋管線](#step-3-create-a-search-pipeline)。
1. [將 RAG 資料匯入索引](#step-4-ingest-rag-data-into-an-index)。
1. [建立對話記憶](#step-5-create-a-conversation-memory)。
1. [使用管線進行 RAG](#step-6-use-the-pipeline-for-rag)。

### 步驟 1：為模型建立連接器

RAG 需要 LLM 才能運作。若要連線到 LLM，請建立 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。下列請求會為 OpenAI gpt-4o-mini 模型建立連接器：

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
      "request_body": """{ "model": "${parameters.model}", "messages": ${parameters.messages}, "temperature": ${parameters.temperature} }"""
    }
  ]
}
```
{% include copy-curl.html %}

OpenSearch 會回應此連接器的連接器 ID：

```json
{
  "connector_id": "u3DEbI0BfUsSoeNTti-1"
}
```

如需連線到其他服務與模型的範例請求，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
{: .tip}

### 步驟 2：註冊並部署模型

請註冊您在上一個步驟中已建立連接器的 LLM。若要向 OpenSearch 註冊模型，請提供上一個步驟傳回的 `connector_id`：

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

回應中的 `state` 會變成 `COMPLETED`：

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

OpenSearch 會確認模型已部署：

```json
{
  "task_id": "cnDObI0BfUsSoeNTDzGd",
  "task_type": "DEPLOY_MODEL",
  "status": "COMPLETED"
}
```

### 步驟 3：建立搜尋管線

接著，建立包含 `retrieval_augmented_generation` 處理器的搜尋管線：

```json
PUT /_search/pipeline/rag_pipeline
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

如需處理器欄位的相關資訊，請參閱 [檢索增強生成處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/rag-processor/)。

### 步驟 4：將 RAG 資料匯入索引

RAG 會以一些補充資料增強 LLM 的知識。

首先，建立用來儲存此資料的索引，並將預設搜尋管線設為上一個步驟所建立的管線：

```json
PUT /my_rag_test_data
{
  "settings": {
    "index.search.default_pipeline" : "rag_pipeline"
  },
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
{"index": {"_index": "my_rag_test_data", "_id": "1"}}
{"text": "Abraham Lincoln was born on February 12, 1809, the second child of Thomas Lincoln and Nancy Hanks Lincoln, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky.[2] He was a descendant of Samuel Lincoln, an Englishman who migrated from Hingham, Norfolk, to its namesake, Hingham, Massachusetts, in 1638. The family then migrated west, passing through New Jersey, Pennsylvania, and Virginia.[3] Lincoln was also a descendant of the Harrison family of Virginia; his paternal grandfather and namesake, Captain Abraham Lincoln and wife Bathsheba (née Herring) moved the family from Virginia to Jefferson County, Kentucky.[b] The captain was killed in an Indian raid in 1786.[5] His children, including eight-year-old Thomas, Abraham's father, witnessed the attack.[6][c] Thomas then worked at odd jobs in Kentucky and Tennessee before the family settled in Hardin County, Kentucky, in the early 1800s."}
{"index": {"_index": "my_rag_test_data", "_id": "2"}}
{"text": "Chart and table of population level and growth rate for the New York City metro area from 1950 to 2023. United Nations population projections are also included through the year 2035.\\nThe current metro area population of New York City in 2023 is 18,937,000, a 0.37% increase from 2022.\\nThe metro area population of New York City in 2022 was 18,867,000, a 0.23% increase from 2021.\\nThe metro area population of New York City in 2021 was 18,823,000, a 0.1% increase from 2020.\\nThe metro area population of New York City in 2020 was 18,804,000, a 0.01% decline from 2019."}
```
{% include copy-curl.html %}

## RAG 管線

RAG 是一種技術，會從索引擷取文件，將文件傳入 seq2seq 模型（例如 LLM），再以脈絡中動態擷取的資料補充 LLM 的靜態資訊。

RAG 技術支援 OpenAI、Amazon Bedrock 和 Cohere 模型。若要使用其他模型，請設定 `llm_response_field` 參數。如需詳細資訊，請參閱[步驟 6：使用管線進行 RAG](#step-6-use-the-pipeline-for-rag)。
{: .note}

設定 Cohere Command 模型以啟用 RAG 時，必須使用後處理函式來轉換模型輸出。如需詳細資訊，請參閱[使用 Cohere Command 的對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-cohere/)。

### 步驟 5：建立對話記憶

您需要建立對話記憶，以儲存對話中的所有訊息。為了讓記憶易於識別，請在選用的 `name` 欄位中為記憶提供名稱，如下列範例所示。由於 `name` 參數無法更新，這是您為對話命名的唯一機會。

```json
POST /_plugins/_ml/memory/
{
  "name": "Conversation about NYC population"
}
```
{% include copy-curl.html %}

OpenSearch 會回應新建立記憶的記憶 ID：

```json
{
  "memory_id": "znCqcI0BfUsSoeNTntd7"
}
```

您將使用 `memory_id` 將訊息新增至記憶。 


### 步驟 6：使用管線進行 RAG

若要使用 RAG 管線，請將查詢傳送至 OpenSearch，並在 `ext.generative_qa_parameters` 物件中提供其他參數。

`generative_qa_parameters` 物件支援下列參數。

參數 | 必要 | 說明
:--- | :--- | :---
`llm_question` | 條件式 | LLM 必須回答的問題。若未提供 `llm_messages`，則此參數為必要。
`llm_model` | 否 | 當您想使用不同的模型時（例如使用 `gpt-4o` 而非 `gpt-4o-mini`），覆寫連線中設定的原始模型。若在建立管線時未設定預設模型，則此選項為必要。值的前置詞決定處理器使用的請求與回應格式：Amazon Bedrock 模型使用 `bedrock/`、Amazon Bedrock Converse API 使用 `bedrock-converse/`、Cohere 模型使用 `cohere/`，OpenAI 模型則不加前置詞。
`llm_response_field` | 否 | 模型回應中包含 LLM 答案的頂層欄位名稱。若模型的請求與回應格式不在 `llm_model` 前置詞涵蓋範圍內，請使用此參數。設定此參數後，處理器會忽略 `llm_model` 前置詞，並將提示以單一字串放入 `inputs` 連接器參數，因此連接器請求本文必須參考 `${parameters.inputs}`。
`llm_messages` | 條件式 | 在搜尋結果與對話歷程之後傳送給 LLM 的訊息陣列。每則訊息都是包含 `role` 與 `content` 陣列的物件。每個 `content` 元素包含下列其中一種物件：`text`（字串）、`image`（包含 `format` 以及 `data` 或 `url` 其中之一的物件），或 `document`（包含 `format`、`name` 與 `data` 的物件）。僅支援 OpenAI 模型，以及使用 Amazon Bedrock Converse API（`bedrock-converse/` 前置詞）的模型。若未提供 `llm_question`，則此參數為必要。
`system_prompt` | 否 | 針對此請求傳送給 LLM 的系統提示。會覆寫處理器中設定的 `system_prompt`。
`user_instructions` | 否 | 針對此請求傳送給 LLM 的使用者指示。會覆寫處理器中設定的 `user_instructions`。
`memory_id` | 否 | 若您提供 `memory_id`，管線會擷取指定記憶中最近的 10 則訊息，並將其加入 LLM 提示。若您未指定 `memory_id`，則不會將先前的脈絡加入 LLM 提示。 
`context_size` | 否 | 傳送給 LLM 的搜尋結果數量。這通常是為了符合詞元大小限制，而該限制會因模型而異。或者，您也可以使用 Search API 中的 `size` 參數，控制傳送給 LLM 的搜尋結果數量。
`message_size` | 否 | 傳送給 LLM 的訊息數量。與搜尋結果數量類似，這會影響 LLM 收到的詞元總數。若未設定，管線會使用預設訊息大小 `10`。
`timeout` | 否 | 管線透過連接器等待遠端模型回應的秒數。預設為 `30`。

若您的 LLM 設有詞元限制，請在 OpenSearch 查詢中設定 `size` 欄位，以限制搜尋回應所使用的文件數量。否則，RAG 管線會將搜尋結果中的每份文件都傳送給 LLM。
{: .note}

如果您向 LLM 詢問關於現在的問題，它無法提供答案，因為它是以幾年前的資料訓練而成。不過，如果您將目前資訊加入為脈絡，LLM 就能產生回應。例如，您可以詢問 LLM 2023 年紐約市都會區的人口。您將建構一個包含 OpenSearch match 查詢與 LLM 查詢的查詢。請提供 `memory_id`，以便將訊息儲存在適當的記憶物件中：

```json
GET /my_rag_test_data/_search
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

由於脈絡包含一份載有紐約市人口資訊的文件，LLM 得以正確回答問題（不過它加入了「projected」一詞，因為它是以先前年份的資料訓練而成）。回應包含來自補充 RAG 資料的相符文件，以及 LLM 的回應：

<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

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
    "max_score": 5.781642,
    "hits": [
      {
        "_index": "my_rag_test_data",
        "_id": "2",
        "_score": 5.781642,
        "_source": {
          "text": """Chart and table of population level and growth rate for the New York City metro area from 1950 to 2023. United Nations population projections are also included through the year 2035.\nThe current metro area population of New York City in 2023 is 18,937,000, a 0.37% increase from 2022.\nThe metro area population of New York City in 2022 was 18,867,000, a 0.23% increase from 2021.\nThe metro area population of New York City in 2021 was 18,823,000, a 0.1% increase from 2020.\nThe metro area population of New York City in 2020 was 18,804,000, a 0.01% decline from 2019."""
        }
      },
      {
        "_index": "my_rag_test_data",
        "_id": "1",
        "_score": 0.9782871,
        "_source": {
          "text": "Abraham Lincoln was born on February 12, 1809, the second child of Thomas Lincoln and Nancy Hanks Lincoln, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky.[2] He was a descendant of Samuel Lincoln, an Englishman who migrated from Hingham, Norfolk, to its namesake, Hingham, Massachusetts, in 1638. The family then migrated west, passing through New Jersey, Pennsylvania, and Virginia.[3] Lincoln was also a descendant of the Harrison family of Virginia; his paternal grandfather and namesake, Captain Abraham Lincoln and wife Bathsheba (née Herring) moved the family from Virginia to Jefferson County, Kentucky.[b] The captain was killed in an Indian raid in 1786.[5] His children, including eight-year-old Thomas, Abraham's father, witnessed the attack.[6][c] Thomas then worked at odd jobs in Kentucky and Tennessee before the family settled in Hardin County, Kentucky, in the early 1800s."
        }
      }
    ]
  },
  "ext": {
    "retrieval_augmented_generation": {
      "answer": "The population of the New York City metro area in 2023 is projected to be 18,937,000.",
      "message_id": "x3CecI0BfUsSoeNT9tV9"
    }
  }
}
```
</details>

現在，您將在同一段對話中向 LLM 提出後續問題。同樣地，請在請求中提供 `memory_id`： 

```json
GET /my_rag_test_data/_search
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

LLM 正確識別對話主題，並傳回相關的回應：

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

若要驗證兩則訊息都已加入記憶，請將 `memory_ID` 提供給 Get Messages API：

```json
GET /_plugins/_ml/memory/znCqcI0BfUsSoeNTntd7/messages
```

回應包含這兩則訊息：

<details open markdown="block">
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
      "input": "What's the population of NYC metro area in 2023",
      "prompt_template": """[{"role":"system","content":"You are a helpful assistant"},{"role":"user","content":"Generate a concise and informative answer in less than 100 words for the given question"}]""",
      "response": "The population of the New York City metro area in 2023 is projected to be 18,937,000.",
      "origin": "retrieval_augmented_generation",
      "additional_info": {
        "metadata": """["Chart and table of population level and growth rate for the New York City metro area from 1950 to 2023. United Nations population projections are also included through the year 2035.\\nThe current metro area population of New York City in 2023 is 18,937,000, a 0.37% increase from 2022.\\nThe metro area population of New York City in 2022 was 18,867,000, a 0.23% increase from 2021.\\nThe metro area population of New York City in 2021 was 18,823,000, a 0.1% increase from 2020.\\nThe metro area population of New York City in 2020 was 18,804,000, a 0.01% decline from 2019.","Abraham Lincoln was born on February 12, 1809, the second child of Thomas Lincoln and Nancy Hanks Lincoln, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky.[2] He was a descendant of Samuel Lincoln, an Englishman who migrated from Hingham, Norfolk, to its namesake, Hingham, Massachusetts, in 1638. The family then migrated west, passing through New Jersey, Pennsylvania, and Virginia.[3] Lincoln was also a descendant of the Harrison family of Virginia; his paternal grandfather and namesake, Captain Abraham Lincoln and wife Bathsheba (née Herring) moved the family from Virginia to Jefferson County, Kentucky.[b] The captain was killed in an Indian raid in 1786.[5] His children, including eight-year-old Thomas, Abraham's father, witnessed the attack.[6][c] Thomas then worked at odd jobs in Kentucky and Tennessee before the family settled in Hardin County, Kentucky, in the early 1800s."]"""
      }
    },
    {
      "memory_id": "znCqcI0BfUsSoeNTntd7",
      "message_id": "p3CvcI0BfUsSoeNTj9iH",
      "create_time": "2024-02-03T20:36:10.24453505Z",
      "input": "What was it in 2022",
      "prompt_template": """[{"role":"system","content":"You are a helpful assistant"},{"role":"user","content":"Generate a concise and informative answer in less than 100 words for the given question"}]""",
      "response": "The population of the New York City metro area in 2022 was 18,867,000.",
      "origin": "retrieval_augmented_generation",
      "additional_info": {
        "metadata": """["Chart and table of population level and growth rate for the New York City metro area from 1950 to 2023. United Nations population projections are also included through the year 2035.\\nThe current metro area population of New York City in 2023 is 18,937,000, a 0.37% increase from 2022.\\nThe metro area population of New York City in 2022 was 18,867,000, a 0.23% increase from 2021.\\nThe metro area population of New York City in 2021 was 18,823,000, a 0.1% increase from 2020.\\nThe metro area population of New York City in 2020 was 18,804,000, a 0.01% decline from 2019.","Abraham Lincoln was born on February 12, 1809, the second child of Thomas Lincoln and Nancy Hanks Lincoln, in a log cabin on Sinking Spring Farm near Hodgenville, Kentucky.[2] He was a descendant of Samuel Lincoln, an Englishman who migrated from Hingham, Norfolk, to its namesake, Hingham, Massachusetts, in 1638. The family then migrated west, passing through New Jersey, Pennsylvania, and Virginia.[3] Lincoln was also a descendant of the Harrison family of Virginia; his paternal grandfather and namesake, Captain Abraham Lincoln and wife Bathsheba (née Herring) moved the family from Virginia to Jefferson County, Kentucky.[b] The captain was killed in an Indian raid in 1786.[5] His children, including eight-year-old Thomas, Abraham's father, witnessed the attack.[6][c] Thomas then worked at odd jobs in Kentucky and Tennessee before the family settled in Hardin County, Kentucky, in the early 1800s."]"""
      }
    }
  ]
}
```
</details>

若要在一個步驟中建立連接器、模型與搜尋管線，您可以使用[對話式搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#conversational-search-using-an-llm)。
{: .tip}

## 後續步驟

- 探索我們的[教學]({{site.url}}{{site.baseurl}}/vector-search/tutorials/)，了解如何建置 AI 搜尋應用程式。
- 若要查看使用特定模型設定對話式搜尋的教學，請參閱[使用 OpenAI 的對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-openai/)、[在 Amazon Bedrock 上使用 Anthropic Claude 的對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-claude-bedrock/)，以及[使用 Ollama 的對話式搜尋]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/conversational-search-ollama/)。
- 若要查看使用 DeepSeek 模型設定 RAG 的教學，請參閱[使用 DeepSeek Chat API 的 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-chat/)、[在 Amazon Bedrock 上使用 DeepSeek-R1 的 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-r1-bedrock/)，以及[在 Amazon SageMaker 中使用 DeepSeek-R1 的 RAG]({{site.url}}{{site.baseurl}}/tutorials/gen-ai/rag/rag-deepseek-r1-sagemaker/)。
