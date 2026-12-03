---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "多模態搜尋"
parent: AI search
nav_order: 40
has_children: false
redirect_from:
  - /search-plugins/neural-multimodal-search/
  - /search-plugins/multimodal-search/
---

# 多模態搜尋
自 2.11 版起提供
{: .label .label-purple }

使用多模態搜尋，可透過多模態嵌入模型搜尋文字、影像、影片與音訊資料。

> **先決條件**<br>
> 使用多模態搜尋之前，您必須設定多模態嵌入模型。OpenSearch 支援下列多模態模型：
> 
> - **Amazon Bedrock -- Titan Multimodal Embeddings**：支援文字與影像。請參閱 [Titan Multimodal Embeddings 藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_titan_multimodal_embedding_blueprint.md)。
> - **Amazon Bedrock -- Nova Multimodal Embeddings**：支援文字、影像、影片與音訊。請參閱 [Nova Multimodal Embeddings 藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/bedrock_connector_nova_multimodal_model_blueprint.md)。
> - **Cohere -- Multimodal embedding models**：支援文字與影像。請參閱 [Cohere 多模態嵌入藍圖](https://github.com/opensearch-project/ml-commons/blob/main/docs/remote_inference_blueprints/cohere_connector_image_embedding_blueprint.md)。
> 
> 如需完整的設定說明，請參閱 [整合 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/) 與 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/)。
{: .note}

本頁的步驟使用 `text_image_embedding` 處理器，此處理器支援將文字與影像一起嵌入的模型，例如 Titan Multimodal Embeddings。Amazon Nova Multimodal Embeddings 每個請求只接受一種輸入類型，因此需要不同的設定：每種模態一個模型、每個欄位一個 `text_embedding` 處理器，並將 Base64 編碼的媒體傳入 neural 查詢的 `query_text` 欄位。如果您將 `text_image_embedding` 處理器與 Nova Multimodal Embeddings 文字模型搭配使用，處理器會忽略影像。如果與影像模型搭配使用，請求會失敗。如需完整範例，請參閱 [使用 Amazon Nova Multimodal Embeddings 的多模態搜尋]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/multimodal-search-nova/)。
{: .note}

## 設定多模態搜尋

若要使用文字與影像嵌入來設定多模態搜尋，請遵循下列步驟：

1. [建立資料匯入管線](#step-1-create-an-ingest-pipeline)。
1. [建立用於匯入的索引](#step-2-create-an-index-for-ingestion)。
1. [將文件匯入索引](#step-3-ingest-documents-into-the-index)。
1. [搜尋索引](#step-4-search-the-index)。

## 步驟 1：建立資料匯入管線

若要產生向量嵌入，您需要建立包含 [`text_image_embedding` 處理器]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/processors/text-image-embedding/) 的 [資料匯入管線]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)，此處理器會將文件欄位中的文字或影像轉換為向量嵌入。處理器的 `field_map` 會決定要從哪些文字與影像欄位產生向量嵌入，以及要儲存嵌入的輸出向量欄位。

下列範例請求會建立資料匯入管線，將來自 `image_description` 的文字與來自 `image_binary` 的影像轉換為文字嵌入，並將嵌入儲存在 `vector_embedding`：

```json
PUT /_ingest/pipeline/nlp-ingest-pipeline
{
  "description": "A text/image embedding pipeline",
  "processors": [
    {
      "text_image_embedding": {
        "model_id": "-fYQAosBQkdnhhBsK593",
        "embedding": "vector_embedding",
        "field_map": {
          "text": "image_description",
          "image": "image_binary"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 2：建立用於匯入的索引

若要使用管線中定義的文字嵌入處理器，請建立向量索引，並將上一個步驟建立的管線新增為預設管線。請確認 `field_map` 中定義的欄位已對應為正確的類型。沿用此範例，`vector_embedding` 欄位必須對應為 k-NN 向量，且維度須與模型維度相符。同樣地，`image_description` 欄位應對應為 `text`，而 `image_binary` 應對應為 `binary`。

下列範例請求會建立已設定預設資料匯入管線的向量索引：

```json
PUT /my-nlp-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nlp-ingest-pipeline",
    "number_of_shards": 2
  },
  "mappings": {
    "properties": {
      "vector_embedding": {
        "type": "knn_vector",
        "dimension": 1024,
        "method": {
          "name": "hnsw",
          "engine": "lucene",
          "parameters": {}
        }
      },
      "image_description": {
        "type": "text"
      },
      "image_binary": {
        "type": "binary"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需建立向量索引及其支援方法的詳細資訊，請參閱 [建立向量索引]({{site.url}}{{site.baseurl}}/search-plugins/knn/knn-index/)。

## 步驟 3：將文件匯入索引

若要將文件匯入上一個步驟建立的索引，請傳送下列請求：

```json
PUT /my-nlp-index/_doc/1
{
 "image_description": "Orange table",
 "image_binary": "iVBORw0KGgoAAAANSUI..."
}
```
{% include copy-curl.html %}

在文件匯入索引之前，資料匯入管線會在文件上執行 `text_image_embedding` 處理器，為 `image_description` 與 `image_binary` 欄位產生向量嵌入。除了原始的 `image_description` 與 `image_binary` 欄位之外，已編製索引的文件還包含 `vector_embedding` 欄位，其中含有合併後的向量嵌入。

## 步驟 4：搜尋索引

若要對索引執行向量搜尋，請在 [Search for a Model API]({{site.url}}{{site.baseurl}}/vector-search/api/knn/#search-for-a-model) 或 [Query DSL]({{site.url}}{{site.baseurl}}/opensearch/query-dsl/index/) 查詢中使用 `neural` 查詢子句。您可以使用 [向量搜尋篩選器]({{site.url}}{{site.baseurl}}/search-plugins/knn/filter-search-knn/) 縮小結果範圍。您可以依文字、影像，或同時依文字與影像進行搜尋。

下列範例請求使用 neural 查詢來搜尋文字與影像：

```json
GET /my-nlp-index/_search
{
  "size": 10,
  "query": {
    "neural": {
      "vector_embedding": {
        "query_text": "Orange table",
        "query_image": "iVBORw0KGgoAAAANSUI...",
        "model_id": "-fYQAosBQkdnhhBsK593",
        "k": 5
      }
    }
  }
}
```
{% include copy-curl.html %}

若要避免在每個 neural 查詢請求中傳遞模型 ID，您可以在向量索引或欄位上設定預設模型。如需詳細資訊，請參閱 [在索引或欄位上設定預設模型]({{site.url}}{{site.baseurl}}/search-plugins/neural-text-search/#setting-a-default-model-on-an-index-or-field)。

若要在一個步驟中建立資料匯入管線與索引，您可以使用 [多模態搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#multimodal-search)。
{: .tip}

## 後續步驟

- 若要將搜尋結果限制為符合條件的文件，請參閱 [篩選向量搜尋結果]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/index/)。
- 若要使用 ML 推論處理器設定多模態搜尋，請參閱 [使用 ML 推論處理器的多模態搜尋]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/multimodal-search-ml-inference/)。
- 若要使用 Amazon Nova Multimodal Embeddings 搜尋文字、影像、影片與音訊，請參閱 [使用 Amazon Nova Multimodal Embeddings 的多模態搜尋]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/multimodal-search-nova/)。
- 若要了解如何建置 AI 搜尋應用程式，請探索我們的 [教學]({{site.url}}{{site.baseurl}}/vector-search/tutorials/)。