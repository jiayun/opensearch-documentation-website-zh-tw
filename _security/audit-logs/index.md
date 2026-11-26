---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "稽核記錄檔"
nav_order: 125
has_children: true
has_toc: false
redirect_from:
  - /security-plugin/audit-logs/index/
  - /security/audit-logs/
---

# 稽核記錄檔

---

<details markdown="block">
<summary>
    目錄
</summary>
{: .text-delta }
- 目錄
{:toc}
</details>

---

稽核記錄檔可讓您追蹤對 OpenSearch 叢集的存取，適用於法規遵循，或在發生安全性入侵之後使用。您可以設定要記錄的類別、記錄訊息的詳細程度，以及記錄檔的儲存位置。

OpenSearch 支援兩種稽核記錄模式。下表說明每種模式及其設定方式。

模式 | 需求 | 組態
:--- | :--- | :---
標準（預設） | 已啟用精細存取控制 (FGAC) 的 Security 外掛程式。 | 安全性索引中的 `audit.yml` 檔案與 REST API。
獨立 | 不使用 FGAC。以僅 SSL 模式 (`plugins.security.ssl_only: true`) 執行，或在停用安全性的情況下 (`plugins.security.disabled: true`) 執行。 | `opensearch.yml` 與動態叢集設定。

如需獨立模式的詳細資訊，請參閱[獨立稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/standalone/)。

## 啟用稽核記錄（標準模式）

稽核記錄預設為停用。若要啟用稽核記錄：

1. 在每個節點的 `opensearch.yml` 中加入下列這一行：

   ```yml
   plugins.security.audit.type: internal_opensearch
   ```
   {% include copy.html %}

   此設定會將稽核記錄檔儲存在目前的叢集上。如需其他儲存選項，請參閱[稽核記錄檔儲存類型]({{site.url}}{{site.baseurl}}/security/audit-logs/storage-types/)。

2. 重新啟動每個節點。

稽核記錄需要兩項設定：`opensearch.yml` 中的儲存類型 (`plugins.security.audit.type`)，以及 `audit.yml` 中的 `config.enabled: true`。Security 外掛程式提供的 `audit.yml` 檔案預設會將 `config.enabled` 設為 `true`，因此在新叢集中，稽核記錄看起來可能已啟用。在您指定儲存類型之前，Security 外掛程式無法為稽核記錄檔建立儲存端點，因此不會記錄任何事件，並在啟動時記錄警告，指出沒有可用的預設儲存空間。
{: .note}

