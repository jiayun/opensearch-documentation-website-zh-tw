---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "定義使用者與角色"
parent: Access control
nav_order: 70
redirect_from:
 - /security-plugin/access-control/users-roles/
---

# 定義使用者與角色

您在 OpenSearch 中定義使用者，以控制誰可以存取 OpenSearch 資料。您可以使用內部使用者資料庫來儲存使用者，也可以將使用者儲存在外部驗證系統中，例如 [LDAP 或 Active Directory]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)。

您定義角色，以決定權限或動作群組的範圍。您可以建立具有特定權限的角色，例如包含叢集範圍權限、特定索引權限、文件與欄位層級安全性，以及租用戶等任意組合的角色。

您可以在建立使用者時，或在使用者與角色都已定義之後，將使用者對應至角色。此對應會依據指派給每位使用者的角色，決定其權限與存取層級。

---

<details closed markdown="block">
<summary>
    目錄
</summary>
{: .text-delta }
- 目錄
{:toc}
</details>

---

## 定義使用者

您可以使用 OpenSearch Dashboards、`internal_users.yml` 或 REST API 來定義使用者。建立使用者時，您可以使用 `internal_users.yml` 或 REST API 將使用者對應至角色。如果您使用 OpenSearch Dashboards 定義使用者，請依照 [將使用者對應至角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#mapping-users-to-roles) 教學中的步驟操作。

除非您要定義新的 [保留或隱藏使用者]({{site.url}}{{site.baseurl}}/security/access-control/api/#reserved-and-hidden-resources)，否則建議使用 OpenSearch Dashboards 或 REST API 來建立新的使用者、角色與角色對應。`.yml` 檔案僅供初始設定使用，不適用於持續使用。
{: .warning }

### OpenSearch Dashboards

1. 選取 **Security**、**Internal Users** 與 **Create internal user**。
1. 提供使用者名稱與密碼。Security 外掛程式會自動對密碼進行雜湊處理，並將其儲存在 `.opendistro_security` 索引中。
1. 如有需要，請指定使用者屬性。

   屬性是選用的使用者特性，可用於索引權限或文件層級安全性中的變數替換。

1. 選取 **Submit**。

### `internal_users.yml`

請參閱 [YAML 檔案]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#internal_usersyml)。


### REST API

請參閱 [建立使用者]({{site.url}}{{site.baseurl}}/security/api/users/create-user/)。


## 定義角色

與定義使用者類似，您可以使用 OpenSearch Dashboards、`roles.yml` 或 REST API 來定義角色。OpenSearch 提供預先定義的角色，以及一個特殊的唯讀角色。

除非您要定義新的 [保留或隱藏使用者]({{site.url}}{{site.baseurl}}/security/access-control/api/#reserved-and-hidden-resources)，否則建議使用 OpenSearch Dashboards 或 REST API 來建立新的使用者、角色與角色對應。`.yml` 檔案僅供初始設定使用，不適用於持續使用。
{: .warning }

### OpenSearch Dashboards

1. 選取 **Security**、**Roles** 與 **Create role**。
1. 提供角色名稱。
1. 視需要新增權限。

   例如，您可以讓某個角色沒有叢集權限，對兩個索引具有 `read` 權限，對第三個索引具有 `unlimited` 權限，並對 `analysts` 租用戶具有讀取權限。

1. 選取 **Submit**。


### `roles.yml`

請參閱 [YAML 檔案]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#rolesyml)。


### REST API

請參閱 [建立角色]({{site.url}}{{site.baseurl}}/security/api/roles/create-role/)。

## 編輯角色

您可以使用下列其中一種方法來編輯角色。

### OpenSearch Dashboards

1. 選取 **Security** > **Roles**。在 **Create role** 區段中，選取 **Explore existing roles**。
1. 選取您要編輯的角色。
1. 選取 **edit role**。對角色進行必要的更新。
1. 若要儲存變更，請選取 **Update**。

### `roles.yml`

請參閱 [YAML 檔案]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#rolesyml)。

### REST API

請參閱 [修補角色]({{site.url}}{{site.baseurl}}/security/api/roles/patch-roles/)。

## 將使用者對應至角色

如果您在建立使用者時未指定角色，之後仍可以將角色對應至該使用者。

如同使用者與角色，您可以使用 OpenSearch Dashboards、`roles_mapping.yml` 或 REST API 來建立角色對應。

### OpenSearch Dashboards

1. 選取 **Security**、**Roles**，以及一個角色。
1. 選取 **Mapped users** 分頁與 **Manage mapping**。
1. 指定使用者或外部身分（亦稱為後端角色）。
1. 選取 **Map**。


### `roles_mapping.yml`

請參閱 [YAML 檔案]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#roles_mappingyml)。


### REST API

請參閱 [建立角色對應]({{site.url}}{{site.baseurl}}/security/api/role-mappings/create-role-mapping/)。

## 定義唯讀角色

唯讀角色授予使用者讀取 OpenSearch 叢集資料的能力，但無法修改或刪除任何資料。當您想提供資料存取權以用於報告、分析或視覺化，同時不允許修改資料或叢集本身時，唯讀角色非常有用。這可維持資料完整性，並防止意外或未經授權的變更。

與 OpenSearch 中的任何角色一樣，唯讀角色可使用下列方法設定：

- 使用 OpenSearch Dashboards
- 修改 `yml` 組態檔案
- 使用 [建立或更新角色 API]({{site.url}}{{site.baseurl}}/security/api/roles/create-role/)

熟悉角色與角色對應最簡單的方式，是使用 OpenSearch Dashboards。此介面簡化了建立角色並將這些角色指派給使用者的流程，並提供易於瀏覽的工作流程。
{: .tip}

### 定義基本唯讀角色

若要建立基本唯讀角色，讓使用者可以存取 OpenSearch Dashboards、檢視現有的儀表板與視覺化，以及查詢不同的索引，請使用下列叢集、索引與租用戶權限。這些權限會讓使用者存取叢集上的所有租用戶與索引。

若使用者需要對叢集範圍的資源（例如視覺化或儀表板）具有唯讀存取權，請將 `cluster_composite_ops_ro` 動作群組新增至該角色的叢集權限。

需要檢視視覺化的使用者，也需要存取用來建立該視覺化的索引。若要讓使用者對所有索引具有唯讀存取權，請在 **Index permissions** 中，於 **Index** 下拉式選單指定 all (`*`)，並選取 **Read**。

如果您使用租用戶在團隊或專案之間分配工作，請在 **Tenant permissions** 中使用 all (`*`) 選項，接著選取 **Read only** 選項，如下圖所示。

![建立角色]({{site.url}}{{site.baseurl}}/images/role_creation_read_only.png)

設定所有權限類型並定義角色後，您可以在角色的 **Mapped users** 分頁中，直接將角色對應至使用者。選取 **Map users**，然後選擇要對應至此角色的使用者，如下圖所示。

![對應使用者]({{site.url}}{{site.baseurl}}/images/mapping-users.png)

### OpenSearch Dashboards `readonly_mode`

OpenSearch Dashboards 的 `readonly_mode` 功能用來只讓使用者存取 `Dashboards` 介面，並從檢視中移除所有其他 UI 元素。

若要設定此角色，請將下列這一行新增至您的 `opensearch_dashboards.yml` 檔案：

```yml
opensearch_security.readonly_mode.roles: [new_role]
```
{% include copy.html %}

即使指派的角色授予額外權限，或使用者被對應至其他對索引具有寫入存取權的角色，OpenSearch Dashboards 仍會限制此存取。使用 cURL 或 API 直接存取 OpenSearch 資料仍然允許。OpenSearch Dashboards 不會參與此通訊。

如果使用者被對應至 `readonly_mode` 角色，UI 的所有其他元素都會被移除，只保留 `Dashboards`。在下圖中，左側檢視顯示對應至 `readonly_mode` 角色的使用者所看到的畫面。右側檢視顯示使用者的標準檢視。

![比較唯讀模式]({{site.url}}{{site.baseurl}}/images/compare_read_only_mode.png)

只將使用者對應至 `readonly_mode` 角色，並不會讓他們檢視相關索引或現有儀表板。對索引與儀表板的讀取存取權需要個別的權限。
{: .note }


如果使用者也被對應至 `opensearch.yml` 中 `plugins.security.restapi.roles_enabled` 下列出的任何角色，例如 `all_access` 或 `security_rest_api_access`，則會忽略 `readonly_mode`，並讓他們可以存取標準 UI 元素。

### 以唯讀模式允許使用 Discover 與 Visualize
**自 3.10 起導入**
{: .label .label-purple }

預設情況下，對應至 `readonly_mode` 角色的使用者只能存取 **Dashboards** 應用程式。若要一併讓這些使用者存取 Discover 或 Visualize，請將下列設定新增至 `opensearch_dashboards.yml`。這兩項設定的預設值皆為 `false`：

```yml
opensearch_security.readonly_mode.allow_discover: true
opensearch_security.readonly_mode.allow_visualize: true
```
{% include copy.html %}

這些設定只控制可使用哪些應用程式。使用者的角色仍決定對索引與已儲存物件的存取權。

### 其他權限

如果使用者需要唯讀角色所含權限以外的權限，例如用於警示或異常偵測工作，您可以指派預先定義的角色，例如 `alerting_read_access` 或 `anomaly_read_access`。

## 預先定義的角色

Security 外掛程式包含數個預先定義的角色，可作為實用的預設值。

### 內建角色

下表列出一律提供的內建靜態角色。

| 角色 | 說明 |
| :--- | :--- |
| `all_access`| 具備完整叢集存取權的超級使用者角色。授予執行所有叢集作業、寫入所有索引，以及存取所有租用戶的權限。|
| `base_dashboards_user` | 授予使用 OpenSearch Dashboards 的基本權限：`cluster_composite_ops` 動作群組，以及對 `.kibana` 與 `.opensearch_dashboards` 別名的讀取、編製索引、刪除與管理權限。不會授予租用戶權限。請透過個別角色授予租用戶權限。 |
| `base_dashboards_user_read_only` | 授予使用 OpenSearch Dashboards 的基本唯讀權限：`cluster_composite_ops_ro` 動作群組，以及對 `.kibana` 與 `.opensearch_dashboards` 別名的讀取權限。不會授予租用戶權限。請透過個別角色授予租用戶權限。 |
| `kibana_server` | OpenSearch Dashboards 伺服器使用者用來讀寫其內部已儲存物件與系統索引的角色。請勿指派給真人使用者。 |
| `kibana_user` | 讓使用者登入並使用 OpenSearch Dashboards。授予叢集讀取與搜尋、索引監視，以及寫入 OpenSearch Dashboards 索引的權限。請搭配您資料的讀取權限使用。 |
| `logstash`| 授予 Logstash 與 OpenSearch 互動所需的權限。 |
| `manage_snapshots`| 授予管理快照儲存庫，以及執行快照與快照還原作業的權限。 |
| `own_index` | 授予每位使用者對自己的索引（以該使用者命名）的完整存取權。適用於個人工作區或多租用戶環境。 |
| `readall` | 授予叢集中所有索引的讀取與搜尋權限，例如呼叫 `_search` 與 `_msearch` API。 |
| `readall_and_monitor` | 授予與 `readall` 相同的權限，並額外授予叢集監視權限（例如檢視叢集健康狀態與統計資料）。 |

如需這些角色個別權限的詳細明細，請參閱 [static_roles.yml](https://github.com/opensearch-project/security/blob/main/src/main/resources/static_config/static_roles.yml)。

### 示範角色

下表列出隨 OpenSearch 提供的預設 `roles.yml` 檔案中所定義的保留角色。

| **角色** | **說明** |
| :--- | :--- |
| `alerting_ack_alerts`| 授予檢視與確認警示的權限，但不得修改目的地或監視器。 |
| `alerting_full_access` | 授予執行所有警示動作的完整權限。 |
| `alerting_read_access` | 授予檢視警示、目的地與監視器的權限，但不得確認警示，也不得修改目的地或監視器。 |
| `anomaly_full_access`| 授予執行所有異常偵測動作的完整權限。 |
| `anomaly_read_access`| 授予檢視偵測器的權限，但不得建立、修改或刪除偵測器。 |
| `asynchronous_search_full_access`| 授予執行所有非同步搜尋動作的完整權限。 |
| `asynchronous_search_read_access`| 授予檢視非同步搜尋的權限，但不得提交、修改或刪除它們。 |
| `cross_cluster_replication_follower_full_access` | 授予在跟隨者叢集上執行跨叢集複寫動作的完整存取權。 |
| `cross_cluster_replication_leader_full_access` | 授予在領導者叢集上執行跨叢集複寫動作的完整存取權。 |
| `cross_cluster_search_remote_full_access` | 授予在遠端叢集上執行跨叢集搜尋所需的索引權限。 |
| `flow_framework_full_access` | 授予使用所有 Flow Framework 功能的完整權限。 |
| `flow_framework_read_access` | 授予檢視 Flow Framework 工作流程及其狀態的權限，但不得建立或修改它們。 |
| `forecast_full_access` | 授予使用所有預測功能的完整權限。 |
| `forecast_read_access` | 授予檢視預測器與預測結果的權限，但不得建立或修改預測器。 |
| `index_management_full_access` | 授予執行所有索引管理動作的完整權限，包括 ISM、轉換與索引彙總 (index rollup)。 |
| `ip2geo_datasource_full_access` | 授予管理 IP2Geo 資料來源的完整權限。 |
| `ip2geo_datasource_read_access` | 授予檢視 IP2Geo 資料來源的權限。 |
| `kibana_read_only` | 不含任何權限。預定搭配 OpenSearch Dashboards [唯讀模式](#opensearch-dashboards-readonly_mode) 使用。 |
| `knn_full_access` | 授予使用所有 k-NN 功能的完整權限。 |
| `knn_read_access` | 授予檢視 k-NN 模型與統計資料的權限，但不得建立、修改或刪除模型。 |
| `ltr_full_access` | 授予使用所有 Learning to Rank 功能的完整權限。 |
| `ltr_read_access` | 授予檢視 Learning to Rank 特徵存放區、快取與統計資料的權限。 |
| `ml_full_access` | 授予使用所有機器學習 (ML) 功能的完整權限，包括啟動工作與管理模型。 |
| `ml_read_access` | 授予檢視 ML 組態、統計資料、模型與工作的權限，但不得修改它們。 |
| `notebooks_full_access` | 授予建立、檢視、修改與刪除筆記本的完整權限。 |
| `notebooks_read_access` | 授予檢視筆記本的權限，但不得建立、修改或刪除它們。 |
| `notifications_full_access`| 授予執行所有 Notifications 動作的完整權限。 |
| `notifications_read_access`| 授予檢視 Notifications 組態／頻道與功能的權限，但不得修改它們。 |
| `notifications_send_access`| 授予透過現有通知頻道傳送訊息，以及檢視各頻道與功能的權限，但不得建立、修改或刪除頻道。 |
| `observability_full_access` | 授予建立、檢視、修改與刪除可觀測性物件的完整權限。 |
| `observability_read_access` | 授予檢視可觀測性物件的權限，但不得建立、修改或刪除它們。 |
| `point_in_time_full_access`| 授予執行所有 Point-in-Time 作業的完整權限。|
| `ppl_full_access` | 授予在所有索引上執行 Piped Processing Language (PPL) 查詢的權限。 |
| `query_assistant_access` | 授予在 OpenSearch Dashboards 中使用查詢助理的權限。 |
| `query_insights_full_access` | 授予使用所有 Query Insights API 以及存取 `top_queries-*` 索引的完整權限。 |
| `reports_full_access` | 授予建立、檢視、修改與刪除報表定義，以及產生與下載報表的完整權限。 |
| `reports_instances_read_access`| 授予從 Discover、儀表板與視覺化中的 **Reporting** 功能表產生報表，以及檢視與下載現有報表執行個體的權限，但不得檢視報表定義或從報表定義產生報表。 |
| `reports_read_access` | 授予檢視報表定義，以及檢視與下載現有報表執行個體的權限，但不得建立或修改報表定義。 |
| `search_relevance_full_access` | 授予使用所有 Search Relevance 功能的完整權限。 |
| `search_relevance_read_access` | 授予檢視 Search Relevance 實驗、判斷、查詢集與搜尋組態的權限。 |
| `security_analytics_ack_alerts`| 授予檢視與確認 Security Analytics 警示的權限。 |
| `security_analytics_full_access` | 授予使用所有 Security Analytics 功能的完整權限。 |
| `security_analytics_read_access` | 授予檢視 Security Analytics 偵測器、警示、發現項目、對應與規則的權限。 |
| `security_rest_api_access` | 不含任何權限。示範組態將此角色列於 `plugins.security.restapi.roles_enabled` 中，這會授予對應至此角色的使用者存取 [Security REST API]({{site.url}}{{site.baseurl}}/security/access-control/api/) 的權限。 |
| `security_rest_api_full_access` | 授予大多數 Security REST API 端點的 `restapi:admin` 權限。如需詳細資訊，請參閱 [REST API 管理員權限]({{site.url}}{{site.baseurl}}/security/access-control/api/#rest-api-admin-permissions)。 |
| `snapshot_management_full_access`| 授予執行所有快照管理動作（包括儲存庫與快照）的完整權限。|
| `snapshot_management_read_access`| 授予檢視快照管理政策、儲存庫與快照的權限，但不得修改它們。 |

如需指派給每個角色的個別權限明細，請參閱 [roles.yml](https://github.com/opensearch-project/security/blob/main/config/roles.yml)。

## 範例

以下教學說明在 OpenSearch Dashboards 中建立大量存取角色的步驟。

建立新的 `bulk_access` 角色：

1. 開啟 OpenSearch Dashboards。
1. 選取 **Security**、**Roles**。
1. 建立名為 `bulk_access` 的新角色。
1. 在 **Cluster permissions** 中，新增 `cluster_composite_ops` 動作群組。
1. 在 **Index Permissions** 中，新增索引模式。例如，您可以指定 `my-index-*`。
1. 在索引權限中，新增 `write` 動作群組。
1. 選取 **Create**。

將角色對應至您的使用者：

1. 選取 **Mapped users** 索引標籤與 **Manage mapping**。
1. 在 **Internal users** 中，新增您的大量存取使用者。
1. 選取 **Map**。

## 管理員與超級管理員角色

OpenSearch 使用者角色是控制叢集資源存取的關鍵。使用者可依存取權限與職責，分類為一般使用者、管理員使用者或超級管理員使用者。

如需進一步了解如何定義使用者，請參閱 [定義使用者]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#defining-users)。如需進一步了解如何定義角色，請參閱 [定義角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#defining-roles)。


### 一般使用者
一般使用者擁有基本存取權限，可與 OpenSearch 叢集互動，例如查詢資料與使用儀表板，但不具備管理權限。

### 管理員使用者
管理員使用者擁有較高權限，可在叢集內執行各種管理工作。相較於一般使用者，他們的存取範圍更廣，權限包含：
- 管理使用者與角色。
- 設定權限。
- 調整後端設定。

管理員使用者可透過在 `opensearch.yml` 檔案中進行設定、使用 OpenSearch Dashboards，或與 REST API 互動來執行這些工作。如需進一步了解如何設定使用者與角色，請參閱 [預先定義的角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/#predefined-roles)。

### 超級管理員使用者
超級管理員使用者在 OpenSearch 環境中擁有最高層級的管理權限。此角色通常保留給特定使用者，並且應謹慎管理。

超級管理員使用者對叢集內的所有設定與資料擁有不受限制的存取權，權限包含：
- 修改 Security 外掛程式組態。
- 存取並管理安全性索引 `.opendistro_security`。
- 不受任何安全性限制約束。

超級管理員使用者透過憑證進行驗證，不使用密碼。必要憑證的辨別名稱 (DN) 定義於 `opensearch.yml` 檔案中的 `plugins.security.authcz.admin_dn` 設定，且憑證必須由相同的根憑證授權單位 (CA) 簽署，如下列範例所示：

```yml
plugins.security.authcz.admin_dn:
  - CN=kirk,OU=client,O=client,L=test,C=de
```

若超級管理員憑證由不同的 CA 簽署，則必須在 `opensearch.yml` 中 `plugins.security.ssl.http.pemtrustedcas_filepath` 所定義的檔案內，將管理員 CA 與節點的 CA 串接。

如需詳細資訊，請參閱 [設定超級管理員憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/#configuring-admin-certificates)。
