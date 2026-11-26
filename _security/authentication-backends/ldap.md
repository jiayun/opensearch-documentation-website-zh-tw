---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Active Directory 與 LDAP"
parent: Authentication backends
nav_order: 60
redirect_from:
  - /security/configuration/ldap/
  - /security-plugin/configuration/ldap/
---

# Active Directory 與 LDAP

Active Directory 與 LDAP 可用於驗證與授權（分別為組態的 `authc` 與 `authz` 區段）。驗證會檢查使用者是否輸入有效的認證資訊。授權會擷取該使用者的所有後端角色。

在大多數情況下，您會同時設定驗證與授權。您也可以只使用驗證，並將從 LDAP 擷取的使用者直接對應到 Security 外掛程式角色。


## Docker 範例

我們提供一個功能完整的範例，協助您了解如何使用 LDAP 伺服器進行驗證與授權。

1. 下載並解壓縮 [範例 zip 檔案]({{site.url}}{{site.baseurl}}/assets/examples/ldap-example-v2.13.zip)。
1. 在 `.env` 檔案中，將 `<StrongPassword>` 替換為 `admin` 使用者的高強度密碼。密碼需求請參閱 [管理員密碼需求]({{site.url}}{{site.baseurl}}/security/configuration/demo-configuration/#admin-password-requirements)。首次啟動時，Security 外掛程式會對此密碼進行雜湊處理，並將其寫入 `internal_users.yml`。
1. 在命令列執行 `docker compose up`。
1. 檢閱這些檔案：

   * `docker-compose.yml` 定義單一 OpenSearch 節點、一部 LDAP 伺服器，以及用於 LDAP 伺服器的 PHP 管理工具。

     您可以在 https://localhost:6443 存取管理工具。請確認安全性警告，並使用 `cn=admin,dc=example,dc=org` 與 `changethis` 登入。

   * `directory.ldif` 會在 LDAP 伺服器中預先建立三位使用者與兩個群組。

     `psantos` 屬於 `Administrator` 與 `Developers` 群組。`jroe` 與 `jdoe` 屬於 `Developers` 群組。Security 外掛程式會將這些群組載入為後端角色。

   * `roles_mapping.yml` 會將 `Administrator` 與 `Developers` LDAP 群組（作為後端角色）對應到安全性角色，讓使用者在通過驗證後取得適當的權限。

   * `internal_users.yml` 會移除除 `admin` 與 `kibanaserver` 以外的所有預設使用者。

   * `config.yml` 包含所有必要的 LDAP 設定。

1. 以 `psantos` 的身分將文件編製索引：

   ```bash
   curl -XPUT 'https://localhost:9200/new-index/_doc/1' -H 'Content-Type: application/json' -d '{"title": "Spirited Away"}' -u 'psantos:password' -k
   ```

   如果您以 `jroe` 的身分嘗試相同的請求，該請求會失敗。`Developers` 群組對應到 `readall`、`manage_snapshots` 與 `kibana_user` 角色，且沒有寫入權限。

1. 以 `jroe` 的身分搜尋該文件：

   ```bash
   curl -XGET 'https://localhost:9200/new-index/_search?pretty' -u 'jroe:password' -k
   ```

   此請求會成功，因為 `Developers` 群組對應到 `readall` 角色。

1. 如果您要檢視各個容器的內容，請執行 `docker ps` 找出容器 ID，然後執行 `docker exec -it <container-id> /bin/bash`。


## 連線設定

也應啟用內部使用者資料庫驗證，因為 OpenSearch Dashboards 會使用 `kibanaserver` 內部使用者連線到 OpenSearch。
{: .note}

若要啟用 LDAP 驗證與授權，請將下列各行新增到 `config/opensearch-security/config.yml`：

```yml
authc:
  internal_auth:
    order: 0
    description: "HTTP basic authentication using the internal user database"
    http_enabled: true
    http_authenticator:
      type: basic
      challenge: false
    authentication_backend:
      type: internal
  ldap:
    http_enabled: true
    order: 1
    http_authenticator:
      type: basic
      challenge: false
    authentication_backend:
      type: ldap
      config:
        ...
```

```yml
authz:
  ldap:
    http_enabled: true
    authorization_backend:
      type: ldap
      config:
      ...
```

驗證與授權的連線設定相同，並會新增到 `config` 區段。


### 主機名稱與連接埠

若要設定 Active Directory 伺服器的主機名稱與連接埠，請使用下列設定：

```yml
config:
  hosts:
    - primary.ldap.example.com:389
    - secondary.ldap.example.com:389
```

您可以在此設定多部伺服器。如果 Security 外掛程式無法連線到第一部伺服器，會依序嘗試連線到其餘伺服器。

如果您省略連接埠，當 `enable_ssl` 為 `true` 時，Security 外掛程式會使用連接埠 `636`，否則使用連接埠 `389`。


### LDAP 轉介

LDAP 轉介會將用戶端導向另一個目錄位置，以便繼續查詢。預設情況下，Security 外掛程式會在 LDAP 搜尋與查詢期間跟隨轉介。若要停用此行為，請將 `follow_referrals` 設為 `false`：

```yml
config:
  follow_referrals: false
```

請視需要將此設定新增到 `authc` 下的 LDAP `authentication_backend.config` 區段，以及 `authz` 下的 LDAP `authorization_backend.config` 區段。每個後端會讀取自己的設定。若要同時停用驗證與授權的轉介跟隨，請設定這兩個區段。

停用轉介跟隨後，僅能透過轉介取得的使用者或角色可能找不到。此設定不會停用 `hosts` 中所列伺服器之間的容錯移轉。

### 逾時

若要設定 Active Directory 伺服器的連線與回應逾時，請使用下列設定（值的單位為毫秒）：

```yml
config:
  connect_timeout: 5000
  response_timeout: 0
```

如果您的伺服器支援雙因素驗證（2FA），預設的逾時設定可能導致登入錯誤。您可以提高 `connect_timeout`，以配合 2FA 流程。將 `response_timeout` 設為 0（預設值）表示無限期等待。

名稱 | 說明
:--- | :---
`connect_timeout` | 開啟 LDAP 伺服器連線時的最長等待時間（單位為毫秒）。預設為 `5000`。
`response_timeout` | 等待 LDAP 伺服器回應請求的最長時間（單位為毫秒）。值為 `0` 表示沒有逾時。預設為 `0`。


### Bind DN 與密碼

若要設定 Security 外掛程式向您的伺服器發出查詢時所使用的 `bind_dn` 與 `password`，請使用下列設定：

```yml
config:
  bind_dn: cn=admin,dc=example,dc=com
  password: password
```

如果您的伺服器支援匿名驗證，`bind_dn` 與 `password` 都可以設為 `null`。


### TLS 設定

請使用下列參數，設定連線到您的伺服器時所使用的 TLS：

```yml
config:
  enable_ssl: <true|false>
  enable_start_tls: <true|false>
  enable_ssl_client_auth: <true|false>
  verify_hostnames: <true|false>
```

名稱 | 說明
:--- | :---
`enable_ssl` | 是否使用 LDAP over SSL（LDAPS）。預設為 `false`。
`enable_start_tls` | 是否使用 STARTTLS。不能與 LDAPS 併用。預設為 `false`。
`enable_ssl_client_auth` | 是否將用戶端憑證傳送給 LDAP 伺服器。預設為 `false`。
`verify_hostnames` | 是否驗證伺服器 TLS 憑證的主機名稱。預設為 `true`。


### 憑證驗證

如果您沒有為 LDAP 設定個別的根 CA，Security 外掛程式會依據 `opensearch.yml` 中設定的傳輸層信任存放區，驗證 LDAP 伺服器的 TLS 憑證：

```yml
plugins.security.ssl.transport.truststore_filepath: ...
```

傳輸層 PEM 設定（例如 `plugins.security.ssl.transport.pemtrustedcas_filepath`）不會用於 LDAP 連線。如果您的節點使用 PEM 憑證而非信任存放區，請依本節所述為 LDAP 設定個別的根 CA。否則，連線到 LDAP 伺服器會失敗。

如果您的伺服器使用由其他 CA 簽署的憑證，請在每個節點上將此 CA 匯入信任存放區，或以 PEM 格式設定個別的根 CA。

預設情況下，Security 外掛程式會信任傳輸層信任存放區中的所有憑證。若要只信任特定憑證，請在 `ca_alias` 設定中列出其別名：

```yml
config:
  ca_alias:
    - <truststore-alias>
```

為 LDAP 設定個別的根 CA 時，請務必在所有 LDAP `config:` 設定執行個體中包含此設定，包括組態的 `authc` 與 `authz` 選項。
{: .note}

若要設定個別的根 CA，請使用下列其中一個組態選項：

```yml
config:
  pemtrustedcas_filepath: /full/path/to/trusted_cas.pem
```

```yml
config:
  pemtrustedcas_content: |-
    -----BEGIN CERTIFICATE-----
    MIID/jCCAuagAwIBAgIBATANBgkqhkiG9w0BAQUFADCBjzETMBEGCgmSJomT8ixk
    ARkWA2NvbTEXMBUGCgmSJomT8ixkARkWB2V4YW1wbGUxGTAXBgNVBAoMEEV4YW1w
    bGUgQ29tIEluYy4xITAfBgNVBAsMGEV4YW1wbGUgQ29tIEluYy4gUm9vdCBDQTEh
    ...
    -----END CERTIFICATE-----
```


名稱 | 說明
:--- | :---
`pemtrustedcas_filepath` | 包含 Active Directory/LDAP 伺服器根 CA 的 PEM 檔案路徑。相對路徑會依據 OpenSearch `config` 目錄解析。
`pemtrustedcas_content` | Active Directory/LDAP 伺服器的根 CA 內容。設定 `pemtrustedcas_filepath` 時不能使用。
`ca_alias` | Security 外掛程式針對 LDAP 連線所信任之傳輸層信任存放區憑證的別名陣列。僅在未設定 `pemtrustedcas_filepath` 與 `pemtrustedcas_content` 時使用。如果未設定，信任存放區中的所有憑證都會受到信任。


### 用戶端驗證

若要將用戶端憑證傳送至 LDAP 伺服器，請將 `enable_ssl_client_auth` 設為 `true`，並設定用戶端憑證與私密金鑰。只有在您使用 `pemtrustedcas_filepath` 或 `pemtrustedcas_content` 另外設定根 CA 時，Security 外掛程式才會讀取下列設定。否則，外掛程式會使用在 `opensearch.yml`（`plugins.security.ssl.transport.keystore_filepath`）中設定的傳輸層金鑰庫，且您必須透過 `cert_alias` 設定，指定金鑰庫中用戶端憑證的別名。

請設定下列其中一個組態選項：

```yml
config:
  enable_ssl_client_auth: true
  pemkey_filepath: /full/path/to/private.key.pem
  pemkey_password: private_key_password
  pemcert_filepath: /full/path/to/certificate.pem
```

或

```yml
config:
  enable_ssl_client_auth: true
  pemkey_content: |-
    -----BEGIN PRIVATE KEY-----
    MIID2jCCAsKgAwIBAgIBBTANBgkqhkiG9w0BAQUFADCBlTETMBEGCgmSJomT8ixk
    ARkWA2NvbTEXMBUGCgmSJomT8ixkARkWB2V4YW1wbGUxGTAXBgNVBAoMEEV4YW1w
    bGUgQ29tIEluYy4xJDAiBgNVBAsMG0V4YW1wbGUgQ29tIEluYy4gU2lnbmluZyBD
    ...
    -----END PRIVATE KEY-----
  pemkey_password: private_key_password
  pemcert_content: |-
    -----BEGIN CERTIFICATE-----
    MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQCHRZwzwGlP2FvL
    oEzNeDu2XnOF+ram7rWPT6fxI+JJr3SDz1mSzixTeHq82P5A7RLdMULfQFMfQPfr
    WXgB4qfisuDSt+CPocZRfUqqhGlMG2l8LgJMr58tn0AHvauvNTeiGlyXy0ShxHbD
    ...
    -----END CERTIFICATE-----
```

名稱 | 說明
:--- | :---
`pemkey_filepath` | 包含您憑證私密金鑰的檔案路徑。相對路徑會以 OpenSearch `config` 目錄為基準解析。
`pemkey_content` | 您憑證私密金鑰的內容。當已設定 `pemkey_filepath` 時無法使用。
`pemkey_password` | 您私密金鑰的密碼（若有）。
`pemcert_filepath` | 用戶端憑證的路徑。相對路徑會以 OpenSearch `config` 目錄為基準解析。
`pemcert_content` | 用戶端憑證的內容。當已設定 `pemcert_filepath` 時無法使用。
`cert_alias` | 傳輸層金鑰庫中用戶端憑證及其私密金鑰的別名。僅在未設定 `pemtrustedcas_filepath` 也未設定 `pemtrustedcas_content` 時使用。若 `enable_ssl_client_auth` 為 `true` 且使用傳輸層金鑰庫，則為必要。


### 已啟用的加密套件與通訊協定

您可以限制 LDAP 連線允許使用的加密套件與 TLS 通訊協定。例如，您可以只允許強度較高的加密套件，並將 TLS 版本限制為最新版本：

```yml
ldap:
  http_enabled: true
  ...
  authentication_backend:
    type: ldap
    config:
      enabled_ssl_ciphers:
        - "TLS_AES_256_GCM_SHA384"
        - "TLS_AES_128_GCM_SHA256"
        - "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384"
        - "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384"
      enabled_ssl_protocols:
        - "TLSv1.3"
        - "TLSv1.2"
```

名稱 | 說明
:--- | :---
`enabled_ssl_ciphers` | 陣列，已啟用的 TLS 加密套件。僅支援 Java 格式。
`enabled_ssl_protocols` | 陣列，已啟用的 TLS 通訊協定。僅支援 Java 格式。


---

## 使用 Active Directory 與 LDAP 進行驗證

若要使用 Active Directory/LDAP 進行驗證，請先在 `config/opensearch-security/config.yml` 的 `authc` 區段中設定對應的驗證網域：

```yml
authc:
  ldap:
    http_enabled: true
    order: 1
    http_authenticator:
      type: basic
      challenge: true
    authentication_backend:
      type: ldap
      config:
        ...
```

接著，將 Active Directory/LDAP 伺服器的[連線設定](#connection-settings)加入驗證網域的 config 區段：

```yml
config:
  enable_ssl: true
  enable_start_tls: false
  enable_ssl_client_auth: false
  verify_hostnames: true
  hosts:
    - ldap.example.com:8389
  bind_dn: cn=admin,dc=example,dc=com
  password: passw0rd
```

驗證的運作方式，是對 LDAP 樹狀結構的使用者子樹發出包含使用者名稱的 LDAP 查詢。

Security 外掛程式會先取得已設定的 LDAP 查詢，並將預留位置 `{0}` 替換為使用者認證資訊中的使用者名稱。

```yml
usersearch: '(sAMAccountName={0})'
```

接著對使用者子樹發出此查詢。系統會搜尋已設定之 `userbase` 下的整個子樹：

```yml
userbase: 'ou=people,dc=example,dc=com'
```

若查詢成功，Security 外掛程式會從 LDAP 項目擷取使用者名稱。您可以指定 Security 外掛程式應以 LDAP 項目中的哪個屬性作為使用者名稱：

```yml
username_attribute: uid
```

若未設定此鍵，或其值為 null，則會使用 LDAP 項目的辨別名稱（DN）。


### 組態摘要

名稱 | 說明
:--- | :---
`userbase` | 指定目錄中存放使用者資訊的子樹。
`follow_referrals` | 布林值。在搜尋與查找期間是否遵循 LDAP 轉介。預設為 `true`。請參閱 [LDAP 轉介](#ldap-referrals)。
`usersearch` | Security 外掛程式在嘗試驗證使用者時實際執行的 LDAP 查詢。變數 {0} 會替換為使用者名稱。預設為 `(sAMAccountName={0})`。
`username_attribute` | Security 外掛程式使用目錄項目的此屬性來尋找使用者名稱。若設為 null，則使用 DN（預設）。
`custom_attr_allowlist`  | 字串陣列。指定應可供變數替換使用的 LDAP 屬性。請參閱 [控制 LDAP 使用者屬性](#advanced-control-ldap-user-attributes)。
`custom_attr_maxval_len`  | 整數。指定每個屬性允許的最大長度。所有長度超過此值的屬性都會捨棄。值為 `0` 會完全停用自訂屬性。預設為 36。
`search_all_bases` | 布林值。是否在所有已設定的使用者基底中搜尋該使用者。若為 `true`，在多個使用者基底中都找到的使用者將無法登入。請參閱 [設定多個使用者與角色基底](#advanced-configuring-multiple-user-and-role-bases)。預設為 `false`。

### 完整驗證範例

```yml
ldap:
  http_enabled: true
  order: 1
  http_authenticator:
    type: basic
    challenge: true
  authentication_backend:
    type: ldap
    config:
      enable_ssl: true
      enable_start_tls: false
      enable_ssl_client_auth: false
      verify_hostnames: true
      hosts:
        - ldap.example.com:636
      bind_dn: cn=admin,dc=example,dc=com
      password: password
      userbase: 'ou=people,dc=example,dc=com'
      usersearch: '(sAMAccountName={0})'
      username_attribute: uid
```


---

## 使用 Active Directory 與 LDAP 進行授權

若要使用 Active Directory/LDAP 進行授權，請先在 `config.yml` 的 `authz` 區段中設定對應的授權網域：

```yml
authz:
  ldap:
    http_enabled: true
    authorization_backend:
      type: ldap
      config:
      ...
```

授權是從 LDAP 伺服器為已驗證使用者擷取後端角色的程序。這些伺服器通常與您用於驗證的伺服器相同，但您也可以使用不同的伺服器。唯一的要求是，您用來擷取角色的使用者必須確實存在於 LDAP 伺服器上。

因為 Security 外掛程式一律會檢查使用者是否存在於 LDAP 伺服器中，所以您也必須在 `authz` 區段中設定 `userbase`、`usersearch` 與 `username_attribute`。

授權的運作方式與驗證相似。Security 外掛程式會對 LDAP 樹狀結構的角色子樹發出包含使用者名稱的 LDAP 查詢。

或者，Security 外掛程式也可以擷取定義為使用者子樹中使用者項目直接屬性的角色。


### 方法 1：查詢角色子樹

Security 外掛程式會先取得用來擷取角色的 LDAP 查詢（`rolesearch`），並替換查詢中找到的所有變數。例如，對於標準的 Active Directory 安裝，您會使用下列角色搜尋：

```yml
rolesearch: '(member={0})'
```

您可以使用下列變數：

- `{0}` 會替換為使用者的 DN。
- `{1}` 會替換為 `username_attribute` 設定所定義的使用者名稱。
- `{2}` 會替換為已驗證使用者目錄項目中的任意屬性值。

變數 `{2}` 是指使用者目錄項目中的屬性。您應使用的屬性由 `userroleattribute` 設定指定：

```yml
userroleattribute: myattribute
```

接著，Security 外掛程式會對已設定的角色子樹發出替換後的查詢。系統會搜尋 `rolebase` 下的整個子樹：

```yml
rolebase: 'ou=groups,dc=example,dc=com'
```

如果您使用巢狀角色（身為其他角色成員的角色），可以設定 Security 外掛程式來解析這些角色：

```yml
resolve_nested_roles: true
```

擷取所有角色後，Security 外掛程式會從角色項目的可設定屬性中擷取最終的角色名稱：

```yml
rolename: cn
```

如果未設定此項，Security 外掛程式會使用角色項目的 `name` 屬性。如果角色項目沒有此屬性，就會略過該角色。若要使用角色項目的 DN 作為角色名稱，請將 `rolename` 設為 `dn`。您現在可以使用此角色名稱，將其對應到 `roles_mapping.yml` 中定義的一或多個 Security 外掛程式角色。


### 方法 2：使用使用者的屬性作為角色名稱

如果您將角色儲存為使用者子樹中使用者項目的直接屬性，只需設定屬性名稱：

```yml
userrolename: roles
```

您可以設定多個屬性名稱：

```yml
userrolename: roles, otherroles
```

如果屬性值是 DN，Security 外掛程式會將其視為角色項目，並使用 `rolename` 設定擷取角色名稱。其他值則依原樣用作角色名稱。

此方法可以與查詢角色子樹結合使用。Security 外掛程式會先從使用者的角色屬性擷取角色，再執行角色搜尋。

如果您不使用或沒有角色子樹，可以完全停用角色搜尋：

```yml
rolesearch_enabled: false
```


### （進階）控制 LDAP 使用者屬性

預設情況下，Security 外掛程式會讀取所有 LDAP 使用者屬性，並提供這些屬性用於索引名稱變數替換與 DLS 查詢變數替換。如果您的 LDAP 項目有大量屬性，您可能會想控制要提供哪些屬性。屬性越少，效能越好。

請注意，此設定是在 config.yml 檔案的驗證 `authc` 區段中進行。

名稱 | 說明
:--- | :---
`custom_attr_allowlist`  | 字串陣列。指定應提供用於變數替換的 LDAP 屬性。
`custom_attr_maxval_len`  | 整數。指定每個屬性允許的長度上限。所有長度超過此值的屬性都會被捨棄。值為 `0` 時會完全停用自訂屬性。預設為 36。

範例：

```yml
authc:
  ldap:
    http_enabled: true
    authentication_backend:
      type: ldap
      config:
        custom_attr_allowlist:
          - attribute1
          - attribute2
        custom_attr_maxval_len: 36
      ...
```


### （進階）將特定使用者排除在角色查找之外

如果您使用多種驗證方法，將特定使用者排除在 LDAP 角色查找之外會很合理。

請考慮典型 OpenSearch Dashboards 設定的下列情境：所有 OpenSearch Dashboards 使用者都儲存在 LDAP/Active Directory 伺服器中。

不過，您還有一個 OpenSearch Dashboards 伺服器使用者。OpenSearch Dashboards 會使用此使用者來管理已儲存的物件，並執行監控與維護工作。您不想將此使用者新增到 Active Directory 安裝中，而是要將它儲存在 Security 外掛程式的內部使用者資料庫中。

在此情況下，將 OpenSearch Dashboards 伺服器使用者排除在 LDAP 授權之外會很合理，因為我們已經知道沒有對應的項目。您可以使用 `skip_users` 組態設定來定義應略過哪些使用者。支援萬用字元與規則運算式：

```yml
skip_users:
  - kibanaserver
  - 'cn=Jane Doe,ou*people,o=TEST'
  - '/\S*/'
```


### （進階）將角色排除在巢狀角色查找之外

如果您的 LDAP 安裝中的使用者擁有大量角色，而且您也需要解析巢狀角色，可能會遇到效能問題。

不過，在大多數情況下，並非所有使用者角色都與 OpenSearch 和 OpenSearch Dashboards 相關。您可能只需要幾個角色。在此情況下，您可以使用巢狀角色篩選功能，定義一份不解析巢狀角色的角色 DN 清單。列出的角色仍會保留在使用者的角色清單中，但 Security 外掛程式不會搜尋包含這些角色的角色。支援萬用字元與規則運算式。

只有當 `resolve_nested_roles` 為 `true` 時，這項設定才會生效：

```yml
nested_role_filter:
  - 'cn=Jane Doe,ou*people,o=TEST'
  - ...
```


### 組態摘要

名稱 | 說明
:--- | :---
`rolebase`  | 指定目錄中儲存角色／群組資訊的子樹。
`follow_referrals` | 布林值。在搜尋與查找期間是否遵循 LDAP 轉介。預設為 `true`。請參閱 [LDAP 轉介](#ldap-referrals)。
`rolesearch` | Security 外掛程式在嘗試判定使用者角色時所執行的實際 LDAP 查詢。您可以在此使用三個變數（請參閱下列說明）。
`userroleattribute`  | 使用者項目中用於 `{2}` 變數替換的屬性。
`userrolename`  | 如果使用者的角色／群組並非儲存在群組子樹中，而是作為使用者目錄項目的屬性，請在此定義此屬性名稱。預設為 `memberOf`。
`rolename`  | 應作為角色名稱使用的角色項目屬性。設為 `dn` 即可使用角色項目的 DN。預設為 `name`。
`resolve_nested_roles`  | 布林值。是否解析巢狀角色。預設為 `false`。
`max_nested_depth`  | 整數。當 `resolve_nested_roles` 為 `true` 時，此項定義巢狀角色查找的深度上限。設定較小的值可以減少從 LDAP 擷取的資料量並縮短驗證時間，但代價是無法發現深度巢狀的角色。預設為 `30`。
`skip_users`  | 擷取角色時應略過的使用者陣列。支援萬用字元與規則運算式。
`exclude_roles`  | 擷取角色時應排除的角色陣列。支援萬用字元。
`nested_role_filter`  | 不解析巢狀角色的角色 DN 陣列。支援萬用字元與規則運算式。
`rolesearch_enabled`  | 布林值。啟用或停用角色搜尋。預設為 `true`。
`custom_return_attributes`  | 字串陣列。指定要向 LDAP 伺服器請求哪些屬性。


### 完整的授權範例

```yml
authz:
  ldap:
    http_enabled: true
    authorization_backend:
      type: ldap
      config:
        enable_ssl: true
        enable_start_tls: false
        enable_ssl_client_auth: false
        verify_hostnames: true
        hosts:
          - ldap.example.com:636
        bind_dn: cn=admin,dc=example,dc=com
        password: password
        userbase: 'ou=people,dc=example,dc=com'
        usersearch: '(uid={0})'
        username_attribute: uid
        rolebase: 'ou=groups,dc=example,dc=com'
        rolesearch: '(member={0})'
        userroleattribute: null
        userrolename: none
        rolename: cn
        resolve_nested_roles: true
        skip_users:
          - kibanaserver
          - 'cn=Jane Doe,ou*people,o=TEST'
          - '/\S*/'
```

### （進階）設定多個使用者基底與角色基底

若要在 `authc` 和／或 `authz` 區段中設定多個使用者基底，請使用下列語法：

```yml
        ...
        bind_dn: cn=admin,dc=example,dc=com
        password: password
        users:
          primary-userbase:
             base: 'ou=people,dc=example,dc=com'
             search: '(uid={0})'
          secondary-userbase:
             base: 'cn=users,dc=example,dc=com'
             search: '(uid={0})'
        username_attribute: uid
        ...
```

驗證期間，Security 外掛程式會逐一搜尋使用者基底，並使用第一個包含相符項目的使用者基底。若要搜尋所有使用者基底，請在 `authc` 區段中將 `search_all_bases` 設為 `true`。在此情況下，如果使用者名稱符合多個使用者基底中的項目，登入就會失敗。

同樣地，請使用下列設定，在 `authz` 區段中設定多個角色基底：

```yml
        ...
        username_attribute: uid
        roles:
          primary-rolebase:
            base: 'ou=groups,dc=example,dc=com'
            search: '(uniqueMember={0})'
          secondary-rolebase:
            base: 'ou=othergroups,dc=example,dc=com'
            search: '(member={0})'
        userroleattribute: null
        ...
```

### 範例：使用多個使用者基底與角色基底進行驗證與授權

```yml
authc:
  ...
  ldap:
    http_enabled: true
    order: 1
    http_authenticator:
      type: basic
      challenge: true
    authentication_backend:
      type: ldap
      config:
        enable_ssl: true
        enable_start_tls: false
        enable_ssl_client_auth: false
        verify_hostnames: true
        hosts:
          - ldap.example.com:636
        bind_dn: cn=admin,dc=example,dc=com
        password: password
        users:
          primary-userbase:
             base: 'ou=people,dc=example,dc=com'
             search: '(uid={0})'
          secondary-userbase:
             base: 'cn=users,dc=example,dc=com'
             search: '(uid={0})'
        username_attribute: uid
authz:
  ldap:
    http_enabled: true
    authorization_backend:
      type: ldap
      config:
        enable_ssl: true
        enable_start_tls: false
        enable_ssl_client_auth: false
        verify_hostnames: true
        hosts:
          - ldap.example.com:636
        bind_dn: cn=admin,dc=example,dc=com
        password: password
        users:
          primary-userbase:
             base: 'ou=people,dc=example,dc=com'
             search: '(uid={0})'
          secondary-userbase:
             base: 'cn=users,dc=example,dc=com'
             search: '(uid={0})'
        username_attribute: uid
        roles:
          primary-rolebase:
            base: 'ou=groups,dc=example,dc=com'
            search: '(uniqueMember={0})'
          secondary-rolebase:
            base: 'ou=othergroups,dc=example,dc=com'
            search: '(member={0})'
        userroleattribute: null
        userrolename: none
        rolename: cn
        resolve_nested_roles: true
```
