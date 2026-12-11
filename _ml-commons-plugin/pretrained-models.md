---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "預先訓練模型"
parent: Using ML models within OpenSearch
grand_parent: Integrating ML models
nav_order: 10
---

# OpenSearch 提供的預先訓練模型
**2.9 版引入**
{: .label .label-purple }

OpenSearch 提供多種開放原始碼的預先訓練模型，可協助處理各種機器學習 (ML) 搜尋與分析使用案例。您可以將任何支援的模型上傳至 OpenSearch 叢集並在本機使用。

## 支援的預先訓練模型

OpenSearch 支援下列模型，並依類型分類。Sentence transformer 模型取自 [Hugging Face](https://huggingface.co/)。密集嵌入模型與稀疏編碼模型由 OpenSearch 訓練。相同類型的模型具有類似的使用案例，但每個模型的大小不同，且效能會因您的叢集設定而異。如需部分預先訓練模型的效能比較，請參閱 [SBERT 文件](https://www.sbert.net/docs/sentence_transformer/pretrained_models.html#original-models)。

不支援在 CentOS 7 作業系統上執行本機模型。此外，部分本機模型無法在所有硬體與作業系統上執行。
{: .important}

### Sentence transformer

Sentence transformer 模型會將句子與段落對應至密集向量空間。向量維度的數量取決於模型。您可以將這些模型用於分群或語意搜尋等使用案例。

下表列出 sentence transformer 模型，以及可用於下載這些模型的成品連結。請注意，您必須在模型名稱前加上 `huggingface/` 前置詞，如 **模型名稱** 欄所示。

每個文字嵌入模型都有可接受的詞元數量上限，此上限設定於模型的斷詞器組態中。例如，`all-MiniLM-L6-v2` 最多可接受 128 個詞元。支援自動截斷的模型會截斷較長的文字，而被截斷的內容不會呈現在嵌入中。如果文件的相關內容遭到截斷，該文件可能不會出現在搜尋結果中。為避免此問題，請在產生嵌入之前，將較長的文件分割成較小的區塊。如需更多資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/text-chunking/)。
{: .warning}

