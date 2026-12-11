---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "設定 TLS 憑證"
parent: Configuration
nav_order: 35
has_children: true
has_toc: false
redirect_from:
  - /security-plugin/configuration/tls/
---

# 設定 TLS 憑證

TLS 在 `opensearch.yml` 中設定。憑證用於保護傳輸層流量（叢集內節點對節點的通訊）和 REST 層流量（用戶端與叢集內節點之間的通訊）。TLS 在 REST 層為選用，在傳輸層則為必要。

您可以在 [GitHub](https://github.com/opensearch-project/security/blob/main/config/opensearch.yml.example) 上找到包含所有選項的組態範本範例。
{: .note }


## X.509 PEM 憑證和 PKCS \#8 金鑰

下表列出可用來設定 PEM 憑證和私密金鑰位置的設定。


### 傳輸層 TLS

名稱 | 說明
:--- | :---
`plugins.security.ssl.transport.pemkey_filepath` | 憑證金鑰檔案（PKCS \#8）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.pemkey_password` | 金鑰密碼。如果金鑰沒有密碼，請省略此設定。選用。
`plugins.security.ssl.transport.pemcert_filepath` | X.509 節點憑證鏈（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.pemtrustedcas_filepath` | 根憑證授權單位（CA）（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。


### REST 層 TLS

名稱 | 說明
:--- | :---
`plugins.security.ssl.http.enabled` | 是否在 REST 層啟用 TLS。如果啟用，則僅允許 HTTPS。選用。預設為 `false`。
`plugins.security.ssl.http.pemkey_filepath` | 憑證金鑰檔案（PKCS \#8）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.http.pemkey_password` | 金鑰密碼。如果金鑰沒有密碼，請省略此設定。選用。
`plugins.security.ssl.http.pemcert_filepath` | X.509 節點憑證鏈（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.http.pemtrustedcas_filepath` | 根 CA（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。


## 金鑰庫和信任庫檔案

除了 PEM 格式的憑證和私密金鑰之外，您也可以改用 JKS 或 PKCS12/PFX 格式的金鑰庫（keystore）和信任庫（truststore）檔案。Security 外掛程式需要憑證和私密金鑰才能運作。

下列設定用於設定金鑰庫和信任庫檔案的位置與密碼。您也可以視需要為 REST 層和傳輸層使用不同的金鑰庫和信任庫檔案。


### 傳輸層 TLS

名稱 | 說明
:--- | :---
`plugins.security.ssl.transport.keystore_type` | 金鑰庫檔案的類型，`JKS` 或 `PKCS12/PFX`。選用。如果未設定，則會根據檔案內容偵測類型。
`plugins.security.ssl.transport.keystore_filepath` | 金鑰庫檔案的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.keystore_alias` | 金鑰庫的別名。選用。預設為第一個別名。
`plugins.security.ssl.transport.keystore_password` | 金鑰庫檔案的密碼。選用。預設為 `changeit`。
`plugins.security.ssl.transport.keystore_keypassword` | 金鑰庫中私密金鑰的密碼。如果未設定，則會使用 `keystore_password`。選用。
`plugins.security.ssl.transport.truststore_type` | 信任庫檔案的類型，`JKS` 或 `PKCS12/PFX`。選用。如果未設定，則會根據檔案內容偵測類型。
`plugins.security.ssl.transport.truststore_filepath` | 信任庫檔案的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.truststore_alias` | 信任庫的別名。選用。預設為所有憑證。
`plugins.security.ssl.transport.truststore_password` | 信任庫密碼。預設為 `changeit`。

### REST 層 TLS

名稱 | 說明
:--- | :---
`plugins.security.ssl.http.enabled` | 是否在 REST 層啟用 TLS。如果啟用，則僅允許 HTTPS。選用。預設為 `false`。
`plugins.security.ssl.http.keystore_type` | 金鑰庫檔案的類型，JKS 或 PKCS12/PFX。選用。如果未設定，則會根據檔案內容偵測類型。
`plugins.security.ssl.http.keystore_filepath` | 金鑰庫檔案的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.http.keystore_alias` | 金鑰庫的別名。選用。預設為第一個別名。
`plugins.security.ssl.http.keystore_password` | 金鑰庫檔案的密碼。選用。預設為 `changeit`。
`plugins.security.ssl.http.keystore_keypassword` | 金鑰庫中私密金鑰的密碼。如果未設定，則會使用 `keystore_password`。選用。
`plugins.security.ssl.http.truststore_type` | 信任庫檔案的類型，JKS 或 PKCS12/PFX。選用。如果未設定，則會根據檔案內容偵測類型。
`plugins.security.ssl.http.truststore_filepath` | 信任庫檔案的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.http.truststore_alias` | 信任庫的別名。選用。預設為所有憑證。
`plugins.security.ssl.http.truststore_password` | 信任庫的密碼。預設為 `changeit`。


## 為傳輸層 TLS 使用個別的用戶端與伺服器憑證

根據預設，傳輸層 TLS 憑證需要在憑證的 `Extended Key Usage` 區段中同時設定為用戶端（`TLS Web Client Authentication`）和伺服器（`TLS Web Server Authentication`），因為使用這些 TLS 憑證的節點會在內部負責提供與接收通訊請求。
如果您想為用戶端和伺服器使用個別的憑證，請將 `plugins.security.ssl.transport.extended_key_usage_enabled: true` 設定新增至 `opensearch.yml`。接著，設定[個別的用戶端與伺服器 X.509 PEM 憑證和 PKCS #8 金鑰]({{site.url}}{{site.baseurl}}/security/configuration/tls/#separate-client-and-server-x509-pem-certificates-and-pkcs-8-keys)或[個別的用戶端與伺服器金鑰庫和信任庫檔案]({{site.url}}{{site.baseurl}}/security/configuration/tls/#separate-client-and-server-keystore-and-truststore-files)章節中列出的設定。

### 個別的用戶端與伺服器 X.509 PEM 憑證和 PKCS #8 金鑰

名稱 | 說明
:--- | :---
`plugins.security.ssl.transport.server.pemkey_filepath` | 伺服器憑證金鑰檔案（PKCS \#8）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.server.pemkey_password` | 伺服器金鑰密碼。如果金鑰沒有密碼，請省略此設定。選用。
`plugins.security.ssl.transport.server.pemcert_filepath` | X.509 節點伺服器憑證鏈（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.server.pemtrustedcas_filepath` | 根 CA（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.client.pemkey_filepath` | 用戶端憑證金鑰檔案（PKCS \#8）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.client.pemkey_password` | 用戶端金鑰密碼。如果金鑰沒有密碼，請省略此設定。選用。
`plugins.security.ssl.transport.client.pemcert_filepath` | X.509 節點用戶端憑證鏈（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。
`plugins.security.ssl.transport.client.pemtrustedcas_filepath` | 根 CA（PEM 格式）的路徑。相對路徑會以 `config` 目錄為基準解析。必要。

### 用戶端與伺服器各自獨立的金鑰儲存區和信任儲存區檔案

名稱 | 說明
:--- | :---
`plugins.security.ssl.transport.keystore_type` | 金鑰儲存區檔案的類型，可以是 `JKS` 或 `PKCS12/PFX`。選用。若未設定，會根據檔案內容偵測類型。
`plugins.security.ssl.transport.keystore_filepath` | 金鑰儲存區檔案的路徑。相對路徑會以 `config` 目錄為基準進行解析。必要。
`plugins.security.ssl.transport.keystore_password` | 金鑰儲存區檔案的密碼。選用。預設為 `changeit`。
`plugins.security.ssl.transport.server.keystore_alias` | 伺服器金鑰的別名。選用。預設為第一個別名。
`plugins.security.ssl.transport.client.keystore_alias` | 用戶端金鑰的別名。選用。預設為第一個別名。
`plugins.security.ssl.transport.server.keystore_keypassword` | 金鑰儲存區中伺服器私密金鑰的密碼。若未設定，則使用 `keystore_password`。選用。預設為 `changeit`。
`plugins.security.ssl.transport.client.keystore_keypassword` | 金鑰儲存區中用戶端私密金鑰的密碼。若未設定，則使用 `keystore_password`。選用。預設為 `changeit`。
`plugins.security.ssl.transport.server.truststore_alias` | 伺服器的別名。選用。預設為所有憑證。
`plugins.security.ssl.transport.client.truststore_alias` | 用戶端的別名。選用。預設為所有憑證。
`plugins.security.ssl.transport.truststore_filepath` | `truststore` 檔案的路徑。相對路徑會以 `config` 目錄為基準進行解析。必要。
`plugins.security.ssl.transport.truststore_type` | `truststore` 檔案的類型，可以是 `JKS` 或 `PKCS12/PFX`。選用。若未設定，會根據檔案內容偵測類型。
`plugins.security.ssl.transport.truststore_password` | `truststore` 的密碼。預設為 `changeit`。


## 設定節點憑證

OpenSearch Security 需要識別叢集中節點之間的請求，並使用節點憑證來保護這些請求。設定節點憑證最簡單的方式，是在 `opensearch.yml` 中列出這些憑證的辨別名稱（DN）。所有節點的 `opensearch.yml` 都必須包含所有 DN。請注意，Security 外掛程式支援萬用字元與規則運算式：

```yml
plugins.security.nodes_dn:
  - 'CN=node.other.com,OU=SSL,O=Test,L=Test,C=DE'
  - 'CN=*.example.com,OU=SSL,O=Test,L=Test,C=DE'
  - 'CN=elk-devcluster*'
  - '/CN=.*regex/'
```

如果您的節點憑證在 SAN 區段中具有物件識別碼（OID），則可以省略此組態。


## 設定管理員憑證

超級管理員憑證是一般的用戶端憑證，但具有較高的權限，可執行安全性管理工作。您需要管理員憑證才能執行 [`securityadmin.sh`]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/)。

