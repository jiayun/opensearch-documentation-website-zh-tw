---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在 OpenSearch 中使用 ML 模型"
parent: Integrating ML models
has_children: true
has_toc: false
nav_order: 50
redirect_from:
   - /ml-commons-plugin/model-serving-framework/
   - /ml-commons-plugin/ml-framework/
models:
- heading: OpenSearch 提供的預先訓練模型
  link: /ml-commons-plugin/pretrained-models/
  description: 探索 OpenSearch 經過最佳化的 ML 模型集合，可立即用於 AI 應用程式
- heading: 自訂模型
  link: /ml-commons-plugin/custom-local-models/
  description: 了解如何在 OpenSearch 中上傳並提供您自己的 ML 模型，以因應特定使用案例
gpu:
- heading: GPU 加速
  link: /ml-commons-plugin/gpu-acceleration/
  description: 在您的 ML 節點上運用 GPU 加速，以獲得更佳效能
---

# 在 OpenSearch 中使用 ML 模型
**於 2.9 版推出**
{: .label .label-purple }

您可以將機器學習 (ML) 模型上傳至 OpenSearch 叢集，並在本機執行這些模型。請選擇下列其中一個選項。

{% include cards.html cards=page.models variant="spaced" %}

在生產環境中，請在專用的 ML 節點上執行本機模型。如需詳細資訊，請參閱[節點選取設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/#node-selection-settings)。
{: .important}

不支援在 CentOS 7 作業系統上執行本機模型。此外，部分本機模型無法在所有硬體和作業系統上執行。
{: .important}

{% include cards.html cards=page.gpu variant="spaced" %}
