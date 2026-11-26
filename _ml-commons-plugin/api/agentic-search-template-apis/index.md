---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "代理搜尋範本 API"
parent: ML APIs
has_children: true
has_toc: false
nav_order: 80
redirect_from:
  - /ml-commons-plugin/api/agentic-search-template-apis/
---

# 代理搜尋範本 API
**於 3.10 版新增**
{: .label .label-purple }

這是一項實驗性功能，不建議在正式環境中使用。如需此功能進度的最新資訊或想要提供意見反應，請參閱相關的 [GitHub 議題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

代理搜尋範本 API 會註冊已儲存的搜尋範本，讓代理搜尋能夠由大型語言模型（LLM）填入其參數，而不必撰寫完整查詢。如需概觀與完整範例，請參閱[填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)。

OpenSearch 支援下列代理搜尋範本 API：

- [註冊代理搜尋範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/register-agentic-search-template/)
- [取得代理搜尋範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/get-agentic-search-template/)
- [列出代理搜尋範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/list-agentic-search-templates/)
- [更新代理搜尋範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/update-agentic-search-template/)
- [刪除代理搜尋範本]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/delete-agentic-search-template/)

啟用多租用戶功能時，不支援代理搜尋範本。
{: .note}

## 啟用代理搜尋範本 API

若要啟用代理搜尋範本 API 與 `SearchTemplateFillTool`，請更新下列叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.agentic_search_template_enabled": true
  }
}
```
{% include copy-curl.html %}

如需啟用實驗性功能的詳細資訊，請參閱[實驗性功能旗標]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/experimental/)。
