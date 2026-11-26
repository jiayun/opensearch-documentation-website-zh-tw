---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "從快照還原 ISM"
parent: Index State Management
nav_order: 25
---

# 從快照還原 ISM
**於 3.10 版推出**
{: .label .label-purple }

Index State Management (ISM) 會將政策以及每個[受管理索引]({{site.url}}{{site.baseurl}}/im-plugin/ism/managedindexes/)的政策進度儲存在 `.opendistro-ism-config` 系統索引中。如果您從快照還原 `.opendistro-ism-config`（例如在遷移至另一個叢集時），每個受管理索引都會從快照中記錄的狀態繼續執行其政策。若要讓受管理索引繼續執行其政策，您必須先還原這些索引，再還原 `.opendistro-ism-config`。

## 還原順序

只有在還原 `.opendistro-ism-config` 時索引已經存在，ISM 才能將該索引與其已儲存的進度比對。ISM 會使用索引名稱與建立日期，將已儲存的進度與索引比對。如果索引遭到刪除後又以相同名稱重新建立，該索引會有新的建立日期。ISM 不會將重新建立的索引與其已儲存的進度比對，因此該索引會從頭開始執行其政策。

請使用 [Restore Snapshot API]({{site.url}}{{site.baseurl}}/api-reference/snapshots/restore-snapshot/)，依照下列順序還原索引：

1. 還原受管理索引，並等待還原作業完成：

   ```json
   POST /_snapshot/my-repository/snapshot-1/_restore?wait_for_completion=true
   {
     "indices": "my-index-*",
     "include_global_state": false
   }
   ```
{% include copy-curl.html %}

1. 在另一個請求中還原 `.opendistro-ism-config`：

   ```json
   POST /_snapshot/my-repository/snapshot-1/_restore
   {
     "indices": ".opendistro-ism-config",
     "include_global_state": false
   }
   ```
{% include copy-curl.html %}

如果您先還原 `.opendistro-ism-config`，或在與受管理索引相同的請求中還原它，ISM 將無法把受管理索引與其已儲存的進度比對。透過 ISM 範本附加至政策的索引會從頭重新開始執行政策。ISM 會停止管理使用 [Add Policy API]({{site.url}}{{site.baseurl}}/im-plugin/ism/api/#add-policy) 附加的索引。

## 權限

如果您叢集中的 Security 外掛程式保護系統索引，還原 `.opendistro-ism-config` 需要還原系統索引的權限。如果索引列於 `plugins.security.system_indices.restore.indices` 設定中，對應至 `plugins.security.restapi.roles_enabled` 中某個角色的使用者即可還原該系統索引。`.opendistro-ism-config` 預設已列於其中。您也可以以超級管理員身分或使用系統索引權限來還原系統索引。如需更多資訊，請參閱[誰可以還原系統索引]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/#who-can-restore-system-indexes)。
