---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "代理式 AI"
parent: Generative AI
has_children: true
has_toc: false
nav_order: 20
redirect_from:
  - /tutorials/gen-ai/agents/
flows:
- heading: 建立流程代理程式 (flow agent)
  link: /ml-commons-plugin/agents-tools/agents-tools-tutorial/
  description: 了解如何建立用於 RAG 的流程代理程式
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Anthropic Claude
  - <b>部署：</b>Amazon Bedrock
- heading: 建立規劃-執行-反思代理程式
  link: /tutorials/gen-ai/agents/build-plan-execute-reflect-agent/
  description: 了解如何建立功能強大的<i>規劃-執行-反思</i>代理程式，以解決複雜問題
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Anthropic Claude Sonnet 4.6
  - <b>部署：</b>Amazon Bedrock
- heading: 搭配 Strands Agents 使用代理記憶 (agentic memory)
  link: /tutorials/gen-ai/agents/agentic-memory-strands/
  description: 了解如何使用 OpenSearch 代理記憶，為 Strands Agents 代理程式提供長期記憶
  list:
  - <b>平台：</b>OpenSearch、Strands Agents
  - <b>模型：</b>Anthropic Claude Sonnet 4.6、Amazon Titan Text Embeddings V2
  - <b>部署：</b>Amazon Bedrock
---

# 代理式 AI 教學

了解如何建立使用 OpenSearch 作為知識庫與工具提供者的 AI 代理程式，以實現自主的查詢規劃、資料擷取與回應產生。

{% include cards.html cards=page.flows variant="spaced" %}