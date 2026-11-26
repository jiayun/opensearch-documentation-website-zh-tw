---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "設定安全性後端"
parent: Configuration
nav_order: 20
redirect_from:
 - /security-plugin/configuration/configuration/
---

# 設定安全性後端

設定 Security 外掛程式時，首要步驟之一是決定要使用哪一種驗證後端。後端在驗證中所扮演的角色，說明於[驗證流程的步驟 2 與步驟 3]({{site.url}}{{site.baseurl}}/security/authentication-backends/authc-index/#authentication-flow)。此外掛程式具有內部使用者資料庫，但許多人偏好使用既有的驗證後端，例如 LDAP 伺服器，或將兩者搭配使用。

用來設定驗證與授權後端的主要檔案，是 OpenSearch 組態目錄中 `opensearch-security` 目錄內的 `config.yml`。例如，在 Docker 映像中，此檔案位於 `/usr/share/opensearch/config/opensearch-security/config.yml`；在 RPM 與 Debian 安裝中，則位於 `/etc/opensearch/opensearch-security/config.yml`。此檔案定義 Security 外掛程式如何擷取使用者認證資訊、如何驗證認證資訊，以及當所選取的驗證與授權後端支援此功能時，外掛程式如何取得其他角色。如需設定特定後端的相關資訊，請參閱[驗證後端]({{site.url}}{{site.baseurl}}/security/authentication-backends/authc-index/)。

`config.yml` 檔案包含三個主要部分：

```yml
config:
  dynamic:
    http:
      ...
    authc:
      ...
    authz:
      ...
```

以下各節說明 `config.yml` 檔案各部分的主要元素，並提供其組態的基本範例。如需更詳細的範例，請參閱 [GitHub 上的範例檔案](https://github.com/opensearch-project/security/blob/{{site.opensearch_version}}.0/config/config.yml)。


## HTTP

`http` 區段的格式如下：

```yml
http:
  anonymous_auth_enabled: <true|false>
  xff: # optional section
    enabled: <true|false>
    internalProxies: <string> # Regex pattern
    remoteIpHeader: <string> # Name of the header in which to look. Default is X-Forwarded-For
```

下表說明此組態所使用的設定。

| 設定 | 說明 |
| :--- |:---|
| `anonymous_auth_enabled` | 啟用或停用匿名驗證。當為 `true` 時，HTTP 驗證器會嘗試在 HTTP 請求中尋找使用者認證資訊。若找到認證資訊，該使用者即通過驗證。若請求不含 `Authorization` 標頭，則會將使用者驗證為 _匿名_ 使用者。此使用者的使用者名稱為 `opendistro_security_anonymous`，並擁有一個名為 `opendistro_security_anonymous_backendrole` 的後端角色。不含 `Authorization` 標頭的請求不會收到驗證挑戰，除非請求包含 `auth_type` 查詢參數，且其值不是 `anonymous`。如需詳細資訊，請參閱[挑戰設定]({{site.url}}{{site.baseurl}}/security/authentication-backends/basic-authc/#the-challenge-setting)。 |
| `xff` | 用來設定以代理為基礎的驗證。如需此後端的詳細資訊，請參閱[以代理為基礎的驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/proxy/)。 |

如需如何設定匿名驗證的說明，請參閱[匿名驗證]({{site.url}}{{site.baseurl}}/security/access-control/anonymous-authentication/)。  
{: .important }

## 驗證

`authc` 區段的格式如下：

```yml
authc:
  <domain_name>:
    http_enabled: <true|false>
    order: <integer>
    http_authenticator:
      ...
    authentication_backend:
      ...
```

`authc` 區段中的項目稱為*驗證網域*。它指定從何處取得使用者認證資訊，以及應向哪個後端驗證這些認證資訊。

您可以使用一個以上的驗證網域。每個驗證網域都有名稱（例如 `basic_auth_internal`）、用於在 REST 層啟用該網域的設定，以及 `order`。此順序可將多個驗證網域串接在一起。Security 外掛程式會依您提供的順序使用這些網域。若使用者透過其中一個網域成功驗證，Security 外掛程式會略過其餘網域。

此部分組態中通常會出現的設定列於下表。

| 設定 | 說明 |
| :--- | :--- |
| `http_enabled` | 啟用或停用 REST 層上的驗證。預設為 `true`（啟用）。 |
| `order` | 當組合設定多個後端時，決定以驗證請求查詢驗證網域的順序。一旦驗證成功，就不需要查詢其餘網域。其值為整數。 |

`http_authenticator` 定義會指定 HTTP 層的驗證方法。下列範例顯示用於定義 HTTP 驗證器的語法：

```yml
http_authenticator:
  type: <type>
  challenge: <true|false>
  config:
    ...
```

`http_authenticator` 的 `type` 設定接受下列值。

| 值 | 說明 |
| :--- | :--- |
| `basic` | HTTP 基本驗證。如需詳細資訊，請參閱 [HTTP 基本驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/basic-authc/)。 |
| `kerberos` | Kerberos 驗證。如需詳細資訊，請參閱 [Kerberos 驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/kerberos/)。 |
| `jwt` | JSON Web Token (JWT) 驗證。如需詳細資訊，請參閱 [JSON Web Token]({{site.url}}{{site.baseurl}}/security/authentication-backends/jwt/)。 |
| `openid` | OpenID Connect 驗證。如需詳細資訊，請參閱 [OpenID Connect]({{site.url}}{{site.baseurl}}/security/authentication-backends/openid-connect/)。 |
| `saml` | SAML 驗證。如需詳細資訊，請參閱 [SAML]({{site.url}}{{site.baseurl}}/security/authentication-backends/saml/)。 |
| `proxy`, `extended-proxy` | 以代理為基礎的驗證。`extended-proxy` 類型的驗證器可讓您傳遞額外的使用者屬性，以供文件層級安全性使用。如需詳細資訊，請參閱[以代理為基礎的驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/proxy/)。 |
| `clientcert` | 透過用戶端 TLS 憑證進行驗證。此憑證必須受到節點 truststore 中某個根憑證授權單位 (CA) 的信任。如需詳細資訊，請參閱[用戶端憑證驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/client-auth/)。 |

設定 HTTP 驗證器後，您必須指定要向哪個後端系統驗證使用者：

```yml
authentication_backend:
  type: <type>
  config:
    ...
```

下表顯示 `authentication_backend` 底下 `type` 設定的可能值。

| 值 | 說明 |
| :--- | :--- |
| `noop` | 不會再對任何後端系統執行進一步的驗證。若 HTTP 驗證器已完整驗證使用者（例如 JWT 或用戶端憑證驗證），請使用 `noop`。 |
| `internal` | 使用 `internal_users.yml` 中定義的使用者與角色進行驗證。 |
| `ldap` | 向 LDAP 伺服器驗證使用者。此設定需要[其他 LDAP 專用的組態設定]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)。 |


## 授權

`authz` 組態用於從 LDAP 實作擷取後端角色。使用者通過驗證後，Security 外掛程式可以選擇性地從後端系統收集其他角色。授權組態的格式如下：

```yml
authz:
  <name>:
    http_enabled: <true|false>
    authorization_backend:
      type: <type>
      config:
        ...
```

您可以在此區段定義多個項目，方式與驗證項目相同。不過在此情況下，執行順序並不重要，且不會使用 `order` 設定。

下表列出 `authorization_backend` 下 `type` 設定的可能值。

| 值 | 說明 |
| :--- | :--- |
| `noop` | 完全略過授權組態步驟。 |
| `internal` | 從 `internal_users.yml` 中定義的使用者擷取後端角色。 |
| `ldap` | 從 LDAP 伺服器擷取其他角色。此設定需要[其他 LDAP 專用組態設定]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)。 |


## 後端組態範例

以下 `config.yml` 檔案串接兩個驗證網域，並新增一個授權網域。Security 外掛程式會先嘗試對內部使用者資料庫驗證使用者。若失敗，則嘗試 LDAP 伺服器。對於透過 LDAP 驗證的使用者，外掛程式會擷取使用者的 LDAP 群組，並將它們指派為後端角色：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    http:
      anonymous_auth_enabled: false
    authc:
      basic_internal_auth_domain:
        http_enabled: true
        order: 0
        http_authenticator:
          type: basic
          challenge: false
        authentication_backend:
          type: internal
      ldap_auth_domain:
        http_enabled: true
        order: 1
        http_authenticator:
          type: basic
          challenge: true
        authentication_backend:
          type: ldap
          config:
            hosts:
              - ldap.example.com:389
            bind_dn: cn=readonly,dc=example,dc=com
            password: <bind-password>
            userbase: ou=People,dc=example,dc=com
            usersearch: (cn={0})
            username_attribute: cn
    authz:
      ldap_roles:
        http_enabled: true
        authorization_backend:
          type: ldap
          config:
            hosts:
              - ldap.example.com:389
            bind_dn: cn=readonly,dc=example,dc=com
            password: <bind-password>
            userbase: ou=People,dc=example,dc=com
            usersearch: (cn={0})
            username_attribute: cn
            skip_users:
              - admin
              - kibanaserver
            rolebase: ou=Groups,dc=example,dc=com
            rolesearch: (uniqueMember={0})
            userrolename: disabled
            rolename: cn
```
{% include copy.html %}

在此範例中，只有最後一個驗證網域將 `challenge` 設為 `true`，因此沒有認證資訊的請求只會收到一次 HTTP 基本驗證質詢。`skip_users` 設定可防止外掛程式為內部使用者查詢 LDAP 群組。此範例連線至 LDAP 伺服器時未使用 TLS。在正式環境中，請為 LDAP 連線啟用 TLS。如需詳細資訊，請參閱 [Active Directory 與 LDAP]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)。

修改 `config.yml` 之後，請使用 [`securityadmin.sh`]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/) 套用變更。OpenSearch 發行版隨附的預設 `config.yml` 檔案包含其他組態範例。


## 透過 gRPC 進行驗證與授權
**3.5 版導入**
{: .label .label-purple }

啟用 Security 外掛程式且未以僅 SSL 模式執行時，透過 gRPC 的請求須經過驗證與授權。gRPC 傳輸層與 HTTP 層共用所有驗證後端，並遵循驗證網域中的 `http_enabled` 設定。透過 gRPC 僅支援 JWT 驗證。如需詳細資訊，請參閱[搭配 gRPC 使用 JWT 驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/jwt/#using-jwt-authentication-with-grpc)。

## 後續步驟

若要了解如何設定驗證後端，請參閱[驗證後端]({{site.url}}{{site.baseurl}}/security/authentication-backends/)文件。您也可以使用下列主題清單中的連結，檢視特定後端的文件：

* [HTTP 基本驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/basic-authc/)
* [JSON Web Token]({{site.url}}{{site.baseurl}}/security/authentication-backends/jwt/)
* [OpenID Connect]({{site.url}}{{site.baseurl}}/security/authentication-backends/openid-connect/)
* [SAML]({{site.url}}{{site.baseurl}}/security/authentication-backends/saml/)
* [Active Directory 與 LDAP]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)
* [以代理為基礎的驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/proxy/)
* [用戶端憑證驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/client-auth/)
* [Kerberos 驗證]({{site.url}}{{site.baseurl}}/security/authentication-backends/kerberos/)

## 疑難排解

如需常見組態問題的解決方法，請參閱下列頁面：

* [OpenID Connect 疑難排解]({{site.url}}{{site.baseurl}}/security/authentication-backends/troubleshoot-openid-connect/)
* [SAML 疑難排解]({{site.url}}{{site.baseurl}}/security/authentication-backends/troubleshoot-saml/)
* [TLS 疑難排解]({{site.url}}{{site.baseurl}}/security/configuration/troubleshoot-tls/)
* [securityadmin.sh 疑難排解]({{site.url}}{{site.baseurl}}/security/configuration/troubleshoot-security-admin/)
