---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "動態標頭替換"
has_children: false
nav_order: 70
parent: Connectors
grand_parent: Connecting to externally hosted models
great_grand_parent: Integrating ML models
---

# 動態標頭替換
**自 3.7 版起導入**
{: .label .label-purple }

預設情況下，連接器標頭會在建立連接器時解析一次。動態連接器標頭可讓您在標頭值中使用 `${parameters.*}` 預留位置，以便在預測時替換每個請求的值。這有助於將交易 ID、關聯 ID 或追蹤權杖等請求範圍的中繼資料，傳遞至外部託管的模型端點。

## 設定動態標頭

若要設定動態標頭，請在連接器的 `actions[].headers` 欄位中，以 `${parameters.*}` 預留位置定義標頭。您也可以選擇在頂層 `parameters` 欄位中，為參數設定預設值。

下列範例使用預留位置端點 `api.example.com`。連接器 URL 必須符合 `plugins.ml_commons.trusted_connector_endpoints_regex` 中的模式，因此請將端點替換為您模型的端點，或將其加入受信任端點。如需詳細資訊，請參閱[新增受信任端點]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#adding-trusted-endpoints)。

若要建立包含動態標頭的連接器，請傳送下列請求：

```json
POST /_plugins/_ml/connectors/_create
{
  "name": "My connector",
  "description": "Connector with dynamic headers",
  "version": 1,
  "protocol": "http",
  "parameters": {
    "endpoint": "api.example.com",
    "request_id": "default-request-id"
  },
  "credential": {
    "api_key": "test-api-key"
  },
  "actions": [{
    "action_type": "predict",
    "method": "POST",
    "url": "https://${parameters.endpoint}/predict",
    "headers": {
      "Authorization": "${credential.api_key}",
      "X-Test-Request-Id": "${parameters.request_id}"
    },
    "request_body": "{ \"input\": \"${parameters.input}\" }"
  }]
}
```
{% include copy-curl.html %}

在預測時，請在 `_predict` 請求的 `parameters` 欄位中傳遞執行階段值：

```json
POST /_plugins/_ml/models/{model_id}/_predict
{
  "parameters": {
    "request_id": "request-123",
    "input": "hello world"
  }
}
```
{% include copy-curl.html %}

傳送至遠端端點的最終 HTTP 請求會包含已替換的標頭：

```json
POST https://api.example.com/predict
Authorization: test-api-key
X-Test-Request-Id: request-123
```

若未提供執行階段值，且連接器的 `parameters` 欄位未設定預設值，預測請求會遭到拒絕並傳回 400 錯誤。若要避免此情況，請在連接器的 `parameters` 欄位中為參數定義預設值。若未提供執行階段值，則會使用預設值。

## 安全性限制

下列標頭不得包含 `${parameters.*}` 預留位置。若使用這些預留位置，在建立或更新連接器時會傳回 400 錯誤。驗證標頭請改用 `${credential.*}`：

- 認證資訊標頭：
  - `Authorization`
  - `Proxy-Authorization`
  - `Cookie`
  - `X-API-Key`
  - `X-Auth-Token`
  - `X-Auth-Header`

- IP 與主機偽造標頭：
  - `Host`
  - `X-Forwarded-Host`
  - `X-Forwarded-Server`
  - `X-Forwarded-For`
  - `Forwarded`
  - `X-Real-IP`
  - `X-Client-IP`
  - `CF-Connecting-IP`
  - `True-Client-IP`
  - `X-Originating-IP`

## 執行階段驗證

在替換之前，OpenSearch 會轉義 `_predict` 請求中參數值裡的特殊字元。執行階段值中的換行傳到標頭時，會變成 `\n` 這兩個字元，其他控制字元則會以 `\u0001` 這類轉義序列傳入。下列值在替換時不會轉義：

- `_predict` 請求的 `no_escape_params` 參數中所列參數的值
- 有效 JSON 物件或陣列的值
- 連接器 `parameters` 欄位中的預設值

在預測時，已替換的標頭值會在請求傳送至模型端點之前進行驗證。若預測請求的標頭未通過下列任一項檢查，會傳回 400 錯誤：

- 含有歸位字元 (`\r`)、換行字元 (`\n`) 或其他控制字元（`0x00–0x1F`，tab 除外，以及 `0x7F`）的標頭值會遭到拒絕，以防止 HTTP 回應分割。由於執行階段值會經過轉義，此規則僅適用於未經轉義即替換的值。
- 每個標頭（包含其名稱與值）不得超過 8 KB（8,192 個字元）。
- 所有標頭名稱與值的合計大小不得超過 64 KB（65,536 個字元）。

大小限制適用於轉義後的值，因此轉義序列會計入限制。例如，執行階段值中的 `"` 字元會計為兩個字元（`\"`）。

## 後續步驟

- 如需所有連接器欄位的說明，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。
- 如需向連接器提供驗證認證資訊的說明，請參閱[連接器驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connector-authentication/)中適用於您平台通訊協定的驗證方法。
