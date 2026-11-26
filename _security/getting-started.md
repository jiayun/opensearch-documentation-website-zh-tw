---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "OpenSearch 安全性入門"
nav_order: 1
redirect_from:
  - /getting-started/security/
---

# OpenSearch 安全性入門

示範組態是開始使用 OpenSearch 安全性最直接的方式。OpenSearch 隨附多個實用指令碼，包括 `install_demo_configuration.sh`（Windows 則為 `install_demo_configuration.bat`）。

此指令碼位於 `plugins/opensearch-security/tools`，並執行下列動作：

- 建立示範憑證，以便在傳輸層與 REST 層進行 TLS 加密。
- 設定示範使用者、角色與角色對應。
- 將 Security 外掛程式設定為使用內部資料庫進行驗證與授權。
- 更新 `opensearch.yml` 檔案，加入啟動叢集所需的基本組態。

您可以在[設定示範組態]({{site.url}}{{site.baseurl}}/security/configuration/demo-configuration/)取得更多關於示範組態以及如何快速入門的資訊。
{: .note}

此組態的某些部分（例如示範憑證與預設密碼）絕不應在正式環境中使用。在進入正式環境之前，應將示範組態的這些部分替換為您的自訂資訊。
{: .warning}

## 設定示範組態

在執行 `install_demo_configuration.sh` 指令碼之前，您必須建立名為 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 的環境變數，並設定高強度密碼。此密碼會作為 admin 使用者向 OpenSearch 進行驗證的密碼。關於密碼必須符合的規則，請參閱[管理員密碼需求]({{site.url}}{{site.baseurl}}/security/configuration/demo-configuration/#admin-password-requirements)。關於叢集中其他密碼的概觀以及如何變更這些密碼，請參閱[管理密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/)。完成後，您可以執行 `install_demo_configuration.sh`，並依照終端機提示輸入必要的詳細資訊。

指令碼執行完成後，您可以啟動 OpenSearch，並執行下列命令來測試組態：

```
curl -k -XGET -u admin:<password> https://<opensearch-ip>:9200
```
{% include copy.html %}

您應該會看到類似下列的輸出：

```json
{
  "name" : "7db3b6c72244",
  "cluster_name" : "docker-cluster",
  "cluster_uuid" : "_ew8YOsARjGRyF9IqHaXIA",
  "version" : {
    "distribution" : "opensearch",
    "number" : "3.10.0",
    "build_type" : "tar",
    "build_hash" : "b9f09249b4a9922f0d0bc5bb8f62f90cf95e5eea",
    "build_date" : "2026-11-12T21:09:43.420089453Z",
    "build_snapshot" : false,
    "lucene_version" : "10.6.0",
    "minimum_wire_compatibility_version" : "2.19.0",
    "minimum_index_compatibility_version" : "2.0.0"
  },
  "tagline" : "The OpenSearch Project: https://opensearch.org/"
}
```

## 設定 OpenSearch Dashboards

若要快速開始使用 OpenSearch Dashboards，您可以將下列組態加入 `opensearch_dashboards.yml`：

```
opensearch.hosts: [https://localhost:9200]
opensearch.ssl.verificationMode: none
opensearch.username: kibanaserver
opensearch.password: kibanaserver
opensearch.requestHeadersAllowlist: [authorization, securitytenant]

opensearch_security.multitenancy.enabled: true
opensearch_security.multitenancy.tenants.preferred: [Private, Global]
opensearch_security.readonly_mode.roles: [kibana_read_only]
# Use this setting if you are running opensearch-dashboards without https
opensearch_security.cookie.secure: false
```
{% include copy.html %}

您可以啟動二進位檔或服務，視安裝 OpenSearch 與 OpenSearch Dashboards 時所用的方法而定。

從原始碼執行 OpenSearch Dashboards 時，您需要在 `yarn start` 命令中提供 `--no-base-path`，以設定不含基底路徑的 URL。若未設定此項，系統會加入隨機的三個字母基底路徑。
{: .note}

啟動 OpenSearch Dashboards 之後，您應該會看到下列兩行記錄：

```
[info][listening] Server running at http://localhost:5601
[info][server][OpenSearchDashboards][http] http server running at http://localhost:5601
```
{% include copy.html %}

現在您可以在瀏覽器中使用 http://localhost:5601 存取 OpenSearch Dashboards。請使用使用者名稱 `admin`，以及在 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 環境變數中設定的密碼。

## 新增使用者

新增使用者、角色及其他安全性相關組態有三種方式：

  - 更新適當的組態檔案（`internal_users.yml` 用於新增／更新／移除使用者）
  - 使用 API
  - 使用 OpenSearch Dashboards

安全性組態檔案位於 `config/opensearch-security` 目錄。
{: .note}

您可以更新 `internal_users.yml` 檔案並加入下列設定，以新增 OpenSearch Dashboards 使用者：

```
test-user:
  hash: "$2y$12$CkxFoTAJKsZaWv/m8VoZ6ePG3DBeBTAvoo4xA2P21VCS9w2RYumsG"
  backend_roles:
  - "test-backend-role"
  - "kibanauser"
  description: "test user user"
```
{% include copy.html %}

`hash` 字串是使用位於 `plugins/opensearch-security/tools/` 目錄中的 `hash.sh` 指令碼產生的。此處使用的是字串 `secretpassword` 的雜湊值。

請注意內建後端角色 `kibanauser` 的用法，此角色提供使用者瀏覽 OpenSearch Dashboards 所需的權限。

## 建立角色

`roles.yml` 中包含的角色使用下列結構：

```
<rolename>:
  cluster_permissions:
    - <cluster permission>
  index_permissions:
    - index_patterns:
      - <index pattern>
      allowed_actions:
        - <index permissions>
```
{% include copy.html %}

使用此結構，您可以設定新角色，以提供對特定索引的存取權，例如下列範例中設定的角色：

```
human_resources:
  index_permissions:
    - index_patterns:
      - "humanresources"
      allowed_actions:
        - "read"
```
{% include copy.html %}

請注意，此範例未列出叢集權限，因為這些權限由內建角色 `kibana_user` 提供，而該角色已透過 `kibanauser` 後端角色完成對應。


## 將使用者對應至角色

使用者登入 OpenSearch 時，必須對應至適當的角色，才能取得正確的權限。此對應是使用 `roles_mapping.yml` 檔案完成的，結構如下：

```
<role_name>:
  users:
    - <username>
    - ...
  backend_roles:
    - <rolename>
```
{% include copy.html %}

若要將新建立的使用者 `test-user` 對應至角色 `human_resources`，您可以在 `roles_mapping.yml` 檔案中使用下列組態：

```
human_resources:
  backend_roles:
    - test-backend-role
```
{% include copy.html %}

另一個範例是，`roles_mapping.yml` 檔案包含已對應至 `kibana_user` 角色的後端角色 `kibanauser`：

```
kibana_user:
  reserved: false
  backend_roles:
  - "kibanauser"
  description: "Maps kibanauser to kibana_user"
```
{% include copy.html %}

## 將組態上傳至安全性索引

設定使用者、角色或任何其他安全性組態的最後一步，是將其上傳至 OpenSearch 安全性索引。僅更新檔案而未上傳，並不會變更已在執行中的 OpenSearch 叢集組態。

若要上傳組態，請從 OpenSearch 主目錄執行下列命令。此命令會使用您執行 `install_demo_configuration.sh` 時所產生的 admin 憑證：

```
./plugins/opensearch-security/tools/securityadmin.sh -cd "config/opensearch-security" -icl -key "config/kirk-key.pem" -cert "config/kirk.pem" -cacert "config/root-ca.pem" -nhnv
```
{% include copy.html %}

## 後續步驟

[OpenSearch 安全性最佳實務]({{site.url}}{{site.baseurl}}/security/configuration/best-practices/)  指南涵蓋 OpenSearch 安全性入門時應考量的 10 項事項。

[安全性組態]({{site.url}}{{site.baseurl}}/security/configuration/index/)概觀提供在您的 OpenSearch 實作中設定安全性的基本步驟，並包含關於依業務需求自訂安全性的資訊連結。 