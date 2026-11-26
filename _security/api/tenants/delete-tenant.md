---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "刪除租用戶"
parent: Tenant APIs
grand_parent: Security APIs
nav_order: 40
---

# 刪除租用戶 API
**1.0 版導入**
{: .label .label-purple }

刪除指定的租用戶。

<!-- spec_insert_start
api: security.delete_tenant
component: endpoints
-->
## 端點
```json
DELETE /_plugins/_security/api/tenants/{tenant}
```
<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求範例

```json
DELETE _plugins/_security/api/tenants/test-tenant
```
{% include copy-curl.html security=true %}

## 回應範例

```json
{
  "status": "OK",
  "message": "'test-tenant' deleted."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而不是已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 處理組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
