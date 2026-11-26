---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Solr 回填指南"
nav_order: 2
parent: Solr migration
permalink: /migration-assistant/solr-migration/solr-backfill-guide/
---

# Solr 回填指南

若要將文件從 Apache Solr 遷移至 OpenSearch，請使用以快照為基礎的回填工作流程。如需整體 Solr 遷移架構，請參閱 [Solr 遷移概觀]({{site.url}}{{site.baseurl}}/migration-assistant/solr-migration/)。

Solr 備份儲存庫必須使用 Amazon S3（`s3://`）或本機檔案路徑（`file://`）。即使 Migration Assistant 在 Google Kubernetes Engine（GKE）上執行，Solr 也不支援 Google Cloud Storage（`gs://`）備份。此限制僅適用於 Solr 來源；Elasticsearch 與 OpenSearch 來源支援 Google Cloud Storage 快照。
{: .note }

## SolrCloud 與獨立 Solr 的比較

Migration Assistant 同時支援 SolrCloud 與獨立 Solr 部署模式。它會先探測 Solr Collections API，若失敗再改用 Solr Core Admin API，以自動偵測模式。兩種模式的先決條件不同，如下表所述。

| 功能 | SolrCloud | 獨立 Solr |
|:-------|:----------|:----------------|
| 備份單位 | Collection | Core |
| Solr 備份 API 端點 | `admin/collections?action=BACKUP` | `/solr/<core>/replication?command=backup` |
| 輪詢 API 端點 | `admin/collections?action=REQUESTSTATUS` | `/solr/<core>/replication?command=details` |
| `solr.xml` 位置 | ZooKeeper | 檔案系統（通常為 `/var/solr/data/solr.xml`） |
| 重新啟動範圍 | 重新啟動叢集中的每個節點 | 重新啟動單一 Solr 節點 |
| Migration Assistant 工作流程引數 | `solrCollections: [name1, name2]` | 相同欄位，值為 core 名稱 |

兩種模式的步驟 1–4 完全相同。只有步驟 5（`solr.xml` 的發佈方式，以及節點的重新啟動方式）不同。

## 責任分工

