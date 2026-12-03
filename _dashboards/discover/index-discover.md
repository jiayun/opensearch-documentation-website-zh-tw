---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "使用 Discover 探索資料"
parent: Exploring data
nav_order: 10
has_children: true
has_toc: false
---

# 使用 Discover 探索資料

您可以使用 **OpenSearch Dashboards** 中的 **Discover** 應用程式，探索 OpenSearch 中的資料並將其視覺化。

如果您初次使用 Discover 應用程式，請參閱[探索 Discover 應用程式]({{site.url}}{{site.baseurl}}/dashboards/getting-started/explore-discover/)，透過範例資料實際操作入門。
{: .tip}

## 先決條件

本頁的範例使用 [**Sample flight data**](https://playground.opensearch.org/app/home#/tutorial_directory) 資料集，此資料集已安裝在 [OpenSearch Playground](https://playground.opensearch.org/app/home#/) 中。

如果您已安裝本機 OpenSearch Dashboards 執行個體，請依照下列步驟新增範例資料：

1. 在 OpenSearch Dashboards 首頁上，選取 **Add sample data**。
2. 在 **Sample flight data** 面板中，選取 **Add data**。

如需更多資訊，請參閱[新增範例資料]({{site.url}}{{site.baseurl}}/dashboards/getting-started/data-setup/#add-sample-data)。

## 瀏覽 Discover 應用程式使用者介面

下圖顯示 **Discover** 應用程式的主要元件。

![Discover 應用程式預設頁面]({{site.url}}{{site.baseurl}}/images/dashboards/discover-app-panel-callouts.png)

- _應用程式選單_ (A) 提供建立及儲存 Discover 篩選條件設定的選項。
- _欄位選取_工具 (B) 決定哪些欄位會顯示在 **Discover** 應用程式面板中。請參閱[使用欄位選取工具]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/)。
- _時間篩選器_ (C) 提供圖形化介面，用於選取資料值與範圍。請參閱[使用時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)。
- _搜尋_列 (D) 可讓您使用查詢語言搜尋來選取資料。請參閱[使用搜尋列]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/)。
- _篩選_工具 (E) 包含常用的命令與捷徑。請參閱[使用篩選工具]({{site.url}}{{site.baseurl}}/dashboards/discover/filter-tool/)。
- **Discover** _應用程式面板_顯示下列元素：
  - _日期範圍顯示_ (F) 用於指定及選取日期時間範圍，並決定時間軸視覺化的比例。
  - _時間戳記直方圖_ (G) 顯示每個時間間隔內的文件數量。
  - **Results** 表格 (H) 顯示所選文件的摘要。您可以展開每份文件，並以表格或 JSON 形式檢視。

  如果未選取任何資料，應用程式面板會顯示 **</> No Results** 訊息。這種情況經常發生，尤其是使用 OpenSearch Dashboards 範例資料時，因為所有資料都落在時間篩選器的間隔之外。
  {: .note}

  時間篩選器間隔預設為 **Last 15 minutes**。若要變更時間篩選器間隔，請[展開時間範圍]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/#selecting-a-time-range)以納入資料。
  {: .note}

## 檢視 Results 表格

**Results** 表格顯示所選取的資料。每一列代表一份文件，每一欄包含文件屬性。

根據預設，表格會顯示所有所選文件的全部屬性。

若要在 **Discover** 應用程式中顯示文件，請依照下列步驟：

1. 在導覽面板中，選取 **OpenSearch Dashboards** > **Discover**。

1. 從欄位選取工具中的 **Index patterns** 下拉式選單，選擇您要處理的資料。請參閱[選取索引模式]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/#selecting-an-index-pattern)。

   在下列範例中，請選擇 `opensearch_dashboards_sample_data_flights`。