對應至 `plugins.security.restapi.roles_enabled` 中所列角色的使用者，無需管理員憑證即可使用 REST API 管理使用者、角色、角色對應、動作群組、租用戶及稽核組態。下列 REST API 操作需要管理員憑證：

- 使用允許清單、節點 DN 及 SSL 憑證 API。
- 變更保留的資源。
- 建立或修改包含 `restapi:admin/*` 權限的角色與動作群組。

根據預設，即使擁有管理員憑證，也無法使用 REST API 更新安全性組態（`config.yml`）。若要讓沒有管理員憑證的使用者更新安全性組態，或使用允許清單、節點 DN 及 SSL 憑證 API，請將 `plugins.security.restapi.admin.enabled` 設為 `true`，並授予對應的 `restapi:admin/*` 權限。如需詳細資訊，請參閱 [Security REST 權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/#security-rest-permissions)。

超級管理員憑證是在 `opensearch.yml` 中透過列出其 DN 來設定：

```yml
plugins.security.authcz.admin_dn:
  - CN=admin,OU=SSL,O=Test,L=Test,C=DE
```

基於安全性考量，您不能使用萬用字元或規則運算式作為 `admin_dn` 設定的值。

如需管理員與超級管理員使用者角色的詳細資訊，請參閱[管理員與超級管理員角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#admin-and-super-admin-roles)。


## （進階）主機名稱驗證與 DNS 查詢

除了根據根 CA 和／或中繼 CA 驗證 TLS 憑證之外，Security 外掛程式還可以在傳輸層套用額外的檢查。

啟用 `enforce_hostname_verification` 後，Security 外掛程式會驗證通訊對象的主機名稱是否與憑證中的主機名稱相符。主機名稱取自憑證的 `subject` 或 `SAN` 項目。例如，如果您節點的主機名稱是 `node-0.example.com`，則 TLS 憑證中的主機名稱也必須設為 `node-0.example.com`。否則，節點之間的 TLS 連線會失敗。

此外，啟用 `resolve_hostname` 時，Security 外掛程式會透過您的 DNS 解析（已驗證的）主機名稱。如果主機名稱無法解析，連線就會失敗。

您可以使用下列設定來設定主機名稱驗證與 DNS 查詢。

名稱 | 說明
:--- | :---
`transport.ssl.enforce_hostname_verification` | 是否在傳輸層驗證主機名稱。選用。預設為 `true`。
`transport.ssl.resolve_hostname` | 是否在傳輸層使用 DNS 解析主機名稱。選用。預設為 `true`。僅在啟用主機名稱驗證時有效。


## （進階）用戶端驗證

啟用 TLS 用戶端驗證後，REST 用戶端可以隨 HTTP 請求傳送 TLS 憑證，以向 Security 外掛程式提供身分資訊。TLS 用戶端驗證主要有三種使用情境：

- 使用 REST 管理 API 時提供管理員憑證。
- 根據用戶端憑證設定角色與權限。
- 為 OpenSearch Dashboards、Logstash 或 Beats 等工具提供身分資訊。

TLS 用戶端驗證有三種模式：

* `NONE`：Security 外掛程式不接受 TLS 用戶端憑證。若有傳送憑證，則會予以捨棄。
* `OPTIONAL`：Security 外掛程式會接受傳送過來的 TLS 用戶端憑證，但不強制要求。
* `REQUIRE`：Security 外掛程式只在收到有效的用戶端 TLS 憑證時，才接受 REST 請求。

若要使用 REST 管理 API，用戶端驗證模式至少必須為 `OPTIONAL`。

您可以使用下列設定來設定用戶端驗證模式。

名稱 | 說明
:--- | :---
`plugins.security.ssl.http.clientauth_mode` | 要使用的 TLS 用戶端驗證模式。可以是 `NONE`、`OPTIONAL`（預設）或 `REQUIRE`。選用。


## （進階）已啟用的加密演算法與通訊協定

您可以限制 REST 層與傳輸層允許使用的加密演算法與 TLS 通訊協定。例如，您可以只允許強式加密演算法，並將 TLS 版本限制為最新的版本。

如果您未設定這些設定，Security 外掛程式會使用其內建的允許加密套件清單，以及 `TLSv1.3`、`TLSv1.2` 和 `TLSv1.1` 通訊協定。在所有情況下，Security 外掛程式只會使用 JVM 支援並啟用的加密演算法與通訊協定，並忽略其餘項目。OpenSearch 隨附的 JDK 在其 `java.security` 檔案中停用了 `TLSv1` 與 `TLSv1.1`，因此即使您列出這些通訊協定，也不會使用它們。您可以使用下列設定來設定加密演算法與通訊協定。

名稱 | 資料類型 | 說明
:--- | :--- | :---
`plugins.security.ssl.http.enabled_ciphers` | 陣列 | REST 層已啟用的 TLS 加密套件。僅支援 Java 格式。
`plugins.security.ssl.http.enabled_protocols` | 陣列 | REST 層已啟用的 TLS 通訊協定。僅支援 Java 格式。
`plugins.security.ssl.transport.enabled_ciphers` | 陣列 | 傳輸層已啟用的 TLS 加密套件。僅支援 Java 格式。
`plugins.security.ssl.transport.enabled_protocols` | 陣列 | 傳輸層已啟用的 TLS 通訊協定。僅支援 Java 格式。

### 範例設定

下列範例在 REST 層僅允許使用 AES-256-GCM 加密套件的 TLS 1.3 與 TLS 1.2 連線：

```yml
plugins.security.ssl.http.enabled_ciphers:
  - "TLS_AES_256_GCM_SHA384"
  - "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384"
plugins.security.ssl.http.enabled_protocols:
  - "TLSv1.3"
  - "TLSv1.2"
```
{% include copy.html %}

## （進階）用戶端發起的重新協商

Security 外掛程式預設會停用用戶端發起的 TLS 重新協商，這有助於防範阻斷服務攻擊。為此，外掛程式會在節點啟動時將 `jdk.tls.rejectClientInitiatedRenegotiation` JVM 系統屬性設為 `true`。

## （進階）為 SSL 使用加密的密碼設定

`opensearch.yml` 中的純文字 SSL 密碼設定已棄用。每個設定都有對應的安全替代設定，其名稱與原設定相同，但附加了 `_secure` 後綴。請將這些安全替代設定儲存在 OpenSearch 金鑰庫（keystore）中，而非 `opensearch.yml` 中。如需詳細資訊，請參閱 [OpenSearch 金鑰庫]({{site.url}}{{site.baseurl}}/security/configuration/opensearch-keystore/)。安全替代設定如下：

* plugins.security.ssl.http.pemkey_password_secure
* plugins.security.ssl.http.keystore_password_secure
* plugins.security.ssl.http.keystore_keypassword_secure
* plugins.security.ssl.http.truststore_password_secure
* plugins.security.ssl.transport.pemkey_password_secure
* plugins.security.ssl.transport.server.pemkey_password_secure
* plugins.security.ssl.transport.client.pemkey_password_secure
* plugins.security.ssl.transport.keystore_password_secure
* plugins.security.ssl.transport.keystore_keypassword_secure
* plugins.security.ssl.transport.server.keystore_keypassword_secure
* plugins.security.ssl.transport.client.keystore_keypassword_secure
* plugins.security.ssl.transport.truststore_password_secure

純文字設定仍可運作，但當您使用這些設定時，OpenSearch 會在啟動時記錄棄用警告。您不能同時指定純文字密碼設定及其安全替代設定；若同時指定，節點將無法啟動。

若要將安全設定新增至金鑰庫，請從 OpenSearch 主目錄執行下列命令，並在出現提示時輸入密碼：

```bash
./bin/opensearch-keystore add plugins.security.ssl.http.pemkey_password_secure
```
{% include copy.html %}

## 熱重新載入 TLS 憑證

更新 HTTP 層與傳輸層上已過期或即將過期的 TLS 憑證，不需要重新啟動叢集。您可以改為啟用 TLS 憑證的熱重新載入功能。啟用後，就地熱重新載入會每 5 秒監視一次金鑰庫資源是否有更新。若您新增或修改憑證、金鑰檔案或金鑰庫檔案，叢集中的節點會偵測到變更，並自動重新載入金鑰與憑證。

若要啟用就地熱重新載入，請將下列這一行新增至 `opensearch.yml`：

```yml
plugins.security.ssl.certificates_hot_reload.enabled: true
```
{% include copy.html %}

### 使用 Reload Certificates API

未使用熱重新載入時，您可以使用 Reload Certificates API 重新讀取已替換的憑證。您無法同時啟用熱重新載入與 Reload Certificates API。若 `plugins.security.ssl.certificates_hot_reload.enabled` 與 `plugins.security.ssl_cert_reload_enabled` 皆設為 `true`，節點將無法啟動。

若要啟用 Reload Certificates API，請將下列這一行新增至 `opensearch.yml`：

```yml
plugins.security.ssl_cert_reload_enabled: true
```
{% include copy.html %}

此設定預設為 `false`。
{: .note }

啟用重新載入後，請使用 Reload Certificates API 替換過期的憑證。新憑證必須儲存在與先前憑證相同的位置，以避免對 `opensearch.yml` 檔案進行任何變更。

根據預設，Reload Certificates API 預期舊憑證會由以相同 `Issuer/Subject DN` 與 `SAN` 核發的有效憑證取代。您可以在 `opensearch.yml` 中新增下列設定來停用此行為：

```yml
plugins.security.ssl.http.enforce_cert_reload_dn_verification: false
plugins.security.ssl.transport.enforce_cert_reload_dn_verification: false
```
{% include copy.html %}


只有[超級管理員]({{site.url}}{{site.baseurl}}/security/configuration/tls/#configuring-admin-certificates)可以使用 Reload Certificates API。
{: .note }

#### 在傳輸層重新載入 TLS 憑證

 下列命令使用 Reload Certificates API 在傳輸層重新載入 TLS 憑證：

```bash
curl --cacert <ca.pem> --cert <admin.pem> --key <admin.key> -XPUT https://localhost:9200/_plugins/_security/api/ssl/transport/reloadcerts
```
{% include copy.html %}

您應該會收到下列回應：

```
{"message":"updated transport certs"}
```

#### 在 HTTP 層重新載入 TLS 憑證

下列命令使用 Reload Certificates API 在 HTTP 層重新載入 TLS 憑證：

```bash
curl --cacert <ca.pem> --cert <admin.pem> --key <admin.key> -XPUT https://localhost:9200/_plugins/_security/api/ssl/http/reloadcerts
```
{% include copy.html %}

您應該會收到下列回應：

```
{"message":"updated http certs"}
```

## 為 gRPC 設定 TLS 憑證

您可以在 `opensearch.yml` 中為選用的 gRPC 傳輸設定 TLS。如需使用 gRPC 外掛程式的詳細資訊，請參閱[啟用 gRPC API]({{site.url}}{{site.baseurl}}/api-reference/grpc-apis/index/#grpc-settings)。

### PEM 金鑰設定（X.509 PEM 憑證與 PKCS #8 金鑰）

下表列出可用的 gRPC PEM 金鑰設定。

名稱 | 說明
:--- | :---
`plugins.security.ssl.aux.secure-transport-grpc.enabled` | 是否為 gRPC 啟用 TLS。若啟用，則僅允許 HTTPS。選用。預設為 `false`。
`plugins.security.ssl.aux.secure-transport-grpc.pemkey_filepath` | 憑證金鑰檔案（PKCS #8）的路徑，以相對於 `config` 目錄的相對路徑指定。檔案必須位於 `config` 目錄內。必要。
`plugins.security.ssl.aux.secure-transport-grpc.pemkey_password` | 金鑰密碼。若金鑰沒有密碼，請省略此設定。選用。
`plugins.security.ssl.aux.secure-transport-grpc.pemcert_filepath` | X.509 節點憑證鏈（PEM 格式）的路徑，以相對於 `config` 目錄的相對路徑指定。檔案必須位於 `config` 目錄內。必要。
`plugins.security.ssl.aux.secure-transport-grpc.pemtrustedcas_filepath` | 根 CA（PEM 格式）的路徑，以相對於 `config` 目錄的相對路徑指定。檔案必須位於 `config` 目錄內。必要。

### 金鑰庫與信任庫

下表列出可用的 gRPC 金鑰庫（keystore）與信任庫（truststore）設定。

名稱 | 說明
:--- | :---
`plugins.security.ssl.aux.secure-transport-grpc.enabled` | 是否為 gRPC 啟用 TLS。若啟用，則僅允許 HTTPS。選用。預設為 `false`。
`plugins.security.ssl.aux.secure-transport-grpc.keystore_type` | 金鑰庫檔案的類型，JKS 或 PKCS12/PFX。選用。預設為 JKS。
`plugins.security.ssl.aux.secure-transport-grpc.keystore_filepath` | 金鑰庫檔案的路徑，以相對於 `config` 目錄的相對路徑指定。檔案必須位於 `config` 目錄內。必要。
`plugins.security.ssl.aux.secure-transport-grpc.keystore_alias` | 要從所提供金鑰庫中使用的金鑰組別名。選用。預設為新增至金鑰庫的第一個金鑰組。
`plugins.security.ssl.aux.secure-transport-grpc.keystore_password` | 金鑰庫的密碼。預設為 `changeit`。
`plugins.security.ssl.aux.secure-transport-grpc.truststore_type` | 信任庫檔案的類型，JKS 或 PKCS12/PFX。預設為 JKS。
`plugins.security.ssl.aux.secure-transport-grpc.truststore_filepath` | 信任庫檔案的路徑，以相對於 `config` 目錄的相對路徑指定。檔案必須位於 `config` 目錄內。必要。
`plugins.security.ssl.aux.secure-transport-grpc.truststore_alias` | 要從所提供信任庫中使用的憑證別名。選用。預設為所有憑證。
`plugins.security.ssl.aux.secure-transport-grpc.truststore_password` | 信任庫的密碼。預設為 `changeit`。

## 疑難排解

- 如需常見 TLS 組態問題的解決方法，請參閱[TLS 疑難排解]({{site.url}}{{site.baseurl}}/security/configuration/troubleshoot-tls/)。
