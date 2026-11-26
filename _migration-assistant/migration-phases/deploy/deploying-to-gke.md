---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在 GKE 上部署"
nav_order: 3
parent: Choose your deployment
has_children: true
has_toc: false
---

# 在 Google Kubernetes Engine 上部署 Migration Assistant

Google Kubernetes Engine (GKE) 是在 GCP 上建議使用的正式環境部署途徑。Terraform 模組會佈建遷移所需的 GCP 基礎架構：叢集、網路、快照儲存空間及工作負載身分（workload identity）。

## GKE 部署元件

GKE 途徑會佈建工作流程引擎所依賴的 GCP 基礎架構。Terraform 模組提供下列元件：

- 部署至新的或既有虛擬私有雲 (VPC) 中的 GKE Standard 叢集。
- 使用 Cloud Network Address Translation (NAT) 提供對外存取的私有節點。
- 供 Migration Console 與工作流程 Pod 使用的 Workload Identity Federation for GKE。
- 用於儲存快照的 Cloud Storage 值區，以及授予遷移 Pod 對該值區讀寫權限的服務帳戶存取繫結。
- 供 GKE Pod 與服務使用的次要 IP 範圍。
- 可設定的控制層存取。

`terraform apply` 會在單一步驟中佈建叢集並安裝 Migration Assistant Helm 發行版本（release）。套用之前，請先將 Migration Assistant 容器映像檔複製到您專案中的 Artifact Registry 儲存庫。如需操作說明，請參閱[步驟 1：複製 Migration Assistant 映像檔](#step-1-copy-the-migration-assistant-images)。

## 先決條件

開始之前，請確認您具備下列項目：

- 已啟用計費功能的 GCP 專案。若要建立專案，請執行 `gcloud projects create <PROJECT_ID>`，然後[連結帳單帳戶](https://cloud.google.com/billing/docs/how-to/modify-project)。
- [Terraform](https://developer.hashicorp.com/terraform/install) 1.6 或更新版本，或 [OpenTofu](https://opentofu.org/docs/intro/install/) 1.6 或更新版本。
- 已使用 `gcloud auth application-default login` 完成驗證的 [`gcloud` CLI](https://cloud.google.com/sdk/docs/install)。
- [`kubectl`](https://kubernetes.io/docs/tasks/tools/) 與 [Helm 3](https://helm.sh/docs/intro/install/)。
- 如果您的來源叢集執行 Elasticsearch 7.x 或更早版本，或任何版本的 OpenSearch，則每個來源節點都必須安裝 `repository-gcs` 外掛程式。如需安裝步驟，請參閱 [repository-gcs 外掛程式的來源叢集先決條件]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/#source-cluster-prerequisite-for-the-repository-gcs-plugin)。Elasticsearch 8.0 及更新版本原生支援 Cloud Storage 快照，不需要此外掛程式。
- 已啟用必要的 GCP API：

```bash
gcloud services enable compute.googleapis.com container.googleapis.com storage.googleapis.com
```
{% include copy.html %}

若要讓遷移流量不經過公用網際網路，請在開始之前參閱[私人網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)。其中兩個可用選項需要與其他方協調：Private Service Connect 需要叢集提供者將您的專案加入其接受清單，而 VPC 對等互連則需要對等方建立對應的反向連線。
{: .note }

## 步驟 1：複製 Migration Assistant 映像檔

Migration Assistant 映像檔發佈於 Amazon Public ECR (`public.ecr.aws/opensearchproject/...`)，但 GKE Terraform 模組會從您專案中的 Artifact Registry 儲存庫提取映像檔。請在執行 `terraform apply` 之前，將映像檔複製到 Artifact Registry 儲存庫。

在 `us-central1` 中建立 Artifact Registry 儲存庫：

```bash
gcloud artifacts repositories create migrations \
  --project=<PROJECT_ID> \
  --location=us-central1 \
  --repository-format=docker
```
{% include copy.html %}

設定 Docker 以向 Artifact Registry 進行驗證：

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev
```
{% include copy.html %}

複製您要部署之發行版本中的每個映像檔。將 `<RELEASE>` 取代為您打算傳入作為 `migration_release` 的發行版本標籤（例如 `3.3.5`）：

```bash
REG=us-central1-docker.pkg.dev/<PROJECT_ID>/migrations
for img in migration-console reindex-from-snapshot traffic-capture-proxy traffic-replayer; do
  docker pull public.ecr.aws/opensearchproject/opensearch-migrations-${img}:<RELEASE>
  docker tag  public.ecr.aws/opensearchproject/opensearch-migrations-${img}:<RELEASE> ${REG}/${img}:<RELEASE>
  docker push ${REG}/${img}:<RELEASE>
done
```
{% include copy.html %}

您在下一個步驟中套用的 `migration_release` 標籤，必須存在於此儲存庫中的所有映像檔。
{: .note }

## 步驟 2：使用 Terraform 佈建 GKE 叢集並部署 Migration Assistant

Terraform 模組發佈於 [`opensearch-migrations` 儲存庫](https://github.com/opensearch-project/opensearch-migrations)中的 `deployment/terraform/gcp` 目錄下。請複製 (clone) 您要部署的發行版本標籤，並將 `<RELEASE_TAG>` 取代為已發佈的版本（例如 `3.3.5`）：

```bash
git clone --branch <RELEASE_TAG> --depth 1 --single-branch \
  https://github.com/opensearch-project/opensearch-migrations.git
cd opensearch-migrations/deployment/terraform/gcp
```
{% include copy.html %}

執行 `terraform apply` 會佈建叢集並安裝 Migration Assistant Helm 發行版本。您不需要另外執行 `helm install` 命令。

下表說明常用的變數。如需完整清單，請參閱模組的 `variables.tf`。

| 變數 | 必要/選用 | 預設值 | 說明 |
|:---------|:------------------|:--------|:--------|
| `project` | 必要 | 不適用 | GCP 專案 ID。 |
| `region` | 選用 | `us-central1` | GCP 區域。 |
| `migration_release` | 選用 | `3.3.5` | 套用至所有映像檔的 Migration Assistant 發行版本標籤。此標籤必須存在於步驟 1 的 Artifact Registry 儲存庫中。 |
| `node_machine_type` | 選用 | `e2-standard-4` | 叢集節點的機器類型。 |
| `create_vpc` | 選用 | `true` | 控制要建立新的 VPC (`true`) 或重複使用既有的 VPC (`false`)。 |
| `master_authorized_cidrs` | 選用 | `["0.0.0.0/0"]` | 獲授權存取控制層的 IP 範圍。 |

### 選用：讓遷移流量保持私有

若要讓遷移流量不經過公用網際網路，請在套用 Terraform 組態之前設定私人網路。連線選項由此步驟中使用的相同 Terraform 變數控制，因此您可以分別為來源、目標、快照及控制層路徑設定私人連線。如需操作說明，請參閱 [GKE 上的私人網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-gke/)。新增必要的連線變數，然後繼續進行[套用組態](#apply-the-configuration)。

### 套用組態

初始化模組以下載提供者 (provider)：

```bash
terraform init
```
{% include copy.html %}

佈建 GKE 叢集並部署 Migration Assistant：

```bash
terraform apply \
  -var="project=<PROJECT_ID>" \
  -var="region=<REGION>" \
  -var="migration_release=3.3.5"
```
{% include copy.html %}

## 步驟 3：取得叢集認證資訊

Terraform 會產生叢集名稱，因此在取得認證資訊時，請從模組輸出讀取叢集名稱：

```bash
gcloud container clusters get-credentials $(terraform output -raw cluster_name) \
  --region $(terraform output -raw cluster_location) \
  --project <PROJECT_ID>
```
{% include copy.html %}

## 步驟 4：驗證部署

確認平台 Pod 正在執行：

```bash
kubectl get pods -n ma
```
{% include copy.html %}

您應該會看到 Migration Console、Argo 工作流程控制器及 Argo 伺服器處於 `Running` 狀態。

## 步驟 5：存取 Migration Console

存取 Migration Console：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

存取主控台之後，各部署途徑的遷移流程皆相同：驗證版本、載入範例組態、執行試行遷移、驗證試行遷移，然後執行完整遷移。

## 部署所建立的 GCP 資源

Terraform 會為遷移快照建立 Cloud Storage 值區，並為其產生唯一名稱。Helm 套件（chart）會透過 `migrations-default-gcs-config` ConfigMap 將此值區提供給工作流程使用。根據預設，遷移工作流程會在第一個步驟中於此值區建立新的快照。

如果值區中已有快照，您可以將工作流程設定為重複使用該快照，而不建立新的快照。如需工作流程組態，請參閱[使用既有快照]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/backfill/#using-an-existing-snapshot)。為獲得最佳效能，請將值區保留在與 GKE 叢集相同的區域；跨區域讀取雖然可行，但速度較慢，且會產生輸出流量費用。

## GKE 上的驗證

Migration Assistant 在 GKE 上支援下列驗證方法。

### 基本驗證

建立 Kubernetes 密鑰 (secret) 並在 `authConfig.basic.secretName` 中參照這些密鑰，即可設定基本驗證。

### GCP 服務的驗證

為存取 Cloud Storage 等 GCP 服務，Terraform 模組會透過 Workload Identity，將執行遷移的 Kubernetes 服務帳戶（Migration Console 與 Argo 工作流程執行器）繫結至 GCP 服務帳戶。因此，主控台與遷移工作無須長期有效的認證資訊，即可存取 Cloud Storage 及其他 GCP 服務。

## 移除 GKE 基礎架構

當您不再需要 Migration Assistant 進行復原、重新播放或比較時，請將其移除。請勿在切換 (cutover) 後立即移除。如需就緒檢查清單與移除步驟，請參閱[移除遷移基礎架構]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/remove-migration-infrastructure/#removing-google-kubernetes-engine-deployments)。

## 後續步驟

1. 開啟 Migration Console 並執行 `console --version`。
2. 使用 `workflow configure sample --load` 載入範例工作流程。
3. 執行 `console clusters connection-check`。
4. 依照[使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/getting-started/) 設定並執行您的第一次遷移。

