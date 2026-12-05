---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "最佳化搜尋品質"
nav_order: 75
has_children: true
has_toc: false
redirect_from:
  - /search-plugins/search-relevance/
---

# 最佳化搜尋品質

_搜尋品質_是指搜尋結果符合使用者意圖與期望的程度。OpenSearch 提供多項功能與工具，協助您衡量、分析並改善搜尋結果的品質。

OpenSearch 提供下列功能，協助您最佳化搜尋品質：

- [User Behavior Insights (UBI)]({{site.url}}{{site.baseurl}}/search-plugins/ubi/)：擷取並分析使用者行為資料，以了解使用者如何與搜尋結果互動，並找出需要改善之處。
- [Search Relevance Workbench]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/using-search-relevance-workbench/)：比較搜尋結果、依據評斷清單評估搜尋品質，並找出混合搜尋的最佳參數。
- [相關性代理程式]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/relevance-agent/)：在 OpenSearch Dashboards 中透過自然語言對話，診斷並解決搜尋相關性問題。相關性代理程式為實驗性功能。
- [查詢改寫]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/query-rewriting/)：在使用者查詢執行前，使用範本查詢或 Querqy 社群外掛程式轉換查詢。
- [Learning to Rank (LTR)]({{site.url}}{{site.baseurl}}/search-plugins/ltr/)：使用以行為資料訓練的機器學習模型，改善搜尋結果的排名。
- [重新排名搜尋結果]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/reranking-search-results/)：使用機器學習模型或文件欄位，重新排列搜尋結果的順序。

## 搜尋品質工作流程

改善搜尋品質的典型工作流程包含下列步驟：

1. 使用 UBI 收集使用者行為與互動資料。
1. 分析使用者行為模式，找出搜尋品質問題。
1. 使用 Search Relevance Workbench 測試不同的搜尋方法。
1. 使用行為資料訓練 LTR 模型，以改善排名。
1. 套用查詢改寫，以提升對查詢的理解。
1. 套用重新排名，以進一步最佳化結果。
1. 持續監控並評估搜尋品質。

## 相關文件

- [重新排名搜尋結果教學]({{site.url}}{{site.baseurl}}/tutorials/reranking/)
