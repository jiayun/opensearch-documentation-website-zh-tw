---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "權限"
parent: Access control
nav_order: 75
redirect_from:
  - /security-plugin/access-control/permissions/
---

# 安全性權限

Security 外掛程式中的每項權限，都會控制對 OpenSearch 叢集所能執行之某項動作的存取，例如將文件編製索引或檢查叢集健康狀態。

大多數權限的名稱即可說明其用途。例如，`cluster:admin/ingest/pipeline/get` 可讓您擷取資料匯入管線的相關資訊。 _在許多情況下_，一項權限會對應到特定的 REST API 操作，例如 `GET _ingest/pipeline`。

儘管存在此對應關係，權限並 **不** 會直接對應到 REST API 操作。諸如 `POST _bulk` 與 `GET _msearch` 這類操作，可以在單一請求中存取許多索引並執行許多動作。即使是像 `GET _cat/nodes` 這樣簡單的請求，也會執行數個動作，才能產生回應。

簡而言之，只控制對 REST API 的存取並不足夠。Security 外掛程式控制的是對底層 OpenSearch 動作的存取。

例如，請看下列 `_bulk` 請求：

```json
POST _bulk
{ "delete": { "_index": "test-index", "_id": "tt2229499" } }
{ "index": { "_index": "test-index", "_id": "tt1979320" } }
{ "title": "Rush", "year": 2013 }
{ "create": { "_index": "test-index", "_id": "tt1392214" } }
{ "title": "Prisoners", "year": 2013 }
{ "update": { "_index": "test-index", "_id": "tt0816711" } }
{ "doc" : { "title": "World War Z" } }

```

若要讓此請求成功，您必須擁有 `indices:data/write/bulk` 叢集權限，以及針對 `test-index` 的下列索引權限：

- `indices:data/write/bulk*`
- `indices:data/write/delete`
- `indices:data/write/index`
- `indices:data/write/update`

如果文件包含索引對應中尚不存在的欄位，您也需要 `indices:admin/mapping/put` 索引權限。

這些權限也允許您新增、更新或刪除個別文件（例如 `PUT test-index/_doc/tt0816711`），因為它們控管的是將文件編製索引與刪除文件等底層 OpenSearch 動作，而不是特定的 API 路徑與 HTTP 方法。


## 測試權限

