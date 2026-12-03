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

Security 外掛程式可以與採用 OpenID Connect 標準的身分識別提供者整合。此功能提供下列能力：

* 自動組態

  將 Security 外掛程式指向您的身分識別提供者 (IdP) 中繼資料，Security 外掛程式便會使用該資料進行組態設定。

* 自動擷取金鑰

  Security 外掛程式會自動從您 IdP 的 JSON Web Key Set (JWKS) 端點擷取用於驗證 JSON Web Token (JWT) 的公開金鑰。您不需要在 `config.yml` 中設定金鑰或共用密鑰。

* 金鑰輪替

  您可以直接在 IdP 中變更用於簽署 JWT 的金鑰。如果 Security 外掛程式偵測到未知的金鑰，會嘗試從 IdP 擷取該金鑰。此輪替過程對使用者而言是透明的。

* 在 Dashboards 登入視窗中，將 OpenSearch Dashboards 作為單一登入，或作為多種驗證類型中的一個選項。


## 設定 OpenID Connect 整合

若要與 OpenID IdP 整合，請設定驗證網域，並選擇 `openid` 作為 HTTP 驗證類型。JWT 已包含驗證請求所需的所有資訊，因此請將 `challenge` 設為 `false`，並將 `authentication_backend` 設為 `noop`。

