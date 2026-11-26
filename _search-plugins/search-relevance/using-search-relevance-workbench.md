---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋相關性工作台"
nav_order: 20
parent: Optimizing search quality
has_children: true
---

# 搜尋相關性工作台
自 3.1 版開始提供
{: .label .label-purple }

在搜尋應用程式中，調整相關性是一項持續且反覆進行的工作，目的是為終端使用者提供正確的搜尋結果。搜尋相關性工作台中的工具可協助搜尋相關性工程師與業務使用者，為應用程式使用者打造盡可能最佳的搜尋體驗。它不會隱藏內部資訊，讓工程師能在必要時進行實驗並調查細節。

搜尋相關性工作台包含一個可簡化搜尋品質評估流程的[前端元件](https://github.com/opensearch-project/dashboards-search-relevance)。
前端使用 [OpenSearch Search Relevance 外掛程式](https://github.com/opensearch-project/search-relevance) 作為後端，以管理各項工具所提供的資源。例如，多數使用案例涉及建立並使用搜尋組態、查詢集與判斷清單。這些資源皆由 Search Relevance 外掛程式建立、更新、刪除與維護。當您對相關性的改善感到滿意時，可以取用實驗的輸出，並手動將變更部署至搜尋應用程式。

在進行更有結構的實驗之前，您可以使用[單一查詢比較 UI]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/compare-search-results/) 快速分析單一查詢。

## 關鍵相關性概念

搜尋相關性工作台會依所提供的不同實驗類型，仰賴不同的元件：

* [查詢集]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/query-sets/)：_查詢集_是查詢的集合。這些查詢用於搜尋相關性評估的實驗。
* [搜尋組態]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/search-configurations/)：_搜尋組態_描述在實驗中執行查詢所使用的模式。
* [判斷清單]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/judgments/)：_判斷_是一項評分，描述某份特定文件對指定查詢的相關性。多項判斷會彙整成判斷清單。
* [實驗]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/experiments/)：_實驗_是一項受控測試，旨在評估演算法的有效性。系統提供多種類型的實驗。

## 可用的搜尋結果品質實驗

搜尋相關性工作台提供三種類型的實驗：

* [搜尋結果比較]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/comparing-search-results/)：比較兩種搜尋組態的結果。
* [搜尋品質評估]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/evaluate-search-quality/)：依據檢索到的結果與判斷清單計算搜尋品質指標，以評估特定搜尋組態的檢索品質。
* [混合搜尋最佳化]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/optimize-hybrid-search/)：找出混合搜尋查詢的最佳參數集。

## 建立查詢集

若要比較搜尋組態，請建立一組用於執行搜尋的查詢。如果您可以存取符合 User Behavior Insights (UBI) 規格的搜尋行為資料，可以將請求傳送至 `_plugins/search_relevance/query_sets/create` 端點。

下列範例請求會將手動定義的查詢集上傳至搜尋相關性工作台：


```json
PUT _plugins/_search_relevance/query_sets
{
  "name": "TVs",
  "description": "TV queries",
  "sampling": "manual",
  "querySetQueries": [
    {
      "queryText": "tv"
    },
    {
      "queryText": "led tv"
    }
  ]
}
```
{% include copy-curl.html %}


回應包含您將用來進行實驗的查詢集的 `query_set_id`：

```json
{
  "query_set_id": "1856093f-9245-449c-b54d-9aae7650551a",
  "query_set_result": "CREATED"
}
```

## 建立搜尋組態

搜尋組態指定查詢集中每個查詢的執行方式。若要建立搜尋組態，您可以將搜尋請求傳送至 `_plugins/search_relevance/search_configurations` 端點。
每個搜尋組態都包含 `search_configuration_name` 與 `query_body`。

### 範例：建立兩個搜尋組態

在第一個實驗中，您將探索對 `title` 欄位加上權重 `10` 會如何影響搜尋組態。首先，將目前的搜尋組態上傳至 OpenSearch：

