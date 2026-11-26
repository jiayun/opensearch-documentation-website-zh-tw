---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "CAT 復原"
parent: CAT APIs
nav_order: 50
has_children: false
redirect_from:
- /opensearch/rest-api/cat/cat-recovery/
---

# CAT 復原 API
**1.0 版推出**
{: .label .label-purple }

CAT 復原操作會列出所有已完成及進行中的索引與分片復原。


<!-- spec_insert_start
api: cat.recovery
component: endpoints
-->
## 端點
```json
GET /_cat/recovery
GET /_cat/recovery/{index}
```
<!-- spec_insert_end -->


<!-- spec_insert_start
api: cat.recovery
component: query_parameters
columns: Parameter, Data type, Description, Default
include_deprecated: false
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設 |
| :--- | :--- | :--- | :--- |
| `active_only` | 布林值 | 若為 `true`，回應僅包含進行中的分片復原。 | `false` |
| `bytes` | 字串 | 用於顯示位元組值的單位。<br> 有效值為：`b`、`kb`、`k`、`mb`、`m`、`gb`、`g`、`tb`、`t`、`pb` 及 `p`。 | 不適用 |
| `detailed` | 布林值 | 若為 `true`，則包含分片復原的詳細資訊。 | `false` |
| `format` | 字串 | `Accept` 標頭的簡短版本，例如 `json` 或 `yaml`。<br> 有效值為：`cbor`、`json`、`smile`、`text` 及 `yaml`。 | `text` |
| `h` | 清單 | 要顯示的欄名稱清單，以逗號分隔。 | 不適用 |
| `help` | 布林值 | 傳回說明資訊。 | `false` |
| `index` | 清單 | 用於限制請求範圍的資料串流、索引及別名清單，以逗號分隔。支援萬用字元（`*`）。若要以所有資料串流與索引為目標，請省略此參數，或使用 `*` 或 `_all`。 | 不適用 |
| `limit` | 整數 | 要傳回的最大列數。必須大於 0。於排序（`s`）之後套用。 | 不適用 |
| `s` | 清單 | 用於排序的欄名稱或欄別名清單，以逗號分隔。 | 不適用 |
| `time` | 字串 | 指定時間單位，例如 `5d` 或 `7h`。如需詳細資訊，請參閱[支援的單位]({{site.url}}{{site.baseurl}}/api-reference/units/)。<br> 有效值為：`nanos`、`micros`、`ms`、`s`、`m`、`h` 及 `d`。 | 不適用 |
| `v` | 布林值 | 啟用詳細模式，會顯示欄標頭。 | `false` |

<!-- spec_insert_end -->

## 請求範例

<!-- spec_insert_start
component: example_code
rest: GET /_cat/recovery?v
-->
{% capture step1_rest %}
GET /_cat/recovery?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.recovery(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若只要查看特定索引的復原，請在查詢之後加上索引名稱。

<!-- spec_insert_start
component: example_code
rest: GET /_cat/recovery/<index>?v
-->
{% capture step1_rest %}
GET /_cat/recovery/<index>?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.recovery(
  index = "<index>",
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若要取得多個索引的資訊，請以逗號分隔各索引：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/recovery/index1,index2,index3
-->
{% capture step1_rest %}
GET /_cat/recovery/index1,index2,index3
{% endcapture %}

{% capture step1_python %}


response = client.cat.recovery(
  index = "index1,index2,index3"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

```json
index | shard | time | type | stage | source_host | source_node | target_host | target_node | repository | snapshot | files | files_recovered | files_percent | files_total | bytes | bytes_recovered | bytes_percent | bytes_total | translog_ops | translog_ops_recovered | translog_ops_percent
movies | 0 | 117ms | empty_store | done | n/a | n/a | 172.18.0.4 | odfe-node1 | n/a | n/a | 0 | 0 | 0.0% | 0 | 0 | 0 | 0.0% | 0 | 0 | 0 | 100.0%
movies | 0 | 382ms | peer | done | 172.18.0.4 | odfe-node1 | 172.18.0.3 | odfe-node2 | n/a | n/a | 1 | 1 |  100.0% | 1 | 208 | 208 | 100.0% | 208 | 1 | 1 | 100.0%
```

## 必要權限

如果您使用 Security 外掛程式，請確認您具備適當的權限：`indices:monitor/recovery`。
