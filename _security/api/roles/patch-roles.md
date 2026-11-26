---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "修補角色"
parent: Role APIs
grand_parent: Security APIs
nav_order: 20
---

# 修補角色 API
**導入於 1.0**
{: .label .label-purple }

更新角色而不加以取代。指定角色名稱即可更新單一角色的個別屬性，或省略角色名稱，以便在單一次呼叫中建立、更新或刪除多個角色。

<!-- spec_insert_start
api: security.patch_roles
component: endpoints
-->
## 端點
```json
PATCH /_plugins/_security/api/roles
```
<!-- spec_insert_end -->
<!-- spec_insert_start
api: security.patch_role
component: endpoints
omit_header: true
-->
```json
PATCH /_plugins/_security/api/roles/{role}
```
<!-- spec_insert_end -->

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要 | 說明 |
| :--- | :--- | :--- | :--- |
| `role` | 字串 | 否 | 要更新的角色名稱。若省略，此請求可修改多個角色。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等候組態寫入與重新載入完成。當為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。它是 JSON 物件的陣列。每個物件包含下列欄位。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `op` | 字串 | 要執行的操作。有效值為 `add`、`remove`、`replace`、`move`、`copy` 與 `test`。 | 是 |
| `path` | 字串 | 要修改的路徑。當您指定角色名稱時，路徑相對於該角色，例如 `/index_permissions/0/fls`。當您省略角色名稱時，路徑以角色名稱開頭，例如 `/reporting-role/cluster_permissions`。 | 是 |
| `value` | 物件 | 新值。`add`、`replace` 與 `test` 操作需要此欄位。 | 否 |

使用 `-` 作為陣列索引，可將新的權限附加到權限陣列的末端。
{: .note}

## 請求範例

下列請求會取代 `test-role` 角色的欄位層級安全性設定，並移除其文件層級安全性設定：

```json
PATCH _plugins/_security/api/roles/test-role
[
  {
    "op": "replace", "path": "/index_permissions/0/fls", "value": ["myfield1", "myfield2"]
  },
  {
    "op": "remove", "path": "/index_permissions/0/dls"
  }
]
```
{% include copy-curl.html security=true %}

下列請求會新增 `reporting-role` 角色，並移除 `test-role-2` 角色：

```json
PATCH _plugins/_security/api/roles
[
  {
    "op": "add",
    "path": "/reporting-role",
    "value": {
      "cluster_permissions": [
        "cluster_composite_ops"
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

更新單一角色的請求會在回應中指出該角色名稱：

```json
{
  "status": "OK",
  "message": "'test-role' updated."
}
```

批次請求不會指出所變更的角色名稱：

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

使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 來擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