```json
PUT _plugins/_search_relevance/search_configurations
{
  "name": "my_production_config",
  "query": "{\"query\":{\"multi_match\":{\"query\":\"%queryText%\",\"fields\":[\"id\",\"title\",\"category\",\"bullets\",\"description\",\"attrs.Brand\",\"attrs.Color\"]}}}",
  "index": "ecommerce"
}
```
{% include copy-curl.html %}

回應包含搜尋組態 ID：

```json
{
  "search_configuration_id": "122fbde8-d593-4d71-96d4-cbe3b4977468",
  "search_configuration_result": "CREATED"
}
```

接著，建立另一個搜尋組態，並對 `title` 欄位套用權重 `10`：

```json
PUT _plugins/_search_relevance/search_configurations
{
  "name": "title_boost",
  "query": "{\"query\":{\"multi_match\":{\"query\":\"%queryText%\",\"fields\":[\"id\",\"title^10\",\"category\",\"bullets\",\"description\",\"attrs.Brand\",\"attrs.Color\"]}}}",
  "index": "ecommerce"
}
```
{% include copy-curl.html %}

回應包含已提升權重的搜尋組態 ID，並指出是否成功建立：

```json
{
  "search_configuration_id": "0d687614-df5b-4b6b-8110-9d8c6d407963",
  "search_configuration_result": "CREATED"
}
```

## 執行搜尋結果清單比較實驗

若要執行第一個實驗，您需要一個查詢集與兩個搜尋組態（以及對應的索引）。透過比較搜尋結果，您可以衡量修改搜尋組態對搜尋結果的影響。若要建立實驗，請將請求傳送至  `_plugins/search_relevance/experiments` 端點：


```json
PUT _plugins/_search_relevance/experiments
{
 "querySetId": "1856093f-9245-449c-b54d-9aae7650551a",
 "searchConfigurationList": ["122fbde8-d593-4d71-96d4-cbe3b4977468", "0d687614-df5b-4b6b-8110-9d8c6d407963"],
 "size": 10,
 "type": "PAIRWISE_COMPARISON"
}
```
{% include copy-curl.html %}

回應包含實驗 ID：

```json
{
  "experiment_id": "dbae9786-6ea0-413d-a500-a14ef69ef7e1",
  "experiment_result": "CREATED"
}
```

若要擷取實驗結果，請使用傳回的 `experiment_id`：

```json
GET _plugins/_search_relevance/experiments/dbae9786-6ea0-413d-a500-a14ef69ef7e1
```
{% include copy-curl.html %}

回應會提供詳細的實驗結果：

<details open markdown="block">
  <summary>
    回應
  </summary>

