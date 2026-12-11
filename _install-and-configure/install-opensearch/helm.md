---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Helm
parent: Installing OpenSearch
nav_order: 15
redirect_from:
  - /opensearch/install/helm/
---

# 使用 Helm 安裝 OpenSearch

Helm 是一種套件管理員，可讓您在 Kubernetes 叢集中輕鬆安裝及管理 OpenSearch。您可以在 YAML 檔案中定義 OpenSearch 組態，並使用 Helm 以版本控制且可重現的方式部署應用程式。

[Helm 套件（chart）](https://github.com/opensearch-project/helm-charts)包含下表所述的資源。

資源 | 說明
:--- | :---
`Chart.yaml` |  套件的相關資訊。
`values.yaml` |  套件的預設組態值。
`templates` |  與值結合以產生 Kubernetes 資訊清單（manifest）檔案的範本。

預設 Helm 套件中的規格支援許多標準使用案例與設定。您可以修改預設套件來設定所需的規格，並設定傳輸層安全性（TLS）和以角色為基礎的存取控制（RBAC）。

如需預設組態、設定安全性的步驟及可設定參數的相關資訊，請參閱
[`README`](https://github.com/opensearch-project/helm-charts/blob/main/README.md)。

此處的說明假設您擁有已預先安裝 Helm 的 Kubernetes 叢集。如需設定 Kubernetes 叢集的步驟，請參閱 [Kubernetes 文件](https://kubernetes.io/docs/setup/)；如需安裝 Helm 的說明，請參閱 [Helm 文件](https://helm.sh/docs/intro/install/)。
{: .note }

## 先決條件

預設 Helm 套件會部署三節點叢集。建議您為此部署準備至少 8 GiB 的可用記憶體。例如，若可用記憶體少於 4 GiB，部署預期會失敗。

OpenSearch 要求每個 Kubernetes 節點上的 `vm.max_map_count` 核心設定至少為 `262144`。若值較低，OpenSearch Pod 將無法通過啟動檢查（bootstrap check），並進入 `CrashLoopBackOff` 狀態。下列步驟中的 `values.yaml` 檔案會將 `sysctlInit.enabled` 設為 `true`，這會執行一個特權 init 容器，在節點上設定 `vm.max_map_count`。若您的節點已完成設定，或叢集不允許特權容器，請移除此設定，改為在節點上設定 `vm.max_map_count`。如需詳細資訊，請參閱[重要設定]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/index/#important-settings)。

對於 OpenSearch 2.12 或更新版本，您必須提供 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 才能啟動叢集。請依照[管理員密碼要求]({{site.url}}{{site.baseurl}}/security/configuration/demo-configuration/#admin-password-requirements)，在 `values.yaml` 的 `extraEnvs` 下設定管理員密碼。OpenSearch 僅在設定示範安全性組態時使用此密碼。若之後要變更管理員密碼，請參閱[變更管理員密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/#changing-the-admin-password)。

## 使用 Helm 安裝 OpenSearch

1. 將 `opensearch` [`helm-charts`](https://github.com/opensearch-project/helm-charts) 儲存庫新增至 Helm：

   ```bash
   helm repo add opensearch https://opensearch-project.github.io/helm-charts/
   ```
   {% include copy.html %}

1. 從套件儲存庫在本機更新可用的套件：

   ```bash
   helm repo update
   ```
   {% include copy.html %}

1. 搜尋與 OpenSearch 相關的 Helm 套件：

   ```bash
   helm search repo opensearch
   ```
   {% include copy.html %}

   回應中會列出可用的套件：

   ```bash
   NAME                            	CHART VERSION	APP VERSION	DESCRIPTION
   opensearch/opensearch           	{{site.opensearch_version}}        	{{site.opensearch_version}}      	A Helm chart for OpenSearch
   opensearch/opensearch-dashboards	{{site.opensearch_dashboards_version}}        	{{site.opensearch_dashboards_version}}      	A Helm chart for OpenSearch Dashboards
   opensearch/data-prepper         	0.3.1        	2.8.0      	A Helm chart for Data Prepper
   ```

1. 建立最精簡的 `values.yaml` 檔案，並將 `<custom-admin-password>` 替換為您的管理員密碼：

   ```yaml
   config:
     opensearch.yml: |-
       cluster.name: opensearch-cluster
       network.host: 0.0.0.0
   extraEnvs:
     - name: OPENSEARCH_INITIAL_ADMIN_PASSWORD
       value: <custom-admin-password>
   sysctlInit:
     enabled: true
   ```
   {% include copy.html %}

1. 部署 OpenSearch：

   ```bash
   helm install my-deployment opensearch/opensearch -f values.yaml
   ```
   {% include copy.html %}

   輸出會顯示已部署的發行實例（release）：

   ```yaml
   NAME: my-deployment
   LAST DEPLOYED: Fri Oct  2 02:28:00 2026
   NAMESPACE: default
   STATUS: deployed
   REVISION: 1
   TEST SUITE: None
   NOTES:
   Watch all cluster members come up.
     $ kubectl get pods --namespace=default -l app.kubernetes.io/component=opensearch-cluster-master -w
   ```

您也可以手動建置 `opensearch-<VERSION>.tgz` 檔案：

1. 複製 [`helm-charts` 儲存庫](https://github.com/opensearch-project/helm-charts/tree/main)：

   ```bash
   git clone https://github.com/opensearch-project/helm-charts.git
   ```
   {% include copy.html %}

1. 前往 `opensearch` 目錄：

   ```bash
   cd helm-charts/charts/opensearch
   ```
   {% include copy.html %}

1. 封裝 Helm 套件：

   ```bash
   helm package .
   ```
   {% include copy.html %}

1. 部署 OpenSearch：

   ```bash
   helm install --generate-name opensearch-<VERSION>.tgz -f /path/to/values.yaml
   ```
   {% include copy.html %}

   Helm 會產生發行實例名稱，例如 `opensearch-{{ site.opensearch_version | split: "." | first }}-1790908448`。解除安裝此發行實例時，請使用此名稱取代 `my-deployment`。

## 驗證部署

若要確認 OpenSearch Pod 已啟動並正在執行，請執行下列命令：

```bash
kubectl get pods --namespace=default -w
```
{% include copy.html %}

等到所有 Pod 的 `READY` 欄都顯示 `1/1`，且 `STATUS` 欄都顯示 `Running` 為止，這大約需要 1 分鐘：

```bash
NAME                          READY   STATUS    RESTARTS   AGE
opensearch-cluster-master-0   1/1     Running   0          41s
opensearch-cluster-master-1   1/1     Running   0          41s
opensearch-cluster-master-2   1/1     Running   0          41s
```

套件會使用 `clusterName` 和 `nodeGroup` 參數，以 `<clusterName>-<nodeGroup>` 格式為 OpenSearch 服務與 Pod 命名。本節中的命令使用預設名稱 `opensearch-cluster-master`。若您變更了其中任一參數，請將 `opensearch-cluster-master` 替換為您的服務名稱。若要列出服務，請執行 `kubectl get svc`。

所有 Pod 就緒後，即可驗證 OpenSearch 是否正在執行。請使用下列其中一種方法。

### 從本機進行連接埠轉送

若要從本機存取 OpenSearch，請設定從 OpenSearch 服務進行的連接埠轉送：

```bash
kubectl port-forward svc/opensearch-cluster-master 9200:9200
```
{% include copy.html %}

讓此命令持續執行，並開啟另一個終端機工作階段。接著傳送請求，以驗證 OpenSearch 是否正在執行：

```bash
curl -XGET https://localhost:9200 -u 'admin:<custom-admin-password>' --insecure
```
{% include copy.html %}

### 使用 exec 進入 Pod

或者，您也可以直接存取 OpenSearch Shell：

```bash
kubectl exec -it opensearch-cluster-master-0 -- /bin/bash
```
{% include copy.html %}

接著從 Pod 內部傳送請求：

```bash
curl -XGET https://localhost:9200 -u 'admin:<custom-admin-password>' --insecure
```
{% include copy.html %}

### 預期回應

以下為回應範例：

```json
{
  "name" : "opensearch-cluster-master-0",
  "cluster_name" : "opensearch-cluster",
  "cluster_uuid" : "72e_wDs1QdWHmwum_E2feA",
  "version" : {
    "distribution" : "opensearch",
    "number" : <version>,
    "build_type" : <build-type>,
    "build_hash" : <build-hash>,
    "build_date" : <build-date>,
    "build_snapshot" : false,
    "lucene_version" : <lucene-version>,
    "minimum_wire_compatibility_version" : "2.19.0",
    "minimum_index_compatibility_version" : "2.0.0"
  },
  "tagline" : "The OpenSearch Project: https://opensearch.org/"
}
```

若您收到 `OpenSearch Security not initialized` 錯誤，表示叢集仍在啟動中。請等待幾分鐘，讓所有節點完全初始化並組成叢集，然後再次嘗試請求。
{: .note }

## 使用 Helm 解除安裝

若要找出您要刪除的 OpenSearch 部署，請執行下列命令：

```bash
helm list
```
{% include copy.html %}

回應會列出目前的 Helm 部署：

```bash
NAME         	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART           	APP VERSION
my-deployment	default  	1       	2026-10-02 02:28:00.553978943 +0000 UTC	deployed	opensearch-{{site.opensearch_version}}	{{site.opensearch_version}}
```

若要解除安裝部署，請執行下列命令：

```bash
helm uninstall my-deployment
```
{% include copy.html %}

解除安裝發行實例並不會刪除儲存 OpenSearch 資料的持續性磁碟區宣告（PVC）。若您重新安裝該發行實例，OpenSearch 會重複使用現有資料，包括原始的管理員密碼。若要刪除資料，請刪除 PVC：

```bash
kubectl delete pvc -l app.kubernetes.io/instance=my-deployment
```
{% include copy.html %}

如需安裝 OpenSearch Dashboards 的說明，請參閱[使用 Helm 安裝 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/helm/)。

## 常見問題

若您的 Pod 無法啟動，請檢閱下列常見問題及建議的解決方式。

對於任何安裝方法都可能發生的問題，例如向 HTTPS 端點傳送 HTTP 請求或管理員密碼遭拒，請參閱[常見問題]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/index/#common-issues)。

### `values.yaml` 中的管理員密碼沒有作用

若 `values.yaml` 包含多個 `extraEnvs` 鍵，Helm 只會使用最後一個。第二個 `extraEnvs` 鍵會在沒有任何提示的情況下取代設定 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 的清單，因此 `helm install` 或 `helm upgrade` 會成功，但 Pod 會反覆重新啟動。請在單一 `extraEnvs` 清單中定義所有環境變數：

```yaml
extraEnvs:
  - name: OPENSEARCH_INITIAL_ADMIN_PASSWORD
    value: <custom-admin-password>
  - name: <another-variable>
    value: <value>
```
{% include copy.html %}

### 錯誤訊息：「Unable to update the internal users file with the hashed password」

當您在 `values.yaml` 的 `securityConfig` 區段中提供自己的安全性組態時，套件會從 Kubernetes Secret 掛載組態檔案，而 Secret 磁碟區是唯讀的。示範組態安裝程式仍會在每個 Pod 啟動時執行，並嘗試將雜湊處理過的管理員密碼寫入 `internal_users.yml`。由於該檔案為唯讀，Pod 會無法啟動，並記錄下列錯誤：

```
Exception updating the admin password : Unable to update the internal users file with the hashed password.
```

若要修正此錯誤，請在 `extraEnvs` 中將 `DISABLE_INSTALL_DEMO_CONFIG` 設為 `true`，以停用示範組態安裝程式：

```yaml
extraEnvs:
  - name: DISABLE_INSTALL_DEMO_CONFIG
    value: "true"
```
{% include copy.html %}

示範組態安裝程式也會建立示範 TLS 憑證，並將 Security 外掛程式設定新增至 `opensearch.yml`。停用後，請在 `values.yaml` 的 `config` 區段中提供您自己的憑證與設定。如需詳細資訊，請參閱[設定 TLS 憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/)。停用示範組態時，OpenSearch 不會使用 `OPENSEARCH_INITIAL_ADMIN_PASSWORD`，因此請在您的 `internal_users.yml` 檔案中設定管理員密碼雜湊。

## 相關文件

- [為生產環境準備叢集]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/index/#preparing-a-cluster-for-production)
