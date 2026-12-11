---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "聊天機器人"
parent: Generative AI
has_children: true
has_toc: false
nav_order: 30
redirect_from:
  - /vector-search/tutorials/chatbots/
  - /tutorials/gen-ai/chatbots/
chatbots:
- heading: RAG 聊天機器人
  link: /tutorials/gen-ai/chatbots/rag-chatbot/
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Anthropic Claude
  - <b>部署：</b>Amazon Bedrock
- heading: 使用對話式流程代理程式 (conversational flow agent) 進行 RAG
  link: /tutorials/gen-ai/chatbots/rag-conversational-agent/
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Anthropic Claude
  - <b>部署：</b>Amazon Bedrock
- heading: 建置您自己的聊天機器人
  link: /tutorials/gen-ai/chatbots/build-chatbot/
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Anthropic Claude
  - <b>部署：</b>Amazon Bedrock
---

# 教學：建置聊天機器人

了解如何建置對話式聊天機器人，使用 OpenSearch 代理程式擷取相關文件，並產生能感知脈絡的回應。

{% include cards.html cards=page.chatbots variant="spaced" %}  
  