---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: OpenID Connect
parent: Authentication backends
nav_order: 50
has_children: true
has_toc: false
redirect_from:
  - /security-plugin/configuration/openid-connect/
---

# OpenID Connect 驗證

Security 外掛程式可以與使用 OpenID Connect 標準的身分提供者整合。此功能提供下列項目：

* 自動組態

  請將 Security 外掛程式指向您的身分提供者（IdP）中繼資料，Security 外掛程式會使用該資料進行組態。

* 自動擷取金鑰

  Security 外掛程式會自動從您的 IdP 的 JSON Web Key Set（JWKS）端點，擷取用於驗證 JSON Web Token（JWT）的公開金鑰。您不必在 `config.yml` 中設定金鑰或共用密鑰。

* 金鑰輪替

  您可以直接在 IdP 中變更用於簽署 JWT 的金鑰。如果 Security 外掛程式偵測到未知的金鑰，會嘗試從 IdP 擷取該金鑰。此輪替對使用者而言是透明的。

* 將 OpenSearch Dashboards 作為單一登入，或作為 Dashboards 登入視窗中多種驗證類型的其中一個選項。


## 設定 OpenID Connect 整合

若要與 OpenID IdP 整合，請設定驗證網域，並選擇 `openid` 作為 HTTP 驗證類型。JWT 已包含驗證請求所需的全部資訊，因此請將 `challenge` 設為 `false`，並將 `authentication_backend` 設為 `noop`。

這是最小組態：

```yml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      openid_auth_domain:
        http_enabled: true
        order: 0
        http_authenticator:
          type: openid
          challenge: false
          config:
            subject_key: preferred_username
            roles_key: roles
            openid_connect_url: https://keycloak.example.com:8080/realms/master/.well-known/openid-configuration
            required_audience: your-openid-client-id
        authentication_backend:
          type: noop
```

下表列出組態參數。

