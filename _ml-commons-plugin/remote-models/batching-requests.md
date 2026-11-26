---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "請求批次處理"
has_children: false
nav_order: 85
parent: Connecting to externally hosted models
grand_parent: Integrating ML models
---

# 將請求批次傳送至外部託管模型
**3.9 版推出**
{: .label .label-purple }

OpenSearch 提供兩種技術，用來控制如何將預測請求分組成對外部託管模型的呼叫：

- 大型預測請求可以分割，讓每次對模型的呼叫都維持在模型端點的限制內。

- 小型預測請求可以合併成較少次對模型的呼叫，藉此提高輸送量，代價是每次呼叫前會有短暫等待。

這兩種技術都是選用的，且預設為停用，兩者都作用於輸入字串。輸入字串是預測請求的 `text_docs` 陣列中的一個字串，例如匯入期間某個文件欄位的文字，或搜尋期間的查詢文字。

您在註冊模型時，於 `batch_inference_config` 參數中設定這兩種技術。如需欄位說明與預設值，請參閱 [`batch_inference_config` 參數]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/register-model/#the-batch_inference_config-parameter)。

這些技術僅適用於其 [連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/) 接受文字文件 (`text_docs`) 輸入，並依相同順序為每個輸入字串產生一個結果的外部託管模型。以 `batch_inference_config` 參數設定的模型會拒絕使用其他輸入類型的預測請求。

## 分割大型預測請求

當單一預測請求中的輸入字串可能超過模型端點對輸入字串數量或合計大小的限制時，請使用請求分割。此模式在大量匯入期間很常見，因為 [資料匯入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/index-processors/) 可以在一次預測請求中傳送多份文件。

### 選擇大小限制

設定 `max_items_per_request`、`max_bytes_per_request`，或兩者都設定。使用 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/) 識別連接器所使用的供應商與確切模型。請從供應商針對該確切模型與版本的官方文件，或自訂端點的模型伺服器組態取得限制。

`max_items_per_request` 參數限制每次對模型的呼叫中的輸入字串數量，`max_bytes_per_request` 則限制這些字串的合計大小（以位元組為單位）。OpenSearch 以每個輸入字串的 UTF-8 位元組長度來衡量其大小。位元組限制只計算輸入字串。傳送給模型的請求也包含連接器 `request_body` 範本中定義的其他欄位，因此請將 `max_bytes_per_request` 設得低於模型的實際限制，以便為這些欄位預留空間。

若要稍後變更 `batch_inference_config` 設定，請使用 [Update Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/update-model/)。OpenSearch 會將 `batch_inference_config` 儲存在已註冊的模型上，因此使用該模型的資料匯入管線、Bulk API 請求與查詢都不需要任何變更。

### 分割規則

OpenSearch 會將預測請求的 `text_docs` 陣列分割成連續的輸入字串群組，並保留原始順序，再以個別呼叫將每個群組傳送給模型。OpenSearch 會持續將輸入字串加入目前的呼叫，直到下一個輸入字串會超過 `max_items_per_request` 或 `max_bytes_per_request`，然後開始新的呼叫。一次呼叫可以剛好達到限制。例如，請考慮下列組態與輸入大小：

```text
max_items_per_request = 3
max_bytes_per_request = 10
input sizes in bytes = [4, 3, 5, 2]
```

OpenSearch 會建立下列對模型的呼叫：

```text
Call 1: [4, 3]
Call 2: [5, 2]
```

若將 5 位元組的輸入字串加入第一次呼叫，會產生 12 個位元組，因此 OpenSearch 會開始第二次呼叫。兩次呼叫也都維持在三個輸入字串的限制內。

如果原始請求已符合限制，OpenSearch 會將其作為單次呼叫傳送給模型。如果個別輸入字串大於 `max_bytes_per_request`，OpenSearch 會原封不動地傳送該輸入字串，模型端點可能會拒絕它。

OpenSearch 會等待由原始預測請求建立的所有對模型呼叫。如果所有呼叫都成功，OpenSearch 會依原始輸入順序合併其輸出。如果任何呼叫失敗，原始預測請求即失敗，且不會傳回部分結果。

如需設定失敗呼叫的重試與退避設定的資訊，請參閱 [client_config 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-client_config-object)。

### 設定請求分割

若要為批次匯入設定請求分割，請遵循下列步驟。

#### 步驟 1：註冊匯入模型

