---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立儀表板"
nav_order: 70
has_children: true
redirect_from:
  - /dashboards/dashboard/
---

# 建立儀表板

您可以使用 OpenSearch Dashboards 中的 **Dashboards** 應用程式來建置儀表板。儀表板是包含多個面板的頁面，各面板以不同檢視呈現您的資料。

如果您是初次使用 Dashboards 應用程式，請參閱[探索 Dashboards 應用程式]({{site.url}}{{site.baseurl}}/dashboards/getting-started/explore-dashboards/)，透過範例資料進行實作入門。
{: .tip}

>本文件使用下列術語：
>- _OpenSearch Dashboards_：OpenSearch 的 Web UI。
>- **Dashboards** 應用程式：OpenSearch Dashboards 中用於建立儀表板的應用程式。
>- _dashboard_（小寫）：在 **Dashboards** 應用程式中建立的單一資料視覺化集合，即儀表板。
{: .note}

儀表板通常包含視覺化，但也可以包含已儲存的搜尋。

儀表板會顯示一或多個面板，這些面板通常依支援特定業務目標的方式排列，例如營運、決策支援或可觀測性。儀表板可包含任意數量的面板，僅受顯示與易讀性的限制。

## 先決條件

本頁的教學使用 [OpenSearch Playground](https://playground.opensearch.org/app/home#/) 中已安裝的 [**Sample eCommerce orders**](https://playground.opensearch.org/app/home#/tutorial_directory) 資料集。

如果您已安裝本機 OpenSearch Dashboards 執行個體，請依照下列步驟新增範例資料：

1. 在 OpenSearch Dashboards 首頁上，選取 **Add sample data**。
2. 在 **Sample eCommerce orders** 面板中，選取 **Add data**。

如需詳細資訊，請參閱[新增範例資料]({{site.url}}{{site.baseurl}}/dashboards/getting-started/data-setup/#add-sample-data)。

## 瀏覽 Dashboards 應用程式 UI

下圖顯示 **Dashboards** 應用程式的主要元件。

![Dashboards 應用程式預設頁面]({{site.url}}{{site.baseurl}}/images/dashboards/dashboard-UI-blank-callouts.png)

- _應用程式選單_ (A) 包含應用程式選項。此選單會依情境而變化，在其他應用程式中會有所不同。
- _搜尋_列 (B) 使用查詢語言搜尋來選取資料。
- _時間篩選器_ (C) 依據時間與日期範圍選取資料。
- _篩選器_ (D) 提供圖形化介面，用於選取資料值與範圍。
- _應用程式面板_ (E) 顯示儀表板，其中包含視覺化與搜尋面板。

## 建立儀表板並新增現有的視覺化

若要建立儀表板，請依照下列步驟操作：

1. 開啟儀表板。您可以從新的（空白）儀表板開始、修改現有的儀表板，或複製現有的儀表板，作為建立類似儀表板的起點。請參閱[開啟儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/opening-a-dashboard/)。

1. 確認資料篩選器包含您要處理的資料。這通常（但並非總是）表示要設定時間篩選器，使其涵蓋某個時間戳記範圍。請參閱[選取時間範圍]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/#selecting-a-time-range)。

   OpenSearch Dashboards 應用程式（包括 Dashboards、Visualize 和 Discover）會將篩選器套用至應用程式中的所有資料。篩選器會套用至儀表板中使用的所有索引模式。例如，套用至記錄檔監控儀表板的時間篩選器，會從該儀表板上的所有記錄檔視覺化中選取文件，即使這些視覺化包含來自不同索引模式的文件也是如此。請參閱[索引模式]({{site.url}}{{site.baseurl}}/dashboards/management/index-patterns/)。
   {: .note}

1. 將面板新增至儀表板。您可以選取已儲存的視覺化與搜尋，或在 **Dashboards** 應用程式中建立新的視覺化。請參閱[將視覺化新增至儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/adding-a-viz/)。

1. 在儀表板上排列面板並調整其大小。請參閱[自訂儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/customizing-a-dash/)。

1. 儲存已完成或仍在進行中的儀表板。請參閱[儲存儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/managing-a-dash/#saving-a-dashboard)。

## 後續步驟

- 如需檢視與篩選儀表板的快速介紹，請參閱[探索 Dashboards 應用程式]({{site.url}}{{site.baseurl}}/dashboards/getting-started/explore-dashboards/)。

- 如需完整的端對端教學，請參閱[教學：建立儀表板]({{site.url}}{{site.baseurl}}/dashboards/dashboard/dash-tutorial/)。
