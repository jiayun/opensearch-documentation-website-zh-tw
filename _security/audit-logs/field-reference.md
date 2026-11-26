---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "稽核記錄欄位參考"
parent: Audit logs
nav_order: 130
redirect_from:
  - /security-plugin/audit-logs/field-reference/
---

# 稽核記錄欄位參考

本頁包含所有稽核記錄欄位的說明。


## 通用欄位

所有事件類別都會記錄下列欄位，與層級無關。

名稱 | 說明
:--- | :---
`audit_format_version` | 稽核記錄訊息格式版本。
`audit_category` | 稽核記錄類別。值包含 `FAILED_LOGIN`、`MISSING_PRIVILEGES`、`BAD_HEADERS`、`SSL_EXCEPTION`、`OPENSEARCH_SECURITY_INDEX_ATTEMPT`、`AUTHENTICATED`、`GRANTED_PRIVILEGES`、`CLUSTER_SETTINGS_CHANGED` 及 `INDEX_SETTINGS_CHANGED`。
`audit_node_id ` | 產生事件的節點 ID。
`audit_node_name` | 產生事件的節點名稱。
`audit_node_host_address` | 產生事件的節點主機位址。
`audit_node_host_name` | 產生事件的節點主機名稱。
`audit_request_layer` | 產生事件的層級，為 TRANSPORT 或 REST。
`audit_request_origin` | 事件源自的層級，為 TRANSPORT 或 REST。
`audit_request_effective_user_is_admin` | 若請求是使用 TLS 管理員憑證提出，則為 true，否則為 false。


## REST FAILED_LOGIN 欄位

下列欄位會記錄 REST 層的登入失敗事件。

名稱 | 說明
:--- | :---
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_rest_request_path` | REST 端點 URI。
`audit_rest_request_params` | HTTP 請求參數（若有）。
`audit_rest_request_headers` | HTTP 標頭（若有）。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才會記錄。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_rest_request_method` | HTTP 請求方法。
`audit_request_attempted_user` | 驗證器在驗證之前所拒絕的認證資訊所出示的主體，例如具有保留前綴的 JWT subject。此欄位僅會針對這些拒絕記錄。嘗試的主體絕不會用作 `audit_request_effective_user`（除非另一個驗證網域已識別使用者，否則其值為 `<NONE>`）。長度超過 256 個字元的值會被截斷。
`audit_authentication_failure_reason` | 認證資訊遭拒絕的原因。有效值為 `RESERVED_SUBJECT_PREFIX`（subject 使用保留給內部身分的前綴，例如 `plugin:` 或 `token:`）及 `FORBIDDEN_SUBJECT`（subject 列於 JWT `forbidden_subjects` 設定中）。此欄位僅會與 `audit_request_attempted_user` 一起記錄。

`audit_request_attempted_user` 欄位包含簽章已驗證之 JWT 的 subject，或代理使用者標頭的值。它絕不會包含權杖、密碼或其他認證資訊。若要停止記錄這些事件，請使用 `disabled_categories` 停用 `FAILED_LOGIN` 類別。
{: .note}


## REST AUTHENTICATED 欄位

下列欄位會記錄 REST 層的驗證成功事件。

名稱 | 說明
:--- | :---
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才會記錄。
`audit_rest_request_path` | REST 端點 URI。
`audit_rest_request_params` | HTTP 請求參數（若有）。
`audit_rest_request_headers` | HTTP 標頭（若有）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_rest_request_method` | HTTP 請求方法。


## REST SSL_EXCEPTION 欄位

下列欄位會記錄 REST 層的 SSL 例外狀況事件。

名稱 | 說明
:--- | :---
`audit_request_exception_stacktrace` | SSL 例外狀況的堆疊追蹤。


## REST BAD_HEADERS 欄位

下列欄位會記錄 REST 層的標頭錯誤事件。

名稱 | 說明
:--- | :---
`audit_rest_request_path` | REST 端點 URI。
`audit_rest_request_params` | HTTP 請求參數（若有）。
`audit_rest_request_headers` | HTTP 標頭（若有）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。


## Transport FAILED_LOGIN 欄位

下列欄位會記錄傳輸層的登入失敗事件。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才會記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式及別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport AUTHENTICATED 欄位

下列欄位會記錄傳輸層的驗證成功事件。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才會記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式及別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport MISSING_PRIVILEGES 欄位

下列欄位會記錄傳輸層的缺少權限事件。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_trace_task_parent_id` | 此請求的父 ID（若有）。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才會記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_privilege` | 請求的必要權限（例如 `indices:data/read/search`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式及別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport GRANTED_PRIVILEGES 欄位

傳輸層已授予權限事件會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_trace_task_parent_id` | 此請求的父層 ID（若有）。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_privilege` | 請求所需的權限（例如 `indices:data/read/search`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式和別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport SSL_EXCEPTION 欄位

傳輸層 SSL 例外事件會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_request_exception_stacktrace` | SSL 例外的堆疊追蹤。


