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

您可以使用 **OpenSearch Dashboards** 中的 **Discover** 應用程式，探索並視覺化 OpenSearch 中的資料。

如果您是初次使用 Discover 應用程式，請參閱[探索 Discover 應用程式]({{site.url}}{{site.baseurl}}/dashboards/getting-started/explore-discover/)，透過範例資料進行實作入門。
{: .tip}

## 先決條件

本頁範例使用 [**Sample flight data**](https://playground.opensearch.org/app/home#/tutorial_directory) 資料集，該資料集已安裝於 [OpenSearch Playground](https://playground.opensearch.org/app/home#/)。

如果您已安裝本機 OpenSearch Dashboards 執行個體，請依照下列步驟新增範例資料：

1. 在 OpenSearch Dashboards 首頁上，選取 **Add sample data**。
2. 在 **Sample flight data** 面板中，選取 **Add data**。

如需詳細資訊，請參閱[新增範例資料]({{site.url}}{{site.baseurl}}/dashboards/getting-started/data-setup/#add-sample-data)。

## 瀏覽 Discover 應用程式 UI

下圖顯示 **Discover** 應用程式的主要元件。

![Discover 應用程式預設頁面]({{site.url}}{{site.baseurl}}/images/dashboards/discover-app-panel-callouts.png)

- _應用程式選單_（A）包含建立、儲存、開啟及分享搜尋，以及檢查搜尋請求的選項。
- _欄位選取_ 工具（B）決定 **Discover** 應用程式面板中要顯示哪些欄位。請參閱[使用欄位選取工具]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/)。
- _時間篩選器_（C）選取要顯示之文件的時間範圍。請參閱[使用時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)。
- _搜尋_ 列（D）可讓您使用查詢語言搜尋來選取資料。請參閱[使用搜尋列]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/)。
- _篩選_ 工具（E）提供圖形介面，可依欄位值和範圍篩選文件。請參閱[使用篩選工具]({{site.url}}{{site.baseurl}}/dashboards/discover/filter-tool/)。
- **Discover** _應用程式面板_ 會顯示下列元素：
  - _日期範圍顯示_（F）指定並選取日期時間範圍，並決定時間軸視覺化的比例。
  - _時間戳記長條圖_（G）顯示每個時間間隔的文件數量。
  - **Results** 表格（H）顯示所選文件的摘要。您可以展開每份文件，並以表格或 JSON 格式檢視。

  如果未選取任何文件，應用程式面板會顯示 **No Results** 訊息。使用 OpenSearch Dashboards 範例資料時經常發生這種情況，因為所有資料都落在時間篩選器的間隔之外。
  {: .note}

  時間篩選器間隔預設為 **Last 15 minutes**。若要納入更多資料，請擴大時間範圍。如需詳細資訊，請參閱[選取時間範圍]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/#selecting-a-time-range)。
  {: .note}

## 檢視 Results 表格

**Results** 表格會顯示所選資料。每一列代表一份文件，每一欄包含文件屬性。

依預設，表格會顯示 **Time** 欄，以及包含每份所選文件所有屬性的 `_source` 欄。

若要在 **Discover** 應用程式中顯示文件，請依照下列步驟操作：

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/menu-icon.png" class="inline-icon" alt="menu icon"/>{:/}（選單）圖示，然後前往 **OpenSearch Dashboards** > **Discover**。

1. 從欄位選取工具頂端的下拉式清單中，選取您要使用的索引模式。請參閱[選取索引模式]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/#selecting-an-index-pattern)。

   在此範例中，選取 `opensearch_dashboards_sample_data_flights`。

1. 使用時間篩選器選取您感興趣的時間間隔。請參閱[選取時間範圍]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/#selecting-a-time-range)。

   在此範例中，選取 **Last 1 year**。

   下圖顯示 Discover 應用程式中產生的顯示結果。

   ![Discover 介面顯示過去 90 天航班範例資料的搜尋結果]({{site.url}}{{site.baseurl}}/images/dashboards/discover-display-flight-data-3-mo.png){: width="95%" }

1. 在時間戳記長條圖中，拖曳橫跨資料所在的狹窄區段，如下圖所示。

   ![Discover 介面顯示拖曳選取]({{site.url}}{{site.baseurl}}/images/dashboards/discover-drag-select.png){: width="95%" }

   資料會調整為橫跨整個資料顯示區域的寬度，比例也會自動調整。

   以互動方式選取日期範圍會產生絕對時間間隔。
   {: .note}

