---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用 Amazon Nova Multimodal Embeddings 進行多模態搜尋"
parent: Semantic search
grand_parent: Vector search
nav_order: 96
---

# 使用 Amazon Nova Multimodal Embeddings 進行多模態搜尋

本教學說明如何使用 Amazon Bedrock 上的 [Amazon Nova Multimodal Embeddings 模型](https://docs.aws.amazon.com/nova/latest/nova2-userguide/embeddings.html)（`amazon.nova-2-multimodal-embeddings-v1:0`）搜尋文字、影像、影片和音訊。此模型會將所有這些內容類型嵌入到單一語意空間中，因此您可以跨模態搜尋，例如使用文字描述尋找影片。您也可以選擇將搜尋結果作為檢索增強生成 (RAG) 的脈絡。如需多模態搜尋的詳細資訊，請參閱[多模態搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/multimodal-search/)。

您可以為每種模態使用個別的連接器，或使用單一的統一連接器來產生嵌入。步驟 1--7 使用個別模態連接器。若要使用統一連接器，請參閱[使用統一連接器](#using-the-unified-connector)。

在本教學中，您將使用下列 OpenSearch 元件：
- [文字嵌入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/text-embedding/)
- [Neural 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)
- [檢索增強生成處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/rag-processor/)（選用）

本教學中的步驟使用自行管理的 OpenSearch 3.3 或更新版本，並在連接器認證資訊中使用 AWS 存取金鑰。若您使用 OpenSearch Service，請參閱[使用 Amazon OpenSearch Service](#using-amazon-opensearch-service)。
{: .note}

請將開頭為前綴 `your_` 的預留位置替換為您自己的值。
{: .note}

## 使用 Nova Multimodal Embeddings 的注意事項

搭配 OpenSearch 使用 Nova Multimodal Embeddings 時，請注意下列事項：

- 每個 Nova Multimodal Embeddings 請求只接受一種輸入類型，因此每個個別模態連接器都會使用該模態專屬的前置處理函式。
- Nova Multimodal Embeddings 前置處理函式只會使用收到的第一個輸入，因此請為每個欄位使用個別的 `text_embedding` 處理器。`text_image_embedding` 處理器會同時傳送文字和影像：搭配文字模型時，處理器會忽略影像；搭配影像模型時，請求會失敗。
- 在 neural 查詢中，請在 `query_text` 欄位中傳遞 Base64 編碼的影像、影片或音訊。個別模態連接器不支援 `query_image` 欄位。使用統一連接器時，請依照[使用統一連接器](#using-the-unified-connector)中的說明，將媒體包裝在 JSON 中。
- 每個連接器指定一種媒體格式（例如影像為 `jpeg`），模型會拒絕格式不符的輸入。若您的內容使用多種格式，請為每種格式建立一個模型，或在匯入前將媒體轉換為單一格式。
- AWS 建議對您編製索引的內容使用 `GENERIC_INDEX` 嵌入用途，對查詢則使用檢索用途（例如 `VIDEO_RETRIEVAL`）。由於 neural 查詢會使用模型所設定的參數，因此您將在[步驟 2](#step-2-register-query-models) 中註冊個別的查詢模型。
- 本教學中的連接器會呼叫同步的 Nova Multimodal Embeddings API，每個請求最多接受 30 秒的影片或音訊，以及最多 25 MB 的內嵌內容（以 Base64 編碼後的大小計算）。若檔案較長，請在匯入前將其分割，或使用非同步 API。如需詳細資訊，請參閱 [Nova Multimodal Embeddings 請求結構描述](https://docs.aws.amazon.com/nova/latest/userguide/embeddings-schema.html)。

## 步驟 1：註冊嵌入模型

為每種模態註冊一個模型。每個連接器都會將 `embeddingPurpose` 參數設為 `GENERIC_INDEX`，並在請求本文中使用該參數，因此您在下一個步驟中只需變更此參數即可建立查詢模型。設定 `deploy=true` 會在一個步驟中註冊並部署每個模型。

### 步驟 1.1：註冊文字嵌入模型

註冊文字嵌入模型：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings: text",
  "function_name": "remote",
  "description": "Nova text embedding model",
  "connector": {
    "name": "Amazon Bedrock connector: Nova text embedding",
    "description": "Connector to the Amazon Nova Multimodal Embeddings model for text",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": ["float"],
      "embeddingPurpose": "GENERIC_INDEX",
      "truncationMode": "END"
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
        "request_body": "{ \"taskType\": \"SINGLE_EMBEDDING\", \"singleEmbeddingParams\": { \"embeddingPurpose\": \"${parameters.embeddingPurpose}\", \"embeddingDimension\": ${parameters.dimensions}, \"text\": { \"truncationMode\": \"${parameters.truncationMode}\", \"value\": \"${parameters.inputText}\" } } }",
        "pre_process_function": "connector.pre_process.bedrock.nova.text_embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

回應包含模型 ID：

```json
{
  "task_id": "kl5fM6IBZzypD1MT4HdU",
  "status": "CREATED",
  "model_id": "k15fM6IBZzypD1MT4Hej"
}
```

請記下 `model_id`，因為您將在後續步驟中使用它。若回應未包含 `model_id`，請使用 [Get Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/) 搭配傳回的 `task_id` 來擷取。

測試模型：

```json
POST /_plugins/_ml/models/your_text_model_id/_predict
{
  "parameters": {
    "inputText": "a red bike"
  }
}
```
{% include copy-curl.html %}

回應包含 1,024 維的嵌入：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "sentence_embedding",
          "data_type": "FLOAT32",
          "shape": [1024],
          "data": [
            0.010949663,
            0.04203495,
            -0.034539204,
            ...
          ]
        }
      ],
      "status_code": 200
    }
  ]
}
```

### 步驟 1.2：註冊影像嵌入模型

註冊影像嵌入模型。將 `imageFormat` 設為您影像的格式（`png`、`jpeg`、`gif` 或 `webp`）。對於文件影像（例如掃描頁面），請將 `detailLevel` 設為 `DOCUMENT_IMAGE`：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings: image",
  "function_name": "remote",
  "description": "Nova image embedding model",
  "connector": {
    "name": "Amazon Bedrock connector: Nova image embedding",
    "description": "Connector to the Amazon Nova Multimodal Embeddings model for images",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": ["float"],
      "embeddingPurpose": "GENERIC_INDEX",
      "imageFormat": "jpeg",
      "detailLevel": "STANDARD_IMAGE"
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
        "request_body": "{ \"taskType\": \"SINGLE_EMBEDDING\", \"singleEmbeddingParams\": { \"embeddingPurpose\": \"${parameters.embeddingPurpose}\", \"embeddingDimension\": ${parameters.dimensions}, \"image\": { \"format\": \"${parameters.imageFormat}\", \"detailLevel\": \"${parameters.detailLevel}\", \"source\": { \"bytes\": \"${parameters.inputImage}\" } } } }",
        "pre_process_function": "connector.pre_process.bedrock.nova.image_embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

若要測試模型，請提供 Base64 編碼的影像：

```json
POST /_plugins/_ml/models/your_image_model_id/_predict
{
  "parameters": {
    "inputImage": "/9j/4AAQSkZJRgABAQAAAQABAAD..."
  }
}
```
{% include copy-curl.html %}

### 步驟 1.3：註冊影片嵌入模型

註冊影片嵌入模型。`AUDIO_VIDEO_COMBINED` 嵌入模式會產生單一嵌入，同時代表影片的視覺與音訊內容：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings: video",
  "function_name": "remote",
  "description": "Nova video embedding model",
  "connector": {
    "name": "Amazon Bedrock connector: Nova video embedding",
    "description": "Connector to the Amazon Nova Multimodal Embeddings model for video",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": ["float"],
      "embeddingPurpose": "GENERIC_INDEX",
      "videoFormat": "mp4",
      "embeddingMode": "AUDIO_VIDEO_COMBINED"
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
        "request_body": "{ \"taskType\": \"SINGLE_EMBEDDING\", \"singleEmbeddingParams\": { \"embeddingPurpose\": \"${parameters.embeddingPurpose}\", \"embeddingDimension\": ${parameters.dimensions}, \"video\": { \"format\": \"${parameters.videoFormat}\", \"embeddingMode\": \"${parameters.embeddingMode}\", \"source\": { \"bytes\": \"${parameters.inputVideo}\" } } } }",
        "pre_process_function": "connector.pre_process.bedrock.nova.video_embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

若要測試模型，請提供 Base64 編碼的影片：

```json
POST /_plugins/_ml/models/your_video_model_id/_predict
{
  "parameters": {
    "inputVideo": "AAAAHGZ0eXBtcDQy..."
  }
}
```
{% include copy-curl.html %}

### 步驟 1.4：註冊音訊嵌入模型

註冊音訊嵌入模型：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings: audio",
  "function_name": "remote",
  "description": "Nova audio embedding model",
  "connector": {
    "name": "Amazon Bedrock connector: Nova audio embedding",
    "description": "Connector to the Amazon Nova Multimodal Embeddings model for audio",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": ["float"],
      "embeddingPurpose": "GENERIC_INDEX",
      "audioFormat": "mp3"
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
        "request_body": "{ \"taskType\": \"SINGLE_EMBEDDING\", \"singleEmbeddingParams\": { \"embeddingPurpose\": \"${parameters.embeddingPurpose}\", \"embeddingDimension\": ${parameters.dimensions}, \"audio\": { \"format\": \"${parameters.audioFormat}\", \"source\": { \"bytes\": \"${parameters.inputAudio}\" } } } }",
        "pre_process_function": "connector.pre_process.bedrock.nova.audio_embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

若要測試模型，請提供 Base64 編碼的音訊檔案：

```json
POST /_plugins/_ml/models/your_audio_model_id/_predict
{
  "parameters": {
    "inputAudio": "//vQZAAG9qVou9GP..."
  }
}
```
{% include copy-curl.html %}

## 步驟 2：註冊查詢模型

針對您打算搜尋的每一種查詢類型與向量欄位組合，各註冊一個查詢模型。每個查詢模型都使用與其所依據之嵌入模型相同的請求，但 `name` 與 `embeddingPurpose` 不同。本教學使用下列查詢模型。

模型 ID | 依據的模型 | `embeddingPurpose` | 搜尋對象
:--- | :--- | :--- | :---
`your_text_query_model_id` | 文字嵌入模型 | `TEXT_RETRIEVAL` | 使用文字查詢搜尋文字嵌入
`your_image_query_model_id` | 圖片嵌入模型 | `IMAGE_RETRIEVAL` | 使用圖片查詢搜尋圖片嵌入
`your_text_to_image_query_model_id` | 文字嵌入模型 | `IMAGE_RETRIEVAL` | 使用文字查詢搜尋圖片嵌入
`your_text_to_video_query_model_id` | 文字嵌入模型 | `VIDEO_RETRIEVAL` | 使用文字查詢搜尋影片嵌入

例如，下列請求會註冊文字到影片的查詢模型：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings: text-to-video query",
  "function_name": "remote",
  "description": "Nova text embedding model for queries that search video embeddings",
  "connector": {
    "name": "Amazon Bedrock connector: Nova text-to-video query embedding",
    "description": "Connector to the Amazon Nova Multimodal Embeddings model for text queries that search videos",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": ["float"],
      "embeddingPurpose": "VIDEO_RETRIEVAL",
      "truncationMode": "END"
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
        "request_body": "{ \"taskType\": \"SINGLE_EMBEDDING\", \"singleEmbeddingParams\": { \"embeddingPurpose\": \"${parameters.embeddingPurpose}\", \"embeddingDimension\": ${parameters.dimensions}, \"text\": { \"truncationMode\": \"${parameters.truncationMode}\", \"value\": \"${parameters.inputText}\" } } }",
        "pre_process_function": "connector.pre_process.bedrock.nova.text_embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

## 步驟 3：建立資料匯入管線

建立一個為每種模態產生嵌入的資料匯入管線。每個 `text_embedding` 處理器會將一個欄位傳送至對應的模型，並將結果儲存在向量欄位中。處理器會略過不含其欄位的文件。最後的 `remove` 處理器會刪除 Base64 編碼的媒體，使其不會儲存在索引中：

```json
PUT /_ingest/pipeline/nova-multimodal-pipeline
{
  "description": "Generates Nova embeddings for text, images, video, and audio",
  "processors": [
    {
      "text_embedding": {
        "model_id": "your_text_model_id",
        "field_map": {
          "description": "description_embedding"
        }
      }
    },
    {
      "text_embedding": {
        "model_id": "your_image_model_id",
        "field_map": {
          "image": "image_embedding"
        }
      }
    },
    {
      "text_embedding": {
        "model_id": "your_video_model_id",
        "field_map": {
          "video": "video_embedding"
        }
      }
    },
    {
      "text_embedding": {
        "model_id": "your_audio_model_id",
        "field_map": {
          "audio": "audio_embedding"
        }
      }
    },
    {
      "remove": {
        "field": ["image", "video", "audio"],
        "ignore_missing": true
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 4：建立索引

建立一個預設使用資料匯入管線的向量索引。所有模型產生的 1,024 維嵌入都位於相同的語意空間中，因此您可以使用不同模態的查詢來搜尋任何向量欄位：

```json
PUT /nova-multimodal-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nova-multimodal-pipeline"
  },
  "mappings": {
    "properties": {
      "description": { "type": "text" },
      "image": { "type": "binary" },
      "video": { "type": "binary" },
      "audio": { "type": "binary" },
      "description_embedding": { "type": "knn_vector", "dimension": 1024 },
      "image_embedding": { "type": "knn_vector", "dimension": 1024 },
      "video_embedding": { "type": "knn_vector", "dimension": 1024 },
      "audio_embedding": { "type": "knn_vector", "dimension": 1024 }
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 5：匯入資料

匯入包含文字 `description` 欄位，以及 Base64 編碼之 `image`、`video` 或 `audio` 欄位的文件。下列請求會匯入產品圖片、短片和音訊片段。此範例中的 Base64 字串已截斷：

```json
POST /_bulk
{ "index": { "_index": "nova-multimodal-index", "_id": "hat1" } }
{ "description": "Product photo of a hat", "image": "/9j/4AAQSkZJRgABAQAAAQABAAD..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "bike1" } }
{ "description": "Product photo of a bike", "image": "/9j/4AAQSkZJRgABAQAAAQABAAD..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "bike_frame1" } }
{ "description": "Product photo of a bike frame", "image": "/9j/4AAQSkZJRgABAQAAAQABAAD..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "video1" } }
{ "description": "Video of the sea", "video": "AAAAHGZ0eXBtcDQy..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "video2" } }
{ "description": "Video of a conch shell", "video": "AAAAHGZ0eXBtcDQy..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "video3" } }
{ "description": "Video of a running car", "video": "AAAAHGZ0eXBtcDQy..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "video4" } }
{ "description": "Video of a police car", "video": "AAAAHGZ0eXBtcDQy..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "audio1" } }
{ "description": "Audio clip of a guitar", "audio": "//vQZAAG9qVou9GP..." }
{ "index": { "_index": "nova-multimodal-index", "_id": "audio2" } }
{ "description": "Audio clip of a vehicle", "audio": "//vUZAAABjVFQJ1j..." }
```
{% include copy-curl.html %}

Base64 編碼的影片和音訊可能會使大量請求變得很大。請確保每個大量請求都不超過叢集的 HTTP 請求大小上限（`http.max_content_length`），並以較小的批次匯入大型檔案。
{: .tip}

## 步驟 6：搜尋索引

使用 [neural 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)，並搭配與查詢類型相符的查詢模型，以及您要搜尋的向量欄位。若要使用圖片、影片或音訊檔案進行搜尋，請在 `query_text` 欄位中傳入 Base64 編碼的檔案。

### 使用文字搜尋影片

下列請求會使用文字描述來搜尋影片嵌入。`video_embedding` 欄位只包含影片嵌入，因此排名僅反映影片內容。回應中包含 `description` 欄位，用於識別每個結果：

```json
GET /nova-multimodal-index/_search
{
  "size": 3,
  "_source": ["description"],
  "query": {
    "neural": {
      "video_embedding": {
        "query_text": "emergency vehicle",
        "model_id": "your_text_to_video_query_model_id",
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的影片：

```json
{
  "took": 393,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 0.406824,
    "hits": [
      {
        "_index": "nova-multimodal-index",
        "_id": "video4",
        "_score": 0.406824,
        "_source": {
          "description": "Video of a police car"
        }
      },
      {
        "_index": "nova-multimodal-index",
        "_id": "video3",
        "_score": 0.37978896,
        "_source": {
          "description": "Video of a running car"
        }
      },
      {
        "_index": "nova-multimodal-index",
        "_id": "video1",
        "_score": 0.33471328,
        "_source": {
          "description": "Video of the sea"
        }
      }
    ]
  }
}
```

### 使用圖片搜尋圖片

下列請求會使用 Base64 編碼的圖片來搜尋圖片嵌入：

```json
GET /nova-multimodal-index/_search
{
  "size": 3,
  "_source": ["description"],
  "query": {
    "neural": {
      "image_embedding": {
        "query_text": "/9j/4AAQSkZJRgABAQAAAQABAAD...",
        "model_id": "your_image_query_model_id",
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

### 搜尋多種模態

若要在一個請求中搜尋多個向量欄位，請在 `bool` 查詢中組合多個 neural 查詢。下列請求會使用文字「bike」搜尋描述、圖片和影片：

```json
GET /nova-multimodal-index/_search
{
  "size": 5,
  "_source": ["description"],
  "query": {
    "bool": {
      "should": [
        {
          "neural": {
            "description_embedding": {
              "query_text": "bike",
              "model_id": "your_text_query_model_id",
              "k": 5
            }
          }
        },
        {
          "neural": {
            "image_embedding": {
              "query_text": "bike",
              "model_id": "your_text_to_image_query_model_id",
              "k": 5
            }
          }
        },
        {
          "neural": {
            "video_embedding": {
              "query_text": "bike",
              "model_id": "your_text_to_video_query_model_id",
              "k": 5
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 7（選用）：使用 RAG 產生答案

您可以將搜尋結果作為大型語言模型 (LLM) 的脈絡。在此步驟中，您將透過 [Converse API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) 使用 Amazon Bedrock 上的 Anthropic Claude Haiku 4.5。

### 步驟 7.1：註冊 LLM

註冊 LLM：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Anthropic Claude Haiku 4.5 on Amazon Bedrock",
  "function_name": "remote",
  "description": "LLM for multimodal RAG",
  "connector": {
    "name": "Amazon Bedrock Converse connector: Claude Haiku 4.5",
    "description": "Connector to Anthropic Claude Haiku 4.5 through the Amazon Bedrock Converse API",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "us.anthropic.claude-haiku-4-5-20251001-v1:0"
    },
    "actions": [
      {
        "action_type": "predict",
        "method": "POST",
        "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/converse",
        "headers": {
          "content-type": "application/json"
        },
        "request_body": "{ \"messages\": ${parameters.messages} }"
      }
    ]
  }
}
```
{% include copy-curl.html %}

`us.anthropic.claude-haiku-4-5-20251001-v1:0` 模型 ID 是適用於美國區域的跨區域推論設定檔。如果您的區域位於美國以外，請使用與您所在地理區域對應的推論設定檔。
{: .note}

### 步驟 7.2：建立搜尋管線

建立包含 `retrieval_augmented_generation` 處理器的搜尋管線。此處理器會將 `context_field_list` 中列出的欄位作為脈絡傳送給 LLM。由於資料匯入管線會移除媒體，請使用文字欄位（例如描述或逐字稿）作為脈絡：

```json
PUT /_search/pipeline/nova-rag-pipeline
{
  "response_processors": [
    {
      "retrieval_augmented_generation": {
        "tag": "nova_multimodal_rag",
        "description": "Multimodal RAG pipeline",
        "model_id": "your_llm_model_id",
        "context_field_list": ["description"],
        "user_instructions": "Answer the question using only the provided context, which describes images, videos, and audio clips."
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 步驟 7.3：搜尋並產生答案

搭配此搜尋管線傳送 neural 查詢，並在 `generative_qa_parameters` 中提供問題。`llm_model` 中的 `bedrock-converse/` 前綴指定處理器要將請求格式化為適用於 Converse API 的格式：

```json
GET /nova-multimodal-index/_search?search_pipeline=nova-rag-pipeline
{
  "size": 3,
  "_source": ["description"],
  "query": {
    "neural": {
      "video_embedding": {
        "query_text": "emergency vehicle",
        "model_id": "your_text_to_video_query_model_id",
        "k": 3
      }
    }
  },
  "ext": {
    "generative_qa_parameters": {
      "llm_model": "bedrock-converse/us.anthropic.claude-haiku-4-5-20251001-v1:0",
      "llm_question": "Which video shows an emergency vehicle?",
      "context_size": 3,
      "timeout": 30
    }
  }
}
```
{% include copy-curl.html %}

回應包含搜尋結果，以及位於 `ext.retrieval_augmented_generation.answer` 中的產生答案：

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
      "value": 3,
      "relation": "eq"
    },
    "max_score": 0.406824,
    "hits": [
      {
        "_index": "nova-multimodal-index",
        "_id": "video4",
        "_score": 0.406824,
        "_source": {
          "description": "Video of a police car"
        }
      },
      {
        "_index": "nova-multimodal-index",
        "_id": "video3",
        "_score": 0.37978896,
        "_source": {
          "description": "Video of a running car"
        }
      },
      {
        "_index": "nova-multimodal-index",
        "_id": "video1",
        "_score": 0.33471328,
        "_source": {
          "description": "Video of the sea"
        }
      }
    ]
  },
  "ext": {
    "retrieval_augmented_generation": {
      "answer": "Based on the provided context, **Search Result 1** shows an emergency vehicle, as it is described as a \"Video of a police car.\" A police car is an emergency vehicle."
    }
  }
}
```

## 使用統一連接器
**3.5 版新增**
{: .label .label-purple }

您可以針對所有內容類型使用單一的統一連接器。統一連接器使用 `connector.pre_process.bedrock.nova.embedding` 前置處理函式，此函式會根據輸入值中的 JSON 包裝（例如 `{"image": "<Base64-encoded image>"}`）判斷內容類型。此函式會將任何未以 JSON 包裝的值（包括原始 Base64 字串）視為文字。

使用統一連接器時，請注意下列事項：

- 無論是匯入文件或進行搜尋，都必須以 JSON 包裝影像、影片和音訊。如果您傳送原始 Base64 編碼的媒體，模型會將其視為文字接收，並因長度過長而拒絕。
- 連接器仍會為每種模態指定一種格式（例如 `imageFormat` 參數），因此同一模態的所有檔案都必須使用相同的格式。
- [Nova Multimodal Embeddings 連接器藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_nova_multimodal_model_blueprint.md)會在請求本文中將嵌入用途設為 `GENERIC_INDEX`。[步驟 1](#step-1-register-a-unified-embedding-model) 中的請求則在 `embeddingPurpose` 參數中設定嵌入用途，讓您只需變更此參數即可建立查詢模型。

若要使用統一連接器，請依照下列步驟進行。這些步驟會取代本教學前面針對各模態的步驟。

### 步驟 1：註冊統一嵌入模型

註冊用於編製索引的統一模型：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "Amazon Nova Multimodal Embeddings - unified",
  "function_name": "remote",
  "description": "Nova unified embedding model for indexing",
  "connector": {
    "name": "Amazon Bedrock connector: Nova unified embedding",
    "description": "Unified connector to the Amazon Nova Multimodal Embeddings model for all content types",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
      "access_key": "your_aws_access_key",
      "secret_key": "your_aws_secret_key",
      "session_token": "your_aws_session_token"
    },
    "parameters": {
      "region": "your_aws_region",
      "service_name": "bedrock",
      "model": "amazon.nova-2-multimodal-embeddings-v1:0",
      "input_docs_processed_step_size": 1,
      "dimensions": 1024,
      "normalize": true,
      "embeddingTypes": [
        "float"
      ],
      "truncationMode": "END",
      "imageFormat": "jpeg",
      "detailLevel": "STANDARD_IMAGE",
      "videoFormat": "mp4",
      "embeddingMode": "AUDIO_VIDEO_COMBINED",
      "audioFormat": "mp3",
      "embeddingPurpose": "GENERIC_INDEX"
    },
    "actions": [
      {
        "action_type": "predict",
        "method": "POST",
        "headers": {
          "content-type": "application/json",
          "x-amz-content-sha256": "required"
        },
        "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/invoke",
        "request_body": "{\n  \"taskType\": \"SINGLE_EMBEDDING\",\n  \"singleEmbeddingParams\": {\n    \"embeddingPurpose\": \"${parameters.embeddingPurpose}\",\n    \"embeddingDimension\": ${parameters.dimensions},\n    \"text\": {\n      \"truncationMode\": \"${parameters.truncationMode:-null}\",\n      \"value\": \"${parameters.text:-null}\"\n    },\n    \"image\": {\n      \"detailLevel\": \"${parameters.detailLevel:-null}\",\n      \"format\": \"${parameters.imageFormat:-null}\",\n      \"source\": {\n        \"bytes\": \"${parameters.image:-null}\"\n      }\n    },\n    \"video\": {\n      \"format\": \"${parameters.videoFormat:-null}\",\n      \"source\": {\n        \"bytes\": \"${parameters.video:-null}\"\n      },\n      \"embeddingMode\": \"${parameters.embeddingMode:-null}\"\n    },\n    \"audio\": {\n      \"format\": \"${parameters.audioFormat:-null}\",\n      \"source\": {\n        \"bytes\": \"${parameters.audio:-null}\"\n      }\n    }\n  }\n}",
        "pre_process_function": "connector.pre_process.bedrock.nova.embedding",
        "post_process_function": "connector.post_process.bedrock.nova.embedding"
      }
    ]
  }
}
```
{% include copy-curl.html %}

請記下回應中的 `model_id`，因為您會在[步驟 3](#step-3-create-a-unified-ingest-pipeline) 中使用它。

### 步驟 2：註冊統一查詢模型

由於統一模型接受所有內容類型，因此您搜尋的每種內容類型只需要一個查詢模型。例如，使用 `VIDEO_RETRIEVAL` 的模型可以使用文字查詢或影像查詢來搜尋影片嵌入。若要註冊每個查詢模型，請傳送與註冊統一嵌入模型時相同的請求，只變更 `name` 和 `embeddingPurpose` 參數。本節使用下列查詢模型。

模型 ID | `embeddingPurpose` | 搜尋對象
:--- | :--- | :---
`your_unified_image_query_model_id` | `IMAGE_RETRIEVAL` | 影像嵌入
`your_unified_video_query_model_id` | `VIDEO_RETRIEVAL` | 影片嵌入

### 步驟 3：建立統一資料匯入管線

下列管線使用 `script` 處理器，將每個媒體欄位包裝成統一連接器所需的 JSON 格式。接著，管線會使用統一模型為所有欄位產生嵌入，並移除媒體欄位：

```json
PUT /_ingest/pipeline/nova-unified-pipeline
{
  "description": "Generates Nova embeddings for text, images, video, and audio using the unified connector",
  "processors": [
    {
      "script": {
        "description": "Wrap media in the JSON format that the unified connector expects",
        "source": "for (String f : ['image', 'video', 'audio']) { if (ctx[f] != null) { ctx[f] = '{\"' + f + '\": \"' + ctx[f] + '\"}'; } }"
      }
    },
    {
      "text_embedding": {
        "model_id": "your_unified_model_id",
        "field_map": {
          "description": "description_embedding",
          "image": "image_embedding",
          "video": "video_embedding",
          "audio": "audio_embedding"
        }
      }
    },
    {
      "remove": {
        "field": ["image", "video", "audio"],
        "ignore_missing": true
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 步驟 4：建立統一索引

建立使用統一管線的索引。對應與[步驟 4：建立索引](#step-4-create-an-index)中的相同：

```json
PUT /nova-unified-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nova-unified-pipeline"
  },
  "mappings": {
    "properties": {
      "description": { "type": "text" },
      "image": { "type": "binary" },
      "video": { "type": "binary" },
      "audio": { "type": "binary" },
      "description_embedding": { "type": "knn_vector", "dimension": 1024 },
      "image_embedding": { "type": "knn_vector", "dimension": 1024 },
      "video_embedding": { "type": "knn_vector", "dimension": 1024 },
      "audio_embedding": { "type": "knn_vector", "dimension": 1024 }
    }
  }
}
```
{% include copy-curl.html %}

### 步驟 5：將資料匯入統一索引

傳送[步驟 5：匯入資料](#step-5-ingest-data)中的批次請求，並在每一行動作行中將 `nova-multimodal-index` 取代為 `nova-unified-index`。這些文件包含原始的 Base64 編碼媒體。`script` 處理器會在 `text_embedding` 處理器執行之前，先將媒體包裝成 JSON。

### 步驟 6：搜尋統一索引

以純字串傳遞文字查詢。下列請求使用文字描述搜尋影片嵌入：

```json
GET /nova-unified-index/_search
{
  "query": {
    "neural": {
      "video_embedding": {
        "query_text": "emergency vehicle",
        "model_id": "your_unified_video_query_model_id",
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

若要使用影像、影片或音訊檔案進行搜尋，請在 `query_text` 欄位中提供包裝成 JSON 的 Base64 編碼檔案。下列請求使用影像搜尋影像嵌入：

```json
GET /nova-unified-index/_search
{
  "query": {
    "neural": {
      "image_embedding": {
        "query_text": "{\"image\": \"/9j/4AAQSkZJRgABAQAAAQABAAD...\"}",
        "model_id": "your_unified_image_query_model_id",
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

若要使用 RAG 產生答案，請依照[步驟 7（選用）：使用 RAG 產生答案](#step-7-optional-generate-answers-using-rag)操作，並將 `nova-multimodal-index` 取代為 `nova-unified-index`，將 `your_text_to_video_query_model_id` 取代為 `your_unified_video_query_model_id`。

## 使用 Amazon OpenSearch Service

在 Amazon OpenSearch Service 中，連接器會使用 AWS Identity and Access Management（IAM）角色來叫用 Amazon Bedrock 上的模型。本教學中的步驟相同，但有下列變更：

- 使用 Amazon OpenSearch Service 2.17 或更新版本。若要使用專用的 `audio_embedding` 前處理函式，請使用 3.3 或更新版本。在較早的版本中，請在音訊連接器中使用 `connector.pre_process.bedrock.nova.video_embedding`，並在連接器請求本文和 `_predict` 請求中，使用 `inputVideo` 取代 `inputAudio`。
- 建立允許 Amazon OpenSearch Service 叫用 Nova Multimodal Embeddings 和 LLM 的 IAM 角色。如需相關說明，請參閱[適用於 AWS 服務的 Amazon OpenSearch Service 連接器](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/ml-amazon-connector.html)。
- 在每個連接器中，將存取金鑰取代為 IAM 角色的 Amazon Resource Name（ARN）：

```json
"credential": {
  "roleArn": "your_iam_role_arn"
}
```
{% include copy.html %}

## 相關文件

- [多模態搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/multimodal-search/)
- [神經網路查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)
- [Nova Multimodal Embeddings 連接器藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_nova_multimodal_model_blueprint.md)
- [對話式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/conversational-search/)
