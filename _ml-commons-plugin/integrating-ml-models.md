---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "整合機器學習模型"
nav_order: 10
has_children: true
more_cards:
- heading: AI 搜尋入門
  description: 了解如何在 OpenSearch 中實作語意搜尋與混合搜尋
  link: /tutorials/vector-search/neural-search-tutorial/
local_model:
- heading: OpenSearch 提供的預先訓練模型
  link: /ml-commons-plugin/pretrained-models/
  description: 只需極少的設定，並可省去訓練自訂模型所需的時間與心力
- heading: 自訂模型
  link: /ml-commons-plugin/custom-local-models/
  description: 可針對您的特定使用案例進行自訂
external_model:
- heading: 外部託管模型
  link: /ml-commons-plugin/remote-models/
  description: 了解如何為託管於第三方平台上的模型建立連接器
---

# 整合機器學習模型

OpenSearch 支援機器學習 (ML) 模型，您可以搭配向量搜尋使用這些模型，以擷取語意相似的文件。這項語意搜尋功能可提升您應用程式的搜尋相關性。

開始之前，您需要先[設定]({{site.url}}{{site.baseurl}}/getting-started/quickstart/)您的叢集並[保護]({{site.url}}{{site.baseurl}}/security/index/)其安全性。
{: .tip}

## 選擇模型

若要將機器學習模型整合到您的搜尋工作流程中，請選擇下列其中一個選項。

### 本機模型

將模型上傳至 OpenSearch 叢集並在本機使用。此選項可讓您在 OpenSearch 叢集中提供模型服務，但可能需要大量系統資源。

{% include cards.html cards=page.local_model variant="spaced" %}

### 外部託管模型

連線至託管於第三方平台上的模型。此選項需要較多設定，但可讓您使用已託管於 OpenSearch 以外服務上的模型。

{% include cards.html cards=page.external_model variant="spaced" %}

您可以在同一個叢集中同時使用本機模型與外部託管模型。
{: .note}

## 教學

{% include cards.html cards=page.more_cards variant="spaced" %}

## 使用模型

您可以透過下列其中一種方式使用機器學習模型：

- [叫用模型進行推論](#invoking-a-model-for-inference)。
- [將模型用於搜尋](#using-a-model-for-search)。

### 叫用模型進行推論

若要叫用模型，請呼叫 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/)。例如，您可以測試文字嵌入模型，查看其產生的向量嵌入。

對於以模型為基礎的演算法（例如 k-means），您可以在 OpenSearch 中[訓練模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/train/)，然後使用訓練好的模型進行推論。若要在單一請求中訓練模型並對相同資料執行推論，請使用 [Train and Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/train-and-predict/)。

### 將模型用於搜尋

OpenSearch 支援多種與機器學習模型整合的搜尋方法。如需更多資訊，請參閱 [AI 搜尋]({{site.url}}{{site.baseurl}}/vector-search/ai-search/)。

## 停用模型

當您不想解除部署或刪除模型時，可以暫時停用模型。若要停用模型，請呼叫 [Update Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/update-model/) 並將 `is_enabled` 設為 `false`。您只能停用文字嵌入模型與外部託管模型。停用模型後，該模型將無法用於 [Predict API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/train-predict/predict/) 請求。如果您停用的是已解除部署的模型，該模型在部署後仍會維持停用狀態。若要使用該模型進行推論，請將 `is_enabled` 設為 `true` 以啟用模型。

## 限制推論呼叫的速率

為機器學習模型的 Predict API 呼叫設定速率限制，可協助您降低模型推論成本。您可以在下列層級設定 Predict API 呼叫次數的速率限制：

- 針對模型的所有使用者：呼叫 Update Model API 並指定 `rate_limiter`。您只能為文字嵌入模型與外部託管模型設定模型層級的速率限制。如需更多資訊，請參閱 [Update Model API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/model-apis/update-model/)。
- 針對模型的特定使用者：建立控制器。由於多個使用者可以共用同一個模型，您可以設定控制器，為不同使用者設定不同的速率限制。如需更多資訊，請參閱 [Create Controller API]({{site.url}}{{site.baseurl}}/ml-commons-plugin/api/controller-apis/create-controller/)。

如果您同時指定模型層級與使用者層級的速率限制，則會套用兩者中較嚴格的限制。例如，如果模型層級的限制為每分鐘 2 個請求，而使用者層級的限制為每分鐘 4 個請求，則整體限制為每分鐘 2 個請求。

若要設定速率限制，請提供請求數上限 (`limit`) 與時間單位 (`unit`)。OpenSearch 會將限制平均分配給部署該模型的各個節點。每個節點可一次接受突發請求，數量最多為其分配到的限制額度，之後再以穩定的速率接受新請求。例如，如果您為部署在單一節點上的模型設定每分鐘 4 個請求的限制，該節點可一次接受 4 個請求，之後每 15 秒接受 1 個請求。對於超過限制的請求，OpenSearch 會以 429 狀態碼拒絕。
