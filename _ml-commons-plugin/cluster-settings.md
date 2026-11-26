---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "ML Commons 叢集設定"
has_children: false
nav_order: 120
---

# ML 叢集設定

下列設定用來設定 ML Commons 外掛程式。您可以在 `opensearch.yml` 檔案中指定這些設定，或使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 更新它們。本頁的所有 ML Commons 設定皆為動態設定。

若要進一步了解靜態與動態設定，請參閱 [設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/)。

## ML 節點

預設情況下，ML 任務與本機模型只在 ML 節點上執行。若設定時未包含 `data` 節點角色，ML 節點不會儲存任何分片，而是在執行階段計算資源需求。若要使用 ML 節點，請在 `opensearch.yml` 檔案中建立節點。為節點指定自訂名稱，並將節點角色定義為 `ml`：

```yml
node.roles: [ ml ]
```
{% include copy.html %}

若要查看具有專用 ML 節點的叢集範例，請參閱範例 [Docker Compose 檔案](https://github.com/opensearch-project/ml-commons/blob/main/docs/docker/docker-compose.yml)。

## 節點選取設定

ML Commons 支援下列設定，用來選取執行 ML 任務與模型的節點：

- `plugins.ml_commons.only_run_on_ml_node`（動態，布林值）：當值為 `true` 時，本機模型只在 ML 節點上執行。當值為 `false` 時，本機模型會在角色列於 `plugins.ml_commons.task_dispatcher.eligible_node_role.local_model` 的節點上執行。若要在資料節點上測試模型，請將其設為 `false`。預設為 `true`。

- `plugins.ml_commons.task_dispatcher.eligible_node_role.local_model`（動態，清單）：本機模型可以執行的節點角色。此設定僅在 `plugins.ml_commons.only_run_on_ml_node` 為 `false` 時適用。預設為 `["data", "ml"]`。

- `plugins.ml_commons.task_dispatcher.eligible_node_role.remote_model`（動態，清單）：外部託管模型可以執行的節點角色。例如，將其設為 `["ml"]`，即可只在 ML 節點上執行外部託管模型。預設為 `["data", "ml"]`。

- `plugins.ml_commons.task_dispatch_policy`（動態，字串）：將 ML 任務分派至 ML 節點的原則。有效值為 `round_robin`（使用輪詢路由分派任務）與 `least_load`（從所有 ML 節點收集執行階段資訊，例如 JVM 堆積記憶體使用量與執行中的任務，並將任務分派至負載最低的節點）。預設為 `round_robin`。

- `plugins.ml_commons.exclude_nodes._name`（動態，字串）：不執行 ML 任務的節點名稱，或以逗號分隔的節點名稱清單，例如 `node1, node2`。

- `plugins.ml_commons.allow_custom_deployment_plan`（動態，布林值）：當值為 `true` 時，使用者可以依據其權限，將模型部署至特定 ML 節點。預設為 `false`。

建議在正式環境叢集上將 `plugins.ml_commons.only_run_on_ml_node` 設為 `true`。
{: .tip}

## 任務與模型限制設定

ML Commons 支援下列設定，用來限制 ML 任務與模型：

- `plugins.ml_commons.max_ml_task_per_node`（動態，整數）：每個 ML 節點可執行的 ML 任務數量上限。設為 `0` 時，任何節點都不會執行 ML 任務。有效值為 0--10,000。預設為 `10`。

- `plugins.ml_commons.max_model_on_node`（動態，整數）：可部署至每個 ML 節點的模型數量上限。設為 `0` 時，任何節點都無法部署模型。有效值為 0--10,000。預設為 `10`。

- `plugins.ml_commons.max_register_model_tasks_per_node`（動態，整數）：單一節點上可平行執行的模型註冊任務數量上限。設為 `0` 時，任何節點都無法註冊模型。有效值為 0--10。預設為 `10`。

- `plugins.ml_commons.max_deploy_model_tasks_per_node`（動態，整數）：單一節點上可平行執行的模型部署任務數量上限。設為 `0` 時，任何節點都無法部署模型。有效值為 0--10。預設為 `10`。

- `plugins.ml_commons.ml_task_timeout_in_seconds`（動態，整數）：ML 任務可執行的時間（秒）。逾時後，任務會失敗。有效值為 1--86,400。預設為 `600`。

- `plugins.ml_commons.sync_up_job_interval_in_seconds`（動態，整數）：ML Commons 在每個節點上執行工作以同步新部署或已解除部署模型的間隔（秒）。此工作會讓 [Profile API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/profile/) 傳回的執行階段資訊保持最新。設為 `0` 時，ML Commons 會停止同步工作。有效值為 0--86,400。預設為 `10`。

- `plugins.ml_commons.monitoring_request_count`（動態，長整數）：每個節點上受監視的預測請求數量。設為 `0` 時，OpenSearch 會從快取清除所有受監視的預測請求，並停止監視新的預測請求。有效值為 0--10,000,000。預設為 `100`。

- `plugins.ml_commons.max_batch_inference_tasks`（動態，整數）：叢集中可處於 `CREATED` 或 `RUNNING` 狀態的 [批次推論]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/batch-predict/) 任務數量上限。達到此上限時，OpenSearch 會拒絕新的批次推論請求。設為 `0` 時，無法執行任何批次推論任務。有效值為 0--10,000。預設為 `100`。

