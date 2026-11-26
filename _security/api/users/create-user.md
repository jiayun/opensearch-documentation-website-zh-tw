---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新使用者"
parent: Internal user APIs
grand_parent: Security APIs
nav_order: 10
---

# 建立或更新使用者 API
**1.0 版導入**
{: .label .label-purple }

建立或取代指定的使用者。您必須指定 `password`（純文字）或 `hash`（雜湊後的使用者密碼）其中之一。如果您指定 `password`，Security 外掛程式會在儲存密碼之前自動將其雜湊。

請注意，您在 `opendistro_security_roles` 陣列中提供的任何角色都必須已經存在，Security 外掛程式才能將使用者對應到該角色。若要查看預先定義的角色，請參閱[預先定義角色清單]({{site.url}}{{site.baseurl}}/security/access-control/users-roles#predefined-roles)。如需建立角色的說明，請參閱[建立或更新角色 API]({{site.url}}{{site.baseurl}}/security/api/roles/create-role/)。

<!-- spec_insert_start
api: security.create_user
component: endpoints
-->
## 端點
```json
PUT /_plugins/_security/api/internalusers/{username}
```
<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等候組態寫入與重新載入完成。當值為 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要。它是具有下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `password` | 字串 | 使用者的純文字密碼。Security 外掛程式會在儲存密碼之前將其雜湊。除非您指定 `hash`，否則此欄位為必要。 | 否 |
| `hash` | 字串 | 使用者密碼的雜湊值。使用此欄位提供您自行雜湊的密碼。除非您指定 `password`，否則此欄位為必要。 | 否 |
| `backend_roles` | 字串陣列 | 指派給使用者的後端角色。角色對應會使用後端角色來決定使用者的安全性角色。 | 否 |
| `opendistro_security_roles` | 字串陣列 | 直接對應到使用者的安全性角色。每個角色都必須已經存在。 | 否 |
| `attributes` | 物件 | 與使用者相關聯的自訂名稱-值配對。在文件層級安全性查詢與角色對應中使用它們。 | 否 |
| `description` | 字串 | 使用者的說明。 | 否 |
| `hidden` | 布林值 | 是否對 API 與 OpenSearch Dashboards 隱藏此使用者。預設為 `false`。 | 否 |
| `reserved` | 布林值 | 使用者是否為唯讀且無法修改。預設為 `false`。 | 否 |

## 範例請求

```json
PUT _plugins/_security/api/internalusers/kirk
{
  "password": "Str0ngPassw0rd_9182!",
  "opendistro_security_roles": [
    "maintenance_staff",
    "database_manager"
  ],
  "backend_roles": [
    "captain",
    "starfleet"
  ],
  "attributes": {
    "attribute1": "value1",
    "attribute2": "value2"
  }
}
```
{% include copy-curl.html security=true %}

## 範例回應

```json
{
  "status": "CREATED",
  "message": "'kirk' created."
}
```

如果您將 `wait_for_completion` 設為 `false`，成功送出後會傳回 HTTP 狀態 `200`，且回應包含工作 ID，而不是已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用[取得工作 API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 來擷取工作的狀態與結果。如需詳細資訊，請參閱[使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。
