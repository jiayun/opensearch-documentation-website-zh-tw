---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "更新代理式搜尋範本"
parent: Agentic search template APIs
grand_parent: ML APIs
nav_order: 20
---

# 更新代理式搜尋範本 API
**3.10 版導入**
{: .label .label-purple }

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想提供意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

使用此 API 可更新已註冊代理式搜尋範本的描述或參數結構描述。若要變更查詢本身，請更新已儲存的指令碼。若要變更範本所搜尋的索引，請刪除範本並重新註冊。

OpenSearch Agent Server 會將每個範本的參數結構描述快取 60 秒，因此更新最多可能需要 60 秒才會送達代理程式伺服器。

## 端點

```json
PUT /_plugins/_ml/agentic_search_templates/{template_id}
```

## 路徑參數

下表列出可用的路徑參數。

參數 | 資料類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`template_id` | 字串 | 必要 | 要更新的代理式搜尋範本 ID。

## 請求本文欄位

下表列出可用的請求本文欄位。

欄位 | 資料類型 | 必要／選用 | 說明
:--- | :--- | :--- | :---
`description` | 字串 | 選用 | 範本搜尋內容的描述。
`param_schema` | 物件 | 選用 | 參數結構描述的變更。對於您指定的每個參數，您提供的欄位會取代已儲存的欄位，其他欄位則維持不變。您無法新增不在已儲存結構描述中的參數。OpenSearch 會在儲存前，依據範本驗證合併後的結構描述。請參閱 [`param_schema` 物件]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/#the-param_schema-object)。

## 範例請求

下列請求會將為 `product_search` 範本衍生的 `sort_by` 參數限制為 `price` 欄位，並使該參數的其他欄位維持不變：

```json
PUT /_plugins/_ml/agentic_search_templates/product_search
{
  "param_schema": {
    "sort_by": {
      "enum": ["price"]
    }
  }
}
```
{% include copy-curl.html %}

## 範例回應

```json
{
  "_index": ".plugins-ml-agentic-search-templates",
  "_id": "product_search",
  "_version": 2,
  "result": "updated",
  "forced_refresh": true,
  "_shards": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 1,
  "_primary_term": 1
}
```

如果範本尚未註冊，API 會傳回 `404` 錯誤。如果合併後的結構描述無效，或範本無法據此轉譯出有效的 JSON，API 會傳回 `400` 錯誤。

## 必要權限

如果您使用 Security 外掛程式，請確認您具有適當的權限：`cluster:admin/opensearch/ml/agentic_search_templates/update`。
