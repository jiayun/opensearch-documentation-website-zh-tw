---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "組態"
nav_order: 2
has_children: true
has_toc: true
redirect_from:
  - /security-plugin/configuration/
  - /security-plugin/configuration/index/
  - /security/configuration/
---

# 安全性組態

安全性外掛程式包含示範憑證，讓您可以快速上手。若要在正式環境中搭配安全性外掛程式使用 OpenSearch，您必須更換示範憑證，並手動變更其他設定。如需使用示範組態的逐步介紹，請參閱[OpenSearch 安全性入門]({{site.url}}{{site.baseurl}}/security/getting-started/)。

## 更換示範憑證

OpenSearch 隨附用於快速設定與示範用途的示範憑證。在正式環境中，務必依照下列步驟將這些憑證更換為您自己的受信任憑證，以確保通訊安全：

1. 使用 OpenSSL 等工具或憑證授權單位 (CA) 產生您自己的憑證。如需使用 OpenSSL 產生憑證的詳細資訊，請參閱[產生自我簽署憑證]({{site.url}}{{site.baseurl}}/security/configuration/generate-certificates/)。
2. 將產生的憑證與私密金鑰存放在適當的目錄中。產生的憑證通常存放在 `<OPENSEARCH_HOME>/config/`。如需詳細資訊，請參閱[將憑證檔案新增至 opensearch.yml]({{site.url}}{{site.baseurl}}/security/configuration/generate-certificates/#add-certificate-files-to-opensearchyml)。
3. 設定下列檔案權限：
    - 私密金鑰：將檔案模式設為 `600`。這會限制存取，使只有檔案擁有者（OpenSearch 使用者）可以讀取及寫入該檔案，確保私密金鑰保持安全，且未授權使用者無法存取。
    - 公開憑證：將檔案模式設為 `644`。這允許檔案擁有者讀取及寫入該檔案，其他使用者則只能讀取。

如需檔案模式的其他指引，請參閱下表。

| 項目 | 範例 | 數字 | 位元 |
|-------------|---------------------|---------|--------------|
| 公開金鑰 | `~/.ssh/id_rsa.pub` | `644`   | `-rw-r--r--` |
| 私密金鑰 | `~/.ssh/id_rsa`     | `600`   | `-rw-------` |
| SSH 資料夾 | `~/.ssh`            | `700`   | `drwx------` |

如需詳細資訊，請參閱[設定基本安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/docker/#configuring-basic-security-settings)。

## 重新設定 `opensearch.yml` 以使用您的憑證

`opensearch.yml` 檔案是 OpenSearch 的主要組態檔案；您可以在 `<OPENSEARCH_HOME>/config/opensearch.yml` 找到該檔案。若要讓 OpenSearch 指向您的自訂憑證，請如下列範例所示，為憑證與金鑰設定正確的路徑：

```yml
plugins.security.ssl.transport.pemcert_filepath: /path/to/your/cert.pem
plugins.security.ssl.transport.pemkey_filepath: /path/to/your/key.pem
plugins.security.ssl.transport.pemtrustedcas_filepath: /path/to/your/ca.pem
plugins.security.ssl.http.enabled: true
plugins.security.ssl.http.pemcert_filepath: /path/to/your/cert.pem
plugins.security.ssl.http.pemkey_filepath: /path/to/your/key.pem
plugins.security.ssl.http.pemtrustedcas_filepath: /path/to/your/ca.pem
```

如需詳細資訊，請參閱[設定 TLS 憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/)。

## 重新設定 `config.yml` 以使用您的驗證後端

`config.yml` 檔案可讓您設定 OpenSearch 的驗證與授權機制。請依照您的需求，更新 `<OPENSEARCH_HOME>/config/opensearch-security/config.yml` 中的驗證後端設定。

例如，若要使用內部驗證後端，請在 `config.dynamic` 區段中新增下列設定：

```yml
authc:
  basic_internal_auth:
    http_enabled: true
    order: 1
    http_authenticator:
      type: basic
      challenge: true
    authentication_backend:
      type: internal
```

如需詳細資訊，請參閱[設定安全性後端]({{site.url}}{{site.baseurl}}/security/configuration/configuration/)。

## 修改組態 YAML 檔案

判斷是否有其他 YAML 檔案需要修改，例如 `roles.yml`、`roles_mapping.yml` 或 `internal_users.yml` 檔案。請以任何其他組態資訊更新這些檔案。如需詳細資訊，請參閱[修改 YAML 檔案]({{site.url}}{{site.baseurl}}/security/configuration/yaml/)。

## 設定密碼原則

使用內部使用者資料庫時，建議強制執行密碼原則，以確保使用高強度密碼。如需設定原則的資訊，請參閱[密碼設定]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#password-settings)。如需叢集中密碼的概觀、各密碼由誰設定，以及如何變更，請參閱[管理密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/)。

## 使用 `securityadmin` 指令碼套用變更

當 `plugins.security.allow_default_init_securityindex` 設定為 `true` 時（示範組態即是如此），安全性外掛程式會在 OpenSearch 啟動且該索引不存在時，從 YAML 組態檔案初始化安全性索引。索引建立之後，您對 YAML 檔案所做的變更不會自動套用。如果您在安全性索引初始化之後變更 YAML 檔案，或 `plugins.security.allow_default_init_securityindex` 為 `false`，請使用 `securityadmin` 指令碼將檔案載入安全性索引：

1. 找到 `securityadmin` 指令碼。該指令碼存放在 `plugins/opensearch-security/tools/` 目錄中，檔名為 `securityadmin.sh`（在 Windows 上則為 `securityadmin.bat`）。如需詳細資訊，請參閱[基本用法]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/#basic-usage)。
2. 執行該指令碼，並指定組態目錄與您的管理員憑證。下列範例使用示範憑證，並從 OpenSearch 主目錄執行：

   ```bash
   ./plugins/opensearch-security/tools/securityadmin.sh -cd config/opensearch-security/ \
     -cacert config/root-ca.pem \
     -cert config/kirk.pem \
     -key config/kirk-key.pem
   ```
   {% include copy.html %}

3. 檢查指令碼輸出與 OpenSearch 記錄檔，以確認變更已成功套用。

如需使用 `securityadmin` 指令碼的詳細資訊，請參閱[將變更套用至組態檔案]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/)。

## 新增使用者、角色、角色對應與租用戶

安全性索引初始化之後，您可以使用 OpenSearch Dashboards 或 REST API 管理使用者、角色、角色對應與租用戶。如需詳細資訊，請參閱[定義使用者與角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/)。

安全性外掛程式有數個預設的使用者、角色、動作群組、權限，以及 OpenSearch Dashboards 的設定，其名稱包含「Kibana」。
{: .note }

## 停用安全性外掛程式

如果您不想使用安全性外掛程式，可以將下列設定新增至 `opensearch.yml` 檔案來停用它：

```yml
plugins.security.disabled: true
```

之後您可以移除 `plugins.security.disabled` 設定來啟用此外掛程式。

如需停用安全性外掛程式的詳細資訊，請參閱[停用與啟用安全性外掛程式]({{site.url}}{{site.baseurl}}/security/configuration/disable-enable-security/)。

如需 `opensearch.yml` 安全性外掛程式設定的完整清單，請參閱[安全性設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/security-settings/)。
{: .note}