如果您希望使用者只擁有執行某項功能所必需的絕對最少權限集合---亦即[最小權限原則](https://en.wikipedia.org/wiki/Principle_of_least_privilege)---最好的做法是以新的測試使用者身分，向您的叢集傳送具代表性的請求。若發生權限錯誤，Security 外掛程式會非常明確地指出缺少哪些權限。請看此請求與回應：

```json
GET _cat/shards?v

{
  "error": {
    "root_cause": [{
      "type": "security_exception",
      "reason": "no permissions for [cluster:monitor/shards] and User [name=test-user, backend_roles=[], requestedTenant=null]"
    }]
  },
  "status": 403
}
```

上述請求會執行實際操作來測試權限。若要在不執行該操作的情況下模擬這項檢查，請將 `perform_permission_check` 查詢參數設為 `true`：

```json
PUT /my_index/_doc/1?perform_permission_check=true
{
   "title": "Test Document"
}
```
{% include copy-curl.html security=true %}

回應會指出使用者是否具備足夠權限來執行該操作，並列出任何缺少的特權。此選項特別適合用來安全地測試諸如 `POST`、`PUT` 與 `DELETE` 等操作。

當使用者擁有足夠的權限時，回應會類似於下列內容：

```json
{
   "accessAllowed": true,
   "missingPrivileges": []
}
```

當使用者沒有足夠的權限時，回應會列出缺少的特權：

```json
{
   "accessAllowed": false,
   "missingPrivileges": ["indices:data/write/index"]
}
```

[建立使用者與角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/)，將角色對應到該使用者，並開始使用 cURL、Postman 或任何其他用戶端傳送已簽署的請求。然後在遇到錯誤時，逐步將權限加入該角色。即使您已解決一項權限錯誤，同一個請求仍可能產生新的錯誤；此外掛程式只會傳回它所遇到的第一個錯誤，因此請持續嘗試，直到請求成功。

您通常可以組合使用預設動作群組來達成期望的安全性態勢，而不必使用個別權限。請參閱[預設動作群組]({{site.url}}{{site.baseurl}}/security/access-control/default-action-groups/)，以了解每個群組所授予權限的說明。
{: .tip }


## 系統索引權限

系統索引權限與其他權限不同，其特殊之處在於它們將部分傳統上僅限管理員的存取能力延伸給非管理員使用者。這些權限讓一般使用者能夠修改其被對應到的角色中所指定的任何系統索引。例外是安全性系統索引 `.opendistro_security`，它用於儲存 Security 外掛程式的組態 YAML 檔案，且只有持有管理員憑證的管理員才能存取。

除了標準索引權限之外，您要在 `roles.yml` 組態檔的 `index_permissions` 下指定系統索引權限（請參閱 [roles.yml]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#rolesyml)）。這包含兩個步驟：1) 在 `index_patterns` 區段中加入系統索引，以及 2) 在角色的 `allowed_actions` 區段中指定 `system:admin/system_index`。

`system:admin/system_index` 權限本身不會授予任何操作。請將它與使用者在系統索引上執行之操作所需的索引權限一併授予，例如 `read` 或 `write`。若要在系統索引中編製文件索引或刪除文件，使用者也需要 `indices:data/write/bulk` 叢集權限，因為 OpenSearch 會以大量請求處理這些請求。
{: .note }

例如，讓使用者存取儲存 Alerting 外掛程式組態的系統索引之系統索引權限，是由索引模式 `.opendistro-alerting-config` 定義，其允許的動作則定義為 `system:admin/system_index`。下列角色展示如何設定此系統索引權限以及其他屬性：

```yml
alerting-role:
  reserved: true
  hidden: false
  cluster_permissions:
    - 'cluster:admin/opendistro/alerting/alerts/ack'
    - 'cluster:admin/opendistro/alerting/alerts/get'
  index_permissions:
    - index_patterns:
        - .opendistro-alerting-config
      allowed_actions:
        - 'read'
        - 'system:admin/system_index'
```
{% include copy.html %}

系統索引權限也可以搭配萬用字元，以納入部分系統索引名稱的所有變化。這可能很有用，但應謹慎使用，以免在無意間授予對系統索引的存取權。為角色指定系統索引時，請謹記下列考量：

* 指定系統索引的完整名稱，會將存取權限制在該索引：`.opendistro-alerting-config`。
* 為系統索引指定部分名稱並搭配萬用字元，可提供對所有以該名稱開頭之系統索引的存取權：`.opendistro-anomaly-detector*`。
* 雖然不建議---鑑於此角色定義會授予範圍廣泛的存取權---將 `*` 用於索引模式，並將 `system:admin/system_index` 作為允許的動作，會授予對所有系統索引的存取權。

  只在 `allowed_actions` 下輸入萬用字元 `*`，並不會自動授予對系統索引的存取權。必須明確加入允許的動作 `system:admin/system_index`。
  {: .note }

下列範例展示一個授予所有索引讀取存取權的角色，其中包括除安全性索引以外的所有系統索引：

```yml
index_permissions:
  - index_patterns:
      - '*'
    allowed_actions:
      - 'read'
      - 'system:admin/system_index'
```


### 驗證系統索引存取

您可以使用 [CAT indices]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-indices/) 作業，查看權限組態中任何索引模式所關聯的所有索引，並驗證這些權限是否提供您預期的存取。例如，若要驗證包含以前綴 `.plugins-ml` 開頭之系統索引的權限，請傳送下列請求，以傳回與該前綴相關聯的所有索引：

```json
GET /_cat/indices/.plugins-ml*?v
```
{% include copy-curl.html %}

下列範例回應顯示與索引模式 `.plugins-ml*` 相關聯的系統索引：

