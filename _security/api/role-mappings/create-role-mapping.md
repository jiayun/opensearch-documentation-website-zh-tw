---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新角色對應"
parent: Role mapping APIs
grand_parent: Security APIs
nav_order: 10
---

# 建立或更新角色對應 API
**自 1.0 版導入**
{: .label .label-purple }

為一個或多個角色建立或取代對應。所提供的每個對應都會完整取代該角色的現有對應。如需指定多個對應的資訊，請參閱[建立或更新多個角色對應](#creating-or-updating-multiple-role-mappings)。若要更新角色對應的個別屬性，請使用 [Patch Role Mappings API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/patch-role-mappings/)。

## 端點

```json
PUT /_plugins/_security/api/rolesmapping
PUT /_plugins/_security/api/rolesmapping/{role}
```

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `role` | 字串 | 要建立或取代對應的角色名稱。選用。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `wait_for_completion` | 布林值 | 是否等待組態寫入與重新載入完成。當 `false` 時，API 會在驗證後傳回工作 ID。預設為 `true`。 |

## 請求本文欄位

請求本文為必要項目。當您指定角色名稱時，本文是包含下列欄位的 JSON 物件。

| 欄位 | 資料類型 | 說明 | 必要 |
| :--- | :--- | :--- | :--- |
| `users` | 字串陣列 | 對應到此角色的使用者名稱。支援萬用字元模式。 | 否 |
| `backend_roles` | 字串陣列 | 對應到此角色的後端角色。具有其中任一個後端角色的使用者會取得此角色。 | 否 |
| `and_backend_roles` | 字串陣列 | 對應到此角色的後端角色。使用者必須具備所有這些後端角色，才能取得此角色。 | 否 |
| `hosts` | 字串陣列 | 對應到此角色的主機名稱或 IP 位址。支援萬用字元模式。 | 否 |
| `description` | 字串 | 角色對應的說明。 | 否 |
| `hidden` | 布林值 | 角色對應是否對 API 與 OpenSearch Dashboards 隱藏。預設為 `false`。 | 否 |
| `reserved` | 布林值 | 角色對應是否為唯讀且無法修改。預設為 `false`。 | 否 |

## 以主機為基礎的角色對應

`hosts` 參數會將來自特定 IP 位址或主機名稱的請求對應到指定角色。不支援 CIDR 區塊，但您可以使用萬用字元模式（glob），例如 `192.168.*.*` 或 `*.example.com`。當您想根據用戶端的來源位址指派角色時，這會很有用：

* 若要依 IP 位址比對（例如 `"192.168.1.10"`），不需要額外組態。
* 若要依主機名稱比對（例如 `"myserver.example.com"`），您必須設定叢集層級的組態參數：

  ```yaml
  opensearch_security.host_resolver_mode: ip-hostname
  ```

  這會啟用反向 DNS 查詢以解析主機名稱。如需詳細資訊，請參閱[設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/)。

在 `hosts` 中使用 `"*"` 會比對所有用戶端 IP 與主機名稱，也就是無論使用者為何，此角色都會套用到每個請求。若與 `users: ["someuser"]` 併用，可能授予比您預期更廣泛的存取權。除非您有意將此角色授予所有用戶端 IP，否則請避免設定 `hosts: ["*"]`。
{: .warning}

## 範例請求：建立一個角色對應

```json
PUT _plugins/_security/api/rolesmapping/test-role
{
  "backend_roles": [
    "starfleet",
    "captains"
  ],
  "hosts": [
    "*.starfleetintranet.com"
  ],
  "users": [
    "test-user"
  ]
}
```
{% include copy-curl.html security=true %}

## 範例回應

成功的請求會為新對應傳回 HTTP 狀態 `201`，或為被取代的對應傳回 `200`：

```json
{
  "status": "CREATED",
  "message": "'test-role' created."
}
```

如果您將 `wait_for_completion` 設為 `false`，成功提交會傳回 HTTP 狀態 `200`，且回應會包含工作 ID，而不是已完成的結果：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

使用 [Get Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/) 取得工作的狀態與結果。如需詳細資訊，請參閱[使用 wait_for_completion 進行組態變更]({{site.url}}{{site.baseurl}}/security/api/index/#using-wait_for_completion-for-configuration-changes)。

## 建立或更新多個角色對應
**自 3.10 版導入**
{: .label .label-purple }

若要在一個請求中建立或取代多個角色的對應，請省略路徑中的角色名稱。請求本文是非空的 JSON 物件，其中每個索引鍵都是現有角色的名稱，每個值都是包含[請求本文欄位](#request-body-fields)中欄位的對應定義。未包含在請求中的角色會保留其目前的對應。

如果角色不存在、對應無效，或不允許變更，則請求中的對應都不會寫入。指定不存在角色的請求會失敗並傳回 HTTP 狀態 `404`。請求中的每個對應都受到與單一對應請求相同的權限與限制，包括修改保留或隱藏對應的限制，以及對應到授予 REST API 管理員權限之角色的限制。如需 API 存取需求，請參閱[安全性 REST API 權限]({{site.url}}{{site.baseurl}}/security/access-control/api/)。

單一請求中的對應數量受 `plugins.security.restapi.bulk_max_entries` 叢集設定限制。預設為 `1000`。如需詳細資訊，請參閱[安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/#rest-management-api-settings)。

### 範例請求：建立多個角色對應

下列請求會建立或取代兩個角色的對應：

```json
PUT /_plugins/_security/api/rolesmapping
{
  "movies_reader": {
    "backend_roles": ["analysts"],
    "users": ["jdoe"]
  },
  "cluster_observer": {
    "backend_roles": ["ops"],
    "hosts": ["*.monitoring.example.com"]
  }
}
```
{% include copy-curl.html security=true %}

### 範例回應

成功的請求會傳回 HTTP 狀態 `200`，包括所有提供的對應皆為新對應時：

```json
{
  "status": "OK",
  "message": "Resources updated."
}
```
