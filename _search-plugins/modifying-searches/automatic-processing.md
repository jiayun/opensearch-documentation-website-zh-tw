---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "根據請求自動處理"
nav_order: 20
has_children: false
parent: Modifying searches
redirect_from:
  - /search-plugins/search-pipelines/system-generated-search-processors/
---

# 根據請求自動處理
**3.3 版推出**
{: .label .label-purple }

當搜尋請求使用特定功能時，OpenSearch 會自動建立該功能所需的搜尋處理器。這些 _系統產生的搜尋處理器_ 由搜尋請求中的參數觸發，因此您不需要將它們新增至[搜尋管線]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/)。如果請求同時使用搜尋管線，每個系統產生的處理器會在管線的[使用者定義處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/search-processors/)之前或之後執行。

## 啟用系統產生的搜尋處理器

若要啟用系統產生的搜尋處理器建立功能，請將 `cluster.search.enabled_system_generated_factories` 叢集設定設為 `*`（所有工廠），或明確列出您要啟用的工廠。以下範例會啟用 `mmr_over_sample_factory`、`mmr_rerank_factory` 和 `semantic-highlighter`：

```json
PUT _cluster/settings
{
  "persistent": {
    "cluster.search.enabled_system_generated_factories": [
      "mmr_over_sample_factory",
      "mmr_rerank_factory",
      "semantic-highlighter"
    ]
  }
}
```
{% include copy-curl.html %}

## 處理器類型

OpenSearch 支援下列類型的系統產生處理器：

* [搜尋請求處理器](#system-generated-search-request-processors)
* [搜尋回應處理器](#system-generated-search-response-processors)

每個系統產生的處理器都會在固定的執行階段執行，也就是在相同類型的使用者定義處理器之前或之後執行。
{: .note}

### 系統產生的搜尋請求處理器

下表列出可用的系統產生搜尋請求處理器。

| 處理器名稱 | 處理器工廠名稱 | 執行階段 | 觸發條件 | 說明 |
| :--- | :--- | :--- | :--- | :--- |
| `mmr_over_sample` | `mmr_over_sample_factory` | 在所有使用者定義的請求處理器之後執行。 | 當搜尋請求在 `ext` 物件中包含 `mmr` 參數時觸發。請參閱[使用 MMR 重新排名的向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/vector-search-mmr/)。 | 調整 `knn` 或 `neural` 查詢的查詢大小與 `k` 值，以過度取樣候選結果，供最大邊際相關性 (MMR) 重新排名使用。 |
| `knn_default_excludes` | `knn_default_excludes_factory` | 在所有使用者定義的請求處理器之前執行。 | 每個搜尋請求都會觸發，但若請求已透過將 `_source` 設為 `true` 或 `false`，或將 `stored_fields` 設為 `_none_` 來指定傳回來源的方式，則不會觸發。僅適用於包含已啟用 `_source` 之 `knn_vector` 欄位的索引。請參閱[自動從搜尋結果中排除向量]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning-search/#automatically-exclude-vectors-from-search-results)。 | 將所有 `knn_vector` 欄位新增至 `_source.excludes`，使搜尋回應預設省略向量。已列於請求之 `_source.includes` 或 `_source.excludes` 中的欄位保持不變。 |

### 系統產生的搜尋回應處理器

下表列出可用的系統產生搜尋回應處理器。

| 處理器名稱 | 處理器工廠名稱 | 執行階段 | 觸發條件 | 說明 |
| :--- | :--- | :--- | :--- | :--- |
| `mmr_rerank` | `mmr_rerank_factory` | 在所有使用者定義的回應處理器之前執行。 | 當搜尋請求在 `ext` 物件中包含 `mmr` 參數時觸發。請參閱[使用 MMR 重新排名的向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/vector-search-mmr/)。 | 使用 MMR 對過度取樣的結果進行重新排名，並將結果縮減為原始查詢大小。 |
| `semantic-highlighter` | `semantic-highlighter` | 在所有使用者定義的回應處理器之後執行。 | 當搜尋請求包含 `type` 設為 `semantic` 的 `highlight` 物件，且在 `ext` 物件中包含 `semantic_highlighting_batch` 參數時觸發。請參閱[`semantic` 醒目提示器]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/highlight/#the-semantic-highlighter)。 | 為語意醒目提示執行批次推論處理。 |

## 限制

對於指定的搜尋請求，OpenSearch 針對每種處理器類型與執行階段，最多只會執行一個系統產生的處理器。由於請求處理器與回應處理器各自可在使用者定義處理器之前或之後執行，因此只要系統產生的處理器在類型或執行階段上有所不同，一個請求就可以包含多個系統產生的處理器。

## 相關文件

- [使用 MMR 重新排名的向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/specialized-operations/vector-search-mmr/)
- [自動從搜尋結果中排除向量]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning-search/#automatically-exclude-vectors-from-search-results)