- `plugins.ml_commons.max_json_size`（動態，整數）：ML Commons 剖析的 JSON 字串大小上限（位元組），例如來自外部託管模型的回應。若 JSON 字串超過此大小，請求會失敗。若要移除上限，請將此值設為 `-1`。預設為 `100000000`（100 MB）。

## 模型註冊設定

預設情況下，ML Commons 只允許註冊來自 OpenSearch 模型儲存庫的 [預訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/)。ML Commons 支援下列設定，用來從其他來源註冊模型：

- `plugins.ml_commons.allow_registering_model_via_url`（動態，布林值）：當值為 `true` 時，使用者可以使用 URL 註冊模型。預設為 `false`。

- `plugins.ml_commons.allow_registering_model_via_local_file`（動態，布林值）：當值為 `true` 時，使用者可以使用本機檔案註冊模型。預設為 `false`。

- `plugins.ml_commons.trusted_url_regex`（動態，字串）：模型 URL 必須符合的 Java 規則運算式，模型才能註冊。預設值允許從任何 HTTP、HTTPS、FTP 或本機檔案 URL 註冊模型檔案。預設為 `"^(https?|ftp|file)://[-a-zA-Z0-9+&@#/%?=~_|!:,.;]*[-a-zA-Z0-9+&@#/%=~_|]"`。

