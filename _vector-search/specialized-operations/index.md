---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "特殊向量搜尋"
nav_order: 50
has_children: true
has_toc: false
redirect_from:
  - /vector-search/specialized-operations/
cards:
- heading: 巢狀欄位向量搜尋
  description: 使用向量搜尋來搜尋巢狀欄位
  link: /vector-search/specialized-operations/nested-search-knn/
- heading: 半徑搜尋
  description: 搜尋向量空間中與查詢點的距離在指定最大距離內，或分數達到指定最低分數閾值的所有點
  link: /vector-search/specialized-operations/radial-search-knn/
- heading: 使用 MMR 重新排名的向量搜尋
  description: 使用最大邊際相關性 (maximal marginal relevance，MMR) 自動兼顧相關性與多樣性進行重新排名，以改善向量搜尋結果
  link: /vector-search/specialized-operations/vector-search-mmr/
---

# 特殊向量搜尋

OpenSearch 支援下列特殊向量搜尋應用。

{% include cards.html cards=page.cards variant="spaced" %}