| 模型名稱 | 版本 | 向量維度 | 自動截斷 | TorchScript 成品 | ONNX 成品 |
|:---|:---|:---|:---|:---|:---|
| `huggingface/sentence-transformers/all-distilroberta-v1` | 1.0.2 | 768 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-distilroberta-v1/1.0.2/torch_script/sentence-transformers_all-distilroberta-v1-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-distilroberta-v1/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-distilroberta-v1/1.0.2/onnx/sentence-transformers_all-distilroberta-v1-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-distilroberta-v1/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/all-MiniLM-L6-v2` | 1.0.2 | 384 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.2/torch_script/sentence-transformers_all-MiniLM-L6-v2-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.2/onnx/sentence-transformers_all-MiniLM-L6-v2-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L6-v2/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/all-MiniLM-L12-v2` | 1.0.2 | 384 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L12-v2/1.0.2/torch_script/sentence-transformers_all-MiniLM-L12-v2-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L12-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L12-v2/1.0.2/onnx/sentence-transformers_all-MiniLM-L12-v2-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-MiniLM-L12-v2/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/all-mpnet-base-v2` | 1.0.2 | 768 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-mpnet-base-v2/1.0.2/torch_script/sentence-transformers_all-mpnet-base-v2-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-mpnet-base-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-mpnet-base-v2/1.0.2/onnx/sentence-transformers_all-mpnet-base-v2-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/all-mpnet-base-v2/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/msmarco-distilbert-base-tas-b` | 1.0.3 | 768 維密集向量空間。已針對語意搜尋最佳化。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/msmarco-distilbert-base-tas-b/1.0.3/torch_script/sentence-transformers_msmarco-distilbert-base-tas-b-1.0.3-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/msmarco-distilbert-base-tas-b/1.0.3/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/msmarco-distilbert-base-tas-b/1.0.3/onnx/sentence-transformers_msmarco-distilbert-base-tas-b-1.0.3-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/msmarco-distilbert-base-tas-b/1.0.3/onnx/config.json) |
| `huggingface/sentence-transformers/multi-qa-MiniLM-L6-cos-v1` | 1.0.2 | 384 維密集向量空間。專為語意搜尋設計，並以 2.15 億組問答配對進行訓練。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-MiniLM-L6-cos-v1/1.0.2/torch_script/sentence-transformers_multi-qa-MiniLM-L6-cos-v1-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-MiniLM-L6-cos-v1/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-MiniLM-L6-cos-v1/1.0.2/onnx/sentence-transformers_multi-qa-MiniLM-L6-cos-v1-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-MiniLM-L6-cos-v1/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/multi-qa-mpnet-base-dot-v1` | 1.0.2 | 768 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-mpnet-base-dot-v1/1.0.2/torch_script/sentence-transformers_multi-qa-mpnet-base-dot-v1-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-mpnet-base-dot-v1/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-mpnet-base-dot-v1/1.0.2/onnx/sentence-transformers_multi-qa-mpnet-base-dot-v1-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/multi-qa-mpnet-base-dot-v1/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/paraphrase-MiniLM-L3-v2` | 1.0.2 | 384 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-MiniLM-L3-v2/1.0.2/torch_script/sentence-transformers_paraphrase-MiniLM-L3-v2-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-MiniLM-L3-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-MiniLM-L3-v2/1.0.2/onnx/sentence-transformers_paraphrase-MiniLM-L3-v2-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-MiniLM-L3-v2/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 1.0.2 | 384 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/1.0.2/torch_script/sentence-transformers_paraphrase-multilingual-MiniLM-L12-v2-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/1.0.2/onnx/sentence-transformers_paraphrase-multilingual-MiniLM-L12-v2-1.0.2-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/1.0.2/onnx/config.json) |
| `huggingface/sentence-transformers/paraphrase-mpnet-base-v2` | 1.0.1 | 768 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-mpnet-base-v2/1.0.1/torch_script/sentence-transformers_paraphrase-mpnet-base-v2-1.0.1-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-mpnet-base-v2/1.0.1/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-mpnet-base-v2/1.0.1/onnx/sentence-transformers_paraphrase-mpnet-base-v2-1.0.1-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/paraphrase-mpnet-base-v2/1.0.1/onnx/config.json) |
| `huggingface/sentence-transformers/distiluse-base-multilingual-cased-v1` | 1.0.2 | 512 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/distiluse-base-multilingual-cased-v1/1.0.2/torch_script/sentence-transformers_distiluse-base-multilingual-cased-v1-1.0.2-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/sentence-transformers/distiluse-base-multilingual-cased-v1/1.0.2/torch_script/config.json) | 不提供 |

### 密集嵌入模型