從 URL 註冊模型時，請確認來源值得信任。從不受信任的來源載入模型可能造成安全性風險。如需詳細資訊，請參閱 [不受信任模型的 PyTorch 安全性指南](https://github.com/pytorch/pytorch/blob/main/SECURITY.md#untrusted-models)。
{: .warning}

`plugins.ml_commons.trusted_url_regex` 的預設值並不安全。為了安全性，請將其設為只符合包含您模型之受信任儲存庫的規則運算式，例如 `https://github.com/opensearch-project/ml-commons/blob/main/ml-algorithms/src/test/resources/org/opensearch/ml/engine/algorithms/text_embedding/*`。
{: .warning }

## 連接器端點設定

ML Commons 支援下列設定，用來控制連接器傳送請求的端點。這些設定適用於所有連接器請求，包括串流預測請求：

- `plugins.ml_commons.trusted_connector_endpoints_regex`（動態、清單）：Java 規則運算式清單。只有當連接器的端點 URL 符合其中一個運算式時，OpenSearch 才會接受該連接器。您提供的值會取代整個預設清單。關於預設清單，請參閱[新增受信任的端點]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/index/#adding-trusted-endpoints)。

- `plugins.ml_commons.connector.private_ip_enabled`（動態、布林值）：當 `true` 時，連接器可以將請求傳送至解析為私有 IP 位址的主機。當 `false` 時，若模型的連接器端點解析為此類位址，OpenSearch 會拒絕該模型的預測請求。下列位址為私有位址：RFC 1918 範圍（`10.0.0.0/8`、`172.16.0.0/12` 與 `192.168.0.0/16`）、迴路位址（`127.0.0.0/8` 與 `::1`）、未指定位址（`0.0.0.0` 與 `::`）、IPv6 唯一本機位址（`fc00::/7`）與站台本機位址（`fec0::/10`）、本機使用的 NAT64 範圍（`64:ff9b:1::/48`），以及以 IPv4 對應（`::ffff:a.b.c.d`）、IPv4 相容（`::a.b.c.d`）或 NAT64（`64:ff9b::/96` 或 `64:ff9b:1::/48`）形式承載上述任一 IPv4 範圍的任何 IPv6 位址，包括 DNS AAAA 記錄傳回此類位址的情況。無論此設定為何，連結本機位址（`169.254.0.0/16` 與 `fe80::/10`）與雲端執行個體中繼資料位址（`fd00:ec2::/32`、`fd20:ce::254` 與 `100.100.100.200`）一律會被拒絕，包括此清單中的某個 IPv4 位址以 IPv4 對應、IPv4 相容或 NAT64 形式承載時（例如 `::ffff:169.254.169.254`）。若要將變更套用至已部署的模型，請重新部署該模型。預設值為 `false`。

- `plugins.ml_commons.trusted_connector_private_endpoints_regex`（動態、清單）：Java 規則運算式清單，用來限制連接器可傳送請求的私有端點。此設定僅在 `plugins.ml_commons.connector.private_ip_enabled` 為 `true` 時適用。如果清單包含運算式，主機解析為私有 IP 位址的連接器 URL 必須符合其中一個運算式。如果清單是空的，連接器可以將請求傳送至任何私有端點。若要將變更套用至已部署的模型，請重新部署該模型。預設值為 `[]`。

- `plugins.ml_commons.connector.restricted_ip_patterns`（靜態、清單）：Java 規則運算式清單，其中每個運算式都必須符合完整的 IP 位址。OpenSearch 會將這些運算式與連接器主機所解析到的每個 IP 位址比對，比對時使用 Java 列印位址的格式（例如 `10.0.0.1` 或 `fd00:ec2:0:0:0:0:0:254`），也會與 IPv6 位址中所承載之 IPv4 位址的點分十進位格式比對。無論 `plugins.ml_commons.connector.private_ip_enabled` 設定為何，OpenSearch 都會拒絕傳送至符合任一運算式之位址的請求。預設值為 `[]`。

## 斷路器設定

在執行 ML 工作之前，ML Commons 會檢查記憶體與磁碟使用量。如果使用量超過閾值，OpenSearch 會觸發斷路器、擲出例外狀況，且不會執行該工作。ML Commons 支援下列斷路器設定：

- `plugins.ml_commons.native_memory_threshold`（動態、整數）：ML 工作可以執行的原生記憶體使用量上限，以系統記憶體總量的百分比表示。此斷路器可在載入太多模型時，防止發生記憶體不足錯誤。設為 `0` 時，不會執行任何 ML 工作。設為 `100` 時，會停用斷路器。有效值為 0--100。預設值為 `90`。

- `plugins.ml_commons.jvm_heap_memory_threshold`（動態、整數）：ML 工作可以執行的 JVM 堆積記憶體使用量上限，以 JVM 堆積總量的百分比表示。設為 `0` 時，不會執行任何 ML 工作。設為 `100` 時，會停用斷路器。有效值為 0--100。預設值為 `85`。

- `plugins.ml_commons.disk_free_space_threshold`（動態、位元組大小）：執行 ML 工作所需的最小可用磁碟空間。如果可用磁碟空間低於此值，就會觸發斷路器。若要停用斷路器，請將此值設為 `-1`。預設值為 `5gb`。

## 模型部署設定

ML Commons 支援下列設定，用來自動部署與重新部署模型：

- `plugins.ml_commons.model_auto_deploy.enable`（動態、布林值）：當 `true` 時，如果 OpenSearch 收到某個外部託管模型的預測請求，且該模型尚未部署，就會自動部署該模型。預設值為 `true`。

- `plugins.ml_commons.model_auto_redeploy.enable`（動態、布林值）：當 `true` 時，叢集故障後，OpenSearch 會自動重新部署已部署或部分部署的模型。如果叢集中的所有 ML 節點都故障，模型會進入 `DEPLOY_FAILED` 狀態，且必須手動部署。預設值為 `true`。

- `plugins.ml_commons.model_auto_redeploy.lifetime_retry_times`（動態、整數）：當叢集中的 ML 節點故障，或有新的 ML 節點加入叢集時，OpenSearch 嘗試重新部署已部署或部分部署模型的次數上限。設為 `0` 或負值時，OpenSearch 不會自動重新部署模型。預設值為 `3`。

- `plugins.ml_commons.model_auto_redeploy_success_ratio`（動態、浮點數）：自動重新部署要成功，模型必須重新部署到的可用 ML 節點最小比例。例如，如果比例為 `0.7`，且模型重新部署到 70% 的可用 ML 節點，重新部署即成功。如果模型重新部署到的可用 ML 節點少於 70%，OpenSearch 會重試重新部署，直到成功或達到 `plugins.ml_commons.model_auto_redeploy.lifetime_retry_times` 上限。有效值為 0--1。預設值為 `0.8`。

## 動態批次處理記憶體設定

節點上的所有模型會共用可供[動態批次處理]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/batching-requests/#dynamically-batching-small-prediction-requests)使用的記憶體。當此記憶體耗盡時，OpenSearch 會拒絕新的佇列項目。請使用退避重試遭拒絕的請求，或依工作負載調整記憶體設定。ML Commons 支援下列設定，用來控制此記憶體的數量：

- `plugins.ml_commons.dynamic_batching.memory.fraction`（動態、雙精度浮點數）：用於計算每個節點上可供動態批次處理使用之記憶體數量的最大 JVM 堆積比例。計算所得的值受 `plugins.ml_commons.dynamic_batching.memory.min` 與 `plugins.ml_commons.dynamic_batching.memory.max` 限制。有效值為 0.0--0.1。預設值為 `0.01`。

- `plugins.ml_commons.dynamic_batching.memory.min`（動態、位元組大小）：每個節點上可供動態批次處理使用的記憶體下限。預設值為 `64mb`。

- `plugins.ml_commons.dynamic_batching.memory.max`（動態、位元組大小）：每個節點上可供動態批次處理使用的記憶體上限。此值必須大於或等於 `plugins.ml_commons.dynamic_batching.memory.min`。預設值為 `512mb`。

## 功能設定

ML Commons 支援下列用於啟用與停用功能的設定：

- `plugins.ml_commons.remote_inference.enabled`（動態、布林值）：當 `false` 時，使用者無法建立連接器，也無法使用外部託管的模型來註冊、部署或執行預測。預設為 `true`。

- `plugins.ml_commons.local_model.enabled`（動態、布林值）：當 `false` 時，使用者無法使用本機模型來註冊、部署或執行預測。預設為 `true`。

- `plugins.ml_commons.offline_batch_inference_enabled`（動態、布林值）：當 `false` 時，使用者無法執行[批次推論]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/batch-predict/)，也無法取得或取消批次推論任務。預設為 `true`。

