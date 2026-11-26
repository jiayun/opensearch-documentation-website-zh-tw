---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "修補使用者"
parent: Internal user APIs
grand_parent: Security APIs
nav_order: 20
---

# 修補使用者 API
**自 1.0 版導入**
{: .label .label-purple }

在不取代內部使用者的情況下加以更新。指定使用者名稱可更新單一使用者的個別屬性；省略使用者名稱則可在單一次呼叫中建立、更新或刪除多個使用者。

<!-- spec_insert_start
api: security.patch_users
component: endpoints
-->
## 端點
```json
PATCH /_plugins/_security/api/internalusers
```
<!-- spec_insert_end -->
<!-- spec_insert_start
api: security.patch_user
component: endpoints
omit_header: true
-->
```json
PATCH /_plugins/_security/api/internalusers/{username}
```
<!-- spec_insert_end -->

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 必要 | 說明 |
| :--- | :--- | :--- | :--- |
| `username` | 字串 | 否 | 要更新的使用者名稱。若省略，此請求可修改多個使用者。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當值為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。它是由 JSON 物件組成的陣列。每個物件包含下列欄位。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `op` | 字串 | 要執行的操作。有效值為 `add`、`remove`、`replace`、`move`、`copy` 與 `test`。 | 是 |
| `path` | 字串 | 要修改的路徑。當您指定使用者名稱時，路徑相對於該使用者，例如 `/backend_roles`。當您省略使用者名稱時，路徑會指名該使用者，例如 `/spock`。 | 是 |
| `value` | 物件 | 新值。`add`、`replace` 與 `test` 操作需要此欄位。 | 否 |

## 範例請求

下列請求會更新 `kirk` 使用者的後端角色：

```json
PATCH _plugins/_security/api/internalusers/kirk
[
  {
    "op": "replace",
    "path": "/backend_roles",
    "value": [
      "commander"
    ]
  }
]
```
{% include copy-curl.html security=true %}

下列請求會新增 `spock` 與 `worf` 使用者，並移除 `riker` 使用者：

```json
PATCH _plugins/_security/api/internalusers
[
  {
    "op": "add",
    "path": "/spock",
    "value": {
      "password": "Str0ngPassw0rd_7741!",
      "backend_roles": [
        "science"
      ]
    }
  },
  {
    "op": "add",
    "path": "/worf",
    "value": {
      "password": "Str0ngPassw0rd_3390!",
      "backend_roles": [
        "security"
      ]
    }
  },
  {
    "op": "remove",
    "path": "/riker"
  }
]
```
{% include copy-curl.html security=true %}

## 範例回應

當您更新單一使用者時，回應會包含使用者名稱：

```json
{
  "status": "OK",
  "message": "'kirk' updated."
}
```

當您更新多個使用者時，回應如下：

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

請使用 [取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 擷取工作的狀態與結果。如需詳細資訊，請參閱 [使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
