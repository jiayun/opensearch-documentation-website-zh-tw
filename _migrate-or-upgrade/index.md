---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "遷移或升級"
has_children: true
has_toc: false
permalink: /migrate-or-upgrade/
redirect_from:
  - /migrate-or-upgrade/index/
  - /upgrade-opensearch/index/
  - /upgrade-or-migrate/
  - /upgrade-to/index/
  - /upgrade-to/
  - /upgrade-to/upgrade-to/
  - /install-and-configure/upgrade-opensearch/index/
  - /install-and-configure/upgrade-opensearch/
  - /upgrade-to/docker-upgrade-to/
  - /upgrade-to/dashboards-upgrade-to/
nav_exclude: true
---

# 遷移或升級 OpenSearch

OpenSearch 專案會定期發布更新，其中包含新功能、改進項目及錯誤修正。OpenSearch 採用[語意化版本控制](https://semver.org/)，這表示破壞性變更只會在主要版本之間引入。若要了解即將推出的功能和修正，請查看 GitHub 上的 [OpenSearch 專案藍圖](https://github.com/orgs/opensearch-project/projects/206)。若要檢視先前版本的清單，或進一步了解 OpenSearch 如何使用版本控制，請參閱[發布時程與維護政策](https://opensearch.org/releases.html)。

升級或遷移 OpenSearch 對於維持最佳效能、安全性以及取用最新功能至關重要。無論您是要升級現有的 OpenSearch 部署，還是從 Elasticsearch OSS 等其他系統遷移，選擇正確的方法都是順利轉換的關鍵。

本頁概述升級規劃指引以及四種支援的方法：滾動升級、快照與還原、遠端重新編製索引，以及使用 Migration Assistant。

---

## 開始之前

在對叢集進行任何變更之前，請花時間規劃整個流程：

- 升級流程需要多久時間？
- 您的系統能否容許停機？
- 您是否能在預備（staging）環境中進行測試？

請務必：

- 查看[破壞性變更]({{site.url}}{{site.baseurl}}/breaking-changes/)。
- 查看[版本歷程]({{site.url}}{{site.baseurl}}/version-history/)，了解每個版本的變更內容。
- 檢查[外掛程式相容性]({{site.url}}{{site.baseurl}}/install-and-configure/plugins/#available-plugins)。
- 查看 [OpenSearch 工具相容性對照表]({{site.url}}{{site.baseurl}}/tools/index/#compatibility-matrices)。
- 備份[組態檔案](#backing-up-configuration-files)。
- 建立[快照](#creating-a-snapshot)。

升級前請停止非必要的編製索引作業。
{: .tip}

---

## 遷移與升級方法

OpenSearch 支援下列遷移與升級方法。

### 滾動升級

一次升級一個節點，同時維持叢集正常運作。

**優點**：
- 停機時間極短。
- 不需要新的基礎架構。

**缺點**：
- 僅支援相鄰的主要版本。
- 版本差距較大時需要多次升級循環。
- 可能需要重新編製索引。
- 可能需要手動重新編製索引，才能完全相容所有功能。

[執行滾動升級]({{site.url}}{{site.baseurl}}/migrate-or-upgrade/rolling-upgrade/)。

---

### 快照與還原

為目前的叢集建立快照，並還原至新的 OpenSearch 版本。

**優點**：
- 支援大型資料集與冷儲存空間。
- 由於原始叢集未受影響，因此可以回復至原本狀態。不過，若未部署變更資料擷取（CDC）解決方案，可能會遺失資料。

**缺點**：
- 需要停機或 CDC 解決方案。
- 需要佈建新的叢集。
- 可能需要手動重新編製索引，才能完全相容所有功能。

[開始使用快照與還原]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/)。

---

### Migration Assistant

Migration Assistant 提供自動化程度最高、最具韌性的升級途徑。

**優點**：
- 可處理跨多個版本的升級，讓您順暢地跨越多個版本進行升級。
- 即時資料擷取可將停機時間降至極低甚至為零，確保遷移期間的資料一致性。
- 若在升級期間或之後發生問題，可以還原變更。

**缺點**：
- 需要額外的設定。
- 需要額外的基礎架構。

[開始使用 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/)。

---

### 遠端重新編製索引

將舊叢集中的資料重新編製索引至新的 OpenSearch 叢集。

**優點**：
- 無需停機。
- 支援大幅度的版本跳躍。

**缺點**：
- 速度較慢，且耗用較多資源。
- 可能降低來源叢集的效能。

請參閱 [Reindex API 文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/)以進一步了解。

---

## 其他考量事項

在執行您選擇的遷移或升級方法之前，請先查看下列相容性需求。

### 查看 OpenSearch 工具相容性對照表

如果您的 OpenSearch 叢集會與環境中的其他服務（例如 Logstash 或 Beats）互動，則應查看 [OpenSearch 工具相容性對照表]({{site.url}}{{site.baseurl}}/tools/index/#compatibility-matrices)，以判斷其他元件是否也需要升級。

### 查看外掛程式相容性

查看您的外掛程式，以判斷其與目標 OpenSearch 版本的相容性。您可以在 GitHub 上的 [OpenSearch Project](https://github.com/opensearch-project) 儲存庫中找到 OpenSearch 專案的官方外掛程式。如果您使用任何第三方外掛程式，則應查看這些外掛程式的文件，以判斷其是否相容。

前往[可用的外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/plugins/#available-plugins)查看參考表格，其中列出了隨附 OpenSearch 外掛程式的版本相容性。

外掛程式的主要、次要和修補版本必須與 OpenSearch 的主要、次要和修補版本相符，才能相容。例如，外掛程式版本 2.3.0.x 僅適用於 OpenSearch 2.3.0。
{: .important}

---

## 備份組態檔案

從下列路徑備份重要檔案，例如 `opensearch.yml`、外掛程式組態與 TLS 憑證：

- `opensearch/config`
- `opensearch-dashboards/config`

請參閱[此安全性組態指引]({{site.url}}{{site.baseurl}}/security/configuration/security-admin/#a-word-of-caution)。

---

## 建立快照

建議您使用[快照]({{site.url}}{{site.baseurl}}/opensearch/snapshots/index/)備份叢集狀態與索引。若您需要將叢集復原至原始版本，升級前建立的快照可作為還原點。

您可以將快照儲存在外部儲存空間，例如掛載的網路檔案系統（NFS）或下表所列的雲端儲存解決方案，以進一步降低資料遺失的風險。

| 儲存庫 | 外掛程式 |
| --- | --- |
| [Amazon S3](https://aws.amazon.com/s3/) | [repository-s3](https://github.com/opensearch-project/OpenSearch/tree/{{site.opensearch_version}}/plugins/repository-s3) |
| [Google Cloud Storage](https://cloud.google.com/storage) | [repository-gcs](https://github.com/opensearch-project/OpenSearch/tree/{{site.opensearch_version}}/plugins/repository-gcs) |
| [HDFS](https://hadoop.apache.org/) | [repository-hdfs](https://github.com/opensearch-project/OpenSearch/tree/{{site.opensearch_version}}/plugins/repository-hdfs) |
| [Azure Blob Storage](https://azure.microsoft.com/en-us/products/storage/blobs) | [repository-azure](https://github.com/opensearch-project/OpenSearch/tree/{{site.opensearch_version}}/plugins/repository-azure) |

---

## 索引相容性參考

OpenSearch 將資料儲存在 Lucene 索引中，且每個 OpenSearch 主要版本都建置在不同的 Lucene 主要版本之上：OpenSearch 1.x 建置於 Lucene 8，2.x 建置於 Lucene 9，3.x 建置於 Lucene 10。

叢集能否讀取現有索引，取決於建立該索引的 OpenSearch 或 Elasticsearch 版本。每個 OpenSearch 主要版本都能讀取由前一個主要版本建立的索引：

- OpenSearch 1.x 可讀取由 Elasticsearch 6.0 至 7.10.2 建立的索引。
- OpenSearch 2.x 可讀取由 Elasticsearch 7.0 至 7.10.2 以及 OpenSearch 1.x 建立的索引。
- OpenSearch 3.x 可讀取由 OpenSearch 2.x 建立的索引。

若要使用由較早版本建立的索引，請在升級前，於能夠讀取該索引的叢集中將其重新編製索引。OpenSearch 無法還原由 Elasticsearch 7.11 或更新版本建立的索引，即使這些索引使用相同的 Lucene 主要版本也一樣。若要從這些版本遷移，請使用 [Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/is-migration-assistant-right-for-you/#supported-migration-paths)。

下表列出每個 OpenSearch 與 Elasticsearch 版本所建置的 Lucene 版本。破折號（---）表示該產品沒有任何版本使用所列的 Lucene 版本。

| Lucene 版本 | OpenSearch 版本 | Elasticsearch 版本 |
| :--- | :--- | :--- |
| 10.6.0 | 3.10.0--3.10.1 | --- |
| 10.5.1 | 3.9.0 | 9.5 |
| 10.5.0 | 3.8.0 | 9.5 |
| 10.4.0 | 3.7.0<br>3.6.0 | 9.4 |
| 10.3.2 | 3.5.0<br>3.4.0 | 9.3 |
| 10.3.1 | 3.3.x | 9.2 |
| 10.2.2 | 3.2.0 | 9.1 |
| 10.2.1 | 3.1.0 | --- |
| 10.1.0 | 3.0.0 | 9.0 |
| 9.12.3 | 2.19.4--2.19.7 | --- |
| 9.12.2 | 2.19.3 | 8.19 |
| 9.12.1 | 2.19.0--2.19.2 | 8.18 |
| 9.12.0 | 2.18.0 | 8.17<br>8.16 |
| 9.11.1 | 2.17.x<br>2.16.0 | 8.15 |
| 9.10.0 | 2.15.0<br>2.14.0<br>2.13.0 | 8.14<br>8.13 |
| 9.9.2 | 2.12.0 | --- |
| 9.7.0 | 2.11.1<br>2.9.0 | 8.9.0 |
| 9.6.0 | 2.8.0 | 8.8.0 |
| 9.5.0 | 2.7.0<br>2.6.0 | 8.7.0 |
| 9.4.2 | 2.5.0<br>2.4.1 | 8.6 |
| 9.4.1 | 2.4.0 | --- |
| 9.4.0 | --- | 8.5 |
| 9.3.0 | 2.3.0<br>2.2.x | 8.4 |
| 9.2.0 | 2.1.0 | 8.3 |
| 9.1.0 | 2.0.x | 8.2 |
| 9.0.0 | --- | 8.1<br>8.0 |
| 8.11.1 | --- | 7.17 |
| 8.10.1 | 1.3.x<br>1.2.x | 7.16 |
| 8.9.0 | 1.1.0 | 7.15<br>7.14 |
| 8.8.2 | 1.0.0 | 7.13 |
| 8.8.0 | --- | 7.12 |
| 8.7.0 | --- | 7.11<br>7.10 |
| 8.6.2 | --- | 7.9 |
| 8.5.1 | --- | 7.8<br>7.7 |
| 8.4.0 | --- | 7.6 |
| 8.3.0 | --- | 7.5 |
| 8.2.0 | --- | 7.4 |
| 8.1.0 | --- | 7.3 |
| 8.0.0 | --- | 7.2<br>7.1 |
| 7.7.3 | --- | 6.8 |
