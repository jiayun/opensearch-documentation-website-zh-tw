---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立叢集"
nav_order: 2
has_children: false
redirect_from:
  - /opensearch/cluster/
  - /tuning-your-cluster/cluster/
---

# 建立叢集

在深入了解 OpenSearch 以及搜尋與彙總資料之前，您必須先建立 OpenSearch 叢集。

OpenSearch 可以作為單節點或多節點叢集運作。這兩者的設定步驟大致上相當類似。本頁示範如何建立及設定多節點叢集，但只要稍作調整，您就可以依照相同的步驟建立單節點叢集。

若要依據您的需求建立及部署 OpenSearch 叢集，請務必了解節點探索與叢集形成的運作方式，以及控管它們的設定。

設計叢集的方式有很多種。下圖顯示一個基本架構，其中包含一個七節點叢集：三個專用叢集管理員節點（兩個符合叢集管理員資格的節點與一個選出的領導者）、三個資料節點，以及一個專用協調節點。

![多節點叢集架構圖]({{site.url}}{{site.baseurl}}/images/cluster.png)

先前的「master node」現在稱為叢集管理員節點。
{: .note }

### 節點

下表簡要說明各種節點類型。

節點類型 | 說明 | 生產環境最佳做法
:--- | :--- | :-- |
叢集管理員節點 | 管理叢集的整體運作，並追蹤叢集狀態。這包括建立與刪除索引、追蹤加入與離開叢集的節點、檢查叢集中每個節點的健康狀態（透過執行 ping 請求），以及將分片配置給節點。 | 在三個不同區域中配置三個專用叢集管理員節點，是幾乎所有生產環境使用案例的正確做法。此組態可確保您的叢集永遠不會失去法定人數（quorum）。除了某個節點故障或需要維護之外，其中兩個節點大部分時間都會處於閒置狀態。
符合叢集管理員資格的節點 | 透過投票程序，從這些節點中選出一個節點作為叢集管理員節點。 | 對於生產叢集，請確保您擁有專用的叢集管理員節點。若要建立專用節點類型，方法是將所有其他節點類型標記為 false。在此情況下，您必須將所有其他節點標記為不符合叢集管理員資格。
資料節點 | 儲存及搜尋資料。在本機分片上執行所有與資料相關的操作（編製索引、搜尋、彙總）。這些節點是叢集的工作節點，需要比任何其他節點類型更多的磁碟空間。 | 新增資料節點時，請讓它們在各區域之間保持平衡。例如，如果您有三個區域，請以三的倍數新增資料節點，每個區域一個。我們建議使用儲存空間與 RAM 容量較大的節點。
匯入節點 | 在將資料儲存到叢集之前預先處理資料。執行資料匯入管線，在將資料新增至索引之前轉換資料。 | 如果您計畫匯入大量資料並執行複雜的資料匯入管線，我們建議您使用專用的匯入節點。您也可以選擇將編製索引工作從資料節點卸載，讓資料節點專門用於搜尋與彙總。
協調節點 | 將用戶端請求委派給資料節點上的分片，收集結果並彙總成一個最終結果，然後將此結果傳回用戶端。 | 對於搜尋密集的工作負載，配置幾個專用的僅協調節點即可避免瓶頸。我們建議使用核心數盡可能多的 CPU。
動態節點 | 指派特定節點處理自訂工作，例如機器學習（ML）任務，以避免耗用資料節點的資源，因此不會影響任何 OpenSearch 功能。 
溫節點 | 提供[可搜尋快照]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/searchable_snapshot/)的存取。結合了快取常用分段、移除最少使用的資料分段等技術，以存取可搜尋快照索引（儲存在遠端長期儲存來源中，例如 Amazon Simple Storage Service [Amazon S3] 或 Google Cloud Storage）。 | 溫節點包含一個配置為快照快取的索引。因此，我們建議使用運算能力（CPU 與記憶體）高於儲存容量（硬碟）的專用節點。
搜尋節點 | 搜尋節點是僅託管搜尋副本分片的專用節點，有助於將搜尋工作負載與編製索引工作負載分開。 | 由於搜尋節點託管搜尋副本並處理搜尋流量，我們建議將其用於專用的記憶體最佳化執行個體。 