```
health status index              uuid                   pri rep docs.count docs.deleted store.size pri.store.size
green  open   .plugins-ml-config WHtErqEaTxmjlecZhclD2A   1   0          1            0      4.8kb          4.8kb
```


### 啟用系統索引權限

擁有 [`restapi:admin/roles`]({{site.url}}{{site.baseurl}}/security/access-control/api/#access-control-for-the-api) 權限的使用者，可以將系統索引權限對應至所有使用者，做法與在 `roles.yml` 檔案中對應叢集或索引權限相同。不過，為了對此權限保留一定程度的控制，`plugins.security.system_indices.permission.enabled` 設定可讓您啟用或停用系統索引權限功能。此設定預設為停用。若要啟用系統索引權限功能，請將 `plugins.security.system_indices.permission.enabled` 設為 `true`。如需此設定的詳細資訊，請參閱[啟用使用者對系統索引的存取]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#enabling-user-access-to-system-indexes)。

請注意，啟用此功能並將系統索引權限對應至一般使用者，會讓這些使用者存取可能包含敏感資訊，以及對叢集健全狀態至關重要之組態的索引。我們也建議在將使用者對應至 `restapi:admin/roles` 時務必謹慎，因為此權限不僅讓使用者能將系統索引權限指派給其他使用者，也能自行指派對任何系統索引的存取權。
{: .warning }

## 叢集權限

這些權限適用於叢集，無法以細粒度方式套用。例如，您若非擁有建立快照（`cluster:admin/snapshot/create`）的權限，就是沒有。因此，叢集權限無法授予使用者只對一組選定索引建立快照，同時阻止該使用者對其他索引建立快照的權限。

後續權限中對 API 文件的交叉參照，僅為了協助理解這些權限。如本節開頭所述，權限通常與 API 相關，但並非直接對應到 API。
{: .note }


### 全叢集索引權限

| **權限** | **說明** |
| :--- | :--- |
| `indices:admin/template/delete` |  [刪除索引範本]({{site.url}}{{site.baseurl}}/api-reference/index-apis/delete-index-template/)的權限。 |
| `indices:admin/template/get` |  [取得索引範本]({{site.url}}{{site.baseurl}}/api-reference/index-apis/get-index-template/)的權限。 |
| `indices:admin/template/put` |  [建立索引範本]({{site.url}}{{site.baseurl}}/api-reference/index-apis/create-index-template/)的權限。 |
| `indices:data/read/scroll` |  捲動讀取資料的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/scroll/clear` | 清除捲動搜尋物件的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/mget` |  在單一請求中執行[多個 GET 作業]({{site.url}}{{site.baseurl}}/api-reference/document-apis/multi-get/)的權限。 |
| `indices:data/read/mget*` |  在單一請求中執行多個 GET 作業的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/msearch` |  在單一 API 請求中執行[多個搜尋]({{site.url}}{{site.baseurl}}/api-reference/multi-search/)請求的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/msearch/template` |  將[多個搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/#multiple-search-templates)打包，並在單一請求中傳送到您的 OpenSearch 叢集的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/mtv` |  以單一請求擷取多個詞彙向量的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/mtv*` |  以單一請求擷取多個詞彙向量的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/search/template/render` |  轉譯搜尋範本的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/write/bulk` |  執行[大量請求]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/)的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/write/bulk*` |  執行大量請求的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/write/reindex` |  執行[重新編製索引]({{site.url}}{{site.baseurl}}/im-plugin/reindex-data/)作業的權限。 |

### 匯入 API 權限

請參閱[匯入 API]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/index/)。

- `cluster:admin/ingest/pipeline/delete`
- `cluster:admin/ingest/pipeline/get`
- `cluster:admin/ingest/pipeline/put`
- `cluster:admin/ingest/pipeline/simulate`
- `cluster:admin/ingest/processor/grok/get`

### 異常偵測權限

請參閱[異常偵測 API]({{site.url}}{{site.baseurl}}/observing-your-data/ad/api/)。

- `cluster:admin/opendistro/ad/detector/delete`
- `cluster:admin/opendistro/ad/detector/info`
- `cluster:admin/opendistro/ad/detector/jobmanagement`
- `cluster:admin/opendistro/ad/detector/preview`
- `cluster:admin/opendistro/ad/detector/run`
- `cluster:admin/opendistro/ad/detector/search`
- `cluster:admin/opendistro/ad/detector/stats`
- `cluster:admin/opendistro/ad/detector/write`
- `cluster:admin/opendistro/ad/detector/validate`
- `cluster:admin/opendistro/ad/detectors/get`
- `cluster:admin/opendistro/ad/result/search`
- `cluster:admin/opendistro/ad/result/topAnomalies`
- `cluster:admin/opendistro/ad/tasks/search`

### 警示權限

請參閱[警示 API]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/api/)。