OpenSearch 提供 `amazon/neural-embed/opensearch-neural-embed-v1` 密集嵌入模型，可將文字轉換為密集向量以用於語意搜尋。此模型為非對稱模型，因此會以不同方式嵌入查詢與文件。模型組態包含一個 `query_prefix` 指示，OpenSearch 會自動將其加入查詢文字。當您在[文字嵌入處理器]({{site.url}}{{site.baseurl}}/ingest-pipelines/processors/text-embedding/)和 [`neural` 查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/neural/)中使用此模型時，OpenSearch 只會將前綴加入查詢，因此不需要額外的組態。當您直接呼叫 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 時，必須將 `content_type` 參數設定為 `query` 或 `passage`。如需詳細資訊，請參閱[文字嵌入模型](#text-embedding-model)和[使用非對稱嵌入模型進行語意搜尋]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-search/semantic-search-asymmetric/)。

此模型會截斷超過 512 個詞元的文字。為避免遺失內容，請在產生嵌入之前，先將長文件分割成較小的區塊。如需詳細資訊，請參閱[文字分塊]({{site.url}}{{site.baseurl}}/vector-search/ingesting-data/text-chunking/)。

此模型大小約為 2.4 GB，比 sentence transformer 模型更大，因此註冊需要數分鐘，而部署時每個 ML 節點約需要 3 GB 的記憶體。此模型的 ONNX 版本需要 OpenSearch 3.6 或更新版本。
{: .note}

下表列出支援的密集嵌入模型，以及可用來下載該模型的成品連結。

| 模型名稱 | 版本 | 向量維度 | 自動截斷 | TorchScript 成品 | ONNX 成品 | 說明 |
|:---|:---|:---|:---|:---|:---|:---|
| `amazon/neural-embed/opensearch-neural-embed-v1` | 1.0.0 | 2,048 維密集向量空間。 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-embed/opensearch-neural-embed-v1/1.0.0/torch_script/neural-embed_opensearch-neural-embed-v1-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-embed/opensearch-neural-embed-v1/1.0.0/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-embed/opensearch-neural-embed-v1/1.0.0/onnx/neural-embed_opensearch-neural-embed-v1-1.0.0-onnx.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-embed/opensearch-neural-embed-v1/1.0.0/onnx/config.json) | 具有 5.98 億個參數的英文密集嵌入模型。嵌入已經過 L2 正規化，因此請使用 `cosinesimil` 空間類型。若要使用 Sentence Transformers 程式庫試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-embed-v1)。 |

### 稀疏編碼模型
**於 2.11 版推出**
{: .label .label-purple }

稀疏編碼模型會將文字轉換為稀疏向量，並將該向量轉換為 `<token: weight>` 配對清單，表示文字項目及其在稀疏向量中對應的權重。您可以將這些模型用於分群或神經稀疏搜尋等使用案例。

為獲得最佳效能，建議使用下列組合：

- 在匯入與搜尋期間皆使用 `amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill` 模型。
- 在匯入期間使用 `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte` 模型，並在搜尋期間使用
`amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1` 斷詞器。

`amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill` 和 `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte` 皆以 0.1 的最大值比率進行修剪，在檢索效能與索引大小之間取得更好的平衡。

如需上述執行神經稀疏搜尋選項的詳細資訊，請參閱[自動產生稀疏向量嵌入]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-with-pipelines/)。

下表提供稀疏編碼模型清單，以及可用來下載這些模型的成品連結。

