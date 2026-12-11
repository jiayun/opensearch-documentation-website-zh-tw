---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "OpenSearch 簡介"
nav_order: 2
description: "介紹 OpenSearch 及其運作方式，包括文件、索引、叢集、節點、分片等核心概念，以及搜尋結果的排名方式。"
redirect_from: 
 - /intro/
---

# OpenSearch 簡介

OpenSearch 是一套分散式搜尋與分析引擎，支援各種使用案例，從在網站上實作搜尋方塊，到分析安全性資料以偵測威脅。_分散式_ 一詞表示您可以在多部電腦上執行 OpenSearch。_搜尋與分析_ 表示您將資料新增至 OpenSearch 後，即可搜尋並分析這些資料。無論您的資料屬於哪種類型，都可以使用 OpenSearch 儲存並分析。

## 觀看示範

觀看此影片，了解 OpenSearch 的關鍵概念，以及 OpenSearch 如何組織資料並為搜尋結果排名。

{% include youtube-player.html id='GbkRaxj-bJw' %}

## 文件與索引

OpenSearch 會將資料儲存為文件，並將相關文件分組至索引中。

### 文件

_文件_ 是儲存資訊（文字或結構化資料）的單位。在 OpenSearch 中，文件以 [JSON](https://www.json.org/) 格式儲存。

您可以從幾個角度來理解文件：

- 在學生資料庫中，一份文件可能代表一名學生。
- 當您搜尋資訊時，OpenSearch 會傳回與您的搜尋相關的文件。
- 文件相當於傳統資料庫中的一列。

例如，在學校資料庫中，一份文件可能代表一名學生，並包含下列資料。

ID | 姓名 | GPA | 畢業年份 | 
:--- | :--- | :--- | :--- | 
1 | John Doe | 3.89 | 2022 | 

此文件的 JSON 格式如下：

```json
{
  "name": "John Doe",
  "gpa": 3.89,
  "grad_year": 2022
}
```

您將在[新增與管理您的資料]({{site.url}}{{site.baseurl}}/getting-started/manage-data/#indexing-documents)中了解文件 ID 的指派方式。

### 索引

_索引_ 是文件的集合。

您可以從幾個角度來理解索引：

- 在學生資料庫中，索引代表資料庫中的所有學生。
- 當您搜尋資訊時，您查詢的是索引中包含的資料。
- 索引相當於傳統資料庫中的資料表。

例如，在學校資料庫中，索引可能包含學校中的所有學生。

ID | 姓名 | GPA | 畢業年份 
:--- | :--- | :--- | :--- 
1 | John Doe | 3.89 | 2022
2 | Jonathan Powers | 3.85 | 2025
3 | Jane Doe | 3.52 | 2024
... | | |

## 叢集架構

OpenSearch 叢集由一或多個節點組成。OpenSearch 會將每個索引分割成分片，並將這些分片分散到叢集中的各個節點。

### 叢集與節點

OpenSearch 設計為分散式搜尋引擎，這表示它可以在一或多個 _節點_ 上執行；節點是儲存您的資料並處理搜尋請求的伺服器。OpenSearch *叢集* 是節點的集合。

您可以在筆記型電腦上於本機執行 OpenSearch（其系統需求極低），也可以將單一叢集擴展到資料中心內數百部高效能機器。

在單節點叢集中（例如部署在筆記型電腦上的叢集），一部機器必須執行所有工作：管理叢集狀態、預先處理傳入的資料，以及新增和搜尋資料。不過，隨著叢集成長，您可以細分各項職責。具備高速磁碟與充足 RAM 的節點在新增和搜尋資料時可能表現良好，而具備充足 CPU 運算能力但磁碟很小的節點則可以管理叢集狀態。

每個叢集中都有一個選出的 _叢集管理員_ 節點，負責協調叢集層級的操作，例如建立索引。節點之間會互相通訊，因此如果您的請求被路由至某個節點，該節點會將請求傳送至其他節點、收集這些節點的回應，並傳回最終回應。

如需其他節點類型的詳細資訊，請參閱[建立叢集]({{site.url}}{{site.baseurl}}/tuning-your-cluster/creating-a-cluster/#nodes)。

### 分片

OpenSearch 會將索引分割成 _分片_。每個分片儲存索引中所有文件的一個子集，如下圖所示。

![索引分割成多個分片]({{site.url}}{{site.baseurl}}/images/intro/index-shard.png){: width="450" }

分片可讓資料平均分散到叢集中的各個節點。例如，400 GB 的索引對叢集中的任何單一節點而言可能過大而無法處理，但若分割成 10 個各為 40 GB 的分片，OpenSearch 就能將這些分片分散到 10 個節點，並個別管理每個分片。假設某個叢集有 2 個索引：索引 1 和索引 2。索引 1 分割成 2 個分片，索引 2 分割成 4 個分片。這些分片分散在節點 1 和節點 2 上，如下圖所示。

![包含兩個索引和兩個節點的叢集]({{site.url}}{{site.baseurl}}/images/intro/cluster.png){: width="650" }

雖然每個分片只是 OpenSearch 索引的一部分，但實際上都是完整的 Lucene 索引。這個細節很重要，因為每個 Lucene 執行個體都是會耗用 CPU 和記憶體的執行中程序。分片數量越多不一定越好。例如，將 400 GB 的索引分割成 1,000 個分片，會對叢集造成不必要的負擔。一個不錯的經驗法則是將分片大小限制在 10 到 50 GB 之間。

### 主要分片與副本分片

每個分片可能是 _主要分片_（或簡稱 _主要_），也就是資料的原始複本；也可能是 _副本分片_（或簡稱 _副本_），也就是主要分片的複本。根據預設，OpenSearch 會為每個主要分片建立一個副本分片。因此，如果您將索引分割成 10 個分片，OpenSearch 會建立 10 個副本分片。例如，請考慮上一節所述的叢集。如果您為叢集中每個索引的每個分片新增 1 個副本，叢集將總共包含索引 1 的 2 個主要分片與 2 個副本分片，以及索引 2 的 4 個主要分片與 4 個副本分片，如下圖所示。

![包含兩個索引的叢集，索引中的每個分片各有一個副本分片]({{site.url}}{{site.baseurl}}/images/intro/cluster-replicas.png){: width="700" }

這些副本分片可在節點故障時作為備份（OpenSearch 會將副本分片分配到與其對應主要分片不同的節點上），同時也能提升叢集處理搜尋請求的速度。對於搜尋量大的工作負載，您可以為每個索引指定多個副本。

## 搜尋資料

當您將文件新增至索引時，OpenSearch 會將每個字詞記錄在專門的資料結構中。當您搜尋時，OpenSearch 會使用此結構快速找出包含查詢字詞的文件，然後依照文件的符合程度為這些文件排名。

### 反向索引

OpenSearch 索引使用一種稱為 _反向索引_ 的資料結構。反向索引會將字詞對應至出現這些字詞的文件。例如，假設某個索引包含下列兩份文件：

- 文件 1：「Beauty is in the eye of the beholder」
- 文件 2：「Beauty and the beast」

此索引的反向索引會將字詞對應至出現這些字詞的文件。

字詞 | 文件
:--- | :---
`beauty` | 1, 2
`is` | 1
`in` | 1
`the` | 1, 2
`eye` | 1
`of` | 1
`beholder` | 1
`and` | 2
`beast` | 2 

請注意，原始文件中的字詞 `Beauty` 在反向索引中顯示為 `beauty`（小寫）。這是因為 OpenSearch 在您新增文件時，會使用[文字分析器]({{site.url}}{{site.baseurl}}/analyzers/)處理文字。預設分析器（[標準分析器]({{site.url}}{{site.baseurl}}/analyzers/supported-analyzers/standard/)）會將所有文字轉為小寫，因此搜尋不區分大小寫。

除了文件 ID 之外，OpenSearch 也會儲存字詞在文件中的位置，以便執行片語查詢；在片語查詢中，字詞必須彼此相鄰出現。

### 相關性

當您搜尋文件時，OpenSearch 會將查詢中的字詞與文件中的字詞進行比對。例如，如果您在上一節所述的索引中搜尋字詞 `beauty`，OpenSearch 會傳回文件 1 和文件 2。每份文件都會被指派一個 _相關性分數_，告訴您該文件與查詢的符合程度。

搜尋查詢中的個別字詞稱為搜尋 _詞彙_（term）。每個搜尋詞彙會依照下列規則評分：

1. 在文件中出現越頻繁的搜尋詞彙，分數往往越高。一份多次使用字詞 `dog` 的狗狗相關文件，可能比較少次包含字詞 `dog` 的文件更具相關性。這是分數中的 _詞彙頻率_（term frequency）部分。

1. 出現在越多文件中的搜尋詞彙，分數往往越低。查詢詞彙 `blue` 和 `axolotl` 時，應優先選擇包含 `axolotl` 的文件，而非包含可能更常見字詞 `blue` 的文件。這是分數中的 _逆向文件頻率_（inverse document frequency）部分。

1. 在較長文件中的符合，分數往往應低於在較短文件中的符合。包含整部字典的文件會符合任何字詞，但與任何特定字詞的相關性都不高。這對應於分數中的 _長度正規化_（length normalization）部分。

OpenSearch 使用 BM25 排名演算法計算文件相關性分數，然後傳回依相關性排序的結果。如需詳細資訊，請參閱 [Okapi BM25](https://en.wikipedia.org/wiki/Okapi_BM25)。

## 後續步驟

- 若要安裝 OpenSearch 和 OpenSearch Dashboards，請參閱[安裝快速入門]({{site.url}}{{site.baseurl}}/getting-started/quickstart/)。
