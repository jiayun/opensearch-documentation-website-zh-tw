---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "入門"
nav_order: 10
has_children: true
has_toc: false
redirect_from:
  - /vector-search/getting-started/
---

# 向量搜尋入門

您可以將自己的向量儲存在 OpenSearch 中，並搜尋這些向量，找出查詢向量的最近鄰。在本教學中，您將建立向量索引、新增飯店位置資料，並執行向量搜尋，找出距離座標平面上某一點最近的飯店。為求簡單，此範例使用二維向量，但相同的方法也適用於語意搜尋和推薦系統中所使用的高維向量。


## 先決條件：安裝 OpenSearch

<details markdown="block">
<summary>
  如果您尚未安裝 OpenSearch，請依照下列步驟建立叢集。
</summary>

開始之前，請確認您的環境中已安裝並正在執行 [Docker](https://docs.docker.com/get-docker/)。<br>
此示範組態並不安全，不應在正式環境中使用。
{: .note}

下載並執行 OpenSearch：

```bash
docker pull opensearchproject/opensearch:latest && docker run -it -p 9200:9200 -e "discovery.type=single-node" -e "DISABLE_SECURITY_PLUGIN=true" opensearchproject/opensearch:latest
```
{% include copy.html %}

OpenSearch 現在正在連接埠 9200 上執行。若要確認 OpenSearch 正在執行，請傳送下列請求：

```bash
curl http://localhost:9200
```
{% include copy.html %}

您應該會收到類似以下的回應：

```json
{
  "name" : "a937e018cee5",
  "cluster_name" : "docker-cluster",
  "cluster_uuid" : "GLAjAG6bTeWErFUy_d-CLw",
  "version" : {
    "distribution" : "opensearch",
    "number" : "<version>",
    "build_type" : "<build-type>",
    "build_hash" : "<build-hash>",
    "build_date" : "<build-date>",
    "build_snapshot" : false,
    "lucene_version" : "<lucene-version>",
    "minimum_wire_compatibility_version" : "2.19.0",
    "minimum_index_compatibility_version" : "2.0.0"
  },
  "tagline" : "The OpenSearch Project: https://opensearch.org/"
}
```

如需更多資訊，請參閱[安裝快速入門]({{site.url}}{{site.baseurl}}/getting-started/quickstart/)與[安裝並設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/)。

</details>

## 執行 API 請求

您可以使用下列任一種方式執行本指南中的 API 請求：

- 在 OpenSearch Dashboards 的 Dev Tools 主控台中（建議）：在 `http://localhost:5601` 開啟 OpenSearch Dashboards，開啟 **Dev Tools**，然後貼上請求。選取該請求，再選取播放圖示。如需更多資訊，請參閱[使用 Dev Tools]({{site.url}}{{site.baseurl}}/dashboards/dev-tools/index/)。
- 使用 cURL：選取程式碼範例旁的 **Copy as cURL**，以 cURL 格式複製請求，然後在終端機中執行。

## 步驟 1：建立向量索引

首先，建立一個用來儲存範例飯店資料的索引。若要向 OpenSearch 表明這是向量索引，請將 `index.knn` 設定設為 `true`。您將把向量儲存在名為 `location` 的向量欄位中。您要匯入的向量為二維向量，向量之間的距離將使用[歐幾里得 `l2` 相似度指標]({{site.url}}{{site.baseurl}}/vector-search/getting-started/vector-search-basics/#calculating-similarity)計算：

```json
PUT /hotels-index
{
  "settings": {
    "index.knn": true
  },
  "mappings": {
    "properties": {
      "location": {
        "type": "knn_vector",
        "dimension": 2,
        "space_type": "l2"
      }
    }
  }
}
```
{% include copy-curl.html %}

若要使用其他方法或引擎，請參閱[方法與引擎]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/knn-methods-engines/)。

根據預設，只有 `size` 為 `0` 的搜尋請求會儲存在請求快取中，因此通常 `size` 大於 `0` 的向量查詢不會被快取。如果您的工作負載主要由向量查詢組成，請考慮將動態叢集設定 `indices.requests.cache.maximum_cacheable_size`（預設為 `0`，最大值為 `10000`）提高為較大的值，例如 `256`。這樣一來，`size` 最多為 256 的查詢即可儲存在請求快取中，進而降低重複查詢的延遲。如需更多資訊，請參閱[請求快取]({{site.url}}{{site.baseurl}}/search-plugins/caching/request-cache/)。

## 步驟 2：將資料新增至索引

接著，將資料新增至您的索引。每份文件代表一間飯店。每份文件中的 `location` 欄位包含一個指定飯店位置的二維向量：

```json
POST /_bulk
{ "index": { "_index": "hotels-index", "_id": "1" } }
{ "location": [5.2, 4.4] }
{ "index": { "_index": "hotels-index", "_id": "2" } }
{ "location": [5.2, 3.9] }
{ "index": { "_index": "hotels-index", "_id": "3" } }
{ "location": [4.9, 3.4] }
{ "index": { "_index": "hotels-index", "_id": "4" } }
{ "location": [4.2, 4.6] }
{ "index": { "_index": "hotels-index", "_id": "5" } }
{ "location": [3.3, 4.5] }
```
{% include copy-curl.html %}

## 步驟 3：搜尋資料

現在搜尋距離圖釘位置 `[5, 4]` 最近的飯店。若要搜尋最近的前三間飯店，請將 `k` 設為 `3`：

```json
GET /hotels-index/_search
{
  "size": 3,
  "query": {
    "knn": {
      "location": {
        "vector": [5, 4],
        "k": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

下圖顯示座標平面上的飯店。查詢點標示為 `Pin`，每間飯店則以其文件編號標示。

![座標平面上的飯店]({{site.url}}{{site.baseurl}}/images/k-nn-search-hotels.png){:style="width: 400px;" class="img-centered"}

回應中包含距離指定圖釘位置最近的飯店：

```json
{
  "took": 8,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 0.952381,
    "hits": [
      {
        "_index": "hotels-index",
        "_id": "2",
        "_score": 0.952381,
        "_source": {
          "location": [
            5.2,
            3.9
          ]
        }
      },
      {
        "_index": "hotels-index",
        "_id": "1",
        "_score": 0.8333333,
        "_source": {
          "location": [
            5.2,
            4.4
          ]
        }
      },
      {
        "_index": "hotels-index",
        "_id": "3",
        "_score": 0.72992706,
        "_source": {
          "location": [
            4.9,
            3.4
          ]
        }
      }
    ]
  }
}
```

## 自動產生向量嵌入

如果您的資料尚未採用向量格式，您可以直接在 OpenSearch 中產生向量嵌入。這可讓您將文字或影像轉換為數值表示法，以進行相似度搜尋。如需更多資訊，請參閱[自動產生向量嵌入]({{site.url}}{{site.baseurl}}/vector-search/getting-started/auto-generated-embeddings/)。

## 後續步驟

- [向量搜尋基礎]({{site.url}}{{site.baseurl}}/vector-search/getting-started/vector-search-basics/)
- [準備向量]({{site.url}}{{site.baseurl}}/vector-search/getting-started/vector-search-options/)
- [使用篩選條件進行向量搜尋]({{site.url}}{{site.baseurl}}/vector-search/filter-search-knn/)
- [自動產生向量嵌入]({{site.url}}{{site.baseurl}}/vector-search/getting-started/auto-generated-embeddings/)