1. 使用時間篩選器選取您感興趣的時間間隔。請參閱[選取時間範圍]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/#selecting-a-time-range)。

   在此範例中，請選取 **Last 12 months**。

   下圖顯示 Discover 應用程式中產生的畫面。

   ![Discover 介面顯示過去 90 天航班範例資料的搜尋結果]({{site.url}}{{site.baseurl}}/images/dashboards/discover-display-flight-data-3-mo.png){: width="95%" }

1. 如下圖所示，在時間戳記直方圖上拖曳選取一段狹窄的資料範圍。

   ![Discover 介面顯示拖曳選取]({{site.url}}{{site.baseurl}}/images/dashboards/discover-drag-select.png){: width="95%" }

   資料會調整為橫跨整個資料顯示區域的寬度，比例也會自動調整。

   以互動方式選取日期範圍會產生絕對時間間隔。
   {: .note}

1. 從日期範圍顯示下拉式選單中選取 **Auto**。

   產生的檢視畫面應如下圖所示。

   ![Discover 介面顯示依顯示寬度縮放的航班範例資料]({{site.url}}{{site.baseurl}}/images/dashboards/discover-display-flight-data-adjusted.png){: width="95%" }


## 篩選文件

您可以透過下列幾種方式，從所選的索引模式中篩選文件：

- 進一步縮小時間間隔
- 輸入查詢語言查詢
- 在以選單為基礎的篩選工具中選取屬性值

您可以儲存這些篩選條件的任意組合，並於日後重新套用至相同或不同的索引模式。請參閱[儲存查詢]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/#saving-a-query)。


### 縮小時間間隔

**Discover** 應用程式只會顯示包含在時間篩選器時間間隔內的文件。時間間隔可以是_相對_的（相對於_現在_的固定時間範圍），也可以是_絕對_的（介於兩個固定時間之間）。

先前的範例已示範部分變更時間間隔的工具。若要了解其他工具，請參閱[使用時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)。


### 輸入查詢

您可以在搜尋列中使用兩種查詢語言之一輸入查詢字串，藉此篩選文件。

- [Dashboards Query Language (DQL)]({{site.url}}{{site.baseurl}}/dashboards/discover/dql/) 是搜尋列中的預設查詢語言，且僅在 **Dashboards** 中可用。
- [查詢字串查詢語言 (Lucene)]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) 以 [Apache Lucene](https://lucene.apache.org/core/{{site.lucene_version}}/queryparser/org/apache/lucene/queryparser/classic/package-summary.html#package-description) 查詢語言為基礎。

若要使用搜尋列篩選文件，請參閱[使用搜尋列]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/)。

例如，使用 _flights_ 範例資料，輸入下列 DQL 搜尋：

```
Carrier: "OpenSearch-Air"
```

### 選取屬性值

您可以使用篩選工具，根據屬性值新增任意數量的個別篩選條件。

您可以個別或一次全部開啟或關閉篩選條件、反轉任何篩選條件的包含／排除狀態，並將篩選條件以群組形式釘選，使其套用至 **Dashboards** 與 **Visualization** 應用程式。

若要使用篩選工具，請參閱[使用篩選工具]({{site.url}}{{site.baseurl}}/dashboards/discover/filter-tool/)。

例如，使用 _flights_ 範例資料，透過篩選工具輸入下列篩選條件：

![資料篩選條件]({{site.url}}{{site.baseurl}}/images/dashboards/filter-cancelled-true.png){: width="100" }


## 選擇資料欄位

根據預設，**Discover** 應用程式會顯示文件中的所有欄位。您可以選擇在 **Results** 表格中顯示一個、多個或全部欄位。

若要選擇要在 **Results** 表格中顯示的欄位，請參閱[使用欄位選取工具]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/)。

例如，在欄位選取工具中選取 **Dest**、**FlightDelayMin** 和 **FlightDelayType**。**Results** 表格現在只會顯示這些欄位（以及 **Time**）。


## 檢查文件

若要展開單一文件，並在 **Results** 表格中查看詳細檢視，請依照下列步驟操作：

