---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "神經稀疏查詢兩階段"
nav_order: 60
parent: User-defined search processors
grand_parent: Search pipelines
great_grand_parent: Modifying searches
---

# 神經稀疏查詢兩階段處理器
2.15 版引入
{: .label .label-purple }

`neural_sparse_two_phase_processor` 搜尋處理器旨在為[神經稀疏搜尋]({{site.url}}{{site.baseurl}}/search-plugins/neural-sparse-search/)提供更快速的搜尋管線。原本的方法會以所有詞元為所有文件評分；此處理器將其分為兩個步驟，藉此加速神經稀疏查詢：

1. 由高權重詞元為文件評分，並篩選出排名最前的文件。
2. 由低權重詞元為排名最前的文件重新評分。

## 請求本文欄位

下表列出所有可用的請求欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`enabled` | 布林值 | 控制是否啟用兩階段處理器。預設為 `true`。
`two_phase_parameter` | 物件 | 由鍵值對組成的對應表，表示兩階段參數及其相關值。您可以指定 `prune_ratio`、`expansion_rate` 或 `max_window_size` 的值，也可以指定這三個參數的任意組合。選用。
`two_phase_parameter.prune_type` | 字串 | 用於區分高權重與低權重詞元的修剪策略。預設為 `max_ratio`。如需有效值，請參閱[修剪稀疏向量]({{site.url}}{{site.baseurl}}/api-reference/ingest-apis/processors/sparse-encoding/#pruning-sparse-vectors)。
`two_phase_parameter.prune_ratio` | 浮點數 | 此比率定義高權重與低權重詞元的區分方式。閾值的計算方式為詞元的最高分數乘以其 `prune_ratio`。當 `prune_type` 設為 `max_ratio` 時，有效值範圍為 [0,1]。預設為 `0.4`。
`two_phase_parameter.expansion_rate` | 浮點數 | 第二階段中文件進行微調的比率。第二階段的文件數量等於查詢大小（預設為 10）乘以其擴展率。有效範圍為大於 1.0。預設為 `5.0`
`two_phase_parameter.max_window_size` | 整數 | 可使用兩階段處理器處理的文件數量上限。有效範圍為大於 50。預設為 `10000`。
`tag` | 字串 | 處理器的識別碼。選用。
`description` | 字串 | 處理器的說明。選用。

## 範例

下列範例會建立含有 `neural_sparse_two_phase_processor` 搜尋請求處理器的搜尋管線。

### 建立搜尋管線

下列範例請求會建立含有 `neural_sparse_two_phase_processor` 搜尋請求處理器的搜尋管線。此處理器會在索引層級設定自訂模型 ID，並為兩個特定索引欄位提供不同的預設模型 ID：

```json
PUT /_search/pipeline/two_phase_search_pipeline
{
  "request_processors": [
    {
      "neural_sparse_two_phase_processor": {
        "tag": "neural-sparse",
        "description": "This processor is making two-phase processor.",
        "enabled": true,
        "two_phase_parameter": {
          "prune_ratio": custom_prune_ratio,
          "expansion_rate": custom_expansion_rate,
          "max_window_size": custom_max_window_size
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

### 設定搜尋管線

建立兩階段管線後，請針對您要使用兩階段管線的索引，將 `index.search.default_pipeline` 設定設為該管線的名稱：

```json
PUT /index-name/_settings 
{
  "index.search.default_pipeline" : "two_phase_search_pipeline"
}
```
{% include copy-curl.html %}

## 限制

`neural_sparse_two_phase_processor` 有下列限制。

### 版本支援

`neural_sparse_two_phase_processor` 僅能搭配 OpenSearch 2.15 或更新版本使用。

### 複合查詢支援

僅支援布林[複合查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/index/)。

此外，也支援神經稀疏查詢，以及帶有 boost 參數的布林查詢（不是 boosting 查詢）。

## 範例

下列範例展示使用支援之查詢類型的神經稀疏查詢。

### 單一神經稀疏查詢

```
GET /my-nlp-index/_search
{
  "query": {
    "neural_sparse": {
      "passage_embedding": {
        "query_text": "Hi world"
        "model_id": <model-id>
      }
    }
  }
}
```
{% include copy-curl.html %}

### 巢狀於布林查詢中的神經稀疏查詢

```
GET /my-nlp-index/_search
{
  "query": {
    "bool": {
      "should": [
        {
          "neural_sparse": {
            "passage_embedding": {
              "query_text": "Hi world",
              "model_id": <model-id>
            },
            "boost": 2.0
          }
        }
      ]
    }
  }
}
```
{% include copy-curl.html %}

## P99 延遲指標
OpenSearch 使用部署於三個 m5.4xlarge Amazon Elastic Compute Cloud (Amazon EC2) 執行個體上的 OpenSearch 叢集，對超過 10 個資料集所對應的索引進行神經稀疏查詢 P99 延遲測試。

### 僅文件模式延遲指標

在僅文件（doc-only）模式下，兩階段處理器可大幅降低查詢延遲，如下列延遲指標所示：

- 未使用兩階段處理器的平均延遲：53.56 ms
- 使用兩階段處理器的平均延遲：38.61 ms

整體延遲因此降低約 27.92%。大多數索引在使用兩階段處理器時，延遲都有顯著降低，降幅介於 5.14% 至 84.6%。具體的延遲最佳化幅度取決於索引內的資料分布。

### 雙編碼器模式延遲指標

在雙編碼器（bi-encoder）模式下，兩階段處理器可大幅降低查詢延遲，如下列延遲指標所示：
- 未使用兩階段處理器的平均延遲：300.79 ms
- 使用兩階段處理器的平均延遲：121.64 ms

整體延遲因此降低約 59.56%。大多數索引在使用兩階段處理器時，延遲都有顯著降低，降幅介於 1.56% 至 82.84%。具體的延遲最佳化幅度取決於索引內的資料分布。