1. 從日期範圍顯示中的下拉式清單選取 **Auto**。

   產生的檢視應如下圖所示。

   ![Discover 介面顯示已縮放至顯示寬度的航班範例資料]({{site.url}}{{site.baseurl}}/images/dashboards/discover-display-flight-data-adjusted.png){: width="95%" }


## 篩選文件

您可以透過下列方式篩選所選索引模式中的文件：

- 進一步精簡時間間隔
- 輸入查詢語言查詢
- 在以選單為基礎的篩選工具中選取屬性值

您可以儲存這些篩選條件的任意組合，稍後再將其重新套用至相同或不同的索引模式。請參閱[儲存查詢]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/#saving-a-query)。


### 精簡時間間隔

**Discover** 應用程式只會顯示包含在時間篩選器時間間隔內的文件。時間間隔可以是 _相對_（相對於 _現在_ 的固定時間範圍），或 _絕對_（介於兩個固定時間之間）。

上一個範例示範了部分變更時間間隔的工具。若要了解其他工具，請參閱[使用時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)。


### 輸入查詢

您可以在搜尋列中使用下列其中一種查詢語言輸入查詢字串，藉此篩選文件：

- [Dashboards Query Language (DQL)]({{site.url}}{{site.baseurl}}/dashboards/discover/dql/) 是搜尋列中的預設查詢語言，且僅在 OpenSearch Dashboards 中提供。
- [查詢字串查詢語言 (Lucene)]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) 以 [Apache Lucene](https://lucene.apache.org/core/{{site.lucene_version}}/queryparser/org/apache/lucene/queryparser/classic/package-summary.html#package-description) 查詢語言為基礎。

若要使用搜尋列篩選文件，請參閱[使用搜尋列]({{site.url}}{{site.baseurl}}/dashboards/discover/search-bar/)。

例如，使用 _flights_ 範例資料，輸入下列 DQL 搜尋：

```
Carrier: "OpenSearch-Air"
```

### 選取屬性值

您可以使用篩選工具，根據屬性值新增任意數量的個別篩選條件。

您可以個別或一次全部開啟或關閉篩選條件，並反轉任何篩選條件的包含/排除狀態。您也可以釘選篩選條件，使其套用於 **Dashboards** 和 **Visualize** 應用程式。

若要使用篩選工具，請參閱[使用篩選工具]({{site.url}}{{site.baseurl}}/dashboards/discover/filter-tool/)。

例如，使用 _flights_ 範例資料，透過篩選工具輸入下圖所示的篩選條件。

![資料篩選條件]({{site.url}}{{site.baseurl}}/images/dashboards/filter-cancelled-true.png){: width="100" }


## 選擇資料欄位

根據預設，**Discover** 應用程式會顯示文件中的所有欄位。您可以選擇在 **Results** 表格中顯示一個、多個或所有欄位。

若要選擇要在 **Results** 表格中顯示的欄位，請參閱[使用欄位選取工具]({{site.url}}{{site.baseurl}}/dashboards/discover/field-select/)。

例如，在欄位選取工具中選取 **Dest**、**FlightDelayMin** 和 **FlightDelayType**。**Results** 表格現在除了 **Time** 欄之外，只會顯示這些欄位。


## 排序文件

根據預設，**Results** 表格會依索引模式的時間欄位，以遞減順序排序文件，最新的文件排在最前面。如果索引模式沒有時間欄位，表格會依相關性分數排序文件。若要變更預設排序方向，請前往 **Dashboards Management** > **Advanced settings**，並更新 **Default sort direction**（**discover:sort:defaultOrder**）設定。如需詳細資訊，請參閱[進階設定]({{site.url}}{{site.baseurl}}/dashboards/management/advanced-settings/#discover-settings)。

您新增的每個排序，都會在已生效的排序之後套用。由於預設的時間排序始終位於第一順位，時間戳記不同的文件會保持其時間順序。若要依其他欄位排序 **Results** 表格中的文件，請依照下列步驟操作：

1. 將該欄位以欄的形式新增至 **Results** 表格。如需詳細資訊，請參閱[選擇資料欄位](#choosing-data-fields)。
1. 將滑鼠游標停留在欄標題上，然後選取排序圖示。該欄位會以遞增順序新增至排序順序中。
1. 將滑鼠游標停留在 **Time** 欄標題上，然後選取排序圖示以移除時間排序。表格現在會依您選取的欄位排序文件。

若要變更排序方向，請再次選取排序圖示。若要依多個欄位排序，請依您希望套用排序的順序，在每一欄中選取排序圖示。表格會先依第一個欄位排序文件，並使用每個額外的欄位，排列在前面欄位中具有相同值的文件。若要從排序順序中移除某個欄位，請選取其排序圖示，直到工具提示顯示 **Stop sorting on** 後接欄位名稱為止。您無法移除最後一個剩餘的排序。

只有可排序的欄位才會顯示排序圖示。您無法依 `_source` 欄排序。

DQL 和查詢字串查詢會篩選文件，但不會變更文件的順序。
{: .note}

## 檢查文件

若要展開單一文件，並在 **Results** 表格中查看詳細檢視，請依照下列步驟操作：

1. 在 **Results** 表格中，選取文件列開頭的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/arrow-right-icon.png" class="inline-icon" alt="expand icon"/>{:/}（向右箭頭）圖示。文件的欄位會顯示在該列下方的 **Expanded document** 區域中。

1. （選用）若要以 JSON 格式顯示文件，請選取 **JSON** 索引標籤。

1. 若要返回（預設的）表格檢視，請選取 **Table** 索引標籤。

1. （選用）若要檢視目前文件之前或之後的文件，請選取 **View surrounding documents**。

   該文件會連同其前後各五份文件，顯示在新的瀏覽器分頁或視窗中。若要變更周圍文件的數量，請更新 **Context size**（**context:defaultSize**）設定。如需詳細資訊，請參閱[進階設定]({{site.url}}{{site.baseurl}}/dashboards/management/advanced-settings/#discover-settings)。

   如果緊鄰其前或其後的文件較少，周圍文件的數量也會較少。
   {: .note}

1. （選用）若要單獨檢視展開的文件，請選取 **View single document**。

   展開的文件會顯示在新的瀏覽器分頁或視窗中。

1. 若要摺疊展開的文件，請選取該列開頭的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/arrow-down-icon.png" class="inline-icon" alt="collapse icon"/>{:/}（向下箭頭）圖示。


## 將資料欄位視覺化

若要將資料欄位視覺化，請依照下列步驟操作：

1. 在欄位選取清單中，將滑鼠游標停留在您要視覺化的欄位上。

1. 選取欄位名稱右側的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/inspect-icon.png" class="inline-icon" alt="inspect icon"/>{:/}（檢查）圖示。

   隨即顯示 **Top 5 values** 快顯視窗，如下圖所示。
   
   ![前 5 個值快顯視窗]({{site.url}}{{site.baseurl}}/images/dashboards/top-5-values.png){: width="51%" }

1. 在 **Top 5 values** 快顯視窗中，選取 **Visualize**。**Visualize** 應用程式隨即開啟，並顯示所選欄位的預設視覺化。

   請參閱[建置資料視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/)，了解如何編輯視覺化的顯示方式。


## 匯出資料

您可以將 **Results** 表格中的資料匯出為 CSV 檔案，或複製代表單一文件的 JSON 物件。若要依排程或從指令碼匯出相同的資料，請將查詢儲存為已儲存的搜尋，並從中產生 CSV 報告。如需詳細資訊，請參閱 [Reporting API]({{site.url}}{{site.baseurl}}/dashboards/reporting/api/)。

### 將資料下載為 CSV 檔案

若要從 **Results** 表格下載 CSV 格式的資料檔案，請依照下列步驟操作：

1. 依照[篩選文件](#filtering-documents)中的說明，將資料篩選為您要匯出的文件。

1. 依照[選擇資料欄位](#choosing-data-fields)中的說明，選擇您要匯出的資料欄位。

1. 選取 **Download as CSV**。

1. 在 **Download as CSV** 快顯視窗中，選取 **Visible** 以僅下載表格中顯示的文件，或選取 **Max available** 以下載所有選取的文件，上限為 10,000 份。只有在相符的文件多於表格所顯示的文件時，才會出現 **Max available** 選項。

1. 選取 **Download CSV**。

   資料會寫入位於檔案系統預設位置的 CSV 檔案中。

   如果選取的欄位包含物件或陣列，其值會以 JSON 物件的形式下載。若要下載個別的 CSV 值，請僅選取單一值欄位。
   {: .tip}

### 複製文件的 JSON 表示法

若要複製文件的 JSON 表示法，請依照下列步驟操作：

1. 在 **Results** 表格中展開文件。請參閱[檢查文件](#examining-a-document)。

1. 選取 **JSON** 索引標籤，以 JSON 格式檢視文件。

1. 選取 JSON 顯示區域右上角的 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/copy-icon.png" class="inline-icon" alt="copy icon"/>{:/}（複製）圖示。

## 設定警示

您可以為資料值設定閾值，然後設定警示，在資料超過閾值時通知您。

若要了解如何建立和管理警示，請參閱[警示儀表板和視覺化]({{site.url}}{{site.baseurl}}/observing-your-data/alerting/dashboards-alerting/)。

