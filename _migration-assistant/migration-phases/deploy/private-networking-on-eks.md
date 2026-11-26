---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "私人網路"
nav_order: 3
parent: Deploy on Amazon EKS
grand_parent: Choose your deployment
---

# Amazon EKS 上的私人網路

根據預設，部署在 Amazon Elastic Kubernetes Service (Amazon EKS) 上的 Migration Assistant 會透過可路由（通常為公開）的端點存取來源叢集、目標叢集及 Amazon Simple Storage Service (Amazon S3)。您可以將每條路徑設為私人路徑，讓遷移資料完全不經過公用網際網路。對於同一區域內的遷移，私人路由並不會提升效能，而是作為一項安全性與法規遵循控制措施。

設定私人連線為選用項目，並依資料路徑（或稱「_段_」）個別套用。各段彼此獨立，因此您可以將部分段設為私人，其餘維持公開。

設定連線之後，請依照[使用 Terraform 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-terraform/) 或[使用 AWS CloudFormation 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-cloudformation/) 中的說明完成其餘部署細節。
{: .note }

## 資料段

下表列出每個資料段及其私人組態選項。大多數選項都在遷移虛擬私有雲端 (VPC) 上設定。部分選項依賴連往 Amazon Elastic Container Registry (Amazon ECR) 的私人端點。

| 段 | 流量類型 | 私人組態 |
|:----|:----------------|:-----------------------|
| 目標寫入 | 寫入目標叢集的文件 | 將 `target_connectivity` 設為 `privatelink` 或 `vpc_peering` |
| 來源讀取 | 從來源叢集讀取的資料（快照與代理流量） | 將 `source_connectivity` 設為 `privatelink` 或 `vpc_peering` |
| 快照儲存空間 | 寫入及讀取自 Amazon S3 的快照資料 | Amazon S3 閘道端點（預設建立） |
| AWS API | 叢集對 Amazon ECR、Amazon CloudWatch Logs 及其他服務的呼叫 | 遷移 VPC 中的介面端點 |
| 控制平面 | 操作人員執行的 `kubectl` 與 Helm 命令 | 縮小授權範圍的私人 Kubernetes API 端點 |

下列連線選項需要外部提供者核准連線。請在佈建叢集之前取得核准：

- AWS PrivateLink 需要叢集提供者將您的帳戶加入其允許清單，並在需要接受時接受端點連線。在此之前，端點會維持在 `pendingAcceptance` 狀態，且主機名稱無法解析。端點服務也必須在遷移所用的可用區域中提供。
- VPC 對等互連需要對等端接受連線，並新增一條返回遷移 VPC 的對應路由。對等端的無類別網域間路由 (CIDR) 區塊不得與遷移 VPC 的 CIDR 區塊重疊。

## 來源與目標連線

`source_connectivity` 與 `target_connectivity` 變數會建立通往來源叢集與目標叢集的私人網路路徑。各段彼此獨立，且預設為 `mode = "none"`，此時不會建立任何私人網路資源：

- `privatelink`：建立連往叢集提供者 VPC 端點服務的取用者介面 VPC 端點，並可選擇搭配將主機名稱解析至該端點的 Route 53 私有託管區域。此模式需要提供者發布 VPC 端點服務名稱，您可向提供者取得此名稱。
- `vpc_peering`：在遷移 VPC 與叢集的 VPC 之間建立 VPC 對等互連連線，並新增一條通往叢集 CIDR 區塊的路由。若叢集位於您可與之建立對等互連的 VPC 中（通常為來源叢集），請使用此模式。

下列範例為目標叢集設定 PrivateLink，並為來源叢集設定 VPC 對等互連：

```hcl
target_connectivity = {
  mode                      = "privatelink"
  vpc_endpoint_service_name = "com.amazonaws.vpce.us-east-1.vpce-svc-0123456789abcdef0"
  dns_name                  = "my-target.example.com"
}

source_connectivity = {
  mode        = "vpc_peering"
  peer_vpc_id = "vpc-0aaaaaaaaaaaaaaaa"
  peer_cidr   = "10.99.0.0/16"
}
```
{% include copy.html %}

請為 `dns_name` 使用提供者的標準主機名稱，以便其傳輸層安全性 (TLS) 憑證能夠通過驗證。

對於 `privatelink`，解析後的端點值可透過 `source_private_endpoint` 與 `target_private_endpoint` 輸出取得。請在工作流程的叢集組態中使用這些值。對於 `vpc_peering`，這些輸出為 `null`，因為對等互連是路由至叢集的現有位址，而非建立端點。請改為在工作流程組態中提供叢集本身的端點。

請在執行階段的遷移組態中提供叢集端點與認證資訊，而不是在 Terraform 變數中提供。

