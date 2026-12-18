---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "分數排名器"
has_children: false
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
nav_order: 117
---

# 分數排名器處理器
於 2.19 版引入
{: .label .label-purple }

`score-ranker-processor` 是一種以排名為基礎的搜尋階段結果處理器，在搜尋執行的查詢階段與擷取階段之間執行。它會攔截查詢階段的結果，接著使用倒數排名融合（reciprocal rank fusion，RRF）演算法，將 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/)的各個查詢子句合併為最終排名的搜尋結果清單。RRF 會根據每份文件在各查詢子句結果中排名的倒數為其評分，再將這些分數加總，因此各查詢子句的相關性分數永遠不需要處於可比較的尺度上。如需更多資訊，請參閱[倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)。

您也可以不使用搜尋管線，改為以[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/)執行 `hybrid` 查詢，並將正規化與合併技術都設定為 `rrf`，藉此使用 RRF 合併查詢子句。

## 請求本文欄位

下表列出所有可用的請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`combination.technique` | 字串 | 用於合併分數的技術。有效值為 `rrf`。選用。預設為 `rrf`。
`combination.rank_constant` | 整數 | 計算倒數分數之前，加到每份文件排名上的常數。有效值範圍為 [1, 10000]。較大的排名常數會使分數更加均勻，降低排名靠前結果的影響力。較小的排名常數會使各排名之間的分數差異更大，讓排名靠前的項目獲得更高權重。選用。預設為 `60`。
`combination.parameters.weights` | 浮點數值陣列 | 指定每個查詢子句所使用的權重。有效值範圍為 [0.0, 1.0]，表示小數形式的百分比。權重越接近 1.0，查詢子句獲得的權重就越高。`weights` 陣列中的值數量必須等於查詢子句的數量。陣列中各值的總和必須等於 1.0。選用。若未提供，所有查詢子句都會獲得相同權重。若要針對單一請求覆寫這些權重，請在 [`hybrid` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#weighting-subqueries)中指定 `weights` 參數。

## 範例

下列請求會建立一個搜尋管線，其中包含一個 `score-ranker-processor`，該處理器使用 `rrf` 合併技術，並採用預設排名常數 `60`：

```json
PUT /_search/pipeline/rrf-pipeline
{
  "description": "Post processor for hybrid RRF search",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

下列請求會將 `rank_constant` 設定為 `40`，並為每個查詢子句套用自訂權重。查詢子句 1 的權重為 0.7，查詢子句 2 的權重為 0.3：

```json
PUT /_search/pipeline/rrf-pipeline
{
  "description": "Post processor for hybrid RRF search",
  "phase_results_processors": [
    {
      "score-ranker-processor": {
        "combination": {
          "technique": "rrf",
          "rank_constant": 40,
          "parameters": {
            "weights": [
              0.7,
              0.3
            ]
          }
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

若要使用此管線，請在包含 `hybrid` 查詢的搜尋請求中指定該管線：

```json
GET /my-nlp-index/_search?search_pipeline=rrf-pipeline
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "passage_text": "running shoes"
          }
        },
        {
          "neural": {
            "passage_embedding": {
              "query_text": "running shoes",
              "model_id": "aVeif4oB5Vm0Tdw8zYO2",
              "k": 5
            }
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

## 相關文件

- [倒數排名融合]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/rrf/)
- [混合搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/)
- [正規化處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/normalization-processor/)
