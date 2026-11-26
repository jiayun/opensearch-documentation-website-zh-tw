---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "預設動作群組"
parent: Access control
nav_order: 80
redirect_from:
 - /security-plugin/access-control/default-action-groups/
---

# 預設動作群組

Security 外掛程式提供下列預設動作群組。您無法使用 REST API 修改或刪除它們。若要建立新的動作群組，請結合使用這些預設群組與[個別權限]({{site.url}}{{site.baseurl}}/security/access-control/permissions/)。


## 一般動作群組

下列動作群組同時適用於叢集與索引層級。

| 動作群組 | 說明 | 權限 |
| :--- | :--- | :--- |
| `unlimited` | 授予所有權限。可用於叢集或索引層級。等同於 `*`。 | `*` |



## 叢集層級動作群組

下列動作群組適用於叢集層級。

| 動作群組 | 說明 | 權限 |
| :--- | :--- | :--- |
| `cluster_all` | 授予所有叢集權限。等同於 `cluster:*`。 | `cluster:*` |
| `cluster_monitor` | 授予所有叢集監控權限。等同於 `cluster:monitor/*`。 | `cluster:monitor/*` |
| `cluster_composite_ops_ro` | 授予唯讀權限，以執行如 `mget`、`msearch` 或 `mtv` 等請求，以及查詢別名的權限。 | `indices:data/read/mget`, `indices:data/read/msearch`, `indices:data/read/mtv`, `indices:admin/aliases/exists*`, `indices:admin/aliases/get*`, `indices:data/read/scroll`, `indices:admin/resolve/index` |
| `cluster_composite_ops` | 與 `cluster_composite_ops_ro` 相同，但另外授予 bulk、reindex 以及所有別名權限。 | `indices:data/write/bulk`, `indices:admin/aliases*`, `indices:data/write/reindex`, `indices:data/read/mget`, `indices:data/read/msearch`, `indices:data/read/mtv`, `indices:admin/aliases/exists*`, `indices:admin/aliases/get*`, `indices:data/read/scroll`, `indices:admin/resolve/index` |
| `manage_snapshots` | 授予管理快照與儲存庫的權限。 | `cluster:admin/snapshot/*`, `cluster:admin/repository/*` |
| `cluster_manage_pipelines` | 授予管理資料匯入管線的權限。 | `cluster:admin/ingest/pipeline/*` |
| `cluster_manage_index_templates` | 授予管理索引範本的權限。 | `indices:admin/template/*`, `indices:admin/index_template/*`, `cluster:admin/component_template/*` |


## 索引層級動作群組

下列動作群組適用於索引層級。

| 動作群組 | 說明 | 權限 |
| :--- | :--- | :--- |
| `indices_all` | 授予索引上的所有權限。等同於 `indices:*`。 | `indices:*` |
| `get` | 授予使用 `get` 與 `mget` 動作的權限。 | `indices:data/read/get*`, `indices:data/read/mget*` |
| `read` | 授予索引的讀取權限，例如 `search`、`get` 欄位對應、`get` 與 `mget`。 | `indices:data/read*`, `indices:admin/mappings/fields/get*`, `indices:admin/resolve/index` |
| `write` | 授予在既有索引中建立與更新文件的權限。 | `indices:data/write*`, `indices:admin/mapping/put` |
| `delete` | 授予刪除文件的權限。 | `indices:data/write/delete*` |
| `crud` | 結合 `read` 與 `write` 動作群組。因為 `write` 授予所有 `indices:data/write*` 權限，`crud` 也授予 `delete` 動作群組中的權限。包含於 `data_access` 動作群組中。 | `indices:data/read*`, `indices:admin/mappings/fields/get*`, `indices:admin/resolve/index`, `indices:data/write*`, `indices:admin/mapping/put` |
| `search` | 授予搜尋文件的權限，包括 Suggest API。 | `indices:data/read/search*`, `indices:data/read/msearch*`, `indices:admin/resolve/index`, `indices:data/read/suggest*` |
| `suggest` | 授予使用 Suggest API 的權限。包含於 `search` 動作群組中。`read` 動作群組也授予這些權限。 | `indices:data/read/suggest*` |
| `create_index` | 授予建立索引與對應的權限。 | `indices:admin/create`, `indices:admin/mapping/put` |
| `indices_monitor` | 授予執行所有索引監控動作的權限，例如 `recovery`、`segments_info`、`index_stats` 與 `status`。 | `indices:monitor/*` |
| `index` | write 動作群組的較受限版本。 | `indices:data/write/index*`, `indices:data/write/update*`, `indices:admin/mapping/put`, `indices:data/write/bulk*` |
| `data_access` | 將 CRUD 動作群組與 `indices:data/*` 結合。 | `indices:data/*`, `indices:data/read*`, `indices:admin/mappings/fields/get*`, `indices:admin/resolve/index`, `indices:data/write*`, `indices:admin/mapping/put` |
| `manage_aliases` | 授予管理別名的權限。 | `indices:admin/aliases*` |
| `manage` | 授予索引的所有監控與管理權限。 | `indices:monitor/*`, `indices:admin/*` |
| `manage_data_streams` | 授予管理資料串流以及檢視資料串流統計資料的權限。 | `indices:admin/data_stream/*`, `indices:monitor/data_stream/stats` |
| `manage_point_in_time` | 授予建立、列出與刪除[時間點 (PIT)]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/) 搜尋、執行搜尋，以及檢視 PIT 分段的權限。 | `indices:data/read/point_in_time/create`, `indices:data/read/point_in_time/delete`, `indices:data/read/point_in_time/readall`, `indices:data/read/search`, `indices:monitor/point_in_time/segments` |

## 租用戶動作群組

下列動作群組適用於[租用戶]({{site.url}}{{site.baseurl}}/security/multi-tenancy/tenant-index/)。請在角色租用戶權限的 `allowed_actions` 中指定它們。

| 動作群組 | 說明 | 權限 |
| :--- | :--- | :--- |
| `kibana_all_read` | 授予在租用戶中檢視已儲存物件的權限，例如視覺化與儀表板。 | `kibana:saved_objects/*/read` |
| `kibana_all_write` | 授予在租用戶中檢視與修改已儲存物件的權限。 | `kibana:saved_objects/*/write` |
