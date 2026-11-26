---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "架構"
nav_order: 15
permalink: /migration-assistant/architecture/
redirect_from:
  - /migration-assistant/overview/architecture/
---

# Migration Assistant 架構

Migration Assistant 採用以下運作模式：

1. 您在工作流程組態中描述遷移作業。
2. Workflow CLI 將工作流程組態提交至 Kubernetes。
3. Kubernetes 與 Argo Workflows 建立每個階段所需的 Pod 與服務。
4. 您觀察進度、核准需要審核的步驟、驗證結果，並將流量切換至目標。

在內部，工作流程由 [Argo Workflows](https://argoproj.github.io/workflows/) 執行，但您是透過 Migration Console 與 Workflow CLI 操作 Migration Assistant，而不是直接操作 Argo。

下圖顯示典型的 Migration Assistant 部署。遷移架構在各種 Kubernetes 發行版本中皆一致。在受管理的雲端平台上部署時，例如 AWS 上的 Amazon Elastic Kubernetes Service (EKS) 與 GCP 上的 Google Kubernetes Engine (GKE)，會包含額外的供應商專屬整合，用於身分識別、網路、容器映像檔與可觀測性。

![Migration Assistant 架構]({{site.url}}{{site.baseurl}}/images/migration-assistant/k8s-architecture.svg)

## 系統層

Migration Assistant 將職責區分為兩層。您只需描述一次遷移作業，平台便會以受管理的工作負載執行：

- 管理遷移工作流程的控制平面。
- 執行快照建立、中繼資料遷移、回填、擷取與重播作業的資料平面。

## 控制平面

下表列出控制平面元件。

| 元件 | 說明 |
|:----------|:------------|
| **Migration Console** | 您執行 `console` 與 `workflow` 命令的 Pod |
| **Workflow CLI** | 用於組態、提交、核准與狀態查看的主要介面 |
| **Argo Workflows** | 負責排定任務順序、重試失敗作業並追蹤狀態的工作流程引擎 |
| **Kubernetes** | 負責排程 Pod、建立服務、管理密鑰並清除資源的平台 |

## 資料平面

下表列出資料平面元件。

| 元件 | 說明 |
|:----------|:------------|
| **Reindex-from-Snapshot (RFS)** | 高效能回填引擎，直接從快照讀取 Lucene 分段，而不是透過來源叢集 API 讀取文件。 |
| **中繼資料遷移** | 傳輸索引設定、對應、範本與別名。 |
| **Capture Proxy** | 在零停機遷移期間，將即時流量記錄至 Apache Kafka。 |
| **Traffic Replayer** | 對目標叢集重播所擷取的流量，使其保持同步。 |
| **Strimzi** | 為 Capture and Replay 工作流程管理 Apache Kafka。 |
| **可觀測性堆疊** | 提供與 Prometheus 相容的指標、記錄檔與儀表板。受管理的雲端部署可將可觀測性堆疊延伸至供應商的監控服務，例如 EKS 上的 Amazon CloudWatch。 |

## 遷移流程概觀

架構圖中每個編號節點都對應遷移流程中的一個步驟。

### 步驟 1：用戶端流量導向現有叢集

用戶端流量照常流向來源叢集。如果您使用 Capture and Replay 執行零停機遷移，Kubernetes Service 會透過 capture proxy 群組路由流量，由其將請求轉送至來源，同時將請求記錄至 Kafka。

### 步驟 2：Capture proxy 將流量複寫至 Kafka

Capture proxy 將流量轉送至來源叢集，同時將原始請求／回應串流複寫至 Kafka（由 Strimzi 管理）。這可為遷移期間的所有寫入作業提供持久的記錄。此步驟不適用於僅回填的遷移。

### 步驟 3：透過 Reindex-from-Snapshot 建立快照並回填

開始持續擷取流量（或暫停寫入）後，您從 Migration Console 提交遷移工作流程。工作流程會建立來源叢集的時間點快照、遷移中繼資料（索引、範本、別名），接著啟動 Reindex-from-Snapshot (RFS) 工作程序，直接從物件儲存空間（例如 Amazon S3 或 Google Cloud Storage）中的快照讀取文件資料，並以大量方式將文件編製索引至目標叢集。

### 步驟 4：Traffic Replayer 讓目標追上進度

回填完成後，Traffic Replayer 會從 Kafka 讀取擷取的流量，並對目標叢集重播。它會視需要轉換請求，以因應驗證與索引名稱的差異。此流程使目標叢集與即時活動保持同步，弭平快照時間點狀態與目前狀態之間的落差。

### 步驟 5：驗證與比較

透過檢視記錄檔、指標與文件數量，分析路由至來源與目標叢集之流量的效能與運作特性。使用 `console clusters curl` 對兩個叢集執行比較查詢。在其他 Kubernetes 平台上，這通常表示使用您叢集的記錄與指標堆疊。受管理的雲端部署也可以與供應商的監控服務整合，例如 EKS 上的 Amazon CloudWatch 儀表板與記錄檔。

### 步驟 6：重新導向流量並汰除

確認目標叢集的功能符合預期後，請更新 DNS 記錄、負載平衡器組態或應用程式連線字串，將用戶端重新導向至新的目標。保留來源叢集作為備援（建議 24--72 小時），然後汰除來源並移除 Migration Assistant 基礎架構。

## 錯誤復原

以下是常見的錯誤復原症狀與解決方法。

### 工作流程失敗

如果工作流程步驟失敗，請執行下列步驟：

1. 執行 `workflow status` 與 `workflow log all` 檢查錯誤。
2. 修正根本問題，例如連線、權限或組態。
3. 從工作流程模型重試或重新提交，而不是手動修補 Pod。

### RFS 回填恢復

RFS 會自動追蹤進度。如果回填中斷，將適用下列行為：
- RFS 重新啟動時，會自動從上一個檢查點恢復。
- 已遷移的分片會被略過。
- 不會產生重複的資料。

## 元件詳細資訊

以下元件構成 Migration Assistant 架構。

### Reindex-from-Snapshot

RFS 採用與傳統遷移工具根本不同的方法。它不透過來源叢集的 HTTP API 讀取文件，而是：

1. 建立來源叢集的**一次性快照**（這是唯一一次存取來源）
2. 直接從物件儲存空間（例如 Amazon S3 或 Google Cloud Storage）中的快照讀取**原始 Lucene 分段檔案**
3. 擷取文件、套用轉換，並**以大量方式將其編製索引至目標**

此方法不會對來源造成持續負載、沒有版本相容性限制（適用於任何支援的版本差距）、可平行處理（每個分片一個工作程序），並能從中斷處繼續執行（失敗的分片會重試，而不需要重新開始）。

{% include migration-phase-navigation.html %}