此模組只會佈建每個連線的取用者端。您必須自行處理[資料段](#the-data-legs)中列出的對等端或提供者需求。
{: .note }

## 隔離（實體隔離）部署

若要讓遷移流量不經過公用網際網路，請設定 `isolated = true`（`create_vpc` 預設為 `true`）：

```bash
terraform apply \
  -var="region=us-east-1" \
  -var="stage=dev" \
  -var="isolated=true"
```
{% include copy.html %}

在隔離模式下，模組不會建立 NAT 閘道，也不會在私有子網路中新增預設路由。相反地，模組會建立 VPC 端點，讓叢集無須離開 VPC 即可連線至 AWS 服務：一個 `s3` 閘道端點，以及 `ecr.api`、`ecr.dkr`、`logs`、`monitoring`、`elasticfilesystem`、`sts` 和 `eks-auth` 的介面端點。

隔離模式也會將 Kubernetes API 端點設為私人，這會改變您連線至叢集的方式。請在套用之前先規劃此存取需求：

- `kubectl`（包括 `kubeconfig_command` 輸出）必須從 VPC 內部或路由至該 VPC 的網路執行：例如私有子網路中的堡壘主機或工作負載、對等互連的 VPC，或虛擬私人網路 (VPN) 或 AWS Direct Connect 連接。
- `deploy_helm = true` 需要與 `kubectl` 相同的 VPC 內部存取權，因為 Terraform Helm 提供者會直接連線至叢集 API。請從 VPC 內部或路由至私人端點的網路執行 `terraform apply`。

與 NAT 閘道及端點的變更不同，控制平面的變更並不取決於 `create_vpc`。即使模組不會進行任何其他網路變更，為現有 VPC 設定 `isolated = true` 仍會停用公開 API 端點。
{: .warning }

若要在維持資料段隔離的同時從 VPC 外部連線至 API，請明確設定 `cluster_endpoint_public_access`。明確設定的值一律會覆寫由 `isolated` 衍生的值，且只會影響控制平面。設定此覆寫時，請縮小 `cluster_public_access_cidrs` 的範圍，因為 `cluster_public_access_cidrs` 預設為 `0.0.0.0/0`：

```bash
terraform apply \
  -var="region=us-east-1" \
  -var="stage=dev" \
  -var="isolated=true" \
  -var="cluster_endpoint_public_access=true" \
  -var='cluster_public_access_cidrs=["203.0.113.10/32"]'
```
{% include copy.html %}

您也可以單獨使用此覆寫：設定 `cluster_endpoint_public_access = false` 但不啟用 `isolated`，即可在保留 NAT 輸出流量的 VPC 中建立僅限私人存取的 API 端點。

## 容器映像檔

容器映像檔必須在沒有網際網路輸出流量的情況下仍可存取。部署 Migration Assistant 之前，請將 Migration Assistant 映像檔，以及 Helm 套件（chart）所下載的任何第三方映像檔，複製到私人 Amazon ECR 儲存庫。Terraform 模組會建立 Amazon ECR 儲存庫，並將其公開為 `ecr_repository_url` 輸出。

## 使用啟動指令碼設定私人網路

如果您改用 AWS CloudFormation 佈建 EKS 叢集，啟動指令碼預設會將映像檔複製到私人 Amazon ECR。若也要建立叢集從 VPC 內部提取映像檔所需的 VPC 端點，請加入 `--create-vpc-endpoints`：

```bash
./aws-bootstrap.sh \
  --deploy-import-vpc-cfn \
  --create-vpc-endpoints \
  --stack-name MA-Prod \
  --stage prod \
  --vpc-id vpc-xxx \
  --subnet-ids subnet-aaa,subnet-bbb \
  --region us-east-2 \
  --version 3.2.1
```
{% include copy.html %}

此步驟會在您的電腦上執行（該電腦必須能存取網際網路），並將發行版本的映像檔與 Helm 套件（chart）複製到 Amazon ECR。接著，EKS 叢集會透過 VPC 端點提取映像檔。此指令碼會為 Amazon S3、Amazon ECR API、Amazon ECR Docker、CloudWatch Logs 及 Amazon Elastic File System (Amazon EFS) 建立端點。

部分部署還需要 AWS Security Token Service (AWS STS) 或 EKS Authentication 的端點，例如當 Pod 透過 AWS Identity and Access Management (IAM) Roles for Service Accounts (IRSA) 或 EKS Pod Identity 取得 AWS 身分時。請在執行啟動指令碼之前另行建立這些端點。

如果您偏好使用其他工具管理 VPC 端點，請省略 `--create-vpc-endpoints`。指令碼仍會複製映像檔，並使用您現有的端點。

「Stack」在此處語意不明確。如果您指的是 CloudFormation 啟動指令碼所建立的 VPC，我會明確寫出其名稱：

啟動指令碼不提供與 `source_connectivity` 及 `target_connectivity` 變數相對應的功能。若要透過 PrivateLink 或 VPC 對等互連連線至來源或目標，請使用啟動指令碼所建立的 VPC 自行建立這些連線。
{: .note }

