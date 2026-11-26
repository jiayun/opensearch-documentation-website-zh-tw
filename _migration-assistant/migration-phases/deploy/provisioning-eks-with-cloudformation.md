---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: CloudFormation
nav_order: 1
parent: Deploy on Amazon EKS
grand_parent: Choose your deployment
redirect_from:
  - /migration-assistant/migration-phases/deploy/deploying-to-eks/
---

# 使用 AWS CloudFormation 在 Amazon EKS 上佈建 Migration Assistant

若要在 Amazon Elastic Kubernetes Service (EKS) 上佈建 Migration Assistant，請使用 `aws-bootstrap.sh` 指令碼。此指令碼使用 AWS CloudFormation 建立 Amazon EKS 叢集、虛擬私有雲端 (VPC) 網路以及 Amazon CloudWatch 整合。它也會將容器映像檔複製到私有容器映像檔儲存庫、設定快照輔助工具，並安裝 Migration Assistant Helm 套件（chart）。

## 先決條件

開始之前，請確認您具備下列項目：

- 具有 AWS CloudFormation、Amazon EKS、AWS Identity and Access Management (IAM)、Amazon Elastic Compute Cloud (Amazon EC2)、Amazon Elastic Container Registry (Amazon ECR)、Amazon S3、Amazon CloudWatch 及相關服務權限的 AWS 帳戶。
- AWS CloudShell，或已安裝 AWS CLI v2、`kubectl` 和 Helm 的本機終端機。我們建議使用 AWS CloudShell，因為它已預先設定必要的工具，並可避免特定平台的問題（例如，啟動指令碼使用的 `tac` 命令在 macOS 上預設無法使用）。

若要讓遷移流量不經過公用網際網路，請在開始之前參閱[私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-eks/)。啟動指令碼會建立叢集所需的 VPC 端點，但不會建立通往來源或目標叢集的私有連線。您必須另行安排這些連線。AWS PrivateLink 也需要叢集的供應商將您的帳戶加入其允許清單，並接受端點連線。VPC 對等互連需要對等方接受連線並新增對應的路由。
{: .note }

## 部署標籤

在本指南中，`<STAGE>` 是指簡短的標籤，例如 `dev`、`staging` 或 `prod`。此標籤會用於叢集和資源名稱中，讓您可以區隔多個部署。

## 步驟 1：下載啟動指令碼

