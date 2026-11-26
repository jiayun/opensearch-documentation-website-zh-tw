---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "重大變更"
nav_order: 5
permalink: /breaking-changes/
---

# 重大變更

OpenSearch 採用[語意化版本控制](https://semver.org/)，這表示重大變更只會在主要版本之間引入。以下各節依版本列出 OpenSearch 中引入的重大變更。

<!-- vale off -->
## 1.x
<!-- vale on -->

以下重大變更是在 OpenSearch 1.x 中引入。

### 遷移至 OpenSearch 與巢狀 JSON 物件數量的限制

當叢集中有任何文件在所有欄位中合計包含超過 10,000 個巢狀 JSON 物件時，從 Elasticsearch OSS 6.8 版遷移至 OpenSearch 1.x 版將會失敗。Elasticsearch 7.0 版引入了 `index.mapping.nested_objects.limit` 設定以防止記憶體不足錯誤，並將此設定的預設值設為 `10000`。OpenSearch 從一開始就採用此設定，並強制執行巢狀 JSON 物件的限制。然而，由於 Elasticsearch 6.8 中沒有此設定，該版本也無法辨識此設定，因此當任何文件中的巢狀 JSON 物件數量超過預設限制時，遷移至 OpenSearch 1.x 可能會導致不相容問題，進而阻礙 Elasticsearch 6.8 與 OpenSearch 1.x 版之間的分片重新配置。

因此，建議您在嘗試從 Elasticsearch 6.8 遷移之前，先評估您的資料是否超出這些限制。


## 2.0.0

以下重大變更是在 OpenSearch 2.0.0 中引入。

### 移除對應類型參數

`type` 參數已從所有 OpenSearch API 端點中移除。取而代之的是，索引可依文件類型分類。如需詳細資訊，請參閱 issue [#1940](https://github.com/opensearch-project/opensearch/issues/1940)。

### 棄用非包容性用語

非包容性用語在 2.x 版中已被棄用，並將在 OpenSearch 3.0 中永久移除。我們使用以下替代用語：

<!-- vale off -->
- 「Whitelist」現在改為「Allow list」
- 「Blacklist」現在改為「Deny list」
- 「Master」現在改為「Cluster Manager」
<!-- vale on -->

<!-- vale off -->
### 新增 OpenSearch Notifications 外掛程式
<!-- vale on -->

在 OpenSearch 2.0 中，Alerting 外掛程式現已與新的 Notifications 外掛程式整合。如果您想繼續使用 Alerting 外掛程式中的通知動作，請安裝新的後端外掛程式 `notifications-core` 和 `notifications`。如果您想在 OpenSearch Dashboards 中管理通知，請使用新的 `notificationsDashboards` 外掛程式。如需詳細資訊，請參閱 OpenSearch 文件頁面上的[通知]({{site.url}}{{site.baseurl}}/observing-your-data/notifications/index/)。

### 停止支援 JDK 8

由於 Lucene 升級，OpenSearch 不得不停止支援 JDK 8。因此，Java 高階 REST 用戶端不再支援 JDK 8。恢復 JDK 8 支援目前是一項 `opensearch-java` 提案 [#156](https://github.com/opensearch-project/opensearch-java/issues/156)，且需要從 Java 用戶端中移除對 OpenSearch 核心的相依性（issue [#262](https://github.com/opensearch-project/opensearch-java/issues/262)）。


## 2.5.0

以下重大變更是在 OpenSearch 2.5.0 中引入。

### 文字欄位的萬用字元查詢行為

OpenSearch 2.5 包含一項錯誤修正，修正了文字欄位上 `wildcard` 查詢的 `case_insensitive` 參數行為。因此，在錯誤修正之前忽略大小寫區分並錯誤傳回結果的文字欄位萬用字元查詢，將不再傳回相同的結果。如需詳細資訊，請參閱 issue [#8711](https://github.com/opensearch-project/OpenSearch/issues/8711)。

## 2.18.0

以下重大變更是在 OpenSearch 2.18.0 中引入。

### 預設 k-NN 引擎變更

預設 k-NN 引擎已從 NMSLIB 變更為 Faiss。如果您使用 `space_type: "cosinesimil"` 而未明確指定引擎，您的向量現在會在編製索引時自動正規化為單位長度。這是因為 Faiss 原生不支援餘弦相似度，而是改為對正規化後的向量使用內積。因此，儲存的向量值將與輸入值不同，這可能會影響擷取並比較向量的程式碼。如果您的向量已經過正規化，請考慮將 `space_type` 設為 `innerproduct` 而非 `cosinesimil`，以在明確控制正規化的情況下取得數學上等效的結果。如需詳細資訊，請參閱 pull request [#2221](https://github.com/opensearch-project/k-NN/pull/2221)。

## 2.19.0

以下重大變更是在 OpenSearch 2.19.0 中引入。

### 文字嵌入處理器中的巢狀值支援
`text_embedding` 處理器在評估 `title_tmp:_ingest._value.title_embedding` 之類的欄位時，不再取代 `_ingest._value` 之類的巢狀值。您必須改為直接將巢狀索引鍵指定為 `books.title:title_embedding`，才能取得所需的輸出。如需詳細資訊，請參閱 issue [#1243](https://github.com/opensearch-project/neural-search/issues/1243)。

## 3.0.0

以下重大變更是在 OpenSearch 3.0.0 中引入。

### JDK 需求

支援的最低 JDK 版本為 JDK 21。

### 版本相容性設定

`compatibility.override_main_response_version` 設定已移除。此功能已在 OpenSearch 1.x 中棄用，且不再受到支援。

如需詳細資訊，請參閱 issue [#18228](https://github.com/opensearch-project/OpenSearch/issues/18228)。

如需替代做法，請參閱[代理程式與匯入工具]({{site.url}}{{site.baseurl}}/tools/#agents-and-ingestion-tools)。

### 索引版本

不支援在早於 `2.x.x` 的版本中建立的索引（包括系統索引）。這些索引必須在**升級之前**重新編製索引。如需重新編製索引的相關資訊，請參閱[重新編製資料索引]({{site.url}}{{site.baseurl}}/im-plugin/reindex-data/)。

如需詳細資訊，請參閱 issue [#18717](https://github.com/opensearch-project/OpenSearch/issues/18717)。

### 系統索引存取

不再提供透過 REST API 存取系統索引的功能。此功能自 OpenSearch 1.x 起即已棄用。如需詳細資訊，請參閱 issue [#7936](https://github.com/opensearch-project/OpenSearch/issues/7936)。

### 文件 ID 長度限制

現在所有 API（包括 Bulk API）都會一致地強制執行 512 位元組的文件 ID 長度限制。先前，Bulk API 允許長度超過 512 位元組的文件 ID。如需詳細資訊，請參閱 issue [#6595](https://github.com/opensearch-project/OpenSearch/issues/6595)。

### 節點角色組態

使用環境變數設定空白節點角色的組態問題已修正。現在使用環境變數設定 `node.roles=` 時，會正確地設定僅協調節點，與 `opensearch.yml` 組態一致。如需詳細資訊，請參閱 issue [#3412](https://github.com/opensearch-project/OpenSearch/issues/3412)。

### JSON 處理限制

OpenSearch 全面針對 JSON 處理（使用 Jackson 程式庫）引入了新的預設限制：

- JSON 物件與陣列的最大巢狀深度限制為 1,000 層。
- JSON 屬性名稱的最大長度限制為 50,000 個單位（位元組或字元，視輸入來源而定）。

這些限制有助於防止潛在的記憶體問題與阻斷服務攻擊。如需詳細資訊，請參閱 issue [#11278](https://github.com/opensearch-project/OpenSearch/issues/11278)。

### 巢狀查詢深度

新增了 `index.query.max_nested_depth` 設定，其預設值為 `20`，最小值為 `1`，用於限制 `nested` 查詢的最大巢狀層級數。如需更多資訊，請參閱問題 [#3268](https://github.com/opensearch-project/OpenSearch/issues/3268)。

### 執行緒集區設定

下列已棄用的執行緒集區設定已移除：
- `thread_pool.test.max_queue_size`
- `thread_pool.test.min_queue_size`
如需更多資訊，請參閱問題 [#2595](https://github.com/opensearch-project/OpenSearch/issues/2595)。

### 索引儲存設定

為改進 `hybridfs` 檔案處理，已移除 `index.store.hybrid.mmap.extensions` 設定。如需更多資訊，請參閱提取請求 [#9392](https://github.com/opensearch-project/OpenSearch/pull/9392)。

### Transport NIO 外掛程式

`transport-nio` 外掛程式已移除。Netty 仍是節點間通訊及用戶端與伺服器間通訊的標準網路框架。如需更多資訊，請參閱問題 [#16887](https://github.com/opensearch-project/OpenSearch/issues/16887)。

### Nodes API 回應格式

Nodes API 回應中索引緩衝區值的格式已變更：

- `total_indexing_buffer_in_bytes` 現在顯示原始位元組（例如 `53687091`）。
- `total_indexing_buffer` 現在顯示人類可讀的格式（例如 `51.1mb`）。

如需更多資訊，請參閱提取請求 [#17070](https://github.com/opensearch-project/OpenSearch/pull/17070)。

### PathHierarchy 斷詞器

駝峰式命名的 `PathHierarchy` 斷詞器名稱已棄用，改用蛇形命名的 `path_hierarchy`。如需更多資訊，請參閱提取請求 [#10894](https://github.com/opensearch-project/OpenSearch/pull/10894)。

### Security 外掛程式

Blake2b 雜湊實作現在會正確使用 salt 參數，因此產生的雜湊值將與先前版本不同（但為正確值）。如需更多資訊，請參閱提取請求 [#5089](https://github.com/opensearch-project/security/pull/5089)。

### k-NN 外掛程式

下列已棄用的設定已從 k-NN 外掛程式中移除：

- `knn.plugin.enabled` 設定
- `index.knn.algo_param.ef_construction` 索引設定
- `index.knn.algo_param.m` 索引設定
- `index.knn.space_type` 索引設定

NMSLIB 引擎現已棄用。建議您改用 Faiss 或 Lucene 引擎。

如需更多資訊，請參閱提取請求 [#2564](https://github.com/opensearch-project/k-NN/pull/2564)。

### Performance Analyzer 外掛程式

`performance-analyzer-rca` 代理程式已移除。此代理程式在連接埠 9600 上提供 Performance Analyzer API，因此指標、批次指標與根本原因分析 (RCA) API，以及 PerfTop 儀表板皆已無法使用。Performance Analyzer 外掛程式仍會預設安裝，並可使用[指標框架]({{site.url}}{{site.baseurl}}/tuning-your-cluster/monitoring/telemetry/metrics/)發布其指標，該框架會透過 OpenTelemetry 匯出指標。如需更多資訊，請參閱 [Performance Analyzer]({{site.url}}{{site.baseurl}}/tuning-your-cluster/monitoring/telemetry/performance-analyzer/) 及問題 [#591](https://github.com/opensearch-project/performance-analyzer-rca/issues/591)。

### SQL 外掛程式

- OpenSearch 查詢領域特定語言 (DSL) 回應格式已移除。
- `DELETE` 陳述式支援已移除。
- `plugins.sql.delete.enabled` 設定已移除。
- 舊版 Spark Connector 模組已棄用。如需連線至 Spark 的相關資訊，請參閱 [`async-query-core`](https://github.com/opensearch-project/sql/blob/main/async-query-core/README.md)。
- 已棄用的 OpenDistro 端點以及帶有 `opendistro` 前綴的舊版設定已移除。
- `plugins.sql.pagination.api` 已移除，且 Scroll API 已棄用。分頁現在預設使用 Point in Time。

如需更多資訊，請參閱問題 [#3248](https://github.com/opensearch-project/sql/issues/3248)。

### OpenSearch Dashboards

- Discover 體驗：

    - `discover:newExperience` 設定已移除。
    - DataGrid 表格功能已移除。

    如需更多資訊，請參閱提取請求 [#9511](https://github.com/opensearch-project/OpenSearch-Dashboards/pull/9511)。

- 視覺化：`dashboards-visualizations` 外掛程式（包括甘特圖視覺化）已移除。建議您改用：

    - Vega 視覺化，以滿足彈性的視覺化需求。
    - 追蹤分析 (Trace analytics)，用於追蹤相關的使用案例。

    如需更多資訊，請參閱問題 [#430](https://github.com/opensearch-project/dashboards-visualizations/issues/430)。

### Dashboards Observability 外掛程式

舊版筆記本功能已從 `dashboards-observability` 移除。主要變更包括：

- 不再支援舊版筆記本（先前儲存在 `.opensearch-observability` 索引中）。
- 僅支援儲存在 `.kibana` 索引（於 2.17 版推出）中的筆記本。
- 您必須先將筆記本遷移至新的儲存系統，才能升級至 3.0 版。

如需更多資訊，請參閱問題 [#2350](https://github.com/opensearch-project/dashboards-observability/issues/2350)。

### 可搜尋快照節點角色

使用可搜尋快照的節點必須具備 `warm` 節點角色。主要變更包括：

- `search` 角色不再支援可搜尋快照。
- 處理可搜尋快照分片的節點必須指派 warm 角色。
- 如果您的叢集使用可搜尋快照，則必須在升級至 3.0 版之前更新節點角色組態。

如需更多資訊，請參閱提取請求 [#17573](https://github.com/opensearch-project/OpenSearch/pull/17573)。

### 查詢群組

查詢群組已重新命名為**工作負載群組**。主要變更包括：

- `wlm/query_group` 端點現在改為 `wlm/workload_group` 端點。
- API 現在回應 `workloadGroupID`，而非 `queryGroupID`。
- 所有工作負載管理叢集設定現在都會加上 `wlm.workload_group` 前綴。

如需更多資訊，請參閱提取請求 [#9813](https://github.com/opensearch-project/OpenSearch/pull/17901)。

### ML Commons 外掛程式

- 已移除 `CatIndexTool`，改用 `ListIndexTool`。
- 非同步批次匯入 API (`POST /_plugins/_ml/_batch_ingestion`) 已移除。如需類似功能，請使用 [OpenSearch Data Prepper]({{site.url}}{{site.baseurl}}/data-prepper/)。如需更多資訊，請參閱提取請求 [#3688](https://github.com/opensearch-project/ml-commons/pull/3688)。

### 羅馬尼亞語分析

`romanian` 分析器現在支援現代 Unicode 形式的羅馬尼亞語，並將下加符 (cedilla) 字元正規化為對應的逗號形式。由於兩種形式目前仍在使用中，建議您為現有的羅馬尼亞語文件重新編製索引，以確保分析與搜尋行為一致。

## 3.10.0

OpenSearch 3.10.0 引入了下列重大變更。

### ML Commons 外掛程式

私有與內部 IP 位址的驗證已更新如下：

- 連結本機位址（`169.254.0.0/16` 與 `fe80::/10`）及雲端執行個體中繼資料位址（`fd00:ec2::/32`、`fd20:ce::254` 與 `100.100.100.200`）一律會遭拒絕，無論 `plugins.ml_commons.connector.private_ip_enabled` 設定為何。對這些位址的請求會失敗，並傳回錯誤 `Remote inference host name has restricted ip address: <host>`。任何使用此類端點的連接器都必須改用其他端點。
- IPv6 唯一本機位址（`fc00::/7`）及本機使用的 NAT64 範圍（`64:ff9b:1::/48`）屬於私有位址。使用這些位址的連接器需要將 `plugins.ml_commons.connector.private_ip_enabled` 設為 `true`；若 `plugins.ml_commons.trusted_connector_private_endpoints_regex` 不為空，該清單中還必須包含相符的運算式。
- `plugins.ml_commons.connector.private_ip_enabled`、`plugins.ml_commons.trusted_connector_private_endpoints_regex` 與 `plugins.ml_commons.connector.restricted_ip_patterns` 設定也適用於使用 `openai/v1/chat/completions` 或 `gemini/v1beta/generatecontent` 介面的串流預測請求。這些請求會直接連線，不經過 JVM 層級的 HTTP 代理伺服器，也不會跟隨重新導向。

如需更多資訊，請參閱[連接器端點設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/#connector-endpoint-settings)以及提取請求 [#5204](https://github.com/opensearch-project/ml-commons/pull/5204) 與 [#5206](https://github.com/opensearch-project/ml-commons/pull/5206)。
