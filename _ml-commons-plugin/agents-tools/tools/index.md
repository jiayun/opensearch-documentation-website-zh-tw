---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "工具"
parent: Agents and tools
has_children: true
has_toc: false
nav_order: 20
redirect_from: 
  - /ml-commons-plugin/agents-tools/tools/
  - /ml-commons-plugin/agents-tools/tools/cat-index-tool/
  - /ml-commons-plugin/agents-tools/tools/dynamic-tool/
---

# 工具
**2.13 版新增**
{: .label .label-purple }

_工具_ 會執行一組特定的任務。下表列出 OpenSearch 支援的所有工具。

請提供工具的 `type`、`parameters`，以及選用的 `description` 來指定工具。例如，您可以按如下方式指定 `AgentTool`：

```json
{
  "type": "AgentTool",
  "description": "A general agent to answer any question",
  "parameters": {
    "agent_id": "9X7xWI0Bpc3sThaJdY9i"
  }
}
```

每個工具都會接受一組專屬於該工具的參數清單。在前述範例中，`AgentTool` 會接受其將執行的代理程式之 `agent_id`。如需參數清單，請參閱各工具的說明文件。

您也可以使用 [Execute Tool API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/execute-tool/) 直接執行工具，而無須建立代理程式，這對於測試個別工具或執行獨立操作非常實用。

|工具	| 說明	|
|:---	|:---	|
|[`AgentTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/agent-tool/)	|執行任何代理程式。 |
|[`ConnectorTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/connector-tool/)	| 使用[連接器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/connectors/)呼叫任何 REST API 函式。 |
|[`CreateAnomalyDetectorTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/create-anomaly-detector/)	| 讓 LLM 能夠建議建立異常偵測器所需的必要參數。 |
|[`DataDistributionTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/data-distribution-tool/)	| 分析資料集內的資料分佈模式，並比較不同時間區段之間的分佈情況。 |
|[`IndexMappingTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/index-mapping-tool/)	|擷取索引的索引對應與設定資訊。 |
|[`ListIndexTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/list-index-tool/)	|擷取 OpenSearch 叢集的索引資訊。於 OpenSearch 3.0 版中新增，以取代 `CatIndexTool`。 |
|[`LogPatternAnalysisTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/log-pattern-analysis-tool/)	|透過比較分析偵測異常的記錄模式與序列，以執行進階記錄分析。 |
|[`LogPatternTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/log-pattern-tool/)	|分析記錄資料，以擷取並識別各記錄訊息中重複出現的結構模式。 |
|[`MLModelTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/ml-model-tool/)	|執行機器學習模型。	|
|[`NeuralSparseSearchTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/neural-sparse-tool/)	| 執行稀疏向量檢索。 |
|[`PPLTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/ppl-tool/)	|將自然語言轉換為 Piped Processing Language (PPL) 查詢。	|
|[`QueryPlanningTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/)	|根據使用者的自然語言問題建立並執行 OpenSearch DSL 查詢。	|
|[`RAGTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/rag-tool/)	|使用神經搜尋或神經稀疏搜尋來檢索文件，並整合大型語言模型以摘要回答。 |
|[`ReadFromScratchPadTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/scratchpad-tools/)	|在執行期間從代理程式的暫存記事本記憶中讀取筆記與資訊。 |
|[`SearchAlertsTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-alerts-tool/)	|搜尋警示。	|
|[`SearchAnomalyDetectorsTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-anomaly-detectors/)	| 搜尋異常偵測器。	|
|[`SearchAnomalyResultsTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-anomaly-results/)	| 搜尋由異常偵測器產生的異常偵測結果。	|
|[`SearchIndexTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-index-tool/)	|使用以查詢領域特定語言 (DSL) 撰寫的查詢來搜尋索引。 |
|[`SearchMonitorsTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-monitors-tool/)	| 搜尋警示監視器。	|
|[`SearchTemplateFillTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/)	|透過填入已註冊搜尋範本的參數來產生 OpenSearch DSL 查詢。 |
|[`VectorDBTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/vector-db-tool/)	|執行密集向量檢索。	|
|[`VisualizationTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/visualization-tool/)	|在 OpenSearch Dashboards 中尋找視覺化。	|
|[`WebSearchTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/web-search-tool/)	|使用網路搜尋回答使用者的問題。	|
|[`WriteToScratchPadTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/scratchpad-tools/)	|在執行期間將筆記與資訊寫入代理程式的暫存記事本記憶中。 |

## 開發人員資訊

代理程式與工具框架提供了靈活性與擴充性。請參閱[工具程式庫](https://github.com/opensearch-project/skills/tree/main/src/main/java/org/opensearch/agent/tools)以瞭解 OpenSearch 提供的工具。實作 [**Tool** 介面](https://github.com/opensearch-project/ml-commons/blob/main/spi/src/main/java/org/opensearch/ml/common/spi/tools/Tool.java)即可針對不同的使用案例建置自訂工具。