- `plugins.ml_commons.controller_enabled`（動態、布林值）：當 `false` 時，使用者無法使用 [Controller APIs]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/controller-apis/index/) 建立、更新、取得或刪除模型控制器。預設為 `true`。

- `plugins.ml_commons.model_access_control_enabled`（動態、布林值）：當 `true` 且已啟用 Security 外掛程式時，管理員可以使用模型群組來控制模型的存取權限。如需詳細資訊，請參閱[模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control/)。預設為 `false`。

- `plugins.ml_commons.connector_access_control_enabled`（動態、布林值）：當 `true` 時，管理員可以使用 `backend_roles` 控制 Connector APIs 的存取權限。預設為 `false`。

- `plugins.ml_commons.connector.vertexai_enabled`（動態、布林值）：當 `true` 時，使用者可以建立使用 `google_cloud` 通訊協定的連接器。如需詳細資訊，請參閱 [Google Cloud 驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/google-cloud/)。預設為 `false`。

- `plugins.ml_commons.connector.mutual_tls_enabled`（動態、布林值）：當 `true` 時，使用者可以建立連接器，在 `client_config` 中將 `mutual_tls_enabled` 設為 `true`，以使用用戶端憑證進行驗證。如需詳細資訊，請參閱[用戶端憑證驗證]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/http-authentication/#client-certificate-authentication)。預設為 `false`。

