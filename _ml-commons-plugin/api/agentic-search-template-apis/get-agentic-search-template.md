---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "取得代理搜尋範本"
parent: Agentic search template APIs
grand_parent: ML APIs
nav_order: 30
---

# 取得代理搜尋範本 API
**3.10 版導入**
{: .label .label-purple }

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想留下意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

使用此 API 可取得已註冊的代理搜尋範本，包括其參數結構描述。

## 端點

```json
GET /_plugins/_ml/agentic_search_templates/{template_id}
```

## 路徑參數

下表列出可用的路徑參數。

參數 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`template_id` | 字串 | 必要 | 要取得的代理搜尋範本 ID。

## 請求範例

```json
GET /_plugins/_ml/agentic_search_templates/similar_search
```
{% include copy-curl.html %}

## 回應範例

下列回應對應於 [註冊代理搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/#example-request-provide-the-parameter-schema) 範例中，以所提供的參數結構描述註冊的範本：

```json
{
  "template_id": "similar_search",
  "index_binding": "products",
  "description": "Fuzzy search for products similar to a name",
  "param_schema": {
    "query_text": {
      "type": "string",
      "required": true,
      "description": "The product name to match. May contain misspellings."
    }
  },
  "created_time": 1792716795385,
  "last_updated_time": 1792716795385
}
```

若範本尚未註冊，此 API 會傳回 `404` 錯誤。

## 回應本文欄位

下表列出所有回應本文欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`template_id` | 字串 | 代理搜尋範本 ID，同時也是已儲存指令碼的 ID。
`index_binding` | 字串 | 範本所搜尋的索引。
`description` | 字串 | 範本說明（若已提供或衍生而來）。
`param_schema` | 物件 | 參數結構描述。請參閱 [`param_schema` 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/#the-param_schema-object)。
`created_time` | 長整數 | 範本註冊的時間，以 epoch 毫秒表示。
`last_updated_time` | 長整數 | 範本上次更新的時間，以 epoch 毫秒表示。
`created_by` | 字串 | 註冊範本的使用者。僅在啟用 Security 外掛程式時才會出現。

## 必要權限

若您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:admin/opensearch/ml/agentic_search_templates/get`。
