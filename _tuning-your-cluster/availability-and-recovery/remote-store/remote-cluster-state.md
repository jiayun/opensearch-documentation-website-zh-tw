---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "遠端叢集狀態"
nav_order: 5
parent: Remote-backed storage
grand_parent: Availability and recovery
---

# 遠端叢集狀態

2.10 版引入
{: .label .label-purple }

遠端後端儲存空間的「遠端叢集狀態」(_remote cluster state_) 功能，可防止因叢集內多數叢集管理員節點永久遺失而導致的任何叢集狀態中繼資料遺失。

「叢集狀態」(_Cluster state_) 是一種內部資料結構，包含叢集的中繼資料，其中包括下列項目：
- 索引設定
- 索引對應
- 叢集中分片的作用中複本
- 叢集層級設定
- 資料串流
- 範本

叢集狀態中繼資料由選出的叢集管理員節點管理，對叢集的正常運作至關重要。當叢集永久遺失多數叢集管理員節點時，由於存留的叢集管理員節點中可能沒有最新的叢集狀態中繼資料，叢集可能會發生資料遺失。將叢集中所有叢集管理員節點的狀態保存至遠端後端儲存空間，可提供更佳的持久性。

啟用遠端叢集狀態功能後，叢集中繼資料將發布至叢集中設定的遠端儲存庫。
在災難復原後，每當啟動新的叢集管理員節點時，這些節點都會自動使用遠端儲存庫中儲存的最新中繼資料進行啟動 (bootstrap)。這可提供中繼資料的持久性。

您可以獨立於遠端後端資料儲存空間之外，單獨啟用遠端叢集狀態。
{: .note}

如果您需要資料持久性，則必須依照[遠端儲存文件]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/remote-store/index/)中的說明啟用遠端後端資料儲存空間。

## 設定遠端叢集狀態

遠端叢集狀態設定可以在啟動叢集時啟用。啟用遠端叢集狀態後，可以透過更新設定並對所有節點執行滾動重新啟動來停用它。

若要為指定叢集啟用遠端叢集狀態，請將下列叢集層級設定與儲存庫設定新增至叢集的 `opensearch.yml` 檔案：

```yml
# Enable Remote cluster state cluster setting
cluster.remote_store.state.enabled: true

# Remote cluster state repository settings
node.attr.remote_store.state.repository: my-remote-state-repo
node.attr.remote_store.repository.my-remote-state-repo.type: s3
node.attr.remote_store.repository.my-remote-state-repo.settings.bucket: <Bucket Name 3>
node.attr.remote_store.repository.my-remote-state-repo.settings.base_path: <Bucket Base Path 3>
node.attr.remote_store.repository.my-remote-state-repo.settings.region: <Bucket region>
```
{% include copy-curl.html %}

除了必要的靜態設定之外，您還可以根據叢集的需求設定下列動態設定。

設定 | 預設 | 說明
:--- | :--- | :---
`cluster.remote_store.state.index_metadata.upload_timeout` | 20s | 已棄用。請改用 `cluster.remote_store.state.global_metadata.upload_timeout`。
`cluster.remote_store.state.global_metadata.upload_timeout` | 20s | 等待叢集狀態上傳完成的時間長度。
`cluster.remote_store.state.metadata_manifest.upload_timeout` | 20s | 等待資訊清單檔案上傳完成的時間長度。資訊清單檔案包含單一叢集狀態所上傳之每個檔案的詳細資訊，包括索引中繼資料檔案與全域中繼資料檔案。
`cluster.remote_store.state.cleanup_interval` | 300s | 非同步遠端狀態清除工作的執行間隔。此工作會刪除所有舊的遠端狀態檔案。


## 限制

遠端叢集狀態功能有下列限制：
- 啟用遠端叢集狀態時，無法執行不安全的啟動（bootstrap）指令碼。當多數叢集管理員節點遺失且叢集停止運作時，使用者需要取代所有剩餘的叢集管理員節點，並重新初始化這些節點（reseed），才能啟動新的叢集。

## 遠端叢集狀態發布

叢集管理員節點會處理叢集狀態的更新，接著透過本機傳輸層將更新後的叢集狀態發布至所有追隨者節點。啟用 `remote_store.publication` 功能後，每次狀態更新時，叢集狀態都會備份至遠端儲存區。追隨者節點隨後可以直接從遠端儲存區擷取狀態，進而降低叢集管理員節點發布狀態的負擔。

若要啟用此功能，請在 `opensearch.yml` 中設定下列設定：

```yml
# Enable Remote cluster state publication
cluster.remote_store.publication.enabled: true
```

啟用此設定不會改變發布流程，追隨者節點在從遠端儲存區下載更新後的叢集狀態之前，
不會將確認回傳給叢集管理員節點。

您必須啟用遠端叢集狀態功能，遠端發布才能運作。若要修改遠端發布的行為，可以使用下列路由表儲存庫設定，這些設定包含遠端叢集狀態中每個索引的分片配置詳細資訊：

```yml
# Remote routing table repository settings
node.attr.remote_store.routing_table.repository: my-remote-routing-table-repo
node.attr.remote_store.repository.my-remote-routing-table-repo.type: s3
node.attr.remote_store.repository.my-remote-routing-table-repo.settings.bucket: <Bucket Name 3>
node.attr.remote_store.repository.my-remote-routing-table-repo.settings.region: <Bucket region>
```

您不必為狀態與路由使用不同的遠端儲存區儲存庫，因為狀態與路由都可以使用相同的儲存庫設定。

若要設定遠端發布，請使用下列叢集設定。

設定 | 預設  | 說明
:--- |:---| :---
`cluster.remote_store.state.read_timeout` | 20s | 在追隨者節點上等待遠端狀態下載完成的時間長度。
`cluster.remote_store.state.path.prefix` | ""（空字串） | 要新增至 Blob 儲存區中索引中繼資料檔案的固定前置詞。
`cluster.remote_store.index_metadata.path_type` | `HASHED_PREFIX`  | 在 Blob 儲存區中建立索引中繼資料路徑時所使用的路徑類型。有效值為 `FIXED`、`HASHED_PREFIX` 和 `HASHED_INFIX`。
`cluster.remote_store.index_metadata.path_hash_algo` | `FNV_1A_BASE64 `  | 用於建構 Blob 儲存區中索引中繼資料路徑之前置詞或中置詞的演算法。當 `cluster.remote_store.index_metadata.path_type` 設定為 `HASHED_PREFIX` 或 `HASHED_INFIX` 時，會套用此設定。有效的演算法值為 `FNV_1A_BASE64` 和 `FNV_1A_COMPOSITE_1`。
`cluster.remote_store.routing_table.path.prefix` | ""（空字串） | 要為 Blob 儲存區中索引路由檔案新增的固定前置詞。
  