註冊外部託管模型，並在 [模型註冊請求]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/register-model/) 中提供 `batch_inference_config` 參數。下列請求會設定請求分割，但不啟用動態批次處理：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "remote-embedding-model-for-ingest",
  "function_name": "remote",
  "connector_id": "<connector_id>",
  "batch_inference_config": {
    "max_items_per_request": 96,
    "max_bytes_per_request": 4000000
  }
}
```
{% include copy-curl.html %}

註冊請求會傳回工作 ID 與模型 ID。在使用模型 ID 之前，請使用 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/) 等待工作達到 `COMPLETED` 狀態。

#### 步驟 2：將模型加入資料匯入管線

在資料匯入處理器中使用模型 ID。處理器的 `batch_size` 會設定每次預測請求中的文件數量，模型的限制接著會將每個預測請求分割成對模型的呼叫。下列範例設定一個 [`text_embedding` 處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/text-embedding/)，每次預測請求最多傳送 100 份文件。因為步驟 1 註冊的模型將 `max_items_per_request` 設為 `96`，OpenSearch 會將這些請求各自分割成包含不超過 96 個輸入字串的呼叫：

```json
PUT /_ingest/pipeline/embedding-pipeline
{
  "processors": [
    {
      "text_embedding": {
        "model_id": "<ingest_model_id>",
        "field_map": {
          "passage_text": "passage_embedding"
        },
        "batch_size": 100
      }
    }
  ]
}
```
{% include copy-curl.html %}

#### 步驟 3：執行批次匯入

依照 [批次匯入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/batch-ingestion/) 的說明，搭配 Bulk API 使用此管線。

## 動態批次處理小型預測請求

當同一個模型的許多小型預測請求在相近時間到達時，動態批次處理很有用。此模式在搜尋期間很常見，因為每個 [神經查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/) 通常會產生包含一個輸入字串（即查詢文字）的預測請求。

若要讓搜尋的動態批次處理獨立於匯入，請為這兩種工作負載註冊不同的模型 ID，並僅在搜尋模型上啟用動態批次處理。

若要啟用動態批次處理，請將 `dynamic_batching.enabled` 設為 `true`。您也必須設定 `max_items_per_request`、`max_bytes_per_request`，或兩者都設定。這些限制會設定每次批次呼叫的最大大小，因此請將它們設定為允許每次對模型的呼叫包含一個以上的輸入字串。如需詳細資訊，請參閱 [選擇大小限制](#choosing-the-size-limits)。

OpenSearch 會將每個預測請求排入處理該請求的節點佇列，並在符合下列任一條件時以批次方式叫用模型：

- 累積的輸入字串數量達到已設定的 `max_items_per_request` 限制。
- 累積的輸入字串大小（以位元組為單位）達到已設定的 `max_bytes_per_request` 限制。
- 自收到第一個請求以來經過的時間達到 `dynamic_batching.flush_timeout_ms`。

當流量偏低且兩個大小限制都未達到時，第一個請求會等待完整的 `dynamic_batching.flush_timeout_ms` 值。例如，將該值設為 `10000` 可能會在叫用模型前增加 10 秒。

### 批次處理範圍與資源使用量

每個批次屬於一個節點上的一個模型 ID：

- 使用不同模型 ID 的請求不會共用批次，即使兩個模型都參考同一個連接器也是如此。
- 同一個模型但路由到不同節點的請求會進入不同的批次。
- 同一個模型且同一個節點的請求會共用一個批次。在該批次內，OpenSearch 會將預測輸入欄位除了 `text_docs` 以外全部相同的請求分成一組。對於直接的 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 呼叫，端點（包含 `{algorithm_name}` 與 `{model_id}`）也必須相同。每個群組會作為個別的批次請求傳送給模型。

節點上的所有模型共用可供佇列請求使用的記憶體。批次在等待其他請求期間，以及其對模型的呼叫進行期間，都會保留記憶體。如果此記憶體耗盡，OpenSearch 會在呼叫模型端點之前拒絕新請求。如需記憶體設定的資訊，請參閱 [動態批次處理記憶體設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/#dynamic-batching-memory-settings)。

### 回應路由

OpenSearch 會將每個輸出路由到提供對應輸入的請求與位置。如果對模型的呼叫傳回的結果數量與其所包含的輸入字串數量不同，OpenSearch 就無法路由這些輸出，受影響的請求會失敗。

### 為搜尋設定動態批次處理

若要為搜尋設定動態批次處理，請遵循下列步驟。

#### 步驟 1：註冊已啟用動態批次處理的搜尋模型

以端點限制註冊搜尋模型，並提供 `dynamic_batching` 參數：

```json
POST /_plugins/_ml/models/_register?deploy=true
{
  "name": "remote-embedding-model-for-search",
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

註冊請求會傳回工作 ID，以及用於搜尋的個別模型 ID。

#### 步驟 2：使用模型產生查詢嵌入

在註冊工作達到 `COMPLETED` 狀態之後，請在所有產生查詢嵌入的請求中使用搜尋模型 ID。下列範例在針對 `knn_vector` 欄位的 [神經查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/) 中指定搜尋模型 ID：

```json
GET /my-index/_search
{
  "query": {
    "neural": {
      "passage_embedding": {
        "query_text": "How does remote inference batching work?",
        "model_id": "<search_model_id>",
        "k": 10
      }
    }
  }
}
```
{% include copy-curl.html %}

## 相關文件

- [稀疏編碼處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/sparse-encoding/)
- [神經稀疏查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural-sparse/)
- [語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)