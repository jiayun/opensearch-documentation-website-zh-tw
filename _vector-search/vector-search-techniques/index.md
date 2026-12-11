---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "向量搜尋技術"
nav_order: 15
has_children: true
has_toc: false
redirect_from:
  - /search-plugins/knn/
  - /search-plugins/knn/index/ 
  - /vector-search/vector-search-techniques/     
---

# 向量搜尋技術

OpenSearch 以 *k 最近鄰*（*k-nearest neighbors*，簡稱 *k-NN*）搜尋實作向量搜尋。k-NN 搜尋會在向量索引中找出最接近查詢點的 k 個鄰近項目。為了判定鄰近項目，您可以指定用於測量點與點之間距離的空間（即距離函式）。

OpenSearch 支援下列從向量索引取得 k 個最近鄰的方法：

- [近似搜尋]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/approximate-knn/)（近似 k-NN，或 ANN）：傳回查詢向量的近似最近鄰。近似搜尋演算法會犧牲部分編製索引速度與搜尋準確度，以換取較低的延遲、較小的記憶體使用量以及更佳的可擴充性。在大多數使用案例中，近似搜尋是最佳選擇。

- 精確搜尋：對向量欄位進行暴力式的精確 k-NN 搜尋。OpenSearch 支援下列類型的精確搜尋：
  - [使用評分指令碼的精確搜尋]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/knn-score-script/)：使用評分指令碼，您可以在執行最近鄰搜尋之前，先對索引套用篩選條件。
  - [Painless 擴充功能]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/painless-functions/)：將距離函式新增為 Painless 擴充功能，供您在更複雜的組合中使用。您可以使用此方法對索引執行暴力式的精確向量搜尋，此方法也支援預先篩選。

一般而言，對於較大的資料集，您應選擇 ANN 方法，因為其擴充性明顯較佳。對於您可能想套用篩選條件的較小資料集，您應選擇評分指令碼方法。如果您的使用案例較為複雜，需要將距離函式作為評分方法的一部分，則應使用 Painless 指令碼方法。

## 近似搜尋

OpenSearch 支援多種後端演算法（_方法_）以及用於實作這些演算法的程式庫（_引擎_）。如果您未在欄位對應中指定方法或引擎，OpenSearch 會根據該欄位的壓縮層級加以選擇。如需更多資訊，請參閱[方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)。

[`opensearch-jvector` 外掛程式]({{site.url}}{{site.baseurl}}/install-and-configure/additional-plugins/opensearch-jvector/)提供額外的 `jvector` 引擎與 `disk_ann` 方法。此外掛程式不屬於任何 OpenSearch 發行版本，且無法與 `opensearch-knn` 一併安裝。

## 使用稀疏向量

_神經稀疏搜尋_使用稀疏嵌入模型與反向索引，因此其搜尋延遲與 BM25 相近，且所需的記憶體與 CPU 比密集向量搜尋更少。稀疏嵌入是由詞元與權重配對組成的清單，OpenSearch 會將其儲存在 `rank_features` 或 `sparse_vector` 欄位中。此方法結合了詞彙搜尋的效率與神經網路的語意理解能力。OpenSearch 同時支援透過資料匯入管線自動產生嵌入，以及直接匯入稀疏向量。如需更多資訊，請參閱[神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-search/)。

## 結合多種搜尋技術

_混合搜尋_會在單一查詢中結合多種搜尋技術，例如關鍵字搜尋與以向量為基礎的語意搜尋。搜尋管線會將每個子查詢傳回的分數正規化，並將其合併為單一排名結果清單。此方法適用於語意理解與精確比對同樣重要的查詢。混合查詢也支援後置篩選與彙總。如需更多資訊，請參閱[混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/)。
