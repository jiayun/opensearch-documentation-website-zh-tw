---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "自動產生嵌入"
parent: Getting started
nav_order: 30
---

# 自動產生嵌入

OpenSearch 可以為您產生向量嵌入。您只需設定嵌入模型和資料匯入管線，OpenSearch 就會在您匯入文件及執行查詢時，將文字轉換為向量。

## 先決條件

在這個簡易設定中，您將使用 OpenSearch 提供的機器學習 (ML) 模型，以及沒有專用 ML 節點的叢集。為確保這個基本的本機設定能夠正常運作，請傳送下列請求以更新 ML 相關的叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.only_run_on_ml_node": "false",
    "plugins.ml_commons.native_memory_threshold": "99"
  }
}
```
{% include copy-curl.html %}

### 選擇 ML 模型

自動產生嵌入需要一個語言模型，在匯入時和查詢時都能將文字轉換為嵌入。

選擇模型時，您有下列選項：

- 使用 OpenSearch 提供的預先訓練模型。如需詳細資訊，請參閱 [OpenSearch 提供的預先訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/)。

- 將您自己的模型上傳至 OpenSearch。如需詳細資訊，請參閱[自訂本機模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/custom-local-models/)。

- 連線至託管於外部平台的基礎模型。如需詳細資訊，請參閱[連線至遠端模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/)。

在此範例中，您將使用 `msmarco-distilbert-base-tas-b` 模型，這是來自 Hugging Face、以 [DistilBERT](https://huggingface.co/docs/transformers/model_doc/distilbert) 為基礎的模型，也是 OpenSearch 中可用的[預先訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/#sentence-transformers)之一。如需詳細資訊，請參閱[整合 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/)。

請記下模型的維度，因為您在建立向量索引時會需要用到。`msmarco-distilbert-base-tas-b` 模型會產生 768 維的嵌入。
{: .important}

文字嵌入模型有最大輸入長度限制，以 BERT 為基礎的模型通常為 512 個詞元。如果文件超過此限制，文字會遭到截斷，而截斷的內容不會呈現在嵌入中。因此，如果文件的相關內容遭到截斷，搜尋可能不會傳回該文件。為避免這種情況，請在產生嵌入之前，將長文件分割為較短的段落。如需詳細資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/text-chunking/)。
{: .warning}

## 步驟 1：註冊並部署模型

若要註冊並部署模型，請傳送下列請求：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "huggingface/sentence-transformers/msmarco-distilbert-base-tas-b",
  "version": "1.0.3",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

註冊模型是一項非同步任務。OpenSearch 會傳回此任務的任務 ID：

```json
{
  "task_id": "LZfiPKIBK1VLdC00DBXK",
  "status": "CREATED"
}
```

若要檢查任務狀態，請使用 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/LZfiPKIBK1VLdC00DBXK
```
{% include copy-curl.html %}

任務完成時，其 `state` 會變更為 `COMPLETED`，且回應中會包含已註冊模型的 ID：

```json
{
  "model_id": "MJfiPKIBK1VLdC00DhVE",
  "task_type": "REGISTER_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": [
    "6It0uQ1AR06IDC4nMstPQw"
  ],
  "create_time": 1796317777096,
  "last_update_time": 1796317838118,
  "is_async": true
}
```

您在後續步驟中會需要此模型 ID。

註冊任務會在模型完成部署之前就已完成。在繼續之前，請使用 [Get Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/get-model/) 檢查模型狀態：

```json
GET /_plugins/_ml/models/MJfiPKIBK1VLdC00DhVE
```
{% include copy-curl.html %}

待回應中的 `model_state` 從 `DEPLOYING` 變更為 `DEPLOYED` 後，再繼續下一個步驟。如果您在模型部署完成之前匯入文件，匯入請求將會失敗。

## 步驟 2：建立資料匯入管線

建立包含 `text_embedding` 處理器的[資料匯入管線]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)。處理器會在文件儲存至索引之前轉換文件欄位。`text_embedding` 處理器會從文字產生向量嵌入。在處理器中，請提供您在上一個步驟中部署之模型的 `model_id`，以及 `field_map`。`field_map` 會將包含文字的欄位 (`passage`) 對應至用來儲存嵌入的欄位 (`passage_embedding`)：

