---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: JSON Web Token
parent: Authentication backends
nav_order: 47
redirect_from:
---


# JSON Web Token 驗證

JSON Web Token（JWT）是以 JSON 為基礎的存取權杖，用來主張一項或多項宣告。它們常用於實作單一登入（SSO）解決方案，並屬於權杖式驗證系統。JWT 的基本資訊傳輸與身分驗證生命週期如下列步驟所述：

1. 使用者向驗證伺服器提供認證資訊（例如使用者名稱與密碼）以登入。
1. 驗證伺服器驗證這些認證資訊。
1. 驗證伺服器建立存取權杖並加以簽署。
1. 驗證伺服器將權杖傳回給使用者。
1. 使用者儲存存取權杖。
1. 使用者在每次向想使用的服務傳送請求時，一併傳送存取權杖。
1. 服務驗證權杖，並授予或拒絕存取。
1. 一旦授予存取權，使用者在權杖到期之前都能存取。到期時間通常由發行者設定於權杖的承載（payload）中。

JWT 之所以是自足的，是因為它本身攜帶驗證使用者所需的全部資訊。這些權杖是經過 Base64 編碼並簽署的 JSON 物件。


## JWT 元素

JWT 由三個部分組成：

* 標頭
* 承載
* 簽章


### 標頭

標頭包含所使用簽署機制的資訊，包括用來編碼權杖的演算法。下列範例顯示標頭的典型屬性與值：

```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

在此情況下，標頭指出訊息是使用雜湊演算法 HMAC-SHA256 簽署的。


### 承載

JWT 的承載包含 [JWT 宣告](https://auth0.com/docs/secure/tokens/json-web-tokens/json-web-token-claims)。宣告是關於權杖使用者的一項資訊，可作為唯一識別碼。這讓權杖的發行者能夠驗證身分。宣告是名稱與值的配對，承載通常包含多個宣告。雖然可新增的宣告選項很多，但最好避免新增過多而使承載過大，否則就失去 JWT 保持精簡的用意。

宣告有三種類型：

* [已註冊宣告](https://www.iana.org/assignments/jwt/jwt.xhtml#claims) 由 JWT 規格定義，包含一組具有保留名稱的標準宣告。這類宣告的例子包括權杖發行者（`iss`）、到期時間（`exp`）與主體（`sub`）。
* 公開宣告則由共用權杖的各方自行定義。它們可以包含任意資訊，例如使用者名稱與使用者的角色。為求慎重，規格建議註冊該名稱，或至少確保該名稱與其他宣告 [具備抗碰撞性](https://www.rfc-editor.org/rfc/rfc7519#section-4.2)。
* 私有宣告提供另一種將自訂資訊指派至承載的選項，例如電子郵件地址。因此，它們也稱為 _自訂_ 宣告。共用權杖的雙方必須就其用法達成協議，因為它們既不屬於已註冊宣告，也不屬於公開宣告。 

下列範例以名稱與值的配對顯示這些 JSON 屬性：

```json
{
  "iss": "example.com",
  "exp": 1300819380,
  "name": "John Doe",
  "roles": "admin, devops"
}
```

### 簽章

權杖發行者對經過 Base64 編碼的標頭與承載套用密碼學雜湊函式，以產生權杖的簽章。接收 JWT 的用戶端會在傳輸的最後步驟解密並驗證此簽章。

這三個部分——標頭、承載與簽章——會以句點串接，組成完整的 JWT：

```
encoded = base64UrlEncode(header) + "." + base64UrlEncode(payload)
signature = HMACSHA256(encoded, 'secretkey');
jwt = encoded + "." + base64UrlEncode(signature)
```

範例：
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJsb2dnZWRJbkFzIjoiYWRtaW4iLCJpYXQiOjE0MjI3Nzk2Mzh9.gzSraSYS8EXBxLN_oWnFSRgCzcmJmMjLiuyu5CSpyHI
```


## 設定 JWT

