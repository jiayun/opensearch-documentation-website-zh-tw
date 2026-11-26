---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "工作負載群組節流"
nav_order: 35
parent: Workload management
---

# 工作負載群組節流
**自 3.10 起推出**
{: .label .label-purple }

工作負載群組的[資源限制]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-groups/#parameters)只有在 CPU 或記憶體使用量超過閾值後才會生效。節流會限制工作負載群組可同時執行的搜尋請求數量，與每個請求使用的 CPU 或記憶體無關。這可避免單一使用者或應用程式透過傳送大量並行請求而用盡所有搜尋容量。

工作負載群組的 `resiliency_mode` 決定請求超過節流限制時的處理方式：

- `enforced` 或 `soft`：OpenSearch 會拒絕該請求，並回傳 HTTP `429 Too Many Requests` 狀態碼。對於資源限制，`soft` 模式只會在節點處於受壓狀態時拒絕請求。對於節流限制，`soft` 模式會拒絕每一個超過限制的請求。
- `monitor`：OpenSearch 會執行該請求，並將它記錄在 `total_would_throttle` 統計資料中。

用戶端應使用指數退避重試 `429` 回應。

## 設定節流

若要設定節流，請在[建立或更新工作負載群組]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-groups/)時加入 `throttling` 物件。工作負載群組也必須定義 `resiliency_mode` 與 `resource_limits`。

下列請求會建立一個工作負載群組，允許每個協調節點為該群組執行最多 10 個並行搜尋請求：

```json
PUT _wlm/workload_group
{
  "name": "analytics",
  "resiliency_mode": "enforced",
  "resource_limits": {
    "cpu": 0.4,
    "memory": 0.2
  },
  "throttling": {
    "node_limit": 10
  }
}
```
{% include copy-curl.html %}

### 節流參數

_節流桶_是共用同一個限制的一組請求。預設情況下，工作負載群組中的所有請求都屬於同一個桶。如果您設定 `by` 參數，OpenSearch 會依使用者或角色將請求分組到不同的桶。

`throttling` 物件支援下列參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `node_limit` | 整數 | 每個協調節點上，每個節流桶的並行搜尋請求數量上限。若未指定 `shared_limit`，則此參數為必要。必須為 `0` 或更大。`node_limit` 與 `shared_limit` 的總和必須至少為 `1`。 |
| `shared_limit` | 整數 | 除了 `node_limit` 之外，整個叢集中每個節流桶的並行搜尋請求數量上限。若未指定 `node_limit`，則此參數為必要。必須為 `0` 或更大。`node_limit` 與 `shared_limit` 的總和必須至少為 `1`。詳細資訊請參閱[選擇限制](#choosing-limits)。 |
| `by` | 字串 | 用來將請求分組到節流桶的屬性。有效值為 `username` 與 `role`（區分大小寫）。如果您省略 `by`，整個工作負載群組會使用同一個桶。詳細資訊請參閱[依使用者或角色節流](#throttling-by-user-or-role)。 |

## 依使用者或角色節流

若要分別對每個使用者或角色套用限制，請將 `by` 設為 `username` 或 `role`。完整的 `node_limit` 與 `shared_limit` 會套用到每個使用者或角色，而工作負載群組整體沒有合併上限。例如，10 個使用者最多可以執行每位使用者限制的 10 倍。

依使用者或角色節流時適用下列規則：

- Security 外掛程式會提供使用者名稱與角色。如果未安裝 Security 外掛程式，OpenSearch 會拒絕設定了 `by` 的建立與更新請求。
- 當 `by` 設為 `role` 時，OpenSearch 會使用對應到該使用者的 Security 外掛程式角色。後端角色不會決定所屬的桶。
- 如果使用者擁有多個角色，OpenSearch 只會將每個請求計入一個角色：依區分大小寫的字母順序排列後的第一個角色名稱。例如，對應到 `analyst` 與 `all_access` 角色的使用者所發出的請求會計入 `all_access` 桶，因此 `analyst` 限制不適用於此使用者。
- OpenSearch 不會對沒有使用者名稱或角色的請求進行節流，例如使用管理員憑證驗證的請求，或沒有使用者脈絡的內部請求。

## 選擇限制

每個限制都計算並行請求的數量。從 OpenSearch 接受請求開始，直到請求完成、失敗或取消為止，該請求都會計入限制。

每個協調節點會各自強制執行 `node_limit`，因此整個叢集的總數取決於接收搜尋請求的節點數量。例如，如果用戶端將請求傳送到三個節點，且 `node_limit` 為 `10`，則該工作負載群組在整個叢集中最多可執行 30 個並行請求。

OpenSearch 會在整個叢集中強制執行 `shared_limit`，因此總數不取決於節點數量。計入 `shared_limit` 的請求需要較長時間才會開始，因為協調節點必須先驗證整個叢集的計數。當節點加入或離開叢集時，這些請求也可能短暫失敗。

指定 `shared_limit` 會為每個計入該限制的請求增加延遲，因為協調節點必須在搜尋開始前聯絡另一個節點。只有在您需要嚴格的叢集範圍限制時，才使用 `shared_limit`。
{: .warning}

當您同時設定兩項限制時，每個協調節點會先接受請求，直到達到其 `node_limit`。只有超過 `node_limit` 的請求才會計入 `shared_limit`。例如，如果用戶端將請求傳送到三個節點，`node_limit` 為 `5`，且 `shared_limit` 為 `20`，則該工作負載群組可為每個桶執行最多 35（5 × 3 + 20）個並行請求。

如果您使用 `shared_limit`，也請設定一個能容納每個節點一般負載的 `node_limit`，這樣只有超過該負載的請求才會產生額外延遲。
{: .tip}

## 更新節流

若要更新節流，請在[工作負載群組更新請求]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/workload-groups/#updating-a-workload-group)中傳送 `throttling` 物件。OpenSearch 會將它與現有組態合併，因此只有您指定的參數會變更。若要移除參數，請將它設為 `null`。若要停用節流，請將 `throttling` 設為 `null`。例如，下列請求只會變更 `node_limit`：

```json
PUT _wlm/workload_group/analytics
{
  "throttling": {
    "node_limit": 20
  }
}
```
{% include copy-curl.html %}

限制變更會套用到新請求，且不會取消正在執行的請求。

## 監控節流

[工作負載管理統計 API]({{site.url}}{{site.baseurl}}/tuning-your-cluster/workload-management/wlm-feature-overview/#workload-management-stats-api) 會回報 `total_throttled`（因節流限制而遭拒絕的請求數量）以及 `total_would_throttle`（`monitor` 模式的工作負載群組本來會拒絕的請求數量）。每個節點只回報它所協調的請求，因此請將所有節點的值相加，以計算叢集總數。