```json
PUT /_ingest/pipeline/nlp-ingest-pipeline
{
  "description": "An NLP ingest pipeline",
  "processors": [
    {
      "text_embedding": {
        "model_id": "MJfiPKIBK1VLdC00DhVE",
        "field_map": {
          "passage": "passage_embedding"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 3：建立向量索引

將 `index.knn` 設定為 `true` 以建立向量索引。在此索引中，`passage` 欄位包含圖片描述，而名為 `passage_embedding` 的 [`knn_vector`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-vector/) 欄位則包含該文字的向量嵌入。向量欄位的 `dimension` 必須與您在步驟 1 中部署之模型的維度相符。請將 `space_type` 設定為該模型訓練時所採用的相似度函式。`msmarco-distilbert-base-tas-b` 模型是針對內積相似度訓練的，因此請使用 `innerproduct`。此外，請將預設資料匯入管線設定為您在上一個步驟中建立的 `nlp-ingest-pipeline`：

```json
PUT /my-nlp-index
{
  "settings": {
    "index.knn": true,
    "default_pipeline": "nlp-ingest-pipeline"
  },
  "mappings": {
    "properties": {
      "passage_embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "space_type": "innerproduct"
      },
      "passage": {
        "type": "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 4：將文件匯入索引

將數個範例文件匯入索引。範例資料取自 [Flickr 圖片資料集](https://www.kaggle.com/datasets/hsankesara/flickr-image-dataset)。每份文件都包含對應圖片描述的 `passage` 欄位。當您匯入文件時，預設資料匯入管線會從 `passage` 欄位產生嵌入，並將其儲存在 `passage_embedding` 欄位中：

```json
PUT /my-nlp-index/_doc/1
{
  "passage": "A man who is riding a wild horse in the rodeo is very near to falling off ."
}
```
{% include copy-curl.html %}

```json
PUT /my-nlp-index/_doc/2
{
  "passage": "A rodeo cowboy , wearing a cowboy hat , is being thrown off of a wild white horse ."
}
```
{% include copy-curl.html %}

```json
PUT /my-nlp-index/_doc/3
{
  "passage": "People line the stands which advertise Freemont 's orthopedics , a cowboy rides a light brown bucking bronco ."
}
```
{% include copy-curl.html %}

## 步驟 5：搜尋資料

若要執行語意搜尋，請使用 `neural` 查詢。請提供查詢文字，以及您在匯入時所使用之模型的 ID，讓 OpenSearch 使用相同的模型產生查詢嵌入：

```json
GET /my-nlp-index/_search
{
  "_source": {
    "excludes": [
      "passage_embedding"
    ]
  },
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "wild west",
        "model_id": "MJfiPKIBK1VLdC00DhVE",
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

回應中包含符合的文件：

```json
{
  "took": 200,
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
    "max_score": 90.61972,
    "hits": [
      {
        "_index": "my-nlp-index",
        "_id": "1",
        "_score": 90.61972,
        "_source": {
          "passage": "A man who is riding a wild horse in the rodeo is very near to falling off ."
        }
      },
      {
        "_index": "my-nlp-index",
        "_id": "2",
        "_score": 89.07708,
        "_source": {
          "passage": "A rodeo cowboy , wearing a cowboy hat , is being thrown off of a wild white horse ."
        }
      },
      {
        "_index": "my-nlp-index",
        "_id": "3",
        "_score": 85.137886,
        "_source": {
          "passage": "People line the stands which advertise Freemont 's orthopedics , a cowboy rides a light brown bucking bronco ."
        }
      }
    ]
  }
}
```

若要一次完成部署外部託管的模型，您可以使用[模型部署工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#model-deployment-templates)。若要一次完成建立資料匯入管線和索引，您可以使用[語意搜尋工作流程範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-templates/#semantic-search)。
{: .tip}

## 後續步驟

- 請參閱[語意搜尋與混合搜尋入門]({{site.url}}{{site.baseurl}}/tutorials/vector-search/neural-search-tutorial/)，了解如何設定語意搜尋與混合搜尋。
- 請參閱 [AI 搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/)，了解支援的 AI 搜尋類型。