| 模型名稱 | 版本 | 自動截斷 | TorchScript 成品 | 說明 |
|:---|:---|:---|:---|:---|
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-v1` | 1.0.1 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-v1/1.0.1/torch_script/neural-sparse_opensearch-neural-sparse-encoding-v1-1.0.1-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-v1/1.0.1/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v1)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-v2-distill-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-v2-distill/1.0.0/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-v2-distill)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v1` | 1.0.1 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v1/1.0.1/torch_script/neural-sparse_opensearch-neural-sparse-encoding-doc-v1-1.0.1-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v1/1.0.1/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v1)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-distill` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-distill/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-doc-v2-distill-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-distill/1.0.0/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-distill)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-mini` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-mini/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-doc-v2-mini-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v2-mini/1.0.0/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v2-mini)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-doc-v3-distill-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-distill/1.0.0/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-doc-v3-gte-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-doc-v3-gte/1.0.0/torch_script/config.json) | 神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-gte)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-encoding-multilingual-v1` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-multilingual-v1/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-encoding-multilingual-v1-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-encoding-multilingual-v1/1.0.0/torch_script/config.json) | 多語言神經稀疏編碼模型。此模型會將文字轉換為稀疏向量，找出向量中非零元素的索引，再將向量轉換為 `<entry, weight>` 配對，其中每個項目對應一個非零元素索引。若要使用 transformers 和 PyTorch API 試用此模型，請參閱 [Hugging Face 文件](https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-multilingual-v1)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1` | 1.0.1 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1/1.0.1/torch_script/neural-sparse_opensearch-neural-sparse-tokenizer-v1-1.0.1-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-tokenizer-v1/1.0.1/torch_script/config.json) | 神經稀疏斷詞器。此斷詞器會將文字分割為詞元，並為每個詞元指派預先定義的權重，也就是該詞元的逆文件頻率（IDF）。若未提供 IDF 檔案，權重預設為 1。如需詳細資訊，請參閱[準備模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/custom-local-models/#preparing-a-model)。 |
| `amazon/neural-sparse/opensearch-neural-sparse-tokenizer-multilingual-v1` | 1.0.0 | 是 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-tokenizer-multilingual-v1/1.0.0/torch_script/neural-sparse_opensearch-neural-sparse-tokenizer-multilingual-v1-1.0.0-torch_script.zip)<br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/neural-sparse/opensearch-neural-sparse-tokenizer-multilingual-v1/1.0.0/torch_script/config.json) | 多語言神經稀疏斷詞器。此斷詞器會將文字分割為詞元，並為每個詞元指派預先定義的權重，也就是該詞元的逆文件頻率（IDF）。若未提供 IDF 檔案，權重預設為 1。如需詳細資訊，請參閱[準備模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/custom-local-models/#preparing-a-model)。 |

### 交叉編碼器模型
**2.12 版推出**
{: .label .label-purple }

交叉編碼器 (cross-encoder) 模型支援查詢重新排名。

下表列出交叉編碼器模型，以及可用來下載這些模型的成品連結。請注意，您必須在模型名稱前加上 `huggingface/cross-encoders/` 前置詞，如 **Model name** 欄所示。

| 模型名稱 | 版本 | TorchScript 成品 | ONNX 成品 |
|:---|:---|:---|:---|
| `huggingface/cross-encoders/ms-marco-MiniLM-L-6-v2` | 1.0.2 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-6-v2/1.0.2/torch_script/cross-encoders_ms-marco-MiniLM-L-6-v2-1.0.2-torch_script.zip) <br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-6-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-6-v2/1.0.2/onnx/cross-encoders_ms-marco-MiniLM-L-6-v2-1.0.2-onnx.zip) <br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-6-v2/1.0.2/onnx/config.json) |
| `huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2` | 1.0.2 | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2/1.0.2/torch_script/cross-encoders_ms-marco-MiniLM-L-12-v2-1.0.2-torch_script.zip) <br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2/1.0.2/torch_script/config.json) | - [model_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2/1.0.2/onnx/cross-encoders_ms-marco-MiniLM-L-12-v2-1.0.2-onnx.zip) <br>- [config_url](https://artifacts.opensearch.org/models/ml-models/huggingface/cross-encoders/ms-marco-MiniLM-L-12-v2/1.0.2/onnx/config.json) |

### 語意句子醒目提示模型
**3.0 版推出**
{: .label .label-purple }

語意句子醒目提示模型專為搭配 [`semantic` 醒目提示器]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/highlight/#the-semantic-highlighter) 使用而設計。這些模型會分析文件文字，並找出與搜尋查詢在語意上最相關的句子。

如需搭配語意醒目提示器使用這些模型的教學，請參閱[使用語意醒目提示]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-highlighting-tutorial/)。

下表列出語意句子醒目提示模型，以及可用來下載這些模型的成品連結。請注意，您必須在模型名稱前加上 `amazon/` 前置詞，如 **Model name** 欄所示。

