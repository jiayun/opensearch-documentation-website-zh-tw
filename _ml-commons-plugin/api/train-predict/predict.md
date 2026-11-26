---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "預測"
parent: Model APIs
grand_parent: ML APIs
nav_order: 60
---

# 預測 API

將輸入傳送至模型，並傳回模型的輸出（推論）。請求本文欄位取決於模型類型：

- 使用 [Train API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/train/) 訓練的模型，會根據已編製索引的資料，或請求中提供的資料框進行預測。
- 本機模型（例如文字嵌入、稀疏編碼、文字相似度與問答模型）接受文字輸入。
- 外部託管模型接受其連接器所定義的輸入欄位。

如需此 API 的使用者存取相關資訊，請參閱[模型存取控制考量]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/index/#model-access-control-considerations)。

## 端點

```json
POST /_plugins/_ml/_predict/{algorithm_name}/{model_id}
POST /_plugins/_ml/models/{model_id}/_predict
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `model_id` | 字串 | 模型 ID。必要。 |
| `algorithm_name` | 字串 | 決定 OpenSearch 如何讀取請求本文的演算法。不區分大小寫。有效值如下：<br>- `remote`：讀取 `parameters` 物件。外部託管模型的預設值。<br>- `text_embedding`、`sparse_encoding` 或 `sparse_tokenize`：讀取 `text_docs` 陣列。<br>- `text_similarity`：讀取 `query_text` 與 `text_docs` 欄位。<br>- `question_answering`：讀取 `question` 與 `context` 欄位。<br>- 對於使用 Train API 訓練的模型，為用來訓練模型的演算法，例如 `kmeans`。如需演算法清單，請參閱[支援的演算法]({{site.url}}{{site.baseurl}}/ml-commons-plugin/algorithms/)。<br>如果您使用 `/_plugins/_ml/models/{model_id}/_predict` 端點，除非您指定 `algorithm` 查詢參數，否則 OpenSearch 會使用模型的演算法。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `algorithm` | 字串 | 搭配 `/_plugins/_ml/models/{model_id}/_predict` 端點使用。用來剖析請求本文的演算法。會覆寫模型的演算法。等同於 `/_plugins/_ml/_predict/{algorithm_name}/{model_id}` 端點中的 `{algorithm_name}`，並接受相同的值。例如，將 `algorithm` 設為 `text_embedding`，即可使用 `text_docs` 輸入來測試外部託管的嵌入模型，此格式是 `text_embedding` 匯入處理器所傳送的格式。如需詳細資訊，請參閱[以文字文件提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-text-documents)。 |

## 請求本文欄位

下表列出可用的請求欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:---  | :--- | :--- | :---
`parameters` | 物件 | 選用 | 預測的模型專屬參數。對於外部託管模型，包含用來取代連接器請求本文中 `${parameters.<parameter_name>}` 預留位置的值。如需詳細資訊，請參閱[以參數提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-parameters)。OpenSearch 會在將字串值插入連接器範本之前，轉義字串值中的特殊字元，例如引號與換行。OpenSearch 會原樣插入有效的 JSON 物件或陣列，以及 `no_escape_params` 中所列參數的值。
`parameters.no_escape_params` | 字串 | 選用 | 對於外部託管模型，為以逗號分隔的參數名稱清單，OpenSearch 會將這些參數的值插入連接器範本，且不轉義特殊字元。
`parameters.input_processors` | 陣列 | 選用 | 在將輸入資料傳送至模型之前，用來轉換輸入資料的處理器清單。如需詳細資訊，請參閱[處理器鏈]({{site.url}}{{site.baseurl}}/ml-commons-plugin/processor-chain/)。
`parameters.output_processors` | 陣列 | 選用 | 用來轉換模型輸出資料的處理器清單。如需詳細資訊，請參閱[處理器鏈]({{site.url}}{{site.baseurl}}/ml-commons-plugin/processor-chain/)。
`input_index` | 陣列 | 選用 | 對於使用 [Train API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/train/) 訓練的模型，為包含待預測資料的索引清單。
`input_query` | 物件 | 選用 | 對於使用 Train API 訓練的模型，為從 `input_index` 選取文件的搜尋查詢。
`input_data` | 物件 | 選用 | 對於使用 Train API 訓練的模型，為待預測的資料，直接以包含 `column_metas` 與 `rows` 的資料框提供。
`text_docs` | 陣列 | 選用 | 對於文字嵌入、稀疏編碼與文字相似度模型，指定輸入字串清單。若要將 `text_docs` 傳送至外部託管模型，請使用 `algorithm` 查詢參數或 `{algorithm_name}` 路徑參數，將演算法設為 `text_embedding`。連接器的前置處理函式會將字串轉換為連接器所需的參數。如果連接器未定義前置處理函式，OpenSearch 會使用 `connector.pre_process.default.embedding`，將字串轉換為 `input` 參數。如需詳細資訊，請參閱[以文字文件提供輸入]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-input-output/#providing-input-as-text-documents)。
`query_text` | 字串 | 選用 | 對於文字相似度模型，為與 `text_docs` 中每個項目比較的查詢文字。
`return_number` | 布林值 | 選用 | 對於本機文字嵌入模型，是否以數字傳回嵌入。預設為 `true`。
`target_response` | 陣列 | 選用 | 對於本機文字嵌入模型，要傳回的模型輸出名稱清單，例如 `sentence_embedding`。
`question` | 字串 | 選用 | 對於問答模型，為要回答的問題。
`context` | 字串 | 選用 | 對於問答模型，為包含答案的文字。

## 範例請求

```json
POST /_plugins/_ml/_predict/kmeans/{model-id}
{
    "input_query": {
        "_source": ["petal_length_in_cm", "petal_width_in_cm"],
        "size": 10000
    },
    "input_index": [
        "iris_data"
    ]
}
```
{% include copy-curl.html %}

## 範例回應

```json
{
  "status" : "COMPLETED",
  "prediction_result" : {
    "column_metas" : [
      {
        "name" : "ClusterID",
        "column_type" : "INTEGER"
      }
    ],
    "rows" : [
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 1
          }
        ]
      },
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 1
          }
        ]
      },
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 0
          }
        ]
      },
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 0
          }
        ]
      },
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 0
          }
        ]
      },
      {
        "values" : [
          {
            "column_type" : "INTEGER",
            "value" : 0
          }
        ]
      }
    ]
  }
}
```
