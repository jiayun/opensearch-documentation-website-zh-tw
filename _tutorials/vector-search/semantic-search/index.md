---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "語意搜尋"
parent: Vector search
has_children: true
has_toc: false
nav_order: 50
redirect_from:
  - /vector-search/tutorials/semantic-search/
  - /tutorials/vector-search/semantic-search/
provider_api:
- heading: 使用 OpenAI 嵌入模型進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-openai/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>OpenAI 嵌入
  - <b>部署：</b>供應商 API
- heading: 使用 Cohere Embed 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-cohere/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Cohere Embed
  - <b>部署：</b>供應商 API
bedrock:
- heading: 使用 Amazon Bedrock Titan 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-bedrock-titan/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Titan
  - <b>部署：</b>Amazon Bedrock
- heading: 使用 Amazon Bedrock 上的 Cohere Embed 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-bedrock-cohere/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Cohere Embed
  - <b>部署：</b>Amazon Bedrock
- heading: 使用另一個帳戶中的 Amazon Bedrock Titan 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-bedrock-titan-other/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Titan
  - <b>部署：</b>Amazon Bedrock（位於與您的 Amazon OpenSearch Service 帳戶不同的帳戶中）
sagemaker:
- heading: 使用 Amazon SageMaker 中的模型進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-sagemaker/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>自訂
  - <b>部署：</b>Amazon SageMaker
cloudformation:
- heading: 使用 AWS CloudFormation 與 Amazon Bedrock 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-cfn-bedrock/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Titan + Cohere
  - <b>部署：</b>Amazon Bedrock + CloudFormation
- heading: 使用 AWS CloudFormation 與 Amazon SageMaker 進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-cfn-sagemaker/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>自訂
  - <b>部署：</b>Amazon SageMaker + CloudFormation
specialized:
- heading: 使用非對稱模型進行語意搜尋
  link: /tutorials/vector-search/semantic-search/semantic-search-asymmetric/
  list:
  - <b>平台：</b>OpenSearch
  - <b>模型：</b>Hugging Face Multilingual-E5-small
  - <b>部署：</b>本機叢集
- heading: 使用文字分塊進行語意搜尋
  link: /tutorials/vector-search/semantic-search/long-document/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Titan Text Embeddings
  - <b>部署：</b>Amazon Bedrock
multimodal:
- heading: 使用 ML 推論處理器進行多模態搜尋
  link: /tutorials/vector-search/semantic-search/multimodal-search-ml-inference/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Titan Multimodal Embeddings
  - <b>部署：</b>Amazon Bedrock
- heading: 使用 Amazon Nova Multimodal Embeddings 進行多模態搜尋
  link: /tutorials/vector-search/semantic-search/multimodal-search-nova/
  list:
  - <b>平台：</b>OpenSearch、Amazon OpenSearch Service
  - <b>模型：</b>Amazon Nova Multimodal Embeddings
  - <b>部署：</b>Amazon Bedrock

---
# 語意搜尋教學

了解如何在 OpenSearch 中使用嵌入模型實作語意搜尋，依據語意而非完全相符的關鍵字來比對查詢。

## 使用模型供應商 API

下列教學說明如何直接連線至模型供應商的 API 來產生嵌入。

{% include cards.html cards=page.provider_api %}

## 使用 Amazon Bedrock

下列教學說明如何使用託管於 Amazon Bedrock 上的模型來產生嵌入。

{% include cards.html cards=page.bedrock %}

## 使用 Amazon SageMaker

下列教學說明如何使用部署於 Amazon SageMaker 上的模型來產生嵌入。

{% include cards.html cards=page.sagemaker %}

## 使用 AWS CloudFormation 自動化設定

下列教學說明如何使用 AWS CloudFormation 範本，搭配託管於 Amazon Bedrock 或 Amazon SageMaker 上的模型來設定語意搜尋。

{% include cards.html cards=page.cloudformation %}

## 使用特殊模型與技術

下列教學說明如何使用非對稱嵌入模型，以及如何使用文字分塊搜尋長篇文件。

{% include cards.html cards=page.specialized %}

## 多模態搜尋

下列教學說明如何使用多模態嵌入模型搜尋文字與影像。

{% include cards.html cards=page.multimodal %}