根據預設，每個節點都是符合叢集管理員資格的節點、資料節點、匯入節點與協調節點。決定節點數量、指派節點類型，以及為每種節點類型選擇硬體，都取決於您的使用案例。您必須考量各種因素，例如您希望保留資料的時間長度、文件的平均大小、典型工作負載（編製索引、搜尋、彙總）、預期的價格效能比、風險承受度等。

評估所有這些需求之後，我們建議您使用 [OpenSearch Benchmark](https://github.com/opensearch-project/opensearch-benchmark) 等基準測試工具佈建小型範例叢集，並以不同的工作負載與組態執行測試。比較並分析這些測試的系統與查詢指標，以設計最佳架構。

本頁示範如何使用不同的節點類型，並假設您擁有一個類似上圖的四節點叢集。

最佳做法是將來自外部來源（例如 [OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/dashboards/)、[OpenSearch Data Prepper]({{site.url}}{{site.baseurl}}/data-prepper/) 等）的流量，依下列可用性順序導向節點：匯入節點、協調節點、資料節點。我們不建議將流量直接傳送至叢集管理員節點。
{: .note}

## 先決條件

開始之前，您必須在所有節點上安裝及設定 OpenSearch。如需可用選項的相關資訊，請參閱[安裝 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/index/)。

完成後，使用 SSH 連線至每個節點，然後開啟 `config/opensearch.yml` 檔案。您可以在此檔案中設定叢集的所有組態。

## 步驟 1：為叢集命名

為叢集指定唯一的名稱。如果您未指定叢集名稱，預設會設為 `opensearch`。設定具描述性的叢集名稱很重要，尤其是當您想在單一網路中執行多個叢集時。

若要指定叢集名稱，請將下列這一行：

```yml
#cluster.name: my-application
```

變更為

```yml
cluster.name: opensearch-cluster
```

在所有節點上進行相同的變更，以確保它們會加入並形成叢集。

## 步驟 2：為叢集中的每個節點設定節點屬性

為叢集命名後，請為叢集中的每個節點設定節點屬性。

#### 叢集管理員節點

為您的叢集管理員節點命名。如果您未指定名稱，OpenSearch 會指派一個機器產生的名稱，使該節點難以監控及疑難排解。

```yml
node.name: opensearch-cluster_manager
```

即使此節點預設已設為 true，您也可以明確指定它為叢集管理員節點。將節點角色設為 `cluster_manager`，以便更容易識別叢集管理員節點。

```yml
node.roles: [ cluster_manager ]
```

#### 資料節點

將兩個節點的名稱分別變更為 `opensearch-d1` 和 `opensearch-d2`：

```yml
node.name: opensearch-d1
```

```yml
node.name: opensearch-d2
```

您可以將它們設為具備叢集管理員資格的資料節點，並同時用於匯入資料：

```yml
node.roles: [ data, ingest ]
```

您也可以指定想為資料節點設定的任何其他屬性。

#### 協調節點

將協調節點的名稱變更為 `opensearch-c1`：

```yml
node.name: opensearch-c1
```

每個節點預設都是協調節點，因此若要將此節點設為專用協調節點，請將 `node.roles` 設為空清單：

```yml
node.roles: []
```

## 步驟 3：將叢集繫結至特定 IP 位址

`network.bind_host` 定義用於繫結節點的 IP 位址。根據預設，OpenSearch 會在本機主機上接聽，這會將叢集限制為單一節點。您也可以使用 `_local_` 和 `_site_` 繫結至任何回送位址或站台本機位址，無論是 IPv4 或 IPv6：

```yml
network.bind_host: [_local_, _site_]
```

若要組成多節點叢集，請指定節點的 IP 位址：

```yml
network.bind_host: <IP address of the node>
```

請務必在您的所有節點上進行這些設定。

## 步驟 4：為叢集設定探索主機與初始叢集管理員節點

設定網路主機後，您需要設定探索主機，並指定用於初始叢集選舉的叢集管理員節點。請注意，這裡指定的是節點名稱，而不是 IP 位址、主機名稱或完整限定主機名稱。

例如，該設定如下所示：

```yml
cluster.initial_cluster_manager_nodes: ["opensearch-cluster_manager"]
```

Zen Discovery 是內建的預設機制，會使用[單點傳播](https://en.wikipedia.org/wiki/Unicast)來尋找叢集中的其他節點。

一般而言，您可以將所有具備叢集管理員資格的節點新增至 `discovery.seed_hosts` 陣列。節點啟動時，會尋找其他具備叢集管理員資格的節點，判斷哪一個是叢集管理員，然後請求加入叢集。

例如，`opensearch-cluster_manager` 的這一行大致如下：

```yml
discovery.seed_hosts: ["<private IP of opensearch-d1>", "<private IP of opensearch-d2>", "<private IP of opensearch-c1>"]
```

## 步驟 5：啟動叢集

完成組態設定後，請在所有節點上啟動 OpenSearch：

```bash
sudo systemctl start opensearch.service
```

從 tar 封存檔安裝 OpenSearch 不會自動以 `systemd` 建立服務。如果您收到類似 `Failed to start opensearch.service: Unit not found.` 的錯誤，請參閱[使用 `systemd` 將 OpenSearch 作為服務執行]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/tar/#run-opensearch-as-a-service-using-systemd)，了解如何建立並啟動服務。
{: .tip}

接著查看記錄檔，以了解叢集的形成情況：

```bash
less /var/log/opensearch/opensearch-cluster.log
```

在任一節點上執行下列 `_cat` 查詢，以查看組成叢集的所有節點：

```bash
curl -XGET https://<private-ip>:9200/_cat/nodes?v -u 'admin:<custom-admin-password>' --insecure
```

```
ip             heap.percent ram.percent cpu load_1m load_5m load_15m node.role cluster_manager name
x.x.x.x           13          61   0    0.02    0.04     0.05 mi        *      opensearch-cluster_manager
x.x.x.x           16          60   0    0.06    0.05     0.05 md        -      opensearch-d1
x.x.x.x           34          38   0    0.12    0.07     0.06 md        -      opensearch-d2
x.x.x.x           23          38   0    0.12    0.07     0.06 md        -      opensearch-c1
```

若要進一步了解並監控您的叢集，請使用 [CAT API]({{site.url}}{{site.baseurl}}/opensearch/catapis/)。

## （進階）步驟 6：設定分片配置感知或強制感知

若要進一步微調分片配置，您可以為分片配置感知或強制感知設定自訂節點屬性。

### 分片配置感知

您可以在 OpenSearch 節點上設定自訂節點屬性，以用於分片配置感知。例如，您可以在每個節點上設定 `zone` 屬性，以代表該節點所在的區域。您也可以使用 `zone` 屬性，確保主要分片及其副本分片以平衡的方式配置於可用且不同的區域。在此情境中，每個區域的分片複本數上限將等於 `ceil (number_of_shard_copies/number_of_distinct_zones)`。

根據預設，OpenSearch 會將單一分片的分片複本配置於不同節點。當只有 1 個區域可用時（例如發生區域故障後），OpenSearch 會將副本分片配置到唯一剩餘的區域——在計算每個區域允許的分片複本數上限時，它只會考慮可用的區域（屬性值）。

例如，如果您的索引共有 5 個分片複本（1 個主要分片和 4 個副本），且節點分布於 3 個不同區域，則 OpenSearch 會執行下列動作來配置全部 5 個分片複本：

- 每個區域配置不超過 2 個分片，因此需要在 2 個區域中至少有 2 個節點。
- 將最後一個分片配置於第三個區域，第三個區域至少需要 1 個節點。

或者，如果第一個區域有 3 個節點，其餘每個區域各有 1 個節點，則 OpenSearch 會配置：

- 在第一個區域配置 2 個分片複本。
- 在其餘 2 個區域各配置 1 個分片複本。

由於節點不足，最後一個分片複本將維持未配置狀態。

透過分片配置感知，如果某個區域中的節點故障，您可以確信副本分片已分散到其他區域，這增加了一層容錯能力，確保您的資料能在區域故障後存續。

若要設定分片配置感知，請分別將區域屬性新增至 `opensearch-d1` 和 `opensearch-d2`：

```yml
node.attr.zone: zoneA
```

```yml
node.attr.zone: zoneB
```

更新叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.awareness.attributes": "zone"
  }
}
```

您也可以將多個屬性以逗號分隔的字串提供，藉此對分片配置感知使用多個屬性，例如 `zone,rack`。

您可以使用 `persistent` 或 `transient` 設定。我們建議使用 `persistent` 設定，因為它在叢集重新開機後仍會保留。暫時性設定在叢集重新開機後不會保留。

分片配置感知會嘗試將主要分片與副本分片分散於多個區域。但是，如果只有一個區域可用（例如發生區域故障後），OpenSearch 會將副本分片配置到唯一剩餘的區域。

### 強制感知

另一種做法是即使某個區域無法使用，仍維持每個區域的分片複本數上限不變。這稱為 _強制感知_。OpenSearch 會使用 `force.zone.values` 設定中指定的所有區域值來計算此上限，包括沒有可用節點的區域。

若要設定強制感知，請為區域屬性指定所有可能的值：

```json
PUT _cluster/settings
{
  "persistent": {
    "cluster.routing.allocation.awareness.attributes": "zone",
    "cluster.routing.allocation.awareness.force.zone.values":["zoneA", "zoneB"]
  }
}
```

如此一來，若某個區域故障，強制感知不會將遺失的副本配置到其餘區域。叢集會改為進入黃色狀態，並僅在故障區域中的節點恢復上線後才配置副本。

在我們的雙區域架構中，如果 `opensearch-d1` 和 `opensearch-d2` 的使用率低於 50%，就可以使用配置感知，讓兩者各自都有足夠的儲存容量，在同一區域中配置副本。
如果情況並非如此，且 `opensearch-d1` 和 `opensearch-d2` 沒有足夠容量容納所有主要分片與副本分片，則可以使用強制感知。此方法有助於確保發生故障時，OpenSearch 不會讓最後剩餘的區域超載，並因儲存空間不足而導致叢集鎖死。

要選擇配置感知或強制感知，取決於您在每個區域中可能需要多少空間來平衡主要分片與副本分片。

### 強制副本數量

若要強制分片平均分散到所有區域並避免熱點，您可以將 `routing.allocation.awareness.balance` 屬性設為 `true`。您可以在 opensearch.yml 檔案中設定此設定，也可以使用叢集更新設定 API 動態更新：

```json
PUT _cluster/settings
{
  "persistent": {
    "cluster": {
      "routing.allocation.awareness.balance": "true"
    }
  }
}
```

`routing.allocation.awareness.balance` 設定預設為 false。設為 `true` 時，索引的分片總數必須是任一感知屬性最高計數的倍數。例如，假設組態中有兩個感知屬性&mdash;區域與機架 ID。假設有兩個區域與三個機架 ID。區域數量與機架 ID 數量兩者中的最高計數為三。因此，分片數量必須是三的倍數。若不是，OpenSearch 會擲回驗證例外狀況。

`routing.allocation.awareness.balance` 僅在已設定 `cluster.routing.allocation.awareness.attributes` 與 `cluster.routing.allocation.awareness.force.zone.values` 時才會生效。
{: .note}

`routing.allocation.awareness.balance` 適用於所有建立或更新索引的作業。例如，假設您在具區域感知的設定中，執行一個包含三個節點與三個區域的叢集。若您嘗試建立含一個副本的索引，或將索引的設定更新為一個副本，該嘗試會因驗證例外狀況而失敗，因為分片數量必須是三的倍數。同樣地，若您嘗試建立含一個分片且沒有副本的索引範本，也會因相同原因而失敗。不過，在上述所有作業中，若您將分片數量設為一、副本數量設為二，分片總數即為三，嘗試就會成功。

## （進階）步驟 7：設定熱溫架構

您可以設計熱溫架構：先將資料編製索引到熱節點（快速且昂貴），經過一段時間後再將資料移至溫節點（緩慢且便宜）。

若您分析的是很少更新的時間序列資料，且希望將較舊的資料移至較便宜的儲存空間，此架構會是不錯的選擇。

此架構有助於節省儲存成本。您不必增加熱節點數量並使用快速但昂貴的儲存空間，而是可以為不常存取的資料新增溫節點。

若要設定熱溫儲存架構，請分別將 `temp` 屬性新增至 `opensearch-d1` 與 `opensearch-d2`：

```yml
node.attr.temp: hot
```

```yml
node.attr.temp: warm
```

您可以將屬性名稱與值設為任何內容，只要所有熱節點與溫節點保持一致即可。

若要將索引 `newindex` 新增至熱節點：

```json
PUT newindex
{
  "settings": {
    "index.routing.allocation.require.temp": "hot"
  }
}
```

請查看 `newindex` 的以下分片配置：

```json
GET _cat/shards/newindex?v
index     shard prirep state      docs store ip         node
new_index 2     p      STARTED       0  230b 10.0.0.225 opensearch-d1
new_index 2     r      UNASSIGNED
new_index 3     p      STARTED       0  230b 10.0.0.225 opensearch-d1
new_index 3     r      UNASSIGNED
new_index 4     p      STARTED       0  230b 10.0.0.225 opensearch-d1
new_index 4     r      UNASSIGNED
new_index 1     p      STARTED       0  230b 10.0.0.225 opensearch-d1
new_index 1     r      UNASSIGNED
new_index 0     p      STARTED       0  230b 10.0.0.225 opensearch-d1
new_index 0     r      UNASSIGNED
```

在此範例中，所有主要分片都配置到 `opensearch-d1`，也就是我們的熱節點。所有副本分片都未指派，因為我們強制此索引只能配置到熱節點。

若要將索引 `oldindex` 新增至溫節點：

```json
PUT oldindex
{
  "settings": {
    "index.routing.allocation.require.temp": "warm"
  }
}
```

`oldindex` 的分片配置：

```json
GET _cat/shards/oldindex?v
index     shard prirep state      docs store ip        node
old_index 2     p      STARTED       0  230b 10.0.0.74 opensearch-d2
old_index 2     r      UNASSIGNED
old_index 3     p      STARTED       0  230b 10.0.0.74 opensearch-d2
old_index 3     r      UNASSIGNED
old_index 4     p      STARTED       0  230b 10.0.0.74 opensearch-d2
old_index 4     r      UNASSIGNED
old_index 1     p      STARTED       0  230b 10.0.0.74 opensearch-d2
old_index 1     r      UNASSIGNED
old_index 0     p      STARTED       0  230b 10.0.0.74 opensearch-d2
old_index 0     r      UNASSIGNED
```

在此情況下，所有主要分片都配置到 `opensearch-d2`。同樣地，所有副本分片都未指派，因為我們只有一個溫節點。

常見的做法是設定您的[索引範本]({{site.url}}{{site.baseurl}}/opensearch/index-templates/)，將 `index.routing.allocation.require.temp` 值設為 `hot`。如此一來，OpenSearch 會將您最新的資料儲存在熱節點上。

接著，您可以使用 [Index State Management (ISM)]({{site.url}}{{site.baseurl}}/im-plugin/) 外掛程式定期檢查索引的存在時間，並指定要對其執行的動作。例如，當索引達到特定存在時間時，將 `index.routing.allocation.require.temp` 設定變更為 `warm`，以自動將資料從熱節點移至溫節點。

## 後續步驟

若您使用 Security 外掛程式，先前對 `_cat/nodes?v` 發出的請求可能已因初始化錯誤而失敗。如需使用 Security 外掛程式的完整指引，請參閱[安全性組態]({{site.url}}{{site.baseurl}}/security/configuration/index/)。

如需本指南中提及之所有 OpenSearch 設定的完整文件，請參閱[設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/)。
{: .note}
