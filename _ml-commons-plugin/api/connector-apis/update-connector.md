---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "更新連接器"
parent: Connector APIs
grand_parent: ML APIs
nav_order: 27
---

# Update Connector API
**於 2.12 版推出**
{: .label .label-purple }

使用此 API 根據連接器 ID 更新獨立連接器。若要更新在特定模型內建立的連接器，請使用 [Update Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/update-model/)。

在更新獨立連接器之前，您必須先取消部署所有使用該連接器的模型。如需取消部署模型的相關資訊，請參閱 [Undeploy Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/undeploy-model/)。
{: .note}

使用此 API，您可以更新[請求欄位](#request-body-fields)一節所列的連接器欄位，以及為連接器新增選用欄位。您無法使用此 API 從連接器中刪除欄位。

如需此 API 的使用者存取權限相關資訊，請參閱[模型存取控制注意事項]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/index/#model-access-control-considerations)。

## 端點

```json
PUT /_plugins/_ml/connectors/{connector_id}
```

## 請求本文欄位

下表列出可更新的欄位。如需所有連接器欄位的詳細資訊，請參閱 [Create Connector API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#request-body-fields)。

| 欄位 | 資料類型 | 說明 |
| :---  |:------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `name` | 字串 | 連接器的名稱。 |
| `description` | 字串 | 連接器的說明。 |
| `version` | 整數 | 連接器版本。 |
| `protocol` | 字串 | 連線使用的通訊協定。對於 AWS 服務（例如 Amazon SageMaker 與 Amazon Bedrock），請使用 `aws_sigv4`。對於所有其他服務，請使用 `http`。 |
| `parameters` | JSON 物件 | 預設連接器參數，包括 `endpoint` 與 `model`。此欄位中包含的任何參數，皆可由預測請求中指定的參數覆寫。 |
| `credential` | JSON 物件 | 定義連線至所選端點所需的任何認證資訊變數。OpenSearch 使用 **AES/GCM/NoPadding** 對稱式加密來加密您的認證資訊。當首次啟動與叢集的連線時，OpenSearch 會建立一個隨機的 32 位元組加密金鑰，並保存在 OpenSearch 的系統索引中。因此，您不需要手動設定加密金鑰。 |
| `actions` | JSON 陣列 | 連接器支援的操作。每個物件定義 OpenSearch 針對單一操作（例如 `predict`）傳送的 HTTP 請求。如需各物件的欄位說明，請參閱 [actions 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-actions-object)。 |
| `backend_roles` | JSON 陣列 | OpenSearch 後端角色清單。如需設定後端角色的詳細資訊，請參閱[將後端角色指派給使用者]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control#assigning-backend-roles-to-users)。 |
| `add_all_backend_roles` | 布林值 | 更新連接器時無效。若要變更連接器的後端角色，請在 `backend_roles` 中指定。 |
| `client_config` | JSON 物件 | 用戶端組態物件，用於控制連線限制、逾時、重試次數及 TLS 選項。如需詳細資訊，請參閱 [client_config 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/create-connector/#the-client_config-object)。 |
| `access_mode` | 字串 | 設定連接器的存取模式，可為 `public`、`restricted` 或 `private`。若省略，連接器會保留目前的存取模式。如需 `access_mode` 的詳細資訊，請參閱[模型群組]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control#model-groups)。 |
| `parameters.skip_validating_missing_parameters`  | 布林值 | 設為 `true` 時，此選項允許您使用連接器傳送請求，而不驗證任何缺少的參數。預設為 `false`。 |



## 請求範例

```json
PUT /_plugins/_ml/connectors/u3DEbI0BfUsSoeNTti-1
{
  "description": "The connector to public OpenAI model service for gpt-4o-mini"
}
```
{% include copy-curl.html %}

## 回應範例

```json
{
  "_index": ".plugins-ml-connector",
  "_id": "u3DEbI0BfUsSoeNTti-1",
  "_version": 2,
  "result": "updated",
  "forced_refresh": true,
  "_shards": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 2,
  "_primary_term": 1
}
```