---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新租用戶"
parent: Tenant APIs
grand_parent: Security APIs
nav_order: 10
---

# 建立或更新租用戶 API
**自 1.0 版導入**
{: .label .label-purple }

建立或取代指定的租用戶。

<!-- spec_insert_start
api: security.create_tenant
component: endpoints
-->
## 端點
```json
PUT /_plugins/_security/api/tenants/{tenant}
```
<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當值為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要項目。其內容為包含下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `description` | 字串 | 租用戶的說明。 | 否 |

## 請求範例

```json
PUT _plugins/_security/api/tenants/test-tenant
{
  "description": "A tenant for the test team."
}
```
{% include copy-curl.html security=true %}

## 回應範例

```json
{
  "status": "CREATED",
  "message": "'test-tenant' created."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應會包含工作 ID，而非已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

請使用 [Get Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取該工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
