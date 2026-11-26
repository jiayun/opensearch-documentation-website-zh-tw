---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "判斷"
nav_order: 8
parent: Search Relevance Workbench
grand_parent: Optimizing search quality
has_children: false
---

# 判斷

判斷是在特定查詢的情境下，指派給特定文件的相關性評分。多筆判斷會彙整成判斷清單。
判斷通常分為兩種類型---隱含判斷與明確判斷：

- 隱含判斷是從使用者行為推導出的評分（例如，使用者搜尋後看到並選取了什麼？）。
- 明確判斷傳統上由人工產生，但大型語言模型 (LLM) 愈來愈常用於這項工作。

Search Relevance Workbench (SRW) 支援所有類型的判斷：

- 使用 LLM 作為自動化評審（此方法稱為 LLM-as-a-Judge），透過提示評估搜尋結果來產生判斷。
- 根據符合 User Behavior Insights (UBI) 結構描述規格的資料，產生隱含判斷。
- 匯入透過 SRW 以外的流程收集的判斷。

## 使用 LLM-as-a-Judge

當您沒有人工標註者，或需要將判斷數量擴充到超出人工所能提供的規模時，可在 SRW 中使用 LLM 產生明確判斷。

如需逐步操作說明，請參閱[使用 LLM-as-a-Judge 進行搜尋相關性]({{site.url}}{{site.baseurl}}/tutorials/llm-as-a-judge-tutorial/)。

### 先決條件

若要使用 LLM-as-a-Judge，請設定下列元件：

- 用於產生判斷的 LLM 連接器。如需詳細資訊，請參閱[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)。
- 查詢集：查詢集與 `size` 參數共同定義產生判斷的範圍。對於每個查詢，會從指定的索引擷取前 k 筆文件，其中 k 由 `size` 參數定義。
- 搜尋組態：搜尋組態定義如何擷取文件，以用於查詢-文件配對。

AI 輔助判斷流程包含下列步驟：

- 對於每個查詢，使用已定義的搜尋組態（其中包含索引資訊）擷取前 k 筆文件。查詢與結果清單中的每份文件會組成一個查詢-文件配對。
- 接著以預先定義的提示呼叫 LLM，為每個查詢-文件配對產生判斷。
- 所有產生的判斷都會儲存在判斷清單中。

若要建立判斷清單，請提供 LLM 的模型 ID、可用的查詢集，以及已建立的搜尋組態。

下列範例使用通用提示範本，量表範圍為 0.0 到 1.0。若要減少傳送給 LLM 的資料量（從而降低成本），請使用 `contextFields` 參數指定要包含每個結果中的哪些欄位：

```json
PUT _plugins/_search_relevance/judgments
{
    "name":"AI-assisted judgment list",
    "description": "Uses gpt-4o-mini to evaluate product search results",
    "type":"LLM_JUDGMENT",
    "modelId":"N8AE1osB0jLkkocYjz7D",
    "querySetId":"5f0115ad-94b9-403a-912f-3e762870ccf6",
    "searchConfigurationList":["2f90d4fd-bd5e-450f-95bb-eabe4a740bd1"],
    "size":5,
    "contextFields": ["title", "description", "category"],
    "llmJudgmentRatingType": "SCORE0_1",
    "promptTemplate": "Rate the relevance of these search results {% raw %}{{hits}}{% endraw %} for the query '{% raw %}{{queryText}}{% endraw %}' on a scale of 0-1, where 0 is completely irrelevant and 1 is perfectly relevant. Consider the product title, description, and category."
}
```
{% include copy-curl.html %}

### 請求本文欄位

