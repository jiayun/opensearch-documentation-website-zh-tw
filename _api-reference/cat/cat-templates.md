---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "CAT 範本"
parent: CAT APIs
nav_order: 70
has_children: false
redirect_from:
- /opensearch/rest-api/cat/cat-templates/
---

# CAT Templates API
**1.0 版引入**
{: .label .label-purple }

CAT templates 操作會列出索引範本的名稱、模式、順序編號及版本編號。


<!-- spec_insert_start
api: cat.templates
component: endpoints
-->
## 端點
```json
GET /_cat/templates
GET /_cat/templates/{name}
```
<!-- spec_insert_end -->


<!-- spec_insert_start
api: cat.templates
component: query_parameters
columns: Parameter, Data type, Description, Default
include_deprecated: false
-->
## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設 |
| :--- | :--- | :--- | :--- |
| `cluster_manager_timeout` | 字串 | 允許與叢集管理員節點建立連線的時間長度。 | N/A |
| `format` | 字串 | `Accept` 標頭的簡短版本，例如 `json` 或 `yaml`。<br> 有效值為：`cbor`、`json`、`smile`、`text` 和 `yaml`。 | `text` |
| `h` | 清單 | 要顯示的欄名稱清單，以逗號分隔。 | N/A |
| `help` | 布林值 | 傳回說明資訊。 | `false` |
| `limit` | 整數 | 要傳回的最大列數。必須大於 0。於排序（`s`）之後套用。 | N/A |
| `local` | 布林值 | 傳回本機資訊，但不從叢集管理員節點擷取狀態。 | `false` |
| `s` | 清單 | 用於排序的欄名稱或欄別名清單，以逗號分隔。 | N/A |
| `v` | 布林值 | 啟用詳細模式，以顯示欄標頭。 | `false` |

<!-- spec_insert_end -->

## 請求範例

下列請求範例會傳回所有範本的相關資訊：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/templates?v
-->
{% capture step1_rest %}
GET /_cat/templates?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.templates(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

若您想取得特定範本或模式的資訊：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/templates/<template_name_or_pattern>
-->
{% capture step1_rest %}
GET /_cat/templates/<template_name_or_pattern>
{% endcapture %}

{% capture step1_python %}


response = client.cat.templates(
  name = "<template_name_or_pattern>"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->


## 回應範例

```
name | index_patterns order version composed_of
tenant_template | [opensearch-dashboards*] | 0  |    
```

若要進一步了解索引範本，請參閱[索引範本]({{site.url}}{{site.baseurl}}/opensearch/index-templates/)。

## 必要權限

若您使用 Security 外掛程式，請確認您具備適當的權限：`indices:admin/template/get`。
