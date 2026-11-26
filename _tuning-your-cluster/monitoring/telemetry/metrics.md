---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "指標"
parent: Telemetry
grand_parent: Monitoring your cluster
nav_order: 10
redirect_from:
  - /monitoring-your-cluster/metrics/
  - /monitoring-your-cluster/metrics/getting-started/
---

# 指標

這是實驗性功能，不建議在生產環境中使用。若要了解此功能的進度更新，或想留下意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/OpenSearch/issues/10141)。
{: .warning}

指標架構會記錄叢集作業的計數器、直方圖與計量器，並使用 `telemetry-otel` 外掛程式匯出。直方圖支援百分位數，而 Stats API 並未提供此功能，因此您可以找出延遲與資源使用量中的異常值。外掛程式與擴充功能可以使用指標架構 API 新增自己的指標。

## 啟用指標

若要啟用指標，請先啟用遙測功能旗標並安裝 `telemetry-otel` 外掛程式。如需詳細資訊，請參閱[啟用遙測]({{site.url}}{{site.baseurl}}/tuning-your-cluster/monitoring/telemetry/index/#enabling-telemetry)。

然後將下列設定加入每個節點的 `opensearch.yml`，並重新啟動節點：

```yaml
telemetry.feature.metrics.enabled: true
```
{% include copy.html %}

## 設定指標匯出

`telemetry-otel` 外掛程式會在本機彙總指標，並依設定的間隔匯出。若要設定匯出，請在 `opensearch.yml` 中指定下列靜態設定。

設定 | 說明
:--- | :---
`telemetry.otel.metrics.publish.interval` | 匯出指標的間隔。預設為 `60s`。
`telemetry.otel.metrics.exporter.class` | 保存指標的匯出器。有效值為 `io.opentelemetry.exporter.logging.LoggingMetricExporter`（將指標寫入 logs 目錄中的 `<cluster-name>_otel_metrics.log` 檔案）以及 `io.opentelemetry.exporter.otlp.metrics.OtlpGrpcMetricExporter`（使用 gRPC 將指標傳送至 OpenTelemetry Collector）。預設為 `io.opentelemetry.exporter.logging.LoggingMetricExporter`。

若要將指標傳送至 OpenTelemetry Collector，請在每個節點上安裝收集器，並將下列設定加入 `opensearch.yml`。依預設，匯出器會將指標傳送至 `http://localhost:4317/` 端點：

```yaml
telemetry.otel.metrics.exporter.class: io.opentelemetry.exporter.otlp.metrics.OtlpGrpcMetricExporter
```
{% include copy.html %}

## 支援的指標類型

指標架構支援下列指標類型。

類型 | 說明
:--- | :---
計數器 | 記錄只會增加的值，例如錯誤數、已處理的位元組數，或請求總數。
上下計數器 | 記錄可增加或減少的值，例如開啟的連線數或作用中的請求數。
直方圖 | 記錄值的分布，例如請求延遲，以便您計算百分位數並找出異常值。若要選擇直方圖的匯出方式，請參閱[直方圖彙總](#histogram-aggregation)。
非同步計量器 | 每次讀取指標時記錄目前的值，例如 CPU 或記憶體使用率。

## 直方圖彙總
**3.10 版導入**
{: .label .label-purple }

依預設，`telemetry-otel` 外掛程式會將直方圖匯出為 OpenTelemetry 指數直方圖（OTLP 中的 `ExponentialHistogram`）。有些指標接收端不接受指數直方圖。若要以明確的桶邊界匯出直方圖（OTLP 中的 `Histogram`），請在 `opensearch.yml` 檔案中設定 `telemetry.otel.metrics.histogram.aggregation.default` 靜態設定：

```yaml
telemetry.otel.metrics.histogram.aggregation.default: explicit_bucket_histogram
```
{% include copy.html %}

此設定接受下列不區分大小寫的值：

- `base2_exponential_bucket_histogram`：將直方圖匯出為指數直方圖。
- `explicit_bucket_histogram`：以明確的桶邊界匯出直方圖，並使用 OpenTelemetry SDK 的預設邊界。

預設值為 `base2_exponential_bucket_histogram`。此設定適用於所有直方圖，與已設定的匯出器無關。由於這是靜態設定，OpenSearch 會在節點啟動時套用，且您無法在執行中的叢集上變更它。若該值不是允許的值之一，節點會無法啟動。變更此設定會改變傳送至接收端的指標類型，因此您可能需要更新使用先前指標類型的儀表板與查詢。

## 監視機器學習工作流程
**3.1 版導入**
{: .label .label-purple }

ML Commons 會將[機器學習 (ML)]({{site.url}}{{site.baseurl}}/ml-commons-plugin/) 作業的指標發佈至指標架構。此外，每 5 分鐘會有一項週期性工作收集並匯出叢集中模型與代理程式的狀態。

此週期性工作會擷取下列屬性。

資源 | 擷取的屬性
:--- | :---
模型 | 部署類型（remote、pretrained 或 custom）、服務提供者、演算法、模型名稱與模型類型
代理程式 | 大型語言模型 (LLM) 介面、模型部署類型、服務提供者、模型類型、記憶類型與模型識別碼

以下是所擷取模型指標的範例：

```text
{is_hidden=false, service_provider=openai, model=gpt-4o-mini, type=llm, deployment=remote, algorithm=REMOTE}
```

以下是所擷取代理程式指標的範例：

```text
{_llm_interface=bedrock/converse/claude, model_deployment=remote, is_hidden=false, model_service_provider=bedrock, model_type=llm, memory_type=conversation_index, model=us.anthropic.claude-sonnet-4-6, type=CONVERSATIONAL}
```

若要啟用 ML 指標，請先[啟用指標](#enabling-metrics)。接著將下列設定加入 `opensearch.yml` 並重新啟動節點：

```yaml
plugins.ml_commons.metrics_collection_enabled: true
plugins.ml_commons.metrics_static_collection_enabled: true
```
{% include copy.html %}

`plugins.ml_commons.metrics_collection_enabled` 設定會啟用 ML 作業指標，且為靜態設定。`plugins.ml_commons.metrics_static_collection_enabled` 設定會啟用週期性工作，且為動態設定，因此您也可以使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 加以更新。