| 模型名稱 | 版本 | TorchScript 成品 | 說明 |
|:---|:---|:---|:---|
| `amazon/sentence-highlighting/opensearch-semantic-highlighter-v1` | 1.0.0 | - [model_url](https://artifacts.opensearch.org/models/ml-models/amazon/sentence-highlighting/opensearch-semantic-highlighter-v1/1.0.0/torch_script/sentence-highlighting_opensearch-semantic-highlighter-v1-1.0.0-torch_script.zip) <br>- [config_url](https://artifacts.opensearch.org/models/ml-models/amazon/sentence-highlighting/opensearch-semantic-highlighter-v1/1.0.0/torch_script/config.json) | 經過最佳化的模型，用於找出要醒目提示且語意相關的句子。 |


## 先決條件

在具有專用 ML 節點的叢集上，請將 `plugins.ml_commons.only_run_on_ml_node` 設為 `true` 以提升效能。如需詳細資訊，請參閱 [ML Commons 叢集設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/)。

本範例使用不含專用 ML 節點的簡單設定，並允許在非 ML 節點上執行模型。為確保此基本本機設定能正常運作，請指定下列叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "plugins.ml_commons.only_run_on_ml_node": "false",
    "plugins.ml_commons.model_access_control_enabled": "true",
    "plugins.ml_commons.native_memory_threshold": "99"
  }
}
```
{% include copy-curl.html %}

## 步驟 1：註冊模型群組

若要註冊模型，您有下列選項：

- 您可以使用 `model_group_id` 將模型版本註冊至現有的模型群組。
- 如果您不使用 `model_group_id`，ML Commons 會建立模型並搭配新的模型群組。

若要註冊模型群組，請傳送下列請求：

```json
POST /_plugins/_ml/model_groups/_register
{
  "name": "local_model_group",
  "description": "A model group for local models"
}
```
{% include copy-curl.html %}

回應中包含模型群組 ID，您將使用此 ID 將模型註冊至此模型群組：

```json
{
 "model_group_id": "wlcnb4kBJ1eYAeTMHlV6",
 "status": "CREATED"
}
```

若要深入了解模型群組，請參閱[模型存取控制]({{site.url}}{{site.baseurl}}/ml-commons-plugin/model-access-control/)。

## 步驟 2：註冊 OpenSearch 提供的本機模型

若要將 OpenSearch 提供的模型註冊至步驟 1 建立的模型群組，請在下列請求中提供步驟 1 取得的模型群組 ID。

由於預先訓練模型來自 ML Commons 模型儲存庫，您只需在註冊 API 請求中提供 `name`、`version`、`model_group_id` 和 `model_format`。若為語意句子醒目提示模型，還需將 `function_name` 設為 `QUESTION_ANSWERING`。下列請求會註冊一個文字嵌入模型：

```json
POST /_plugins/_ml/models/_register
{
  "name": "huggingface/sentence-transformers/msmarco-distilbert-base-tas-b",
  "version": "1.0.3",
  "model_group_id": "wlcnb4kBJ1eYAeTMHlV6",
  "model_format": "TORCH_SCRIPT"
}
```
{% include copy-curl.html %}

OpenSearch 會傳回註冊作業的任務 ID：

```json
{
  "task_id": "cVeMb4kBJ1eYAeTMFFgj",
  "status": "CREATED"
}
```

若要檢查作業狀態，請將任務 ID 提供給 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/)：

```json
GET /_plugins/_ml/tasks/cVeMb4kBJ1eYAeTMFFgj
```
{% include copy-curl.html %}

作業完成後，狀態會變更為 `COMPLETED`：

```json
{
  "model_id": "cleMb4kBJ1eYAeTMFFg4",
  "task_type": "REGISTER_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": [
    "XPcXLV7RQoi5m8NI_jEOVQ"
  ],
  "create_time": 1689793598499,
  "last_update_time": 1689793598530,
  "is_async": true
}
```

請記下傳回的 `model_id`，因為部署模型時會需要用到。

## 步驟 3：部署模型

部署作業會從模型索引讀取模型的區塊，然後建立模型執行個體並載入記憶體。模型越大，模型被分割成的區塊就越多，載入記憶體所需的時間也越長。

若要部署已註冊的模型，請在下列請求中提供步驟 2 取得的模型 ID：

```json
POST /_plugins/_ml/models/cleMb4kBJ1eYAeTMFFg4/_deploy
```
{% include copy-curl.html %}

回應中包含任務 ID，您可以使用此 ID 檢查部署作業的狀態：

```json
{
  "task_id": "vVePb4kBJ1eYAeTM7ljG",
  "task_type": "DEPLOY_MODEL",
  "status": "CREATED"
}
```

與上一個步驟相同，請呼叫 [Get ML Task API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/tasks-apis/get-task/) 檢查作業狀態：

```json
GET /_plugins/_ml/tasks/vVePb4kBJ1eYAeTM7ljG
```
{% include copy-curl.html %}

作業完成後，狀態會變更為 `COMPLETED`：

```json
{
  "model_id": "cleMb4kBJ1eYAeTMFFg4",
  "task_type": "DEPLOY_MODEL",
  "function_name": "TEXT_EMBEDDING",
  "state": "COMPLETED",
  "worker_node": [
    "n-72khvBTBi3bnIIR8FTTw"
  ],
  "create_time": 1689793851077,
  "last_update_time": 1689793851101,
  "is_async": true
}
```

如果叢集或節點重新啟動，您就需要重新部署模型。若要了解如何設定自動重新部署，請參閱[模型部署設定]({{site.url}}{{site.baseurl}}/ml-commons-plugin/cluster-settings/#model-deployment-settings)。
{: .tip} 

## 步驟 4（選用）：測試模型

使用 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 測試模型。

### 文字嵌入模型

若為文字嵌入模型，請傳送下列請求：

```json
POST /_plugins/_ml/_predict/text_embedding/cleMb4kBJ1eYAeTMFFg4
{
  "text_docs":[ "today is sunny"],
  "return_number": true,
  "target_response": ["sentence_embedding"]
}
```
{% include copy-curl.html %}

回應包含所提供句子的文字嵌入：

```json
{
  "inference_results" : [
    {
      "output" : [
        {
          "name" : "sentence_embedding",
          "data_type" : "FLOAT32",
          "shape" : [
            768
          ],
          "data" : [
            0.25517115,
            -0.28009883,
            0.48519894,
            ...
          ]
        }
      ]
    }
  ]
}
```

若為非對稱模型（例如 `amazon/neural-embed/opensearch-neural-embed-v1`），請將 `content_type` 參數指定為 `query` 或 `passage`。OpenSearch 會將模型的 `query_prefix` 加到以 `query` 傳送的文字中：

```json
POST /_plugins/_ml/_predict/text_embedding/cleMb4kBJ1eYAeTMFFg4
{
  "text_docs":[ "what is the weather in new york"],
  "parameters": {
    "content_type": "query"
  },
  "target_response": ["sentence_embedding"]
}
```
{% include copy-curl.html %}

回應包含該查詢的 2,048 維嵌入：

```json
{
  "inference_results" : [
    {
      "output" : [
        {
          "name" : "sentence_embedding",
          "data_type" : "FLOAT32",
          "shape" : [
            2048
          ],
          "data" : [
            -0.0041945227,
            0.010940972,
            -0.0600123,
            ...
          ]
        }
      ]
    }
  ]
}
```

### 稀疏編碼模型或稀疏斷詞器

若為稀疏編碼模型或稀疏斷詞器，請傳送下列請求：

```json
POST /_plugins/_ml/_predict/sparse_encoding/cleMb4kBJ1eYAeTMFFg4
{
  "text_docs":[ "today is sunny"]
}
```
{% include copy-curl.html %}

若為稀疏編碼模型，回應包含擷取出的詞元及其對應的權重。這些詞元包含未出現在輸入文字中的相關詞彙：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "output",
          "dataAsMap": {
            "response": [
              {
                "sunny": 1.2776517,
                "today": 1.25719,
                "weather": 1.0257074,
                "sunshine": 0.99076074,
                "now": 0.80880827,
                ...
              }
            ]
          }
        }
      ]
    }
  ]
}
```

