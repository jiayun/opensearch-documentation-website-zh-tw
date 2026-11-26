---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "列出代理搜尋範本"
parent: Agentic search template APIs
grand_parent: ML APIs
nav_order: 40
---

# 列出代理搜尋範本 API
**3.10 版新增**
{: .label .label-purple }

這是一項實驗性功能，不建議在正式環境中使用。如需掌握此功能的最新進度或提供意見反應，請參閱相關的 [GitHub issue](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

使用此 API 來列出已註冊的代理搜尋範本。

## 端點

```json
GET /_plugins/_ml/agentic_search_templates
```

## 查詢參數

下表列出可用的查詢參數。

參數 | 資料類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`from` | 整數 | 選用 | 分頁的起始索引。必須為非負數。預設為 `0`。
`size` | 整數 | 選用 | 要傳回的範本數量上限。有效值為 1--1000。預設為 `10`。

## 請求範例

```json
GET /_plugins/_ml/agentic_search_templates?from=0&size=10
```
{% include copy-curl.html %}

## 回應範例

以下回應列出單一已註冊的範本：

```json
{
  "total": 1,
  "templates": [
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
  ]
}
```

## 回應本文欄位

下表列出所有回應本文欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`total` | 長整數 | 已註冊範本的總數。
`templates` | 陣列 | 所請求頁面上的範本。每個範本皆包含[取得代理搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/get-agentic-search-template/#response-body-fields) 中所述的欄位。

## 必要權限

如果您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:admin/opensearch/ml/agentic_search_templates/list`。