下表列出建立以 LLM 為基礎的判斷時所用的參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `name` | 字串 | 判斷清單的名稱。 |
| `description` | 字串 | 選用。判斷清單的說明。 |
| `type` | 字串 | 設為 `LLM_JUDGMENT`。 |
| `modelId` | 字串 | 用於產生判斷的已部署機器學習 (ML) 模型 ID。必須是連線至外部 LLM 服務的遠端模型。 |
| `querySetId` | 字串 | 包含待評估查詢的查詢集 ID。 |
| `searchConfigurationList` | 字串陣列 | 用於擷取待評估文件的搜尋組態 ID 清單。 |
| `size` | 整數 | 每個查詢要擷取並評估的前幾筆文件數量。預設為 `10`。 |
| `tokenLimit` | 整數 | 單一請求中傳送給 LLM 的詞元數量上限。當內容總量超過此限制時，用於將文件分批。預設為 `4,000`。 |
| `contextFields` | 字串陣列 | 選用。指定將內容傳送給 LLM 時要包含哪些文件欄位。若未指定，則會傳送整份文件來源。使用此參數可降低成本，並讓 LLM 聚焦於相關欄位。 |
| `ignoreFailure` | 布林值 | 當 LLM 無法為某些文件產生判斷時，是否繼續處理其他文件。預設為 `false`。 |
| `llmJudgmentRatingType` | 字串 | 要使用的評分量表類型。有效值為 `SCORE0_1`（數值量表 0--1）與 `RELEVANT_IRRELEVANT`（二元相關／不相關）。針對 NDCG 這類分級相關性指標，請使用 `SCORE0_1`。針對精確率與召回率這類二元指標，請使用 `RELEVANT_IRRELEVANT`。 |
| `promptTemplate` | 字串 | 選用。LLM 的自訂提示範本。支援 {% raw %}`{{queryText}}`{% endraw %} 與 {% raw %}`{{hits}}`{% endraw %} 預留位置。若未提供，則使用預設範本。 |
| `existingJudgments` | 字串陣列 | 選用。最多 5 個既有判斷 ID 的清單，其評分會被重複使用。對於每個查詢-文件配對，SRW 會依序檢查這些判斷，並使用找到的第一個相符項目的評分。只有在這些判斷中都沒有既有評分的配對，才會傳送給 LLM 評估。 |
| `overwriteCache` | 布林值 | 選用。已棄用。系統會接受但忽略此參數。全域判斷快取已移除。 |

### 重試失敗的判斷請求

產生判斷時，每個查詢-文件配對都會送出一筆 LLM 請求。大規模執行時偶爾失敗是預期情況：例如，提供者可能對請求進行節流，或請求可能逾時。若要自動重試這些請求，請在用於判斷的連接器上設定重試，使用該連接器的 `client_config` 設定（`max_retry_times`、`retry_backoff_policy` 及相關選項）。如需詳細資訊，請參閱 [client_config 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-client_config-object)。

### 重試失敗的文件

本節僅適用於 `LLM_JUDGMENT` 清單。

