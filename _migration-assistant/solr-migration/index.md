---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Solr 遷移"
nav_order: 60
has_children: true
has_toc: true
permalink: /migration-assistant/solr-migration/
---

# Solr 遷移

Solr 遷移採用與 Elasticsearch 遷移不同的架構，因為 Solr 與 OpenSearch 的結構描述格式與資料配置有根本差異。

## 支援的版本

下表列出支援的來源與目標版本。

| 來源 | 目標 |
|:-------|:-------|
| Apache Solr 6.x--9.x（SolrCloud 或 Standalone） | OpenSearch 1.x、2.x 或 3.x |

工作流程組態中的版本字串必須符合 `SOLR <major>.<minor>.<patch>` 格式。範例：`SOLR 8.11.4`、`SOLR 9.7.0`、`SOLR 6.6.0`。

## Solr 遷移的差異

Solr 與 Elasticsearch 不同。Elasticsearch 與 OpenSearch 共用 Lucene 資料格式與類似的 REST API，Solr 則使用自己的結構描述格式（`schema.xml`）以及不同的 Lucene 索引配置。Solr 遷移使用名為 SolrReader 的專用元件，它會讀取 Solr 備份資料，並將 Solr 結構描述轉譯為 OpenSearch 對應。如需逐步的備份設定與工作流程組態，請參閱 [Solr 回填指南]({{site.url}}{{site.baseurl}}/migration-assistant/solr-migration/solr-backfill-guide/)。

## 遷移階段

Solr 遷移遵循下列階段。

### 階段 1：資料遷移（回填）

1. **建立 Solr 備份** -- 對 SolrCloud 集合使用 Solr 的備份 API，或對獨立核心使用檔案系統複製。
2. **執行 SolrReader** -- 讀取 Solr 備份的 Lucene 分段檔案、擷取文件，並將 Solr `schema.xml` 欄位類型轉譯為 OpenSearch 對應。
3. **大量編製索引至 OpenSearch** -- 文件會以轉譯後的對應編製索引至目標。

下表說明 SolrReader 如何執行結構描述轉譯。

| Solr 欄位類型 | OpenSearch 對應 |
|:----------------|:-------------------|
| `solr.TextField` | `text` |
| `solr.StrField` | `keyword` |
| `solr.IntPointField` | `integer` |
| `solr.LongPointField` | `long` |
| `solr.FloatPointField` | `float` |
| `solr.DoublePointField` | `double` |
| `solr.BoolField` | `boolean` |
| `solr.DatePointField` | `date` |

### 階段 2：驗證與切換

回填完成後，請驗證文件數量，並針對目標執行範例查詢。確認無誤後，將應用程式直接指向 OpenSearch。

Solr 遷移僅支援**回填**---不支援 Solr 來源的擷取與重播（即時流量遷移）。您需要更新應用程式的查詢層，改用 OpenSearch API。
{: .warning }

對於 Solr 來源，備份儲存庫必須使用 Amazon S3（`s3://`）或本機檔案路徑（`file://`）。即使 Migration Assistant 在 Google Kubernetes Engine（GKE）上執行，Solr 也不支援 Google Cloud Storage（`gs://`）備份。此限制僅適用於 Solr 來源；Elasticsearch 與 OpenSearch 來源支援 Google Cloud Storage 快照。
{: .note }

## 已遷移的元件

| 元件 | 支援 | 附註 |
|:----------|:----------|:------|
| 文件 | 是 | 從 Solr 備份的 Lucene 分段檔案擷取 |
| 結構描述（欄位類型） | 是 | `schema.xml` → OpenSearch 對應 |
| Solr 外掛程式 | 否 | 必須重新實作或移除 |
| ZooKeeper 組態 | 否 | 不適用於 OpenSearch |
| 查詢流量 | 否 | 必須更新應用程式以使用 OpenSearch API |