- `plugins.ml_commons.mcp_connector_enabled`（動態、布林值）：當 `true` 時，使用者可以建立使用 `mcp_sse` 或 `mcp_streamable_http` 通訊協定的連接器，並註冊使用 MCP 連接器的代理程式。如需詳細資訊，請參閱[連線至外部 MCP 伺服器]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/mcp/mcp-connector/)。預設為 `false`。

- `plugins.ml_commons.safe_delete_model`（動態、布林值）：當 `true` 時，OpenSearch 會在刪除模型之前檢查下游相依性。如果代理程式、搜尋管線、資料匯入管線或其他下游工作正在使用該模型，OpenSearch 會傳回錯誤，且不會刪除該模型。預設為 `false`。

- `plugins.ml_commons.enable_inhouse_python_model`（動態、布林值）：當 `true` 時，使用者可以執行 OpenSearch 支援的 Python 模型，例如[指標關聯]({{site.url}}{{site.baseurl}}/ml-commons-plugin/algorithms/#metrics-correlation)。預設為 `false`。

- `plugins.ml_commons.agent_framework_enabled`（動態、布林值）：當 `true` 時，會啟用代理程式架構（包含代理程式與工具），並允許使用者註冊、執行、刪除、擷取及搜尋代理程式。預設為 `true`。

- `plugins.ml_commons.unified_agent_api_enabled`（動態、布林值）：當 `false` 時，使用者無法使用[統一註冊方法]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/agents/#unified-registration-method)註冊代理程式，也無法使用標準化的 `input` 欄位執行代理程式。預設為 `true`。

- `plugins.ml_commons.execute_tools_enabled`（動態、布林值）：當 `false` 時，使用者無法使用 [Execute Tool API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/execute-tool/) 執行工具。預設為 `true`。

- `plugins.ml_commons.mcp_server_enabled`（動態、布林值）：當 `true` 時，會啟用 [MCP server APIs]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/mcp-server-apis/index/)，讓代理程式可以使用 Model Context Protocol (MCP) 連線至 OpenSearch 並使用其工具。預設為 `false`。

- `plugins.ml_commons.memory_feature_enabled`（動態、布林值）：當 `true` 時，會啟用對話記憶，用於儲存對話中的所有訊息，以供對話式搜尋使用。預設為 `true`。

- `plugins.ml_commons.agentic_memory_enabled`（動態、布林值）：當 `true` 時，會啟用[代理記憶 (agentic memory)]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agentic-memory/)，為 AI 代理程式提供記憶管理，包括工作階段記憶、工作記憶、長期記憶，以及依命名空間整理的記憶歷程。預設為 `true`。

- `plugins.ml_commons.agentic_search_template_enabled`（動態、布林值）：當 `true` 時，會啟用代理搜尋範本 API 與 `SearchTemplateFillTool`。如需詳細資訊，請參閱[填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)。啟用多租用戶時，無論此設定為何，這些 API 與該工具皆無法使用。預設為 `false`。

- `plugins.ml_commons.rag_pipeline_feature_enabled`（動態、布林值）：當 `true` 時，會啟用用於檢索增強生成 (RAG) 的搜尋處理器。RAG 會使用記憶與先前對話中的相關資訊產生回應，以強化查詢結果。預設為 `true`。
