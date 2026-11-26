---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Migration Assistant 適合您嗎？"
nav_order: 10
permalink: /migration-assistant/is-migration-assistant-right-for-you/
redirect_from:
  - /migration-assistant/overview/is-migration-assistant-right-for-you/
  - /migration-assistant/migration-paths/
---

<!-- vale off -->
# Migration Assistant 適合您嗎？
<!-- vale on -->
Migration Assistant 是否適合您，取決於您的遷移路徑、停機時間目標，以及您希望自行負責多少平台工作。

Migration Assistant 專為需要**以工作流程驅動的遷移平台**，而非一次性升級程序的團隊所設計。在下列情況下特別實用：

- 您需要在單一步驟中跨越一個或多個主要版本進行遷移。
- 您希望在切換前驗證目標。
- 您需要具備重試與進度追蹤功能、可重複執行的回填流程。
- 您需要使用 Capture and Replay 的零停機選項。

與傳統升級方法相比，Migration Assistant 減少了在建立快照、變更中繼資料、回填、驗證與切換之間所需的手動協調工作。

## 遷移概念

如果您是 Migration Assistant 的新手，會反覆看到幾個術語。[遷移階段概觀]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/)說明了它們如何相互搭配。最簡短的定義如下：

- **回填（Backfill）** -- 從快照大量遷移歷史文件。適用於計畫性停機與零停機遷移。
- **Reindex-from-Snapshot (RFS)** -- Migration Assistant 用於回填的機制。RFS 從物件儲存空間中的快照讀取分片資料，而不是查詢運作中的來源叢集，因此具有良好的擴充性，並能避免對來源造成負載。
- **Capture and Replay** -- 零停機路徑，會透過代理伺服器擷取來源的即時寫入，將其緩衝至 Kafka，並在回填趕上進度後，對目標重播這些寫入。
- **遷移階段** -- 工作流程依序執行的步驟：評估、部署、遷移中繼資料、回填、選用的 Capture and Replay、驗證，以及將流量切換至目標。

## 支援的遷移路徑

下列矩陣顯示哪些來源版本可以直接遷移至哪些 OpenSearch 目標版本。

| 來源版本 | OpenSearch 1.x | OpenSearch 2.x | OpenSearch 3.x |
|:---------------|:--------------:|:--------------:|:--------------:|
| Elasticsearch 1.x--2.x | 是* | 是* | 是* |
| Elasticsearch 5.x--7.x | 是 | 是 | 是 |
| Elasticsearch 8.x | 否 | 是 | 是 |
| OpenSearch 1.x--2.x | 否 | 是 | 是 |
| Apache Solr 6.x--9.x | 否 | 否 | 是* |

\* 僅限回填---這些來源版本不支援 Capture and Replay。

### 特定版本注意事項

**Elasticsearch 6.x**：Elasticsearch 6.x 通常使用單一類型索引，但升級過或舊有的資料集仍可能包含需要決定類型處理方式的對應。請先執行中繼資料評估；只有在評估回報多類型對應問題時，才設定 `multiTypeBehavior`。

**Elasticsearch 8.x**：已支援，並為分支後的功能提供相容性支援。部分 8.x 專屬功能可能沒有對等的 OpenSearch 功能。請先測試中繼資料遷移。

**Apache Solr 6.x--9.x**：僅支援回填遷移方式（不支援 Capture and Replay）。Migration Assistant 會自動偵測來源是 SolrCloud 還是獨立模式。如需詳細資訊，請參閱 [Solr 遷移]({{site.url}}{{site.baseurl}}/migration-assistant/solr-migration/)。

## 支援的平台

下表列出支援的來源與目標平台。

| 平台 | 來源 | 目標 |
|:---------|:-------|:-------|
| 自行管理（內部部署） | 是 | 是 |
| 在雲端供應商上自行管理（例如 Amazon EC2 或 GCP Compute Engine） | 是 | 是 |
| Amazon OpenSearch Service | 是 | 是 |
| [Amazon OpenSearch Serverless NextGen]({{site.url}}{{site.baseurl}}/migration-assistant/amazon-opensearch-serverless/) | 否 | 是 |
| 其他代管的 OpenSearch 或 Elasticsearch 服務 | 是 | 是 |
| Apache Solr（SolrCloud/獨立模式） | 是 | 否 |

## 部署選項

Migration Assistant 在 Kubernetes 上執行，可部署至下列平台：

- Amazon EKS：AWS 上建議的正式環境路徑，包含啟動程序自動化、Pod 身分識別、映像檔複製、快照輔助工具，以及 Amazon CloudWatch 整合。
- Google Kubernetes Engine (GKE)：GCP 上建議的正式環境路徑，包含用於叢集的 Terraform 模組、VPC 網路、Cloud Storage 快照，以及 Workload Identity Federation for GKE。
- 任何其他 Kubernetes 叢集：適用於您自行管理平台（於任何雲端）或在本機評估 Migration Assistant 的情況。

在每種情況下，遷移引擎都相同。差別在於周邊平台有多少部分已為您準備好。

## 元件支援

