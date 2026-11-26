---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "更新稽核組態"
parent: Audit log APIs
grand_parent: Security APIs
nav_order: 10
---

# 更新稽核組態 API
**1.0 版導入**
{: .label .label-purple }

開啟或關閉稽核記錄，並取代稽核記錄與合規組態。

如需進一步了解如何使用稽核記錄追蹤對叢集的存取，請參閱 [稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/index/)。

請先在 `config/opensearch-security` 目錄的 `audit.yml` 檔案中設定稽核記錄。之後請使用此 API 或 OpenSearch Dashboards 變更組態。
{: .note}

<!-- spec_insert_start
api: security.update_audit_configuration
component: endpoints
-->
## 端點
```json
PUT /_plugins/_security/api/audit/config
```
<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當值為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。其為包含下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `enabled` | 布林值 | 是否開啟稽核記錄。預設為 `true`。 |
| `audit` | 物件 | 稽核記錄組態。 |
| `audit.enable_rest` | 布林值 | 是否稽核 REST 層的請求。預設為 `true`。 |
| `audit.enable_transport` | 布林值 | 是否稽核傳輸層的請求。預設為 `true`。 |
| `audit.disabled_rest_categories` | 字串陣列 | 要從 REST 層稽核排除的類別。預設為 `["AUTHENTICATED", "GRANTED_PRIVILEGES"]`。 |
| `audit.disabled_transport_categories` | 字串陣列 | 要從傳輸層稽核排除的類別。預設為 `["AUTHENTICATED", "GRANTED_PRIVILEGES"]`。 |
| `audit.ignore_users` | 字串陣列 | 要從稽核排除的使用者。支援萬用字元模式，例如 `["test-user", "employee-*"]`。 |
| `audit.ignore_requests` | 字串陣列 | 要從稽核排除的請求。支援萬用字元模式，例如 `["indices:data/read/*", "SearchRequest"]`。 |
| `audit.log_request_body` | 布林值 | 是否在可用時，為 REST 層與傳輸層納入請求本文。預設為 `true`。 |
| `audit.resolve_indices` | 布林值 | 是否記錄請求所影響的所有索引，並解析別名、萬用字元與日期模式。預設為 `true`。 |
| `audit.resolve_bulk_requests` | 布林值 | 是否記錄大量請求中的個別操作。預設為 `false`。 |
| `audit.exclude_sensitive_headers` | 布林值 | 是否從記錄中省略敏感標頭。預設為 `true`。 |
| `compliance` | 物件 | 合規記錄組態。 |
| `compliance.enabled` | 布林值 | 是否開啟合規記錄。預設為 `true`。 |
| `compliance.write_log_diffs` | 布林值 | 是否僅記錄文件更新的差異。預設為 `false`。 |
| `compliance.read_watched_fields` | 物件 | 要針對讀取事件監視的索引與欄位。索引名稱與欄位名稱皆支援萬用字元模式。 |
| `compliance.read_ignore_users` | 字串陣列 | 讀取事件要忽略的使用者。支援萬用字元模式，例如 `["test-user", "employee-*"]`。 |
| `compliance.read_metadata_only` | 布林值 | 是否僅記錄讀取事件的文件中繼資料。預設為 `true`。 |
| `compliance.write_watched_indices` | 字串陣列 | 要監視寫入事件的索引。支援萬用字元模式，例如 `["logs-*"]`。 |
| `compliance.write_ignore_users` | 字串陣列 | 寫入事件要忽略的使用者。支援萬用字元模式，例如 `["test-user", "employee-*"]`。 |
| `compliance.write_metadata_only` | 布林值 | 是否僅記錄寫入事件的文件中繼資料。預設為 `true`。 |
| `compliance.external_config` | 布林值 | 是否記錄節點的外部組態檔案。預設為 `false`。 |
| `compliance.internal_config` | 布林值 | 是否記錄內部安全性組態的更新。預設為 `true`。 |

無法修改 `_readonly` 屬性。變更此屬性的請求會傳回 `409` 錯誤：

```json
{
  "status": "error",
  "reason": "Invalid configuration",
  "invalid_keys": {
    "keys": "_readonly,config"
  }
}
```

## 請求範例

```json
PUT _plugins/_security/api/audit/config
{
  "audit": {
    "disabled_categories": [],
    "disabled_rest_categories": [
      "AUTHENTICATED",
      "GRANTED_PRIVILEGES"
    ],
    "disabled_transport_categories": [
      "AUTHENTICATED",
      "GRANTED_PRIVILEGES",
      "CLUSTER_SETTINGS_CHANGED",
      "INDEX_SETTINGS_CHANGED"
    ],
    "enable_rest": true,
    "enable_transport": true,
    "exclude_sensitive_headers": true,
    "ignore_headers": [],
    "ignore_requests": [],
    "ignore_url_params": [],
    "ignore_users": [
      "kibanaserver"
    ],
    "log_request_body": true,
    "resolve_bulk_requests": false,
    "resolve_indices": true
  },
  "compliance": {
    "enabled": true,
    "external_config": false,
    "internal_config": true,
    "read_ignore_users": [
      "kibanaserver"
    ],
    "read_metadata_only": true,
    "read_watched_fields": {},
    "write_ignore_users": [
      "kibanaserver"
    ],
    "write_log_diffs": false,
    "write_metadata_only": true,
    "write_watched_indices": []
  },
  "enabled": true
}
```
{% include copy-curl.html security=true %}

## 回應範例

```json
{
  "status": "OK",
  "message": "'config' updated."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而非已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

請使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。

## 回應本文欄位

回應本文為包含下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `status` | 字串 | 請求的狀態。成功的請求會傳回 `OK`。 |
| `message` | 字串 | 描述操作結果的訊息。 |
| `task` | 字串 | 執行更新之工作的 ID。當 `wait_for_completion` 為 `false` 時，會傳回此欄位，而不傳回 `status` 與 `message`。 |
