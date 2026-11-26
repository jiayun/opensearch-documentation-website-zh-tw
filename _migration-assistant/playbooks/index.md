---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "操作手冊"
nav_order: 80
has_children: true
has_toc: false
permalink: /migration-assistant/playbooks/
---

# Migration Assistant 操作手冊

操作手冊是針對特定來源與目標組合的逐步遷移指南。每份操作手冊皆提供該遷移路徑所需的完整命令順序與組態。

## 先決條件

使用操作手冊前，請確認已符合下列先決條件：

- 已在 Kubernetes 平台（AWS 上的 Amazon EKS、GCP 上的 Google Kubernetes Engine，或任何其他 Kubernetes 叢集）上部署 Migration Assistant。
- 您已確定遷移需要計畫性停機或零停機。
- 您已透過執行 `workflow configure sample --load` 載入版本相符的範例組態。

## 使用操作手冊

若要使用操作手冊，請執行下列步驟：

1. 選擇符合您來源與目標的操作手冊。
2. 在編輯工作流程前，請先依循先決條件檢查清單。
3. 先執行試點遷移。
4. 試點遷移成功後，再執行完整遷移。

## 可用的操作手冊

下表列出可用的操作手冊。

| 操作手冊 | 使用案例 |
|:---------|:---------|
| [Elasticsearch 6.8 至 OpenSearch 3.5]({{site.url}}{{site.baseurl}}/migration-assistant/playbook-elasticsearch-6-8-to-opensearch-3/) | 需要中繼資料轉換與以快照為基礎的回填之自我管理 Elasticsearch 來源 |
| [Amazon OpenSearch Service 至 OpenSearch Serverless NextGen]({{site.url}}{{site.baseurl}}/migration-assistant/playbook-amazon-opensearch-service-to-serverless/) | 以 Serverless NextGen 集合為目標的受管 AWS 來源 |
| [Solr 8.11 至 OpenSearch 3]({{site.url}}{{site.baseurl}}/migration-assistant/playbook-solr-8.11-to-opensearch-3/) | 以快照為基礎從 Solr 回填至 OpenSearch |

請先部署 Migration Assistant，再依循操作手冊操作。請選擇適合您環境的部署路徑：

- 若為 AWS，請參閱[在 Amazon EKS 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploy-on-amazon-eks/)。
- 若為 GCP，請參閱[在 Google Kubernetes Engine (GKE) 上部署]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/deploying-to-gke/)。
- 若為其他平台，請參閱[選擇您的部署方式]({{site.url}}{{site.baseurl}}/migration-assistant/migration-phases/deploy/)。
