---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "工作負載群組"
nav_order: 20
parent: Workload management
redirect_from:
  - /tuning-your-cluster/availability-and-recovery/workload-management/workload-group-lifecycle-api/
  - /tuning-your-cluster/availability-and-recovery/workload-management/query-group-lifecycle-api/
  - /tuning-your-cluster/availability-and-recovery/workload-management/workload-groups/
---

# 工作負載群組

_工作負載群組_ 是具有已定義資源限制的任務邏輯分組。您可以使用 Workload Group API 建立、更新、擷取及刪除工作負載群組。 


## 建立工作負載群組

若要建立工作負載群組，請傳送下列請求：

```json
PUT _wlm/workload_group
{
  "name": "analytics",
  "resiliency_mode": "enforced",
  "resource_limits": {
    "cpu": 0.4,
    "memory": 0.2
  }
}
```
{% include copy-curl.html %}


OpenSearch 會傳回包含工作負載群組 ID 的回應。您可以使用此 ID 將查詢請求與該群組建立關聯，並強制執行該群組的資源限制：

```json
{
  "_id":"preXpc67RbKKeCyka72_Gw",
  "name":"analytics",
  "resiliency_mode":"enforced",
  "resource_limits":{
    "cpu":0.4,
    "memory":0.2
  },
  "updated_at":1726270184642
}
```

如需詳細資訊，請參閱[使用工作負載群組 ID]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/wlm-feature-overview/#using-the-workload-group-id)。

## 參數

建立或更新工作負載群組時，您可以指定下列參數。

| 參數 | 操作 | 說明	 |
| :--- | :--- | :--- |
| `name`  | 建立 | 工作負載群組的名稱。 |
| `resiliency_mode`  | 建立或更新 | 工作負載群組的韌性模式。有效值如下：<br>- `enforced`（超過閾值時會拒絕查詢）。 <br>- `soft`（若有可用資源，查詢可以超過閾值）。 <br>- `monitor`（會監視查詢，但不會取消或拒絕）。 <br> 對於節流限制，`soft` 與 `enforced` 都會拒絕超過限制的請求。請參閱[工作負載群組節流]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-group-throttling/)。 <br> **注意**：這些設定僅在叢集層級的 `wlm.workload_group.mode` 設定為 `enabled` 時才會生效。請參閱[作業模式]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/wlm-feature-overview/#operating-modes)。 |
| `resource_limits` | 建立或更新 | 工作負載群組中查詢請求的資源限制。有效資源為 `cpu` 與 `memory`。建立工作負載群組時，請確認單一資源（`cpu` 或 `memory`）的資源限制總和不得超過 1。 |
| `settings` | 建立或更新 | 會自動套用至路由至該工作負載群組之請求的群組專屬設定。如需支援的設定與更新行為，請參閱[工作負載群組設定]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-group-settings/)。 |
| `throttling` | 建立或更新 | 工作負載群組中搜尋請求的並行限制。視 `resiliency_mode` 而定，OpenSearch 會拒絕超過限制的請求，或僅加以計數。如需支援的參數與更新行為，請參閱[工作負載群組節流]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-group-throttling/)。 |

## 更新工作負載群組

若要更新工作負載群組，請將工作負載群組名稱作為路徑參數，並將要更新的[參數](#parameters)作為請求本文欄位。更新工作負載群組時，只會變更您指定的參數；其餘參數維持不變：

```json
PUT _wlm/workload_group/analytics
{
  "resiliency_mode": "monitor",
  "resource_limits": {
    "cpu": 0.41,
    "memory": 0.21
  },
  "settings": {
    "search.default_search_timeout": "1m"
  }
}
```
{% include copy-curl.html %}

如需 `settings` 欄位的詳細資訊（包括支援的設定與更新行為），請參閱[工作負載群組設定]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-group-settings/)。如需 `throttling` 欄位的詳細資訊，請參閱[工作負載群組節流]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-group-throttling/)。

## 擷取工作負載群組

若要擷取所有工作負載群組，請使用下列請求：

```json
GET /_wlm/workload_group
```
{% include copy-curl.html %}

若要擷取特定工作負載群組，請將其 ID 作為路徑參數： 

```json
GET /_wlm/workload_group/{name}
```
{% include copy-curl.html %}

 
## 刪除工作負載群組

若要刪除工作負載群組，請將其名稱指定為路徑參數：

```json
DELETE /_wlm/workload_group/{name}
```
{% include copy-curl.html %}

