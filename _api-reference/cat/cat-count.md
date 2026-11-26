---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: CAT count
parent: CAT APIs
nav_order: 10
has_children: false
redirect_from:
- /opensearch/rest-api/cat/cat-count/

---

# CAT Count API
**1.0 版推出**
{: .label .label-purple }

CAT count 操作會列出叢集中的文件數量。

此計數僅包含有效文件。您已刪除的文件不會納入計數，即使這些文件尚未透過分段合併從磁碟中移除也是如此。若要查看每個索引中已刪除文件的數量，請使用 [CAT Indices API]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-indices/)。


<!-- spec_insert_start
api: cat.count
component: endpoints
-->
## 端點
```json
GET /_cat/count
GET /_cat/count/{index}
```
<!-- spec_insert_end -->


<!-- spec_insert_start
api: cat.count
component: query_parameters
columns: Parameter, Data type, Description, Default
include_deprecated: false
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設 |
| :--- | :--- | :--- | :--- |
| `format` | 字串 | `Accept` 標頭的簡短版本，例如 `json` 或 `yaml`。<br> 有效值為：`cbor`、`json`、`smile`、`text` 及 `yaml`。 | `text` |
| `h` | 清單 | 要顯示的欄名稱清單，以逗號分隔。 | N/A |
| `help` | 布林值 | 傳回說明資訊。 | `false` |
| `limit` | 整數 | 要傳回的最大列數。必須大於 0。在排序（`s`）之後套用。 | N/A |
| `s` | 清單 | 用於排序的欄名稱或欄別名清單，以逗號分隔。 | N/A |
| `v` | 布林值 | 啟用詳細模式，此模式會顯示欄標頭。 | `false` |

<!-- spec_insert_end -->

## 請求範例

<!-- spec_insert_start
component: example_code
rest: GET /_cat/count?v
-->
{% capture step1_rest %}
GET /_cat/count?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.count(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若要查看特定索引或別名中的文件數量，請在查詢後方加上索引或別名的名稱：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/count/<index_or_alias>?v
-->
{% capture step1_rest %}
GET /_cat/count/<index_or_alias>?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.count(
  index = "<index_or_alias>",
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

如果您想取得多個索引或別名的資訊，請以逗號分隔索引或別名的名稱：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/count/index_or_alias_1,index_or_alias_2,index_or_alias_3
-->
{% capture step1_rest %}
GET /_cat/count/index_or_alias_1,index_or_alias_2,index_or_alias_3
{% endcapture %}

{% capture step1_python %}


response = client.cat.count(
  index = "index_or_alias_1,index_or_alias_2,index_or_alias_3"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

下列回應顯示整體文件數量為 1625：

```json
epoch      | timestamp | count
1624237738 | 01:08:58  | 1625
```

## 必要權限

如果您使用 Security 外掛程式，請確認您具有適當的權限：`indices:data/read/search`。