- `cluster:admin/opendistro/alerting/alerts/ack`
- `cluster:admin/opendistro/alerting/alerts/get`
- `cluster:admin/opendistro/alerting/destination/email_account/get`
- `cluster:admin/opendistro/alerting/destination/email_account/search`
- `cluster:admin/opendistro/alerting/destination/email_group/get`
- `cluster:admin/opendistro/alerting/destination/email_group/search`
- `cluster:admin/opendistro/alerting/destination/get`
- `cluster:admin/opendistro/alerting/monitor/delete`
- `cluster:admin/opendistro/alerting/monitor/execute`
- `cluster:admin/opendistro/alerting/monitor/get`
- `cluster:admin/opendistro/alerting/monitor/search`
- `cluster:admin/opendistro/alerting/monitor/write`
- `cluster:admin/opensearch/alerting/remote/indexes/get`

### 非同步搜尋權限

請參閱 [非同步搜尋]({{site.url}}{{site.baseurl}}/search-plugins/async/index/)。

- `cluster:admin/opendistro/asynchronous_search/stats`
- `cluster:admin/opendistro/asynchronous_search/delete`
- `cluster:admin/opendistro/asynchronous_search/get`
- `cluster:admin/opendistro/asynchronous_search/submit`

### 索引狀態管理權限

請參閱 [ISM API]({{site.url}}{{site.baseurl}}/im-plugin/ism/api/)。

- `cluster:admin/opendistro/ism/managedindex/add`
- `cluster:admin/opendistro/ism/managedindex/change`
- `cluster:admin/opendistro/ism/managedindex/remove`
- `cluster:admin/opendistro/ism/managedindex/explain`
- `cluster:admin/opendistro/ism/managedindex/retry`
- `cluster:admin/opendistro/ism/policy/write`
- `cluster:admin/opendistro/ism/policy/get`
- `cluster:admin/opendistro/ism/policy/search`
- `cluster:admin/opendistro/ism/policy/delete`

在受管理索引上新增、變更、移除、說明及重試原則的 ISM API，也需要這些索引的 `indices:admin/opensearch/ism/managedindex` 權限。如需詳細資訊，請參閱 [索引管理安全性]({{site.url}}{{site.baseurl}}/im-plugin/security/)。

### 索引彙總（index rollup）權限

請參閱 [索引彙總 API]({{site.url}}{{site.baseurl}}/im-plugin/index-rollups/rollup-api/)。

- `cluster:admin/opendistro/rollup/index`
- `cluster:admin/opendistro/rollup/get`
- `cluster:admin/opendistro/rollup/search`
- `cluster:admin/opendistro/rollup/delete`
- `cluster:admin/opendistro/rollup/start`
- `cluster:admin/opendistro/rollup/stop`
- `cluster:admin/opendistro/rollup/explain`

### 報告權限

請參閱 [使用 Dashboards 介面建立報告]({{site.url}}{{site.baseurl}}/dashboards/reporting/report-dashboard-index/)。

- `cluster:admin/opendistro/reports/definition/create`
- `cluster:admin/opendistro/reports/definition/update`
- `cluster:admin/opendistro/reports/definition/on_demand`
- `cluster:admin/opendistro/reports/definition/delete`
- `cluster:admin/opendistro/reports/definition/get`
- `cluster:admin/opendistro/reports/definition/list`
- `cluster:admin/opendistro/reports/instance/list`
- `cluster:admin/opendistro/reports/instance/get`
- `cluster:admin/opendistro/reports/menu/download`

