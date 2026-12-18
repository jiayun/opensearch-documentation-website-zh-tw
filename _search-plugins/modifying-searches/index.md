---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "修改搜尋"
nav_order: 60
has_children: true
has_toc: false
---

# 修改搜尋

OpenSearch 可以在搜尋請求執行前轉換請求，也可以在搜尋回應傳回前轉換回應。您可以使用這些轉換來改寫查詢、重新排名結果、加入機器學習 (ML) 推論，或重塑回應，而不必變更應用程式程式碼。轉換由_搜尋處理器_執行，OpenSearch 會以下列方式執行這些處理器：

- [搜尋管線](#search-pipelines)：您定義一份有順序的處理器清單，並將其套用至搜尋請求。
- [根據請求自動處理](#automatic-processing-based-on-the-request)：當搜尋請求使用需要處理器的功能時，OpenSearch 會將處理器加入該請求。

## 搜尋管線

_搜尋管線_是由您建立並設定、具有名稱且有順序的搜尋處理器清單。您可以將管線套用至個別搜尋請求、在請求本文中定義暫時管線，或為索引設定預設管線。若您想要控制要執行的處理器及其順序與參數，請使用搜尋管線。

如需詳細資訊，請參閱[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/)。如需可加入管線的處理器清單，請參閱[使用者定義的搜尋處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/)。

## 根據請求自動處理

部分搜尋功能需要由 OpenSearch 代您執行處理。當搜尋請求使用其中一項功能時，OpenSearch 會產生所需的處理器，並在搜尋管線中定義的任何處理器之前或之後執行。例如，當請求包含 `mmr` 參數時，OpenSearch 會對結果進行超量取樣，並使用最大邊際相關性 (MMR) 重新排名結果。您可以透過叢集設定啟用這些處理器，但不需在管線中設定它們。

如需詳細資訊，請參閱[根據請求自動處理]({{site.url}}{{site.baseurl}}/search-plugins/modifying-searches/automatic-processing/)。
