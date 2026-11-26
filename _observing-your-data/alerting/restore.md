---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "從快照還原監視器與警示"
parent: Alerting
nav_order: 55
---

# 從快照還原監視器與警示
**3.10 版引入**
{: .label .label-purple }

OpenSearch 會將警示監視器與工作流程儲存在 `.opendistro-alerting-config` 系統索引中，並將警示、發現項目與註解儲存在個別的系統索引中。當您使用 [Restore Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/restore-snapshot/) 從快照將這些索引還原（例如還原至另一個叢集）時，只要先準備好該叢集，並按照[還原警示索引](#restoring-the-alerting-indexes)中的說明還原索引，監視器就會在該叢集中繼續執行。

本頁面以_原始叢集_表示建立快照的叢集，並以_新叢集_表示您要還原至的叢集。

## 要還原的索引

下表列出各個警示索引以及是否需要還原。

| 索引 | 內容 | 是否還原 |
| :--- | :--- | :--- |
| `.opendistro-alerting-config` | 監視器與工作流程 | 是。 |
| `.opendistro-alerting-config-sharing` | 與各個監視器及工作流程共用的使用者、角色與後端角色 | 是，若原始叢集使用了[資源共用]({{site.url}}{{site.baseurl}}/security/access-control/resources/)。請參閱[還原監視器共用](#restoring-monitor-sharing)。 |
| `.opendistro-alerting-alerts` | 作用中警示 | 是，以保留作用中警示。 |
| `.opendistro-alerting-alert-history-*` | 已完成的警示 | 是，以保留警示歷程記錄。 |
| `.opensearch-alerting-finding-history-*` | 發現項目 | 是，以保留發現項目。 |
| `.opensearch-alerting-comments-history-*` | 警示註解（若已啟用註解功能） | 是，以保留註解。 |
| `.opensearch-alerting-queries*` | 文件層級監視器所執行的查詢 | 否。OpenSearch 會根據監視器重建此索引。 |
| `.opensearch-alerting-config-lock` | 監視器執行期間持有的暫時鎖定 | 否。 |

監視器動作會透過通知管道傳送訊息，而 OpenSearch 會將這些管道儲存在 `.opensearch-notifications-config` 系統索引中。如果您的監視器包含動作，請一併還原該索引，讓這些管道存在於新叢集中。

## 準備新叢集

還原警示索引只會還原您的監視器，但不會還原用來控制存取權限的設定與角色。在還原索引之前，請先在新叢集中完成下列步驟。

當您需要還原監視器與警示時，原始叢集可能無法使用。請記錄其設定並備份其安全性組態，作為復原計畫的一部分。
{: .tip }

### 從原始叢集複製設定

下表列出控制監視器存取權限以及警示歷程記錄保留期限的設定。請使用原始叢集中的值，在新叢集中設定這些項目。

| 設定 | 控制內容 |
| :--- | :--- |
| `plugins.alerting.filter_by_backend_roles` | 使用者是否只能檢視由具備相同後端角色的使用者所建立的監視器。如需詳細資訊，請參閱[依後端角色限制存取權限]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/security/#advanced-limit-access-by-backend-role)。 |
| `plugins.alerting.filter_by_backend_roles_access_strategy` | 當 `plugins.alerting.filter_by_backend_roles` 為 `true` 時，比對後端角色的方式。 |
| `plugins.security.resource_sharing.enabled` | 是否啟用[資源共用]({{site.url}}{{site.baseurl}}/security/access-control/resources/)。 |
| `plugins.security.resource_sharing.protected_types` | 使用資源共用的資源類型。就警示功能而言，這些類型為 `monitor` 與 `alerting-workflow`。 |
| `plugins.alerting.alert_history_retention_period`<br>`plugins.alerting.finding_history_retention_period`<br>`plugins.alerting.comments_history_retention_period` | 歷程記錄索引的保留時間長度。 |

超過保留期限的已還原歷程記錄索引會遭到刪除。

若要檢視原始叢集中的這些值（包括在 `opensearch.yml` 中設定的值），請傳送下列請求：

```json
GET /_cluster/settings?include_defaults=true&filter_path=*.plugins.alerting.filter_by_backend_roles*,*.plugins.alerting.*_retention_period,*.plugins.security.resource_sharing
```
{% include copy-curl.html %}

如果新叢集中的設定值與原始叢集中的值不符，使用者在新叢集中對監視器與警示的存取權限將會與原始叢集不同，而且系統不會回報任何錯誤。舉例來說，如果 `plugins.alerting.filter_by_backend_roles` 在原始叢集中為 `true`，但在新叢集中為 `false`，則每位具備警示權限的使用者都能檢視所有監視器及其警示。

### 從原始叢集複製角色與角色對應

監視器會儲存建立者的角色與後端角色，並以這些角色在新叢集中所擁有的權限來執行。請將角色與角色對應（連同相同的權限）從原始叢集複製到新叢集。若要執行此操作，請使用 `securityadmin.sh` 從安全性組態備份上傳 `roles.yml` 與 `roles_mapping.yml`，或使用[安全性 API]({{site.url}}{{site.baseurl}}/security/api/)。如需備份安全性組態的詳細資訊，請參閱[注意事項]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/#a-word-of-caution)。如果某個角色在新叢集中授予了更多權限，監視器就能讀取其建立者在原始叢集中無法讀取的資料。

如果原始叢集使用了資源共用，則只有在新叢集中存在同名的使用者、角色或後端角色時，已還原的監視器才會與該使用者、角色或後端角色共用。由驗證後端（例如 LDAP 或 SAML）提供的後端角色，需要新叢集也使用相同的驗證後端。

## 還原警示索引

請將警示索引還原至尚未建立任何監視器的叢集。如果新叢集包含監視器，則表示其中已存在 `.opendistro-alerting-config` 索引。當同名的開啟中索引已存在時，OpenSearch 無法還原該索引，因此還原作業會失敗。若要還原監視器與警示，請按照下列步驟操作：

1. 確認您具備還原系統索引的權限。預設情況下，REST 管理員（對應至 `plugins.security.restapi.roles_enabled` 中角色的使用者）可以還原[要還原的索引](#indexes-to-restore)所列的每個必要警示索引。若要還原通知管道，REST 管理員必須將 `.opensearch-notifications-config` 加入 `plugins.security.system_indices.restore.indices` 設定中。如需詳細資訊，請參閱[誰可以還原系統索引]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/#who-can-restore-system-indexes)。
1. 找出快照中的歷程記錄索引名稱。歷程記錄索引名稱包含日期與數字，例如 `.opendistro-alerting-alert-history-2026.10.27-1`。若要將其全數還原，請使用如 `.opendistro-alerting-alert-history-*` 的模式。只有當模式的範圍不超過 `plugins.security.system_indices.restore.indices` 設定中的項目時，REST 管理員才能使用該模式。否則，請逐一指定每個索引的名稱。若要列出快照中的索引，請使用 [Get Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/get-snapshot/)：

   ```json
   GET /_snapshot/my-repository/snapshot-1
   ```
   {% include copy-curl.html %}

1. 使用單一請求來還原警示索引以及監視器所查詢的資料索引。請如上一個步驟所述，指定每個警示系統索引的名稱或使用模式進行比對：

   ```json
   POST /_snapshot/my-repository/snapshot-1/_restore
   {
     "indices": "my-logs,.opendistro-alerting-config,.opendistro-alerting-alerts,.opendistro-alerting-alert-history-*,.opensearch-alerting-finding-history-*",
     "include_global_state": false
   }
   ```
   {% include copy-curl.html %}

   將下列適用於您叢集的任何索引加入同一個請求中：

   - `.opendistro-alerting-config-sharing`，若原始叢集使用了資源共用
   - `.opensearch-alerting-comments-history-*`，以保留警示註解
   - `.opensearch-notifications-config`，若您的監視器包含動作

   一旦 `.opendistro-alerting-config` 還原完成，監視器就會立即開始執行。如果您在後續的請求中才還原其他警示索引，還原作業可能會失敗，或者警示可能會遺失。監視器無法查詢新叢集中不存在的資料索引。請從與 `.opendistro-alerting-config` 相同的快照還原資料索引，讓每個文件層級監視器都能從其在原始叢集中最後評估的文件處繼續執行，如[文件層級監視器](#document-level-monitors)中所述。

1. 使用 [Search Monitors API]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/api/#search-monitors) 驗證監視器是否已還原：

   ```json
   GET /_plugins/_alerting/monitors/_search
   {
     "query": {
       "match_all": {}
     }
   }
   ```
   {% include copy-curl.html %}

   回應會列出已還原的監視器。

## 還原監視器共用

如果您只還原 `.opendistro-alerting-config` 而未還原 `.opendistro-alerting-config-sharing`，則除了超級管理員以外的使用者（包括建立這些監視器的使用者）都會失去對已還原監視器的存取權限。若要還原其存取權限，請從同一個快照還原 `.opendistro-alerting-config-sharing`。其中的記錄會依 ID 參照監視器與工作流程，而還原作業會保留這些 ID。請勿為此使用 [Migrate API]({{site.url}}{{site.baseurl}}/security/access-control/resource-sharing-api/#migrate-legacy-sharing-metadata)，因為該 API 會將每個監視器與其建立者的後端角色共用，而不會還原原始的共用設定。

## 文件層級監視器

文件層級監視器會在資料索引的每個分片中記錄其最後評估的文件，並在還原後從該文件處繼續執行。在新叢集中首次執行時，監視器可能不會評估在該次執行前寫入其資料索引的文件。在首次執行之後，監視器會評估每一份新文件。為確保每一份文件都受到評估，請等到每個文件層級監視器在新叢集中都已執行過一次之後，再將新文件寫入其資料索引。