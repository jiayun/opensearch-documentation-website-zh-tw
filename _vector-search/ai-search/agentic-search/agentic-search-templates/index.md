---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "填寫搜尋範本"
parent: Agentic search
grand_parent: AI search
nav_order: 102
has_children: true
has_toc: false
redirect_from:
  - /vector-search/ai-search/agentic-search/agentic-search-templates/
---

<!-- vale off -->
# 填寫搜尋範本
**3.10 版推出**
{: .label .label-purple }
<!-- vale on -->

這是實驗性功能，不建議在生產環境中使用。若要了解此功能的進度更新，或想提供意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

預設情況下，代理式搜尋會要求大型語言模型 (LLM) 以查詢領域特定語言 (DSL) 撰寫完整查詢。使用代理式搜尋範本時，LLM 會填入您事先註冊的 [搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/) 的參數，然後 OpenSearch 會將儲存的 Mustache 範本轉譯成查詢。

## 填寫範本與將範本作為範例使用的比較

下表比較填寫搜尋範本與[將搜尋範本作為範例使用]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/search-templates/)。

| | 將搜尋範本作為範例使用 | 填寫搜尋範本 |
| :--- | :--- | :--- |
| 組態 | 在 `QueryPlanningTool` 的 `search_templates` 參數中列出已儲存的範本及其描述。 | 將每個已儲存的範本註冊為代理式搜尋範本。OpenSearch 會從範本推導參數結構描述。 |
| LLM 輸入 | 提示中作為範例的範本 | 參數結構描述與問題 |
| LLM 輸出 | 完整的查詢 DSL | 僅參數值 |
| 查詢建構 | LLM 會撰寫查詢，並且可以遵循、變更或忽略範本。 | OpenSearch 會使用參數值轉譯已儲存的範本。 |
| 查詢結構 | 不保證 | 一律為範本結構 |
| 值驗證 | 無 | OpenSearch 會依據參數結構描述中的類型與允許值檢查每個值。 |
| 輸出大小 | 完整查詢，約 300 個詞元 | 少數幾個值，約 5--30 個詞元 |
| 沒有適合的範本時 | LLM 會在沒有範本的情況下撰寫查詢。 | LLM 會拒絕填寫範本，且請求會回復為由 LLM 撰寫的查詢。 |

## 選擇填寫範本的方法

您可以使用下列其中一種方式填寫範本：

- [在 OpenSearch 中]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/opensearch/)：註冊使用 [`SearchTemplateFillTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/) 的流程代理程式 (flow agent)。LLM 呼叫與轉譯會在叢集中執行。
- [在 OpenSearch Agent Server 中]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/agent-server/)：使用會呼叫 [OpenSearch Agent Server](https://github.com/opensearch-project/opensearch-agent-server) 之 `agentic_search` 代理程式的 `ConnectorTool` 來註冊流程代理程式。代理程式伺服器會呼叫自己的 LLM，並使用叢集的 [Render Template API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/render-template/) 轉譯範本。

兩種方法都使用相同的已註冊範本與相同的搜尋管線。無論選擇哪一種方法，請先完成下列步驟，然後前往您所選方法的頁面繼續操作。

啟用多租用戶時不支援代理式搜尋範本。
{: .note}

## 先決條件

若要啟用代理式搜尋範本 API 與 `SearchTemplateFillTool`，請更新下列叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.agentic_search_template_enabled": true
  }
}
```
{% include copy-curl.html %}

## 步驟 1：建立索引

為產品資料建立索引：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "title": { "type": "text" },
      "category": { "type": "keyword" },
      "price": { "type": "float" }
    }
  }
}
```
{% include copy-curl.html %}

將範例產品匯入索引：

```json
POST /_bulk
{ "index": { "_index": "products", "_id": "1" } }
{ "title": "leather dress shoes", "category": "footwear", "price": 210.0 }
{ "index": { "_index": "products", "_id": "2" } }
{ "title": "trail running shoes", "category": "footwear", "price": 120.0 }
{ "index": { "_index": "products", "_id": "3" } }
{ "title": "canvas shoes", "category": "footwear", "price": 45.0 }
{ "index": { "_index": "products", "_id": "4" } }
{ "title": "wool hiking socks", "category": "apparel", "price": 18.0 }
```
{% include copy-curl.html %}

## 步驟 2：儲存搜尋範本

將查詢結構儲存為 Mustache 搜尋範本。將每個選用子句寫成 Mustache 區段 (`{% raw %}{{#param}}...{{/param}}{% endraw %}`)，以便 LLM 省略該參數時查詢仍然有效。下列範本需要 `query_text` 與 `size`，並加入選用的 `category` 篩選條件與選用的遞減排序：

```json
PUT _scripts/product_search
{
  "script": {
    "lang": "mustache",
    "source": "{% raw %}{\"query\":{\"bool\":{\"must\":[{\"match\":{\"title\":\"{{query_text}}\"}}],\"filter\":[{{#category}}{\"term\":{\"category\":\"{{category}}\"}}{{/category}}]}},{{#sort_by}}\"sort\":[{\"{{sort_by}}\":\"desc\"}],{{/sort_by}}\"size\":{{size}}}{% endraw %}"
  }
}
```
{% include copy-curl.html %}

## 步驟 3：為代理式搜尋註冊範本

將已儲存的範本註冊為代理式搜尋範本。指定它搜尋的索引，並描述它搜尋的內容：

```json
POST _plugins/_ml/agentic_search_templates
{
  "template_id": "product_search",
  "index": "products",
  "description": "Product search by title with an optional category filter and an optional descending sort"
}
```
{% include copy-curl.html %}

回應包含範本 ID 與註冊狀態：

```json
{
  "template_id": "product_search",
  "status": "created"
}
```

註冊期間，OpenSearch 會讀取已儲存的範本與索引對應、推導參數結構描述，並驗證範本在填入所有參數時，以及僅填入必要參數時，都能轉譯為有效的 JSON。若範本未通過此驗證，OpenSearch 會拒絕該範本。如需參數結構描述的詳細資訊，請參閱 [Register Agentic Search Template API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/)。

OpenSearch 會從索引對應中可排序的欄位推導 `sort_by` 的允許值，因此 LLM 可以依 `category` 或 `price` 排序。`title` 欄位是 `text` 欄位，無法用於排序，因此未列出。若要檢視推導出的結構描述，請使用 [Get Agentic Search Template API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/get-agentic-search-template/)。若只允許依 price 排序，請使用 [Update Agentic Search Template API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/update-agentic-search-template/) 縮小 `sort_by` 列舉：

```json
PUT _plugins/_ml/agentic_search_templates/product_search
{
  "param_schema": {
    "sort_by": {
      "enum": ["price"]
    }
  }
}
```
{% include copy-curl.html %}

## 步驟 4：填寫已註冊的範本

若要填寫已註冊的範本，請選擇下列其中一個選項：

- [在 OpenSearch 中填寫範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/opensearch/)
- [在代理程式伺服器中填寫範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/agent-server/)

## 管理代理式搜尋範本

若要註冊、取得、列出、更新或刪除代理式搜尋範本，請參閱 [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)。

## 相關文件

- [Search Template Fill 工具]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/)
- [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)
- [將搜尋範本作為範例使用]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/search-templates/)
- [使用流程代理程式進行代理式搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/flow-agent/)
- [搜尋範本]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search-template/index/)
