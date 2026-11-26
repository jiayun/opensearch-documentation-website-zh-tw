---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "文件 API"
has_children: true
has_toc: false
nav_order: 50
redirect_from:
  - /opensearch/rest-api/document-apis/index/
  - /api-reference/document-apis/
---

# 文件 API
**1.0 版推出**
{: .label .label-purple }

文件 API 可讓您對儲存在索引中的文件執行建立、讀取、更新和刪除（CRUD）操作。使用這些 API 管理個別文件，或以批次操作有效率地處理多份文件。

## 操作類型

OpenSearch 文件 API 依其處理的文件數量分為下列類別。

### 單一文件操作

單一文件操作一次處理一份文件。當您需要針對特定文件執行操作，或處理個別記錄時，請使用這些 API：

- 使用 Index Document API 新增文件，或取代具有相同 ID 的現有文件。
- 使用 Get Document API 依文件的唯一 ID 擷取文件。
- 使用 Update Document API 變更現有文件中的特定欄位，而不必重新為整份文件編製索引。
- 使用 Delete Document API 從索引中移除文件。

### 多文件操作

多文件操作會在單一 API 請求中處理多份文件，相較於逐一提交個別請求，可大幅提升效能。處理大型資料集或批次操作時，請一律優先使用多文件 API，因為這些 API 可以：

- 將多項操作合併為一個請求，以減少網路負擔。
- 讓 OpenSearch 能最佳化批次處理，以提升輸送量。
- 盡量減少應用程式與叢集之間的往返次數。

請將多文件操作用於資料匯入管線、大量更新、批次刪除，以及任何需要有效率地處理多份文件的情境。

### 詞彙向量操作

詞彙向量操作會擷取特定文件欄位中詞彙的相關資訊，包括詞彙頻率、位置和位移。請將這些操作用於文字分析、相關性評分及自訂相似度計算。

## 重要考量

**單一索引限制**：所有文件 API 一次只能對單一索引進行操作。`index` 參數只接受一個索引名稱，或指向單一索引的別名。您無法在單一文件 API 請求中指定多個索引。若要跨多個索引執行操作，您必須針對每個索引分別提交請求。

**文件路由**：OpenSearch 使用路由演算法來決定每份文件儲存在哪個分片。根據預設，文件會依其 ID 進行路由，但您可以指定自訂路由值來控制分片的配置位置。擷取、更新或刪除以自訂路由編製索引的文件時，您必須提供相同的路由值。

## 資料複寫模型

OpenSearch 會在各分片間維護多份資料複本，以確保容錯能力與高可用性。此複寫模型以主要-備份模式為基礎，其中一份分片複本作為主要分片，其他複本則作為副本。

### 寫入操作

當您為文件編製索引、更新或刪除文件時，OpenSearch 會遵循下列流程：

1. **路由**：根據文件 ID 或自訂路由值，將操作路由至適當的主要分片。
2. **主要分片處理**：主要分片在本機驗證並執行該操作。
3. **複寫**：主要分片將操作平行轉送至所有作用中的副本分片。
4. **確認**：所有處於同步狀態的副本確認操作後，主要分片會向用戶端確認操作成功。

此流程可確保所有分片複本保持同步，且已確認的寫入在多個節點間具有持久性。

### 讀取操作

讀取操作可由任何分片複本（主要分片或副本）處理，這提供了多項優點：

- **負載分散**：讀取請求會分散至多份分片複本，以提升輸送量並縮短回應時間。
- **高可用性**：若某份分片複本無法使用，OpenSearch 會自動將請求路由至其他複本。
- **一致性**：所有分片複本都包含相同的資料（進行中的操作除外），可確保讀取結果一致。

根據預設，OpenSearch 使用循環配置（round-robin）方式，選取由哪份分片複本處理各個讀取請求。您可以使用許多文件 API 提供的 `preference` 參數來影響此選取方式。

## 重新整理行為

Index、Update、Delete 和 Bulk API 支援 `refresh` 參數，可控制變更何時對搜尋操作可見。了解重新整理行為，對於在資料即時性與系統效能之間取得平衡相當重要。

### 重新整理參數值

`refresh` 參數接受下列值：

- `false`（預設）：不執行任何與重新整理相關的動作。當索引依據 `index.refresh_interval` 設定（預設為 1 秒）自動重新整理時，變更才會變為可見。
- `true`：操作完成後，立即重新整理相關的主要分片和副本分片，讓變更立即可供搜尋。請謹慎使用此選項，因為它可能會大幅影響效能。
- `wait_for`：等待變更透過重新整理變為可見後，才回應用戶端。此選項不會強制立即重新整理，而是等待下一次排定的重新整理，或由其他操作觸發重新整理。

### 選擇適當的重新整理設定

在大多數使用情境中，請使用預設的 `refresh=false` 以獲得最佳效能。請參考下列準則：

- **使用 `false`（預設）**：適用於可接受近即時可見性（1 秒內）的高輸送量編製索引作業。
- **使用 `wait_for`**：適用於您需要確認變更已可搜尋，但不想強制立即重新整理的情況。對於批次操作，此選項比 `refresh=true` 更有效率。
- **謹慎使用 `true`**：僅在您絕對需要立即可見性，且了解其對效能的影響時才使用。頻繁的重新整理會產生效率不佳的索引分段，需要更多資源來進行搜尋與合併。

過度使用 `refresh=true` 會產生許多小型分段並增加合併負擔，可能大幅降低叢集效能。

## 樂觀並行控制

OpenSearch 使用樂觀並行控制，確保文件更新不會以較舊的資料覆寫較新的變更。在可能同時發生多項操作的分散式系統中，此機制不可或缺。

每項變更文件的操作，都會由負責協調的主要分片指派一個序號（`_seq_no`）和一個主要分片任期（`_primary_term`）：

- **序號**：指派給每項操作的嚴格遞增數字。較新操作的序號一律高於較舊操作。
- **主要分片任期**：識別目前的主要分片指派。發生故障後選出新的主要分片時，此值就會變更。

`_seq_no` 和 `_primary_term` 合起來可唯一識別文件的每次變更，讓 OpenSearch 能偵測並防止順序錯亂的更新。

### 使用序號進行條件式更新

您可以在 Index、Update 和 Delete API 中使用 `if_seq_no` 和 `if_primary_term` 參數，確保只有在文件自您擷取後未曾變更的情況下，操作才會成功。OpenSearch 會在 Get API 回應及搜尋結果（有請求時）中傳回目前的 `_seq_no` 和 `_primary_term` 值。

此方法可防止多個用戶端或程序同時修改同一份文件時發生更新遺失的情況。若序號或主要分片任期與目前的值不符，OpenSearch 會傳回版本衝突錯誤，讓您的應用程式能以最新的文件版本重試操作。

## 單一文件操作

- [為文件編製索引]({{site.url}}{{site.baseurl}}/api-reference/document-apis/index-document/)
- [取得文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/get-documents/)
- [更新文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-document/)
- [刪除文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/delete-document/)

## 多文件操作

- [Bulk]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/)
- [串流 Bulk]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk-streaming/)
- [多重取得文件]({{site.url}}{{site.baseurl}}/api-reference/document-apis/multi-get/)
- [依查詢更新]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-by-query/)
- [依查詢刪除]({{site.url}}{{site.baseurl}}/api-reference/document-apis/delete-by-query/)
- [重新為文件編製索引]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/)

## 詞彙向量操作

- [詞彙向量]({{site.url}}{{site.baseurl}}/api-reference/document-apis/termvector/)
- [多重詞彙向量]({{site.url}}{{site.baseurl}}/api-reference/document-apis/mtermvectors/)
