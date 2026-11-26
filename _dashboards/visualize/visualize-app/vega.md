---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Vega 視覺化"
parent: Visualization types
grand_parent: Creating visualizations in the Visualize application
great_grand_parent: Building data visualizations
nav_order: 180
redirect_from:
  - /dashboards/visualize/vega/
---

# Vega 視覺化

[Vega](https://vega.github.io/vega/) 和 [Vega-Lite](https://vega.github.io/vega-lite/) 是開放原始碼的宣告式語言視覺化工具。您可以搭配 OpenSearch 資料和 [Vega 資料](https://vega.github.io/vega/docs/data/)，使用這些工具建立自訂資料視覺化。這些工具適合能夠熟練地直接撰寫 OpenSearch 查詢的進階使用者。您可以在 Vega 規格中以內嵌方式定義資料來源。

## 何時使用 Vega 視覺化

當您需要標準 OpenSearch 視覺化類型所未提供的視覺化類型或分析功能時，請使用 Vega 視覺化。這些功能包括進階統計分析、自訂互動行為，以及專門的分析技術。

## 啟用 Vega 視覺化

Vega 視覺化預設為啟用。請以 JSON 或 [Hjson](https://hjson.github.io/) 格式撰寫您的 [Vega 規格](https://vega.github.io/vega/docs/specification/)。您可以在一個規格中指定一或多個 OpenSearch 查詢。

若要停用 Vega 視覺化，請在 `opensearch_dashboards.yml` 檔案中將 `vis_type_vega.enabled` 設為 `false`。

## 建立 Vega 視覺化

本頁的範例使用 **Sample e-commerce data** 資料集。若要了解如何新增範例資料集，請參閱[新增範例資料]({{site.url}}{{site.baseurl}}/dashboards/getting-started/data-setup/#add-sample-data)。
{: .note}

下列範例會建立一個網路圖，以視覺化方式呈現範例電子商務資料集中各產品製造商之間的關係。此範例使用 [`adjacency_matrix` 彙總]({{site.url}}{{site.baseurl}}/aggregations/bucket/adjacency-matrix/)，判斷不同製造商的產品在同一筆訂單中一起出現的頻率。

若要為此彙總建立 Vega 視覺化，請依照下列步驟操作：

1. 從左側選單中選取 **Visualize**。
2. 選取 **Create Visualization**，然後選取 **Vega**。
3. 將預設規格替換為下列內容，然後選取 **Update**：

```json
{
  "$schema": "https://vega.github.io/schema/vega/v5.json",
  "description": "Network graph from adjacency matrix aggregation",
  "autosize": "none",
  "width": 500,
  "height": 400,
  "padding": 50,

  "data": [
    {
      "name": "raw",
      "url": {
        "index": "opensearch_dashboards_sample_data_ecommerce",
        "body": {
          "size": 0,
          "aggs": {
            "interactions": {
              "adjacency_matrix": {
                "filters": {
                  "Low Tide Media": {"match": {"manufacturer.keyword": "Low Tide Media"}},
                  "Elitelligence": {"match": {"manufacturer.keyword": "Elitelligence"}},
                  "Oceanavigations": {"match": {"manufacturer.keyword": "Oceanavigations"}}
                }
              }
            }
          }
        }
      },
      "format": {"property": "aggregations.interactions.buckets"}
    },
    {
      "name": "nodes",
      "source": "raw",
      "transform": [
        {"type": "filter", "expr": "indexof(datum.key, '&') === -1"},
        {"type": "window", "ops": ["row_number"], "as": ["index"]},
        {"type": "formula", "as": "x", "expr": "250 + 150 * cos(2 * PI * (datum.index - 1) / 3)"},
        {"type": "formula", "as": "y", "expr": "200 + 150 * sin(2 * PI * (datum.index - 1) / 3)"}
      ]
    },
    {
      "name": "edges",
      "source": "raw",
      "transform": [
        {"type": "filter", "expr": "indexof(datum.key, '&') !== -1"},
        {"type": "formula", "as": "source", "expr": "split(datum.key, '&')[0]"},
        {"type": "formula", "as": "target", "expr": "split(datum.key, '&')[1]"},
        {"type": "lookup", "from": "nodes", "key": "key", "fields": ["source"], "as": ["sourceNode"]},
        {"type": "lookup", "from": "nodes", "key": "key", "fields": ["target"], "as": ["targetNode"]}
      ]
    }
  ],

  "scales": [
    {
      "name": "nodeSize",
      "type": "linear",
      "domain": {"data": "nodes", "field": "doc_count"},
      "range": [400, 2000]
    },
    {
      "name": "linkWidth",
      "type": "linear",
      "domain": {"data": "edges", "field": "doc_count"},
      "range": [2, 8]
    }
  ],

  "marks": [
    {
      "type": "rule",
      "from": {"data": "edges"},
      "encode": {
        "enter": {
          "x": {"field": "sourceNode.x"},
          "y": {"field": "sourceNode.y"},
          "x2": {"field": "targetNode.x"},
          "y2": {"field": "targetNode.y"},
          "stroke": {"value": "#888"},
          "strokeWidth": {"scale": "linkWidth", "field": "doc_count"},
          "strokeOpacity": {"value": 0.6}
        }
      }
    },
    {
      "type": "text",
      "from": {"data": "edges"},
      "encode": {
        "enter": {
          "x": {"signal": "(datum.sourceNode.x + datum.targetNode.x) / 2"},
          "y": {"signal": "(datum.sourceNode.y + datum.targetNode.y) / 2"},
          "text": {"signal": "datum.doc_count"},
          "align": {"value": "center"},
          "baseline": {"value": "middle"},
          "fontSize": {"value": 11},
          "fill": {"value": "#555"}
        }
      }
    },
    {
      "type": "symbol",
      "from": {"data": "nodes"},
      "encode": {
        "enter": {
          "x": {"field": "x"},
          "y": {"field": "y"},
          "size": {"scale": "nodeSize", "field": "doc_count"},
          "fill": {"value": "#4C78A8"},
          "stroke": {"value": "#fff"},
          "strokeWidth": {"value": 2},
          "tooltip": {"signal": "datum.key + ': ' + datum.doc_count + ' docs'"}
        }
      }
    },
    {
      "type": "text",
      "from": {"data": "nodes"},
      "encode": {
        "enter": {
          "x": {"field": "x"},
          "y": {"field": "y"},
          "dy": {"value": -30},
          "text": {"field": "key"},
          "align": {"value": "center"},
          "fontSize": {"value": 12},
          "fontWeight": {"value": "bold"}
        }
      }
    }
  ]
}
```
{% include copy.html %}

下圖顯示產生的網路圖。節點大小代表每個製造商的文件數，邊線粗細則代表同時包含兩個製造商產品的訂單數。

![OpenSearch Dashboards 中的鄰接矩陣網路圖視覺化]({{site.url}}{{site.baseurl}}/images/dashboards/adjacency-graph.png)

## 從多個資料來源建立 Vega 視覺化
於 2.13 版推出
{: .label .label-purple }

繼續操作之前，請確認已在 `config/opensearch_dashboards.yaml` 檔案中啟用下列組態設定。如需組態的詳細資訊，請參閱 `vis_type_vega` [`README`](https://github.com/opensearch-project/OpenSearch-Dashboards/blob/main/src/plugins/vis_type_vega/README.md)。

```
data_source.enabled: true
vis_type_vega.enabled: true
```

在 OpenSearch Dashboards 中設定[多個資料來源]({{site.url}}{{site.baseurl}}/dashboards/management/multi-data-sources/)之後，您就可以使用 Vega 查詢這些資料來源。下列 GIF 動畫顯示在 OpenSearch Dashboards 中建立 Vega 視覺化的過程。

![在 OpenSearch Dashboards 中建立 Vega 視覺化的過程]({{site.url}}{{site.baseurl}}/images/dashboards/configure-vega.gif)

### 步驟 1：設定並連接資料來源

開啟 OpenSearch Dashboards，然後依照下列步驟操作：

1. 從左側選單中選取 **Dashboards Management**。
2. 選取 **Data sources**，然後選取 **Create data source** 按鈕。
3. 在 **Create data source** 頁面上，輸入連線詳細資訊與端點 URL，如下列 GIF 所示。
4. 在 **Home page** 上，選取 **Add sample data**。在 **Data source** 下方，選取您新建立的資料來源，然後選取 **Sample web logs** 資料集的 **Add data button**。

下列 GIF 顯示設定並連接資料來源所需的步驟。

![使用 OpenSearch Dashboards 設定並連接資料來源]({{site.url}}{{site.baseurl}}/images/dashboards/Add_datasource.gif)

### 步驟 2：建立視覺化

1. 從左側選單中選取 **Visualize**。
2. 在 **Visualizations** 頁面上，選取 **Create Visualization**，然後在快顯視窗中選取 **Vega**。

### 步驟 3：新增 Vega 規格

根據預設，查詢會使用本機叢集中的資料。您可以為 Vega 規格中的每個 OpenSearch 查詢個別指派 `data_source_name` 值。如此一來，您便能在單一視覺化中查詢不同資料來源中的多個索引。

1. 確認您建立的資料來源已指定於 `data_source_name` 下方。或者，您也可以在 Vega 規格中，於 `url` 屬性下新增 `data_source_name` 欄位，依名稱指定特定的資料來源。
2. 複製下列 Vega 規格，然後選取右下角的 **Update** 按鈕。視覺化應該就會出現。

```json
{
  $schema: https://vega.github.io/schema/vega-lite/v5.json
  data: {
    url: {
      %context%: true
      %timefield%: @timestamp
      index: opensearch_dashboards_sample_data_logs
      data_source_name: YOUR_DATA_SOURCE_TITLE
      body: {
        aggs: {
          1: {
            date_histogram: {
              field: @timestamp
              fixed_interval: 3h
              time_zone: America/Los_Angeles
              min_doc_count: 1
            }
            aggs: {
              2: {
                avg: {
                  field: bytes
                }
              }
            }
          }
        }
        size: 0
      }
    }
    format: {
      property: aggregations.1.buckets
    }
  }
  transform: [
    {
      calculate: datum.key
      as: timestamp
    }
    {
      calculate: datum[2].value
      as: bytes
    }
  ]
  layer: [
    {
      mark: {
        type: line
      }
    }
    {
      mark: {
        type: circle
        tooltip: true
      }
    }
  ]
  encoding: {
    x: {
      field: timestamp
      type: temporal
      axis: {
        title: @timestamp
      }
    }
    y: {
      field: bytes
      type: quantitative
      axis: {
        title: Average bytes
      }
    }
    color: {
      datum: Average bytes
      type: nominal
    }
  }
}
```
{% include copy.html %}

## 使用 PromQL 查詢 Prometheus 資料
3.10 版引入
{: .label .label-purple }

您可以使用 Vega 或 Vega-Lite 規格，透過 [Prometheus Query Language (PromQL)](https://prometheus.io/docs/prometheus/latest/querying/basics/) 查詢 Prometheus 資料連線。OpenSearch Dashboards 會在伺服器上執行查詢，並將結果以內嵌 `values` 的形式插入規格中，因此瀏覽器不會發出任何外部 HTTP 呼叫。

繼續操作之前，請確認您已在 OpenSearch Dashboards 中設定 Prometheus 資料連線。如需詳細資訊，請參閱[將 Prometheus 連接至 OpenSearch]({{site.url}}{{site.baseurl}}/dashboards/management/connect-prometheus/)。
{: .note}

### 規格欄位

新增 `data.url` 物件，並將 `%type%` 設為 `prometheus`。`data.url` 物件支援下列欄位。

| 欄位 | 必要 | 說明 |
|-------|----------|-------------|
| `%type%` | 是 | 必須設為 `prometheus`。 |
| `%datasource%` | 是 | 在 OpenSearch Dashboards 中設定的 Prometheus 資料連線名稱。 |
| `%context%` | 是 | 必須設為 `true`。將儀表板的時間範圍套用至 PromQL 查詢。 |
| `body.query` | 是 | 要評估的 PromQL 運算式，例如 `rate(http_requests_total[5m])`。若要在單一請求中執行多個運算式，請以分號（`;`）分隔。 |
| `%maxdatapoints%` | 否 | 每個序列的最大資料點數。OpenSearch Dashboards 會計算出可讓每個序列維持在此限制內的步進間隔。使用此欄位可讓圖表在較長的時間範圍內仍保持快速回應。 |
| `%step%` | 否 | 步進間隔（以秒為單位），例如 `60`。同時提供兩者時，此欄位優先於 `%maxdatapoints%`。 |

### 回應欄位

OpenSearch Dashboards 會為每個資料點傳回一筆記錄。每筆記錄都包含下列欄位，您可以在 Vega 編碼中參照這些欄位。

| 欄位 | 類型 | 說明 |
|-------|------|-------------|
| `Time` | 數字 | 資料點的時間戳記，以自 Unix 紀元起算的毫秒數表示。 |
| `Series` | 字串 | 時間序列的完整標籤集，格式為 Prometheus 指標字串，例如 `up{job="node"}`。當 `body.query` 包含多個運算式時，每個 `Series` 值的開頭都會有一個用來識別其運算式的字母。例如，第一個運算式的 `Series` 值為 `A: up{job="node"}`。 |
| `Labels` | 物件 | 序列的個別標籤，以鍵值組表示，例如 `{"job": "node", "instance": "localhost:9100"}`。 |
| `Value` | 數字 | 此時間戳記的樣本值。 |

### 範例

下列 Vega-Lite 規格會建立一張折線圖，繪製儀表板時間範圍內每秒的 HTTP 請求速率：

```json
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "data": {
    "url": {
      "%type%": "prometheus",
      "%datasource%": "my_prometheus_connection",
      "%context%": true,
      "%maxdatapoints%": 500,
      "body": {
        "query": "rate(http_requests_total[5m])"
      }
    }
  },
  "mark": "line",
  "encoding": {
    "x": {
      "field": "Time",
      "type": "temporal",
      "axis": { "title": "Time" }
    },
    "y": {
      "field": "Value",
      "type": "quantitative",
      "axis": { "title": "Requests / second" }
    },
    "color": {
      "field": "Series",
      "type": "nominal"
    },
    "tooltip": [
      { "field": "Time", "type": "temporal" },
      { "field": "Series", "type": "nominal" },
      { "field": "Value", "type": "quantitative" }
    ]
  }
}
```
{% include copy.html %}

請將 `my_prometheus_connection` 替換為您所設定的 Prometheus 資料連線名稱。
{: .note}

### 限制

- Vega PromQL 查詢僅支援本機叢集上的 Prometheus 資料連線。不支援透過[多個資料來源]({{site.url}}{{site.baseurl}}/dashboards/management/multi-data-sources/)新增的遠端叢集資料連線。
- 如果查詢傳回超過 2,000 個序列，OpenSearch Dashboards 會顯示警告並截斷結果。請縮小 PromQL 查詢範圍，以減少傳回的序列數量。
- 如果 PromQL 結果超過 30,000 個資料點，OpenSearch Dashboards 會顯示警告，並在序列邊界處截斷結果。請使用 `%maxdatapoints%` 或 `%step%` 減少傳回的資料點數量。

## 其他資源

下列資源提供有關 OpenSearch Dashboards 中 Vega 視覺化的更多資訊：

- [使用 Vega 視覺化提升 OpenSearch Dashboards 的易用性](https://opensearch.org/blog/Improving-Dashboards-usability-with-Vega/)

## 後續步驟

- 若要選擇其他視覺化類型，請參閱[視覺化類型]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/viz-types/)。
- 若要將此視覺化新增至儀表板，請參閱[建立儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/)。
