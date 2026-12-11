---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在 OpenSearch Dashboards 中管理 ML 模型"
parent: Integrating ML models
nav_order: 120
redirect_from:
  - /ml-commons-plugin/ml-dashbaord/
---

# 在 OpenSearch Dashboards 中管理 ML 模型
**2.9 版引入**
{: .label .label-purple }

機器學習 (ML) 叢集的管理員可以使用 OpenSearch Dashboards 檢查叢集中已部署 ML 模型的狀態。狀態會顯示每個模型在哪些節點上有回應，協助您找出沒有回應的節點，並佈建節點，讓您的模型有效率地執行。

您只能使用 API 註冊及部署模型。如需詳細資訊，請參閱[在 OpenSearch 中使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)。

## 檢視已部署的模型

若要檢視叢集中已部署的模型，請在頂端選單中選取 **OpenSearch Plugins** > **Machine Learning**。**Overview** 頁面上的 **Models** 表格會列出每個已部署、部分部署或部署失敗的模型。

如果已啟用 **Use New Home Page** 進階設定，請選取左側導覽列底部的 **Settings** 圖示，然後選取 **Data administration**。在 **Machine learning** 區段中，選取 **AI models** 卡片。**AI models** 頁面會列出相同的模型。

表格包含下列欄。

| 欄 | 說明 |
| :--- | :--- |
| **Name** | 模型名稱。 |
| **Source** | 部署於叢集中的模型為 **Local**，[外部託管的模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/)則為 **External**。 |
| **Connector name** | 外部託管模型所使用的連接器名稱。 |
| **Status** | 如果模型在其部署的所有節點上都有回應，則為 **Responding**；如果在其中部分節點上有回應，則為 **Partially responding**；如果在任何節點上都沒有回應，則為 **Not responding**。 |
| **Model ID** | 模型 ID。 |
| **Action** | 您可以對模型執行的動作。 |

若要尋找模型，請在搜尋方塊中輸入模型名稱或 ID。若要縮小清單範圍，請使用 **Source**、**Connector name** 和 **Status** 篩選條件。若要自動更新表格，請設定重新整理間隔。

## 依節點檢視模型狀態

若要檢視模型的詳細資料，請在 **Action** 欄中選取 **View status details** 圖示。詳細資料面板會顯示模型的狀態、來源和模型 ID。

對於本機模型，面板還包含 **Status by node** 區段，其中會顯示模型有回應的節點數量，並列出每個節點的 ID 和狀態。請使用節點 ID 調查節點沒有回應的原因。

對於外部託管的模型，面板包含 **Connector details** 區段，其中會顯示連接器的名稱、ID 和說明。

## 後續步驟

如需如何在 OpenSearch 中管理 ML 模型的詳細資訊，請參閱[在 OpenSearch 中使用 ML 模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/using-ml-models/)。