以下是最精簡的組態：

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
`openid_connect_url` | 您 IdP 的 URL，Security 外掛程式可在此找到 OpenID Connect 中繼資料／組態設定。此 URL 因 IdP 而異。若未設定 `jwks_uri`，則為必要。
`jwks_uri` | 您 IdP 的 JWKS 端點 URL。若指定此設定，Security 外掛程式會直接從此 URL 擷取公開金鑰，而不使用 `openid_connect_url`。若未設定 `openid_connect_url`，則為必要。
`jwt_url_parameter` | 若權杖不是透過 HTTP 標頭傳送，而是作為 URL 參數傳送，請在此定義該參數的名稱。選用。
`subject_key` | JSON 酬載中儲存使用者名稱的鍵。若未定義，則使用 [subject](https://tools.ietf.org/html/rfc7519#section-4.1.2) 已註冊宣告。大多數 IdP 提供者使用 `preferred_username` 宣告。若要從巢狀 JWT 宣告中擷取使用者名稱，您可以將 `subject_key` 設定為清單。選用。
`roles_key` | JSON 酬載中儲存使用者角色的鍵。其值可以是角色的 JSON 陣列，或是包含以逗號分隔之角色清單的字串。只有在您要使用 JWT 中的角色時，才需要此鍵。您可以將 `roles_key` 設定為清單，以從巢狀 JWT 宣告中擷取角色。
`required_audience` | JWT 必須指定的對象 (audience) 名稱。您可以指定單一值（例如 `project1`）或多個以逗號分隔的值（例如 `project1,admin`）。若指定多個值，JWT 必須至少具有一個必要的對象。此參數對應 [JWT 的 `aud` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3)。
`required_issuer` | 儲存在 JSON 酬載中的 JWT 目標簽發者。這對應 [JWT 的 `iss` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.1)。
`jwt_clock_skew_tolerance_seconds` | 指定一段時間範圍（以秒為單位），用以補償 JWT 驗證伺服器與 OpenSearch 節點時鐘之間的任何差異，從而避免因時間不一致而導致驗證失敗。Security 外掛程式的預設值為 30 秒。使用此設定可套用自訂值。
`cache_jwks_endpoint` | 是否快取從 IdP JWKS 端點擷取的公開金鑰。快取這些金鑰可減少 JWT 驗證期間傳送至 IdP 的請求數量。預設為 `false`。如需詳細資訊，請參閱[快取與效能](#caching-and-performance)。
`idp_request_timeout_ms` | 擷取 OpenID Connect 中繼資料與公開金鑰時，等待 IdP 的最長時間（以毫秒為單位）。若 IdP 未在此時間內回應，驗證即會失敗。預設為 `5000`。
`idp_queued_thread_timeout_ms` | 請求等待由其他請求啟動的金鑰重新整理完成的最長時間（以毫秒為單位）。若重新整理未在此時間內完成，等待中請求的驗證即會失敗。預設為 `2500`。


## OpenID Connect URL

OpenID Connect 為整合用途指定了多個端點。最重要的端點是 `well-known`，其中列出供 Security 外掛程式使用的端點及其他組態選項。

此 URL 因 IdP 而異，但通常以 `/.well-known/openid-configuration` 結尾。

Keycloak 範例：

```
http(s)://<server>:<port>/realms/<realm>/.well-known/openid-configuration
```

Security 外掛程式所需的主要資訊是 `jwks_uri`。此 URI 指定可在何處找到 JWKS 格式的 IdP 公開金鑰。例如：

```
jwks_uri: "https://keycloak.example.com:8080/realms/master/protocol/openid-connect/certs"
```

若您的 IdP 未提供中繼資料端點，請在驗證網域的 `config` 區段中，將 `jwks_uri` 設為 JWKS 端點的 URL。Security 外掛程式便會直接從此 URL 擷取公開金鑰：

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

如需 IdP 端點的詳細資訊，請參閱下列資源：

- [Okta](https://developer.okta.com/docs/api/openapi/okta-oauth/guides/overview)
- [Keycloak](https://www.keycloak.org/guides.html#securing-apps)
- [Auth0](https://auth0.com/docs/protocols/oidc/openid-connect-discovery)
- [Connect2ID](https://connect2id.com/products/server/docs/api/discovery)
- [Salesforce](https://help.salesforce.com/articleView?id=remoteaccess_using_openid_discovery_endpoint.htm&type=5)
- [IBM OpenID Connect](https://www.ibm.com/support/knowledgecenter/en/SSEQTP_8.5.5/com.ibm.websphere.wlp.doc/ae/rwlp_oidc_endpoint_urls.html)

## 快取與效能

根據預設，Security 外掛程式不會快取 OpenID Connect 驗證的 JWKS 端點回應。若未啟用快取，每當 Security 外掛程式需要重新整理金鑰集時，都會從 IdP 擷取 JWKS，這可能會增加網路流量，並對 IdP 造成不必要的負載。

您可以在 OpenID Connect 驗證網域組態中將 `cache_jwks_endpoint` 設定為 `true` 來啟用快取：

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

啟用快取後，Security 外掛程式會快取從 JWKS 端點擷取的公開金鑰，並在後續的 JWT 驗證中重複使用。在下列情況下，快取的金鑰集會重新整理：

- JWT 包含目前快取中找不到的 `kid`（金鑰 ID）。
- IdP 中觸發了金鑰輪替。

對於使用 `jwks_uri` 設定的 JWT 驗證，`cache_jwks_endpoint` 預設為啟用。對於 OpenID Connect 驗證，您必須明確將 `cache_jwks_endpoint` 設定為 `true` 才能啟用快取。
{: .note }


## JWT 驗證的時間差補償

有時您可能會發現驗證伺服器與 OpenSearch 節點之間的時鐘時間並未完全同步。在這種情況下，即使只相差幾秒，簽發或接收 JWT 的系統在嘗試驗證 `nbf`（not before）和 `exp`（expiration）宣告時，也可能因時間差而無法驗證使用者。

根據預設，Security 允許 30 秒的時間範圍，以補償伺服器時鐘時間之間可能的偏差。若要為此功能設定自訂值並覆寫預設值，您可以將 `jwt_clock_skew_tolerance_seconds` 設定新增至 `config.yml`：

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

當 IdP 產生並簽署 JWT 時，會將金鑰的 ID 新增至 JWT 標頭。例如：

```json
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "V-diposfUJIk5jDBFi_QRouiVinG5PowskcSWy5EuCo"
}
```

若您 IdP 的 JWKS 包含多個金鑰，JWT 標頭必須包含 `kid`（金鑰 ID）欄位，否則權杖驗證會失敗。若 JWKS 只包含一個金鑰，Security 外掛程式會使用此金鑰來驗證不含 `kid` 的 JWT。

若 Security 外掛程式收到含有未知 `kid` 的 JWT，會造訪 IdP 的 `jwks_uri` 並擷取所有可用的有效金鑰。這些金鑰會被使用並快取，直到因擷取另一個未知金鑰 ID 而觸發重新整理為止。


## 金鑰輪替與多個公開金鑰

Security 外掛程式可以同時維護多個有效的公開金鑰。OpenID 規格不允許為公開金鑰設定有效期限，因此金鑰在從 IdP 的有效金鑰清單中移除且有效金鑰清單重新整理之前，都會維持有效。

若您要在 IdP 中輪替金鑰，請遵循下列最佳做法：

- 在 IdP 中建立新的金鑰組，並給予新金鑰高於目前所用金鑰的優先順序。

  您的 IdP 會優先使用此新金鑰，而非舊金鑰。

- 新的 `kid` 首次出現在 JWT 中時，Security 外掛程式會重新整理金鑰清單。

  此時，舊金鑰與新金鑰皆有效。以舊金鑰簽署的權杖也仍然有效。

- 當以舊金鑰簽署的最後一個 JWT 逾時後，即可從 IdP 中移除舊金鑰。

若您必須立即變更公開金鑰，也可以先刪除舊金鑰，再建立新金鑰。在此情況下，所有以舊金鑰簽署的 JWT 都會立即失效。


## TLS 設定

為防止中間人攻擊，您應使用 TLS 保護 Security 外掛程式與 IdP 之間的連線。


### 啟用 TLS

使用下列參數為連線至 IdP 啟用 TLS：

```yml
config:
  openid_connect_idp:
    enable_ssl: <true|false>
    verify_hostnames: <true|false>
```

名稱 | 說明
:--- | :---
`enable_ssl` | 是否將 [TLS 設定](#tls-settings)中所述的自訂 TLS 設定套用至與 IdP 的連線。若為 `false`，Security 外掛程式會使用 JDK 預設 TLS 設定，對於使用公開受信任 CA 所簽署憑證的 IdP 而言已足夠。預設值為 `false`。
`verify_hostnames` | 是否驗證 IdP TLS 憑證的主機名稱。預設值為 `true`。


### 憑證驗證

若 `enable_ssl` 為 `true`，且您未使用下列任一設定來設定根 CA，Security 外掛程式會依據 `opensearch.yml` 中 `plugins.security.ssl.transport.truststore_filepath` 所設定的傳輸層信任存放區來驗證 IdP 的 TLS 憑證。若您的節點使用 PEM 憑證而非信任存放區，則必須設定根 CA，否則 OpenID Connect 驗證網域將無法初始化。

若要驗證 IdP 的 TLS 憑證，請設定 IdP 根 CA 的路徑或根憑證的內容：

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

若要使用 TLS 用戶端驗證，請將 `enable_ssl_client_auth` 設定為 `true`，並設定 Security 外掛程式進行 TLS 用戶端驗證時應傳送的 PEM 憑證與私密金鑰（或其內容）：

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
`enable_ssl_client_auth` | 是否將用戶端憑證傳送至 IdP 伺服器。預設值為 `false`。
`pemcert_filepath` | 用戶端憑證的絕對路徑。
`pemcert_content` | 用戶端憑證的內容。設定 `pemcert_filepath` 時無法使用。
`pemkey_filepath` | 包含用戶端憑證私密金鑰之檔案的絕對路徑。
`pemkey_content` | 用戶端憑證私密金鑰的內容。設定 `pemkey_filepath` 時無法使用。
`pemkey_password` | 私密金鑰的密碼（若有）。


### 已啟用的加密套件與通訊協定

您可以使用下列鍵來限制允許的加密套件與 TLS 通訊協定。

名稱 | 說明
:--- | :---
`enabled_ssl_ciphers` | 陣列。已啟用的 TLS 加密套件。僅支援 Java 格式。
`enabled_ssl_protocols` | 陣列。已啟用的 TLS 通訊協定。僅支援 Java 格式。


## （進階）DoS 防護

為了協助防範阻斷服務（DoS）攻擊，Security 外掛程式在特定時間內只允許一定數量上限的新金鑰 ID。如果新金鑰 ID 的數量超過此閾值，Security 外掛程式會傳回 HTTP 狀態碼 503（Service Unavailable），並拒絕查詢 IdP。根據預設，Security 外掛程式不允許在 10 秒內出現超過 10 個未知的金鑰 ID。下表說明如何修改這些設定。

名稱 | 說明
:--- | :---
`refresh_rate_limit_count` | 時間範圍內未知金鑰 ID 的數量上限。預設值為 10。
`refresh_rate_limit_time_window_ms` | 檢查未知金鑰 ID 數量上限時所使用的時間範圍，以毫秒為單位。預設值為 10000（10 秒）。


## OpenSearch Dashboards 單一登入

在 `opensearch_dashboards.yml` 中加入下列內容以啟用 OpenID Connect：

```
opensearch_security.auth.type: "openid"
```


### 組態

OpenID Connect 提供者通常會以 JSON 格式將其組態發布在 *中繼資料 URL* 下。因此，大多數設定都可以自動取得，使 OpenSearch Dashboards 的組態變得極為精簡。最重要的設定如下：

- [連線 URL](#openid-connect-url)
- 用戶端 ID

  每個 IdP 都可以託管多個具有不同設定與驗證通訊協定的用戶端（有時稱為應用程式）。啟用 OpenID Connect 時，您應在 IdP 中為 OpenSearch Dashboards 建立新的用戶端。用戶端 ID 可唯一識別 OpenSearch Dashboards。

- 用戶端秘密值

  機密用戶端也會被指派用戶端秘密值。用戶端秘密值通常會在建立用戶端時產生，且只有在應用程式提供用戶端秘密值時，IdP 才會核發身分權杖。您可以在 IdP 上該用戶端的設定中找到此秘密值。公開用戶端沒有用戶端秘密值。OpenSearch Dashboards 不支援 Proof Key for Code Exchange（PKCE），因此建議您使用機密用戶端。


### 組態設定

名稱 | 說明
:--- | :---
`opensearch_security.openid.connect_url` | IdP 發布 OpenID 中繼資料的 URL。必要。
`opensearch_security.openid.client_id` | 在 IdP 中設定的 OpenID Connect 用戶端 ID。必要。
`opensearch_security.openid.client_secret` | 在 IdP 中設定的 OpenID Connect 用戶端的用戶端秘密值。機密用戶端必須提供。OpenSearch Dashboards 不支援 PKCE，因此建議您使用機密用戶端。
`opensearch_security.openid.scope` | IdP 所核發之[身分權杖的範圍](https://openid.net/specs/openid-connect-messages-1_0-20.html#scopes)。選用。預設值為 `openid profile email address phone`。
`opensearch_security.openid.header` | JWT 權杖的 HTTP 標頭名稱。選用。預設值為 `Authorization`。請保留預設值：OpenID Connect 驗證網域預設會從 `Authorization` 標頭讀取權杖。
`opensearch_security.openid.logout_url` | IdP 的登出 URL。選用。僅在 IdP 未於其中繼資料中發布登出 URL 時才需要。
`opensearch_security.openid.base_redirect_url` | 將傳送給 IdP 的重新導向 URL 基底。選用。僅在 OpenSearch Dashboards 位於反向 Proxy 後方時才需要，在此情況下，此值應與 `opensearch_dashboards.yml` 中的 `server.host` 和 `server.port` 不同。
`opensearch_security.openid.trust_dynamic_headers` | 從反向 Proxy 的 HTTP 標頭（`X-Forwarded-Host` / `X-Forwarded-Proto`）計算 `base_redirect_url`。選用。預設值為 `false`。
`opensearch_security.openid.root_ca` | 根 CA（PEM 格式）的路徑，IdP 的憑證可與這些根 CA 相符或鏈結至這些根 CA。選用。
`opensearch_security.openid.certificate` | 從 IdP 取得端點時，用於 mTLS 的憑證鏈（PEM 格式）。選用。
`opensearch_security.openid.private_key` | 從 IdP 取得端點時，用於 mTLS 的私密金鑰（PEM 格式）。選用。
`opensearch_security.openid.passphrase` | 用於單一 `private_key` 或 `pfx` 的複雜密碼。選用。
`opensearch_security.openid.pfx` | 從 IdP 取得端點時，用於 mTLS 的 PFX 或 PKCS12 編碼私密金鑰與憑證鏈。可替代 `certificate` 與 `private_key`。選用。
`opensearch_security.openid.verify_hostnames` | 是否驗證 IdP 之 TLS 憑證的主機名稱。預設值為 `true`。選用。
`opensearch_security.openid.refresh_tokens` | 是否將 IdP 核發的重新整理權杖儲存在工作階段 Cookie 中，並在目前的身分權杖到期時，使用該重新整理權杖取得新的身分權杖。選用。預設值為 `true`。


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

若要在 Dashboards 登入視窗中同時提供 OpenID Connect 與其他驗證類型，請參閱[設定登入選項]({{site.url}}{{site.baseurl}}/security/configuration/multi-auth/)。
{: .note } 

### 其他參數

部分身分識別提供者需要自訂參數才能完成驗證程序。您可以在 `opensearch_dashboards.yml` 組態檔案的 `opensearch_security.openid.additional_parameters` 命名空間下新增自訂參數。您可以向身分識別提供者傳送 GET 請求來找出這些額外參數。此功能可在與各種身分識別提供者通訊時，提供更大的彈性與自訂空間。

在下列範例中，透過向 OpenID 提供者傳送 GET 請求，找到了兩個自訂參數 `foo` 與 `acr_values`，以及它們的值 `bar` 與 `1`：

```yml
opensearch_security.openid.additional_parameters.foo: "bar"
opensearch_security.openid.additional_parameters.acr_values: "1"
```
{% include copy.html %}



### 使用額外 Cookie 進行工作階段管理

為了改善工作階段管理（尤其是針對指派了多個角色的使用者），Dashboards 提供一個選項，可將 Cookie 酬載分割成多個 Cookie，並在接收時重新組合這些酬載。這有助於防止較大的 OpenID Connect 判斷提示（assertion）超過每個 Cookie 的大小限制。下列範例中的兩個設定可讓您設定額外 Cookie 的前置詞名稱，並指定其數量。這些設定會新增至 `opensearch_dashboards.yml` 檔案。額外 Cookie 的預設數量為 5 個：

```yml
opensearch_security.openid.extra_storage.cookie_prefix: security_authentication_oidc
opensearch_security.openid.extra_storage.additional_cookies: 5
```

請注意，減少額外 Cookie 的數量可能會導致變更前正在使用的部分 Cookie 停止運作。建議您設定固定數量的額外 Cookie，之後就不要再變更此組態。

如果來自 IdP 的 ID 權杖特別大，OpenSearch 可能會在伺服器記錄檔中擲回驗證錯誤，指出 HTTP 標頭過大。在此情況下，您可以在 `opensearch.yml` 檔案中提高 `http.max_header_size` 設定的值。
{: .tip }


### OpenSearch 安全性組態

OpenSearch Dashboards 並非絕對需要 HTTP 基本驗證。您可以將其設定為僅使用 OpenID Connect 進行驗證。不過，如果您需要支援多種驗證方法（例如，對使用者使用 OpenID，對自動化服務使用 HTTP 基本驗證），則必須設定多個驗證網域。

如果您使用 OpenID 作為主要方法，請將 `challenge` 旗標設為 `false`。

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

## 使用 Keycloak 的 Docker 範例

下列步驟使用 Docker 與 [Keycloak IdP](https://www.keycloak.org/) 設定基本的驗證後端：


1. 下載並解壓縮[範例 OpenID Connect zip 檔案]({{site.url}}{{site.baseurl}}/assets/examples/oidc_example.zip)
2. 更新 `.env` 檔案，為 `admin` 使用者設定強式密碼。
3. 將 `config.yml` 中的 `{% raw %}{{IP}}{% endraw %}` 預留位置與 `opensearch_dashboards.yml` 中的 `{IP}` 預留位置替換為本機的 IP。
4. 檢閱下列檔案：
  - `docker-compose.yml` 定義單一 OpenSearch 節點、OpenSearch Dashboards 以及 Keycloak 伺服器。
  - `new-realm.json` 指定[領域（realm）](https://www.keycloak.org/docs/latest/server_admin/#core-concepts-and-terms)的詳細資訊。在此範例中，領域名稱為 `new`。
  - `config.yml` 設定 `basic_internal_auth_domain` 與 `oidc_auth_domain`。
  - `opensearch_dashboards.yml` 應指向 Keycloak 進行驗證。請確認 `opensearch_security.openid.connect_url` 設定指向領域的 URL。
5. 在命令列執行 `docker compose up`。
6. 在 `http://localhost:5601` 存取 OpenSearch Dashboards，並使用 `new-realm.json` 檔案中設定的使用者名稱 `testuser` 與密碼 `testpassword` 登入。 

登入後，`testuser` 會從 Keycloak 收到後端角色 `admin`，此角色會對應至 `all_access` OpenSearch 角色。您可以使用使用者名稱 `admin` 與密碼 `admin`，透過位於 http://localhost:8080 的 Keycloak 管理主控台管理這些後端角色。

## 疑難排解

- 如需常見 OpenID Connect 組態問題的解決方法，請參閱[疑難排解 OpenID Connect]({{site.url}}{{site.baseurl}}/security/authentication-backends/troubleshoot-openid-connect/)。
