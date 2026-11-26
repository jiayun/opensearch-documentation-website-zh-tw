---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Terraform
nav_order: 2
parent: Deploy on Amazon EKS
grand_parent: Choose your deployment
---

# 使用 Terraform 在 Amazon EKS 上佈建 Migration Assistant

Terraform 模組會為 Migration Assistant 佈建 Amazon Elastic Kubernetes Service（Amazon EKS）基礎架構，包括 EKS Auto Mode 叢集、虛擬私有雲端（VPC）網路、Amazon Elastic Container Registry（Amazon ECR）、AWS Identity and Access Management（IAM）角色、快照存取權，以及 EKS Pod Identity。

## 先決條件

開始之前，請確認您具備下列項目：

- [Terraform](https://developer.hashicorp.com/terraform/install) 1.6 或更新版本，或 [OpenTofu](https://opentofu.org/docs/intro/install/) 1.6 或更新版本。
- 已獲授權可管理 VPC、EKS、Amazon ECR、IAM 及 VPC 端點資源的 AWS 認證資訊。
- AWS CLI v2 及 [`kubectl`](https://kubernetes.io/docs/tasks/tools/)，用於在佈建完成後存取叢集。
- 若您使用 Terraform 安裝 Helm 套件（chart），需能透過網路存取公用 Helm 及容器登錄檔。

您的 AWS 區域必須針對您所選的 Kubernetes 版本提供 EKS Auto Mode。`kubernetes_version` 變數預設為 `1.35`；若您的區域未提供該版本，請覆寫此值。
{: .note }

若要讓遷移流量不經過公用網際網路，請在開始之前參閱[私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-eks/)。有兩種連線選項需要外部供應商採取行動：AWS PrivateLink 需要叢集的供應商將您的帳戶加入其允許清單並接受端點連線；VPC 對等互連則需要對等端接受連線並新增對應的反向路由。
{: .note }

## 步驟 1：複製模組

此模組發布於 [`opensearch-migrations` 儲存庫](https://github.com/opensearch-project/opensearch-migrations)的 `deployment/terraform/aws` 下。請複製您要部署的發行標籤，並將 `<RELEASE_TAG>` 替換為已發布的版本：

```bash
git clone --branch <RELEASE_TAG> --depth 1 --single-branch \
  https://github.com/opensearch-project/opensearch-migrations.git
```
{% include copy.html %}

切換至 Terraform 模組目錄：

```bash
cd opensearch-migrations/deployment/terraform/aws
```
{% include copy.html %}

此模組會從同一份複製的儲存庫安裝 Helm chart，因此在部署完成之前，請勿刪除或移動複製的儲存庫。

## 步驟 2：佈建基礎架構

預設組態會建立橫跨兩個可用區域的雙堆疊 VPC、每個區域一個網路位址轉譯（NAT）閘道、一個 EKS Auto Mode 叢集、一個私有 ECR 儲存庫、叢集與工作負載 IAM 角色，以及 EKS Pod Identity 關聯：

```bash
terraform init
terraform apply \
  -var="region=us-east-1" \
  -var="stage=dev"
```
{% include copy.html %}

請使用同一 AWS 區域中沒有其他部署使用的 `stage` 值。Terraform 與 AWS CloudFormation 啟動程序指令碼共用相同的叢集與儲存庫命名模式，因此若重複使用作用中 CloudFormation 部署的 `stage` 與區域，將會造成名稱衝突。
{: .note }

新的 VPC 使用無類別網域間路由（CIDR）區塊 `10.212.0.0/16`。若該範圍與來源、目標、對等互連或透過傳輸連接的網路重疊，請覆寫 `vpc_cidr`。

### 常用變數

下表說明常用的變數。如需完整清單，請參閱模組的 `variables.tf`。

| 變數 | 預設值 | 用途 |
|:---------|:--------|:--------|
| `region` | `us-east-1` | 基礎架構所在的 AWS 區域。 |
| `stage` | `dev` | 用於資源名稱的簡短識別碼。在同一區域中，每個部署的值都必須是唯一的。 |
| `kubernetes_version` | `1.35` | EKS 控制平面版本。 |
| `create_vpc` | `true` | 要建立新的 VPC（`true`）還是使用現有的 VPC（`false`）。 |
| `vpc_cidr` | `10.212.0.0/16` | 由模組建立之 VPC 的 IPv4 CIDR 區塊。 |
| `isolated` | `false` | 是否佈建沒有對外網際網路路徑的 VPC（與公用網際網路隔離）。 |
| `deploy_helm` | `false` | 是否在叢集就緒後安裝 Migration Assistant Helm chart。 |
| `migration_assistant_version` | `null` | 當 `deploy_helm` 為 `true` 時使用的映像檔標籤。當 `deploy_helm` 為 `true` 時為必要。 |
| `permissions_boundary_arn` | `null` | 套用至模組所建立之每個角色的 IAM 權限界限。 |
| `create_opensearch_service_snapshot_role` | `true` | 是否建立 Amazon OpenSearch Service 為存取 S3 快照而擔任的角色。 |

若您的帳戶要求 `iam:CreateRole` 請求必須使用特定的權限界限，請設定 `permissions_boundary_arn`。若您的來源是自行管理的 Elasticsearch 或 OpenSearch 叢集，請將 `create_opensearch_service_snapshot_role` 設為 `false`。這些叢集在註冊快照儲存庫時不會擔任 AWS 角色，因此不需要此角色。

### 使用現有的 VPC

請提供至少兩個位於不同可用區域的子網路。我們建議使用具備 NAT 或同等對外流量路徑的私有子網路。下列範例會設定現有的 VPC：

```hcl
create_vpc          = false
existing_vpc_id     = "vpc-0123456789abcdef0"
existing_subnet_ids = [
  "subnet-0123456789abcdef0",
  "subnet-abcdef01234567890",
]

vpc_endpoints = ["s3", "ecr.api", "ecr.dkr", "logs", "sts", "eks-auth"]
```
{% include copy.html %}

模組建立的 VPC 端點取決於模組是否也建立 VPC：

- 當模組建立 VPC 時，一律會建立 `s3`、`ecr.api`、`ecr.dkr`、`logs` 及 `elasticfilesystem` 端點，並將 `vpc_endpoints` 中的任何值加入該集合。
- 當您使用現有的 VPC 時，模組只會建立您在 `vpc_endpoints` 中指定的端點。

當 `existing_route_table_ids` 為空時，Terraform 會為 S3 閘道端點探索與您提供之每個子網路相關聯的路由表。若子網路是以隱含方式與主路由表相關聯，請明確設定路由表 ID。

## 步驟 3：設定叢集存取

Terraform 會產生叢集名稱，因此請執行模組所輸出的命令：

```bash
$(terraform output -raw kubeconfig_command)
kubectl get nodes
```
{% include copy.html %}

`migration_environment` 輸出所包含的 shell 匯出陳述式，與 CloudFormation 啟動程序使用 `MigrationsExportString` 所提供的相同。在將這些值套用至您的 shell 之前，請先檢查：

```bash
terraform output -raw migration_environment
```
{% include copy.html %}

輸出為單行的 `export` 陳述式，其中包含叢集名稱、ECR 登錄檔、AWS 帳戶、區域、VPC ID、叢集安全群組、快照角色及階段。確認這些值後，請載入它們：

```bash
eval "$(terraform output -raw migration_environment)"
```
{% include copy.html %}

## 步驟 4：安裝 Migration Assistant

Helm 安裝預設為停用，讓您可以先佈建基礎架構，並在部署 Migration Assistant 之前複製映像檔。這一點與一律會安裝 Helm chart 的啟動程序指令碼不同。

若要讓 Terraform 使用已發布的公用 ECR 映像檔安裝 Helm chart，請設定 `deploy_helm` 及發行標籤：

```bash
terraform apply \
  -var="region=us-east-1" \
  -var="stage=dev" \
  -var="deploy_helm=true" \
  -var="migration_assistant_version=3.4.1"
```
{% include copy.html %}

請使用已發布的 Migration Assistant 發行標籤。Terraform 會套用 `valuesEks.yaml` 覆蓋組態，將 AWS 帳戶、區域、階段及快照角色傳遞給 Helm chart，並最多等候 `helm_timeout_seconds`（1,500 秒，即 25 分鐘）讓 Helm 發行版本完成。

或者，您也可以將 `deploy_helm` 保留為 `false`，然後自行安裝 Helm chart。模組會建立私有 ECR 儲存庫，並以 `ecr_repository_url` 輸出公開該儲存庫，供您存放從公用登錄檔複製或在本機建置的映像檔。

## 讓遷移流量保持私有

若要讓遷移流量不經過公用網際網路，您可以分別將來源、目標、快照及控制平面各段連線設為私有。私有網路選項使用與[步驟 2](#step-2-provision-the-infrastructure) 相同的變數，因此請在套用之前設定這些選項。如需各段連線模型、`isolated` 模式，以及 `source_connectivity` 和 `target_connectivity` 變數的相關資訊，請參閱[私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-eks/)。

## 驗證模組

模組的測試使用 Terraform 模擬供應器（mock provider），不需要 AWS 認證資訊。若要驗證模組，請執行下列命令：

在不使用後端的情況下初始化供應器：

```bash
terraform init -backend=false
```
{% include copy.html %}

檢查格式：

```bash
terraform fmt -check -recursive
```
{% include copy.html %}

驗證組態：

```bash
terraform validate
```
{% include copy.html %}

執行測試：

```bash
terraform test
```
{% include copy.html %}

## 移除 EKS 基礎架構

當您不再需要使用 Migration Assistant 進行回復、重播或比較時，請將其移除。請勿在切換（cutover）後立即移除。如需就緒檢查清單，請參閱[移除遷移基礎架構]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/remove-migration-infrastructure/)。

銷毀此模組會移除 EKS 環境，以及位於相同狀態中的任何 Helm 發行版本。確認之前，請仔細檢查執行計畫：

```bash
terraform destroy \
  -var="region=us-east-1" \
  -var="stage=dev"
```
{% include copy.html %}

Terraform 不會修改 CloudFormation 部署或其資源。

## 後續步驟

- 若要驗證部署、存取 Migration Console 並執行遷移，請繼續進行[使用 AWS CloudFormation 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-cloudformation/#step-3-verify-the-deployment) 中的對應步驟。佈建之後的所有步驟在兩種途徑中皆相同。
- 若要設定及執行遷移，請參閱[使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/getting-started/)。

