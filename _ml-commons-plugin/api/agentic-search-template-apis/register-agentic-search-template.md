---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "註冊代理搜尋範本"
parent: Agentic search template APIs
grand_parent: ML APIs
nav_order: 10
---

# 註冊代理搜尋範本 API
**3.10 版推出**
{: .label .label-purple }

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想提供意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

使用此 API 註冊供代理搜尋使用的已儲存搜尋範本。註冊之前，請先使用 [建立或更新已儲存指令碼 API]({{site.url}}{{site.baseurl}}/api-reference/script-apis/create-stored-script/) 儲存範本。

註冊期間，OpenSearch 會讀取已儲存的範本與索引對應，推導參數結構描述（除非您自行提供），並驗證範本在填入所有參數時，以及只填入必要參數時，都能轉譯為有效的 JSON。未通過此驗證的範本，OpenSearch 會予以拒絕。

## 端點

```json
POST /_plugins/_ml/agentic_search_templates
```

## 請求本文欄位

下表列出可用的請求本文欄位。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`template_id` | 字串 | 必要 | 使用 `PUT _scripts/<template_id>` 儲存的搜尋範本 ID。同時用作代理搜尋範本 ID。
`index` | 字串 | 必要 | 範本所搜尋的索引。[`SearchTemplateFillTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/) 僅在搜尋此索引，或搜尋會解析為其中索引的別名或索引模式時，才使用此範本。關於 OpenSearch Agent Server 如何使用此索引，請參閱 [在 Agent Server 中填入範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/agent-server/#step-1-create-a-connector-to-the-agent-server)。
`description` | 字串 | 選用 | 說明範本搜尋內容的描述。用於在多個範本之間做選擇。如果同時省略 `description` 與 `param_schema`，OpenSearch 會嘗試從範本推導描述。
`param_schema` | 物件 | 選用 | 參數結構描述。若省略，OpenSearch 會從範本與索引對應推導。若已提供，則依傳送的內容原樣儲存，且每個參數都必須出現在範本中。請參閱 [`param_schema` 物件](#the-param_schema-object)。

### param_schema 物件

`param_schema` 物件會將每個範本參數對應到具有下列欄位的物件。

欄位 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`type` | 字串 | 必要 | 參數類型。推導所得的結構描述使用 `string`、`number`、`boolean` 或 `array`。`array` 參數會以原始 JSON 字串傳遞，且必須使用三重大括號（`{% raw %}{{{param}}}{% endraw %}`）轉譯。
`required` | 布林值 | 選用 | LLM 是否必須提供此參數。預設為 `false`。
`enum` | 陣列 | 選用 | 允許的值。每個值都必須符合 `type`：`number` 為數字，`boolean` 為布林值，其餘為字串。若參數名稱為 `field` 或 `sort_by`，或名稱結尾為 `_field`，推導所得的結構描述會從索引對應的欄位名稱取得允許的值。當參數設定排序欄位時，只會列出可排序的欄位；例如，會省略 `text` 欄位，但會納入其 `keyword` 子欄位。
`description` | 字串 | 選用 | 向 LLM 說明此參數。
`source` | 字串 | 選用 | 當 `enum` 包含索引對應的欄位名稱時，在推導所得的結構描述中設為 `mapping`。

## 範例請求：推導參數結構描述

```json
POST /_plugins/_ml/agentic_search_templates
{
  "template_id": "product_search",
  "index": "products",
  "description": "Product search by title with an optional category filter and an optional descending sort"
}
```
{% include copy-curl.html %}

## 範例請求：提供參數結構描述

```json
POST /_plugins/_ml/agentic_search_templates
{
  "template_id": "similar_search",
  "index": "products",
  "description": "Fuzzy search for products similar to a name",
  "param_schema": {
    "query_text": {
      "type": "string",
      "required": true,
      "description": "The product name to match. May contain misspellings."
    }
  }
}
```
{% include copy-curl.html %}

## 範例回應

```json
{
  "template_id": "similar_search",
  "status": "created"
}
```

如果已註冊相同 ID 的代理搜尋範本，API 會傳回 `409` 錯誤。如果指定的 ID 沒有已儲存的指令碼，API 會傳回 `400` 錯誤。

## 必要權限

如果您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:admin/opensearch/ml/agentic_search_templates/register`。因為 OpenSearch 會以呼叫使用者的身分讀取已儲存的指令碼與索引，您還需要對指定索引具備 `cluster:admin/script/get` 與 `indices:admin/get`。

## 相關文件

- [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)
- [搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/)
