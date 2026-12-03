---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "LLM 框架整合"
nav_order: 75
---

# LLM 框架整合

數個熱門的大型語言模型（LLM）框架可與 OpenSearch 整合，並將 OpenSearch 作為向量儲存庫，讓您打造可供正式環境使用的生成式 AI 應用程式。這些框架提供運用 LLM 的高階抽象與工具，而其 OpenSearch 整合可讓您使用 OpenSearch 進行高效率的向量儲存、擷取與相似度搜尋：

- LangChain 
    - [語意快取](https://github.com/langchain-ai/langchain-community/blob/main/libs/community/langchain_community/cache.py)
    - [向量儲存庫支援](https://pypi.org/project/langchain-opensearch/)
 
- LlamaIndex
    - [向量儲存庫支援](https://developers.llamaindex.ai/python/framework-api-reference/storage/vector_store/opensearch/)
 
- FlowiseAI: 
    - [向量儲存庫支援](https://docs.flowiseai.com/integrations/langchain/vector-stores/opensearch)
 
- Langflow: 
    - [向量儲存庫支援](https://docs.langflow.org/components-vector-stores)
 
- Haystack:  
    - [向量儲存庫支援](https://haystack.deepset.ai/integrations/opensearch-document-store)