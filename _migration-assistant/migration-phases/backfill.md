---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "回填"
nav_order: 60
parent: Migration workflows
has_children: true
permalink: /migration-assistant/migration-phases/backfill/
redirect_from:
  - /migration-phases/backfill/
  - /migration-assistant/migration-phases/create-snapshot/
  - /migration-phases/create-snapshot/
---

# 回填

回填是快照工作流程中的文件遷移階段。Migration Assistant 會建立或重複使用來源快照、遷移中繼資料，然後使用 Reindex-from-Snapshot (RFS) 將文件載入目標。

RFS 從快照讀取分片資料，而不是透過運作中的來源叢集 API 讀取，因此具有良好的擴充性，並能在文件階段避免對來源叢集造成負載。

## 回填程序

典型的快照遷移包括：

1. 建立快照，或參考現有的快照
2. 評估中繼資料
3. 遷移中繼資料
4. 使用 RFS 執行文件回填
5. 在切換或重播之前驗證目標

您可以在單一工作流程中定義這些步驟，並交由平台協調執行。

## 試行遷移

在完整遷移之前，請先執行小規模的試行。使用有限的快照範圍，或小型的中繼資料與 RFS 允許清單，以確認：

- 快照建立正確。
- 快照儲存空間存取（例如存取 Amazon S3 或 Google Cloud Storage）正確。
- 對應正確遷移。
- 目標的編製索引容量足夠。
- 在執行完整遷移之前，已解決所有文件層級的錯誤。

## 設定工作流程

請一律從與版本相符的範例開始：

```bash
workflow configure sample --load
workflow configure edit
```
{% include copy.html %}

接著，針對您的來源、目標和快照儲存庫設定快照遷移區段。

在開啟組態的同時，請設定 `documentBackfillConfig.failedDocumentStreamS3Bucket` 以啟用失敗文件串流。此串流預設為關閉，且必須在回填執行之前啟用，才能記錄哪些文件未送達目標。如需更多資訊，請參閱[追蹤並補救失敗的文件]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/tracking-failed-documents/)。
{: .tip }

## 允許清單類型

Migration Assistant 使用三個獨立的允許清單，每個清單在不同階段進行評估。使用錯誤的清單是常見的錯誤來源，因此請仔細檢閱以下差異。

### 快照允許清單

快照建立允許清單會在建立快照時由來源叢集評估。它使用來源叢集原生的多索引運算式語法，例如：

- `logs-*`
- `orders-2024-*`
- `-*-archive`

### 中繼資料允許清單

中繼資料允許清單會在快照存在之後評估。它支援確切名稱與 `regex:` 模式，例如：

- `orders`
- `regex:logs-.*`

### RFS 允許清單

RFS 允許清單同樣會在快照存在之後評估，並使用相同的確切名稱或 `regex:` 模式格式。

如果索引已從快照中排除，中繼資料與 RFS 允許清單將無法復原該索引。請在繼續之前驗證您的快照允許清單。
{: .warning }

## 使用現有快照

如果您已在工作流程之外建立快照，請使用 `workflow configure sample --load` 確認您所安裝版本的確切結構，然後在工作流程組態中設定下列參數：

- `source.snapshotRepo.repoPathUri` -- 快照儲存庫的物件儲存 URI，可以是 Amazon S3 URI (`s3://<bucket>/<path>`) 或 Google Cloud Storage URI (`gs://<bucket>/<path>`)。
- `snapshotConfig.snapshotNameConfig.externallyManagedSnapshotName` -- 該儲存庫中的快照名稱。

設定 `externallyManagedSnapshotName` 後，工作流程會略過快照建立，直接使用您提供的儲存庫進行中繼資料遷移與 Reindex-from-Snapshot。

## 執行並監控工作流程

若要提交工作流程並監控進度，請執行下列命令：

```bash
workflow submit
workflow manage
```
{% include copy.html %}