完成此初始設定後，您可以使用 OpenSearch Dashboards 管理稽核記錄類別與其他設定。在 OpenSearch Dashboards 中，選取 **Security**，然後選取 **Audit logs**。您也可以在 `audit.yml` 與 `opensearch.yml` 檔案中指定稽核記錄的設定（使用哪個檔案取決於該設定---請參閱[稽核記錄設定](#audit-log-settings)）。您也可以使用 [稽核記錄 API]({{site.url}}{{site.baseurl}}/security/api/audit/) 來管理與更新設定。


## 追蹤的事件

稽核記錄以兩種方式記錄事件：HTTP 請求 (REST) 與傳輸層。下表說明所追蹤的事件，以及這些事件是否記錄於 REST 或傳輸層。

事件 | 記錄於 REST | 記錄於傳輸層 | 說明
:--- | :--- | :--- | :---
`FAILED_LOGIN` | 是 | 否 | 無法驗證請求的認證資訊，最可能是因為使用者不存在或密碼不正確。
`AUTHENTICATED` | 是 | 否 | 使用者已成功通過驗證。預設為停用。
`MISSING_PRIVILEGES` | 是 | 是 | 使用者沒有提出該請求所需的權限。
`GRANTED_PRIVILEGES` | 是 | 是 | 使用者已成功向 OpenSearch 提出請求。預設為停用。
`SSL_EXCEPTION` | 是 | 是 | 曾嘗試在沒有有效 SSL/TLS 憑證的情況下存取 OpenSearch。
`OPENDISTRO_SECURITY_INDEX_ATTEMPT` | 否 | 是 | 曾嘗試在沒有必要權限或 TLS 管理員憑證的情況下，修改 Security 外掛程式的內部使用者與權限索引。
`BAD_HEADERS` | 是 | 否 | 曾嘗試使用 Security 外掛程式的內部標頭，偽造對 OpenSearch 的請求。
`INDEX_EVENT` | 否 | 是 | 索引管理動作 (`indices:admin/*`) 的請求已獲准，例如建立索引或更新對應。
`CLUSTER_SETTINGS_CHANGED` | 否 | 是 | 永久性或暫時性叢集設定已變更。預設為停用。
`INDEX_SETTINGS_CHANGED` | 否 | 是 | 索引設定已變更。預設為停用。
`REQUEST_AUDIT` | 是 | 是 | 已接收並處理 REST 請求。僅在[獨立稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/standalone/) 模式中產生。如需抑制此事件的詳細資訊，請參閱[抑制 `REQUEST_AUDIT` 事件](#request-audit-suppression)。
`TRANSPORT_AUDIT` | 否 | 是 | 節點已接收傳輸層請求。僅在[獨立稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/standalone/) 模式中產生。
`RESOURCE_ACCESS_GRANTED` | 否 | 是 | 已授予對共用資源的存取權。預設為停用。
`RESOURCE_ACCESS_DENIED` | 否 | 是 | 已拒絕對共用資源的存取。預設為停用。
`RESOURCE_SHARING_CHANGED` | 否 | 是 | 資源共用組態已變更。預設為停用。

`COMPLIANCE_DOC_READ`、`COMPLIANCE_DOC_WRITE`、`COMPLIANCE_INTERNAL_CONFIG_READ`、`COMPLIANCE_INTERNAL_CONFIG_WRITE` 與 `COMPLIANCE_EXTERNAL_CONFIG` 類別並未繫結至 REST 或傳輸層，而是由法規遵循設定所控制。`API_TOKEN_WRITE` 類別會記錄 [API 金鑰]({{site.url}}{{site.baseurl}}/security/access-control/api-keys/) 的建立與撤銷。

<p id="request-audit-suppression"></p>

`REQUEST_AUDIT` 源自 REST 請求 (`audit_request_origin: REST`)，但事件本身是以 `audit_request_layer: TRANSPORT` 記錄。因此，`disabled_categories`、`disabled_transport_categories` 或 `disabled_rest_categories` 中的任一項都可以抑制此事件---將 `REQUEST_AUDIT` 加入其中任一設定，即可抑制此事件。
{: .note}

## 稽核記錄設定

下列預設記錄設定適用於大多數使用案例。不過，您可以變更設定以節省儲存空間，或依實際需求調整資訊。視設定而定，您可以在 `audit.yml` 檔案或 `opensearch.yml` 檔案中進行設定，如下列各節所述。


## audit.yml 中的設定

下列設定儲存在 `audit.yml` 檔案中。


### 排除類別

若要同時在 REST 與傳輸層排除類別，請在 `disabled_categories` 設定中列出這些類別：

```yml
config:
  audit:
    disabled_categories:
      - AUTHENTICATED
      - GRANTED_PRIVILEGES
```
{% include copy.html %}

Security 外掛程式提供的 `audit.yml` 檔案會停用 `AUTHENTICATED`、`GRANTED_PRIVILEGES`、`CLUSTER_SETTINGS_CHANGED` 與 `INDEX_SETTINGS_CHANGED` 類別。您所設定的清單會取代此清單。例如，上述組態會啟用 `CLUSTER_SETTINGS_CHANGED` 與 `INDEX_SETTINGS_CHANGED` 類別。

若要記錄所有類別的事件，請使用 `NONE`：

```yml
config:
  audit:
    disabled_categories: [NONE]
```
{% include copy.html %}

特定層級的設定 `disabled_rest_categories` 與 `disabled_transport_categories` 已棄用。請改用統一的 `disabled_categories` 設定。
{: .warning}

當 `disabled_categories` 與 `disabled_rest_categories` 或 `disabled_transport_categories` 一併設定時，若某個類別出現在統一設定或特定層級設定的其中之一，該類別就會在指定層級上停用。

當 `disabled_categories` 與特定層級設定一併設定時，系統會記錄棄用警告，並建議僅遷移至 `disabled_categories`。

例如，下列組態會在兩個層級上停用 `AUTHENTICATED`（使用 `disabled_categories`），且僅在 REST 層停用 `SSL_EXCEPTION`：

```yml
config:
  audit:
    disabled_categories:
      - AUTHENTICATED
    disabled_rest_categories:
      - SSL_EXCEPTION
```
{% include copy.html %}


### 停用 REST 或傳輸層

Security 外掛程式預設會同時在 REST 與傳輸層記錄事件。您可以停用其中任一類型：

```yml
config:
  audit:
    enable_rest: false
    enable_transport: false
```
{% include copy.html %}

### 停用請求本文記錄

Security 外掛程式預設會在 REST 與傳輸層都納入請求本文（若有）。如果您不想要或不需要請求本文，可以將它停用：

```yml
config:
  audit:
    log_request_body: false
```
{% include copy.html %}

### 記錄索引名稱

Security 外掛程式預設會記錄請求所影響的所有索引。因為索引名稱可以是別名，而且可能包含萬用字元或日期模式，Security 外掛程式會記錄使用者提交的索引名稱*以及*它所解析成的實際索引名稱。

例如，如果您使用別名或萬用字元，稽核事件可能如下所示：

```json
audit_trace_indices: [
  "human*"
],
audit_trace_resolved_indices: [
  "humanresources"
]
```
{% include copy.html %}

您可以設定下列項目來停用此功能：

```yml
config:
  audit:
    resolve_indices: false
```
{% include copy.html %}

只有在 `config.audit.log_request_body` 也設為 `false` 時，才會停用此功能。
{: .note }


### 設定大量請求處理

大量請求可以包含許多編製索引作業。Security 外掛程式預設只記錄單一大量請求，而不記錄每個個別作業。

您可以設定 Security 外掛程式，將每個編製索引作業記錄為個別事件：

```yml
config:
  audit:
    resolve_bulk_requests: true
```
{% include copy.html %}

這項變更可能在稽核記錄檔中產生極大量的事件，因此如果您經常使用 `_bulk` API，我們不建議啟用此設定。


### 排除請求

若要排除特定請求而不加以記錄，請設定傳輸請求的動作、HTTP 請求路徑 (REST)，或兩者都設定：

```yml
config:
  audit:
    ignore_requests: ["indices:data/read/*", "SearchRequest"]
```
{% include copy.html %}

### 排除使用者

Security 外掛程式預設會記錄所有使用者的事件，但會排除內部 OpenSearch Dashboards 伺服器使用者 `kibanaserver`。您可以排除其他使用者：

```yml
config:
  audit:
    ignore_users:
      - kibanaserver
      - admin
```
{% include copy.html %}

如果應記錄所有使用者的請求，請使用 `NONE`：

```yml
config:
  audit:
    ignore_users: [NONE]
```
{% include copy.html %}


### 排除標頭

Security 外掛程式預設會從記錄中排除 `Authorization` 標頭。這由下列設定控制：

```yml
config:
  audit:
    exclude_sensitive_headers: true
```
{% include copy.html %}

其他標頭（包括 `Cookie`）都會加以記錄。若要排除其他標頭，請在 `ignore_headers` 設定中列出它們。標頭名稱比對會區分大小寫，而記錄中標頭名稱的大小寫取決於請求：HTTP/2 標頭名稱為小寫，HTTP/1.1 標頭名稱則保留用戶端傳送時的大小寫。若要比對標頭名稱而不論大小寫，請使用以斜線括住的規則運算式：

```yml
config:
  audit:
    ignore_headers: ["/(?i)cookie/"]
```
{% include copy.html %}


## opensearch.yml 中的設定

下列設定儲存在 `opensearch.yml` 檔案中。它們在執行階段如何套用，取決於稽核記錄模式：

- 在獨立模式（僅 SSL 或已停用安全性）中，大多數稽核篩選與合規設定都可以在執行階段使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 變更，而不必重新啟動節點。這些設定包括 `log_request_body`、`resolve_indices`、`disabled_categories`、`enable_rest`、`enable_transport`、`ignore_users` 與 `ignore_requests`。

- 在啟用 FGAC 的標準模式中，稽核組態儲存在 `audit.yml`，對應的 `plugins.security.audit.config.*` 與 `plugins.security.audit.compliance.*` 叢集設定不會更新它。`PUT _cluster/settings` 請求可以成功，而不會變更稽核組態。`body_logging_exclusions` 設定是例外：在 FGAC 模式中，您可以使用 Cluster Settings API 更新它。

有些稽核設定是靜態的，需要重新啟動節點：`action_groups.<NAME>`、`log4j.enable_mdc_routing`、`config.index`、執行緒集區設定，以及接收器 (sink) 連線設定。

啟用 FGAC 時，更新動態稽核設定需要 `plugins.security.restapi.roles_enabled` 中列出的角色。此限制在僅 SSL 或已停用安全性的模式中不會強制執行。不必具備提高權限的角色，即可更新 `body_logging_exclusions` 設定。

下表說明呼叫端在各模式中可以使用 `GET _cluster/settings` 讀取的稽核設定。

模式 | 設定回應中可見的稽核設定
:--- | :---
獨立、僅 SSL | 任何呼叫端都可以讀取非祕密的動態稽核組態（`plugins.security.audit.config.*` 與 `plugins.security.audit.compliance.*`）。含有認證資訊的接收器設定仍會保持隱藏。
獨立、已停用安全性 | 不會篩選任何 `plugins.security.audit.*` 設定，因此接收器認證資訊與 PEM 內容可能會顯示。
FGAC | 會針對所有呼叫端篩選整個 `plugins.security.audit.*` 子樹。此篩選並非以角色為依據。

`plugins.security.audit.enabled` 執行階段開關只適用於獨立稽核記錄。請參閱 [獨立稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/standalone/) 以取得操作說明。
{: .note}

### 在 `opensearch.yml` 中排除類別

您可以使用 `plugins.security.audit.config` 前綴，在 `opensearch.yml` 中設定停用的類別。這對非 FGAC 模式（僅 SSL 或已停用安全性）很有用，因為在這些模式中無法使用 `audit.yml` 安全性索引：

```yml
plugins.security.audit.config.disabled_categories:
  - AUTHENTICATED
  - GRANTED_PRIVILEGES
```
{% include copy.html %}

層級專用設定 `disabled_rest_categories` 與 `disabled_transport_categories` 已棄用。請改用統一的 `disabled_categories` 設定。
{: .warning}

層級專用設定仍然可用：

```yml
plugins.security.audit.config.disabled_rest_categories:
  - AUTHENTICATED
  - GRANTED_PRIVILEGES
plugins.security.audit.config.disabled_transport_categories:
  - AUTHENTICATED
  - GRANTED_PRIVILEGES
```
{% include copy.html %}

當同時設定 `disabled_categories` 與層級專用設定時，只要某個類別出現在任一設定中，就會在指定層級停用該類別。系統也會記錄棄用警告，建議您只使用 `disabled_categories`。

`disabled_categories` 設定只會抑制 REST 與傳輸類別。它們不會影響 `COMPLIANCE_*` 類別；這些類別僅由合規設定控管（`compliance.enabled`、受監視的索引與欄位，以及合規略過使用者設定）。
{: .note}

### Log4j MDC 路由

使用 `log4j` 稽核接收器時，請啟用對應診斷脈絡（Mapped Diagnostic Context，MDC）路由，讓 Log4j 依據事件屬性將稽核事件路由至不同的附加器 (appender)：

```yml
plugins.security.audit.config.log4j.enable_mdc_routing: true
```
{% include copy.html %}

啟用後，每個稽核事件都會設定下列 MDC 鍵：

- `audit_category` --- 稽核事件類別（例如 `REQUEST_AUDIT` 或 `GRANTED_PRIVILEGES`）
- `audit_action` --- 動作名稱
- `audit_user` --- 有效使用者
- `audit_request_type` --- 請求類型

請在 `log4j2.properties` 中使用 Log4j 路由附加器，依類別、使用者或任何其他 MDC 鍵分割稽核記錄檔。

這是靜態設定，需要重新啟動節點。
{: .note}


### 設定稽核記錄索引名稱

依預設，Security 外掛程式會將稽核事件儲存在名稱為 `security-auditlog-YYYY.MM.dd` 的每日輪替索引中：

```yml
plugins.security.audit.config.index: myauditlogindex
```
{% include copy.html %}

請在索引名稱中使用日期模式，以設定每日、每週或每月輪替索引：

```yml
plugins.security.audit.config.index: "'auditlog-'YYYY.MM.dd"
```
{% include copy.html %}

關於日期模式格式的參考資料，請參閱 [Joda DateTimeFormat 文件](https://www.joda.org/joda-time/apidocs/org/joda/time/format/DateTimeFormat.html)。


### （進階）調整執行緒集區

Security 外掛程式會以非同步方式記錄事件，以盡量降低對叢集的效能影響。此外掛程式使用固定的執行緒集區來記錄事件：

```yml
plugins.security.audit.threadpool.size: <integer>
```
{% include copy.html %}

執行緒集區大小的預設值為 `10`，且該值必須大於 `0`。若要設定佇列長度上限（預設為 `100000`），請使用下列設定：

```yml
plugins.security.audit.threadpool.max_queue_len: 100000
```
{% include copy.html %}

## 本文記錄排除項目

請使用 `opensearch.yml` 中的 `body_logging_exclusions` 設定，針對特定動作或 REST 路徑抑制請求本文，同時繼續記錄所有其他請求的本文。請只在 `opensearch.yml` 中，或使用 Cluster Settings API，設定 `body_logging_exclusions` 及其所參考的動作群組。`audit.yml` 檔案與 Audit API 接受 `body_logging_exclusions` 與 `action_groups` 欄位，但 Security 外掛程式一律以節點層級設定取代它們，因此不會生效。`log_request_body` 設定會套用至每個請求，因此無法選擇性地排除大量匯入這類高流量作業。

所有展開的動作群組模式與原始排除模式會組成單一合併的萬用字元比對器。對於每個稽核層，系統會以此比對器測試下表所述的對應識別碼。找到相符項目時，稽核事件會省略請求本文欄位。其他欄位（例如使用者、IP 位址、索引與時間戳記）都會保留。

識別碼 | 說明 | 比對對象
:--- | :--- | :---
傳輸動作 | 內部動作名稱（例如 `indices:data/write/bulk[s][p]`）。 | 傳輸層稽核事件。
REST 路徑 | HTTP 請求路徑（例如 `/_bulk`）。REST 路徑一律以 `/` 開頭。 | REST 層稽核事件。

這兩個識別碼都支援使用 `*` 的萬用字元模式（例如 `indices:data/write/bulk*` 會符合 `indices:data/write/bulk[s][p]`）。

### 設定動作群組

動作群組是在 `opensearch.yml` 中以靜態方式定義、具名的動作模式、REST 路徑或兩者的集合。群組名稱由您決定，請使用對您的作業有意義的任何名稱：

```yml
plugins.security.audit.config.action_groups.BULK: "indices:data/write/bulk*,/_bulk"
plugins.security.audit.config.action_groups.SEARCH: "indices:data/read/search*,/_search"
plugins.security.audit.config.action_groups.INDEX_ADMIN: "indices:admin/*"
```
{% include copy.html %}

每個動作群組會將名稱對應到以逗號分隔的字面或萬用字元模式清單，例如 `indices:data/write/bulk*`、`/_bulk` 或 `indices:data/write/*`。所有模式都使用相同的比對器；`:`、`/` 與 `*` 這類字元不會把模式指派給特定稽核層。

動作群組屬於靜態設定，變更時必須重新啟動節點。群組名稱本身區分大小寫。

### 設定本文記錄排除項目

`body_logging_exclusions` 設定會參考動作群組名稱或原始模式。若要設定初始排除項目，請在 `opensearch.yml` 中設定此設定：

```yml
plugins.security.audit.config.body_logging_exclusions:
  - BULK
```
{% include copy.html %}

此設定為動態，因此您也可以在執行階段更新排除項目，而無須重新啟動叢集：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.security.audit.config.body_logging_exclusions": ["BULK", "SEARCH"]
  }
}
```
{% include copy.html %}

清單中的每個項目會依下列方式處理：

1. 若項目符合已定義的動作群組名稱，會展開該群組的模式。
2. 若不符合任何群組名稱，該項目會視為原始模式（字面或萬用字元）。

對於不符合已定義群組名稱的項目，若該項目不含 `:`、不以 `/` 開頭，且不含 `*`，系統會記錄警告，因為它不太可能符合動作或 REST 路徑。請注意，此檢查只尋找開頭的 `/`，而不是項目中任意位置的 `/`：像 `_bulk/items` 這類項目含有 `/`，但並非以此開頭，因此仍會對其記錄警告。此檢查只決定是否記錄警告；該項目仍會納入合併的比對器。

### 大量請求

設定 `resolve_bulk_requests: true` 時（記錄個別的大量子項目），排除檢查會使用父層大量動作字串。因此，排除 `BULK` 群組會抑制該大量請求中每個子項目（編製索引、更新與刪除）的本文。您無法在同一筆大量請求中保留編製索引項目的本文，同時捨棄刪除項目的本文。

### 與 `log_request_body` 的互動

本文記錄排除僅在 `log_request_body` 為 `true` 時適用。若 `log_request_body` 為 `false`，則無論排除組態為何，都不會記錄任何本文。

### 組態範例

下列組態會定義三個動作群組，並排除大量請求的請求本文：

```yml
# opensearch.yml

# Define action groups (static, requires restart)
plugins.security.audit.config.action_groups.BULK: "indices:data/write/bulk*,/_bulk"
plugins.security.audit.config.action_groups.SEARCH: "indices:data/read/search*,/_search"
plugins.security.audit.config.action_groups.MONITORING: "cluster:monitor/*,indices:monitor/*"

# Initial exclusions (can be updated at runtime using _cluster/settings)
plugins.security.audit.config.body_logging_exclusions:
  - BULK
```
{% include copy.html %}

下表說明使用此組態時，各請求類型是否會記錄請求本文。

請求類型 | 是否記錄請求本文
:--- | :---
大量寫入 | 否，因為已排除 `BULK` 群組。
搜尋 | 是。
建立索引 | 是。
監視 | 是，除非您將 `MONITORING` 加入排除項目。

若要在執行階段新增搜尋排除項目，請傳送下列請求：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.security.audit.config.body_logging_exclusions": ["BULK", "SEARCH"]
  }
}
```
{% include copy.html %}

若要清除所有排除項目（恢復記錄所有本文）：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.security.audit.config.body_logging_exclusions": []
  }
}
```
{% include copy.html %}

## 停用稽核記錄

若要在稽核記錄啟用後將其停用，請從 `opensearch.yml` 移除 `plugins.security.audit.type: internal_opensearch` 設定，或在 OpenSearch Dashboards 中取消勾選 **Enable audit logging** 核取方塊。使用 Cluster Settings API 設定的 `plugins.security.audit.enabled` 執行階段切換開關僅適用於獨立稽核記錄；操作說明請參閱[獨立稽核記錄]({{site.url}}{{site.baseurl}}/security/audit-logs/standalone/)。

## 稽核使用者帳戶操作

若要在安全性索引發生變更時啟用稽核記錄，例如角色對應的變更，以及角色的建立或刪除，請在稽核記錄組態的 `compliance:` 部分使用下列設定，如以下範例所示：

```yaml
_meta:
  type: "audit"
  config_version: 2

config:
  # enable/disable audit logging
  enabled: true

  ...


  compliance:
    # enable/disable compliance
    enabled: true

    # Log updates to internal security changes
    internal_config: true

    # Log only metadata of the document for write events
    write_metadata_only: false

    # Log only diffs for document updates
    write_log_diffs: true

    # List of indices to watch for write events. Wildcard patterns are supported
    # write_watched_indices: ["twitter", "logs-*"]
    write_watched_indices: [".opendistro_security"]
```
{% include copy.html %}