快照由**您的 Solr 叢集**產生（[Solr 的 Amazon S3 備份外掛程式](https://solr.apache.org/guide/solr/latest/deployment-guide/backup-restore.html#s3backuprepository) 會將備份檔案寫入 Amazon S3），並由 **Migration Assistant** 取用（讀取這些檔案，並大量編製索引至 OpenSearch）。Migration Assistant 無法存取您的 Solr 叢集來安裝外掛程式或修改其組態。您必須手動完成這些步驟。在執行工作流程的 `create snapshot` 步驟之前，您這一方的所有先決條件都必須就緒。

| 責任 | 負責人 | 時機 |
|:---------------|:------|:-----|
| 在每個 Solr 節點上安裝 Solr S3 備份外掛程式 | 您 | 執行 Migration Assistant 之前 |
| 以 `<backup>` 儲存庫設定 `solr.xml` 並發佈（SolrCloud 使用 ZooKeeper，獨立模式使用檔案系統） | 您 | 執行 Migration Assistant 之前 |
| 重新啟動 Solr，使其載入新的 `solr.xml`（SolrCloud 為每個節點，獨立模式為單一節點） | 您 | 執行 Migration Assistant 之前 |
| 建立 S3 儲存貯體，並授予 Solr `PutObject` / `GetObject` / `ListBucket` | 您 | 執行 Migration Assistant 之前 |
| 授予 Migration Assistant Pod 對同一儲存貯體的讀取權限 | 您 | 部署期間 |
| 對每個 collection（SolrCloud）或 core（獨立模式）觸發 `BACKUP`，並輪詢直到完成。對於 SolrCloud，還要建立 Solr 的 `S3BackupRepository` 會檢查的 S3 目錄標記。 | Migration Assistant（`create snapshot`） | 工作流程步驟 |
| 從 S3 讀取備份、轉換結構描述，並大量編製索引至 OpenSearch | Migration Assistant（metadata + Reindex-from-Snapshot） | 工作流程步驟 |

## Solr 先決條件

在叢集中的每個 Solr 節點上完成下列步驟。

### 步驟 1：在每個 Solr 節點上安裝 S3 備份外掛程式

在 Solr 8.11 Docker 映像檔（以及大多數預設安裝）中，S3 備份外掛程式檔案分散在兩個目錄。

| 路徑 | 內容 | 缺少的元件 |
|:-----|:---------|:---------------|
| `/opt/solr/contrib/s3-repository/lib/` | AWS SDK jar 檔（僅相依性） | `S3BackupRepository` 類別 |
| `/opt/solr/dist/solr-s3-repository-<VERSION>.jar` | `S3BackupRepository` 類別 | 必要的 AWS SDK jar 檔 |

如果 `sharedLib` 只參照其中一個目錄，Solr 會正常啟動且沒有錯誤，但每個 `BACKUP` 請求都會因 `ClassNotFoundException: org.apache.solr.s3.S3BackupRepository`（或 AWS SDK `NoClassDefFoundError`）而失敗。

將 `solr-s3-repository` jar 檔從 `/opt/solr/dist/` 目錄複製到 `/opt/solr/contrib/s3-repository/lib/` 目錄，使所有必要檔案位於同一位置：

```bash
cp /opt/solr/dist/solr-s3-repository-*.jar /opt/solr/contrib/s3-repository/lib/
```
{% include copy.html %}

在啟動 Solr 之前，於**每個 Solr 節點**上執行此命令。在 Docker 中，請將此命令加入容器啟動指令碼（該目錄需要 `root` 權限）。

### 步驟 2：設定 solr.xml

**任何版本的 Solr 都沒有可在執行階段註冊備份儲存庫的 API**。儲存庫必須在 `solr.xml` 中宣告，並於節點啟動時載入。

兩種常見的組態錯誤不會產生可見警告：

- **在 Solr 8 中，`sharedLib` 必須是單一目錄**：系統會接受以逗號分隔的清單，但會將其視為單一無效路徑，且外掛程式不會載入。
- **`solr.xml` 中的變數替換 `${VAR:default}` 讀取的是 Java 系統屬性，不是 OpenSearch 環境變數**：請使用 `SOLR_OPTS=-Dkey=value` 傳遞值，不要使用 Docker 環境變數（`-e KEY=value`）。

下列範例顯示最小的 `solr.xml` 組態：

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<solr>
  <str name="sharedLib">/opt/solr/contrib/s3-repository/lib</str>

  <solrcloud>
    <str name="host">${host:}</str>
    <int name="hostPort">${jetty.port:8983}</int>
    <str name="hostContext">${hostContext:solr}</str>
    <bool name="genericCoreNodeNames">${genericCoreNodeNames:true}</bool>
    <int name="zkClientTimeout">${zkClientTimeout:30000}</int>
    <int name="distribUpdateSoTimeout">${distribUpdateSoTimeout:600000}</int>
    <int name="distribUpdateConnTimeout">${distribUpdateConnTimeout:60000}</int>
  </solrcloud>

  <backup>
    <repository name="s3" class="org.apache.solr.s3.S3BackupRepository" default="true">
      <str name="s3.bucket.name">${S3_BUCKET_NAME:}</str>
      <str name="s3.region">${S3_REGION:us-east-1}</str>
      <str name="s3.endpoint">${S3_ENDPOINT:}</str>
    </repository>
  </backup>
</solr>
```
{% include copy.html %}

下表說明組態欄位。

| 欄位 | 說明 |
|:------|:------------|
| `<str name="sharedLib">` | 包含 Solr 在啟動時載入的 jar 檔的目錄。這必須是您在步驟 1 中，同時複製 AWS SDK jar 檔與外掛程式 jar 檔所至的單一目錄。 |
| `<repository name="s3">` | 邏輯儲存庫名稱。此值對應您工作流程組態中的 `repoName`，以及 Solr 的 `BACKUP` URL 中的 `repository=` 參數。 |
| `s3.bucket.name` | 儲存備份的 Amazon S3 儲存貯體。儲存貯體必須已經存在，因為 Solr 不會建立它。 |
| `s3.region` | 儲存貯體的 AWS 區域。 |
| `s3.endpoint` | S3 端點。若為正式環境的 Amazon S3，請留空。僅在目標為自訂端點（例如 LocalStack）時設定此欄位。 |

### 步驟 3：設定 Solr S3 連線

透過 `SOLR_OPTS` 系統屬性將 S3 連線值傳遞給 Solr：

```bash
export SOLR_OPTS="-DS3_BUCKET_NAME=my-solr-backups \
                  -DS3_REGION=us-west-2 \
                  -DSOLR_SECURITY_MANAGER_ENABLED=false"
```
{% include copy.html %}

`SOLR_SECURITY_MANAGER_ENABLED=false` 僅在沙箱或 `LocalStack` 環境中才需要，這類環境的 Java 安全性管理員會封鎖 AWS SDK 的對外連線。在標準 AWS 部署中不需要它。

### 步驟 4：授予 Solr 寫入 S3 的權限

Solr 程序使用[預設 AWS 認證資訊提供者鏈](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html)：環境變數、Amazon EC2 執行個體設定檔、ECS 任務角色、`~/.aws/credentials` 或共用設定檔。請確認這些認證資訊來源其中之一會解析為 IAM 身分，且該身分對備份儲存貯體具備下列權限：

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": [
      "s3:PutObject",
      "s3:GetObject",
      "s3:DeleteObject",
      "s3:ListBucket",
      "s3:GetBucketLocation"
    ],
    "Resource": [
      "arn:aws:s3:::my-solr-backups",
      "arn:aws:s3:::my-solr-backups/*"
    ]
  }]
}
```
{% include copy.html %}

Solr 會以增量方式寫入備份，並讀取先前的備份中繼資料，以判斷哪些 Lucene 分段需要重新上傳。因此，`PutObject`、`GetObject` 與 `ListBucket` 皆為必要。只有在您使用 `DELETE_BACKUP` 或 `maxNumBackup` 清理功能時，才需要 `DeleteObject`。

### 步驟 5：發佈 solr.xml 並重新啟動 Solr

發佈 `solr.xml` 的方法在 SolrCloud 與獨立式 Solr 之間有所不同，但這兩種模式的檔案內容都與步驟 2 相同。

#### SolrCloud

在 SolrCloud 模式中，`solr.xml` 儲存於 `ZooKeeper`。請上傳已編輯的檔案，然後重新啟動每個節點，以載入新的 `<backup>` 區段：

```bash
/opt/solr/bin/solr zk cp <path-to-new-solr.xml> zk:/solr.xml -z <ZK_HOST>:2181
/opt/solr/bin/solr restart -force  # repeat on every node
```
{% include copy.html %}

#### 獨立式 Solr

將已編輯的 `solr.xml` 複製到 Solr 主目錄，然後重新啟動 Solr。在預設的 Docker 映像中，正確路徑是 `/var/solr/data/solr.xml`。請勿使用 `/opt/solr/server/solr/solr.xml`，因為以 `-Dsolr.solr.home=/var/solr/data` 啟動時，Solr 會忽略該路徑。若要複製檔案並重新啟動 Solr，請執行下列命令：

```bash
cp <path-to-new-solr.xml> /var/solr/data/solr.xml
/opt/solr/bin/solr restart -force
```
{% include copy.html %}

### 執行 Migration Assistant 之前先驗證儲存庫

在執行 Migration Assistant 之前，請確認您的 Solr 叢集可以成功將備份寫入 S3。如果測試備份失敗，請先解決 Solr 組態中的問題，再繼續進行。

#### SolrCloud

對於 SolrCloud，請執行下列命令：

```bash
# Trigger an async backup of one collection to a throwaway location.
curl "http://<solr-host>:8983/solr/admin/collections?action=BACKUP\
&name=preflight&collection=<SOME_COLLECTION>\
&repository=s3&location=/preflight-check&async=preflight-1&wt=json"

# Poll until state=completed (should take a few seconds on a small collection).
curl "http://<solr-host>:8983/solr/admin/collections?action=REQUESTSTATUS\
&requestid=preflight-1&wt=json"
```
{% include copy.html %}

如果 `REQUESTSTATUS` 傳回 `state=failed`，請檢閱完整的 JSON 回應。`status.msg` 欄位只包含一般性訊息，例如 `"found [preflight-1] in failed tasks"`。詳細錯誤會出現在頂層的 `exception.msg` 或 `response.*` 欄位。常見原因包括：

- 步驟 1 未複製外掛程式 jar。
- S3 儲存貯體不存在。
- 步驟 4 的 IAM 身分沒有該儲存貯體的存取權。

測試備份成功後，請執行下列命令將其刪除：

```bash
curl "http://<solr-host>:8983/solr/admin/collections?action=DELETE_BACKUP&name=preflight&location=/preflight-check&purge=true&repository=s3"
```
{% include copy.html %}

#### 獨立式 Solr

對於獨立式 Solr，請執行下列命令：

```bash
# Trigger a backup of one core.
curl "http://<solr-host>:8983/solr/<CORE_NAME>/replication\
?command=backup&repository=s3&location=/preflight-check&name=preflight&wt=json"

# Poll until status=success (the same endpoint returns the latest backup status).
curl "http://<solr-host>:8983/solr/<CORE_NAME>/replication?command=details&wt=json"
```
{% include copy.html %}

請確認 `details.backup.status` 傳回 `"success"`。如果值為 `"failed"` 或 `"exception"`，`details.backup.exception` 欄位會包含錯誤詳細資訊。根本原因與 SolrCloud 的情況相同。

## Migration Assistant 先決條件

請確認已符合下列 Migration Assistant 先決條件：

- Migration Assistant 已部署在 Kubernetes 平台上。如需詳細資訊，請參閱 [選擇您的部署方式]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/)。
- Migration Console Pod 與 RFS 工作 Pod 對備份儲存貯體具有讀取權限（`s3:GetObject` 與 `s3:ListBucket`）。如果 Solr 與 Migration Assistant 在不同的 AWS 帳戶或 VPC 中執行，請先確認路由（VPC 端點、儲存貯體政策），再繼續進行。
- 在 Solr 的 `solr.xml`（`s3.bucket.name`）中設定的儲存貯體，與工作流程組態（`s3RepoPathUri`）中參照的儲存貯體是同一個儲存貯體。