請在 AWS CloudShell 或使用[先決條件](#prerequisites)中所列工具的本機終端機中執行這些步驟。我們建議使用 CloudShell。

下載啟動指令碼：

```bash
curl -sL -o aws-bootstrap.sh \
  "https://github.com/opensearch-project/opensearch-migrations/releases/latest/download/aws-bootstrap.sh" \
  && chmod +x aws-bootstrap.sh
```
{% include copy.html %}

### 啟動旗標

下表列出最常用的旗標。若要查看您所下載版本的所有可用選項，請執行 `./aws-bootstrap.sh --help`。

| 旗標 | 常見用途 |
|:-----|:------------|
| `--deploy-create-vpc-cfn` | 建立新的 VPC 和 EKS 叢集。 |
| `--deploy-import-vpc-cfn` | 使用 `--vpc-id` 和 `--subnet-ids` 重複使用現有的 VPC。 |
| `--skip-cfn-deploy` | 對現有叢集重新執行啟動程序，略過 CloudFormation 部署。 |
| `--stack-name <name>` | 為 `--deploy-*-cfn` 設定 CloudFormation 堆疊名稱。 |
| `--stage <name>` | 設定資源名稱中使用的環境標籤。 |
| `--region <region>` | 選擇 AWS 區域。 |
| `--vpc-id <id>` | 指定要重複使用的現有 VPC。 |
| `--subnet-ids <id1,id2>` | 提供位於不同可用區域的子網路。 |
| `--grant-eks-access-only` | 授予現有叢集的存取權後結束。 |
| `--eks-access-principal-arn <arn>` | 指定要授予 `cluster-admin` 存取權的 IAM 主體。 |
| `--version <tag>` | 將部署固定為特定的已發佈版本，以確保可重現性。如需可用的標籤，請參閱 [Releases](https://github.com/opensearch-project/opensearch-migrations/releases)。 |

## 步驟 2：將 Migration Assistant 部署至新的或現有的 VPC

根據您的環境，將 Migration Assistant 部署至新的 VPC 或現有的 VPC：

- 若要使用最新的已發佈版本部署至新的 VPC，請執行下列命令：

    ```bash
    ./aws-bootstrap.sh \
      --deploy-create-vpc-cfn \
      --stack-name MA \
      --stage dev \
      --region us-east-2
    ```
    {% include copy.html %}

請使用同一 AWS 區域中其他部署未使用的 `stage` 值。AWS CloudFormation 啟動指令碼和 Terraform 模組共用相同的叢集與儲存庫命名模式，因此若重複使用運作中 Terraform 部署的 `stage` 和區域，將會造成名稱衝突。
{: .note }

- 若要將部署固定為特定的發行版本，請執行下列命令：

    ```bash
    ./aws-bootstrap.sh \
      --deploy-create-vpc-cfn \
      --stack-name MA \
      --stage prod \
      --region us-east-2 \
      --version 3.2.1
    ```
    {% include copy.html %}

固定版本可讓部署具備可重現性。若您需要再次部署相同的成品，或使用持續整合 (CI) 進行部署，請一律傳入 `--version`。
{: .note }

- 若要部署至現有的 VPC，請執行下列命令：

    ```bash
    ./aws-bootstrap.sh \
      --deploy-import-vpc-cfn \
      --stack-name MA \
      --stage dev \
      --vpc-id vpc-0abc123 \
      --subnet-ids subnet-111,subnet-222 \
      --region us-east-2
    ```
    {% include copy.html %}

此指令碼會安裝 Helm chart，並設定 Migration Console、Argo 工作流程控制器和 Argo 伺服器。

## 步驟 3：驗證部署

首先，將 `kubectl` 指向新叢集：

```bash
aws eks update-kubeconfig --region <REGION> --name migration-eks-cluster-<STAGE>-<REGION>
```
{% include copy.html %}

接著列出 `ma` 命名空間中的 Pod：

```bash
kubectl get pods -n ma
```
{% include copy.html %}

您應該會看到 Migration Console、Argo 工作流程控制器和 Argo 伺服器處於 `Running` 狀態。

## 步驟 4：存取 Migration Console

存取 Migration Console：

```bash
kubectl exec -it migration-console-0 -n ma -- /bin/bash
```
{% include copy.html %}

存取主控台之後，各種部署途徑的遷移流程都相同：驗證版本、載入範例組態、執行試行遷移、進行驗證，然後執行完整遷移。

## 步驟 5：使用部署所建立的 AWS 資源

EKS 途徑會提供預設的快照儲存貯體及相關組態，因此您不必手動建立這些資源。

### 預設 S3 儲存貯體

部署會建立預設的 S3 儲存貯體，用於存放遷移成品和快照：

```text
s3://migrations-default-<ACCOUNT_ID>-<STAGE>-<REGION>
```

### 快照角色輸出

若您的工作流程需要快照角色的 Amazon Resource Name (ARN)，請從 AWS CloudFormation 堆疊輸出中取得：

```bash
aws cloudformation describe-stacks \
  --stack-name <YOUR_STACK_NAME> \
  --query "Stacks[0].Outputs[?contains(OutputKey,'MigrationsExportString')].OutputValue" \
  --output text
```
{% include copy.html %}

## 私有或隔離網路

若您的子網路無法直接存取網際網路，請在啟動命令中加入 `--create-vpc-endpoints` 旗標，讓指令碼建立叢集從 VPC 內部提取映像檔所需的 VPC 端點：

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

如需此命令所建立的 VPC 端點、部分部署所需的其他端點，以及以私有方式存取來源或目標的方法，請參閱[私有網路]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/private-networking-on-eks/#configuring-private-networking-using-a-bootstrap-script)。

<!-- vale off -->
## 授予 CI 角色或其他管理員 kubectl 存取權
<!-- vale on -->

叢集啟動後，請以僅授權模式執行指令碼，以新增第二個管理員主體：

```bash
./aws-bootstrap.sh \
  --grant-eks-access-only \
  --eks-access-principal-arn arn:aws:iam::123456789012:role/MyCIRole \
  --stage dev \
  --region us-east-2
```
{% include copy.html %}

指令碼會為該主體套用 EKS 存取項目和政策關聯，然後結束。指令碼不會重新部署 CloudFormation、複製映像檔、執行 Helm，或更新您的 `kubeconfig`。它會略過 `jq`、`kubectl` 和 `helm` 先決條件檢查。

從擁有該叢集的帳戶列出存取項目，以驗證已新增該主體：

```bash
aws eks list-access-entries \
  --cluster-name <CLUSTER_NAME> \
  --region <REGION>
```
{% include copy.html %}

接著列出與該主體關聯的存取政策：

```bash
aws eks list-associated-access-policies \
  --cluster-name <CLUSTER_NAME> \
  --principal-arn arn:aws:iam::123456789012:role/MyCIRole \
  --region <REGION>
```
{% include copy.html %}

## 啟動失敗的疑難排解

若 CloudFormation 失敗，請檢查 CloudFormation 堆疊狀態：

```bash
aws cloudformation describe-stacks --stack-name <STACK_NAME> --query "Stacks[0].StackStatus"
```
{% include copy.html %}

若堆疊處於 `ROLLBACK_COMPLETE` 或 `CREATE_FAILED` 狀態，請將其刪除，然後重新執行啟動指令碼：

```bash
aws cloudformation delete-stack --stack-name <STACK_NAME>
aws cloudformation wait stack-delete-complete --stack-name <STACK_NAME>
```
{% include copy.html %}

若 CloudFormation 成功但 Helm 部分失敗，請只重新執行啟動程序中的叢集端步驟：

```bash
./aws-bootstrap.sh --skip-cfn-deploy --stage <STAGE> --region <REGION>
```
{% include copy.html %}

## 移除 EKS 基礎架構

當您不再需要使用 Migration Assistant 進行復原、重播或比較時，請將其移除。請勿在切換後立即移除。如需移除前應驗證的條件檢查清單，請參閱[移除遷移基礎架構]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/remove-migration-infrastructure/)。

若要從 EKS 移除 Migration Assistant，請執行下列命令：

```bash
helm uninstall -n ma ma
kubectl -n ma delete pvc --all
aws cloudformation delete-stack --stack-name <STACK_NAME>
aws cloudformation wait stack-delete-complete --stack-name <STACK_NAME>
```
{% include copy.html %}

## 後續步驟

1. 開啟 Migration Console 並執行 `console --version`。
2. 執行 `workflow configure sample --load` 以載入範例工作流程。
3. 執行 `console clusters connection-check`。
4. 依照[使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/getting-started/) 設定並執行您的第一次遷移。

