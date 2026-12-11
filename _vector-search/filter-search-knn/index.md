---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "篩選資料"
nav_order: 50
has_children: true
redirect_from:
  - /search-plugins/knn/filter-search-knn/ 
  - /vector-search/filter-search-knn/
---

# 篩選向量搜尋結果

若要精簡向量搜尋結果，您可以使用下列其中一種方法篩選向量搜尋：

- [高效率 k 最近鄰 (k-NN) 篩選]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/efficient-knn-filtering/)：此方法會在向量搜尋 _期間_ 套用篩選，而不是在向量搜尋之前或之後套用，以確保傳回 `k` 個結果（前提是總共至少有 `k` 個結果）。下列引擎支援此方法：
  - 使用 Hierarchical Navigable Small World (HNSW) 方法的 Lucene 引擎
  - 使用 HNSW 或 IVF 方法的 Faiss 引擎
  - 由 [`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)提供的 JVector 引擎，支援在 `knn` 查詢子句內使用篩選條件，語法與 Lucene 和 Faiss 的高效率篩選相同

- [後篩選]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/post-filtering/)：由於此方法在向量搜尋之後執行，若篩選條件的限制性很高，傳回的結果可能遠少於 `k` 個。您可以針對此方法使用下列篩選策略：
    - [布林後篩選]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/post-filtering/#boolean-filter-with-ann-search)：此方法會執行[近似最近鄰 (ANN)]({{site.url}}{{site.baseurl}}/search-plugins/knn/approximate-knn/) 搜尋，然後對結果套用篩選條件。兩個查詢部分會各自獨立執行，然後依據查詢中提供的查詢運算子（`should`、`must` 等）合併結果。
    - [`post_filter` 參數]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/post-filtering/#the-post_filter-parameter)：此方法會對完整資料集執行 [ANN]({{site.url}}{{site.baseurl}}/search-plugins/knn/approximate-knn/) 搜尋，然後對 k-NN 結果套用篩選條件。

- [評分指令碼篩選]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/scoring-script-filter/)：此方法會先預先篩選文件集，然後對篩選後的子集執行精確 k-NN 搜尋。此方法可能有較高的延遲，且在篩選後的子集很大時無法擴展。

- [神經稀疏 ANN 搜尋中的篩選]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/filtering-in-sparse-search/)：此方法會對 `sparse_vector` 欄位上的神經稀疏近似最近鄰 (ANN) 搜尋套用篩選條件。依據為該欄位設定的引擎，篩選條件會在搜尋之前或之後套用。

下表彙整了上述的篩選使用案例。

篩選 | 套用篩選的時機 | 搜尋類型 | 支援的引擎與方法 | `filter` 子句的放置位置
:--- | :--- | :--- | :--- | :---
高效率 k-NN 篩選 | 搜尋期間（前篩選與後篩選的混合） | 近似 | - `lucene` (`hnsw`) <br> - `faiss` (`hnsw`, `ivf`) <br> - `jvector` (`disk_ann`) | 位於 k-NN 查詢子句內。
布林篩選 | 搜尋之後（後篩選） | 近似 | - `lucene` <br> - `faiss` | 位於 k-NN 查詢子句外。必須是葉節點子句。
`post_filter` 參數 | 搜尋之後（後篩選） | 近似 | - `lucene`<br> - `faiss` | 位於 k-NN 查詢子句外。
評分指令碼篩選 | 搜尋之前（前篩選） | 精確 | 不適用 | 位於 script score 查詢子句內。
神經稀疏 ANN 搜尋中的篩選 | 使用 `lucene` 引擎時為搜尋之後（後篩選）。使用 `native` 引擎時為搜尋之前（前篩選）。 | 近似 | `sparse_vector` 欄位引擎：<br> - `lucene` <br> - `native` | 位於 `neural_sparse` 查詢的 `method_parameters` 欄位中。

## 篩選搜尋最佳化

依據您的資料集和使用案例，您可能更重視將召回率最大化或將延遲最小化。下表針對各種 k-NN 搜尋組態，提供為提高召回率或降低延遲而使用的篩選方法指引。表格的前三欄提供數個 k-NN 搜尋組態範例。搜尋組態由下列元素組成：

- 索引中的文件數量，其中一份 OpenSearch 文件對應一個 k-NN 向量。
- 篩選後留在結果中的文件百分比。此值取決於您在查詢中提供的篩選條件的限制程度。表中限制最嚴格的篩選條件會傳回索引中 2.5% 的文件，而限制最寬鬆的篩選條件會傳回 80% 的文件。
- 期望傳回的結果數量 (k)。

在您估算出索引中的文件數量、篩選條件的限制程度以及期望的最近鄰數量後，請使用下表選擇可針對召回率或延遲進行最佳化的篩選方法。

| 索引中的文件數量 | 篩選條件傳回的文件百分比 | k | 為提高召回率而使用的篩選方法 | 為降低延遲而使用的篩選方法 |
| :-- | :-- | :-- | :-- | :-- |
| 10M | 2.5 | 100 | 高效率 k-NN 篩選/評分指令碼 | 評分指令碼 |
| 10M | 38 | 100 | 高效率 k-NN 篩選 | 高效率 k-NN 篩選 |
| 10M | 80 | 100 | 高效率 k-NN 篩選 | 高效率 k-NN 篩選 |
| 1M | 2.5 | 100 | 高效率 k-NN 篩選/評分指令碼 | 評分指令碼 |
| 1M | 38 | 100 | 高效率 k-NN 篩選 | 高效率 k-NN 篩選 |
| 1M | 80 | 100 | 高效率 k-NN 篩選 | 高效率 k-NN 篩選 |
