---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "自訂搜尋結果"
nav_order: 15
has_children: true
has_toc: false
redirect_from:
  - /opensearch/ux/
  - /search-plugins/searching-data/
  - /search-plugins/search-options/
---

# 自訂搜尋結果

OpenSearch 提供基本的搜尋功能與選項，這些功能與選項是大多數搜尋應用程式的基礎。這些功能適用於所有搜尋類型，包括關鍵字搜尋、向量搜尋和 AI 搜尋。

## 分頁

使用下列功能存取大型結果集中的結果：

- [將結果分頁]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/)：將搜尋結果分成多個頁面。
- [時間點（Point in Time）]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/point-in-time/)：對固定於某個時間點的資料集執行不同的查詢。

## 排序與篩選

使用下列功能精簡結果：

- [排序結果]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/sort/)：依一個或多個欄位、相關性分數或指令碼排序結果。
- [篩選結果]({{site.url}}{{site.baseurl}}/search-plugins/filter-search/)：根據特定條件篩選搜尋結果。

## 結果處理

使用下列功能控制要傳回哪些資料以及資料的組織方式：

- [摺疊結果]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/collapse-search/)：依欄位值將搜尋結果分組，並僅傳回每個群組中排名最前面的文件。
- [擷取特定欄位]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/retrieve-specific-fields/)：僅擷取您需要的特定欄位。
- [擷取內部命中結果]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/inner-hits/)：擷取巢狀物件與父子聯結（parent-join）物件中的底層命中結果。

## 結果格式設定

使用下列功能自訂搜尋結果的呈現方式：

- [醒目提示查詢相符項目]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/highlight/)：醒目提示欄位中與查詢相符的部分。

## 查詢增強

使用下列功能向使用者建議搜尋詞彙與更正內容：

- [自動完成功能]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/autocomplete/)：在使用者輸入時建議片語。
- [「您是不是要找」功能]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/did-you-mean/)：為拼錯的單字和片語建議更正內容。
