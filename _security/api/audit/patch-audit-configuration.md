---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "修補稽核組態"
parent: Audit log APIs
grand_parent: Security APIs
nav_order: 20
---

# 修補稽核組態 API
**自 1.0 版推出**
{: .label .label-purple }

更新稽核組態中指定的欄位。此方法需要一項操作、一個路徑與一個值，才能完成有效的請求。如需使用 `PATCH` 方法的詳細資訊，請參閱 Wikipedia 上的 [修補資源](https://en.wikipedia.org/wiki/PATCH_%28HTTP%29#Patching_resources) 說明。

使用 `PATCH` 方法時，使用者也必須具備包含加密用管理員憑證的安全性組態。如需進一步了解這些憑證，請參閱 [設定管理員憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/#configuring-admin-certificates)。

<!-- spec_insert_start
api: security.patch_audit_configuration
component: endpoints
-->
## 端點
```json
PATCH /_plugins/_security/api/audit
```
<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等候組態寫入與重新載入完成。當值為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求範例

```json
PATCH _plugins/_security/api/audit
[
  {
    "op": "replace",
    "path": "/config/audit/enable_rest",
    "value": true
  }
]
```
{% include copy-curl.html security=true %}

## 回應範例

```json
{
  "status": "OK",
  "message": "No updates required"
}
```

```bash
HTTP/1.1 200 OK
content-type: application/json; charset=UTF-8
content-length: 45
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而不是已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。

## 回應本文欄位

回應本文是具有下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `status` | 字串 | 請求的狀態。成功的請求會傳回 `OK`。 |
| `message` | 字串 | 描述操作結果的訊息。 |
| `task` | 字串 | 執行更新之工作的 ID。當 `wait_for_completion` 為 `false` 時會傳回此欄位，而不傳回 `status` 與 `message`。 |
