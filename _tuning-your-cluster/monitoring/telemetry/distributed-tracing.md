---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "分散式追蹤"
parent: Telemetry
grand_parent: Monitoring your cluster
nav_order: 20
redirect_from:
  - /observing-your-data/trace/distributed-tracing/
---

# 分散式追蹤

這是實驗性功能，不建議在生產環境中使用。若要了解此功能的進度更新，或想提供意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/OpenSearch/issues/6750)。
{: .warning}

分散式追蹤會記錄請求通過 OpenSearch 叢集時的路徑。_追蹤（trace）_是單一請求的完整路徑。一筆追蹤包含一系列_追蹤區段（span）_，每個追蹤區段會記錄一次操作的開始與結束時間，並可包含中繼資料，例如屬性與事件。使用分散式追蹤可找出為請求增加延遲的操作，以及錯誤的來源。

分散式追蹤會追蹤 OpenSearch 所處理的請求。若要分析您自己應用程式的追蹤，請參閱 [追蹤分析]({{site.url}}{{site.baseurl}}/observing-your-data/trace/index/)。

## 啟用分散式追蹤

若要啟用分散式追蹤，請先啟用遙測功能旗標，並安裝 `telemetry-otel` 外掛程式。如需詳細資訊，請參閱 [啟用遙測]({{site.url}}{{site.baseurl}}/tuning-your-cluster/monitoring/telemetry/index/#enabling-telemetry)。

接著啟用追蹤：

1. 在每個節點的 `opensearch.yml` 加入下列設定，然後重新啟動節點：

   ```yaml
   telemetry.feature.tracer.enabled: true
   ```
   {% include copy.html %}

2. 更新動態 `telemetry.tracer.enabled` 設定，在執行中的叢集啟用追蹤器：

   ```json
   PUT _cluster/settings
   {
     "persistent": {
       "telemetry.tracer.enabled": true
     }
   }
   ```
   {% include copy-curl.html %}

## 設定追蹤匯出

OpenSearch 會為 HTTP 請求與一部分傳輸請求產生追蹤。OpenSearch 會將已完成的追蹤區段保留在記憶體中，並以批次傳送至匯出器。若要設定匯出，請在 `opensearch.yml` 中指定下列靜態設定。

設定 | 說明
:--- | :---
`telemetry.otel.tracer.exporter.max_queue_size` | 保留在記憶體中的追蹤區段數量上限。佇列已滿時，OpenSearch 會捨棄新的追蹤區段。預設為 `2048`。
`telemetry.otel.tracer.exporter.batch_size` | 單一批次中傳送至匯出器的追蹤區段數量上限。必須小於 `telemetry.otel.tracer.exporter.max_queue_size`。預設為 `512`。
`telemetry.otel.tracer.exporter.delay` | OpenSearch 將追蹤區段傳送至匯出器的時間間隔，即使批次尚未滿也會傳送。預設為 `2s`。
`telemetry.otel.tracer.span.exporter.class` | 用於保存追蹤區段的匯出器。有效值為 `io.opentelemetry.exporter.logging.LoggingSpanExporter`（將追蹤區段寫入 logs 目錄中的 `<cluster-name>_otel_traces.log` 檔案）與 `io.opentelemetry.exporter.otlp.trace.OtlpGrpcSpanExporter`（使用 gRPC 將追蹤區段傳送至 OpenTelemetry Collector）。預設為 `io.opentelemetry.exporter.logging.LoggingSpanExporter`。

若要將追蹤區段傳送至 OpenTelemetry Collector，請在每個節點上執行收集器，並將下列設定加入 `opensearch.yml`。預設情況下，匯出器會將追蹤區段傳送至 `http://localhost:4317/` 端點。您可以從收集器將追蹤區段傳送至追蹤後端，例如 Jaeger 或 OpenSearch：

```yaml
telemetry.otel.tracer.span.exporter.class: io.opentelemetry.exporter.otlp.trace.OtlpGrpcSpanExporter
```
{% include copy.html %}

## 識別來自特定叢集的追蹤
**3.10 版導入**
{: .label .label-purple }

追蹤區段包含 OpenTelemetry 資源屬性 `service.name`，大多數追蹤後端會將其用作分組與篩選追蹤的主要維度。預設情況下，`service.name` 設為 `OpenSearch`，因此當數個叢集匯出至同一個後端時，無法區分彼此的追蹤。

若要識別來自特定叢集的追蹤，請在 `opensearch.yml` 檔案中設定靜態設定 `telemetry.otel.service.name`：

```yaml
telemetry.otel.service.name: my-service
```
{% include copy.html %}

由於這是靜態設定，它會在節點啟動時套用，且無法在執行中的叢集上更新。若未進行此設定，匯出的追蹤區段會繼續將 `service.name` 設為 `OpenSearch`。

## 取樣

追蹤每一個請求都會消耗系統資源。為了減少 OpenSearch 所記錄的追蹤數量，OpenSearch 會對請求進行取樣。屬於既有追蹤的追蹤區段，會沿用該追蹤中第一個追蹤區段所做出的取樣決定。對於會開啟新追蹤的請求，OpenSearch 會在建立第一個追蹤區段之前，依下列順序做出取樣決定：

1. 若請求包含 `trace` HTTP 標頭，OpenSearch 會使用其值。值為 `true` 時會記錄該追蹤，值為 `false` 時會捨棄該追蹤，不論取樣機率為何。
1. 否則，OpenSearch 會依照動態 `telemetry.tracer.sampler.probability` 設定中的機率記錄該追蹤。此設定接受 0 到 1 的值。預設為 `0.01`，亦即對 1% 的請求進行取樣。會開啟新追蹤的傳輸請求（例如節點之間的內部請求）會以較低的比率取樣。

例如，下列請求會對 5% 的請求進行取樣：

```json
PUT _cluster/settings
{
  "persistent": {
    "telemetry.tracer.sampler.probability": 0.05
  }
}
```
{% include copy-curl.html %}

若要對特定請求進行偵錯，請在傳送時將 `trace` 標頭設為 `true`：

```bash
curl -H "trace: true" "http://localhost:9200/_search"
```
{% include copy.html %}

OpenSearch 不支援尾端取樣，也就是在追蹤完成之後才做出取樣決定。若要使用尾端取樣，請將所有追蹤區段匯出至 OpenTelemetry Collector，並在收集器中設定尾端取樣。如需詳細資訊，請參閱 [OpenTelemetry 取樣文件](https://opentelemetry.io/docs/concepts/sampling/#tail-sampling)。