名稱 | 說明
:--- | :---
`openid_connect_url` | 您的 IdP 網址，Security 外掛程式可在此找到 OpenID Connect 中繼資料／組態設定。此網址會因 IdP 而異。若未設定 `jwks_uri`，則此項為必要。
`jwks_uri` | 您的 IdP 的 JWKS 端點網址。如果指定此設定，Security 外掛程式會直接從此網址擷取公開金鑰，而不使用 `openid_connect_url`。若未設定 `openid_connect_url`，則此項為必要。
`jwt_url_parameter` | 如果權杖不是透過 HTTP 標頭傳送，而是作為 URL 參數傳送，請在此定義參數名稱。選用。
`subject_key` | JSON 承載中儲存使用者名稱的鍵。如果未定義，則使用 [subject](https://tools.ietf.org/html/rfc7519#section-4.1.2) 註冊宣告。大多數 IdP 提供者使用 `preferred_username` 宣告。若要從巢狀 JWT 宣告擷取使用者名稱，您可以將 `subject_key` 設定為清單。選用。 
`roles_key` | JSON 承載中儲存使用者角色的鍵。值可以是角色的 JSON 陣列，或包含以逗號分隔之角色清單的字串。只有當您想使用 JWT 中的角色時，才需要此鍵。您可以將 `roles_key` 設定為清單，以從巢狀 JWT 宣告擷取角色。
`required_audience` | JWT 必須指定的對象名稱。您可以指定單一值（例如 `project1`）或多個以逗號分隔的值（例如 `project1,admin`）。如果您指定多個值，JWT 必須至少包含一個必要的對象。此參數對應 [JWT 的 `aud` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3)。
`required_issuer` | 儲存在 JSON 承載中的 JWT 目標簽發者。此項目對應 [JWT 的 `iss` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.1)。
`jwt_clock_skew_tolerance_seconds` | 指定以秒為單位的時間範圍，用來補償 JWT 驗證伺服器與 OpenSearch 節點時鐘時間之間的任何差異，從而避免因時間不一致而導致驗證失敗。Security 外掛程式將 30 秒設為預設值。請使用此設定來套用自訂值。
`cache_jwks_endpoint` | 是否快取從 IdP 的 JWKS 端點擷取的公開金鑰。快取這些金鑰可減少 JWT 驗證期間傳送至 IdP 的請求數。預設為 `false`。如需詳細資訊，請參閱 [快取與效能](#caching-and-performance)。
`idp_request_timeout_ms` | 擷取 OpenID Connect 中繼資料與公開金鑰時，等待 IdP 的最長時間（以毫秒為單位）。如果 IdP 未在此時間內回應，驗證會失敗。預設為 `5000`。
`idp_queued_thread_timeout_ms` | 請求等待另一個請求所啟動的金鑰重新整理完成的最長時間（以毫秒為單位）。如果重新整理未在此時間內完成，等待中請求的驗證會失敗。預設為 `2500`。


## OpenID Connect 網址

OpenID Connect 會為整合用途指定各種端點。最重要的端點是 `well-known`，它會列出供 Security 外掛程式使用的端點與其他組態選項。

網址會因 IdP 而異，但通常以 `/.well-known/openid-configuration` 結尾。

Keycloak 範例：

```
http(s)://<server>:<port>/realms/<realm>/.well-known/openid-configuration
```

Security 外掛程式需要的主要資訊是 `jwks_uri`。此 URI 指定可找到 IdP 以 JWKS 格式提供之公開金鑰的位置。例如：

```
jwks_uri: "https://keycloak.example.com:8080/realms/master/protocol/openid-connect/certs"
```

如果您的 IdP 未提供中繼資料端點，請將驗證網域的 `config` 區段中的 `jwks_uri` 設為 JWKS 端點的網址。Security 外掛程式接著會直接從此網址擷取公開金鑰：

```yml
http_authenticator:
  type: openid
  challenge: false
  config:
    subject_key: preferred_username
    roles_key: roles
    jwks_uri: https://keycloak.example.com:8080/realms/master/protocol/openid-connect/certs
```

JWKS 端點會以下列格式傳回公開金鑰：

```json
{
   "keys":[
      {
         "kid":"V-diposfUJIk5jDBFi_QRouiVinG5PowskcSWy5EuCo",
         "kty":"RSA",
         "alg":"RS256",
         "use":"sig",
         "n":"rI8aUrAcI_auAdF10KUopDOmEFa4qlUUaNoTER90XXWADtKne6VsYoD3ZnHGFXvPkRAQLM5d65ScBzWungcbLwZGWtWf5T2NzQj0wDyquMRwwIAsFDFtAZWkXRfXeXrFY0irYUS9rIJDafyMRvBbSz1FwWG7RTQkILkwiC4B8W1KdS5d9EZ8JPhrXvPMvW509g0GhLlkBSbPBeRSUlAS2Kk6nY5i3m6fi1H9CP3Y_X-TzOjOTsxQA_1pdP5uubXPUh5YfJihXcgewO9XXiqGDuQn6wZ3hrF6HTlhNWGcSyQPKh1gEcmXWQlRENZMvYET-BuJEE7eKyM5vRhjNoYR3w",
         "e":"AQAB"
      }
   ]
}
```

如需有關 IdP 端點的詳細資訊，請參閱下列項目：

- [Okta](https://developer.okta.com/docs/api/resources/oidc#well-knownopenid-configuration)
- [Keycloak](https://www.keycloak.org/guides.html#securing-apps)
- [Auth0](https://auth0.com/docs/protocols/oidc/openid-connect-discovery)
- [Connect2ID](https://connect2id.com/products/server/docs/api/discovery)
- [Salesforce](https://help.salesforce.com/articleView?id=remoteaccess_using_openid_discovery_endpoint.htm&type=5)
- [IBM OpenID Connect](https://www.ibm.com/support/knowledgecenter/en/SSEQTP_8.5.5/com.ibm.websphere.wlp.doc/ae/rwlp_oidc_endpoint_urls.html)

## 快取與效能

預設情況下，Security 外掛程式不會快取 OpenID Connect 驗證的 JWKS 端點回應。若未快取，Security 外掛程式每次需要重新整理金鑰集時，都會從 IdP 擷取 JWKS，這可能增加網路流量，並對 IdP 造成不必要的負載。

您可以在 OpenID Connect 驗證網域組態中，將 `cache_jwks_endpoint` 設為 `true` 以啟用快取：

```yml
http_authenticator:
  type: openid
  challenge: false
  config:
    subject_key: preferred_username
    roles_key: roles
    openid_connect_url: https://keycloak.example.com:8080/realms/master/.well-known/openid-configuration
    cache_jwks_endpoint: true
```
{% include copy.html %}

啟用快取後，Security 外掛程式會快取從 JWKS 端點擷取的公開金鑰，並在後續的 JWT 驗證中重複使用。快取的金鑰集會在下列情況重新整理：

- JWT 包含目前快取中找不到的 `kid`（金鑰 ID）。
- IdP 觸發金鑰輪替。

對於使用 `jwks_uri` 設定的 JWT 驗證，`cache_jwks_endpoint` 預設為啟用。對於 OpenID Connect 驗證，您必須明確將 `cache_jwks_endpoint` 設為 `true`，才能啟用快取。
{: .note }


## JWT 驗證的時間差補償

有時您可能會發現，驗證伺服器與 OpenSearch 節點之間的時鐘並未完全同步。即使只相差幾秒，簽發或接收 JWT 的系統在驗證 `nbf`（not before，生效時間）與 `exp`（expiration，到期時間）宣告時，也可能因時間差而無法驗證使用者。

預設情況下，Security 允許 30 秒的時間範圍，以補償伺服器時鐘可能的偏差。若要為此功能設定自訂值並覆寫預設值，您可以將 `jwt_clock_skew_tolerance_seconds` 設定新增至 `config.yml`：

```yml
http_authenticator:
  type: openid
  challenge: false
  config:
    subject_key: preferred_username
    roles_key: roles
    openid_connect_url: https://keycloak.example.com:8080/realms/master/.well-known/openid-configuration
    jwt_clock_skew_tolerance_seconds: 20
```


## 擷取公開金鑰

當 IdP 產生並簽署 JWT 時，會將金鑰的 ID 加入 JWT 標頭。例如：

```json
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "V-diposfUJIk5jDBFi_QRouiVinG5PowskcSWy5EuCo"
}
```

如果 IdP 的 JWKS 包含多個金鑰，JWT 標頭必須包含 `kid`（金鑰 ID）欄位。否則權杖驗證會失敗。如果 JWKS 只包含一個金鑰，Security 外掛程式會使用此金鑰來驗證不含 `kid` 的 JWT。

如果 Security 外掛程式收到包含未知 `kid` 的 JWT，它會造訪 IdP 的 `jwks_uri`，並擷取所有可用且有效的金鑰。這些金鑰會被使用並快取，直到因擷取到另一個未知金鑰 ID 而觸發重新整理為止。


## 金鑰輪替與多個公開金鑰

Security 外掛程式可以同時維護多個有效的公開金鑰。OpenID 規格不允許為公開金鑰設定有效期間，因此在金鑰從 IdP 的有效金鑰清單中移除，且有效金鑰清單已重新整理之前，該金鑰都會保持有效。

如果您想在 IdP 中輪替金鑰，請遵循下列最佳做法：

- 在 IdP 中建立新的金鑰組，並讓新金鑰的優先順序高於目前使用的金鑰。

  您的 IdP 會優先使用這個新金鑰，而不是舊金鑰。

- 當新的 `kid` 第一次出現在 JWT 中時，Security 外掛程式會重新整理金鑰清單。

  此時舊金鑰與新金鑰都有效。以舊金鑰簽署的權杖也仍然有效。

- 當最後一個以此金鑰簽署的 JWT 逾時後，即可從 IdP 移除舊金鑰。

如果您必須立即更換公開金鑰，也可以先刪除舊金鑰，再建立新金鑰。在此情況下，所有以舊金鑰簽署的 JWT 會立即失效。


## TLS 設定

為了防止中間人攻擊，您應使用 TLS 保護 Security 外掛程式與 IdP 之間的連線。


### 啟用 TLS

使用下列參數，為連線至 IdP 啟用 TLS：

```yml
config:
  openid_connect_idp:
    enable_ssl: <true|false>
    verify_hostnames: <true|false>
```

名稱 | 說明
:--- | :---
`enable_ssl` | 是否將 [TLS 設定](#tls-settings) 中所述的自訂 TLS 設定套用至與 IdP 的連線。如果為 `false`，Security 外掛程式會使用 JDK 預設 TLS 設定；對於使用由公開信任的 CA 簽署之憑證的 IdP，這些設定已足夠。預設為 `false`。
`verify_hostnames` | 是否驗證 IdP TLS 憑證的主機名稱。預設為 `true`。


### 憑證驗證

如果 `enable_ssl` 為 `true`，且您未使用下列其中一項設定來設定根 CA，Security 外掛程式會依據 `opensearch.yml` 中 `plugins.security.ssl.transport.truststore_filepath` 所設定的傳輸層信任存放區，驗證 IdP 的 TLS 憑證。如果節點使用 PEM 憑證而非信任存放區，您必須設定根 CA。否則 OpenID Connect 驗證網域將無法初始化。

若要驗證 IdP 的 TLS 憑證，請設定 IdP 根 CA 的路徑，或根憑證的內容：

```yml
config:
  openid_connect_idp:
    enable_ssl: true
    pemtrustedcas_filepath: /full/path/to/trusted_cas.pem
```

```yml
config:
  openid_connect_idp:
    enable_ssl: true
    pemtrustedcas_content: |-
      -----BEGIN CERTIFICATE-----
      MIID/jCCAuagAwIBAgIBATANBgkqhkiG9w0BAQUFADCBjzETMBEGCgmSJomT8ixk
      ARkWA2NvbTEXMBUGCgmSJomT8ixkARkWB2V4YW1wbGUxGTAXBgNVBAoMEEV4YW1w
      bGUgQ29tIEluYy4xITAfBgNVBAsMGEV4YW1wbGUgQ29tIEluYy4gUm9vdCBDQTEh
      ...
      -----END CERTIFICATE-----
```


| 名稱 | 說明 |
| :--- | :--- |
| `pemtrustedcas_filepath` | 包含 IdP 根 CA 的 PEM 檔案絕對路徑。 |
| `pemtrustedcas_content` | IdP 的根 CA 內容。若已設定 `pemtrustedcas_filepath`，則無法使用。 |


### TLS 用戶端驗證

若要使用 TLS 用戶端驗證，請將 `enable_ssl_client_auth` 設為 `true`，並設定 Security 外掛程式在進行 TLS 用戶端驗證時應傳送的 PEM 憑證與私密金鑰（或其內容）：

```yml
config:
  openid_connect_idp:
    enable_ssl: true
    enable_ssl_client_auth: true
    pemkey_filepath: /full/path/to/private.key.pem
    pemkey_password: private_key_password
    pemcert_filepath: /full/path/to/certificate.pem
```

```yml
config:
  openid_connect_idp:
    enable_ssl: true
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
`enable_ssl_client_auth` | 是否將用戶端憑證傳送至 IdP 伺服器。預設為 `false`。
`pemcert_filepath` | 用戶端憑證的絕對路徑。
`pemcert_content` | 用戶端憑證的內容。已設定 `pemcert_filepath` 時無法使用。
`pemkey_filepath` | 包含用戶端憑證私密金鑰的檔案絕對路徑。
`pemkey_content` | 用戶端憑證私密金鑰的內容。已設定 `pemkey_filepath` 時無法使用。
`pemkey_password` | 私密金鑰的密碼（若有）。


### 已啟用的加密套件與通訊協定

您可以使用下列鍵，限制允許的加密套件與 TLS 通訊協定。

名稱 | 說明
:--- | :---
`enabled_ssl_ciphers` | 陣列。已啟用的 TLS 加密套件。僅支援 Java 格式。
`enabled_ssl_protocols` | 陣列。已啟用的 TLS 通訊協定。僅支援 Java 格式。


## （進階）DoS 防護

為了協助防範阻斷服務（denial-of-service，DoS）攻擊，Security 外掛程式在一段時間內僅允許新金鑰 ID 達到特定上限數量。若新金鑰 ID 的數量超過此閾值，Security 外掛程式會傳回 HTTP 狀態碼 503（Service Unavailable），並拒絕查詢 IdP。預設情況下，Security 外掛程式不允許在 10 秒內出現超過 10 個未知金鑰 ID。下表說明如何修改這些設定。

名稱 | 說明
:--- | :---
`refresh_rate_limit_count` | 時間範圍內未知金鑰 ID 的數量上限。預設為 10。
`refresh_rate_limit_time_window_ms` | 檢查未知金鑰 ID 數量上限時所使用的時間範圍，單位為毫秒。預設為 10000（10 秒）。


## OpenSearch Dashboards 單一登入

將下列內容加入 `opensearch_dashboards.yml`，即可啟用 OpenID Connect：

```
opensearch_security.auth.type: "openid"
```


### 組態

OpenID Connect 提供者通常會在 *中繼資料 URL* 下以 JSON 格式發布組態。因此，大多數設定都能自動帶入，使 OpenSearch Dashboards 的組態保持精簡。最重要的設定如下：

- [連線 URL](#openid-connect-url)
- 用戶端 ID

  每個 IdP 都可託管多個用戶端（有時稱為應用程式），各自具有不同的設定與驗證通訊協定。啟用 OpenID Connect 時，您應在 IdP 中為 OpenSearch Dashboards 建立新的用戶端。用戶端 ID 會唯一識別 OpenSearch Dashboards。

- 用戶端密鑰

  機密用戶端也會獲派用戶端密鑰。用戶端密鑰通常在建立用戶端時產生，而且只有在應用程式提供用戶端密鑰時，IdP 才會核發身分權杖。您可以在 IdP 上該用戶端的設定中找到此密鑰。公開用戶端沒有用戶端密鑰。OpenSearch Dashboards 不支援程式碼交換證明金鑰（Proof Key for Code Exchange，PKCE），因此建議使用機密用戶端。


### 組態設定

名稱 | 說明
:--- | :---
`opensearch_security.openid.connect_url` | IdP 發布 OpenID 中繼資料的 URL。必要。
`opensearch_security.openid.client_id` | 在 IdP 中設定的 OpenID Connect 用戶端 ID。必要。
`opensearch_security.openid.client_secret` | 在 IdP 中設定的 OpenID Connect 用戶端密鑰。機密用戶端為必要。OpenSearch Dashboards 不支援 PKCE，因此建議使用機密用戶端。
`opensearch_security.openid.scope` | IdP 核發的[身分權杖範圍](https://openid.net/specs/openid-connect-messages-1_0-20.html#scopes)。選用。預設為 `openid profile email address phone`。
`opensearch_security.openid.header` | JWT 權杖的 HTTP 標頭名稱。選用。預設為 `Authorization`。請保留預設值：OpenID Connect 驗證網域預設會從 `Authorization` 標頭讀取權杖。
`opensearch_security.openid.logout_url` | IdP 的登出 URL。選用。僅在 IdP 未於其中繼資料發布登出 URL 時才需要。
`opensearch_security.openid.base_redirect_url` | 將傳送至 IdP 的重新導向 URL 基底。選用。僅在 OpenSearch Dashboards 位於反向代理後方時才需要，此時其值應不同於 `opensearch_dashboards.yml` 中的 `server.host` 與 `server.port`。
`opensearch_security.openid.trust_dynamic_headers` | 根據反向代理的 HTTP 標頭（`X-Forwarded-Host` / `X-Forwarded-Proto`）計算 `base_redirect_url`。選用。預設為 `false`。
`opensearch_security.openid.root_ca` | 根 CA（PEM 格式）的路徑，IdP 的憑證可與其相符或串連至該 CA。選用。
`opensearch_security.openid.certificate` | 從 IdP 取得端點時用於 mTLS 的憑證鏈（PEM 格式）。選用。
`opensearch_security.openid.private_key` | 從 IdP 取得端點時用於 mTLS 的私密金鑰（PEM 格式）。選用。
`opensearch_security.openid.passphrase` | 用於單一 `private_key` 或一個 `pfx` 的通行片語。選用。
`opensearch_security.openid.pfx` | 從 IdP 取得端點時用於 mTLS 的 PFX 或 PKCS12 編碼私密金鑰與憑證鏈。可替代 `certificate` 與 `private_key`。選用。
`opensearch_security.openid.verify_hostnames` | 是否驗證 IdP TLS 憑證的主機名稱。預設為 `true`。選用。
`opensearch_security.openid.refresh_tokens` | 是否將 IdP 核發的重新整理權杖儲存在工作階段 Cookie 中，並於目前的身分權杖過期時，使用該權杖取得新的身分權杖。選用。預設為 `true`。


### 組態範例

```yml
# Enable OpenID authentication
opensearch_security.auth.type: "openid"

# The IdP metadata endpoint
opensearch_security.openid.connect_url: "http://keycloak.example.com:8080/realms/master/.well-known/openid-configuration"

# The ID of the OpenID Connect client in your IdP
opensearch_security.openid.client_id: "opensearch-dashboards-sso"

# The client secret of the OpenID Connect client
opensearch_security.openid.client_secret: "a59c51f5-f052-4740-a3b0-e14ba355b520"

# mTLS Options for obtaining endpoints from IdP
opensearch_security.openid.root_ca: /usr/share/opensearch-dashboards/config/certs/ca.pem
opensearch_security.openid.certificate: /usr/share/opensearch-dashboards/config/certs/cert.pem
opensearch_security.openid.private_key: /usr/share/opensearch-dashboards/config/certs/key.pem

# Use HTTPS instead of HTTP
opensearch.hosts: ["https://<hostname>.com:<http port>"]

# Configure the OpenSearch Dashboards internal server user
opensearch.username: "kibanaserver"
opensearch.password: "kibanaserver"

# Disable SSL verification when using self-signed demo certificates
opensearch.ssl.verificationMode: none

# allowlist basic headers and multi-tenancy header
opensearch.requestHeadersAllowlist: ["Authorization", "securitytenant"]
```

若要在 Dashboards 登入視窗中，將 OpenID Connect 與其他驗證類型一併納入，請參閱[設定登入選項]({{site.url}}{{site.baseurl}}/security/configuration/multi-auth/)。
{: .note } 

### 其他參數

部分身分提供者需要自訂參數，才能完成驗證程序。您可以在 `opensearch_dashboards.yml` 組態檔中，於 `opensearch_security.openid.additional_parameters` 命名空間下新增自訂參數。您可以對身分提供者傳送 GET 請求，以找出這些額外參數。此功能可在與各種身分提供者通訊時提供更高的彈性與自訂能力。

在下列範例中，對 OpenID 提供者傳送 GET 請求後，找到兩個自訂參數 `foo` 與 `acr_values`，以及其值 `bar` 與 `1`：

```yml
opensearch_security.openid.additional_parameters.foo: "bar"
opensearch_security.openid.additional_parameters.acr_values: "1"
```
{% include copy.html %}



### 使用額外 Cookie 的工作階段管理

為了改善工作階段管理——尤其是被指派多個角色的使用者——Dashboards 提供一個選項，可將 Cookie 承載資料分割成多個 Cookie，並在接收時重新組合這些承載資料。這有助於避免較大的 OpenID Connect 宣告超過每個 Cookie 的大小限制。下列範例中的兩項設定可讓您為額外 Cookie 設定前置名稱，並指定其數量。這些設定會加入 `opensearch_dashboards.yml` 檔案。額外 Cookie 的預設數量為五個：

```yml
opensearch_security.openid.extra_storage.cookie_prefix: security_authentication_oidc
opensearch_security.openid.extra_storage.additional_cookies: 5
```

請注意，減少額外 Cookie 的數量，可能會導致變更前正在使用的部分 Cookie 停止運作。我們建議先確定固定的額外 Cookie 數量，之後不要再變更組態。

如果來自 IdP 的 ID 權杖特別大，OpenSearch 可能會擲出伺服器記錄檔驗證錯誤，指出 HTTP 標頭過大。在此情況下，您可以提高 `opensearch.yml` 檔案中 `http.max_header_size` 設定的值。
{: .tip }


### OpenSearch 安全性組態

OpenSearch Dashboards 並非嚴格要求 HTTP 基本驗證。您可以將它設定為僅使用 OpenID Connect 進行驗證。不過，如果您需要支援多種驗證方法（例如，使用者使用 OpenID，自動化服務使用 HTTP 基本驗證），則必須設定多個驗證網域。

如果您將 OpenID 作為主要方法，請將 `challenge` 旗標設為 `false`。

您也可以使用其他方法（例如用戶端憑證）來驗證內部 Dashboards 伺服器使用者，而不需要 HTTP 基本驗證。

請修改並套用 `config.yml` 中的下列範例設定：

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
      openid_auth_domain:
        http_enabled: true
        order: 1
        http_authenticator:
          type: openid
          challenge: false
          config:
            subject_key: preferred_username
            roles_key: roles
            openid_connect_url: https://keycloak.example.com:8080/realms/master/.well-known/openid-configuration
        authentication_backend:
          type: noop
```

## 搭配 Keycloak 的 Docker 範例

下列步驟使用 Docker 與 [Keycloak IdP](https://www.keycloak.org/) 來設定基本的驗證後端：


1. 下載並解壓縮 [OpenID Connect 範例 zip 檔案]({{site.url}}{{site.baseurl}}/assets/examples/oidc_example.zip)
2. 在 `.env` 檔案中，為 `admin` 使用者更新一組高強度密碼。
3. 將 `config.yml` 中的 `{% raw %}{{IP}}{% endraw %}` 預留位置，以及 `opensearch_dashboards.yml` 中的 `{IP}` 預留位置，替換為本機的 IP。
4. 檢閱下列檔案：
  - `docker-compose.yml` 定義單一 OpenSearch 節點、OpenSearch Dashboards 與 Keycloak 伺服器。
  - `new-realm.json` 指定 [領域](https://www.keycloak.org/docs/latest/server_admin/#core-concepts-and-terms) 的詳細資料。在此範例中，領域名稱為 `new`。
  - `config.yml` 會設定 `basic_internal_auth_domain` 與 `oidc_auth_domain`。
  - `opensearch_dashboards.yml` 應指向 Keycloak 以進行驗證。請確認 `opensearch_security.openid.connect_url` 設定指向該領域的 URL。
5. 在命令列執行 `docker compose up`。
6. 在 `http://localhost:5601` 存取 OpenSearch Dashboards，並使用 `new-realm.json` 檔案中設定的使用者名稱 `testuser` 與密碼 `testpassword` 登入。 

登入後，`testuser` 會從 Keycloak 收到後端角色 `admin`，該角色會對應到 `all_access` OpenSearch 角色。您可以使用使用者名稱 `admin` 與密碼 `admin`，在 http://localhost:8080 的 Keycloak Administrative Console 管理這些後端角色。

## 疑難排解

- 如需常見 OpenID Connect 組態問題的解決方法，請參閱 [OpenID Connect 疑難排解]({{site.url}}{{site.baseurl}}/security/authentication-backends/troubleshoot-openid-connect/)。
