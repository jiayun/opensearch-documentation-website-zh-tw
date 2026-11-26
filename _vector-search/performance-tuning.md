---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "效能調校"
nav_order: 70
has_children: true
redirect_from:
  - /search-plugins/knn/performance-tuning/
---

# 向量搜尋效能調校

本主題提供效能調校建議，以改善近似 k-NN（ANN）搜尋的編製索引與搜尋效能。從高層次來看，k-NN 依下列原則運作：
* 向量索引是依每個 `knn_vector` 欄位／Lucene 分段配對建立。
* 查詢會在分片中的分段上循序執行（與任何其他 OpenSearch 查詢相同）。
* 協調節點會從每個分片傳回的近鄰中，選出最終的 `size` 個近鄰。

下列各節提供關於將 ANN 與使用評分指令碼的精確 k-NN 進行比較的建議。

## 引擎與叢集節點規模建議

用於 ANN 搜尋的三種引擎各有特性，使其中一種在特定情況下比其他引擎更適合使用。請使用下列資訊，協助判斷哪一種引擎最能符合您的需求。

若要最佳化編製索引吞吐量，Faiss 是不錯的選擇。對於相對較小的資料集（最多幾百萬個向量），Lucene 引擎展現較佳的延遲與召回率。Lucene 引擎產生的索引也是受支援引擎中最小的，因此您可以使用記憶體較少的資料節點。如需進一步考量，請參閱[選擇適當的方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#choosing-the-right-method-and-engine)與[記憶體估算]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#memory-estimation)。

考量叢集節點規模時，一般做法是先讓索引在叢集中均勻分散。

## 改善召回率

召回率取決於多項因素，例如向量數量、維度、分段等等。搜尋大量小型分段並彙總結果，比搜尋少量大型分段並彙總結果更能獲得較佳的召回率。若您使用較小的演算法參數，較大的原生程式庫索引較可能損失召回率。為演算法參數選擇較大的值應有助於解決此問題，但會犧牲搜尋延遲與編製索引時間。請務必了解系統對延遲與準確度的需求，再依據實驗選擇分段數量。

預設參數適用於較廣泛的使用案例，但請務必在您的資料集上自行實驗，並選擇適當的值。如需索引層級設定，請參閱[索引設定]({{site.url}}{{site.baseurl}}/vector-search/settings/#index-settings)。

## ANN 與評分指令碼的比較

標準 k-NN 查詢與自訂評分選項的表現不同。請使用一組具代表性的文件執行測試，以確認搜尋結果與延遲是否符合您的預期。

若初始篩選將文件數量減少到不超過 20,000，自訂評分的效果最佳。增加分片數量可以改善延遲，但請務必將分片大小維持在[建議準則]({{site.url}}{{site.baseurl}}/intro/#primary-and-replica-shards)之內。