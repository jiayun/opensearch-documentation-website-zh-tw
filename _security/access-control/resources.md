---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "資源共用與存取控制"
parent: Access control
nav_order: 110
has_children: true
has_toc: false
---

# 資源共用與存取控制

**自 3.3 版起提供**
{: .label .label-purple }

OpenSearch Security 外掛程式中的資源共用與存取控制架構，為外掛程式所定義的資源提供*文件層級*、細粒度的存取管理。此架構擴充 OpenSearch 既有的角色型存取控制，讓資源擁有者能明確地將個別資源與其他主體共用。

_資源_是儲存在外掛程式系統索引中的文件。資源共用資訊儲存在由安全性集中管理的系統索引中。

資源共用需要外掛程式開發人員、管理員與使用者相互協調。外掛程式開發人員必須先在其外掛程式中實作資源共用支援，並定義可共用的資源類型（例如 `ml-model-group` 或 `anomaly-detector`）。安裝具備資源共用支援的外掛程式後，管理員會在整個叢集啟用此功能，並設定使用資源層級授權的資源類型。最後，只要具備必要的叢集權限，使用者就能透過 UI 或 API 建立並共用資源。

本文件適用於想要設定並使用資源共用的**使用者**與**管理員**。如果您是正在為外掛程式實作資源共用支援的**外掛程式開發人員**，請參閱[開發人員文件](https://github.com/opensearch-project/security/blob/main/docs/RESOURCE_SHARING_AND_ACCESS_CONTROL.md)。

資源共用可進行下列操作：

- **資源擁有者**可以共用或撤銷對其資源的存取。
- **資源擁有者**可以允許具有共用權限的使用者重新分配存取權。
- 具備 superadmin 權限的**管理員**可以檢視並管理所有可共用的資源。
- **所有使用者**都可以搜尋資源索引，Security 外掛程式會自動套用依使用者篩選。

## 設定資源共用

資源共用預設為停用。若要設定資源共用，請依照下列步驟進行。

設定資源共用之前，請確認您要搭配資源共用使用的外掛程式已實作資源共用支援。如果您需要為外掛程式新增資源共用支援，請參閱[開發人員文件](https://github.com/opensearch-project/security/blob/main/docs/RESOURCE_SHARING_AND_ACCESS_CONTROL.md)。
{: .note}

### 步驟 1：啟用資源共用

若要啟用資源共用，請將下列設定新增至 `opensearch.yml` 檔案：

```yaml
plugins.security.resource_sharing.enabled: true
plugins.security.system_indices.enabled: true
```
{% include copy.html %}

新增至 `opensearch.yml` 的設定會在叢集重新啟動後生效。若要在不重新啟動叢集的情況下更新這兩項資源共用設定，請使用 Cluster Settings API：

```json
PUT _cluster/settings
{
  "transient": {
    "plugins.security.resource_sharing.enabled": true,
    "plugins.security.resource_sharing.protected_types": ["monitor", "alerting-workflow"]
  }
}
```
{% include copy-curl.html security=true %}

### 步驟 2：設定受保護的資源類型

請在受保護類型組態中列出使用資源層級授權的資源類型，以指定這些類型。此設定會決定哪些由外掛程式定義的資源會使用共用與存取控制架構：

```yaml
plugins.security.resource_sharing.protected_types: ["monitor", "alerting-workflow"]
```
{% include copy.html %}

您指定的資源類型必須與已安裝外掛程式所支援的資源類型完全相符。若要探索叢集中可用的資源類型，請依照下列步驟進行：

1. **啟用資源共用**，一開始使用空白的 `protected_types` 組態。
2. **使用[列出資源類型 API]({{site.url}}{{site.baseurl}}/security/access-control/resource-sharing-api/#list-resource-types)**，探索已安裝外掛程式的所有可用資源類型。
3. **更新 `protected_types` 組態**，加入您要啟用的資源類型。

共用同一個索引的資源類型必須一起保護。如需詳細資訊，請參閱[共用同一個索引的資源類型](#resource-types-that-share-an-index)。

## 依外掛程式分類的資源類型

下表說明支援資源共用的外掛程式所註冊的資源類型。每個外掛程式的頁面會說明其資源類型的存取層級，以及從舊版後端角色篩選設定進行遷移的步驟。

| 外掛程式 | 資源類型 | 外掛程式文件 |
| :--- | :--- | :--- |
| Alerting | `monitor`, `alerting-workflow` | [Alerting 資源存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/alerting-access-control/) |
| Anomaly Detection | `anomaly-detector` | [異常偵測器存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/ad/detector-access-control/) |
| Anomaly Detection | `forecaster` | [預測器存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/forecast/forecaster-access-control/) |
| Flow Framework | `workflow` | [工作流程存取控制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-access-control/) |
| Flow Framework | `workflow-state` | [工作流程狀態存取控制]({{site.url}}{{site.baseurl}}/vector-search/ai-search/workflows/workflow-state-access-control/) |
| ML Commons | `ml-model-group` | [透過資源共用進行模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-sharing-access-control/) |
| Notifications | `notification_config` | [通知存取控制]({{site.url}}{{site.baseurl}}/observing-your-data/notifications/notification-access-control/) |
| Reporting | `report-definition` | [報告定義存取控制]({{site.url}}{{site.baseurl}}/dashboards/reporting/report-definition-access-control/) |
| Reporting | `report-instance` | [報告執行個體存取控制]({{site.url}}{{site.baseurl}}/dashboards/reporting/report-instance-access-control/) |
| Security Analytics | `detector`, `correlation-rule` | [Security Analytics 資源存取控制]({{site.url}}{{site.baseurl}}/security-analytics/resource-access-control/) |

Security Analytics 的 `detector` 資源類型與 Anomaly Detection 的 `anomaly-detector` 資源類型不同，而 Alerting 的 `alerting-workflow` 資源類型與 Flow Framework 的 `workflow` 資源類型不同。
{: .note}

以下是保護 ML Commons 與 Anomaly Detection 資源類型的組態範例：

```yaml
plugins.security.resource_sharing.protected_types: ["ml-model-group", "anomaly-detector", "forecaster"]
```
{% include copy.html %}

## 共用同一個索引的資源類型

自 OpenSearch 3.10 起，`plugins.security.resource_sharing.protected_types` 設定必須包含共用同一個資源索引的全部已註冊資源類型，或者完全不包含這些類型。儲存在不同索引中的類型可以各自獨立設定。即使 `plugins.security.resource_sharing.enabled` 為 `false`，此規則仍然適用。

例如，Alerting 會為 `.opendistro-alerting-config` 索引註冊 `monitor` 與 `alerting-workflow`。若要保護 Alerting 資源，請同時包含這兩種類型。只指定 `monitor` 或只指定 `alerting-workflow` 都無效。若要停止保護 Alerting 資源，請從清單中移除這兩種類型。

Security 外掛程式會在啟動時，以及您透過 Cluster Settings API 更新時，驗證此組態。如果 `opensearch.yml` 包含部分清單，節點就不會啟動。如果 Cluster Settings API 請求包含部分清單，該請求會遭到拒絕。錯誤會指出資源索引與缺少的類型。遭到拒絕的更新不會變更現有組態。

永久性設定與暫時性設定都必須符合此規則。即使暫時性值會覆寫該永久性值，無效的永久性值仍會遭到拒絕。新清單會取代先前的值，因此請包含您要保護的每一種資源類型。

升級至 OpenSearch 3.10 或更新版本之前，請檢查 `opensearch.yml` 以及您的永久性與暫時性叢集設定是否有部分清單。請為每個您要繼續保護的索引加入缺少的類型。如果外掛程式升級會為已受保護的索引再註冊一種資源類型，請在升級時將該類型加入清單。
{: .warning}

資源類型會依每個已安裝外掛程式為其所宣告的索引來分組。索引別名不會被解析，而且資源索引中未與已安裝外掛程式所註冊之資源類型相關聯的文件也不會納入。請在所有節點（包括叢集管理員節點）上安裝相同的外掛程式。

[依外掛程式分類的資源類型](#resource-types-by-plugin)中所列的下列資源類型會共用同一個索引，必須一起保護。

| 外掛程式 | 索引 | 資源類型 |
| :--- | :--- | :--- |
| Alerting | `.opendistro-alerting-config` | `monitor`, `alerting-workflow` |

已安裝的外掛程式版本會決定叢集中註冊哪些資源類型。變更 `protected_types` 之前，請使用[列出資源類型 API]({{site.url}}{{site.baseurl}}/security/access-control/resource-sharing-api/#list-resource-types)驗證叢集中的資源類型。

## 必要權限

若要透過外掛程式 API 存取共用資源，使用者需要那些特定外掛程式的叢集層級權限。管理員應在 `roles.yml` 中設定適當的角色。以下範例顯示 `sample-resource-plugin` 的組態：

```yaml
sample_full_access:
  cluster_permissions:
    - 'cluster:admin/sample-resource-plugin/*'

sample_read_access:
  cluster_permissions:
    - 'cluster:admin/sample-resource-plugin/get'
```
{% include copy.html %}

資源共用不會自動授予 API 存取權。若要使用 API 存取資源，使用者必須同時具備：

1. 外掛程式 API 的叢集權限。
2. 透過共用 API 與其共用的資源。

## 資料模型

所有共用中繼資料（列於下表）都儲存在專用的*安全性所擁有*系統索引中。

| 欄位         | 說明                                    |
|:---|:---|
| `resource_id` | 資源的唯一識別碼。              |
| `created_by`  | 資源建立者的使用者名稱（若適用，亦包含租用戶）。    |
| `share_with`  | 動作群組與允許主體的對應。 |
| `source_idx`  | 由外掛程式管理的資源索引。           |

以下範例顯示 ID 為 `model-group-123` 的資源，由 `analytics` 租用戶中的使用者 `bob` 建立。此資源以唯讀存取權與特定使用者、角色及後端角色共用：

```json
{
  "resource_id": "model-group-123",
  "created_by": {
    "user": "bob",
    "tenant": "analytics"
  },
  "share_with": {
    "read_only": {
      "users": ["alice"],
      "roles": ["data_viewer"],
      "backend_roles": ["analytics_backend"]
    }
  }
}
```
{% include copy.html %}

在此範例中：

- 在唯讀層級：

 - 使用者：`alice` 可以存取此資源。

 - 角色：任何被指派 `data_viewer` 角色的使用者都可以存取此資源。

 - 後端角色：任何對應至 `analytics_backend` 後端角色的使用者都可以存取此資源。

若要將此資源設為公開，請將 `users` 設為 `["*"]`：

```json
PATCH _plugins/_security/api/resource/share
{
  "resource_id": "model-group-123",
  "resource_type": "ml-model-group",
  "add": {
    "read_only": { "users": ["*"] }
  }
}
```
{% include copy-curl.html security=true %}

若要將資源保持為私有，請將 `share_with` 物件設為空：

```json
PUT _plugins/_security/api/resource/share
{
  "resource_id": "model-group-123",
  "resource_type": "ml-model-group",
  "share_with": {}
}
```
{% include copy-curl.html security=true %}

## REST API

您可以使用資源共用 API 操作來共用資源、管理存取權限，以及自動化資源共用工作流程。

如需完整的 API 文件，請參閱[資源共用 API]({{site.url}}{{site.baseurl}}/security/access-control/resource-sharing-api/)。

## 需求與限制

為確保資源共用與存取控制正常運作，適用下列需求與限制：

* 只有資源擁有者、超級管理員，或被明確授予共用權限的使用者，才能共用或撤銷存取權。
* 所有資源都必須位於系統索引中。
* 必須啟用系統索引保護。
* 使用者仍需要外掛程式層級的叢集權限，包括建立資源的權限。
* 動作群組必須在外掛程式組態中定義。

## 最佳實務

管理資源共用時，管理員應遵循下列最佳實務：

- 在新叢集開始使用前，先啟用資源共用。

- 保持系統索引保護為啟用狀態。

- 以最小範圍且明確的方式共用資源，以維持安全性與控制。

## 相關文件

- [資源共用 API]({{site.url}}{{site.baseurl}}/security/access-control/resource-sharing-api/) -- 用於程式化管理的 REST API 參考
- [資源存取管理]({{site.url}}{{site.baseurl}}/dashboards/management/resource-sharing/) -- UI 工作流程與使用者指引
- [依外掛程式分類的資源類型](#resource-types-by-plugin) -- 各外掛程式的存取層級與遷移步驟
- [開發人員文件](https://github.com/opensearch-project/security/blob/main/docs/RESOURCE_SHARING_AND_ACCESS_CONTROL.md) -- 供外掛程式開發人員、使用者與管理員使用的詳細技術文件