1. 在 **Results** 表格左欄的某一列中，選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/arrow-right-icon.png" class="inline-icon" alt="expand icon"/>{:/}（展開）圖示。展開的文件會顯示在該列下方的 **Expanded document** 區域中。

1. （選用）若要以 JSON 格式顯示文件，請選取 **JSON** 索引標籤。

1. 若要返回（預設的）表格檢視，請選取 **Table** 索引標籤。

1. （選用）若要檢視目前文件之前或之後的文件，請選取 **View surrounding documents**。

   該文件會連同預設的前後各五份文件，一起顯示在新的瀏覽器分頁或視窗中。

   如果緊接在前或在後的文件較少，周圍文件的數量也會較少。
   {: .note}

1. （選用）若要單獨檢視展開的文件，請選取 **View single document**。

   展開的文件會顯示在新的瀏覽器分頁或視窗中。

1. 若要收合展開的文件，請選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/arrow-down-icon.png" class="inline-icon" alt="collapse icon"/>{:/}（向下箭頭）圖示。


## 視覺化資料欄位

若要將資料欄位視覺化，請依照下列步驟操作：

1. 在欄位選取清單中，將滑鼠游標移到您要視覺化的欄位上。

1. 選取欄位名稱右側的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/inspect-icon.png" class="inline-icon" alt="inspect icon"/>{:/}（檢查）圖示。

   **Top 5 views popover** 會如下圖所示顯示。
   
   ![前 5 個值快顯視窗]({{site.url}}{{site.baseurl}}/images/dashboards/top-5-values.png){: width="51%" }

1. 在 **Top 5 values** 快顯視窗中，選取 **Visualize** 按鈕。畫面會切換至 **Visualize** 應用程式，並顯示所選欄位的預設視覺化。

   若要了解如何編輯視覺化顯示，請參閱[建置資料視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/)。


## 匯出資料

您可以將 **Results** 表格中的資料匯出為 CSV 檔案，或複製代表單一文件的 JSON 物件。若要依排程或從指令碼匯出相同的資料，而不是從介面匯出，請將查詢儲存為已儲存的搜尋，並從中產生 CSV 報告。如需詳細資訊，請參閱 [Reporting API]({{site.url}}{{site.baseurl}}/dashboards/reporting/api/)。

### 將資料下載為 CSV 檔案

若要從 **Results** 表格下載 CSV 格式的資料檔案：

1. 依照[篩選文件](#filtering-documents)中的說明，將資料篩選為您要匯出的文件。

1. 依照[選擇資料欄位](#choosing-data-fields)中的說明，選擇您要匯出的資料欄位。

1. 選取 **Download as CSV**。

1. 在 **DOWNLOAD AS CSV** 快顯視窗中，選擇您要只下載頁面上 **Visible** 的文件，還是下載 **Max available**（所有選取的文件，上限為 10,000 份文件）。

1. 選取 **Download CSV** 按鈕。

   資料會寫入檔案系統預設位置的 CSV 檔案中。

   如果選取的欄位包含物件或陣列，CSV 文件會以 JSON 物件的形式下載。若要下載為個別的 CSV 值，請只選取單一值欄位。
   {: .tip}

### 複製文件的 JSON 表示法

若要複製文件的 JSON 表示法，請依照下列步驟操作：

1. 在 **Results** 表格中選取個別文件。請參閱[檢查文件](#examining-a-document)。

1. 選取 JSON 索引標籤，以 JSON 格式檢視文件。

1. 選取 JSON 顯示區域右上角的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/copy-icon.png" class="inline-icon" alt="copy icon"/>{:/}（複製）圖示。

## 設定警示

您可以為資料值設定閾值，然後設定警示，在資料超過閾值時通知您。

若要了解如何建立和管理警示，請參閱[對儀表板和視覺化設定警示]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/dashboards-alerting/)。