### 轉換工作權限

請參閱 [轉換 API]({{site.url}}{{site.baseurl}}/im-plugin/index-transforms/transforms-apis/)

- `cluster:admin/opendistro/transform/index`
- `cluster:admin/opendistro/transform/get`
- `cluster:admin/opendistro/transform/preview`
- `cluster:admin/opendistro/transform/delete`
- `cluster:admin/opendistro/transform/start`
- `cluster:admin/opendistro/transform/stop`
- `cluster:admin/opendistro/transform/explain`

### 可觀測性權限

請參閱 [可觀測性安全性]({{site.url}}{{site.baseurl}}/observing-your-data/observability-security/)。

- `cluster:admin/opensearch/observability/create`
- `cluster:admin/opensearch/observability/update`
- `cluster:admin/opensearch/observability/delete`
- `cluster:admin/opensearch/observability/get`

### 跨叢集複寫

請參閱 [跨叢集複寫安全性]({{site.url}}{{site.baseurl}}/tuning-your-cluster/replication-plugin/permissions/)。

- `cluster:admin/plugins/replication/autofollow/update`

### 重新編製索引

請參閱 [重新編製索引文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/)。

- `cluster:admin/reindex/rethrottle`

### 快照儲存庫權限

請參閱 [快照 API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/index/)。

- `cluster:admin/repository/delete`
- `cluster:admin/repository/get`
- `cluster:admin/repository/put`
- `cluster:admin/repository/verify`

### 重新路由

請參閱 [叢集重新路由]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-reroute/)。

- `cluster:admin/reroute`

### 指令碼權限

請參閱 [指令碼 API]({{site.url}}{{site.baseurl}}/api-reference/script-apis/index/)。

- `cluster:admin/script/delete`
- `cluster:admin/script/get`
- `cluster:admin/script/put`

### 更新設定權限

請參閱 [叢集設定]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/)。

- `cluster:admin/settings/update`

### 快照權限

請參閱 [快照 API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/index/)。

- `cluster:admin/snapshot/create`
- `cluster:admin/snapshot/delete`
- `cluster:admin/snapshot/get`
- `cluster:admin/snapshot/restore`
- `cluster:admin/snapshot/status`
- `cluster:admin/snapshot/status*`

### 工作權限

請參閱 API 參考章節中的 [工作]({{site.url}}{{site.baseurl}}/api-reference/tasks/)。

- `cluster:admin/tasks/cancel`

### 資料來源權限

請參閱 [資料來源]({{site.url}}{{site.baseurl}}/dashboards/management/data-sources/)

- `cluster:admin/opensearch/ql/datasources/create`
- `cluster:admin/opensearch/ql/datasources/read`
- `cluster:admin/opensearch/ql/datasources/update`
- `cluster:admin/opensearch/ql/datasources/delete`
- `cluster:admin/opensearch/ql/datasources/patch`
- `cluster:admin/opensearch/ql/async_query/create`
- `cluster:admin/opensearch/ql/async_query/result`
- `cluster:admin/opensearch/ql/async_query/delete`

### 安全性分析權限

請參閱 [API 工具]({{site.url}}{{site.baseurl}}/security-analytics/api-tools/index/)。

