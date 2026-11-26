---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "移除 Migration Assistant"
nav_order: 90
parent: Migration workflows
permalink: /migration-assistant/migration-phases/remove-migration-infrastructure/
redirect_from:
  - /migration-assistant/migration-phases/removing-migration-infrastructure/
  - /migration-phases/removing-migration-infrastructure/

---

# 移除遷移基礎架構

請勿在遷移成功後立即移除遷移基礎架構。

在進行移除之前，請確認符合下列條件：

- 生產環境流量在目標上已維持穩定。
- 您不再需要使用來源進行回復。
- 您不再需要重播或比對檢查。
- 您想要保留的所有快照成品都已刻意保留。

## 移除其他 Kubernetes 平台上的部署

若要移除 Helm 部署與持續性磁碟區，請執行下列命令。

解除安裝 Helm 發行版本：

```bash
helm uninstall -n ma ma
```
{% include copy.html %}

刪除持續性磁碟區宣告：

```bash
kubectl -n ma delete pvc --all
```
{% include copy.html %}

刪除命名空間：

```bash
kubectl delete namespace ma
```
{% include copy.html %}

## 移除 Amazon EKS 部署

如果您使用的是 [EKS 啟動程序路徑]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-eks/)，請先移除 Helm 發行版本，再移除 AWS CloudFormation 堆疊。

解除安裝 Helm 發行版本並刪除持續性磁碟區宣告：

```bash
helm uninstall -n ma ma
kubectl -n ma delete pvc --all
```
{% include copy.html %}

刪除 CloudFormation 堆疊：

```bash
aws cloudformation delete-stack --stack-name <STACK_NAME>
```
{% include copy.html %}

等待刪除完成：

```bash
aws cloudformation wait stack-delete-complete --stack-name <STACK_NAME>
```
{% include copy.html %}

這會移除由解決方案堆疊所建立的 EKS 平台資源。

## 移除 Google Kubernetes Engine 部署

GKE 模組會以 `force_destroy = true` 建立快照儲存貯體，因此 `terraform destroy` 會在不提示的情況下刪除該儲存貯體及其中的所有快照。執行此命令前，請先儲存您仍需要的任何快照。
{: .warning }

如果您使用的是 [Google Kubernetes Engine (GKE) Terraform 路徑]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)，請解除安裝 Helm 發行版本、刪除持續性磁碟區宣告，然後銷毀 Terraform 基礎架構。

解除安裝 Helm 發行版本：

```bash
helm uninstall -n ma ma
```
{% include copy.html %}

在叢集仍存在時刪除持續性磁碟區宣告：

```bash
kubectl -n ma delete pvc --all
```
{% include copy.html %}

銷毀 Terraform 基礎架構：

```bash
terraform destroy \
  -var="project=<PROJECT_ID>" \
  -var="region=<REGION>"
```
{% include copy.html %}

這會移除由 Terraform 建立的 GKE 叢集、網路與快照資源。

## 保留快照與成品

移除物件儲存空間（例如 Amazon S3 或 Google Cloud Storage）中的快照儲存貯體時，請審慎考量。預設的遷移儲存貯體通常仍可用於：

- 稽核與回復調查
- 保存快照
- 比較切換後的行為

請僅在確定不再需要儲存貯體內容後，再將其刪除。
{: .warning }

{% include migration-phase-navigation.html %}