若為稀疏斷詞器，回應僅包含來自輸入文字的詞元。每個詞元皆依其 IDF 加權：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "dataAsMap": {
            "response": [
              {
                "today": 4.2526464,
                "is": 0.60975236,
                "sunny": 6.7363973
              }
            ]
          }
        }
      ]
    }
  ]
}
```

上述範例使用預設的 `word` 輸出格式，會以詞元作為鍵傳回。若要控制鍵的格式，請將 `parameters` 物件中的 `sparse_embedding_format` 參數設定為 `word`（傳回詞元）或 `token_id`（傳回整數詞元 ID）。下列範例將 `sparse_embedding_format` 參數設定為 `token_id`：

```json
POST /_plugins/_ml/_predict/sparse_encoding/cleMb4kBJ1eYAeTMFFg4
{
  "text_docs": ["hello world"],
  "parameters": {
    "sparse_embedding_format": "token_id"
  }
}
```
{% include copy-curl.html %}

若為稀疏編碼模型，回應包含詞元 ID 及其對應的詞元權重：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "output",
          "dataAsMap": {
            "response": [
              {
                "2088": 1.2570226,
                "7592": 1.1907114,
                "1029": 0.9114354,
                "8484": 0.79704714,
                "14806": 0.7531725,
                ...
              }
            ]
          }
        }
      ]
    }
  ]
}
```