## 工作流程組態

Migration Assistant 會依據安裝時產生的結構描述驗證工作流程。請一律從與版本相符的範例（`workflow configure sample --load`）開始，而不要手動撰寫組態。結構描述的名稱與結構會因版本而異。

### 重要組態欄位

下表說明重要組態欄位。

| 欄位 | 說明 |
|:------|:------------|
| `sourceClusters.<name>.version` | Solr 版本字串。必須符合 `SOLR <major>.<minor>.<patch>` 格式，例如 `SOLR 6.6.6`、`SOLR 7.7.3`、`SOLR 8.11.4` 或 `SOLR 9.7.0`。 |
| `sourceClusters.<name>.snapshotInfo.repos.<repoName>.s3RepoPathUri` | 完整的 Amazon S3 URI，格式為 `s3://bucket` 或 `s3://bucket/subpath`。儲存貯體必須與 `solr.xml` 中的 `s3.bucket.name` 相符。子路徑會作為 `location` 參數傳遞給 Solr 的 `BACKUP` API。 |
| `sourceClusters.<name>.snapshotInfo.snapshots.<snapshotName>.repoName` | 儲存庫名稱。必須與 `solr.xml` 中的 `name` 屬性相符。 |
| `targetClusters.<name>.authConfig.sigv4.service` | AWS 服務識別碼。Amazon OpenSearch Service 請使用 `es`，Amazon OpenSearch Serverless NextGen 請使用 `aoss`。 |
| `targetClusters.<name>.authConfig.basic.secretName` | 包含基本驗證認證資訊的 Kubernetes secret 名稱。目標為自行管理的叢集時，請使用此欄位取代 `sigv4`。 |
| `perSnapshotConfig.<snapshotName>[].metadataMigrationConfig.skipEvaluateApproval` / `skipMigrateApproval` | 略過逐步核准關卡，而不會全域停用所有核准。 |
| `perSnapshotConfig.<snapshotName>[].documentBackfillConfig.podReplicas` | RFS Pod 的數量。每個 Pod 會平行處理不同的分片。 |
| `perSnapshotConfig.<snapshotName>[].documentBackfillConfig.maxShardSizeBytes` | 支援的分片大小上限。預設值為 80 GiB。較大的分片必須在回填之前縮小（force-merge 或分割）。 |