下表列出 Migration Assistant 可自動遷移的元件，以及需要手動遷移的元件。

| 元件 | 支援 | 建議 |
|:----------|:----------|:---------------|
| 文件 | 是 | 使用 RFS（回填）或 Capture and Replay 遷移 |
| 索引設定 | 是 | 自動遷移 |
| 索引對應 | 是 | 自動遷移 |
| 索引範本 | 是 | 自動遷移 |
| 元件範本 | 是 | 自動遷移 |
| 別名 | 是 | 自動遷移 |
| 資料串流 | 否 | 在目標上手動重新建立 |
| ISM/ILM 政策 | 否 | 在目標上手動重新建立 |
| 安全性組態 | 否 | 在目標上另行設定 |
| Kibana/Dashboards 物件 | 否 | 使用 Dashboards UI 匯出/匯入 |
| 資料匯入管線 | 否 | 手動重新建立 |
| 叢集設定 | 否 | 另行設定 |

## 檢查清單

使用此檢查清單判斷 Migration Assistant 是否適合您：

- 您是否要在單一步驟中跨越一個或多個主要版本進行遷移？
- 您是否需要以最短或零停機時間維持高服務可用性？
- 您是否需要在切換前驗證新的 OpenSearch 叢集？
- 您是否正在尋找可遷移索引設定與其他中繼資料的工具？
- 您是否需要具備暫停、繼續及檢查點復原功能的高效能回填解決方案？
- 您是否要從 Apache Solr 遷移，且需要以快照為基礎的回填解決方案？

如果上述大多數問題您的回答都是「是」，Migration Assistant 很可能就是合適的解決方案。

如果您也需要部署工具來為遷移準備雲端環境，請使用代管雲端路徑（AWS 上的 Amazon EKS 或 GCP 上的 GKE）。

## 假設與限制

Migration Assistant 有下列假設與限制。

### Reindex-from-Snapshot

針對 Elasticsearch 與 OpenSearch 來源：

- 來源叢集必須安裝適用於您物件儲存空間的快照儲存庫外掛程式：Amazon S3 使用 [`repository-s3`](https://opensearch.org/docs/latest/tuning-your-cluster/availability-and-recovery/snapshots/snapshot-restore/#amazon-s3)，Google Cloud Storage 使用 `repository-gcs`。Elasticsearch 8.0 及更新版本已內建這兩個外掛程式。Elasticsearch 7.x 及更早版本，以及所有 OpenSearch 版本，都需要在每個來源節點上安裝外掛程式。
- 預設支援最大 **80 GiB** 的分片。此限制可以提高，以支援更大的分片，上限取決於您的節點儲存空間。在 Amazon EKS 上，AWS GovCloud 區域限制為 80 GiB。
- 不支援使用 `zstd` 或 `zstd_no_dict` 編解碼器（OpenSearch 2.9+）之索引的快照---請先使用 `default` 或 `best_compression` 重新編製索引。

針對 Apache Solr 來源：

- 來源叢集必須安裝 [Solr S3 備份外掛程式](https://solr.apache.org/guide/solr/latest/deployment-guide/backup-restore.html#s3backuprepository)，並在 `solr.xml` 中設定備份儲存庫。Solr 會將備份直接寫入 S3，Migration Assistant 再從該處讀取。如需完整的先決條件清單，請參閱 [Solr 回填指南]({{site.url}}{{site.baseurl}}/migration-assistant/solr-migration/solr-backfill-guide/)。
- Solr 備份儲存庫必須使用 Amazon S3（`s3://`）或本機檔案路徑（`file://`）。Solr 不支援 Google Cloud Storage（`gs://`）備份，即使 Migration Assistant 在 Google Kubernetes Engine (GKE) 上執行亦然。此限制僅適用於 Solr 來源；Elasticsearch 與 OpenSearch 來源支援 Google Cloud Storage 快照。

### Capture and Replay

Capture and Replay 有下列限制：

- 自動產生的文件 ID 在重播期間**不會保留**---用戶端必須明確提供文件 ID，以維持來源與目標之間的一致性。
- 建議僅對傳入流量 **< 4 TB/天** 的工作負載使用即時擷取。

### 網路

適用下列網路需求：

- Kubernetes 叢集必須能透過網路連線至來源與目標叢集。
- 來源與目標叢集必須允許來自遷移叢集的傳入流量。在 Amazon EKS 上，請設定來源與目標的安全群組，以允許來自 EKS 叢集安全群組的流量。在 GKE 上，請設定防火牆規則或私人網路連線，以允許來自遷移叢集 IP 範圍的流量。如需 GKE 私人網路選項的詳細資訊，請參閱 [GKE 上的私人網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)。

## 遷移前檢查清單

開始遷移前，請完成下列步驟：

- 確認來源與目標版本位於前述的相容性矩陣中。
- 找出不支援的元件，並規劃手動遷移。
- 使用索引允許清單規劃索引範圍。
- 先以 1--2 個具代表性的索引子集進行測試。
- 確認是否存在多類型索引（ES 5.x 與 6.x）。
