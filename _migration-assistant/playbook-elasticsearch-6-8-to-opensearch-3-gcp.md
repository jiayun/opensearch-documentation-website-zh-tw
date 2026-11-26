---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "GCP 上的 Elasticsearch 6.8 → OpenSearch 3.5"
nav_order: 2
parent: Playbooks
---

# 操作手冊：GCP 上的 Elasticsearch 6.8 至 OpenSearch 3.5

本操作手冊說明如何使用執行於 Google Kubernetes Engine (GKE) 上的 Migration Assistant，將自我管理的 Elasticsearch 6.8 叢集遷移至 Google Cloud Platform (GCP) 上的 OpenSearch 3.5 叢集。來源與目標皆透過遷移叢集的虛擬私有雲 (VPC) 網路進行存取，而快照則儲存於 Google Cloud Storage 中。

當您在 GCP 上執行搜尋基礎架構，且需要可重複執行、以快照為基礎的遷移（並搭配選用的零停機擷取與重播（Capture and Replay）功能）時，請使用本操作手冊。

本操作手冊涵蓋每個遷移階段，並假設 Migration Assistant 已部署於 GKE 上。如需部署 Migration Assistant 的相關資訊，請參閱[在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。

## 範例預留位置

請將下列預留位置替換為您環境中的實際值。

| 預留位置 | 說明 |
|:------------|:--------|
| `<PROJECT_ID>` | 託管遷移環境的 GCP 專案 ID。 |
| `<REGION>` | GCP 區域，例如 `us-central1`。 |
| `<CLUSTER_NAME>` | GKE 叢集名稱（來自 `terraform output -raw cluster_name`）。 |
| `<SOURCE_ENDPOINT>` | 可從遷移 VPC 連線的 Elasticsearch 端點。 |
| `<SOURCE_USERNAME>`, `<SOURCE_PASSWORD>` | 來源叢集認證資訊。 |
| `<TARGET_ENDPOINT>` | 可從遷移 VPC 連線的 OpenSearch 3.5 端點。 |
| `<TARGET_USERNAME>`, `<TARGET_PASSWORD>` | 目標叢集認證資訊。 |
| `<PILOT_INDEX_NAME>` | 用於試執行的小型非關鍵索引。 |

GKE Terraform 模組會建立用於存放快照的 Cloud Storage 儲存桶，並透過 `migrations-default-gcs-config` ConfigMap 提供給工作流程使用。您不需要手動設定該儲存桶。本操作手冊將此儲存桶稱為 `<BUCKET_NAME>`。
{: .note }

## 預估時間

下表提供遷移各階段的預估所需時間。

| 階段 | 一般所需時間 |
|:------|:-----------------|
| 來源準備（安裝 `repository-gcs` 外掛程式、設定 Cloud Storage 存取權、註冊快照儲存庫） | 15--25 分鐘 |
| 在 GKE 上部署 Migration Assistant | 15--25 分鐘 |
| 建立工作流程組態並測試連線能力 | 5--10 分鐘 |
| 執行試執行遷移 | 15--20 分鐘 |
| 執行完整的僅回填遷移 | 視資料大小與目標匯入容量而定 |
| 執行完整的零停機遷移 | 回填時間加上重播同步時間 |

對於零停機遷移，重播時間取決於回填期間累積的流量大小，以及為 Replayer 設定的 `speedupFactor`。常見的起始值為 `1.5` 至 `2.0`。請監控目標叢集，以確認其能負荷重播速率。

## 開始之前

除了[一般操作手冊先決條件]({{site.url}}{{site.baseurl}}/migration-assistant/playbooks/)之外，請在開始遷移前確認下列事項。

### 來源叢集需求

您的來源叢集必須符合下列所有需求：

- 可從執行 Migration Assistant 的 VPC 連線至該叢集。
- 您已知悉來源端點與驗證方式。
- 能夠將快照寫入 Google Cloud Storage。
- 已包含 `repository-gcs` 外掛程式。Elasticsearch 8.0 及更新版本已內建 Cloud Storage 支援，但 Elasticsearch 6.8 則需要在每個節點上安裝此外掛程式。

如果來源使用自我簽署憑證，請規劃在工作流程組態中設定 `allowInsecure: true`。

### 目標叢集需求

您的 OpenSearch 3.5 叢集必須符合下列所有需求：

- 該叢集已存在。
- 可從遷移 VPC 連線至該叢集。
- 您已知悉目標端點與驗證方式。

### 基礎架構需求

需要下列基礎架構：

- 已部署於 GKE 上的 Migration Assistant。請參閱[在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。
- 已針對遷移叢集完成驗證的 `gcloud` CLI 與 `kubectl`。
- 如果必須透過私有連線存取來源或目標，請參閱 [GKE 上的私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)。

## 步驟 1：選擇遷移類型

在設定工作流程之前，請先選擇下列其中一種遷移類型。

### 選項 A：計畫性停機

若要進行計畫性停機遷移，請遵循下列步驟：

1. 暫停對 Elasticsearch 的寫入作業。
2. 建立快照。
3. 遷移中繼資料。
4. 回填文件。
5. 驗證目標。
6. 將用戶端指向 OpenSearch。

如果您不確定該選擇哪種方式，請使用計畫性停機，因為它涉及的元件較少且風險較低。
{: .note }

### 選項 B：零停機

若要進行零停機遷移，請遵循下列步驟：

1. 啟動擷取作業。
2. 將用戶端路由至擷取代理伺服器（capture proxy）。
3. 建立快照。
4. 遷移中繼資料。
5. 回填文件。
6. 重播所擷取的流量，直到目標與來源同步為止。
7. 驗證目標。
8. 將用戶端切換至 OpenSearch。

如果您的應用程式依賴自動產生的文件 ID，請在選擇零停機方式之前，徹底測試擷取與重播（Capture and Replay）功能。在重播期間，系統不會保留自動產生的 ID。

## 步驟 2：準備來源叢集

回填作業會從快照讀取資料，因此來源叢集需要安裝 Cloud Storage 快照外掛程式、具備儲存桶的存取權，以及已註冊的儲存庫。

### 安裝 repository-gcs 外掛程式

Migration Assistant 會使用快照進行回填，因此來源必須支援 Cloud Storage 快照。請確認目前的外掛程式狀態：

```bash
curl -sk -u <SOURCE_USERNAME>:<SOURCE_PASSWORD> https://<SOURCE_ENDPOINT>:9200/_cat/plugins?v
```
{% include copy.html %}

如果缺少 `repository-gcs`，請在每個來源節點上安裝此外掛程式並重新啟動：

```bash
bin/elasticsearch-plugin install --batch repository-gcs
```
{% include copy.html %}

如果您的來源在 Kubernetes 中執行，常見的做法是使用 init 容器安裝外掛程式，使其在 Pod 重新啟動後仍能保留。如需一般資訊，請參閱 Elasticsearch 文件中有關 `repository-gcs` 外掛程式的說明。

### 授予來源對 Cloud Storage 的存取權

來源叢集會將快照檔案直接寫入 Cloud Storage 儲存桶，因此需要具備該儲存桶寫入存取權的認證資訊。請根據您的環境，在來源上設定 `repository-gcs` 用戶端認證資訊（例如新增至 Elasticsearch 金鑰庫的服務帳戶金鑰）。授予該身分對遷移儲存桶中物件的讀取與寫入存取權（`roles/storage.objectAdmin`）。

### 註冊快照儲存庫

讀取 GKE Terraform 模組所佈建的儲存桶名稱，然後在來源上將其註冊為快照儲存庫。從可存取遷移叢集的 shell 中，由 ConfigMap 讀取儲存桶名稱：

```bash
kubectl get configmap migrations-default-gcs-config -n ma \
  -o jsonpath='{.data.GCS_BUCKET_NAME}'
```
{% include copy.html %}

在來源叢集上註冊儲存庫（這與工作流程所需的 `gcs` 儲存庫本文相同）：

```bash
curl -sk -u <SOURCE_USERNAME>:<SOURCE_PASSWORD> \
  -X PUT "https://<SOURCE_ENDPOINT>:9200/_snapshot/migration" \
  -H "Content-Type: application/json" \
  -d '{"type":"gcs","settings":{"bucket":"<BUCKET_NAME>","base_path":"snapshots"}}'
```
{% include copy.html %}

成功時，回應會傳回 `{"acknowledged":true}`。

## 步驟 3：連線至 Migration Console 並建立 Secret

在 Migration Console Pod 中開啟 shell：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

為來源與目標認證資訊建立 Kubernetes Secret，工作流程會依名稱參照這些 Secret：

```bash
kubectl create secret generic source-credentials \
  --from-literal=username=<SOURCE_USERNAME> \
  --from-literal=password=<SOURCE_PASSWORD> -n ma

kubectl create secret generic target-credentials \
  --from-literal=username=<TARGET_USERNAME> \
  --from-literal=password=<TARGET_PASSWORD> -n ma
```
{% include copy.html %}

## 步驟 4：建置工作流程組態

載入版本相符的範例並進行編輯：

```bash
workflow configure sample --load
workflow configure edit
```
{% include copy.html %}

以下組態為僅限回填（計畫性停機）的工作流程。此組態會設定來源與目標端點、參照認證資訊 Secret，並將快照儲存庫指向 Cloud Storage 儲存桶：

```yaml
sourceClusters:
  source:
    endpoint: https://<SOURCE_ENDPOINT>:9200
    allowInsecure: true
    version: ES 6.8.23
    authConfig:
      basic:
        secretName: source-credentials
    snapshotInfo:
      repos:
        migration:
          repoPathUri: gs://<BUCKET_NAME>/snapshots
      snapshots:
        snap1:
          config:
            createSnapshotConfig: {}
          repoName: migration
targetClusters:
  target:
    endpoint: https://<TARGET_ENDPOINT>:9200
    allowInsecure: true
    authConfig:
      basic:
        secretName: target-credentials
snapshotMigrationConfigs:
  - fromSource: source
    toTarget: target
    perSnapshotConfig:
      snap1:
        - metadataMigrationConfig: {}
          documentBackfillConfig:
            podReplicas: 1
            maxConnections: 50
            documentsPerBulkRequest: 10000
```

若要進行**零停機**遷移，請新增包含擷取代理伺服器與 Replayer 的 `traffic` 區段。在 GKE 上，擷取代理伺服器的負載平衡器預設為內部負載平衡器，因此其輸入流量會留在 VPC 網路內：

```yaml
traffic:
  proxies:
    capture-proxy:
      source: source
      proxyConfig:
        listenPort: 9201
        podReplicas: 2
  replayers:
    replay1:
      fromProxy: capture-proxy
      toTarget: target
      dependsOnSnapshotMigrations:
        - source: source
          snapshot: snap1
      replayerConfig:
        speedupFactor: 2
        # Cap in-flight requests so a throttled target cannot drive the
        # replayer out of memory. Raise gradually while watching the target.
        maxConcurrentRequests: 500
```

將 `version` 設定為您確切的來源版本。僅在來源或目標使用自簽憑證時，才使用 `allowInsecure: true`。
{: .note }

當您儲存並離開時，CLI 會根據工作流程結構描述驗證組態，並提示您修正任何錯誤。

## 步驟 5：測試連線

確認 Migration Console 可以連線至這兩個叢集：

```bash
console clusters connection-check
```
{% include copy.html %}

在繼續之前，請先解決任何連線或驗證失敗的問題。

## 步驟 6：執行先導遷移

在進行完整遷移之前，請先執行小規模的先導測試，以及早發現對應、驗證及輸送量問題。將先導測試限制在一個小型且非關鍵的索引（`<PILOT_INDEX_NAME>`），然後提交並進行監控：

```bash
workflow submit
workflow manage
```
{% include copy.html %}

## 步驟 7：驗證先導遷移

比較文件數量，並在目標端抽樣檢查幾份文件：

```bash
console clusters cat-indices
console clusters curl target /<PILOT_INDEX_NAME>/_count
console clusters curl target "/<PILOT_INDEX_NAME>/_search?size=5&pretty"
```
{% include copy.html %}

## 步驟 8：執行完整遷移

先導測試成功後，將組態擴大至完整的索引集，然後再次提交。

### 計畫性停機路徑

1. 暫停對來源端的寫入作業。
2. 執行 `workflow submit`，並透過執行 `workflow manage` 進行監控。
3. 等待工作流程達到 `Succeeded`。
4. 繼續進行驗證。

### 零停機路徑

1. 確認擷取功能正在執行，且用戶端已透過擷取代理伺服器路由，以便記錄即時寫入作業。
2. 執行 `workflow submit`，並透過執行 `workflow manage` 進行監控。
3. 回填完成後，Replayer 會將擷取到的流量排空並傳送至目標端。持續監控，直到目標端與來源端同步且文件數量穩定為止。
4. 繼續進行驗證。

對於大規模遷移，請考慮在載入期間套用目標端寫入調整：增加熱門索引的主要分片數量，並在載入期間設定 `refresh_interval: -1` 與 `number_of_replicas: 0`，完成後再將其還原。密切注意目標端的寫入執行緒集區是否出現拒絕情況；若出現拒絕，請降低 Replayer 的並行度。
{: .note }

## 步驟 9：驗證並切換流量

在切換用戶端之前，請先驗證目標端：

```bash
console clusters cat-indices
console clusters curl target /_cat/count?h=count
```
{% include copy.html %}

確認來源端與目標端之間各個索引的文件數量皆相符。確認無誤後，即可透過更新 DNS、負載平衡器組態或應用程式連線字串，將用戶端切換至 OpenSearch 目標端。

## 步驟 10：保留來源端以作為備援

保留來源叢集作為回滾選項，直到正式環境流量在目標端穩定運作為止（常見的觀察期為 24--72 小時）。

## 步驟 11：移除遷移基礎架構

當您不再需要 Migration Assistant 進行回滾、重播或比對時，請將其移除。請勿在切換完成後立即將其移除。如需準備就緒檢查清單與移除命令，請參閱[移除遷移基礎架構]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/remove-migration-infrastructure/)。

## 疑難排解

以下是在 GCP 路徑上最常發生的問題。

### 快照註冊失敗並顯示 `repository type [gcs] does not exist`

來源端缺少 `repository-gcs` 外掛程式。請在每個來源節點上安裝此外掛程式並重新啟動（請參閱[步驟 2](#step-2-prepare-the-source-cluster)）。

### 來源端無法寫入儲存桶

確認已設定來源端的 `repository-gcs` 用戶端認證資訊，且該身分擁有遷移儲存桶的物件讀取與寫入存取權。

### 從主控台執行先導測試成功，但工作流程失敗

Migration Console 與工作流程執行器 Pod 可能具有不同的網路或身分存取權。請確認兩者皆可連線至來源端與目標端，且兩者皆可使用所有必要的認證資訊。

## 相關文件

- [在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)
- [GKE 上的私人網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)
- [回填]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/backfill/)
- [使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/getting-started/)
