---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Kinesis 來源"
parent: Pull-based ingestion
nav_order: 20
---

# 拉取式匯入（pull-based ingestion）的 Kinesis 來源
**於 3.0 版推出**
{: .label .label-purple }

這是實驗性功能，不建議在生產環境中使用。如需了解此功能的最新進度，或想提供意見回饋，請加入 [OpenSearch 論壇](https://forum.opensearch.org/)上的討論。
{: .warning}

`kinesis` 來源可讓索引從 Amazon Kinesis 資料串流取用記錄。每個 OpenSearch 分片會從一個 Kinesis 分片讀取資料。如需更多資訊，請參閱[串流分割]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#stream-partitioning)。

## 先決條件

在建立使用 Kinesis 來源的索引之前，請使用 `bin/opensearch-plugin install ingestion-kinesis` 在每個節點上安裝 `ingestion-kinesis` 外掛程式。

## 建立索引

下列請求會建立一個以分段複寫模式從 Kinesis 串流拉取資料的索引。如需其他可用模式，請參閱[匯入模式]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/#ingestion-modes)：

```json
PUT /my-index
{
  "settings": {
    "ingestion_source": {
      "type": "kinesis",
      "pointer.init.reset": "earliest",
      "param": {
        "stream": "test",
        "region": "us-east-1",
        "access_key": "<access_key>",
        "secret_key": "<secret_key>"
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
| `stream` | 是 | Kinesis 串流名稱。 |
| `region` | 是 | AWS 區域。 |
| `access_key` | 是 | AWS 存取金鑰。 |
| `secret_key` | 是 | AWS 私密金鑰。 |
| `endpoint_override` | 否 | Kinesis 服務的自訂端點。 |

當您依位移重設 Kinesis 取用者時，請提供 Kinesis 序號作為位移。如需更多資訊，請參閱 [Resume Ingestion API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/resume-ingestion/)。

## 相關文件

* [拉取式匯入]({{site.url}}{{site.baseurl}}/im-plugin/pull-based-ingestion/index/)
* [拉取式匯入管理 API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/pull-based-ingestion-management/)
