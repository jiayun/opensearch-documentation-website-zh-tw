---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "最佳化向量儲存空間"
nav_order: 60
has_children: true
has_toc: false
redirect_from:
  - /vector-search/optimizing-storage/
storage_cards:
- heading: 向量量化
  description: 透過量化向量來減少向量儲存空間
  link: /vector-search/optimizing-storage/knn-vector-quantization/
- heading: 以磁碟為基礎的向量搜尋
  description: 使用量化來降低向量工作負載的營運成本
  link: /vector-search/optimizing-storage/disk-based-vector-search/
---

# 最佳化向量儲存空間

向量搜尋作業可能會耗用大量資源，尤其是在處理大規模向量資料集時。OpenSearch 提供多種最佳化技術來減少記憶體用量。

{% include cards.html cards=page.storage_cards variant="spaced" %}

## 使用 opensearch-jvector 外掛程式進行適合磁碟的量化

由 [`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)提供的 `jvector` 引擎實作了 DiskANN 式的索引編製：它將向量儲存在磁碟上而非記憶體中，並直接從量化向量建置索引。如此一來，無需另外設定量化組態即可減少記憶體用量。

與內建引擎相比，`jvector` 引擎在儲存方面具有下列優勢：

- 它從量化向量建置索引，減少編製索引期間所需的記憶體。
- 它在合併期間以漸進方式精進量化碼本 (codebook)，無需完整重建。
