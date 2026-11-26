---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "安全性 API"
nav_order: 80
has_children: true
has_toc: false
redirect_from:
  - /security/api/
  - /api-reference/security/
  - /api-reference/security/index/
  - /api-reference/security-apis/
---

# 安全性 API

Security API 透過 REST 設定並檢查 Security 外掛程式。您可以使用這些 API 管理使用者、角色、角色對應、動作群組與租用戶；讀取並取代安全性組態；以及檢查憑證、快取與外掛程式健康狀態。

所有 Security API 都使用基底路徑 `_plugins/_security/`，後面接著各項作業的特定路徑。例如，Perform Upgrade API 的路徑是 `/_plugins/_security/api/_upgrade_perform`。

這些 API 大多會讀取並寫入安全性組態索引，因此存取受到限制。若要呼叫其中一個 API，提出請求的使用者必須對應到 `opensearch.yml` 中 `plugins.security.restapi.roles_enabled` 設定所列出的角色，或持有相符的 [REST API 管理員權限]({{site.url}}{{site.baseurl}}/security/access-control/api/#rest-api-admin-permissions)。兩者皆無的使用者會收到 `403 Forbidden`，不論授予該使用者的其他叢集權限為何。

有四個 API 不受此限制，因為它們只公開提出請求之使用者自己的資訊：[帳戶 API]({{site.url}}{{site.baseurl}}/security/api/account/)、[Permissions Info API]({{site.url}}{{site.baseurl}}/security/api/authentication/permissions-info/)、[Dashboards Info API]({{site.url}}{{site.baseurl}}/security/api/dashboards-info/) 與 [Security Plugin Health API]({{site.url}}{{site.baseurl}}/security/api/health/)。任何已驗證的使用者都可以呼叫它們。

`plugins.security.restapi.roles_enabled` 角色不足以存取三組 API。[允許清單 API]({{site.url}}{{site.baseurl}}/security/api/allowlist/)、[辨別名稱 API]({{site.url}}{{site.baseurl}}/security/api/distinguished-names/) 與 [憑證 API]({{site.url}}{{site.baseurl}}/security/api/certificates/) 僅限超級管理員使用，每個分類頁面都會說明可改讓角色存取這些 API 的叢集權限。如需詳細資訊，請參閱 [API 的存取控制]({{site.url}}{{site.baseurl}}/security/access-control/api/)。

下列範例以 `admin` 使用者使用 HTTP 基本驗證：

```bash
curl -k -XGET -u admin:<password> https://localhost:9200/_plugins/_security/api/roles/
```
{% include copy.html %}

Security 外掛程式附帶供測試使用的示範組態。請勿在正式環境中使用示範組態。若為正式部署，請產生安全的認證資訊與憑證。
{: .warning}

## 支援的 API

Security API 依各自所設定的資源分組。下表列出可用的群組。選取群組即可檢視其所提供的作業。

| 群組 | 說明 |
| :--- | :--- |
| [驗證 API]({{site.url}}{{site.baseurl}}/security/api/authentication/) | 驗證 API 會傳回已驗證使用者的資訊、授予該使用者的權限，以及用來提出請求的 TLS 連線。 |
| [帳戶 API]({{site.url}}{{site.baseurl}}/security/api/account/) | 帳戶 API 會傳回並修改目前已驗證使用者自己帳戶的詳細資料。 |
| [內部使用者 API]({{site.url}}{{site.baseurl}}/security/api/users/) | 內部使用者 API 會在內部使用者資料庫中建立、擷取、修改及刪除使用者。 |
| [角色 API]({{site.url}}{{site.baseurl}}/security/api/roles/) | 角色 API 會建立、擷取、修改及刪除定義叢集、索引與文件權限的角色。 |
| [角色對應 API]({{site.url}}{{site.baseurl}}/security/api/role-mappings/) | 角色對應 API 會將使用者、後端角色與主機對應到安全性角色。 |
| [動作群組 API]({{site.url}}{{site.baseurl}}/security/api/action-groups/) | 動作群組 API 會建立、擷取、修改及刪除動作群組，動作群組是可重複使用的權限集合。 |
| [API 金鑰 API]({{site.url}}{{site.baseurl}}/security/api/api-keys/) | API 金鑰 API 會建立、列出及撤銷用於在沒有使用者名稱與密碼的情況下驗證請求的 API 金鑰。 |
| [租用戶 API]({{site.url}}{{site.baseurl}}/security/api/tenants/) | 租用戶 API 會建立、擷取、修改及刪除租用戶，租用戶會在使用者群組之間隔離 OpenSearch Dashboards 資源。 |
| [多租用戶組態 API]({{site.url}}{{site.baseurl}}/security/api/tenancy/) | 多租用戶組態 API 會為 OpenSearch Dashboards 設定多租用戶，並傳回目前使用者可用租用戶的資訊。 |
| [允許清單 API]({{site.url}}{{site.baseurl}}/security/api/allowlist/) | 允許清單 API 會控制沒有管理員權限的使用者可以存取哪些 API。 |
| [組態 API]({{site.url}}{{site.baseurl}}/security/api/configuration/) | 組態 API 會擷取、取代、修補及升級 Security 外掛程式組態。 |
| [安全性組態版本 API]({{site.url}}{{site.baseurl}}/security/api/configuration-versions/) | 安全性組態版本 API 會追蹤 Security 外掛程式組態的歷程，並還原其先前版本。 |
| [稽核記錄 API]({{site.url}}{{site.baseurl}}/security/api/audit/) | 稽核記錄 API 會擷取並修改稽核記錄組態。 |
| [辨別名稱 API]({{site.url}}{{site.baseurl}}/security/api/distinguished-names/) | 辨別名稱 API 會管理用於跨叢集通訊的節點與用戶端憑證辨別名稱允許清單。 |
| [憑證 API]({{site.url}}{{site.baseurl}}/security/api/certificates/) | 憑證 API 會傳回叢集上使用中的憑證，並在不重新啟動節點的情況下重新載入這些憑證。 |
| [Flush Cache API]({{site.url}}{{site.baseurl}}/security/api/flush-cache/) | Flush Cache API 會排清 Security 外掛程式的使用者、驗證與授權快取。 |
| [Dashboards Info API]({{site.url}}{{site.baseurl}}/security/api/dashboards-info/) | Dashboards Info API 會傳回 OpenSearch Dashboards 轉譯其介面所需的 Security 外掛程式設定。 |
| [Security Plugin Health API]({{site.url}}{{site.baseurl}}/security/api/health/) | Security Plugin Health API 會回報 Security 外掛程式是否已初始化並準備好授權請求。 |

## 使用 wait_for_completion 處理組態變更
**3.10 版導入**
{: .label .label-purple }

會建立、更新或刪除角色、角色對應、內部使用者與租用戶的請求，以及更新稽核組態的請求，都接受 `wait_for_completion` 查詢參數。依預設，這些請求會在組態變更寫入且每個節點都已重新載入後才傳回。當您將 `wait_for_completion` 設為 `false` 時，API 會驗證請求、將變更提交為工作，並傳回工作 ID。每個 API 頁面都會列出接受此參數的請求。

例如，下列請求會以非同步方式建立角色：

```json
PUT /_plugins/_security/api/roles/movies_reader?wait_for_completion=false
{
  "index_permissions": [
    {
      "index_patterns": ["movies*"],
      "allowed_actions": ["read"]
    }
  ]
}
```
{% include copy-curl.html security=true %}

回應包含工作 ID：

```json
{
  "task": "oTUltX4IQMOUUVeiohTt8A:1234"
}
```

若要擷取結果，請將工作 ID 傳遞給 [Get Task API]({{site.url}}{{site.baseurl}}/api-reference/tasks/get-tasks/)：

```json
GET /_tasks/oTUltX4IQMOUUVeiohTt8A:1234
```
{% include copy-curl.html security=true %}

工作完成時，`response` 物件會包含當 `wait_for_completion` 為 `true` 時請求所傳回的本文：

```json
{
  "completed": true,
  "task": {
    "node": "oTUltX4IQMOUUVeiohTt8A",
    "id": 1234,
    "type": "transport",
    "action": "cluster:admin/opendistro_security/api/write_config",
    "description": "roles/movies_reader",
    "start_time_in_millis": 1762101234567,
    "running_time_in_nanos": 48213456,
    "cancellable": false,
    "headers": {}
  },
  "response": {
    "status": "CREATED",
    "message": "'movies_reader' created."
  }
}
```

安全性組態寫入工作無法取消。在變更寫入後取消工作，可能會使部分節點仍執行先前的組態，因此每項工作都會執行到完成。
