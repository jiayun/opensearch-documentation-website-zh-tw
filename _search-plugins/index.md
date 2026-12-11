---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "搜尋"
nav_order: 1
has_children: false
has_toc: false
nav_exclude: true
permalink: /search-plugins/
redirect_from:
  - /search-plugins/index/
search_methods:
- heading: 關鍵字 (BM25) 搜尋
  description: 使用 BM25 演算法的詞彙式文字搜尋，依據詞彙頻率與文件長度來比對文件並排名。使用傳統文字搜尋找出完全相符與相近的結果。
  link: /search-plugins/keyword-search/
- heading: 向量搜尋
  description: 使用密集與稀疏向量嵌入的相似度（k-最近鄰）搜尋，可支援語意搜尋、檢索增強生成 (retrieval-augmented generation) 及多模態影像搜尋。
  link: /vector-search/
- heading: AI 搜尋
  description: 超越向量嵌入的 AI 驅動搜尋功能。透過任何 AI 服務強化搜尋與匯入流程，支援各式各樣的 AI 增強搜尋使用案例。
  link: /vector-search/ai-search/
---

# 搜尋

OpenSearch 支援關鍵字 (BM25) 搜尋、向量搜尋及 AI 驅動搜尋，並提供調整相關性、重新排名結果及建置自訂搜尋管線的工具。

## 搜尋方法

OpenSearch 支援多種搜尋方法，以滿足不同的使用案例與需求。

{% include cards.html cards=page.search_methods variant="spaced" %}

## 查詢語言

在 OpenSearch 中，您可以使用下列查詢語言來擷取資料。

語言 | 使用位置 | 說明
:--- | :--- | :---
[查詢領域特定語言 (DSL)]({{site.url}}{{site.baseurl}}/query-dsl/) | Search API、Dev Tools | OpenSearch 的主要查詢語言，支援建立複雜且可完全自訂的查詢。
[查詢字串查詢語言]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/) | Search API `q` 參數、Discover 和儀表板搜尋列 | 精簡版的查詢語言，其語法以 Apache Lucene 為基礎。
[SQL]({{site.url}}{{site.baseurl}}/sql-and-ppl/sql/) | SQL API、Query Workbench | 傳統的查詢語言，可銜接關聯式資料庫的概念與 OpenSearch 文件導向資料儲存空間的彈性。
[管線處理語言 (PPL)]({{site.url}}{{site.baseurl}}/sql-and-ppl/ppl/) | PPL API、Query Workbench | OpenSearch 中可觀測性所使用的主要語言。PPL 使用管道語法，將命令串連成查詢。

如需在 OpenSearch Dashboards 中查詢資料的相關資訊（包括 Dashboards 查詢語言 (DQL)），請參閱[使用 Discover 探索資料]({{site.url}}{{site.baseurl}}/dashboards/discover/index-discover/)。

## 自訂搜尋結果

OpenSearch 提供適用於所有搜尋類型的基本結果處理功能。您可以自訂結果瀏覽（分頁、排序）、結果格式（醒目提示、欄位選取）、查詢增強（自動完成、您是不是要找）及結果篩選。如需詳細資訊，請參閱[自訂搜尋結果]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/)。

## 最佳化搜尋品質

OpenSearch 提供各種工具與功能，協助您根據使用者行為與機器學習來衡量、分析及改善搜尋結果的品質。如需詳細資訊，請參閱[最佳化搜尋品質]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/)。

## 搜尋管線

搜尋管線是實現 OpenSearch AI 與向量搜尋功能的基礎架構。搜尋管線提供模組化的處理器，可轉換查詢（文字轉向量、ML 推論、查詢重寫）、增強結果（重新排名、RAG、欄位操作），以及協調複雜的 AI 工作流程。如需詳細資訊，請參閱[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/)。

## 提升搜尋效能

OpenSearch 提供各種最佳化搜尋效能的功能，從基本的快取技術到專門的最佳化皆有。如需詳細資訊，請參閱[提升搜尋效能]({{site.url}}{{site.baseurl}}/search-plugins/improving-search-performance/)。

## 跨叢集搜尋

OpenSearch 支援跨多個叢集進行搜尋，讓您為大型部署擴充搜尋基礎架構。如需詳細資訊，請參閱[跨叢集搜尋]({{site.url}}{{site.baseurl}}/search-plugins/cross-cluster-search/)。
