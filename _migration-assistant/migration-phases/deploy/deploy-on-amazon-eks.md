---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在 Amazon EKS 上部署"
nav_order: 2
parent: Choose your deployment
has_children: true
has_toc: false
---

# 在 Amazon EKS 上部署 Migration Assistant

Amazon Elastic Kubernetes Service（EKS）是在 AWS 上建議採用的正式環境部署途徑。Migration Assistant 在 EKS 上使用的引擎與工作流程，與在其他 Kubernetes 平台上相同。EKS 工具會處理許多 AWS 特有的設定工作；若沒有這些工具，這些工作可能會延誤遷移。

## EKS 部署元件

EKS 途徑會佈建工作流程引擎所依賴的 AWS 基礎架構。兩種佈建方法都會提供下列元件：

- 部署至新的或現有虛擬私有雲端（VPC）中的 EKS 叢集。
- 供 Migration Console 與工作流程 Pod 使用的 EKS Pod Identity。
- 私有的 Amazon Elastic Container Registry（Amazon ECR）儲存庫，以及在隔離子網路中存取映像檔所需的 VPC 端點。
- 由 Amazon OpenSearch Service 擔任的 Amazon Simple Storage Service（Amazon S3）快照角色。
- 針對 AWS 調整的儲存空間與節點集區預設值。

AWS CloudFormation 啟動指令碼會將容器映像檔複製到 Amazon ECR 儲存庫，並一律安裝 Helm 套件（chart），其中包含 Amazon CloudWatch 儀表板與預設的快照儲存貯體。Terraform 模組會建立儲存庫，但不會複製映像檔。只有在您將 `deploy_helm` 設為 `true` 時，它才會安裝該 chart。

如果您要遷移至 Amazon OpenSearch Service 或從其遷移，Amazon EKS 通常是建立可運作之正式環境的最快途徑。
{: .tip}

## 選擇佈建方法

Migration Assistant 提供下列方法來佈建 EKS 叢集。兩種方法都會產生相同的環境，而且無論採用哪種方法，遷移工作流程都完全相同。

| 方法 | 最適用的情況 |
|:-------|:----------|
| [使用 AWS CloudFormation 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-cloudformation/) | 您需要單一啟動指令碼，在一個步驟中佈建基礎架構並安裝 Helm chart |
| [使用 Terraform 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-terraform/) | 您使用 Terraform 管理基礎架構，並需要將叢集與其他模組一起以程式碼定義 |

請勿讓兩種佈建方法指向相同的 `stage` 與 AWS 區域。兩種方法使用相同的叢集與儲存庫命名模式，因此會發生衝突。如果您要同時評估兩種方法，請使用不同的 `stage`。
{: .warning }

## EKS 上的驗證

Migration Assistant 在 EKS 上支援下列驗證方法。

### 基本驗證

建立 Kubernetes 密碼（secret），並在 `authConfig.basic.secretName` 中參照這些密碼，即可設定基本驗證。

### 使用 AWS Signature Version 4 進行驗證

AWS Signature Version 4 驗證是在 EKS 上部署的主要優勢。

對於使用 Signature Version 4 驗證的來源或目標，EKS 堆疊會使用 [EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)，將 AWS Identity and Access Management（IAM）身分指派給下列幾組 Pod：

- Migration Console Pod（`migration-console-0`），以 `migration-console-access-role` 服務帳戶執行。
- Argo 工作流程執行器 Pod，以 `argo-workflow-executor` 服務帳戶執行。

主控台與遷移作業可向 Amazon OpenSearch Service 及其他 AWS 服務進行驗證，您無須發放長期有效的 AWS 認證資訊。

## 後續步驟

- 若要使用啟動指令碼佈建 EKS 叢集，請參閱[使用 AWS CloudFormation 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-cloudformation/)。
- 若要使用 Terraform 佈建 EKS 叢集，請參閱[使用 Terraform 在 Amazon EKS 上佈建 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/provisioning-eks-with-terraform/)。
- 若要讓遷移流量不經過公用網際網路，請參閱[私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-eks/)。

