---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "在 OpenSearch 中填入範本"
parent: Filling search templates
grand_parent: Agentic search
great_grand_parent: AI search
nav_order: 10
---

<!-- vale off -->
# 在 OpenSearch 中填入範本
**於 3.10 版推出**
{: .label .label-purple }
<!-- vale on -->

這是實驗性功能，不建議在正式環境中使用。若要了解功能進度更新，或想提供意見回饋，請參閱相關的 [GitHub 問題](https://github.com/opensearch-project/opensearch-agent-server/issues/150)。
{: .warning}

若要在 OpenSearch 中填入範本，請註冊使用 `SearchTemplateFillTool` 的流程代理程式 (flow agent)，並在搜尋管線中使用它。

## 先決條件

開始之前，請啟用代理式搜尋範本，然後依照 [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/) 的說明儲存並註冊搜尋範本。

## 步驟 1：註冊模型

為 `SearchTemplateFillTool` 註冊遠端模型。此工具會強制模型在工具呼叫中傳回範本參數，因此連接器的 `request_body` 必須包含 `${parameters.tool_configs:-}`、`${parameters.system_prompt}`，以及 `${parameters.user_prompt}` 或 `${parameters.prompt}` 其中之一。[模型組態]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agent-customization/#model-configuration) 中的連接器符合這些要求。

## 步驟 2：註冊流程代理程式

註冊使用 `SearchTemplateFillTool` 的流程代理程式。在工具的 `parameters` 中指定模型及其 `_llm_interface`，並在工具的 `config` 內的 `template_ids` 中，列出代理程式可以填入的範本：

```json
POST /_plugins/_ml/agents/_register
{
  "name": "template-fill-agent",
  "type": "flow",
  "tools": [
    {
      "type": "SearchTemplateFillTool",
      "parameters": {
        "model_id": "<model_id>",
        "_llm_interface": "bedrock/converse/claude",
        "response_filter": "$.output.message.content[0].text"
      },
      "config": {
        "template_ids": "[\"product_search\"]"
      }
    }
  ]
}
```
{% include copy-curl.html %}

`response_filter` 參數僅在工具改回自行撰寫完整查詢時使用。若要查看所有參數，請參閱 [`SearchTemplateFillTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/)。

若要測試代理程式，請直接執行它：

```json
POST /_plugins/_ml/agents/<agent_id>/_execute
{
  "parameters": {
    "question": "the 2 most expensive footwear shoes",
    "index_name": "products"
  }
}
```
{% include copy-curl.html %}

回應包含已呈現的查詢。LLM 輸出在不同次執行之間可能有所差異。在此範例中，LLM 填入了 `query_text`、`sort_by` 與 `size`。它省略了選用的 `category` 參數，並在 `query_text` 中包含 `footwear`，因此查詢沒有類別篩選條件：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "response",
          "result": "{\"query\":{\"bool\":{\"must\":[{\"match\":{\"title\":\"footwear shoes\"}}],\"filter\":[]}},\"sort\":[{\"price\":\"desc\"}],\"size\":2}"
        }
      ]
    }
  ]
}
```

## 步驟 3：建立搜尋管線

建立包含 [`agentic_query_translator`]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/agentic-query-translator-processor/) 請求處理器的搜尋管線，由該處理器呼叫流程代理程式：

```json
PUT _search/pipeline/template_fill_pipeline
{
  "request_processors": [
    {
      "agentic_query_translator": {
        "agent_id": "<agent_id>"
      }
    }
  ]
}
```
{% include copy-curl.html %}

## 步驟 4：執行代理式搜尋

使用 [`agentic` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/agentic/) 搜尋索引：

```json
POST /products/_search?search_pipeline=template_fill_pipeline
{
  "query": {
    "agentic": {
      "query_text": "the 2 most expensive footwear shoes"
    }
  }
}
```
{% include copy-curl.html %}

回應包含價格最高的兩項相符產品，並依價格排序：

```json
{
  "timed_out": false,
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": null,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": null,
        "_source": {
          "title": "leather dress shoes",
          "category": "footwear",
          "price": 210.0
        },
        "sort": [210.0]
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": null,
        "_source": {
          "title": "trail running shoes",
          "category": "footwear",
          "price": 120.0
        },
        "sort": [120.0]
      }
    ]
  }
}
```

## 使用多個範本

您可以在 `template_ids` 中列出多個範本。當所搜尋的索引有多個可用範本時，單一次 LLM 呼叫會選擇一個範本並填入其參數。此工具最多提供前八個可用範本。LLM 會依據範本的 `description` 選擇範本，因此請在註冊每個範本時提供描述。

例如，儲存第二個用於產品名稱模糊比對的範本：

```json
PUT _scripts/similar_search
{
  "script": {
    "lang": "mustache",
    "source": "{% raw %}{\"query\":{\"match\":{\"title\":{\"query\":\"{{query_text}}\",\"fuzziness\":\"AUTO\"}}},\"size\":10}{% endraw %}"
  }
}
```
{% include copy-curl.html %}

為代理式搜尋註冊範本：

```json
POST _plugins/_ml/agentic_search_templates
{
  "template_id": "similar_search",
  "index": "products",
  "description": "Fuzzy search for products similar to a name"
}
```
{% include copy-curl.html %}

接著在工具的 `config` 中設定 `"template_ids": "[\"product_search\",\"similar_search\"]"`。對於類似 `products similar to trail runers` 的問題，LLM 可以選擇 `similar_search`，對產品標題執行模糊比對。其 size 固定為 10。

## 改回由 LLM 撰寫查詢

`SearchTemplateFillTool` 會在下列情況使用 [`QueryPlanningTool`]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/query-planning-tool/)，以相同的模型與參數撰寫完整查詢：

- `template_ids` 中沒有可用於所搜尋索引的範本。
- LLM 拒絕，因為沒有範本能夠表達該問題，例如問題需要彙總時。
- LLM 回應不含工具呼叫、值不符合參數結構描述，或所選範本不是候選項目。
- 範本無法呈現為單一 JSON 物件。

若讀取已註冊的範本或 LLM 呼叫本身失敗（例如因為節流或連接器無法連線），工具會傳回錯誤，而不會改回後備做法。若使用者無法讀取範本儲存的指令碼，工具會略過該範本，這可能導致沒有可用範本。若要停用後備做法，使工具在前述情況傳回錯誤，請在工具的 `config` 中設定 `"fallback_enabled": "false"`。

## 相關文件

- [填入搜尋範本]({{site.url}}{{site.baseurl}}/vector-search/ai-search/agentic-search/agentic-search-templates/index/)
- [Search Template Fill 工具]({{site.url}}{{site.baseurl}}/ml-commons-plugin/agents-tools/tools/search-template-fill-tool/)
- [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)
