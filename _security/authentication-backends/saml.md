---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: SAML
parent: Authentication backends
nav_order: 55
has_children: true
has_toc: false
redirect_from:
  - /security/configuration/saml/
  - /security-plugin/configuration/saml/
---

# SAML 驗證

Security 外掛程式支援透過 SAML 單一登入進行使用者驗證。Security 外掛程式實作 SAML 2.0 通訊協定的網頁瀏覽器 SSO 規範。

此規範適用於網頁瀏覽器。它並非針對 Security 外掛程式驗證使用者的通用方式，因此其主要使用案例是支援 OpenSearch Dashboards 單一登入。


## Docker 範例

我們提供一個功能完整的範例，協助您了解如何搭配 OpenSearch Dashboards 使用 SAML。

1. 前往示範存放庫的 [saml-demo 分支](https://github.com/opensearch-project/demos/tree/saml-demo)，並將其下載到您選擇的資料夾。如果您不熟悉如何使用 GitHub，請參閱 [OpenSearch 入門指南](https://github.com/opensearch-project/demos/blob/main/ONBOARDING.md) 以取得說明。

1. 前往 `demo` 資料夾：
   ```zsh
   $ cd <path-to-demos-folder>/demo
   ```

1. 視需要檢閱下列檔案：

   * `.env`：
     * 定義要使用的 OpenSearch 與 OpenSearch Dashboards 版本。預設為最新版本（{{site.opensearch_major_minor_version}}）。
     * 定義 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 變數，此變數是以示範安全性組態啟動 OpenSearch 的必要項目。
   * `./custom-config/opensearch_dashboards.yml`：包含預設 `opensearch_dashboards.yml` 檔案的 SAML 設定。
   * `./custom-config/config.yml`：設定 SAML 以進行驗證。
   * `docker-compose.yml`：定義一個 OpenSearch 伺服器節點、一個 OpenSearch Dashboards 伺服器節點，以及一個 SAML 伺服器節點。
   * `./saml/config/authsources.php`：包含此 SAML 網域可以驗證的使用者清單。

1. 從命令列執行：
   ```zsh
   $ docker compose up
   ```

1. 在 [http://localhost:5601](http://localhost:5601){:target='\_blank'} 存取 OpenSearch Dashboards。

1. 選取 `Log in with single sign-on`。系統會將您重新導向至 SAML 登入頁面。

1. 使用 `./saml/config/authsources.php` 中定義的使用者登入 OpenSearch Dashboards（例如 `user1`，密碼為 `user1pass`）。

1. 登入後，請注意畫面右上角顯示的使用者 ID 與 SAML 伺服器的 `./saml/config/authsources.php` 中所定義使用者的 `NameID` 屬性相同（亦即 `user1` 的 `saml-test`）。

1. 如果您想檢查 SAML 伺服器，請執行 `docker ps` 以找出其容器 ID，然後執行 `docker exec -it <container-id> /bin/bash`。

   特別是，檢閱 `/var/www/simplesamlphp/config/` 與 `/var/www/simplesamlphp/metadata/` 目錄的內容可能會有幫助。


## 啟用 SAML

若要使用 SAML 進行驗證，您需要在 `config/opensearch-security/config.yml` 的 `authc` 區段中設定對應的驗證網域。因為 SAML 僅在 HTTP 層運作，所以您不需要任何 `authentication_backend`，並可以將其設為 `noop`。請將本頁所述的所有 SAML 專屬設定放在 SAML HTTP 驗證器的 `config` 區段中：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      saml_auth_domain:
        http_enabled: true
        order: 1
        http_authenticator:
          type: saml
          challenge: true
          config:
            idp:
              metadata_file: okta.xml
              ...
        authentication_backend:
          type: noop
```

在 `config.yml` 中設定 SAML 之後，您還必須[在 OpenSearch Dashboards 中啟用它](#opensearch-dashboards-configuration)。


## 執行多個驗證網域

我們建議至少再新增一個驗證網域，例如 LDAP 或內部使用者資料庫，以便在不使用 SAML 的情況下支援對 OpenSearch 的 API 存取。對於 OpenSearch Dashboards 以及內部 OpenSearch Dashboards 伺服器使用者，您也必須新增另一個支援基本驗證的驗證網域。此驗證網域應放在鏈結中的第一個位置，且必須將 `challenge` 旗標設為 `false`：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      basic_internal_auth_domain:
        http_enabled: true
        order: 0
        http_authenticator:
          type: basic
          challenge: false
        authentication_backend:
          type: internal
      saml_auth_domain:
        http_enabled: true
        order: 1
        http_authenticator:
          type: saml
          challenge: true
          config:
            ...
        authentication_backend:
          type: noop
```

基本驗證網域必須將 `challenge` 設為 `false`，且其 `order` 值必須設定得比 SAML 網域更低，因為只有一個網域可以對請求提出挑戰。對於沒有認證資訊的請求，Security 外掛程式會選取 `order` 中第一個具有 `challenge: true` 的網域，並傳送該網域的挑戰。如果挑戰是由基本驗證網域發出，瀏覽器會顯示基本驗證對話方塊，而不會將使用者重新導向至 IdP。

因此，若要讓 SAML 登入如預期運作，SAML 網域必須是第一個具有 `challenge: true` 的網域。因為 `challenge` 預設為 `true`，請在其他每個網域上明確設定 `challenge: false`，包括任何其他 SAML 網域。

如需詳細資訊，請參閱 [挑戰設定]({{site.url}}{{site.baseurl}}/security/authentication-backends/basic-authc/#the-challenge-setting)。

## 身分提供者中繼資料

SAML 身分提供者 (IdP) 會提供一份 SAML 2.0 中繼資料檔案，描述 IdP 的功能與組態。Security 外掛程式可以從 URL、檔案，或直接從組態讀取 IdP 中繼資料。您的選擇取決於您的 IdP 與偏好。您必須設定其中一個來源。

名稱 | 說明
:--- | :---
`idp.metadata_file` | IdP 的 SAML 2.0 中繼資料檔案路徑。請將中繼資料檔案放在 OpenSearch 的 `config` 目錄中。路徑必須相對於 `config` 目錄指定。若 `idp.metadata_url` 與 `idp.metadata_content` 皆未設定，則此項為必要。
`idp.metadata_url` | IdP 的 SAML 2.0 中繼資料 URL。若 `idp.metadata_file` 與 `idp.metadata_content` 皆未設定，則此項為必要。
`idp.metadata_content` | IdP 的 SAML 2.0 中繼資料 XML。若 `idp.metadata_url` 與 `idp.metadata_file` 皆未設定，則此項為必要。

### 中繼資料重新整理

如果您設定 `idp.metadata_url`，Security 外掛程式會定期從 URL 重新載入中繼資料。距離下次重新整理的時間，是中繼資料有效期間乘以 `idp.refresh_delay_factor`。有效期間為 `idp.max_refresh_delay`；如果中繼資料指定了較短的有效期間，則使用該期間。使用預設設定，且中繼資料未指定有效期間時，Security 外掛程式會每 3 小時重新載入中繼資料。

請使用下列設定來設定重新整理間隔。

名稱 | 說明
:--- | :---
`idp.min_refresh_delay` | 兩次中繼資料重新整理之間的最短時間，單位為毫秒。如果重新整理失敗，Security 外掛程式會在此時間之後重試。預設為 `60000`（1 分鐘）。
`idp.max_refresh_delay` | 中繼資料的最長有效期間，單位為毫秒。預設為 `14400000`（4 小時）。
`idp.refresh_delay_factor` | 中繼資料有效期間經過此比例後，Security 外掛程式會重新載入中繼資料。預設為 `0.75`。


## IdP 與服務提供者實體 ID

實體 ID 是 SAML 實體的全域唯一名稱，可以是 IdP 或服務提供者 (SP)。IdP 實體 ID 通常由您的 IdP 提供。SP 實體 ID 是您在 IdP 中所設定之應用程式或用戶端的名稱。我們建議為 OpenSearch Dashboards 新增一個應用程式，並使用 OpenSearch Dashboards 安裝的 URL 作為 SP 實體 ID。

名稱 | 說明
:--- | :---
`idp.entity_id` | 您的 IdP 實體 ID。必要。
`sp.entity_id` | 服務提供者的實體 ID。必要。

## JWT 驗證的時間差異補償

成功透過 SAML 登入後，Security 外掛程式會將 SAML 回應交換為自行簽署的 JSON Web Token (JWT)。在之後的每個請求中，外掛程式會驗證此權杖的 `nbf`（不早於）與 `exp`（到期）宣告。如果 OpenSearch 節點的時鐘未同步，此驗證可能會失敗。

預設情況下，Security 外掛程式允許 30 秒的容差。若要變更此容差，請在 SAML `config` 的 `jwt` 區段中設定 `jwt_clock_skew_tolerance_seconds`。此設定不會影響 SAML 斷言的驗證：

```yml
http_authenticator:
  type: saml
  challenge: true
  config:
    idp:
      metadata_file: okta.xml
    jwt:
      jwt_clock_skew_tolerance_seconds: 20
```

## OpenSearch Dashboards 設定

網頁瀏覽器 SSO 規範透過 HTTP GET 或 POST 交換資訊。例如，您登入 IdP 之後，IdP 會將包含 SAML 回應的 HTTP POST 傳回 OpenSearch Dashboards。您必須設定 HTTP 請求所傳送目的地的 OpenSearch Dashboards 安裝基底 URL。

名稱 | 說明
:--- | :---
`kibana_url` | OpenSearch Dashboards 基底 URL。必要。


## 使用者名稱與角色屬性

主體（例如使用者名稱）通常儲存在 SAML 回應的 `NameID` 元素中：

```
<saml2:Subject>
  <saml2:NameID>admin</saml2:NameID>
  ...
</saml2:Subject>
```

如果您的 IdP 符合 SAML 2.0 規格，則不需要進行任何特別設定。如果您的 IdP 使用不同的元素名稱，也可以明確指定其名稱。

角色屬性為選用。不過，大多數 IdP 也可以設定為在 SAML 斷言中加入角色。若有這些角色，您可以在[角色對應]({{site.url}}{{site.baseurl}}/security/access-control/index/#concepts)中使用它們：

```
<saml2:Attribute Name='Role'>
  <saml2:AttributeValue >Everyone</saml2:AttributeValue>
  <saml2:AttributeValue >Admins</saml2:AttributeValue>
</saml2:Attribute>
```

如果您想從 SAML 回應擷取角色，必須指定包含角色的元素名稱。

名稱 | 說明
:--- | :---
`subject_key` | SAML 回應中儲存主體的屬性。選用。若未設定，則使用 `NameID` 屬性。
`roles_key` | SAML 回應中儲存角色的屬性。選用。若未設定，則不使用任何角色。
`roles_separator` | 用來將角色屬性的每個值分割成多個角色的規則運算式。例如，如果角色屬性包含值 `admin,developer`，將 `roles_separator` 設為 `,` 會產生角色 `admin` 與 `developer`。選用。若未設定，則每個屬性值會用作一個角色。


## 請求簽署

Security 外掛程式傳送到 IdP 的請求可以選擇性地簽署。請使用下列設定來設定請求簽署。

名稱 | 說明
:--- | :---
`sp.signature_private_key` | 用來簽署請求或解碼加密斷言的私密金鑰。選用。設定 `sp.signature_private_key_filepath` 時無法使用。
`sp.signature_private_key_password` | 私密金鑰的密碼（若有）。
`sp.signature_private_key_filepath` | 私密金鑰的路徑。檔案必須放在 OpenSearch `config` 目錄下，且路徑必須相對於同一目錄指定。
`sp.signature_algorithm` | 用來簽署請求的演算法。請指定下一個表格 **值** 欄中列出的演算法 URI。預設為 `http://www.w3.org/2001/04/xmldsig-more#rsa-sha256`。

私密金鑰必須為 PKCS#8 格式。如果您要使用加密的金鑰，必須使用與 PKCS#12 相容的演算法 (3DES) 進行加密。

Security 外掛程式支援下列簽章演算法。

演算法 | 值
:--- | :---
`DSA_SHA1` | `http://www.w3.org/2000/09/xmldsig#dsa-sha1`
`RSA_SHA1` | `http://www.w3.org/2000/09/xmldsig#rsa-sha1`
`RSA_SHA256` | `http://www.w3.org/2001/04/xmldsig-more#rsa-sha256`
`RSA_SHA384` | `http://www.w3.org/2001/04/xmldsig-more#rsa-sha384`
`RSA_SHA512` | `http://www.w3.org/2001/04/xmldsig-more#rsa-sha512`


## 登出

IdP 通常會在其 SAML 2.0 中繼資料中提供各自的登出 URL 資訊。若是如此，Security 外掛程式會使用這些 URL，在 OpenSearch Dashboards 中呈現正確的登出連結。如果您的 IdP 不支援明確登出，可以在使用者再次造訪 OpenSearch Dashboards 時強制重新登入。

名稱 | 說明
:--- | :---
`sp.forceAuthn` | 即使使用者與 IdP 有作用中的工作階段，仍強制重新登入。若未設定，則只有在 IdP 中繼資料未包含 `HTTP-Redirect` 繫結的登出 URL 時，才會強制重新登入。

Security 外掛程式只支援 `HTTP-Redirect` 登出繫結。請確認已在您的 IdP 中正確設定此繫結。


## 交換金鑰設定

與其他通訊協定不同，SAML 並非設計用來在每個請求中交換使用者認證資訊。Security 外掛程式會將 SAML 回應換成一個輕量 JWT，其中儲存已驗證的使用者屬性。此權杖由您選擇的交換金鑰簽署。請注意，變更此金鑰後，所有以此金鑰簽署的權杖會立即失效。

名稱 | 說明
:--- | :---
`exchange_key` | 用來簽署權杖的金鑰。演算法為 HMACSHA512，因此建議使用 64 個字元，例如 `9a2h8ajasdfhsdiydfn7dtd6d5ashsd89a2h8ajasdHhsdiyLfn7dtd6d5ashsdI`。Security 外掛程式會將該值解碼為 Base64URL 字串，因此金鑰必須是有效的 Base64URL。例如，金鑰不能包含空格、`+` 或 `/`。請務必為 `exchange_key` 輸入值，否則會傳回錯誤。
`jwt.expiry` | Security 外掛程式在成功完成 SAML 登入後所核發權杖的到期時間。請以 `<base>[ + <minutes>]` 格式指定值。請參閱[權杖到期](#token-expiration)。預設為 `AUTO`。

### 權杖到期

`jwt.expiry` 設定由基底值組成，後面可以選擇性地接上 `+` 以及以整數分鐘計的偏移。下表列出支援的基底值。

基底值 | 權杖到期時間
:--- | :---
`AUTO` | SAML 回應的 `SessionNotOnOrAfter` 時間。會忽略偏移。如果 SAML 回應未包含 `SessionNotOnOrAfter`，權杖會在偏移時間後到期；若未指定偏移，則在 60 分鐘後到期。
`NOW` | 權杖核發之後的偏移。若沒有偏移，權杖會在核發當下立即到期，因此使用 `NOW` 時請一律指定偏移。
`SESSION` | SAML 回應的 `SessionNotOnOrAfter` 時間之後的偏移。如果 SAML 回應未包含 `SessionNotOnOrAfter`，登入會失敗。

如果值的格式無效，Security 外掛程式會記錄錯誤並使用 `AUTO`。

例如，下列組態會核發在核發 8 小時後到期的權杖：

```yml
http_authenticator:
  type: saml
  challenge: true
  config:
    idp:
      metadata_file: okta.xml
    jwt:
      expiry: NOW + 480
```



## TLS 設定

如果您從 URL 載入 IdP 中繼資料，建議使用 SSL/TLS。如果您使用 Okta 或 Auth0 這類採用受信任憑證的外部 IdP，通常不需要設定任何項目。如果您自行託管 IdP 並使用自己的根 CA，可以如下自訂 TLS 設定。這些設定僅用於透過 HTTPS 載入 SAML 中繼資料。

名稱 | 說明
:--- | :---
`idp.enable_ssl` | 是否啟用自訂 TLS 組態。預設為 `false`（使用 JDK 設定）。
`idp.verify_hostnames` | 是否驗證伺服器 TLS 憑證的主機名稱。預設為 `true`。

範例：

```yml
authc:
  saml_auth_domain:
    http_enabled: true
    order: 1
    http_authenticator:
      type: saml
      challenge: true
      config:
        idp:
          enable_ssl: true
          verify_hostnames: true
          ...
    authentication_backend:
      type: noop
```


### 憑證驗證

如果 `idp.enable_ssl` 為 `true`，且您未使用下列其中一項設定來設定根 CA，Security 外掛程式會依據 `opensearch.yml` 中 `plugins.security.ssl.transport.truststore_filepath` 所設定的傳輸層信任儲存區 (truststore)，驗證 IdP 的 TLS 憑證。如果節點使用 PEM 憑證而非信任儲存區，您必須設定根 CA。否則，SAML 驗證網域將無法初始化。

請設定下列組態選項的**其中一項**，以指定用於驗證 IdP TLS 憑證的根 CA：

```yml
config:
  idp:
    pemtrustedcas_filepath: path/to/trusted_cas.pem
```

```yml
config:
  idp:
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
`idp.pemtrustedcas_filepath` | 包含 IdP 根 CA 的 PEM 檔案路徑。檔案必須放在 OpenSearch 的 `config` 目錄下，且您必須指定相對於該目錄的路徑。
`idp.pemtrustedcas_content` | IdP 伺服器的根 CA 內容。設定 `pemtrustedcas_filepath` 時無法使用。


### 用戶端驗證

擷取 IdP 中繼資料時，Security 外掛程式可以使用 TLS 用戶端驗證。啟用後，Security 外掛程式會針對每次中繼資料請求，將 TLS 用戶端憑證傳送給 IdP。請使用下列索引鍵設定用戶端驗證。

名稱 | 說明
:--- | :---
`idp.enable_ssl_client_auth` | 是否將用戶端憑證傳送至 IdP 伺服器。預設為 `false`。
`idp.pemcert_filepath` | 包含用戶端憑證的 PEM 檔案路徑。檔案必須放在 OpenSearch 的 `config` 目錄下，且路徑必須指定為相對於 `config` 目錄。
`idp.pemcert_content` | 用戶端憑證的內容。設定 `pemcert_filepath` 時無法使用。
`idp.pemkey_filepath` | 用戶端憑證私密金鑰的路徑。檔案必須放在 OpenSearch 的 `config` 目錄下，且路徑必須指定為相對於 `config` 目錄。
`idp.pemkey_content` | 憑證私密金鑰的內容。設定 `pemkey_filepath` 時無法使用。
`idp.pemkey_password` | 私密金鑰的密碼（如有）。


### 已啟用的加密套件與通訊協定

您可以限制 IdP 連線所允許的加密套件與 TLS 通訊協定。例如，您可以只啟用強加密套件，並將 TLS 版本限制為最新版本。

名稱 | 說明
:--- | :---
`idp.enabled_ssl_ciphers` | 已啟用的 TLS 加密套件陣列。僅支援 Java 格式。
`idp.enabled_ssl_protocols` | 已啟用的 TLS 通訊協定陣列。僅支援 Java 格式。


## 最小組態範例
下列範例顯示最小組態：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      saml_auth_domain:
        http_enabled: true
        order: 1
        http_authenticator:
          type: saml
          challenge: true
          config:
            idp:
              metadata_file: metadata.xml
              entity_id: http://idp.example.com/
            sp:
              entity_id: https://opensearch-dashboards.example.com
            kibana_url: https://opensearch-dashboards.example.com:5601/
            roles_key: Role
            exchange_key: '<exchange-key>'
        authentication_backend:
          type: noop
```

## OpenSearch Dashboards 組態

由於大多數 SAML 專屬組態是在 Security 外掛程式中完成，請在 `opensearch_dashboards.yml` 中加入下列內容以啟用 SAML：

```yml
opensearch_security.auth.type: "saml"
```

此外，您必須將用於驗證 SAML 斷言的 OpenSearch Dashboards 端點加入允許清單：

```yml
server.xsrf.allowlist: ["/_opendistro/_security/saml/acs"]
```

若要在 Dashboards 登入視窗中將 SAML 與其他驗證類型一併納入，請參閱[設定登入選項]({{site.url}}{{site.baseurl}}/security/configuration/multi-auth/)。
{: .note }

### 使用其他 Cookie 的工作階段管理

為了改善工作階段管理——尤其是獲指派多個角色的使用者——Dashboards 提供一個選項，可將 Cookie 承載資料分割成多個 Cookie，並在接收時重新合併這些承載資料。這有助於避免較大的 SAML 斷言超過每個 Cookie 的大小限制。下列範例中的兩項設定可讓您設定其他 Cookie 的前置名稱，並指定其數量。這些設定會加入 `opensearch_dashboards.yml` 檔案。其他 Cookie 的預設數量為三：

```yml
opensearch_security.saml.extra_storage.cookie_prefix: security_authentication_saml
opensearch_security.saml.extra_storage.additional_cookies: 3
```

請注意，減少其他 Cookie 的數量，可能會導致變更前正在使用的部分 Cookie 停止運作。建議先確定其他 Cookie 的固定數量，之後不要再變更此組態。

如果來自 IdP 的 ID 權杖特別大，OpenSearch 的伺服器記錄檔可能會出現驗證錯誤，指出 HTTP 標頭過大。在此情況下，您可以提高 `opensearch.yml` 檔案中 `http.max_header_size` 設定的值。
{: .tip }

### IdP 起始的 SSO

若要使用 IdP 起始的 SSO，請將 IdP 的 Assertion Consumer Service 端點設為：

```
/_opendistro/_security/saml/acs/idpinitiated
```

然後將此端點加入 `opensearch_dashboards.yml` 中的 `server.xsrf.allowlist`：

```yml
server.xsrf.allowlist: ["/_opendistro/_security/saml/acs/idpinitiated", "/_opendistro/_security/saml/acs"]
```

## 疑難排解

- 如需常見 SAML 組態問題的解決方式，請參閱[SAML 疑難排解]({{site.url}}{{site.baseurl}}/security/authentication-backends/troubleshoot-saml/)。
