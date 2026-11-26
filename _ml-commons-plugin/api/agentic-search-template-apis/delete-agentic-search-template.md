---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "刪除代理式搜尋範本"
parent: Agentic search template APIs
grand_parent: ML APIs
nav_order: 50
---

# 刪除代理式搜尋範本 API
**於 3.10 版推出**
{: .label .label-purple }

這是實驗性功能，不建議在正式環境中使用。若要了解此功能的進度更新，或想留下意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

使用此 API 刪除已註冊的代理式搜尋範本。刪除代理式搜尋範本不會刪除已儲存的指令碼。

## 端點

```json
DELETE /_plugins/_ml/agentic_search_templates/{template_id}
```

## 路徑參數

下表列出可用的路徑參數。

參數 | 資料類型 | 必要/選用 | 說明
:--- | :--- | :--- | :---
`template_id` | 字串 | 必要 | 要刪除的代理式搜尋範本 ID。

## 請求範例

```json
DELETE /_plugins/_ml/agentic_search_templates/similar_search
```
{% include copy-curl.html %}

## 回應範例

```json
{
  "template_id": "similar_search",
  "status": "deleted"
}
```

若範本尚未註冊，API 會傳回 `404` 錯誤。

## 必要權限

若您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:admin/opensearch/ml/agentic_search_templates/delete`。
