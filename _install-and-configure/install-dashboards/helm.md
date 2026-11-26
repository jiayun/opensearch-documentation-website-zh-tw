---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Helm
parent: Installing OpenSearch Dashboards
nav_order: 15
redirect_from: 
  - /dashboards/install/helm/
---

# 使用 Helm 安裝 OpenSearch Dashboards

Helm 是一種套件管理員，可讓您在 Kubernetes 叢集中輕鬆安裝及管理 OpenSearch Dashboards。您可以在 YAML 檔案中定義 OpenSearch 組態，並使用 Helm 以版本控制且可重現的方式部署應用程式。

[Helm 套件（chart）](https://github.com/opensearch-project/helm-charts)包含下表所述的資源。

資源 | 說明
:--- | :---
`Chart.yaml` |  chart 的相關資訊。
`values.yaml` |  chart 的預設組態值。
`templates` |  與值結合以產生 Kubernetes 資訊清單檔案的範本。

預設 Helm chart 中的規格支援許多標準使用案例與設定。您可以修改預設 chart 以設定所需的規格，並設定傳輸層安全性（Transport Layer Security，TLS）與角色型存取控制（role-based access control，RBAC）。

如需預設組態、設定安全性的步驟以及可設定參數的相關資訊，請參閱
[README](https://github.com/opensearch-project/helm-charts/tree/main/charts)。

此處的說明假設您已擁有預先安裝 Helm 的 Kubernetes 叢集。如需設定 Kubernetes 叢集的步驟，請參閱 [Kubernetes 文件](https://kubernetes.io/docs/setup/)；如需安裝 Helm 的步驟，請參閱 [Helm 文件](https://helm.sh/docs/intro/install/)。
{: .note }

## 先決條件

安裝 OpenSearch。如需詳細資訊，請參閱[使用 Helm 安裝 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/helm/)。

安裝 OpenSearch Dashboards 之前，請確認 OpenSearch 正在執行。如需詳細資訊，請參閱[驗證部署]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/helm/#verify-the-deployment)。

## 使用 Helm 安裝 OpenSearch Dashboards

下列步驟使用您安裝 OpenSearch 時新增的 `opensearch` Helm 儲存庫。

1. 部署 OpenSearch Dashboards。chart 的預設 CPU 限制 `100m` 過低，OpenSearch Dashboards 無法在啟動探測（startup probe）失敗之前完成啟動，因此下列命令會將 CPU 請求與限制設為 1 個 CPU：

   ```bash
   helm install my-dashboards opensearch/opensearch-dashboards \
     --set resources.requests.cpu=1 \
     --set resources.limits.cpu=1
   ```
   {% include copy.html %}

   若要自訂部署，請使用自訂 YAML 檔案傳入您要覆寫的值。請在檔案中加入 CPU 設定：

   ```yaml
   resources:
     requests:
       cpu: "1"
     limits:
       cpu: "1"
   ```
   {% include copy.html %}

   接著使用自訂檔案部署 OpenSearch Dashboards：

   ```bash
   helm install my-dashboards opensearch/opensearch-dashboards -f customvalues.yaml
   ```
   {% include copy.html %}

   輸出會顯示已部署的 release：

   ```yaml
   NAME: my-dashboards
   LAST DEPLOYED: Fri Oct  2 02:30:49 2026
   NAMESPACE: default
   STATUS: deployed
   REVISION: 1
   TEST SUITE: None
   NOTES:
   1. Get the application URL by running these commands:
     export POD_NAME=$(kubectl get pods --namespace default -l "app.kubernetes.io/name=opensearch-dashboards,app.kubernetes.io/instance=my-dashboards" -o jsonpath="{.items[0].metadata.name}")
     export CONTAINER_PORT=$(kubectl get pod --namespace default $POD_NAME -o jsonpath="{.spec.containers[0].ports[0].containerPort}")
     echo "Visit http://127.0.0.1:8080 to use your application"
     kubectl --namespace default port-forward $POD_NAME 8080:$CONTAINER_PORT
   ```

部署完成後，請依照下列步驟存取 OpenSearch Dashboards：

1. 若要確認 OpenSearch Dashboards pod 正在執行，請使用下列命令：

   ```bash
   kubectl get pods
   ```
   {% include copy.html %}

   請等到 OpenSearch Dashboards pod 在 `READY` 欄中顯示 `1/1`：

   ```bash
   NAME                                                   READY   STATUS    RESTARTS   AGE
   my-dashboards-opensearch-dashboards-567b777979-xx8jj   1/1     Running   0          70s
   opensearch-cluster-master-0                            1/1     Running   0          3m
   opensearch-cluster-master-1                            1/1     Running   0          3m
   opensearch-cluster-master-2                            1/1     Running   0          3m
   ```

1. 從 OpenSearch Dashboards 服務設定連接埠轉送：

   ```bash
   kubectl port-forward svc/my-dashboards-opensearch-dashboards 5601
   ```
   {% include copy.html %}

1. 在網頁瀏覽器中前往 `http://localhost:5601`，並使用您安裝 OpenSearch 時設定的[自訂管理員密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/#setting-the-initial-admin-password)，以 `admin` 使用者身分登入。如需詳細資訊，請參閱[存取 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/index/#accessing-opensearch-dashboards)。

   在 pod 就緒後，OpenSearch Dashboards 可能還需要約 1 分鐘才能完成啟動。在此之前，請求會傳回 `503` 錯誤。如果您收到此錯誤，請稍候再重新載入頁面。
   {: .note}

## 使用 Helm 解除安裝

若要找出您要刪除的 OpenSearch Dashboards 部署，請執行下列命令：

```bash
helm list
```
{% include copy.html %}

回應會列出目前的 Helm 部署：

```bash
NAME         	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART                      	APP VERSION
my-dashboards	default  	1       	2026-10-02 02:30:49.128429961 +0000 UTC	deployed	opensearch-dashboards-{{site.opensearch_dashboards_version}}	{{site.opensearch_dashboards_version}}
my-deployment	default  	1       	2026-10-02 02:28:00.553978943 +0000 UTC	deployed	opensearch-{{site.opensearch_version}}           	{{site.opensearch_version}}
```

若要解除安裝部署，請執行下列命令：

```bash
helm uninstall my-dashboards
```
{% include copy.html %}

## 常見問題

使用 Helm 安裝 OpenSearch Dashboards 時，可能會發生下列問題。

### OpenSearch Dashboards pod 反覆重新啟動且始終無法就緒

如果 OpenSearch Dashboards pod 在 `READY` 欄中顯示 `0/1`，且其 `RESTARTS` 計數持續增加，表示該 pod 可能沒有足夠的 CPU，無法在啟動探測失敗之前完成啟動。若要確認，請執行下列命令：

```bash
kubectl describe pod -l app.kubernetes.io/instance=my-dashboards
```
{% include copy.html %}

輸出的 `Events` 區段包含 `Startup probe failed` 訊息與 `Container dashboards failed startup probe, will be restarted` 訊息。若要修正此問題，請將 CPU 請求與限制提高為 1 個 CPU：

```bash
helm upgrade my-dashboards opensearch/opensearch-dashboards --reuse-values \
  --set resources.requests.cpu=1 \
  --set resources.limits.cpu=1
```
{% include copy.html %}

`--reuse-values` 旗標會保留您安裝 OpenSearch Dashboards 時設定的值。若未使用此旗標，`helm upgrade` 會將您未在命令中指定的所有值重設為 chart 預設值。

### OpenSearch Dashboards 傳回「OpenSearch Dashboards server is not ready yet」

如果 OpenSearch Dashboards pod 在 `READY` 欄中顯示 `1/1`，但 OpenSearch Dashboards 持續數分鐘以上傳回帶有 `OpenSearch Dashboards server is not ready yet` 訊息的 `503` 錯誤，表示 OpenSearch Dashboards 可能無法連線至 OpenSearch。若要確認，請檢查 OpenSearch Dashboards 記錄檔：

```bash
kubectl logs deploy/my-dashboards-opensearch-dashboards
```
{% include copy.html %}

如果記錄檔包含 `ConnectionError` 訊息與 `Unable to retrieve version information from OpenSearch nodes` 訊息，表示 OpenSearch Dashboards 無法連線至 OpenSearch 服務。OpenSearch Dashboards 會透過 `opensearchHosts` 參數中指定的位址連線至 OpenSearch，該參數預設為 `https://opensearch-cluster-master:9200`。如果您的 OpenSearch 服務使用不同的名稱，請將 `opensearchHosts` 設為 `https://<service-name>:9200`，並將 `<service-name>` 替換為您的 OpenSearch 服務名稱：

```bash
helm upgrade my-dashboards opensearch/opensearch-dashboards --reuse-values \
  --set opensearchHosts=https://<service-name>:9200
```
{% include copy.html %}

如需 OpenSearch chart 如何為服務命名的相關資訊，請參閱[驗證部署]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/helm/#verify-the-deployment)。

## 相關文件

- [為生產環境準備 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/index/#preparing-opensearch-dashboards-for-production)
