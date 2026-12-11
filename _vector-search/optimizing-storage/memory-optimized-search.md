---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "記憶體最佳化搜尋"
parent: Optimizing vector storage
nav_order: 30
---

# 記憶體最佳化搜尋
**3.1 版推出**
{: .label .label-purple }

記憶體最佳化搜尋讓 Faiss 引擎無須將整個向量索引載入堆積外 (off-heap) 記憶體，也能有效率地執行。若未啟用此最佳化，Faiss 通常會將完整索引載入記憶體；當索引大小超過可用的實體記憶體時，這種做法可能難以維持。使用記憶體最佳化搜尋時，引擎會將索引檔案進行記憶體對應 (memory-map)，並依賴作業系統的檔案快取來處理搜尋請求。這種做法可避免不必要的 I/O，並讓重複讀取可直接由系統快取提供。

記憶體最佳化搜尋只會影響搜尋操作，編製索引的方式不變。
{: .note }

## 限制

在 OpenSearch 中使用記憶體最佳化搜尋時，適用下列限制：

- **對於在 OpenSearch 2.19 之前建立的索引，無論是否啟用記憶體最佳化模式，引擎都會將資料載入記憶體**。
- 記憶體最佳化搜尋僅支援搭配 [HNSW 方法]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#hnsw-parameters-1)的 [Faiss 引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#faiss-engine)。
- 記憶體最佳化搜尋不支援 [IVF]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/#ivf-parameters) 或[乘積量化 (PQ)]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/faiss-product-quantization)。
- 若要啟用或停用記憶體最佳化搜尋，必須重新啟動索引。

若您使用 IVF 或 PQ，無論是否啟用記憶體最佳化模式，引擎都會將資料載入記憶體。
{: .important }

## 組態

若要啟用記憶體最佳化搜尋，請在建立索引時將 `index.knn.memory_optimized_search` 設為 `true`：

```json
PUT /test_index
{
  "settings": {
    "index.knn": true,
    "index.knn.memory_optimized_search": true
  },
  "mappings": {
    "properties": {
      "vector_field": {
        "type": "knn_vector",
        "dimension": 128,
        "method": {
          "name": "hnsw",
          "engine": "faiss"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

若要在現有索引上啟用記憶體最佳化搜尋，您必須先關閉索引、更新設定，然後再重新開啟索引：

```json
POST /test_index/_close
```
{% include copy-curl.html %}

```json
PUT /test_index/_settings
{
  "index.knn.memory_optimized_search": true
}
```
{% include copy-curl.html %}

```json
POST /test_index/_open
```
{% include copy-curl.html %}

## 與磁碟型搜尋整合

當您為欄位設定 `1x` 壓縮，並明確將已棄用的 `mode` 參數設為 `on_disk` 時，即使未在索引層級啟用記憶體最佳化，該欄位仍會自動啟用記憶體最佳化搜尋。此組合需要使用 `faiss` 引擎。如需更多資訊，請參閱 [`mode` 參數]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-memory-optimized/#the-mode-parameter)。


記憶體最佳化搜尋與[磁碟型搜尋]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/disk-based-vector-search/)不同，因為它不使用壓縮或量化，只會改變搜尋期間載入及存取向量資料的方式。
{: .note }

## 效能最佳化

啟用記憶體最佳化搜尋時，[暖機 API]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning-search/#warm-up-the-index) 只會載入搜尋操作所需的基本資訊，例如開啟連往底層 Faiss 索引檔案的串流。這種最少量的暖機可帶來：
- 更快的初始搜尋。
- 更低的記憶體負擔。
- 更有效率的資源使用。

對於停用記憶體最佳化搜尋的欄位，暖機程序會將向量載入堆積外記憶體。

## 後續步驟

- [磁碟型向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/disk-based-vector-search/)
- [向量量化]({{site.url}}{{site.baseurl}}/vector-search/optimizing-storage/knn-vector-quantization/)
- [效能調校]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning/)