## Transport BAD_HEADERS 欄位

傳輸層錯誤標頭事件會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_trace_task_parent_id` | 此請求的父層 ID（若有）。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式和別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport opensearch_SECURITY_INDEX_ATTEMPT 欄位

當請求嘗試存取 OpenSearch 安全性索引時，會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_trace_task_id` | 請求的 ID。
`audit_transport_headers` | 請求的標頭（若有）。
`audit_request_effective_user` | 驗證失敗的使用者名稱。
`audit_request_initiating_user` | 發起請求的使用者。僅在與有效使用者不同時才記錄。
`audit_transport_request_type` | 請求類型（例如 `IndexRequest`）。
`audit_request_body` | HTTP 請求本文（若有，且已啟用請求本文記錄）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元、日期模式和別名。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_resolved_indices` | 請求所影響的已解析索引名稱。僅在 `resolve_indices` 為 true 時記錄。
`audit_trace_doc_types` | 請求所影響的文件類型。僅在 `resolve_indices` 為 true 時記錄。


## Transport CLUSTER_SETTINGS_CHANGED 欄位

當叢集設定變更時，會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_request_effective_user` | 變更設定的使用者。
`audit_transport_request_type` | 請求類型（例如 `ClusterUpdateSettingsRequest`）。
`audit_transport_action` | 傳輸動作（例如 `cluster:admin/settings/update`）。
`audit_settings_changes` | 設定變更物件的陣列，每個物件包含 `setting`、`old_value`、`new_value`、`operation` 和 `scope`。敏感設定會自動遮罩。

`audit_settings_changes` 中的每個物件包含下列欄位。

名稱 | 說明
:--- | :---
`setting` | 完整的設定名稱（例如 `cluster.max_shards_per_node`）。
`old_value` | 設定的先前值；若先前未設定，則為 `null`。
`new_value` | 設定的新值；若設定已移除，則為 `null`。
`operation` | `set`（已指派值）或 `removed`（值已重設為預設值）。
`scope` | `persistent`（重新啟動後仍保留）或 `transient`（重新啟動後會遺失）。


## Transport INDEX_SETTINGS_CHANGED 欄位

當索引設定變更時，會記錄下列欄位。

名稱 | 說明
:--- | :---
`audit_request_effective_user` | 變更設定的使用者。
`audit_transport_request_type` | 請求類型（例如 `UpdateSettingsRequest`）。
`audit_transport_action` | 傳輸動作（例如 `indices:admin/settings/update`）。
`audit_trace_indices` | 請求中包含的索引名稱。可包含萬用字元和別名。
`audit_trace_resolved_indices` | 請求所影響的已解析具體索引名稱。
`audit_settings_changes` | 設定變更物件的陣列，每個物件包含 `setting`、`old_value`、`new_value`、`operation` 和 `scope`。敏感設定會自動遮罩。

`audit_settings_changes` 中的每個物件包含下列欄位。

名稱 | 說明
:--- | :---
`setting` | 完整的設定名稱（例如 `index.number_of_replicas`）。
`old_value` | 設定的先前值；若先前未設定，則為 `null`。
`new_value` | 設定的新值；若設定已移除，則為 `null`。
`operation` | `set`（已指派值）或 `removed`（值已重設為預設值）。
`scope` | 索引設定變更時一律為 `index`。
