---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: Migration Assistant for OpenSearch
nav_order: 30
has_children: true
has_toc: false
nav_exclude: true
permalink: /migration-assistant/
redirect_from:
  - /migration-assistant/overview/
  - /migration-assistant/index/
---

# ![Migration Assistant 圖示]({{site.url}}{{site.baseurl}}/images/icons/MigrationUpgrade_Color_Icon.svg){: .heading-icon} Migration Assistant for OpenSearch

Migration Assistant 是 Kubernetes 原生的遷移平台，可將資料、中繼資料和即時流量從 Elasticsearch、OpenSearch 和 Apache Solr 移至 OpenSearch。

Migration Assistant 的運作模式如下：

- 您在工作流程組態中定義遷移作業。
- Migration Assistant 在 Kubernetes 上執行這些工作。
- 您使用 Migration Console 和 Workflow CLI 來提交、觀察、核准及驗證遷移作業，並將流量切換至目標。

Migration Assistant 可在任何 Kubernetes 發行版本上執行。開始之前，請做出兩個彼此獨立的選擇：

- Migration Assistant 的部署位置：選擇受管理的雲端平台，例如 AWS 上的 Amazon Elastic Kubernetes Service (EKS) 或 GCP 上的 Google Kubernetes Engine (GKE)。或者，選擇其他 Kubernetes 平台。受管理的雲端部署提供身分識別、容器映像、快照和可觀測性等整合，這些通常是正式環境遷移所需要的。
- 要使用的 OpenSearch 目標：選擇最適合您環境的目標，無論是自行管理的 OpenSearch 叢集，還是受管理的 OpenSearch 服務。

任何部署路徑都可用來遷移至任何支援的 OpenSearch 目標。

Migration Assistant 提供下列功能：

- 單一遷移模型，同時適用於具有計畫性停機時間的快照式遷移（稱為 *backfill-only*，即僅回填），以及使用即時流量 Capture and Replay 的零停機遷移。
- 可重複執行的工作流程，取代一次性的基礎架構編排作業。
- 對來源叢集的影響低，使用 [Reindex-from-Snapshot (RFS)]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/backfill/) 進行以快照為基礎的回填。
- 透過核准關卡、記錄檔、狀態檢視和驗證步驟提供作業檢查點。
- 實用的受管理雲端路徑（AWS 上的 Amazon EKS 和 GCP 上的 GKE），可減少周邊平台的工作。

## 入門

1. [判斷 Migration Assistant 是否為合適的工具]({{site.url}}{{site.baseurl}}/migration-assistant/is-migration-assistant-right-for-you/)。
2. [了解 Migration Assistant 為何在 Kubernetes 上執行，以及各個受管理雲端路徑提供哪些功能]({{site.url}}{{site.baseurl}}/migration-assistant/why-kubernetes/)。
3. [評估您的遷移]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/assessment/)。檢閱重大變更、停機限制和必要的轉換。
4. [選擇您的部署路徑]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/)。
5. [了解遷移的執行方式]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/)。
6. [使用 Workflow CLI]({{site.url}}{{site.baseurl}}/migration-assistant/workflow-cli/)，然後[選擇操作手冊]({{site.url}}{{site.baseurl}}/migration-assistant/playbooks/)。

正在尋找舊版的 ECS 部署模型嗎？請參閱[傳統版 Migration Assistant 文件]({{site.url}}{{site.baseurl}}/classic/migration-assistant/)。
{: .note }