下列命令提供額外的監控資訊：

```bash
workflow status
workflow log all --follow
```
{% include copy.html %}

## 核准

如果已啟用核准，工作流程會在重要的檢查點暫停，讓您在繼續之前進行驗證。典型的關卡包括：

- **`evaluateMetadata` 之後** -- Migration Assistant 已計算出將套用的對應、範本與設定。請檢閱評估器輸出，並在讓 `migrateMetadata` 將變更寫入目標之前，判斷計畫中的變更是否安全。
- **`migrateMetadata` 之後** -- 中繼資料已寫入目標。請在回填寫入文件之前，使用下列命令檢查目標。
- **文件回填開始之前** -- 在 RFS Pod 開始編製索引之前，驗證計數、允許清單與目標容量的最後機會。
- **RFS 完成之後** -- 在解除封鎖工作流程的其餘部分（切換、重播或移除）之前，比較來源與目標的文件計數，並抽查幾個查詢。

關卡開啟期間，請執行下列驗證命令：

```bash
# What did metadata migration write?
console clusters curl target /_cat/indices?v
console clusters curl target /_cat/templates?v
console clusters curl target /_cat/aliases?v
console clusters curl target /<index>/_mapping

# How is RFS progressing?
workflow status --live-status
workflow log all --follow

# Does a sample of the target look right?
console clusters curl target /<index>/_count
console clusters curl target "/<index>/_search?size=5&pretty"
```
{% include copy.html %}

若要以互動方式核准關卡，請使用 `workflow manage`。終端機使用者介面 (TUI) 會在步驟輸出旁顯示待處理的關卡，並讓您直接在原處核准。若用於指令碼與 CI，請使用下列 CLI 形式：

```bash
workflow approve step <STEP_NAME>
```
{% include copy.html %}

## 效能模型

RFS 效能取決於下列因素：

- 總資料量
- 主要分片數量
- 可用的 Kubernetes 資源
- 目標叢集的匯入容量

由於 RFS 從快照儲存空間讀取，增加工作程序數量不會增加來源叢集的讀取負載，而是會增加目標叢集的寫入壓力。

## 常見的調整與復原選項

下表說明可用於調整與復原的 RFS 設定。

| 設定 | 說明 | 預設 |
|:--------|:------------|:--------|
| `podReplicas` | 平行執行的 RFS Pod 數量（每個 Pod 處理一個分片）。 | N/A |
| `maxConnections` | 對目標進行大量編製索引的並行數。 | N/A |
| `documentsPerBulkRequest` | 大量批次大小。 | N/A |
| `maxShardSizeBytes` | 支援的最大分片大小。較大的分片必須在回填之前縮減（強制合併或分割）。 | 80 GiB |
| `initialLeaseDuration` | 每個工作程序在重新取得之前持有分片租約的 ISO-8601 持續時間。 | `PT1H` |
| `allowedDocExceptionTypes` | 來自目標回應的例外類別名稱清單，符合者會將該文件計為成功，而不會重試。請謹慎使用；符合的錯誤會被視為該文件已成功遷移。此設定與 Replayer 的 `nonRetryableDocExceptionTypes` 不同，後者會將符合的例外視為不應重試的確定性失敗。關於重播端，請參閱[重播擷取的流量]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/replay-captured-traffic/)。 | N/A |
| `allowLooseVersionMatching` | 略過嚴格的來源/目標版本相容性檢查。 | `true` |

## 回填後驗證

工作流程完成後，請比較來源與目標：

```bash
console clusters cat-indices
console clusters curl target /<index>/_count
```
{% include copy.html %}

如果目標文件計數低於來源計數，表示有個別文件未能編製索引。如需更多資訊，請參閱[追蹤並補救失敗的文件]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/tracking-failed-documents/)。

若為零停機遷移，請在重播開始最終同步步驟之前完成回填驗證。

{% include migration-phase-navigation.html %}
