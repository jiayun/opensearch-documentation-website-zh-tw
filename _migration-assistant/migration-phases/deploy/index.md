---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "選擇您的部署方式"
nav_order: 20
has_children: true
has_toc: true
permalink: /migration-assistant/migration-phases/deploy/
redirect_from:
  - /migration-assistant/deploying-migration-assistant/
  - /migration-assistant/getting-started-with-data-migration/
  - /deploying-migration-assistant/
---

# 選擇您的部署方式

部署 Migration Assistant 時，您需要做出兩項彼此獨立的決定：在哪裡執行 Migration Assistant（裝載它的雲端或平台），以及要遷移到哪裡（目標 OpenSearch 部署）。本頁說明部署工具會為您佈建多少裝載平台的資源，協助您選擇在哪裡執行 Migration Assistant。

## 先決條件

所有部署途徑都需要：

- Kubernetes 叢集** 1.24 或更新版本。
- 已安裝並設定 Helm 3。
- 已設定 `kubectl` 以存取您的叢集。
- 具備網路存取權，讓叢集能連線至來源叢集與目標叢集。

## 部署途徑

下表比較 Migration Assistant 的各種部署途徑。

| 途徑 | 最適用情況 | 包含內容 |
|:-----|:----------|:-------------|
| [在 Amazon Elastic Kubernetes Service (EKS) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/) | 您計劃在 AWS 上執行正式環境遷移 | Migration Assistant 與 AWS 平台整合，包括叢集與 VPC 佈建、Pod 身分識別、快照存取，以及 Amazon CloudWatch 儀表板。您可以選擇使用 AWS CloudFormation 啟動指令碼或 Terraform 進行佈建。 |
| [在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/) | 您計劃在 GCP 上執行正式環境遷移 | Migration Assistant，以及可佈建 GKE 叢集、VPC 網路、Cloud Storage 快照和 Workload Identity Federation for GKE 的 Terraform 模組。 |
| [在其他 Kubernetes 平台上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-kubernetes/) | 您使用其他受管理或自行管理的 Kubernetes 平台，或想在本機評估 Migration Assistant | 僅包含 Migration Assistant。您需要自行佈建並設定所需的平台整合。 |

所有途徑都使用 Migration Assistant 的 Helm 套件（chart）。差別在於工具會為您準備多少周邊環境。

## 預設元件

下表說明 Migration Assistant Helm chart 所安裝的元件。

| 元件 | 用途 |
|:----------|:--------|
| Migration Console | 內含 CLI 工具的 Pod，用於設定及執行遷移 |
| Workflow Engine | 協調遷移工作（Argo Workflows） |
| Strimzi | 用於 Capture and Replay 的 Kafka 運算子 |
| 與 Prometheus 相容的指標 | 指標收集與平台可觀測性整合 |

來源叢集與目標叢集的組態是透過 Workflow CLI 動態處理，而不是透過大型 Helm 值檔案。

## 受管理雲端途徑

當您在受管理雲端上執行 Migration Assistant 時，供應商專屬的部署途徑會為您佈建並設定周邊平台，減少設定工作。如需元件詳細資訊，請參閱[在 Amazon EKS 上部署 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/)或[在 Google Kubernetes Engine 上部署 Migration Assistant]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。

{% include migration-phase-navigation.html %}