如果您將 JWT 用作唯一的驗證方法，請將 `plugins.security.cache.ttl_minutes` 屬性設為 `0`，以停用使用者快取。如需此屬性的詳細資訊，請參閱 [opensearch.yml]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#opensearchyml)。
{: .important }

請設定驗證網域，並選擇 `jwt` 作為 HTTP 驗證類型。因為權杖已包含驗證請求所需的全部資訊，所以必須將 `challenge` 設為 `false`，並將 `authentication_backend` 設為 `noop`：

```yml
jwt_auth_domain:
  http_enabled: true
  order: 0
  http_authenticator:
    type: jwt
    challenge: false
    config:
      signing_key: "base64 encoded key"
      jwt_header: "Authorization"
      jwt_url_parameter: null
      subject_key: null
      roles_key: null
      required_audience: null
      required_issuer: null
      jwt_clock_skew_tolerance_seconds: 20
  authentication_backend:
    type: noop
```

下表列出組態參數。

名稱 | 說明
:--- | :---
`signing_key` | 用來驗證權杖的簽署金鑰。如果您使用對稱金鑰演算法，這是經過 Base64 編碼的共用秘密。如果您使用非對稱演算法，則演算法包含公開金鑰。若要傳遞多個金鑰，請使用以逗號分隔的清單，或列舉這些金鑰。
`jwt_header` | 傳輸權杖所在的 HTTP 標頭。這通常是使用 `Bearer` 驗證機制的 `Authorization` 標頭，`Authorization: Bearer <token>`。預設為 `Authorization`。將此欄位替換為 `Authorization` 以外的值，會使稽核記錄檔無法正確地從稽核訊息中遮罩 JWT 標頭。建議使用者在將 JWT 搭配稽核記錄使用時，只使用  `Authorization`。 
`jwt_url_parameter` | 如果權杖不是在 HTTP 標頭中傳輸，而是作為 URL 參數傳輸，請在此定義該參數的名稱。
`subject_key` | JSON 承載中儲存使用者名稱的索引鍵。若未設定，則使用 [主體](https://tools.ietf.org/html/rfc7519#section-4.1.2) 已註冊宣告。若要從巢狀 JWT 宣告擷取使用者名稱，您可以將 `subject_key` 設定為清單。
`roles_key` | JSON 承載中儲存使用者角色的索引鍵。該值必須是以逗號分隔的角色清單。您可以將 `roles_key` 設定為清單，以便從巢狀 JWT 宣告擷取角色。
`required_audience` | JWT 必須指定的對象名稱。您可以設定單一值（例如 `project1`），或多個以逗號分隔的值（例如 `project1,admin`）。如果您設定多個值，JWT 必須至少具有一個必要的對象。此參數對應於 [JWT 的 `aud` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3)。
`required_issuer` | 儲存在 JSON 承載中的 JWT 目標發行者。這對應於 [JWT 的 `iss` 宣告](https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.1)。
`jwt_clock_skew_tolerance_seconds` | 設定以秒為單位的時間範圍，用來補償 JWT 驗證伺服器與 OpenSearch 節點時鐘時間的任何差異，從而避免因時間不一致而導致驗證失敗。安全性將 30 秒設為預設。請使用此設定來套用自訂值。

因為 JWT 是自足的，且使用者是在 HTTP 層級通過驗證，所以不需要額外的 `authentication_backend`。請將此值設為 `noop`。


### 對稱金鑰演算法：HMAC

雜湊式訊息驗證碼 (HMAC) 是一組演算法，可透過共用金鑰簽署訊息。此金鑰由驗證伺服器與 Security 外掛程式共用。必須在 `signing_key` 設定中，將其設定為 Base64 編碼的值：

```yml
jwt_auth_domain:
  ...
    config:
      signing_key: "a3M5MjEwamRqOTAxOTJqZDE="
      ...
```


### 非對稱金鑰演算法：RSA 與 ECDSA

RSA 與 ECDSA 是使用公開／私密金鑰組來簽署與驗證權杖的非對稱加密與數位簽章演算法。也就是說，它們使用私密金鑰簽署權杖，而 Security 外掛程式只需要知道公開金鑰即可驗證。

因為您無法使用公開金鑰簽發新的權杖——而且您可以對權杖的建立者做出合理的假設——所以 RSA 與 ECDSA 被認為比 HMAC 更安全。

若要使用 RS256，您只需要在 JWT 組態中，將（未經 Base64 編碼的）RSA 公開金鑰設定為 `signing_key`：

```yml
jwt_auth_domain:
  ...
    config:
      signing_key: |-
        -----BEGIN PUBLIC KEY-----
        MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQK...
        -----END PUBLIC KEY-----
      ...
```

Security 外掛程式會自動偵測演算法 (RSA/ECDSA)。如有必要，您可以將金鑰分成多行。


### HTTP 請求的 Bearer 驗證

在 HTTP 請求中傳送 JWT 最常見的方式，是以 Bearer 驗證機制將其加入 HTTP 標頭：

```
Authorization: Bearer <JWT>
```

標頭的預設名稱是 `Authorization`。如果驗證伺服器或代理伺服器要求使用其他名稱，您也可以透過 `jwt_header` 組態鍵，使用不同的 HTTP 標頭名稱。

與 HTTP 基本驗證相同，在 HTTP 請求中傳送 JWT 時，應使用 HTTPS 而非 HTTP。


### HTTP 請求的查詢參數

雖然在 HTTP 請求中傳送 JWT 最常見的方式是使用標頭欄位，Security 外掛程式也支援參數。請使用下列鍵設定 `GET` 參數的名稱：

```yml
    config:
      signing_key: ...
      jwt_url_parameter: "parameter_name"
      subject_key: ...
      roles_key: ...
```

與 HTTP 基本驗證相同，應使用 HTTPS 而非 HTTP。


### 已驗證的已註冊宣告

下列已註冊宣告會自動驗證：

* `iat`（簽發時間）宣告
* `nbf`（不早於）宣告
* `exp`（到期時間）宣告


### 支援的格式與演算法

Security 外掛程式支援以所有標準演算法數位簽署的精簡 JWT：

```
HS256: HMAC using SHA-256
HS384: HMAC using SHA-384
HS512: HMAC using SHA-512
RS256: RSASSA-PKCS-v1_5 using SHA-256
RS384: RSASSA-PKCS-v1_5 using SHA-384
RS512: RSASSA-PKCS-v1_5 using SHA-512
PS256: RSASSA-PSS using SHA-256 and MGF1 with SHA-256
PS384: RSASSA-PSS using SHA-384 and MGF1 with SHA-384
PS512: RSASSA-PSS using SHA-512 and MGF1 with SHA-512
ES256: ECDSA using P-256 and SHA-256
ES384: ECDSA using P-384 and SHA-384
ES512: ECDSA using P-521 and SHA-512
```


## 使用 JWKS 端點驗證 JWT

驗證已簽署 JWT 的簽章，是授予使用者存取權的最後步驟。當用戶端以 REST 請求傳送 JWT 時，OpenSearch 會驗證簽章。每次驗證請求都會驗證簽章。

您可以指定 JSON Web Key Set (JWKS) 端點，從簽發者伺服器上的位置擷取金鑰，而不必將用於驗證的密碼學金鑰儲存在本機 `config.yml` 檔案的 `authc` 區段中。這種驗證 JWT 的方式有助於簡化公開金鑰與憑證的管理。

如需 JSON Web Key 內容與格式的詳細資訊，請參閱 [JSON Web Key (JWK) 格式](https://datatracker.ietf.org/doc/html/rfc7517#section-4)。

### 為 JWT 驗證設定 JWKS 端點

您可以直接在 JWT 驗證網域中設定 JWKS 端點。此做法可透過自動化金鑰輪替與動態金鑰管理，提供更強的安全性：

```yml
jwt_auth_domain:
  description: "Authenticate via JSON Web Token"
  http_enabled: true
  order: 0
  http_authenticator:
    type: jwt
    challenge: false
    config:
      jwks_uri: "https://example.com/.well-known/jwks.json"
      signing_key: null  # Not used when jwks_uri is specified
      jwt_header: "Authorization"
      jwt_url_parameter: null
      jwt_clock_skew_tolerance_seconds: 30
      roles_key: "roles"
      subject_key: "sub"
  authentication_backend:
    type: noop
```
{% include copy.html %}

### JWKS 組態參數

下表說明 JWKS 專用的組態參數。

名稱 | 說明 | 預設
:--- | :--- | :---
`jwks_uri` | JWKS 端點 URL。指定後會忽略 `signing_key`，並從此端點擷取金鑰。 | `null`

### （進階）安全性防護

為了防範阻斷服務 (DoS) 攻擊並確保 JWKS 作業安全，Security 外掛程式提供多項防護措施，包括請求限制、逾時與回應大小限制。下表說明可用於保護 JWKS 作業的設定。

名稱 | 說明 | 預設
:--- | :--- | :---
`max_jwks_keys` | 可從 JWKS 回應處理的金鑰數量上限。設為 `-1` 表示無限制。 | `-1`
`jwks_request_timeout_ms` | 對 JWKS 端點的單次 HTTP 請求所允許的最長時間，單位為毫秒。 | `5000`
`jwks_queued_thread_timeout_ms` | 請求在處理前可於佇列中等待的最長時間，單位為毫秒。 | `2500`
`max_jwks_response_size_bytes` | JWKS 端點回應的大小上限，單位為位元組。 | `1048576` (1 MB)
`refresh_rate_limit_count` | 時間範圍內允許的 JWKS 重新整理請求數量上限。 | `10`
`refresh_rate_limit_time_window_ms` | JWKS 重新整理請求速率限制的時間範圍，單位為毫秒。 | `10000` (10 秒)

<!-- vale off -->
### 含金鑰 ID 的 JWT 標頭
<!-- vale on -->

使用 JWKS 時，JWT 標頭必須包含金鑰 ID (`kid`)，用以識別驗證時要使用的特定金鑰：

```json
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "V-diposfUJIk5jDBFi_QRouiVinG5PowskcSWy5EuCo"
}
```
{% include copy.html %}

使用 JWKS 端點時，`kid` 參數為必要，且必須與 JWKS 回應中的金鑰識別碼相符。

### JWKS 回應範例

JWKS 端點必須傳回包含公開金鑰陣列的 JSON 物件。每個金鑰都必須包含中繼資料，例如金鑰類型 (`kty`)、用途 (`use`)、金鑰 ID (`kid`) 與演算法 (`alg`)：

```json
{
  "keys": [
    {
      "kty": "RSA",
      "use": "sig",
      "kid": "V-diposfUJIk5jDBFi_QRouiVinG5PowskcSWy5EuCo",
      "alg": "RS256",
      "n": "nCJ9ve8zRv_4pdSja5i_8GgozoVZrUocD6UnMyQmh6fRBZWspoIRSGdTjcKktevnKWXlg7mqe7FIx6CdVqR5rVfM0o61_7cgxJqdNdnCXsFR8_S_98qMIJ-gxmlwE2a1X1VrCSmYh60APUGoGypm0sAsjvYTzU04LTN7K0Gip3H5qpkFD-Mxlev75WeC8WrvsfUFl6XN1h55HZW2wlYJGmbFVQx5839d8o6BxDVvQrGdN8MzLRFTMG8wiPhVDQL5NHt3vKgDnD6zT0c_S5Kz42i4bcktRRoAbR3LjDn5YbAatmfKzwOuL0XsbEnn-kgnt2aJ5GCaggukY3mMc-Bhew",
      "e": "AQAB"
    }
  ]
}
```
{% include copy.html %}

### 快取與效能

系統會快取 JWKS 回應，以最佳化效能：

- **初始快取**：啟用 JWKS 時，系統會快取 JWKS 端點回應。
- **快取重新整理會在下列情況觸發**： 
  - JWT 包含快取中找不到的 `kid` 時
  - 快取項目依據 HTTP 快取標頭到期時
  - 背景重新整理週期期間
- **速率限制**：避免對 JWKS 端點發出過多請求（預設為每 10 秒視窗 10 個請求）。

### 回溯相容性

自 OpenSearch 3.3 起，JWT 驗證支援直接設定 JWKS 端點。此功能維持完整的回溯相容性：

- 未指定 `jwks_uri` 或將其設為 `null` 時，系統會使用既有的靜態 `signing_key` 機制。
- 既有的 JWT 組態無需修改即可繼續運作。
- 您可以透過更新組態，在靜態金鑰與 JWKS 之間切換。
- 同時設定 `jwks_uri` 與 `signing_key` 時，`jwks_uri` 優先，`signing_key` 則會被忽略。

<!-- vale off -->
## 搭配 Teleport 使用 JWT
<!-- vale on -->

您可以使用 Teleport 核發的 JWT 權杖，在 OpenSearch Dashboards 中驗證使用者。此整合會將 Teleport 角色對應至 OpenSearch 後端角色，以進行存取控制。

### Teleport 組態

在 Teleport 中，您需要建立一個與 OpenSearch 執行個體後端角色同名的角色：

```yaml
apiVersion: resources.teleport.dev/v1
kind: TeleportRoleV7
metadata:
  name: admin # Match Opensearch "Backend roles" names
spec:
  allow:
    # App
    app_labels_expression: |
      regexp.match(labels["hostname"], "^(.*)opensearch(.*)$")
```
{% include copy.html %}

然後將此角色套用至您希望使用該角色的使用者。

### OpenSearch Dashboards 組態

若要設定 OpenSearch 以使用 Teleport，請執行下列動作。

#### Teleport 組態

在代理程式組態檔案（通常位於 `/etc/teleport.yaml`）中，設定應用程式服務，讓請求標頭自動包含 JWT：

```yaml
# [...]
app_service:
  enabled: "yes"
  apps:
  - name: opensearch-dashboard
    uri: "https://127.0.0.1:5601"
    insecure_skip_verify: true
    rewrite:
      headers:
      - "Authorization: {% raw %}{{internal.jwt}}{% endraw %}"
    labels:
      # [...]
```
{% include copy.html %}

然後執行下列命令，以套用新組態：

```bash
systemctl restart teleport
```
{% include copy.html %}

#### OpenSearch Dashboards 組態

在 OpenSearch Dashboards 組態檔案（通常位於 `/usr/share/opensearch-dashboards/config/opensearch_dashboards.yml`）中，啟用 JWT 驗證，並保留基本 HTTP 驗證作為備用方法：

```yaml
opensearch_security.auth.multiple_auth_enabled: true
opensearch_security.auth.type: ["basicauth", "jwt"]
```
{% include copy.html %}

然後執行下列命令，以套用新組態：

```bash
systemctl restart dashboards
```
{% include copy.html %}

### 安全性節點組態

在您執行 `securityadmin.sh` 指令碼的節點上，更新安全性外掛程式組態檔案（例如 `/usr/share/opensearch/config/opensearch-security/config.yml`），以設定兩種驗證方法：

```yaml
_meta:
  type: "config"
  config_version: 2

config:
  dynamic:
    authc:
      basic_internal_auth_domain:
        description: "Authenticate via HTTP Basic against internal users database"
        http_enabled: true
        order: 1
        http_authenticator:
            type: basic
            challenge: true
        authentication_backend:
            type: internal

      jwt_auth_domain:
        description: "Authenticate via Json Web Token provide by Teleport"
        http_enabled: true
        order: 0
        http_authenticator:
            type: jwt
            challenge: false
            config:
                signing_key: null
                jwks_uri: "https://example.com/.well-known/jwks.json" # URL of the Teleport's leaf the machine is in, not the root
                jwt_header: "Authorization"
                jwt_url_parameter: null
                jwt_clock_skew_tolerance_seconds: 30
                subject_key: "sub"
                roles_key: "roles"
        authentication_backend:
            type: noop
```
{% include copy.html %}

請確認基本驗證是使用 `order: 1` 與 `challenge: true` 設定，且 JWT 驗證是使用 `order: 0` 與 `challenge: false` 設定。否則，除非明確包含 JWT 標頭，直接 API 呼叫將會失敗。

若要套用新組態，請執行下列命令：

```bash
{% raw %}
export JAVA_HOME="[OPENSEARCH_INSTALL_DIR]/jdk"

bash [OPENSEARCH_INSTALL_DIR]/plugins/opensearch-security/tools/securityadmin.sh \
-cacert [PATH_TO_ROOT_CA] \
-cert [PATH_TO_ADMIN_CERT_PEM] \
-key [PATH_TO_ADMIN_CERT_KEY] \
-cd [PATH_TO_OPENSEARCH_SECURITY_CONFIG_DIR] \
-nhnv -icl \
-h 127.0.0.1
{% endraw %}
```
{% include copy.html %}

## 搭配 gRPC 使用 JWT 驗證
**3.5 版導入**
{: .label .label-purple }

gRPC 傳輸支援 JWT 驗證。gRPC 傳輸與 HTTP 層共用相同的驗證網域，因此 JWT 權杖會依照相同的驗證後端組態進行驗證。您可以透過 gRPC 提供與使用 REST API 時相同的 JWT 標頭。

透過 gRPC 傳輸 JWT 時，您必須啟用 TLS。如需為 gRPC 設定 TLS 的相關資訊，請參閱[為 gRPC 設定 TLS 憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/#configuring-tls-certificates-for-grpc)。

請注意下列限制：

- gRPC 不支援超級使用者驗證（用戶端憑證驗證）。需要超級使用者權限的組態變更必須使用 REST API。
- gRPC 不支援匿名驗證。帶有匿名驗證標頭的請求會被拒絕為未授權。

## 常見問題疑難排解

本節詳細說明如何針對安全性組態的常見問題進行疑難排解。


### 驗證正確的宣告

請確認 JWT 權杖包含正確的 `iat`（核發時間）、`nbf`（生效時間）與 `exp`（到期時間）宣告，OpenSearch 會自動驗證這些宣告。


### JWT URL 參數

使用包含預設 admin 角色 `all_access` 的 JWT URL 參數時（例如 `curl http://localhost:9200?jwtToken=<jwt-token>`），請求會失敗並擲出下列錯誤：

```json
{
   "error":{
      "root_cause":[
         {
            "type":"security_exception",
            "reason":"no permissions for [cluster:monitor/main] and User [name=admin, backend_roles=[all_access], requestedTenant=null]"
         }
      ],
      "type":"security_exception",
      "reason":"no permissions for [cluster:monitor/main] and User [name=admin, backend_roles=[all_access], requestedTenant=null]"
   },
   "status":403
}
```

若要修正此問題，請確認角色 `all_access` 是直接對應至內部使用者，而不是對應至後端角色。請前往 **Security > Roles > all_access**，並選取 **Mapped users** 索引標籤。選取 **Manage mapping**，並在 **Users** 區段中新增「admin」。

![圖片](https://user-images.githubusercontent.com/5849965/179158704-b2bd6d48-8816-4b03-a960-8c612465cf75.png)

使用者隨後應會出現在 **Mapped Users** 索引標籤上。

![圖片](https://user-images.githubusercontent.com/5849965/179158750-1bb5e232-dd61-449a-a561-0613b71bfd68.png)


### OpenSearch Dashboards 組態

即使 JWT URL 參數驗證在直接查詢 OpenSearch 時可以運作，用來存取 OpenSearch Dashboards 時卻會失敗。

**解決方案：**請確認 `opensearch_dashboards.yml` 組態檔案中包含下列幾行：

```yml
opensearch_security.auth.type: "jwt"
opensearch_security.jwt.url_param: <your-param-name-here>
```
