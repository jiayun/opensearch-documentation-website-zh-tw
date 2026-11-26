---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "管理索引"
nav_order: 1
has_children: false
nav_exclude: true
permalink: /im-plugin/
redirect_from:
  - /im-plugin/index/
---

# 管理索引

索引是 OpenSearch 中資料儲存的基本單位：由 JSON 文件組成的集合，每份文件都以唯一的 ID 識別，並分散在一個或多個分片上。您可以使用 OpenSearch API 或 OpenSearch Dashboards 管理索引。

如果您是 OpenSearch 新手，請從[新增與管理資料]({{site.url}}{{site.baseurl}}/getting-started/manage-data/)開始。該主題會逐步說明如何建立索引、將文件新增至索引，以及讀回這些文件。

## 使用索引

請參考下列主題來新增文件、建立及維護索引，以及在索引之間複製資料。

| 主題 | 說明 |
| :--- | :--- |
| [將資料編製索引]({{site.url}}{{site.baseurl}}/im-plugin/indexing-data/) | 將一份或多份文件新增至索引，可自行指定文件 ID，也可不指定。 |
| [索引操作]({{site.url}}{{site.baseurl}}/im-plugin/index-operations/) | 建立、檢查、關閉、開啟及刪除索引。 |
| [索引維護]({{site.url}}{{site.baseurl}}/im-plugin/index-maintenance/) | 對索引執行重新整理、排清、清除快取、強制合併、縮減、分割、複製及輪替。 |
| [索引範本]({{site.url}}{{site.baseurl}}/im-plugin/index-templates/) | 對名稱符合特定模式的每個索引套用相同的設定與對應。 |
| [索引別名]({{site.url}}{{site.baseurl}}/im-plugin/index-alias/) | 以單一名稱查詢一組索引，並可在不變更用戶端的情況下，將該名稱切換至其他索引。 |
| [重新編製資料索引]({{site.url}}{{site.baseurl}}/im-plugin/reindex-data/) | 將文件從一個索引複製到另一個索引，並套用新的對應或轉換。 |

## 控制資料寫入方式

OpenSearch 提供下列標準索引的替代方案，您可以根據資料的送達方式，以及資料寫入後是否會變更來選擇。

| 主題 | 說明 |
| :--- | :--- |
| [資料串流]({{site.url}}{{site.baseurl}}/im-plugin/data-streams/) | 將僅附加的時間序列資料作為單一具名串流來管理，並以輪替的索引作為後端。 |
| [僅附加索引]({{site.url}}{{site.baseurl}}/im-plugin/append-only-index/) | 禁止對索引進行更新與刪除，以降低編製索引的負擔。 |
| [拉取式匯入（Pull-based ingestion）]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/) | 建立可直接從 Apache Kafka、Amazon Kinesis 或物件儲存空間拉取資料的索引。 |

## 自動化與摘要資料

請使用下列功能來自動執行索引操作、摘要歷史資料，並在長時間執行的操作完成時收到通知。

| 主題 | 說明 |
| :--- | :--- |
| [索引狀態管理（Index State Management）]({{site.url}}{{site.baseurl}}/im-plugin/ism/index/) | 根據索引存在時間、大小或文件數量，自動執行生命週期操作，例如輪替與刪除。 |
| [索引彙總（Index rollups）]({{site.url}}{{site.baseurl}}/im-plugin/index-rollups/index/) | 將歷史資料摘要至較小的索引，以降低儲存成本。 |
| [索引轉換]({{site.url}}{{site.baseurl}}/im-plugin/index-transforms/index/) | 依您最常查詢的欄位分組，建立資料的具體化摘要。 |
| [長時間執行操作的通知]({{site.url}}{{site.baseurl}}/im-plugin/notifications-settings/) | 在重新編製索引、強制合併、縮減、分割或開啟操作完成或失敗時收到通知。 |

## 調整與保護索引

請參考下列主題來最佳化索引儲存及擷取資料的方式，並控制哪些人可以管理索引。

| 主題 | 說明 |
| :--- | :--- |
| [調整索引]({{site.url}}{{site.baseurl}}/im-plugin/index-tuning/) | 設定編碼器（codec）、索引排序、相似度，以及其他儲存與擷取選項。 |
| [索引管理安全性]({{site.url}}{{site.baseurl}}/im-plugin/security/) | 控制哪些人可以執行索引管理操作。 |

## 相關文件

- [索引 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/index/)
- [OpenSearch Dashboards 中的索引管理]({{site.url}}{{site.baseurl}}/dashboards/im-dashboards/index/)
- [將資料匯入 OpenSearch]({{site.url}}{{site.baseurl}}/getting-started/ingest-data/)
- [索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/)