判斷清單的 `status` 可以是 `COMPLETED` 並完成，即使部分文件未取得評分，例如因為 LLM 提供者對那些請求進行節流，或請求逾時。未評分的文件會出現在每個查詢的 `failures` 陣列中，而該次執行的整體計數會出現在判斷清單的 `metadata` 欄位中，如[檢視判斷清單](#viewing-a-judgment-list)所示。您不必重新產生整個判斷清單，只要將判斷清單的 ID 一併傳送 `POST` 請求至 `_retry` 端點，即可只重試失敗的文件。

#### 端點

```json
POST _plugins/_search_relevance/judgments/{judgment_list_id}/_retry
```

#### 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 描述 |
| :--- | :--- | :--- |
| `judgment_list_id` | 字串 | 您要重試其失敗文件的判斷清單 ID。 |

#### 範例請求

```json
POST _plugins/_search_relevance/judgments/b54f791a-3b02-49cb-a06c-46ab650b2ade/_retry
```
{% include copy-curl.html %}

#### 範例回應

```json
{
  "judgment_id": "b54f791a-3b02-49cb-a06c-46ab650b2ade",
  "status": "RETRYING",
  "message": "Retrying failed documents"
}
```

重試會以非同步方式執行，並且只為先前失敗的文件產生新的評分；已成功的評分則保持不變。回應會立即傳回，其 `status` 為 `RETRYING`。若要追蹤進度，請擷取判斷清單並檢查其 `status`，如 [檢視判斷清單](#viewing-a-judgment-list) 所述。如果個別文件仍無法取得評分（例如，因為 LLM 提供者仍在對請求進行節流），判斷清單的 `status` 會回到 `COMPLETED`——請檢查 `failures` 陣列與 `metadata` 欄位，以查看哪些文件仍未評分。如果重試程序本身失敗（例如，由於內部錯誤），判斷清單的 `status` 會變成 `ERROR`。

#### 狀態值

下表列出判斷清單可能的 `status` 值。

| 狀態 | 描述 |
| :--- | :--- |
| `PROCESSING` | 正在產生判斷清單。 |
| `COMPLETED` | 產生（或重試）已完成。部分文件可能仍未評分：請檢查 `failures` 陣列與 `metadata` 欄位，以確認文件評分。 |
| `RETRYING` | 正在重試先前失敗的文件。 |
| `ERROR` | 重試程序本身在內部失敗。這與個別文件無法取得評分的情況不同，後者仍會產生 `COMPLETED` 狀態。 |

### 自訂提示範本

您可以自訂提示範本，以聚焦於相關性的特定面向：

```json
PUT /_plugins/_search_relevance/judgments
{
  "name": "Custom Prompt Judgment",
  "type": "LLM_JUDGMENT",
  "modelId": "MODEL_ID_HERE",
  "querySetId": "QUERY_SET_ID_HERE",
  "searchConfigurationList": ["SEARCH_CONFIGURATION_ID_HERE"],
  "promptTemplate": "As an e-commerce search expert, evaluate how well these products {% raw %}{{hits}}{% endraw %} match the user's search for '{% raw %}{{queryText}}{% endraw %}'. Consider product relevance, brand reputation, and price competitiveness. Rate each result from 0-1.",
  "llmJudgmentRatingType": "SCORE0_1"
}
```
{% include copy-curl.html %}

### 二元相關性判斷

若要進行較簡單的相關性評估，您可以使用二元（相關／不相關）判斷：

```json
PUT /_plugins/_search_relevance/judgments
{
  "name": "Binary LLM Judgment",
  "type": "LLM_JUDGMENT",
  "modelId": "MODEL_ID_HERE",
  "querySetId": "QUERY_SET_ID_HERE",
  "searchConfigurationList": ["SEARCH_CONFIGURATION_ID_HERE"],
  "llmJudgmentRatingType": "RELEVANT_IRRELEVANT",
  "promptTemplate": "Determine if these search results {% raw %}{{hits}}{% endraw %} are relevant or irrelevant for the query '{% raw %}{{queryText}}{% endraw %}'. Consider exact matches and semantic relevance."
}
```
{% include copy-curl.html %}

### 使用不同的 LLM 提供者

LLM-as-a-Judge 可搭配任何您能透過 [ML Commons 連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/) 連線的 LLM 提供者運作。目前有適用於 OpenAI、Azure OpenAI、DeepSeek、Ollama、Google Gemini 與 Amazon Bedrock 的藍圖。如需詳細資訊，請參閱 [OpenSearch 提供的連接器藍圖]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/supported-connectors/#llm-judgment-blueprints-for-search-relevance-workbench)。

#### Amazon Bedrock 範例

下列範例會為 Amazon Bedrock 上的 Anthropic Claude 模型建立連接器：

```json
POST /_plugins/_ml/connectors/_create
{
    "name": "Amazon Bedrock Anthropic Claude",
    "description": "Anthropic Claude via Bedrock for SRW LLM judgments",
    "version": 1,
    "protocol": "aws_sigv4",
    "credential": {
        "access_key": "<YOUR AWS ACCESS KEY>",
        "secret_key": "<YOUR AWS SECRET KEY>"
    },
    "parameters": {
        "region": "<YOUR AWS REGION>",  // example: us-east-1
        "service_name": "bedrock",
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 8000,
        "model": "<INFERENCE_PROFILE_ID>"  // example: us.anthropic.claude-haiku-4-5-20251001-v1:0
    },
    "client_config": {
        "max_retry_times": 3,
        "retry_backoff_policy": "exponential_full_jitter"
    },
    "actions": [
        {
            "action_type": "predict",
            "method": "POST",
            "headers": {
                "content-type": "application/json"
            },
            "url": "https://bedrock-runtime.${parameters.region}.amazonaws.com/model/${parameters.model}/invoke",
            "request_body": "{\"anthropic_version\":\"${parameters.anthropic_version}\",\"max_tokens\":${parameters.max_tokens},\"system\":\"${parameters.system_prompt}\",\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"${parameters.user_prompt}\"}]}]}",
            "post_process_function": "def text = params.content[0].text; return '{\"name\":\"response\",\"dataAsMap\":{\"response\":\"' + escape(text) + '\"}}'"
        }
    ]
}
```
{% include copy-curl.html %}

## 隱含判斷

隱含判斷衍生自過去的使用者互動。SRW 支援 Clicks Over Expected Clicks（COEC）點擊模型，此模型使用*曝光*與*點擊*訊號來計算判斷。

輸入資料必須遵循 [UBI 索引結構描述]({{site.url}}{{site.baseurl}}/search-plugins/ubi/schemas/)。COEC 會使用 `ubi_events` 索引中 `action_name` 為 `impression` 或 `click` 的每個事件。請使用 `ubiEventsIndex` 參數，從名稱不同的索引讀取。

COEC 會依據 `ubi_events` 中的所有事件，將該排名觀察到的點擊總數除以曝光總數，藉此計算每個排名的預期點閱率（CTR）。此比率代表該位置的預期 CTR。

對於查詢後顯示在命中清單中的每份文件，該排名的平均 CTR 會作為查詢-文件配對的預期值。COEC 會計算查詢-文件配對的實際 CTR，再除以這個以排名為基礎的預期 CTR。因此，CTR 高於該排名平均值的查詢-文件配對，其判斷值會大於 1。反之，如果 CTR 低於平均值，判斷值會低於 1。

視追蹤實作而定，單一查詢的多次點擊可能會記錄在 `ubi_events` 索引中。因此，平均 CTR 有時可能超過 1（或 100%）。
{: .note}

對於出現在不同位置的查詢-文件觀察，所有曝光與點擊都會被假設發生在最低（最佳）位置。這種彙總方式會使最終判斷偏向較低的值，反映出排名較高的結果通常會獲得較高 CTR 的常見趨勢。
{: .note}

### 範例請求

下列範例使用 COEC 點擊模型建立隱含判斷清單：

```json
PUT _plugins/_search_relevance/judgments
{
  "name": "Implicit Judgments",
  "clickModel": "coec",
  "type": "UBI_JUDGMENT",
  "maxRank": 20
}
```
{% include copy-curl.html %}

### 請求本文欄位

下表列出建立隱含判斷的參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `name` | 字串 | 判斷清單的名稱。 |
| `clickModel` | 字串 | 用來計算隱含判斷的模型。僅支援 `coec`（點擊數除以預期點擊數）。 |
| `type` | 字串 | 設為 `UBI_JUDGMENT`。 |
| `maxRank` | 整數 | 將事件納入判斷計算時所考量的最大排名。 |
| `startDate` | 日期 | 選用的起始日期，自此日期起的行為資料事件會納入隱含判斷的產生。格式為 `yyyy-MM-dd`。 |
| `endDate` | 日期 | 選用的結束日期，直到此日期為止的行為資料事件會納入隱含判斷的產生。格式為 `yyyy-MM-dd`。 |
| `ubiEventsIndex` | 字串 | 包含要分析之 UBI 事件的索引選用名稱。預設為 `ubi_events`。當 UBI 事件儲存在名稱不同的索引中時，請指定此參數。 |

## 匯入判斷

您可能已有用來產生判斷的外部流程。無論判斷類型或產生方式為何，您都可以將判斷匯入 SRW。

### 範例請求

下列範例匯入兩個查詢的一組判斷：

```json
PUT _plugins/_search_relevance/judgments
{
  "name": "Imported Judgments",
  "description": "Judgments generated outside SRW",
  "type": "IMPORT_JUDGMENT",
  "judgmentRatings": [
    {
      "query": "red dress",
        "ratings": [
          {
                    "docId": "B077ZJXCTS",
                    "rating": "3.000"
          },
          {
                    "docId": "B071S6LTJJ",
                    "rating": "2.000"
          },
          {
                    "docId": "B01IDSPDJI",
                    "rating": "2.000"
          },
          {
                    "docId": "B07QRCGL3G",
                    "rating": "0.000"
          },
          {
                    "docId": "B074V6Q1DR",
                    "rating": "1.000"
          }
        ]
      },
      {
        "query": "blue jeans",
        "ratings": [
          {
                    "docId": "B07L9V4Y98",
                    "rating": "0.000"
          },
          {
                    "docId": "B01N0DSRJC",
                    "rating": "1.000"
          },
          {
                    "docId": "B001CRAWCQ",
                    "rating": "1.000"
          },
          {
                    "docId": "B075DGJZRM",
                    "rating": "2.000"
          },
          {
                    "docId": "B009ZD297U",
                    "rating": "2.000"
          }
        ]
      }
  ]
}
```
{% include copy-curl.html %}

### 請求本文欄位

下表列出匯入判斷的參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `name` | 字串 | 判斷清單的名稱。 |
| `description` | 字串 | 判斷清單的選用說明。 |
| `type` | 字串 | 設為 `IMPORT_JUDGMENT`。 |
| `judgmentRatings` | 陣列 | 包含判斷的 JSON 物件清單。判斷依查詢分組，每個查詢包含一個巢狀對應表，其中文件 ID（`docId`）為鍵，其浮點數評分為值。 |

## 管理判斷清單

您可以使用下列 API 擷取或刪除判斷清單。

### 檢視判斷清單

依 ID 擷取判斷清單。

#### 端點

```json
GET _plugins/_search_relevance/judgments/{judgment_list_id}
```

#### 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `judgment_list_id` | 字串 | 要擷取的判斷清單 ID。 |

#### 範例請求

```json
GET _plugins/_search_relevance/judgments/b54f791a-3b02-49cb-a06c-46ab650b2ade
```
{% include copy-curl.html %}

#### 範例回應

<details open markdown="block">
<summary>
    回應
</summary>

```json
{
  "took": 36,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": "search-relevance-judgment",
        "_id": "b54f791a-3b02-49cb-a06c-46ab650b2ade",
        "_score": 1,
        "_source": {
          "id": "b54f791a-3b02-49cb-a06c-46ab650b2ade",
          "timestamp": "2025-06-11T06:07:23.766Z",
          "name": "LLM Judgments",
          "status": "COMPLETED",
          "type": "LLM_JUDGMENT",
          "metadata": {
            "totalQueries": 2,
            "successfulQueries": 1,
            "failedQueries": 1,
            "lastFailureReason": "Rate limit exceeded"
          },
          "judgmentRatings": [
            {
              "query": "red dress",
              "ratings": [
                {
                  "rating": "3.000",
                  "docId": "B077ZJXCTS"
                },
                {
                  "rating": "2.000",
                  "docId": "B071S6LTJJ"
                },
                {
                  "rating": "0.000",
                  "docId": "B07QRCGL3G"
                },
                {
                  "rating": "1.000",
                  "docId": "B074V6Q1DR"
                }
              ],
              "failures": [
                {
                  "docId": "B01IDSPDJI"
                }
              ]
            },
            {
              "query": "blue jeans",
              "ratings": [
                {
                  "rating": "0.000",
                  "docId": "B07L9V4Y98"
                },
                {
                  "rating": "1.000",
                  "docId": "B01N0DSRJC"
                },
                {
                  "rating": "1.000",
                  "docId": "B001CRAWCQ"
                },
                {
                  "rating": "2.000",
                  "docId": "B075DGJZRM"
                },
                {
                  "rating": "2.000",
                  "docId": "B009ZD297U"
                }
              ]
            }
          ]
        }
      }
    ]
  }
}
```

</details>

未評分的文件會出現在每個查詢的 `failures` 陣列中。該次執行的整體計數會出現在判斷清單的 `metadata` 欄位中。若只要重試 `LLM_JUDGMENT` 清單中失敗的文件，請參閱[重試失敗的文件](#retrying-failed-documents)。

### 刪除判斷清單

依 ID 刪除判斷清單。

#### 端點

```json
DELETE _plugins/_search_relevance/judgments/{judgment_list_id}
```

#### 範例請求

```json
DELETE _plugins/_search_relevance/judgments/b54f791a-3b02-49cb-a06c-46ab650b2ade
```
{% include copy-curl.html %}

#### 範例回應

```json
{
  "_index": "search-relevance-judgment",
  "_id": "b54f791a-3b02-49cb-a06c-46ab650b2ade",
  "_version": 3,
  "result": "deleted",
  "forced_refresh": true,
  "_shards": {
    "total": 2,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 156,
  "_primary_term": 1
}
```

### 搜尋判斷清單

使用 Query DSL 搜尋判斷清單。回應預設會排除 `judgmentRatings.ratings`；若要包含它，請在查詢中指定 `_source` 欄位。

#### 端點

```json
GET _plugins/_search_relevance/judgments/_search
POST _plugins/_search_relevance/judgments/_search
```

#### 範例請求

以下範例會搜尋包含精確查詢 `red dress` 的判斷清單：

```json
GET _plugins/_search_relevance/judgments/_search
{
  "query": {
    "nested": {
      "path": "judgmentRatings",
      "query": {
        "match_phrase": {
          "judgmentRatings.query": "red dress"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

#### 範例回應

```json
{
  "took": 29,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 4.5558767,
    "hits": [
      {
        "_index": "search-relevance-judgment",
        "_id": "505d00cf-2fce-422b-bb97-2e3a95ce9446",
        "_score": 4.5558767,
        "_source": {
          "metadata": {},
          "name": "Imported Judgments",
          "judgmentRatings": [
            {
              "query": "red dress"
            },
            {
              "query": "blue jeans"
            }
          ],
          "id": "505d00cf-2fce-422b-bb97-2e3a95ce9446",
          "type": "IMPORT_JUDGMENT",
          "timestamp": "2026-01-28T18:16:44.218Z",
          "status": "COMPLETED"
        }
      }
    ]
  }
}
```

## 相關文件

- [使用 LLM-as-a-Judge 進行搜尋相關性評估]({{site.url}}{{site.baseurl}}/tutorials/llm-as-a-judge-tutorial/)