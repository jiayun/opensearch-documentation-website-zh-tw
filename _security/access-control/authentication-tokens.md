---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "授權權杖"
parent: Access control
nav_order: 125
redirect_from:
 - /security/access-control/authorization-tokens/
 - /security-plugin/access-control/authorization-tokens/
---

# 授權權杖

Security 外掛程式可讓您設定兩種驗證權杖：On-Behalf-Of（OBO）權杖與服務帳戶權杖。

## On-Behalf-Of 驗證

以下各節說明 OBO 權杖的用途、組態、結構與端點。

### 用途

On-Behalf-Of 權杖是一種特殊形式的 JSON Web Token (JWT)，用來管理使用者用戶端與擴充功能之間的驗證請求。這些權杖以「即時 (just-in-time)」方式運作，也就是在需要驗證之前立即核發權杖。權杖具有可設定的有效期間（最長五分鐘），期限過後即失效且無法使用。

擴充功能可以使用 OBO 權杖，以其所代表使用者的相同權限與 OpenSearch 叢集互動。這正是這些權杖稱為「on-behalf-of」的原因。由於這些權杖不受限制，服務可以在權杖到期前如同原始使用者般運作。這表示此功能的適用範圍不僅限於與擴充功能相關的使用案例，還能支援更廣泛的用途。

### 組態

OBO 驗證是在 [`config/opensearch-security/config.yml` 檔案]({{site.url}}{{site.baseurl}}/security/configuration/configuration/) 的 `config.dynamic.on_behalf_of` 區段中設定。它使用兩個金鑰：

- `signing_key`：必要。JWT 使用 HMAC SHA-512 簽署。
- `encryption_key`：選用。提供此金鑰時，對應的角色會儲存在加密的 `encrypted_roles` claim 中。省略時，對應的角色會以純文字儲存在 `roles` claim 中。叢集管理員可以根據安全性需求，選擇是否加密角色資訊。

無論您以何種方式提供金鑰，都必須符合下列需求：

- `signing_key`：至少 512 位元（64 位元組）。若金鑰較短，在更換金鑰之前，OBO 權杖既無法核發也無法使用，且節點會記錄原因。
- `encryption_key`：角色使用 AES-256-GCM 加密，金鑰則以 HKDF-SHA256 從 `encryption_key` 衍生。請使用 32 個隨機位元組。在 [FIPS 模式]({{site.url}}{{site.baseurl}}/security/configuration/fips/) 中，短於 32 位元組的金鑰會被拒絕。

您可以透過下列其中一種方式提供每個金鑰：

