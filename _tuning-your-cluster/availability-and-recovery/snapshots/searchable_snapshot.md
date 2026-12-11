---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "可搜尋快照"
parent: Snapshots
nav_order: 40
grand_parent: Availability and recovery
redirect_from: 
  - /opensearch/snapshots/searchable_snapshot/
---

# 可搜尋快照

可搜尋快照索引會在需要時即時（於搜尋時）從[快照儲存庫]({{site.url}}{{site.baseurl}}/opensearch/snapshots/snapshot-restore/#register-repository)讀取資料，而不是在還原時將所有索引資料下載至叢集儲存空間。由於索引資料在儲存庫中仍維持快照格式，因此可搜尋快照索引本質上為唯讀。任何寫入可搜尋快照索引的嘗試都會導致錯誤。

可搜尋快照功能採用多項技術，例如在叢集節點中快取經常使用的資料分段，並從叢集節點中移除最少使用的資料分段，以便為經常使用的資料分段騰出空間。從區塊儲存空間上的快照下載的資料分段，會與叢集節點的一般索引存放在一起。因此，叢集節點的運算容量會由編製索引、本機搜尋，以及位於低成本物件儲存空間（例如 Amazon Simple Storage Service (Amazon S3)）之快照上的資料分段共同分擔。雖然叢集節點資源的使用效率大幅提升，但大量的工作會使快照搜尋變得更慢、更耗時。節點的本機儲存空間也會用於快取快照資料。

## 設定節點以使用可搜尋快照

使用可搜尋快照功能的節點必須具備 `warm` 節點角色。在 OpenSearch 2.x 中，這些節點使用的是 `search` 角色。
{: .important}

若要設定可搜尋快照功能，請在您的 `opensearch.yml` 檔案中建立節點，並將節點角色定義為 `warm`。您也可以選擇為該節點設定 `cache.size` 屬性。

`warm` 節點會為快取保留儲存空間，以執行可搜尋快照查詢。若為僅具備 `warm` 角色的專用搜尋節點，此值預設為可用儲存空間的固定百分比 (80%)。在其他情況下，則需要使用 `node.search.cache.size` 設定來設定此值。

參數 | 類型 | 說明
:--- | :--- | :---
`node.search.cache.size` | 字串 | 以絕對位元組大小（例如 `7kb` 或 `6gb`）或磁碟總空間的百分比（例如 `10%`）指定快取大小。如需位元組大小單位的詳細資訊，請參閱[支援的單位]({{site.url}}{{site.baseurl}}/api-reference/units/)。

## 可搜尋快照索引設定

以下索引層級設定由 OpenSearch 針對可搜尋快照索引自動管理。這些設定屬於內部設定，使用者通常不會直接設定，但可以在索引中繼資料中檢視。

| 設定 | 類型 | 說明 |
|---------|------|-------------|
| `index.searchable_snapshot.repository` | 字串 | 指定儲存可搜尋快照的儲存庫。此值會在建立可搜尋快照索引時自動設定。 |
| `index.searchable_snapshot.snapshot_id.uuid` | 字串 | 建立可搜尋快照索引所使用之快照的 UUID。 |
| `index.searchable_snapshot.snapshot_id.name` | 字串 | 建立可搜尋快照索引所使用之快照的名稱。 |
| `index.searchable_snapshot.index.id` | 字串 | 快照中用於可搜尋快照索引的原始索引 ID。 |.


```yaml
node.name: snapshots-node
node.roles: [ warm ]
node.search.cache.size: 50gb
```

如果您執行的是 Docker，可以在您的 `docker-compose.yml` 檔案中加入 `- node.roles=warm` 這一行，以建立具備 `warm` 節點角色的節點：

```yaml
version: '3'
services:
  opensearch-node1:
    image: opensearchproject/opensearch:3.0.0
    container_name: opensearch-node1
    environment:
      - cluster.name=opensearch-cluster
      - node.name=opensearch-node1
      - node.roles=warm
      - node.search.cache.size=50gb
```

- k-NN 索引支援 NMSLIB 和 Faiss 引擎的可搜尋快照。

## 建立可搜尋快照索引

若要建立可搜尋快照索引，請使用[還原快照 API]({{site.url}}{{site.baseurl}}/opensearch/snapshots/snapshot-restore/#restore-snapshots) 並指定 `remote_snapshot` 儲存類型。

請求欄位 | 說明
:--- | :---
`storage_type` | `local` 表示所有快照中繼資料和索引資料都會下載至本機儲存空間。<br /><br > `remote_snapshot` 表示快照中繼資料會下載至叢集，但遠端儲存庫仍是索引資料的權威存放位置。資料會視需要下載並快取，以處理查詢。若要使用 `remote_snapshot` 類型還原快照，叢集中至少必須有一個節點設定為 `warm` 節點角色。<br /><br > 預設值為 `local`。

#### 範例請求

以下請求會將快照 `my-snapshot` 中的索引 `my-index` 還原為可搜尋快照：

````json
POST /_snapshot/my-repository/my-snapshot/_restore
{
  "storage_type": "remote_snapshot",
  "indices": "my-index"
}
````

如同所有快照還原請求，您可以包含或排除特定索引，或指定其他快照設定。如需詳細資訊，請參閱[還原快照 API]({{site.url}}{{site.baseurl}}/opensearch/snapshots/snapshot-restore/#restore-snapshots)。


## 列出索引

若要判斷某個索引是否為可搜尋快照索引，請尋找值為 `remote_snapshot` 的儲存類型：

```
GET /my-index/_settings?pretty
```

```json
{
  "my-index": {
    "settings": {
      "index": {
        "store": {
          "type": "remote_snapshot"
        }
      }
    }
  }
}
```

## 可能的使用案例

以下是可搜尋快照功能的可能使用案例：

- 能夠將索引從叢集式儲存空間卸載，同時保留搜尋這些索引的能力。
- 能夠在低成本媒體中保有大量可搜尋的索引。

## 已知限制

以下是可搜尋快照功能的已知限制：

- 從遠端儲存庫存取資料比讀取本機磁碟慢，因此搜尋查詢的延遲預期會較高。
- 許多遠端物件儲存服務會依擷取請求次數計費，因此使用者應密切監控所產生的任何費用。
- 搜尋遠端資料可能會影響在同一節點上執行之其他查詢的效能。對於效能關鍵型應用程式，我們建議使用者佈建具備 `warm` 角色的專用節點。
- 為了提升搜尋效能，請考慮在建立快照前，將索引[強制合併]({{site.url}}{{site.baseurl}}/api-reference/index-apis/force-merge/)為較少數量的分段。若要獲得最佳效能，請將索引強制合併為單一分段，但代價是需要在建立快照前耗用運算資源。
- 我們建議使用 `cluster.filecache.remote_data_ratio` 設定來設定遠端資料與本機磁碟快取大小的最大比例。對大多數工作負載而言，比例 5 是不錯的起點，可確保良好的查詢效能。如果比例過大，可能沒有足夠的磁碟空間來處理搜尋工作負載。如需遠端資料最大比例的詳細資訊，請參閱問題 [#11676](https://github.com/opensearch-project/OpenSearch/issues/11676)。