| **權限** | **說明** |
| :--- | :--- |
| `cluster:admin/opensearch/securityanalytics/alerts/get` | 取得警示的權限 |
| `cluster:admin/opensearch/securityanalytics/alerts/ack` | 確認警示的權限 |
| `cluster:admin/opensearch/securityanalytics/detector/get` | 取得偵測器的權限 |
| `cluster:admin/opensearch/securityanalytics/detector/search` | 搜尋偵測器的權限 |
| `cluster:admin/opensearch/securityanalytics/detector/write` | 建立及更新偵測器的權限 |
| `cluster:admin/opensearch/securityanalytics/detector/delete` | 刪除偵測器的權限 |
| `cluster:admin/opensearch/securityanalytics/findings/get` | 取得發現結果的權限 |
| `cluster:admin/opensearch/securityanalytics/mapping/get` | 依索引取得欄位對應的權限 |
| `cluster:admin/opensearch/securityanalytics/mapping/view/get` | 依索引取得欄位對應，並檢視已對應與未對應欄位的權限 |
| `cluster:admin/opensearch/securityanalytics/mapping/create` | 建立欄位對應的權限 |
| `cluster:admin/opensearch/securityanalytics/mapping/update` | 更新欄位對應的權限 |
| `cluster:admin/opensearch/securityanalytics/rules/categories` | 取得所有規則類別的權限 |
| `cluster:admin/opensearch/securityanalytics/rule/write` | 建立及更新規則的權限 |
| `cluster:admin/opensearch/securityanalytics/rule/search` | 搜尋規則的權限 |
| `cluster:admin/opendistro/securityanalytics/rules/validate` | 驗證規則的權限 |
| `cluster:admin/opensearch/securityanalytics/rule/delete` | 刪除規則的權限 |

### 監控權限

用於監控叢集的叢集權限適用於唯讀作業，例如檢查叢集健康狀態，以及取得節點使用量或叢集中正在執行之工作的資訊。

請參閱 [REST API 參考]({{site.url}}{{site.baseurl}}/api-reference/index/)。

- `cluster:monitor/allocation/explain`
- `cluster:monitor/health`
- `cluster:monitor/main`
- `cluster:monitor/nodes/hot_threads`
- `cluster:monitor/nodes/info`
- `cluster:monitor/nodes/liveness`
- `cluster:monitor/nodes/stats`
- `cluster:monitor/nodes/usage`
- `cluster:monitor/remote/info`
- `cluster:monitor/shards`
- `cluster:monitor/state`
- `cluster:monitor/stats`
- `cluster:monitor/task`
- `cluster:monitor/task/get`
- `cluster:monitor/tasks/lists`

### 索引範本

索引範本權限適用於索引，但會全域套用至叢集。

請參閱[索引範本]({{site.url}}{{site.baseurl}}/im-plugin/index-templates/)。

- `indices:admin/index_template/delete`
- `indices:admin/index_template/get`
- `indices:admin/index_template/put`
- `indices:admin/index_template/simulate`
- `indices:admin/index_template/simulate_index`


## 索引權限

這些權限適用於單一索引或索引模式。您可能希望使用者對所有索引擁有讀取權限（亦即 `*`），但僅對少數索引擁有寫入權限（例如 `web-logs` 與 `product-catalog`）。

