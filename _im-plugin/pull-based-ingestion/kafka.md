---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Kafka 來源"
parent: Pull-based ingestion
nav_order: 10
---

# 拉取式匯入 (pull-based ingestion) 的 Kafka 來源
**3.0 版推出**
{: .label .label-purple }

`kafka` 來源可讓索引取用 Apache Kafka 主題中的訊息。每個 OpenSearch 分片會從該主題的一個分割區讀取資料。如需更多資訊，請參閱[串流分割]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#stream-partitioning)。

## 先決條件

在建立使用 Kafka 來源的索引之前，請使用 `bin/opensearch-plugin install ingestion-kafka` 在每個節點上安裝 `ingestion-kafka` 外掛程式。

## 建立索引

下列請求會建立一個以分段複寫模式從 Kafka 主題拉取資料的索引。如需其他可用模式，請參閱[匯入模式]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#ingestion-modes)：

```json
PUT /my-index
{
  "settings": {
    "ingestion_source": {
      "type": "kafka",
      "pointer.init.reset": "earliest",
      "param": {
        "topic": "test",
        "bootstrap_servers": "localhost:49353"
      }
    },
    "index.number_of_shards": 1,
    "index.number_of_replicas": 1,
    "index": {
      "replication.type": "SEGMENT"
    }
  },
  "mappings": {
    "properties": {
      "name": {
        "type": "text"
      },
      "age": {
        "type": "integer"
      }
    }
  }
}
```
{% include copy-curl.html %}

如需所有 `ingestion_source` 設定，請參閱[匯入來源設定]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#ingestion-source-settings)。

## 來源參數

下表列出來源參數。請在 `ingestion_source` 的 `param` 物件中指定這些參數。

| 參數 | 必要 | 說明 |
| :--- | :--- | :--- |
| `topic` | 是 | 要取用訊息的 Kafka 主題。 |
| `bootstrap_servers` | 是 | Kafka 伺服器位址。 |

您也可以選擇提供其他標準 Kafka 取用者參數 (例如 `fetch.min.bytes`)。這些參數會直接傳遞給 Kafka 取用者。

## 相關文件

* [拉取式匯入]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/)
* [拉取式匯入管理 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pull-based-ingestion-management/)
