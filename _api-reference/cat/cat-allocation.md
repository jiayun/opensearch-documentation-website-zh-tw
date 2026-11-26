---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "CAT 配置"
parent: CAT APIs
redirect_from:
- /opensearch/rest-api/cat/cat-allocation/
nav_order: 5
has_children: false
---

# CAT Allocation API
**1.0 版推出**
{: .label .label-purple }

CAT allocation 操作會列出各節點上索引的磁碟空間配置情形，以及每個節點上的分片數量。



<!-- spec_insert_start
api: cat.allocation
component: endpoints
-->
## 端點
```json
GET /_cat/allocation
GET /_cat/allocation/{node_id}
```
<!-- spec_insert_end -->


<!-- spec_insert_start
api: cat.allocation
component: query_parameters
columns: Parameter, Data type, Description, Default
include_deprecated: false
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設 |
| :--- | :--- | :--- | :--- |
| `bytes` | 字串 | 用於顯示位元組值的單位。<br> 有效值為：`b`、`kb`、`k`、`mb`、`m`、`gb`、`g`、`tb`、`t`、`pb` 和 `p`。 | N/A |
| `cluster_manager_timeout` | 字串 | 連線至叢集管理員節點的逾時時間。 | N/A |
| `format` | 字串 | HTTP `Accept` 標頭的簡短版本，例如 `json` 或 `yaml`。<br> 有效值為：`cbor`、`json`、`smile`、`text` 和 `yaml`。 | `text` |
| `h` | 清單 | 要顯示的欄名稱，以逗號分隔。 | N/A |
| `help` | 布林值 | 傳回說明資訊。 | `false` |
| `limit` | 整數 | 要傳回的最大列數。必須大於 0。於排序（`s`）之後套用。 | N/A |
| `local` | 布林值 | 傳回本機資訊，但不從叢集管理員節點擷取狀態。 | `false` |
| `s` | 清單 | 用於排序的欄名稱或欄別名，以逗號分隔。 | N/A |
| `v` | 布林值 | 啟用詳細模式，會顯示欄標題。 | `false` |

<!-- spec_insert_end -->

## 請求範例

<!-- spec_insert_start
component: example_code
rest: GET /_cat/allocation?v
-->
{% capture step1_rest %}
GET /_cat/allocation?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.allocation(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若要將資訊限定於特定節點，請在查詢後方加上節點名稱：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/allocation/<node_name>
-->
{% capture step1_rest %}
GET /_cat/allocation/<node_name>
{% endcapture %}

{% capture step1_python %}


response = client.cat.allocation(
  node_id = "<node_name>"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若您想取得多個節點的資訊，請以逗號分隔節點名稱：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/allocation/node_name_1,node_name_2,node_name_3
-->
{% capture step1_rest %}
GET /_cat/allocation/node_name_1,node_name_2,node_name_3
{% endcapture %}

{% capture step1_python %}


response = client.cat.allocation(
  node_id = "node_name_1,node_name_2,node_name_3"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

下列回應顯示，兩個可用節點各配置了八個分片：

```json
shards | disk.indices | disk.used | disk.avail | disk.total | disk.percent | host         | ip          | node
  8    |   989.4kb    |   25.9gb  |   32.4gb   |   58.4gb   |   44         | 172.18.0.4   | 172.18.0.4  | odfe-node1
  8    |   962.4kb    |   25.9gb  |   32.4gb   |   58.4gb   |   44         | 172.18.0.3   | 172.18.0.3  | odfe-node2
```

## 必要權限

若您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:monitor/allocation/explain`。
