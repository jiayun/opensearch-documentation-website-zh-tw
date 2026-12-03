---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋列"
parent: Exploring data with Discover
grand_parent: Exploring data
nav_order: 20
redirect_from: 
  - /dashboards/#discover-and-dashboard-search-bar
---

# 使用搜尋列

[Discover]({{site.url}}{{site.baseurl}}/dashboards/discover/index-discover/)、[Dashboard]({{site.url}}{{site.baseurl}}/dashboards/dashboard/index/) 和 [Visualize]({{site.url}}{{site.baseurl}}/dashboards/visualize/visualize-app/) 應用程式的頂端都有相同的搜尋列。使用搜尋列可篩選這些應用程式中顯示的資料。

在搜尋列中，您可以使用下列兩種語言之一進行文字搜尋：

- [Dashboards Query Language (DQL)]({{site.url}}{{site.baseurl}}/dashboards/discover/dql/)：一種支援巢狀欄位查詢的基本查詢語言。

- [查詢字串查詢語言 (Lucene)]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)：以 [Apache Lucene](https://lucene.apache.org/core/{{site.lucene_version}}/queryparser/org/apache/lucene/queryparser/classic/package-summary.html#package-description) 查詢語言為基礎的查詢語言。 

在文件與 UI 中，_查詢字串查詢語言_ 與 _Lucene_ 這兩個詞可互換使用。  
{: .note}

查詢字串查詢語言與 DQL 支援不同的功能。例如，DQL 具有巢狀運算式；Lucene 則具有模糊搜尋與規則運算式。如需完整比較，請參閱 [DQL 與查詢字串查詢快速參考]({{site.url}}{{site.baseurl}}/dashboards/dql/#dql-and-query-string-query-quick-reference)。


## 瀏覽搜尋列

   ![搜尋列介面]({{site.url}}{{site.baseurl}}/images/dashboards/search-bar-callouts.png)

搜尋列由下列元件組成。

- {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示（A）會儲存目前的查詢。
- **Search** 方塊（B）接受以目前所選查詢語言撰寫的查詢。
- 查詢語言選取器（C）會開啟 **Syntax options** 快顯視窗，供您選取查詢語言。

## 變更查詢語言

目前使用的查詢語言會顯示在 **Search** 方塊的右側，可能是 OpenSearch Dashboards Query Language (DQL) 或 Query String Query Language (Lucene)。

若要在 DQL 與查詢字串查詢語言之間切換，請依照下列步驟操作：

1. 選擇查詢語言選取器（顯示目前的查詢語言）。

1. 在 **Syntax options** 對話方塊中，開啟或關閉 **OpenSearch Dashboards Query Language**。

   如果 **OpenSearch Dashboard Query Language** (DQL) 已**關閉**，查詢語言會設為 OpenSearch Dashboards Query Language，且查詢語言選取器會顯示 **Lucene**。
   {: .note}

   ![在 OpenSearch Dashboards Discover 中使用查詢字串語法]({{site.url}}{{site.baseurl}}/images/dashboards/discover-lucene-syntax.png){: width="97%" }


## 根據查詢進行篩選

若要使用 **Search** 方塊進行篩選，請依照下列步驟操作：

1. 在 **Search** 方塊中輸入篩選條件。例如，對 OpenSearch 電子商務範例資料使用 DQL 時，請輸入 `category: "Men's Clothing"`。

   如需在 DQL 中進行查詢的相關資訊，請參閱 [Dashboards Query Language (DQL)]({{site.url}}{{site.baseurl}}/dashboards/discover/dql/)。

   如需在 Lucene 中進行查詢的相關資訊，請參閱 [查詢字串查詢語言 (Lucene)]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)。

1. 選取 **Refresh**。

   ![Refresh 按鈕]({{site.url}}{{site.baseurl}}/images/dashboards/refresh-button.png){: width="100" }

   **Results** 表格會隨之更新，以反映依查詢篩選的結果。

## 編輯篩選查詢

若要變更查詢，請依照下列步驟操作：

1. 在 **Search** 方塊中編輯篩選條件。例如，若要變更上一個範例中的 DQL 查詢，請將查詢變更為 `sales_by_category is "Women's Clothing"`。

1. 選取 **Refresh**。

   ![Refresh 按鈕]({{site.url}}{{site.baseurl}}/images/dashboards/refresh-button.png){: width="100" }

   **Results** 表格會隨之更新，以反映變更後的查詢。

## 儲存查詢

使用此程序可儲存下列項目的任意組合：

- DQL 或 Lucene 查詢。
- 篩選器。
- 時間篩選器。

若要儲存查詢，請依照下列步驟操作：

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示。

**Search** 方塊中不一定要有查詢。您可以使用此程序儲存篩選器、時間篩選器或兩者，而不儲存查詢。
{: .note}

1. 在 **Save** 快顯視窗中，選取 **Save current query** 或 **Save as new**。

1. 在 **Save query** 對話方塊中，輸入查詢的 **Name**。

1. （選用）在 **Description** 方塊中，輸入查詢的說明。

1. （選用）啟用 **Include filters** 切換開關，以一併儲存 [篩選器清單]({{site.url}}{{site.baseurl}}/dashboards/discover/filter-tool/) 中的篩選器。

1. （選用）啟用 **Include time filter** 切換開關，以一併儲存目前作用中的 [時間篩選器]({{site.url}}{{site.baseurl}}/dashboards/discover/time-filter/)。

1. 選取 **Save**。


## 載入已儲存的搜尋

若要載入已儲存的搜尋，請依照下列步驟操作：

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示。

1. 選取您要載入的搜尋。

   篩選器隨即載入，**Discover** 應用程式中顯示的資料也會隨之更新。


## 編輯查詢

若要變更現有的查詢，請依照下列步驟操作：

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示。

1. 選取您要編輯的查詢。

1. 使用您要更新至該查詢的搜尋查詢、篩選器與時間篩選器來篩選資料。

1. 再次選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示。清單中目前已儲存的查詢會呈現勾選狀態。

1. 選取 **Save changes**。

1. （選用）在 **Save query** 對話方塊中，輸入或變更 **Description**。

1. 選取 **Save**。


## 刪除查詢

若要刪除查詢，請依照下列步驟操作：

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/save-icon.png" class="inline-icon" alt="save icon"/>{:/}（儲存）圖示。

1. 將滑鼠游標停留在您要刪除的查詢上。

1. 選取 {::nomarkdown}<img src="{{site.url}}{{site.baseurl}}/images/icons/trash-icon.png" class="inline-icon" alt="trash icon"/>{:/}（垃圾桶）圖示。

1. 在刪除確認對話方塊中，選取 **Delete**。

