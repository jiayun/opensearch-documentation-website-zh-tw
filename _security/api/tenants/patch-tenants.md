---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "修補租用戶"
parent: Tenant APIs
grand_parent: Security APIs
nav_order: 20
---

# 修補租用戶 API
**自 1.0 版起提供**
{: .label .label-purple }

更新租用戶，而不取代整個租用戶。指定租用戶名稱即可更新單一租用戶的個別屬性；省略租用戶名稱，則可在單一次呼叫中新增、刪除或修改多個租用戶。

<!-- spec_insert_start
api: security.patch_tenants
component: endpoints
-->
## 端點
```json
PATCH /_plugins/_security/api/tenants
```
<!-- spec_insert_end -->
<!-- spec_insert_start
api: security.patch_tenant
component: endpoints
omit_header: true
-->
```json
PATCH /_plugins/_security/api/tenants/{tenant}
```
<!-- spec_insert_end -->

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要 | 說明 |
| :--- | :--- | :--- | :--- |
| `tenant` | 字串 | 否 | 要更新的租用戶名稱。若省略，此請求可修改多個租用戶。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等候組態寫入與重新載入完成。當 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。它是 JSON 物件的陣列。每個物件包含下列欄位。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `op` | 字串 | 要執行的作業。有效值為 `add`、`remove`、`replace`、`move`、`copy` 與 `test`。 | 是 |
| `path` | 字串 | 要修改的路徑。當您指定租用戶名稱時，路徑相對於該租用戶，例如 `/description`。當您省略租用戶名稱時，路徑以租用戶名稱開頭，例如 `/human_resources/description`。 | 是 |
| `value` | 物件 | 新值。`add`、`replace` 與 `test` 作業需要此欄位。 | 否 |

## 範例請求

下列請求會更新 `human_resources` 租用戶的說明：

```json
PATCH _plugins/_security/api/tenants/human_resources
[
  {
    "op": "replace", "path": "/description", "value": "An updated description"
  }
]
```
{% include copy-curl.html security=true %}

下列請求會更新 `human_resources` 租用戶的說明，並新增 `another_tenant` 租用戶：

```json
PATCH _plugins/_security/api/tenants
[
  {
    "op": "replace",
    "path": "/human_resources/description",
    "value": "An updated description"
  },
  {
    "op": "add",
    "path": "/another_tenant",
    "value": {
      "description": "Another description."
    }
  }
]
```
{% include copy-curl.html security=true %}

## 範例回應

更新單一租用戶的請求會在回應中指出該租用戶的名稱：

```json
{
  "status": "OK",
  "message": "'human_resources' updated."
}
```

大量請求不會指出它所變更的租用戶名稱：

```json
{
  "status": "OK",
  "message": "Resource updated."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而不是已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
