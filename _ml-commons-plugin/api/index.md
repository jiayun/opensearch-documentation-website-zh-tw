---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "ML API"
nav_order: 110
has_children: true
has_toc: false
redirect_from:
  - /ml-commons-plugin/api/
  - /ml-commons-plugin/api/train-predict/
---

# ML API 

OpenSearch 支援用於模型、代理程式、對話式搜尋與監視的機器學習 (ML) API。

## 模型

下列 API 管理模型與連接器：

- [模型 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/index/)
- [模型群組 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-group-apis/index/)
- [連接器 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/connector-apis/index/)
- [控制器 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/controller-apis/index/)

## 代理程式與工具

下列 API 管理代理程式，以及代理程式使用的記憶、脈絡、範本與工具：

- [代理程式 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agent-apis/index/)
- [代理記憶 (agentic memory) API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-memory-apis/)
- [代理式搜尋範本 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/agentic-search-template-apis/index/)
- [脈絡管理 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/context-management-apis/index/)
- [執行工具 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/execute-tool/)
- [MCP 伺服器 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/mcp-server-apis/)
- [MCP 用戶端 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/mcp-client-apis/)

## 對話式搜尋

[記憶 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/memory-apis/index/) 會儲存 [對話式搜尋]({{site.url}}{{site.baseurl}}/search-plugins/conversational-search/) 的對話歷程。

## 工作與監視

下列 API 會追蹤 ML 工作，並回報模型與叢集狀態：

- [ML 工作 API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/index/)
- [Profile API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/profile/)
- [Stats API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/stats/)
