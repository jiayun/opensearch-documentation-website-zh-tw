---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "工具"
nav_order: 50
has_children: false
nav_exclude: true
permalink: /tools/
redirect_from:
  - /clients/agents-and-ingestion-tools/index/
  - /tools/index/
---

# OpenSearch 工具

OpenSearch 提供命令列工具與公用程式，可用於匯入資料、管理叢集，以及從其他搜尋引擎遷移。支援的工具包括：

- [代理程式與匯入工具](#agents-and-ingestion-tools)
- [OpenSearch CLI](#opensearch-cli)
- [OpenSearch Kubernetes operator]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/operator/)
- [OpenSearch 升級、遷移與比較工具](#opensearch-upgrade-migration-and-comparison-tools)
- [Sycamore](#sycamore)：針對複雜文件執行 AI 驅動的擷取、轉換、載入 (ETL)，以用於向量搜尋與混合搜尋

如需 Data Prepper 的相關資訊，請參閱 [Data Prepper]({{site.url}}{{site.baseurl}}/data-prepper/index/)。Data Prepper 是伺服器端的資料收集器，可篩選、擴充、轉換、正規化及彙總資料，以供下游分析與視覺化使用。

## 代理程式與匯入工具

過去有許多熱門的代理程式與匯入工具可搭配 Elasticsearch OSS 使用，例如 Beats、Logstash、Fluentd、FluentBit 和 OpenTelemetry。OpenSearch 致力於持續支援各式各樣的代理程式與匯入工具，但並非所有工具都已經過測試，或已明確加入對 OpenSearch 的相容性。

作為過渡性的相容性解決方案，OpenSearch 1.x 和 2.x 提供一項設定，可指示叢集傳回版本 7.10.2，而不是其實際版本。

如果您使用的用戶端包含版本檢查，例如 7.x - 7.12.x 之間的 Logstash OSS 或 Filebeat OSS 版本，請啟用此設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "compatibility": {
      "override_main_response_version": true
    }
  }
}
```

[與其他任何設定一樣]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/)，另一種做法是在每個節點的 `opensearch.yml` 中新增下列這一行，然後重新啟動該節點：

```yml
compatibility.override_main_response_version: true
```

Logstash OSS 8.0 引入了一項破壞性變更，所有外掛程式預設都會以 ECS 相容模式執行。如果您使用相容的 [OSS 用戶端](#compatibility-matrices)，則必須覆寫預設值以維持舊有行為：

```yml
ecs_compatibility => disabled
```

### 下載

您可以從 [OpenSearch 下載](https://opensearch.org/downloads.html)頁面下載 Logstash 的 OpenSearch 輸出外掛程式。Logstash 輸出外掛程式與 OpenSearch 及 Elasticsearch OSS（7.10.2 或更低版本）相容。

以下是與 OpenSearch 相容的最新 Beats OSS 版本。如需更多資訊，請參閱下方的「相容性矩陣」一節。

- [Filebeat OSS 7.12.1](https://www.elastic.co/downloads/past-releases/filebeat-oss-7-12-1)
- [Metricbeat OSS 7.12.1](https://www.elastic.co/downloads/past-releases/metricbeat-oss-7-12-1)
- [Packetbeat OSS 7.12.1](https://www.elastic.co/downloads/past-releases/packetbeat-oss-7-12-1)
- [Heartbeat OSS 7.12.1](https://elastic.co/downloads/past-releases/heartbeat-oss-7-12-1)
- [Winlogbeat OSS 7.12.1](https://www.elastic.co/downloads/past-releases/winlogbeat-oss-7-12-1)
- [Auditbeat OSS 7.12.1](https://elastic.co/downloads/past-releases/auditbeat-oss-7-12-1)

部分使用者回報，這些版本的 Beats 搭配資料匯入管線使用時會發生相容性問題。如果您將資料匯入管線與 OpenSearch 搭配使用，請考慮改用 7.10.2 版的 Beats。
{: .note }


## 相容性矩陣

*斜體*儲存格表示未經測試，但會根據現有資訊指出理論上應有的值。


### Logstash 相容性矩陣

| | Logstash OSS 7.0.0 至 7.11.x | Logstash OSS 7.12.x\* | 未搭配 OpenSearch 輸出外掛程式的 Logstash 7.13.x-7.16.x | 搭配 OpenSearch 輸出外掛程式的 Logstash 7.13.x-7.16.x | 搭配 OpenSearch 輸出外掛程式的 Logstash 8.x 至 9.3.x | 搭配 OpenSearch 輸出外掛程式的 Logstash 9.4.x 及更新版本 |
| :---| :--- | :--- | :--- | :--- | :--- | :--- |
| Elasticsearch OSS 7.0.0 至 7.9.x | *是* | *是* | *否* | *是* | *是* | *部分*\*\* |
| Elasticsearch OSS 7.10.2 | *是* | *是* | *否* | *是* | *是* | *部分*\*\* |
| ODFE 1.0 至 1.12 | *是* | *是* | *否* | *是* | *是* | *部分*\*\* |
| ODFE 1.13 | *是* | *是* | *否* | *是* | *是* | *部分*\*\* |
| OpenSearch 1.x 至 2.x | 是（透過版本設定） | 是（透過版本設定） | *否* | *是* | *是* | *部分*\*\* |
| OpenSearch 3.x | *否* | *否* | *否* | *是* | 是 | 部分\*\* |

\* 與 Elasticsearch OSS 相容的最新版本。

\*\* OpenSearch 輸出外掛程式可為事件編製索引，但無法安裝其索引範本。如需更多資訊，請參閱外掛程式儲存庫中的 [issue #288](https://github.com/opensearch-project/logstash-output-opensearch/issues/288)。


<!-- vale off -->
### Beats 相容性矩陣
<!-- vale on -->

| | Beats OSS 7.0.0 至 7.11.x\*\* | Beats OSS 7.12.x\* | Beats 7.13.x |
| :--- | :--- | :--- | :--- |
| Elasticsearch OSS 7.0.0 至 7.9.x | *是* | *是* | 否 |
| Elasticsearch OSS 7.10.2 | *是* | *是* | 否 |
| ODFE 1.0 至 1.12 | *是* | *是* | 否 |
| ODFE 1.13 | *是* | *是* | 否 |
| OpenSearch 1.x 至 2.x | 是（透過版本設定） | 是（透過版本設定） | 否 |
| Logstash OSS 7.0.0 至 7.11.x | *是* | *是* | *是* |
| Logstash OSS 7.12.x\* | *是* | *是* | *是* |
| 搭配 OpenSearch 輸出外掛程式的 Logstash 7.13.x | *是* | *是* | *是* |

\* 與 Elasticsearch OSS 相容的最新版本。

\*\* Beats OSS 包含所有 Apache 2.0 Beats 代理程式（即 Filebeat、Metricbeat、Auditbeat、Heartbeat、Winlogbeat 和 Packetbeat）。

OpenSearch 不支援 7.12.x 之後的 Beats 版本。如果您必須將環境中的 Beats 代理程式更新為較新版本，可以將 Beats 的流量導向 Logstash，並使用 Logstash Output 外掛程式將資料匯入 OpenSearch，藉此因應此不相容問題。
{: .warning }

如需記錄與指標收集工具的建議，請參閱[常見問題](https://opensearch.org/faq/#tools)。

## OpenSearch CLI

OpenSearch CLI 命令列介面（`opensearch-cli`）可讓您從命令列管理 OpenSearch 叢集，並將工作自動化。如需 OpenSearch CLI 的詳細資訊，請參閱 [OpenSearch CLI]({{site.url}}{{site.baseurl}}/tools/cli/)。

## OpenSearch Kubernetes 運算子

OpenSearch Kubernetes Operator 是開放原始碼的 Kubernetes 運算子，可協助在容器化環境中自動部署及佈建 OpenSearch 和 OpenSearch Dashboards。如需如何使用此運算子的相關資訊，請參閱 [OpenSearch Kubernetes Operator]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/operator/)。

## OpenSearch 升級、遷移與比較工具

OpenSearch 遷移工具可協助您遷移至 OpenSearch，以及將 OpenSearch 升級至較新版本。這些工具可協助您使用 Docker 容器在本機設定概念驗證環境，或使用一鍵部署指令碼部署至 AWS。如此一來，您便能在遷移前微調叢集組態，並更有效地管理工作負載。

如需 OpenSearch 遷移工具的詳細資訊，請參閱 [OpenSearch Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/)。

## Sycamore

[Sycamore](https://github.com/aryn-ai/sycamore) 是一個開放原始碼、AI 驅動的文件處理引擎，旨在使用 Python 為檢索增強生成 (RAG) 與語意搜尋準備非結構化資料。Sycamore 支援對各種複雜文件類型進行分塊與擴充，包括報告、簡報、逐字稿和手冊。此外，Sycamore 還能擷取並處理內嵌元素，例如表格、圖片、圖形及其他資訊圖表。接著，它可以使用 [OpenSearch 連接器](https://sycamore.readthedocs.io/en/stable/sycamore/connectors/opensearch.html)將資料載入目標索引，包括向量索引與關鍵字索引。

如需更多資訊，請參閱 [Sycamore]({{site.url}}{{site.baseurl}}/tools/sycamore/)。
