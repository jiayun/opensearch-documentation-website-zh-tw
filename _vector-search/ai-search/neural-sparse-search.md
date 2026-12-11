---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "神經稀疏搜尋"
parent: AI search
nav_order: 50
has_children: true
redirect_from:
  - /search-plugins/neural-sparse-search/
  - /search-plugins/sparse-search/
---

# 神經稀疏搜尋
2.11 版引入
{: .label .label-purple }

神經稀疏搜尋使用稀疏嵌入模型，將文字表示為稀疏向量。稀疏向量是由 `token: weight` 配對組成的清單，其中每個詞元都是模型詞彙表中的一個詞彙，每個權重則代表該詞彙在文字中的重要性。OpenSearch 將稀疏向量儲存在 [`rank_features`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/rank/) 欄位中，並使用倒排索引進行搜尋，這與 BM25 關鍵字搜尋所使用的資料結構相同。因此，相較於儲存密集向量並執行 k-NN 搜尋的[語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)，神經稀疏搜尋使用的記憶體與 CPU 較少。

若要進一步提升搜尋相關性，您可以使用[混合查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)將神經稀疏搜尋與語意搜尋結合。如需詳細資訊，請參閱[混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/)。

## 設定神經稀疏搜尋

您可以透過下列其中一種方式設定神經稀疏搜尋：

- 自動產生稀疏向量嵌入。設定一個資料匯入管線，在匯入時從文件文字產生稀疏向量嵌入。搜尋時提供純文字，OpenSearch 會將其轉換為稀疏向量。如需設定步驟，請參閱[自動產生稀疏向量嵌入]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-with-pipelines/)。
- 匯入原始稀疏向量，並直接使用稀疏向量進行搜尋。如需設定步驟，請參閱[使用原始向量進行神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-with-raw-vectors/)。

若要在搜尋時使用您自己的稀疏編碼模型或斷詞器模型，請參閱[為神經稀疏搜尋使用自訂組態]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-custom/)。

若要在產生嵌入之前將長文字分割為段落，請使用 `text_chunking` 匯入處理器。如需詳細資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/text-chunking/)。

## 加速神經稀疏搜尋

若要降低搜尋延遲，請建立包含 `neural_sparse_two_phase_processor` 的搜尋管線。此處理器會將查詢詞元分為高權重詞元與低權重詞元。OpenSearch 會先使用高權重詞元為文件評分，並選出排名最前面的文件。接著，OpenSearch 會使用低權重詞元為這些排名最前面的文件重新評分。

若要建立包含兩階段處理器的搜尋管線，請傳送下列請求：

```json
PUT /_search/pipeline/two_phase_search_pipeline
{
  "request_processors": [
    {
      "neural_sparse_two_phase_processor": {
        "tag": "neural-sparse",
        "description": "Creates a two-phase processor for neural sparse search."
      }
    }
  ]
}
```
{% include copy-curl.html %}

接著，將此管線設為您索引的預設搜尋管線：

```json
PUT /my-nlp-index/_settings 
{
  "index.search.default_pipeline" : "two_phase_search_pipeline"
}
```
{% include copy-curl.html %}

兩階段處理器僅適用於 `rank_features` 欄位。若搜尋將此處理器套用至 `sparse_vector` 欄位（神經稀疏 ANN 搜尋所使用的欄位類型），OpenSearch 會拒絕該搜尋。如需處理器參數的相關資訊，請參閱[神經稀疏查詢兩階段處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/neural-sparse-query-two-phase-processor/)。

## 神經稀疏 ANN 搜尋
**3.3 版引入**
{: .label .label-purple }

神經稀疏近似最近鄰 (ANN) 搜尋將稀疏向量儲存在 `sparse_vector` 欄位中，並使用近似搜尋來降低大型資料集上的查詢延遲，同時維持高召回率（大於 0.9）。如需詳細資訊，請參閱[神經稀疏 ANN 搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-ann/)。

您可以為 `sparse_vector` 欄位選擇兩種引擎之一：預設的 Lucene 引擎，以及原生引擎。您可以在欄位對應中選取引擎，兩者的查詢語法相同。如需詳細資訊，請參閱[引擎]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-ann/#engines)。

## 延伸閱讀

- 若要進一步了解稀疏編碼模型的運作方式，並探索 OpenSearch 神經稀疏搜尋的基準測試，請參閱[使用稀疏語意編碼器改善文件檢索](https://opensearch.org/blog/improving-document-retrieval-with-sparse-semantic-encoders/)。
- 若要了解神經稀疏搜尋的基礎知識及其效率，請參閱[深入探討 OpenSearch 2.12 中更快速的語意稀疏檢索](https://opensearch.org/blog/A-deep-dive-into-faster-semantic-sparse-retrieval-in-OS-2.12/)。
- 若要了解如何建置 AI 搜尋應用程式，請參閱[向量搜尋教學]({{site.url}}{{site.baseurl}}/tutorials/vector-search/)。