### S3 儲存庫路徑 URI

`CreateSnapshot`（寫入）與 `RFS`（讀取）都使用相同的 `s3RepoPathUri`，因此會參照相同的 S3 位置。Migration Assistant 在呼叫 `BACKUP` 之前，會自動建立 Solr 在 `<subpath>/` 與 `<subpath>/<snapshotName>/` 兩處預期的 S3 目錄標記，因此您不必手動建立，如下圖所示。

```
s3RepoPathUri: "s3://my-bucket/solr-migration-v3"
                      │              │
                      │              └── Subpath — passed as "location" to Solr BACKUP
                      └── Bucket — must match s3.bucket.name in solr.xml
```

### 建立快照

當您執行 `create snapshot` 工作流程步驟時，Migration Assistant 會執行下列作業：

1. **偵測部署模式**：透過探測 SolrCloud Collections API。若探測失敗，Migration Assistant 會改用獨立模式的 Core Admin API。
2. **探索備份單位**：SolrCloud 中的集合（透過 `admin/collections?action=LIST`）或獨立模式中的核心（透過 `admin/cores?action=STATUS`）。您可以指定 `solrCollections` 工作流程欄位來覆寫此行為。
3. **建立 Amazon S3 目錄標記**：位於 `<subpath>/` 與 `<subpath>/<snapshotName>/`（具有 `content-type: application/x-directory` 的零位元組物件）。Solr 的 `S3BackupRepository` 會在接受備份前驗證這些路徑是否存在。此步驟僅適用於 SolrCloud。Migration Assistant 不會在獨立模式中建立這些標記。若您在獨立模式中遇到 `specified location` 失敗，請手動執行 `aws s3api put-object --bucket <bucket> --key <subpath>/ --content-type application/x-directory` 建立子路徑，然後重新提交工作流程。如需其他獨立模式 Solr 搭配 S3 的問題，請參閱[疑難排解](#troubleshooting)。
4. **呼叫 Solr 的備份 API**：每個集合或核心呼叫一次：
   - SolrCloud：`admin/collections?action=BACKUP&name=<collection>&location=<subpath>/<snapshotName>&repository=s3&async=...`（非同步）。
   - 獨立模式：`/solr/<core>/replication?command=backup&name=<snapshotName>&location=<subpath>&repository=s3`（同步分派、非同步執行）。
5. **輪詢完成狀態**：針對每個非同步 ID 使用 `REQUESTSTATUS`（SolrCloud），或針對每個核心使用 `replication?command=details`（獨立模式），直到每個單位回報 `completed`、`success` 或失敗。

步驟 3 到 5 必須先滿足 [Solr 先決條件](#solr-prerequisites)。

## 執行回填

將您的 YAML 載入工作流程工作階段，然後提交工作流程：

```bash
# Option 1: edit interactively (loads sample, opens $EDITOR)
workflow configure sample --load
workflow configure edit

# Option 2: pipe a file in non-interactively
cat solr-backfill.wf.yaml | workflow configure edit --stdin

# Submit and watch
workflow submit
workflow manage    # interactive TUI — also shows approval gates
```
{% include copy.html %}

若叢集中已存在先前的工作流程，`workflow submit` 會自動停止並取代它。若要在不重新提交的情況下移除 CRD，請執行 `workflow reset`（互動式）或 `workflow reset --all`（全部刪除）。

### 驗證文件數量

回填完成後，執行下列命令，驗證目標上的文件數量：

```bash
console clusters cat-indices --refresh
```
{% include copy.html %}

## 疑難排解

以下是常見問題及其解決方式。

### 快照建立失敗

下表列出常見的快照建立錯誤、原因與解決方式。

| 錯誤 | 原因 | 解決方式 |
|:------|:------|:-----------|
| Solr 記錄檔中的 `ClassNotFoundException: org.apache.solr.s3.S3BackupRepository` | 外掛程式 jar 未從 `/opt/solr/dist/` 複製到 `sharedLib` 目錄。 | 在每個節點上重複[步驟 1](#step-1-install-the-s3-backup-plugin-on-every-solr-node)並重新啟動 Solr。 |
| `Repository default-s3 not found` | 執行中的 `solr.xml` 缺少 `<backup>` 區塊（檔案不正確、掛載路徑不正確，或上傳後未重新啟動節點）。 | 重複[步驟 5](#step-5-publish-solrxml-and-restart-solr)。 |
| `specified location s3:///...`（三條斜線） | Solr 無法使用 `HeadObject` 驗證目錄標記。 | 在[步驟 4](#step-4-grant-solr-permission-to-write-to-s3)中驗證權限。 |
| Solr 記錄檔中的 S3 `AccessDenied` | Solr 節點上的 IAM 身分對該儲存貯體沒有寫入權限。 | 在[步驟 4](#step-4-grant-solr-permission-to-write-to-s3)中修正 IAM 政策，並從 Solr 節點執行 `aws s3 ls` 以確認存取權限。 |
| （僅限 SolrCloud）`status.msg="found [...] in failed tasks"` | 非同步工作失敗。詳細錯誤位於另一個欄位。 | 檢閱完整的 `REQUESTSTATUS` JSON 回應，並檢查頂層的 `exception.msg` 或 `response.*` 欄位。 |
| （僅限獨立模式）`details.backup.status` = `failed` 或 `exception` | 核心層級的備份失敗。 | 檢閱 `replication?command=details` 回應中的 `details.backup.exception` 欄位，以取得詳細錯誤。 |

### 中繼資料遷移找到 0 個項目

以下是中繼資料遷移結果為空的常見原因：

- `s3RepoPathUri` 不正確。儲存貯體相符，但子路徑與 Solr 寫入備份的位置不符。
- 快照尚未完成。請針對每個集合（SolrCloud）驗證 `REQUESTSTATUS`，或針對每個核心（獨立模式）驗證 `replication?command=details`。
- `snapshotMigrationConfigs` 中參照的快照名稱不正確。

### RFS 遷移的文件數量少於預期

若目標上的文件數量低於預期，請執行下列步驟：

1. 執行下列命令，驗證備份是否包含所有分片：
   ```bash
   aws s3 ls s3://<bucket>/<subpath>/<snapshot>/<collection-or-core>/shard_backup_metadata/
   ```
2. 確認每個分片都有 `md_shardN_0.json` 檔案（後續備份則為 `md_shardN_<N>.json`）。Migration Assistant 會使用最高的 N 值。
3. 在 `workflow manage` 中驗證工作項目狀態。