- 在每個節點的 [OpenSearch keystore](#providing-keys-in-the-opensearch-keystore) 中。金鑰直接儲存在 OpenSearch keystore 中，且只需要一個設定。
- 在每個節點的 [keystore 檔案](#providing-keys-in-a-keystore-file) 中。如果您的程序包含 Java keystore 檔案，或金鑰必須在 keystore 內產生且絕不能以純文字存在於 keystore 之外，請使用此選項。
- 以 Base64 編碼字串[內嵌於 `config.yml`](#providing-keys-in-configyml)。金鑰會儲存在安全性索引中。

使用 OpenSearch keystore 或 keystore 檔案時，請勿將金鑰加入 `config.yml`。僅以下列方式啟用 OBO 驗證：

```yaml
config:
  dynamic:
    on_behalf_of:
      enabled: true # Required. Defaults to false.
```
{% include copy.html %}

#### 在 OpenSearch keystore 中提供金鑰
**3.10 版導入**
{: .label .label-purple }

在每個節點上將每個金鑰加入 [OpenSearch keystore]({{site.url}}{{site.baseurl}}/security/configuration/opensearch-keystore/)。每個金鑰的 keystore 設定為 `plugins.security.on_behalf_of.<key>.secure_file`，其中 `<key>` 為 `signing_key` 或 `encryption_key`。設定值是金鑰檔案的內容，必須包含原始金鑰位元組，而不是 Base64 編碼字串。每個節點上的金鑰必須相同。某個節點核發的權杖必須能由其他每個節點驗證。

下列範例會產生這兩個金鑰，並將它們加入 OpenSearch keystore：

```bash
openssl rand 64 > signing.key
openssl rand 32 > encryption.key
./bin/opensearch-keystore add-file \
  plugins.security.on_behalf_of.signing_key.secure_file signing.key \
  plugins.security.on_behalf_of.encryption_key.secure_file encryption.key
shred -u signing.key encryption.key
```
{% include copy.html %}

金鑰會在節點啟動時載入一次。如果已設定的金鑰無法載入（例如檔案是空的），節點就不會啟動。若要變更金鑰，請更新 OpenSearch keystore 並重新啟動節點。

#### 在 keystore 檔案中提供金鑰
**3.10 版導入**
{: .label .label-purple }

在每個節點上將每個金鑰加入 keystore 檔案。在 `opensearch.yml` 中設定 keystore 位置。將保護 keystore 的密碼儲存在 [OpenSearch keystore]({{site.url}}{{site.baseurl}}/security/configuration/opensearch-keystore/) 中。每個節點上的金鑰必須相同。某個節點核發的權杖必須能由其他每個節點驗證。

每個金鑰都可使用下列設定。每個設定名稱都以 `plugins.security.on_behalf_of.<key>.` 開頭，其中 `<key>` 為 `signing_key` 或 `encryption_key`，例如 `plugins.security.on_behalf_of.signing_key.keystore_filepath`。

設定 | 說明
:--- | :---
`keystore_filepath` | keystore 檔案的路徑。相對路徑會相對於 `config` 目錄解析。必要。
`keystore_type` | keystore 類型，`PKCS12` 或 `BCFKS`。選用。若未設定，則會從檔案偵測類型。
`keystore_alias` | keystore 中秘密金鑰項目的別名。必要。
`keystore_password` | keystore 密碼。安全設定：必須儲存在 OpenSearch keystore 中，而不是 `opensearch.yml`。
`keystore_keypassword` | 金鑰項目的密碼。安全設定。選用。若未設定，則使用 `keystore_password`。

金鑰會在節點啟動時載入一次。如果已設定的金鑰無法載入，節點就不會啟動。若要變更金鑰，請更新 keystore 並重新啟動節點。keystore 必須能夠保存秘密金鑰。請使用 `PKCS12` 或 `BCFKS` keystore。在 FIPS 模式中，請使用 `BCFKS`。`JKS` keystore 無法儲存秘密金鑰，且這些金鑰不支援 `PKCS11` 權杖。

下列範例會建立包含這兩個金鑰的 PKCS#12 keystore：

```bash
keytool -genseckey \
  -alias obo-signing \
  -keyalg HmacSHA512 \
  -keysize 512 \
  -storetype PKCS12 \
  -keystore config/keystore.p12 \
  -storepass <password> \
  -keypass <password>

keytool -genseckey \
  -alias obo-enc \
  -keyalg AES \
  -keysize 256 \
  -storetype PKCS12 \
  -keystore config/keystore.p12 \
  -storepass <password> \
  -keypass <password>
```
{% include copy.html %}

在 `opensearch.yml` 中參照 keystore：

```yaml
plugins.security.on_behalf_of.signing_key.keystore_filepath: keystore.p12
plugins.security.on_behalf_of.signing_key.keystore_alias: obo-signing
plugins.security.on_behalf_of.encryption_key.keystore_filepath: keystore.p12
plugins.security.on_behalf_of.encryption_key.keystore_alias: obo-enc
```
{% include copy.html %}

將 keystore 密碼加入 OpenSearch keystore。每個命令都會提示輸入值：

```bash
./bin/opensearch-keystore add plugins.security.on_behalf_of.signing_key.keystore_password
./bin/opensearch-keystore add plugins.security.on_behalf_of.encryption_key.keystore_password
```
{% include copy.html %}

#### 在 config.yml 中提供金鑰

在 `config.dynamic.on_behalf_of` 區段中，以 Base64 編碼字串提供金鑰：

```yaml
config:
  dynamic:
    on_behalf_of:
      enabled: true # Required. Defaults to false.
      signing_key: # Required Base64-encoded signing key.
      encryption_key: # Optional Base64-encoded encryption key.
```
{% include copy.html %}

若要產生 64 位元組的簽署金鑰，請執行下列命令：

```bash
openssl rand -base64 64
```
{% include copy.html %}

若要產生 32 位元組的加密金鑰，請執行下列命令：

```bash
openssl rand -base64 32
```
{% include copy.html %}

使用 `securityadmin.sh -cd <configuration directory>` 命令套用組態後，金鑰會儲存在安全性系統索引中，並由叢集中的所有節點使用。

#### 滾動升級

自 OpenSearch 3.10 起，`encrypted_roles` 宣告會使用 AES-256-GCM 加密。較早版本使用 AES 的 ECB 模式。從較早版本進行滾動升級期間，OBO 權杖在雙向皆仍有效：

- 若叢集中至少有一個節點執行較早版本，已升級的節點會繼續以先前格式簽發權杖，讓每個節點都能讀取。
- 已升級的節點可讀取兩種格式。在最後一個執行較早版本的節點離開叢集後，先前格式的權杖會在一個最長權杖存續時間（10 分鐘）內被接受。
- 所有節點升級完成後，新權杖會使用 AES-256-GCM。不需要重新啟動或變更組態。

在 FIPS 模式下，已升級的節點絕不會以先前格式簽發權杖，因為 AES 的 ECB 模式未獲核准用於加密資料。在所有節點完成升級之前，執行較早版本的節點會拒絕已升級節點所簽發的權杖。執行較早版本的節點所簽發的權杖在所有節點上仍有效。若要避免升級期間權杖遭到拒絕，請從執行較早版本的節點請求 OBO 權杖，或僅將包含已升級節點所簽發權杖的請求傳送至已升級的節點。
{: .important}

已升級的節點會使用 `security.internal.obo_roles_aes_gcm` 節點屬性互相識別，Security 外掛程式會自動設定此屬性。請勿在 `opensearch.yml` 中設定 `node.attr.security.internal.obo_roles_aes_gcm`。已設定此屬性的節點不會啟動。
{: .note}

### 權杖結構

OBO 權杖的承載內容必須包含 JWT 的所有標準組態，以及角色宣告。缺少其中任何宣告都會產生格式錯誤的權杖，且不符合驗證所需的標準。

OBO 權杖包含下列宣告：
* 簽發者（`iss`）：OpenSearch 叢集識別碼
	* 將簽發者驗證納入安全性控制措施至關重要。此策略具有前瞻性，特別是在潛在的多租用戶情境（例如 OpenSearch Serverless）中，每個簽發者可能關聯不同的密碼編譯金鑰。藉由檢查簽發者的值，每個 OBO 權杖都會限制在其關聯的簽發者。
* 簽發時間（`iat`）：簽發此權杖的目前時間
	* 用作到期時間的參考。
* 生效時間（`nbf`）：權杖最早可以使用的時間點
	* 由於 OBO 權杖是為即時使用而設計，其 `nbf` 應與簽發時間（`iat`）一致，表示權杖建立的時刻。
* 到期時間（`exp`）：到期時間
	* 每個 OBO 權杖都包含到期機制，並在收到時加以驗證。權杖一經簽發便無法撤銷，只會在到期時失效。此外，擴充功能產生 OBO 權杖會受動態設定約束。此功能可在特定條件下防止簽發未來的權杖，藉此保護系統。
	* 預設組態將 OBO 權杖的到期時間設為 300 秒。由於不同情境可能需要不同的權杖有效期間，OpenSearch 讓使用者可以自訂此到期時間。權杖可設定的最長期間為 600 秒。
	* 就 OBO 權杖目前的設計而言，權杖撤銷目前並非關注事項，因為其預期用途是即時使用且存續時間短暫。不過，若未來調整需要延長此權杖的存續時間，將會加入權杖撤銷。採用此策略是為了改進並鞏固與 OBO 權杖使用相關的安全性措施。
* 主體（`sub`）：使用者識別碼
	* 與此 OBO 權杖關聯的使用者名稱。
* 對象（`aud`）：擴充功能的唯一識別碼
	* 在擴充功能使用案例中，`aud` 欄位是對代表目標服務之特定擴充功能的參照。
	* 在 REST API 使用案例中，API 參數 service 可讓您使用此權杖指定一或多個目標服務。預設值設為 `self-issued`。
* 角色：安全性權限評估
	* 當已設定 `encryption_key` 時，對應角色會在權杖承載內容中加密：
		* 加密的對應角色（`encrypted_roles`），使用 AES-256-GCM 加密
	* 當未設定 `encryption_key` 時，對應角色會以純文字儲存：
		* 對應角色（`roles`）

新簽發的 OBO 權杖不包含後端角色。Security 外掛程式會處理加密與解密程序。此做法可確保使用者資訊受到保護，即使跨越 OpenSearch 與任何第三方服務之間的信任邊界亦然。

### API 端點

使用 `POST /_plugins/_security/api/obo/token` 端點建立短效、自行簽發的 OBO 權杖，以代表使用者執行動作。此端點在 OpenSearch 3.6 及更新版本中提供。

舊版 `POST /_plugins/_security/api/generateonbehalfoftoken` 端點仍受支援以維持相容性，但已棄用。新的整合請使用 `/obo/token`。

若要存取此 API 端點，請求本文應包含三個參數：

* `description`：此參數讓使用者說明請求此權杖的目的，以提供清楚與透明的資訊。
* `service`（選用）：此參數對應至 OBO 權杖的對象宣告。使用者可指定打算使用此權杖的目標服務。雖然這是選用參數，若未指定，預設值會設為 `self-issued`。
* `durationSeconds`（選用）：此參數讓使用者依預期用途自訂權杖的到期時間。為維持安全性，最長期間上限為 600 秒。若未指定，預設期間設為 300 秒。
以下是為使用者「admin」請求存續時間為 3 分鐘的 OBO 權杖以供測試的範例：

```json
POST /_plugins/_security/api/obo/token
{ 
   "description":"Testing",
   "service":"Testing Service",
   "durationSeconds":"180"
}
```
{% include copy-curl.html security=true %}

### 其他授權限制 

雖然關於 OBO 權杖用法的討論仍在持續，管理某些邊界情況仍然極為重要。即使 OBO 權杖可作為任何 API 存取的有效 Bearer 授權標頭，仍需要某些限制。例如，應禁止使用 OBO 權杖存取用來簽發另一個 OBO 權杖的 API 端點。同樣地，應不允許使用 OBO 權杖存取重設密碼 API 以修改使用者的驗證資訊。這些預防措施是維持系統完整性與安全性所必需的。

詳情請參閱[相關討論](https://github.com/opensearch-project/security/issues/2891)。

### 權限

若要建立 OBO 權杖，您必須擁有 `security:obo/create` 權限。

## 服務帳戶

服務帳戶權杖是 Security 外掛程式支援的第二種驗證權杖形式。 

### 簡介

服務帳戶是新的驗證（authC）／授權（authZ）路徑，擴充功能可在不擔任作用中使用者角色的情況下執行請求。服務帳戶是與每個擴充功能關聯的特殊主體類型，並擁有一組權限。指派給服務帳戶的權限會授權關聯的擴充功能執行任何已對應的操作，而不需要擔任作用中使用者的角色，或將使用者的角色暫存在暫時使用者脈絡中。 

服務帳戶僅允許對與已對應擴充功能關聯的系統索引執行操作。
{: .important}

### 背景

在引入服務帳戶之前，擴充功能無法在不承擔作用中使用者角色的情況下處理請求。系統在處理請求時，會建立一個暫時性的「外掛程式使用者」(Plugin User)。此外掛程式使用者接著會承擔目前已驗證操作者（人類使用者）的所有權限。結果是，此外掛程式使用者雖代表擴充功能行事，卻擁有操作者的全部特權。因此，先前的模型可說是讓擴充功能「冒用操作者身分」。這種冒用身分的做法帶來兩個主要問題：
* 冒用身分會破壞參照完整性，也就是稽核人員難以辨別哪些請求是由擴充功能執行，哪些是由操作者執行。具備參照完整性的系統會在稽核記錄中維護交易紀錄。該紀錄清楚呈現各個主體在特定時間所採取的動作。當擴充功能在代表操作者發出的請求，以及自行送出的請求中都冒用使用者身分時，稽核記錄便缺乏參照完整性。
* 冒用身分也使系統無法將擴充功能的權限縮減至低於其所冒用身分之使用者的權限。當擴充功能承擔作用中主體的角色時，會複製所有角色，其中甚至包含完成其預期動作所不需要的權限。這種做法偏離最小權限原則，也擴大威脅攻擊面。外掛程式使用者每多獲授一項權限，設定錯誤或惡意擴充功能可能造成的影響就隨之增加。

### 效益

服務帳戶透過定義自主運作的擴充功能所執行的獨立狀態，解決「背景」一節所述的問題。服務帳戶引入一個不同的狀態，讓擴充功能在代表自己送出請求時於該狀態中執行，藉此維持參照完整性。 
稽核記錄接著可以記錄擴充功能是自行執行（它會對服務帳戶進行 authC/authZ 呼叫），還是代表操作者執行動作並因此使用 OBO 權杖。

同樣地，服務帳戶將擴充功能所承擔的角色，與操作者或一般硬編碼使用者（例如 `internal_users.yml` 檔案中的使用者）的角色分開，以處理威脅暴露的疑慮。 
服務帳戶不會承擔操作者的角色，而是擁有列在服務帳戶中的自身特權。因此，與服務帳戶相關聯的角色可以盡可能嚴格，以符合最小權限原則。為避免提供擴充功能權限過大的服務帳戶，擴充功能作者應充分了解其擴充功能希望執行哪些類型的操作。

### API 端點

如名稱所示，布林值旗標 `service` 表示指定的內部使用者帳戶是否為服務帳戶。若帳戶不是服務帳戶，則任何為該帳戶產生關聯授權權杖的嘗試都會失敗。同樣地，`enabled` 欄位決定擴充功能何時可以使用服務帳戶來執行操作。若服務帳戶不是 `enabled`，擷取其授權權杖的嘗試會被封鎖，且服務帳戶將無法使用先前簽發的授權權杖，代表自己執行請求。
以下範例說明如何為您的服務或擴充功能建立具有 `ALL PERMISSIONS` 的服務帳戶。
```json
PUT /_plugins/_security/api/internalusers/admin_service
{
 "opendistro_security_roles": ["all_access"],
 "backend_roles": [],
 "attributes": {
  "enabled": "true",
  "service": "true"
 }
}
```
{% include copy-curl.html security=true %}
 
## 處理 OBO 與服務帳戶請求
雖然 OBO 權杖處理與服務帳戶可視為各自獨立的功能，但兩者搭配時才能實現最顯著的效益。具體而言，OpenSearch 會公開一個用戶端，用來連線至 OpenSearch 叢集，並讓外掛程式能夠執行請求。 
有了 OBO 權杖與服務帳戶，此用戶端現在可以用來處理同時使用這兩項功能的請求。當用戶端發出的請求需要擴充功能使用 OBO 權杖時，處理該請求的第一步是將請求轉送至 Security 外掛程式。在 Security 外掛程式中，系統會依據作用中使用者對請求進行驗證與授權。若作用中使用者獲得許可，請求會回到 OpenSearch 的核心程式碼庫，並在該處建立一項請求，以作用中使用者的身分為目標擴充功能建立 OBO 權杖。這項產生 OBO 權杖的請求接著由 _`IdentityPlugin`_ 實作處理。在標準情況中，這就是 Security 外掛程式，因此請求會回到 Security 外掛程式對 `TokenManager` 介面的實作，並為該請求產生新的 OBO 權杖。 
產生權杖之後，Security 外掛程式會將帶有 OBO 權杖的請求轉送給擴充功能。此時，擴充功能可以使用該權杖呼叫 OpenSearch 的 REST 方法。系統接著會評估與權杖相關聯的權限，以對請求進行授權。若權杖傳達該操作所需的權限，就會執行動作，並將回應傳回擴充功能。擴充功能處理 OpenSearch 的回應後，會將自己對回應的處理結果轉送給用戶端。若 OBO 權杖不具備啟動目標動作所需的權限，則會向擴充功能傳回禁止回應。

代表自己行事的擴充功能也會使用 OpenSearch 所公開的用戶端。當擴充功能首次在 OpenSearch 中初始化時，會觸發 `IdentityPlugin`，為它建立新的服務帳戶，並提供關聯的服務帳戶權杖。在預設組態中，Security 外掛程式就是 `IdentityPlugin`，並負責處理這些程序。 
OpenSearch 收到服務帳戶權杖後，會將該權杖轉送給關聯的擴充功能。擴充功能收到權杖後，用戶端使用與該擴充功能相關聯之服務帳戶的請求即可運作。在這些情況中，擴充功能會接收來自用戶端的請求，然後將請求連同服務帳戶權杖一併轉送至 OpenSearch。OpenSearch 再將這些封包轉交給 Security 外掛程式，由該外掛程式剖析權杖，並在 `InternalAuthenticationBackend` 中將此請求視為使用「Basic Authentication」的傳統請求。

在 OBO 與服務帳戶權杖請求流程中，`IdentityPlugin` 都會使用 `IdentityPlugin` 的 `TokenManager` 介面來處理權杖的發放與處理。此介面由 Security 外掛程式實作為 `IdentityPlugin`，並包含簽發 OBO 權杖或服務帳戶權杖的邏輯。