```json
{
  "took": 3,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": ".plugins-search-relevance-experiment",
        "_id": "dbae9786-6ea0-413d-a500-a14ef69ef7e1",
        "_score": 1,
        "_source": {
          "id": "dbae9786-6ea0-413d-a500-a14ef69ef7e1",
          "timestamp": "2025-06-14T14:02:17.347Z",
          "type": "PAIRWISE_COMPARISON",
          "status": "COMPLETED",
          "querySetId": "1856093f-9245-449c-b54d-9aae7650551a",
          "searchConfigurationList": [
            "122fbde8-d593-4d71-96d4-cbe3b4977468",
            "0d687614-df5b-4b6b-8110-9d8c6d407963"
          ],
          "judgmentList": [],
          "size": 10,
          "results": [
            {
              "snapshots": [
                {
                  "searchConfigurationId": "0d687614-df5b-4b6b-8110-9d8c6d407963",
                  "docIds": [
                    "B01M1D0KL1",
                    "B07YSMD3Z9",
                    "B07V4CY9GZ",
                    "B074KFP426",
                    "B07S8XNWWF",
                    "B07XBJR7GY",
                    "B075FDWSHT",
                    "B01N2Z17MS",
                    "B07F1T4JFB",
                    "B07S658ZLH"
                  ]
                },
                {
                  "searchConfigurationId": "122fbde8-d593-4d71-96d4-cbe3b4977468",
                  "docIds": [
                    "B07Q45SP9P",
                    "B074KFP426",
                    "B07JKVKZX8",
                    "B07THVCJK3",
                    "B0874XJYW8",
                    "B08LVPWQQP",
                    "B07V4CY9GZ",
                    "B07X3BS3DF",
                    "B074PDYLCZ",
                    "B08CD9MKLZ"
                  ]
                }
              ],
              "queryText": "led tv",
              "metrics": [
                {
                  "metric": "jaccard",
                  "value": 0.11
                },
                {
                  "metric": "rbo50",
                  "value": 0.03
                },
                {
                  "metric": "rbo90",
                  "value": 0.13
                },
                {
                  "metric": "frequencyWeighted",
                  "value": 0.2
                }
              ]
            },
            {
              "snapshots": [
                {
                  "searchConfigurationId": "0d687614-df5b-4b6b-8110-9d8c6d407963",
                  "docIds": [
                    "B07X3S9RTZ",
                    "B07WVZFKLQ",
                    "B00GXD4NWE",
                    "B07ZKCV5K5",
                    "B07ZKDVHFB",
                    "B086VKT9R8",
                    "B08XLM8YK1",
                    "B07FPP6TB5",
                    "B07N1TMNHB",
                    "B09CDHM8W7"
                  ]
                },
                {
                  "searchConfigurationId": "122fbde8-d593-4d71-96d4-cbe3b4977468",
                  "docIds": [
                    "B07Q7VGW4Q",
                    "B00GXD4NWE",
                    "B07VML1CY1",
                    "B07THVCJK3",
                    "B07RKSV7SW",
                    "B010EAW8UK",
                    "B07FPP6TB5",
                    "B073G9ZD33",
                    "B07VXRXRJX",
                    "B07Q45SP9P"
                  ]
                }
              ],
              "queryText": "tv",
              "metrics": [
                {
                  "metric": "jaccard",
                  "value": 0.11
                },
                {
                  "metric": "rbo50",
                  "value": 0.07
                },
                {
                  "metric": "rbo90",
                  "value": 0.16
                },
                {
                  "metric": "frequencyWeighted",
                  "value": 0.2
                }
              ]
            }
          ]
        }
      }
    ]
  }
}
```

</details>

## 在 OpenSearch Dashboards 中使用 Search Relevance Workbench

您可以在 OpenSearch Dashboards 中建立所有 Search Relevance Workbench 元件，並將實驗結果視覺化。
在此範例中，您將建立相同的實驗並檢視其結果。

在左側導覽窗格中，依序選取 **OpenSearch Plugins** > **Search Relevance**，然後選取 **Query Set Comparison**，如下圖所示。

![選取查詢集比較實驗]({{site.url}}{{site.baseurl}}/images/search-relevance-workbench/select_query_set_comparison.png)

選取您建立的查詢集 (`TVs`) 與搜尋組態 (`my_production_config`、`title_boost`)，然後選取 **Start Evaluation**，如下圖所示。

![定義查詢集比較實驗]({{site.url}}{{site.baseurl}}/images/search-relevance-workbench/query_set_comparison_experiment_definition.png)

系統會自動將您導向實驗總覽表格，如下圖所示。

![實驗總覽表格]({{site.url}}{{site.baseurl}}/images/search-relevance-workbench/experiment_table_overview.png)

若要檢視結果，請選取最上方（最近一次）的實驗。實驗檢視頁面會顯示三個元素：
1. 實驗參數。
2. 實驗產生的彙總指標，如下圖所示。
![比較實驗的彙總指標]({{site.url}}{{site.baseurl}}/images/search-relevance-workbench/aggregate_metrics_comparison_experiment.png)
3. 每個查詢的個別指標。

若要以視覺方式評估兩個結果集之間的差異，請選取一個查詢事件。
