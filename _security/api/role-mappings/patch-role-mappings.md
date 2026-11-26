---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "部分更新角色對應"
parent: Role mapping APIs
grand_parent: Security APIs
nav_order: 20
---

# 部分更新角色對應 API
**導入於 1.0**
{: .label .label-purple }

更新角色對應，而不整份取代。指定角色名稱，即可更新單一角色對應的個別屬性；或省略角色名稱，以在單次呼叫中建立、更新或刪除多個角色對應。

<!-- spec_insert_start
api: security.patch_role_mappings
component: endpoints
-->
## 端點
```json
PATCH /_plugins/_security/api/rolesmapping
```
<!-- spec_insert_end -->
<!-- spec_insert_start
api: security.patch_role_mapping
component: endpoints
omit_header: true
-->
```json
PATCH /_plugins/_security/api/rolesmapping/{role}
```
<!-- spec_insert_end -->

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要 | 說明 |
| :--- | :--- | :--- | :--- |
| `role` | 字串 | 否 | 要更新其對應的角色名稱。若省略，此請求可修改多個角色對應。 |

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
| `path` | 字串 | 要修改的路徑。當您指定角色名稱時，路徑相對於該角色的對應，例如 `/users`。當您省略角色名稱時，路徑會指定該角色，例如 `/readall`。 | 是 |
| `value` | 物件 | 新值。`add`、`replace` 與 `test` 作業需要此值。 | 否 |

## 請求範例

下列請求會取代對應至 `my-role` 角色的使用者與後端角色：

```json
PATCH _plugins/_security/api/rolesmapping/my-role
[
  {
    "op": "replace", "path": "/users", "value": ["myuser"]
  },
  {
    "op": "replace", "path": "/backend_roles", "value": ["mybackendrole"]
  }
]
```
{% include copy-curl.html security=true %}

下列請求會為 `readall` 角色新增對應，並移除 `test-role-2` 角色的對應：

```json
PATCH _plugins/_security/api/rolesmapping
[
  {
    "op": "add",
    "path": "/readall",
    "value": {
      "backend_roles": [
        "reporting"
      ]
    }
  },
  {
    "op": "remove",
    "path": "/test-role-2"
  }
]
```
{% include copy-curl.html security=true %}

## 回應範例

更新單一角色對應的請求會在回應中列出該角色：

```json
{
  "status": "OK",
  "message": "'my-role' updated."
}
```

批次請求不會列出其所變更的角色對應：

```json
{
  "status": "OK",
  "message": "Resource updated."
}
```

若您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而非已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [Get Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
