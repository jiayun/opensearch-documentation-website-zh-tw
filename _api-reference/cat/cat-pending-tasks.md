---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "CAT 待處理任務"
parent: CAT APIs
nav_order: 45
has_children: false
redirect_from:
- /opensearch/rest-api/cat/cat-pending-tasks/
---

# CAT 待處理任務 API
**1.0 版推出**
{: .label .label-purple }

CAT 待處理任務操作會列出所有待處理任務的進度，包括任務優先順序與在佇列中的時間。


<!-- spec_insert_start
api: cat.pending_tasks
component: endpoints
-->
## 端點
```json
GET /_cat/pending_tasks
```
<!-- spec_insert_end -->


<!-- spec_insert_start
api: cat.pending_tasks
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
| `limit` | 整數 | 要傳回的最大列數。必須大於 0。在排序（`s`）之後套用。 | N/A |
| `local` | 布林值 | 傳回本機資訊，但不從叢集管理員節點擷取狀態。 | `false` |
| `s` | 清單 | 用於排序的欄名稱或欄別名清單，以逗號分隔。 | N/A |
| `time` | 字串 | 指定時間單位，例如 `5d` 或 `7h`。如需詳細資訊，請參閱[支援的單位]({{site.url}}{{site.baseurl}}/api-reference/units/)。<br> 有效值為：`nanos`、`micros`、`ms`、`s`、`m`、`h` 和 `d`。 | N/A |
| `v` | 布林值 | 啟用詳細模式，此模式會顯示欄標頭。 | `false` |

<!-- spec_insert_end -->

## 請求範例

下列範例請求會列出所有待處理節點任務的進度：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/pending_tasks?v
-->
{% capture step1_rest %}
GET /_cat/pending_tasks?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.pending_tasks(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 回應範例

```json
insertOrder | timeInQueue | priority | source
  1786      |    1.8s     |  URGENT  | shard-started
```

## 必要權限

如果您使用 Security 外掛程式，請確認您具備適當的權限：`cluster:monitor/task`。
