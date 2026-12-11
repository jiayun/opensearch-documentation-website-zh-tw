---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "向量搜尋基礎知識"
parent: Getting started
nav_order: 10
---

# 向量搜尋基礎知識

_向量搜尋_（又稱為_相似度搜尋_或_最近鄰搜尋_）是一種找出與指定輸入最相似項目的技術。使用案例包括用於理解使用者意圖的語意搜尋、推薦功能（例如音樂應用程式中的「您可能也喜歡的其他歌曲」功能）、影像辨識及詐騙偵測。如需向量搜尋的更多背景資訊，請參閱[最近鄰搜尋](https://en.wikipedia.org/wiki/Nearest_neighbor_search)。

## 向量嵌入

傳統搜尋方法仰賴精確的關鍵字比對，而向量搜尋則不同，它使用_向量嵌入_，也就是文字、影像或音訊等資料的數值表示法。這些嵌入以多維向量的形式儲存，能捕捉意義、脈絡或結構上更深層的模式與相似性。例如，大型語言模型 (LLM) 可以從輸入文字建立向量嵌入，如下圖所示。

![從文字產生嵌入]({{site.url}}{{site.baseurl}}/images/vector-search/embeddings.png)

## 相似度搜尋

向量嵌入是高維空間中的向量。其位置與方向能捕捉物件之間有意義的關係。向量搜尋會將查詢向量與已儲存的向量進行比較，並傳回最接近的相符項目，藉此找出最相似的結果。OpenSearch 使用 [k 最近鄰 (k-NN) 演算法](https://en.wikipedia.org/wiki/K-nearest_neighbors_algorithm)找出最相似的向量，並以此高維空間中向量之間的距離來衡量相似度。

在下圖中，`Wild West` 與 `Broncos` 的向量彼此較為接近，而兩者都與 `Basketball` 相距甚遠，反映出它們在語意上的差異。

![相似度搜尋]({{site.url}}{{site.baseurl}}/images/vector-search/vector-similarity.jpg){: width="400px"}

若要深入了解 OpenSearch 支援的向量搜尋類型，請參閱[向量搜尋技術]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/)。

## 計算相似度

向量相似度用於衡量兩個向量在多維空間中的接近程度，OpenSearch 會以此找出最近鄰，並依相關性為結果排名。OpenSearch 支援下列用於計算向量相似度的距離指標（_空間_）。

| 空間類型 | 距離指標 | 說明 |
| :--- | :--- | :--- |
| `l1` | L1（曼哈頓距離） | 加總向量各分量之間差值的絕對值。 |
| `l2` | L2（歐幾里得距離） | 計算差值平方和的平方根，因此會受向量大小影響。 |
| `linf` | L∞（柴比雪夫距離） | 僅使用對應向量元素之間差值絕對值的最大值。 |
| `cosinesimil` | 餘弦相似度 | 衡量向量之間的夾角，因此取決於向量方向而非大小。 |
| `innerproduct` | 內積 | 計算向量的點積。 |
| `hamming` | 漢明距離 | 計算兩個二進位向量（資料類型為 `binary` 的 `knn_vector` 欄位）之間不同的位元數。 |
| `hammingbit` | 漢明距離 | 計算儲存於 `binary` 或 `long` 欄位中的值之間不同的位元數。僅適用於[使用評分指令碼的精確搜尋]({{site.url}}{{site.baseurl}}/vector-search/vector-search-techniques/knn-score-script/)。 |

如需距離指標的更多資訊，請參閱[空間]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-spaces/)。

## 後續步驟

- [準備向量]({{site.url}}{{site.baseurl}}/vector-search/getting-started/vector-search-options/)