| **權限** | **描述** |
| :--- | :--- |
| `indices:admin/aliases` |  [索引別名]({{site.url}}{{site.baseurl}}/im-plugin/index-alias/)的權限。 |
| `indices:admin/aliases/get` |  取得[索引別名]({{site.url}}{{site.baseurl}}/im-plugin/index-alias/)的權限。 |
| `indices:admin/analyze` |  使用 [Analyze API]({{site.url}}{{site.baseurl}}/api-reference/analyze-apis/) 的權限。 |
| `indices:admin/cache/clear` |  [清除快取]({{site.url}}{{site.baseurl}}/api-reference/index-apis/clear-index-cache/)的權限。 |
| `indices:admin/close` |  [關閉索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/close-index/)的權限。 |
| `indices:admin/close*` |  [關閉索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/close-index/)的權限。 |
| `indices:admin/create` |  [建立索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/create-index/)的權限。 |
| `indices:admin/data_stream/create` |  建立[資料串流]({{site.url}}{{site.baseurl}}/api-reference/data-stream/create-data-stream/)的權限。 |
| `indices:admin/data_stream/delete` |  [刪除資料串流]({{site.url}}{{site.baseurl}}/api-reference/data-stream/delete-data-stream/)的權限。 |
| `indices:admin/data_stream/get` |  [取得資料串流]({{site.url}}{{site.baseurl}}/api-reference/data-stream/data-stream-info/)的權限。 |
| `indices:admin/delete` |  [刪除索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/delete-index/)的權限。 |
| `indices:admin/exists` |  內部索引存在動作的權限。[Index Exists API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/exists/) 需要 `indices:admin/get`。 |
| `indices:admin/flush` |  [排清索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/flush/)的權限。 |
| `indices:admin/flush*` |  [排清索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/flush/)的權限。 |
| `indices:admin/forcemerge` |  強制合併索引與資料串流的權限。 |
| `indices:admin/get` |  取得索引與對應資訊，以及檢查索引是否存在的權限。 |
| `indices:admin/mapping/put` |  將新的對應與欄位新增至索引的權限。 |
| `indices:admin/mappings/fields/get` |  取得對應欄位的權限。 |
| `indices:admin/mappings/fields/get*` |  取得對應欄位的權限。 |
| `indices:admin/mappings/get` |  [取得索引對應]({{site.url}}{{site.baseurl}}/api-reference/index-apis/get-mapping/)的權限。  |
| `indices:admin/open` |  [開啟索引]({{site.url}}{{site.baseurl}}/api-reference/index-apis/open-index/)的權限。 |
| `indices:admin/plugins/replication/index/setup/validate` |  驗證與[遠端叢集]({{site.url}}{{site.baseurl}}/tuning-your-cluster/replication-plugin/getting-started/#set-up-a-cross-cluster-connection)連線的權限。 |
| `indices:admin/plugins/replication/index/start` |  [啟動跨叢集複寫]({{site.url}}{{site.baseurl}}/tuning-your-cluster/replication-plugin/getting-started/#start-replication)的權限。 |
| `indices:admin/plugins/replication/index/pause` |  暫停跨叢集複寫的權限。 |
| `indices:admin/plugins/replication/index/resume` |  恢復跨叢集複寫的權限。 |
| `indices:admin/plugins/replication/index/stop` |  停止跨叢集複寫的權限。 |
| `indices:admin/plugins/replication/index/update` |  更新跨叢集複寫設定的權限。 |
| `indices:admin/plugins/replication/index/status_check` |  檢查跨叢集複寫狀態的權限。 |
| `indices:admin/refresh` |  使用 [Refresh Index API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/refresh/) 的權限。 |
| `indices:admin/refresh*` |  使用索引重新整理 API 的權限。 |
| `indices:admin/resolve/index` |  解析索引名稱、索引別名與資料串流的權限。 |
| `indices:admin/rollover` |  執行[索引輪替]({{site.url}}{{site.baseurl}}/api-reference/index-apis/rollover/)的權限。 |
| `indices:admin/seq_no/global_checkpoint_sync` | 執行全域檢查點同步的權限。 |
| `indices:admin/settings/update` |  [更新索引設定]({{site.url}}{{site.baseurl}}/api-reference/index-apis/update-settings/)的權限。 |
| `indices:admin/shards/search_shards` |  執行[跨叢集搜尋]({{site.url}}{{site.baseurl}}/security/access-control/cross-cluster-search/)的權限。 |
| `indices:admin/upgrade` | 管理員執行升級的權限。 |
| `indices:admin/validate/query` |  驗證特定查詢的權限。 |
| `indices:data/read/explain` |  執行 [Explain API]({{site.url}}{{site.baseurl}}/api-reference/explain/) 的權限。 |
| `indices:data/read/field_caps` |  執行 [Field Capabilities API]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/alias/#using-aliases-in-field-capabilities-api-operations) 的權限。 |
| `indices:data/read/field_caps*` |  執行 Field Capabilities API 的權限。 |
| `indices:data/read/get` |  讀取索引資料的權限。 |
| `indices:data/read/mget` |  在單一請求中執行[多個 GET 操作]({{site.url}}{{site.baseurl}}/api-reference/document-apis/multi-get/)的權限。 |
| `indices:data/read/mget*` |  在單一請求中執行多個 GET 操作的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/msearch` |  在單一請求中執行[多個搜尋]({{site.url}}{{site.baseurl}}/api-reference/multi-search/)請求的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/msearch/template` |  將[多個搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/#multiple-search-templates)打包，並在單一請求中傳送至您的 OpenSearch 叢集的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/mtv` |  以單一請求擷取多個詞彙向量的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/mtv*` |  以單一請求擷取多個詞彙向量的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/plugins/replication/file_chunk` | 跟隨者叢集在[跨叢集複寫]({{site.url}}{{site.baseurl}}/tuning-your-cluster/replication-plugin/index/)期間，從領導者索引讀取索引檔案的權限。 |
| `indices:data/read/plugins/replication/changes` | 跟隨者叢集在跨叢集複寫期間，從領導者索引讀取變更的權限。 |
| `indices:data/read/scroll` |  捲動資料的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/scroll/clear` | 清除捲動物件的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/read/search` |  [搜尋]({{site.url}}{{site.baseurl}}/api-reference/search/)資料的權限。 |
| `indices:data/read/search*` |  搜尋資料的權限。 |
| `indices:data/read/search/template` |  使用[搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/)執行搜尋的權限。 |
| `indices:data/read/tv` |  擷取特定文件欄位中詞彙資訊與統計資料的權限。 |
| `indices:data/write/delete` |  [刪除文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/delete-document/)的權限。 |
| `indices:data/write/delete/byquery` |  刪除所有[符合查詢]({{site.url}}{{site.baseurl}}/api-reference/document-apis/delete-by-query/)的文件的權限。 |
| `indices:data/write/plugins/replication/changes` |  跟隨者索引在跨叢集複寫期間，套用從領導者索引複寫之變更的權限。 |
| `indices:data/write/bulk` |  執行[大量]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/)請求的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/write/bulk*` |  執行大量請求的權限。此設定必須同時設定為叢集層級與索引層級權限。 |
| `indices:data/write/index` |  將文件新增至現有索引的權限。另請參閱[為文件編製索引]( {{site.url}}{{site.baseurl}}/api-reference/document-apis/index-document/ )。 |
| `indices:data/write/update` | [更新文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-document/)的權限。 |
| `indices:data/write/update/byquery` |  執行指令碼，以更新所有[符合查詢]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-by-query/)的文件的權限。 |
| `indices:monitor/data_stream/stats` | [取得資料串流統計資料]({{site.url}}{{site.baseurl}}/api-reference/data-stream/data-stream-stats/)的權限。  |
| `indices:monitor/recovery` | 存取復原統計資料的權限。 |
| `indices:monitor/segments` |  存取分段統計資料的權限。 |
| `indices:monitor/settings/get` | [取得索引設定]({{site.url}}{{site.baseurl}}/api-reference/index-apis/get-settings/)的權限。  |
| `indices:monitor/shard_stores` |  存取分片儲存統計資料的權限。 |
| `indices:monitor/stats` | 存取監控統計資料的權限。  |
| `indices:monitor/upgrade` | 存取升級統計資料的權限。  |

## 安全性 REST 權限

允許存取這些端點可能會觸發叢集中的作業變更。請謹慎進行。
{: .warning }

下列 REST API 權限控制對這些端點的存取。授予對其中任一 API 的存取權，會讓使用者能夠變更 Security 外掛程式的基本作業元件：

- `restapi:admin/actiongroups`
- `restapi:admin/allowlist`
- `restapi:admin/config/update`
- `restapi:admin/internalusers`
- `restapi:admin/nodesdn`
- `restapi:admin/ratelimiters`
- `restapi:admin/resource_sharing/migrate`
- `restapi:admin/roles`
- `restapi:admin/rolesmapping`
- `restapi:admin/rollback_version`
- `restapi:admin/ssl/certs/info`
- `restapi:admin/ssl/certs/reload`
- `restapi:admin/tenants`
- `restapi:admin/view_version`

這些權限僅在 `opensearch.yml` 中將 `plugins.security.restapi.admin.enabled` 設為 `true` 時才會生效。關於各項權限所控制的端點，以及包含這些權限的角色限制，請參閱 [REST API 管理員權限]({{site.url}}{{site.baseurl}}/security/access-control/api/#rest-api-admin-permissions)。