### 交叉編碼器模型

若為交叉編碼器模型，請傳送下列請求：

```json
POST /_plugins/_ml/models/{model_id}/_predict
{
    "query_text": "today is sunny",
    "text_docs": [
        "how are you",
        "today is sunny",
        "today is july fifth",
        "it is winter"
    ]
}
```
{% include copy-curl.html %}

模型會計算 `query_text` 與 `text_docs` 中每份文件的相似度分數，並依文件在 `text_docs` 中提供的順序，傳回每份文件的分數清單：

```json
{
  "inference_results": [
    {
      "output": [
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [
            1
          ],
          "data": [
            -11.055185
          ],
          "byte_buffer": {
            "array": "CuIwwQ==",
            "order": "LITTLE_ENDIAN"
          }
        }
      ]
    },
    {
      "output": [
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [
            1
          ],
          "data": [
            8.969884
          ],
          "byte_buffer": {
            "array": "pYQPQQ==",
            "order": "LITTLE_ENDIAN"
          }
        }
      ]
    },
    {
      "output": [
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [
            1
          ],
          "data": [
            -5.736348
          ],
          "byte_buffer": {
            "array": "KpC3wA==",
            "order": "LITTLE_ENDIAN"
          }
        }
      ]
    },
    {
      "output": [
        {
          "name": "similarity",
          "data_type": "FLOAT32",
          "shape": [
            1
          ],
          "data": [
            -10.045216
          ],
          "byte_buffer": {
            "array": "NLkgwQ==",
            "order": "LITTLE_ENDIAN"
          }
        }
      ]
    }
  ]
}
```

文件分數越高，表示相似度越高。在上述回應中，各文件針對查詢文字 `today is sunny` 的評分如下。

文件文字 | 分數
:--- | :---
`how are you` | -11.055185
`today is sunny` | 8.969884
`today is july fifth` | -5.736348
`it is winter` | -10.045216

與查詢文字相同的文件得分最高，其餘文件則根據文字相似度評分。

## 步驟 5：使用模型進行搜尋

若要了解如何設定向量索引並使用文字嵌入模型進行搜尋，請參閱[語意搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/semantic-search/)。

若要了解如何設定向量索引並使用稀疏編碼模型進行搜尋，請參閱[神經稀疏搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/neural-sparse-search/)。

若要了解如何使用交叉編碼器模型進行重新排名，請參閱[重新排名搜尋結果]({{site.url}}{{site.baseurl}}/search-plugins/search-relevance/reranking-search-results/)。

