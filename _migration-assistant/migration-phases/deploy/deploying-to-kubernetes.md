---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在其他 Kubernetes 平台上部署"
nav_order: 4
parent: Choose your deployment
permalink: /migration-assistant/migration-phases/deploy/deploying-to-kubernetes/
---

# 在其他 Kubernetes 平台上部署 Migration Assistant

有些受管雲端路徑具備專用工具，包括 Amazon Elastic Kubernetes Service (Amazon EKS) 與 Google Kubernetes Engine (GKE)。若要在這些路徑以外的任何 Kubernetes 平台上執行 Migration Assistant，請使用此路徑。這包括任何雲端上的自行管理叢集（例如您在 AWS 或 Google Cloud Platform (GCP) 上自建的叢集）、其他受管 Kubernetes 服務、Rancher 或 OpenShift 等自行管理平台，以及本機評估。與受管雲端路徑不同，此路徑需要您自行佈建周邊的平台基礎架構。

若要使用具備專用工具的建議正式環境路徑，AWS 請參閱[在 Amazon EKS 上部署 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/)，GCP 請參閱[在 Google Kubernetes Engine 上部署 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。

## 建議使用案例

在下列情況下使用此路徑：

- 您已在執行自行管理的 Kubernetes 平台，並且熟悉如何設定叢集身分、儲存空間、記錄及映像檔庫（registry）存取。
- 您在 AWS 或 GCP 等雲端上自行管理 Kubernetes，並偏好自行設定平台整合。
- 您正在使用 `minikube` 或 `kind` 於本機測試 Migration Assistant。

## 您的責任

在此路徑上，Migration Assistant 執行的工作流程引擎與其他所有路徑相同，但它**不會**自動佈建或設定周邊平台。您必須自行提供下列元件：

- 用於需驗證之來源或目標叢集的叢集身分（例如，用於 Signature Version 4 目標的 AWS IAM 角色，或使用 Workload Identity 設定的 GCP 服務帳戶）。
- 隔離網路的映像檔存取，例如將映像檔複製到您自己的映像檔庫。
- 快照儲存空間，以及遷移 Pod 讀取與寫入快照儲存空間所需的存取權限（例如 Amazon S3 或 Google Cloud Storage 儲存貯體）。
- 與您平台可觀測性堆疊整合的記錄與指標。
- 針對您的平台調整的儲存類別與節點自動調整規模。

遷移引擎、工作流程模型和主控台體驗皆與受管雲端路徑相同。

## 先決條件

開始之前，請確認您已具備下列項目：

- Kubernetes 1.24 或更新版本。
- 已為您的叢集設定 [`kubectl`](https://kubernetes.io/docs/tasks/tools/)。
- [Helm 3](https://helm.sh/docs/intro/install/)。
- 從叢集到來源和目標叢集的網路連線。
- 支援動態佈建的 StorageClass。

## 使用 Minikube 進行本機評估

若要進行本機測試，請使用儲存庫中的輔助指令碼。這是在準備正式環境平台之前體驗工作流程模型最快速的方式。

### 本機建置的先決條件

本機建置需要下列先決條件：

- JDK 11--17（`localTesting.sh` 會從原始碼建置容器映像檔）
- Docker
- `minikube`、`kubectl` 及 Helm 3
- Docker 至少可使用 8 個 vCPU 與 12 GB RAM。

Migration Assistant 映像檔很大（合計數 GB）。如果 Docker 沒有足夠的記憶體，指令碼會失敗並顯示不明確的錯誤訊息。
{: .warning }

### 步驟 1：複製發行標籤

複製發行標籤：

```bash
git clone --branch 3.2.1 https://github.com/opensearch-project/opensearch-migrations
cd opensearch-migrations/deployment/k8s
```
{% include copy.html %}

### 步驟 2：執行本機測試指令碼

執行本機測試指令碼：

```bash
./localTesting.sh
```
{% include copy.html %}

此指令碼會啟動 Minikube、建置容器映像檔、安裝 Helm 套件（chart），並部署測試用的來源與目標叢集。此路徑請用於學習與驗證，而非作為正式環境的藍圖。

### 驗證部署

若要驗證 Pod 是否正在執行並存取 Migration Console，請執行下列命令：

```bash
kubectl get pods -n ma
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

## 在其他 Kubernetes 平台上進行正式環境部署

若要在其他 Kubernetes 平台上進行正式環境部署，請依照下列步驟操作。

### 步驟 1：選擇映像檔來源

Migration Assistant 映像檔發佈至公開的容器映像檔庫（Amazon Public ECR，`public.ecr.aws/opensearchproject/...`），您可以在任何平台上從中提取。Helm chart 預設的 `images.*.repository` 值是無法直接提取的簡短開發名稱，因此您必須將 chart 指向公開映像檔，或將映像檔複製到您自己的映像檔庫。

可用的選項如下：

1. **從公開映像檔庫提取**（最簡單）：使用 chart 中內含的 `valuesEks.yaml` 值檔案，其中包含公開映像檔完整的 `images.*.repository` 與 `images.*.tag` 覆寫值。儘管名稱如此，此檔案僅設定已發佈的映像檔參照，可在任何 Kubernetes 平台上運作。
2. **將映像檔複製到您自己的映像檔庫**：隔離網路請使用此選項。接著傳入您自己的值檔案，將 chart 設定為參照您的私有映像檔庫。

確切的映像檔標籤必須與您要執行的 Migration Assistant 版本相符。您可以在 [GitHub 發行頁面](https://github.com/opensearch-project/opensearch-migrations/releases)找到已發行的版本。
{: .note }

### 步驟 2：複製發行標籤

複製您要安裝的發行標籤：

```bash
git clone --branch <RELEASE_TAG> https://github.com/opensearch-project/opensearch-migrations
cd opensearch-migrations/deployment/k8s
```
{% include copy.html %}

例如，`--branch 3.2.1` 會固定使用該版本。不建議在正式環境中從 `main` 建置或安裝。

### 步驟 3：建立命名空間

建立 Migration Assistant 命名空間：

```bash
kubectl create namespace ma
```
{% include copy.html %}

### 步驟 4（選用）：建立 Kubernetes Secret

如果您的來源或目標需要基本驗證，請將認證資訊儲存在 Kubernetes Secret 中，並在工作流程組態中參照這些 Secret 名稱。此程序在每個部署路徑上都相同。若要為來源和目標建立 Secret，請執行下列命令：

```bash
kubectl create secret generic source-credentials \
  --from-literal=username=<SOURCE_USER> \
  --from-literal=password=<SOURCE_PASSWORD> \
  -n ma
```
{% include copy.html %}

```bash
kubectl create secret generic target-credentials \
  --from-literal=username=<TARGET_USER> \
  --from-literal=password=<TARGET_PASSWORD> \
  -n ma
```
{% include copy.html %}

### 步驟 5：安裝 Helm chart

Chart 位於 `charts/aggregates/migrationAssistantWithArgo`。請使用 chart 隨附的其中一個值檔案來提供公開映像檔參照：

```bash
# For local Minikube/kind testing
helm install ma -n ma charts/aggregates/migrationAssistantWithArgo \
  --create-namespace \
  -f charts/aggregates/migrationAssistantWithArgo/valuesForLocalK8s.yaml

# For any other Kubernetes cluster pulling from the public registry
helm install ma -n ma charts/aggregates/migrationAssistantWithArgo \
  --create-namespace \
  -f charts/aggregates/migrationAssistantWithArgo/valuesEks.yaml
```
{% include copy.html %}

如果您的節點無法連線到公開映像檔庫，請先將映像檔複製到私有映像檔庫，再將 `valuesEks.yaml` 複製到您自己的值檔案中，並更新映像檔庫前置詞。
{: .note }

### 步驟 6：驗證平台是否正在執行

驗證平台是否正在執行：

```bash
kubectl get pods -n ma
```
{% include copy.html %}

您應該會看到 Migration Console、Argo 工作流程控制器和 Argo 伺服器處於 `Running` 狀態。

### 步驟 7：存取 Migration Console

存取 Migration Console：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

存取主控台之後，其餘步驟在各部署路徑中皆相同：載入範例組態、編輯組態、執行試行遷移，然後執行完整工作流程。

## 其他 Kubernetes 平台上的驗證

Migration Assistant 在其他 Kubernetes 平台上支援下列驗證方法。

### 基本驗證

建立 Kubernetes Secret 並在 `authConfig.basic.secretName` 中參照它們，即可設定基本驗證。

### 針對 Amazon OpenSearch Service 或 Serverless NextGen 使用 AWS Signature Version 4

工作流程組態支援 AWS Signature Version 4，但**其他 Kubernetes 平台不會自動為您建立 AWS Pod 身分**。

如果您的來源或目標使用 Amazon OpenSearch Service 或 OpenSearch Serverless NextGen，您必須讓兩組 Pod 能夠取得 AWS 認證資訊：

- Migration Console Pod（`migration-console-0`），在 `migration-console-access-role` 服務帳戶下執行，負責執行 `console clusters connection-check` 等 CLI 命令
- Argo 工作流程執行器 Pod，在 `argo-workflow-executor` 服務帳戶下執行，負責執行實際的遷移步驟。

在 EKS 上，Pod 身分會自動設定。在其他 Kubernetes 平台上（包括 AWS 上的自行管理叢集），您必須自行設定認證資訊注入。相同原則也適用於其他雲端的受管身分：如果您在 GCP 上自行管理，並依賴 Workload Identity 存取某項服務，則必須自行設定該繫結，而不會由系統為您佈建。

Chart 包含一個用於本機開發的 Kyverno 政策，會將 AWS 認證資訊掛接到特定 Pod 中。請勿在正式環境中使用。
{: .warning }

若要使用 AWS Signature Version 4 而不手動設定認證資訊注入，請使用[在 Amazon EKS 上部署 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/)，此方式會自動設定 EKS Pod Identity。

## 後續步驟

1. 開啟 Migration Console 並執行 `console --version`。
2. 執行 `workflow configure sample --load` 以載入範例工作流程。
3. 提交工作流程之前，請先執行 `console clusters connection-check`。
4. 依照[使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/getting-started/) 設定並執行您的第一次遷移。

