---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "CAT API"
nav_order: 10
has_children: true
has_toc: false
redirect_from:
  - /opensearch/catapis/
  - /opensearch/rest-api/cat/index/
  - /api-reference/cat/
---

# CAT API
**1.0 版推出**
{: .label .label-purple }

您可以使用緊湊對齊文字（compact and aligned text，CAT）API，以容易理解的表格格式取得叢集的重要統計資料。CAT API 是一種方便人類閱讀的介面，會傳回純文字，而非傳統的 JSON。

使用 CAT API，您可以解答諸如哪個節點是選出的叢集管理員、叢集處於何種狀態、每個索引中有多少文件等問題。

## 範例

若要查看 CAT API 中可用的操作，請使用下列命令：

<!-- spec_insert_start
component: example_code
rest: GET /_cat
-->
{% capture step1_rest %}
GET /_cat
{% endcapture %}

{% capture step1_python %}

response = client.cat.help()
{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應是一隻 ASCII 貓（`=^.^=`）以及操作清單：

```
=^.^=
/_cat/allocation
/_cat/segment_replication
/_cat/segment_replication/{index}
/_cat/shards
/_cat/shards/{index}
/_cat/cluster_manager
/_cat/nodes
/_cat/tasks
/_cat/indices
/_cat/indices/{index}
/_cat/segments
/_cat/segments/{index}
/_cat/count
/_cat/count/{index}
/_cat/recovery
/_cat/recovery/{index}
/_cat/health
/_cat/pending_tasks
/_cat/aliases
/_cat/aliases/{alias}
/_cat/thread_pool
/_cat/thread_pool/{thread_pools}
/_cat/plugins
/_cat/fielddata
/_cat/fielddata/{fields}
/_cat/nodeattrs
/_cat/repositories
/_cat/snapshots/{repository}
/_cat/templates
/_cat/pit_segments
/_cat/pit_segments/{pit_id}
```

## 選用查詢參數

根 `_cat` API 不接受任何參數，但個別 API（例如 `/_cat/nodes`）可接受下列查詢參數。

參數 | 說明
:--- | :--- |
`v` |  為欄加上標頭，提供詳細輸出。
`help` | 列出指定操作的預設標頭及其他可用標頭。
`h`  |  將輸出限制為特定標頭。可接受欄名稱、欄別名及萬用字元（例如 `routing.*`）。
`format` |  傳回結果的格式。有效值為 `text`（預設）、`json`、`yaml`、`cbor` 及 `smile`。
`s` | 依指定的欄排序輸出。可接受欄名稱及欄別名，每一項後方可選擇性加上 `:asc` 或 `:desc`（例如 `s=a:desc`）。每個排序鍵都必須是現有的欄名稱或別名。
`limit` | 要傳回的最大列數。必須大於 0。會在排序（`s`）之後套用。如需詳細資訊，請參閱[限制列數](#limit-the-number-of-rows)。
`bytes` | 用於顯示位元組值的單位。有效值為 `b`、`kb`、`mb`、`gb`、`tb` 及 `pb`。如需詳細資訊，請參閱[支援的單位]({{site.url}}{{site.baseurl}}/api-reference/units/)。
`time` | 用於顯示時間值的單位。有效值為 `nanos`、`micros`、`ms`、`s`、`m`、`h` 及 `d`。如需詳細資訊，請參閱[支援的單位]({{site.url}}{{site.baseurl}}/api-reference/units/)。
`ts` | 布林值。是否在提供時間戳記欄的操作（例如 `_cat/health`）中包含這些欄。預設為 `true`。
`pri` | 布林值。是否在提供主要分片統計資料的操作（例如 `_cat/indices`）中加入這些統計資料。對於 `h` 參數中指定、且有對應主要分片欄的每一欄，都會加入一個 `pri.` 欄。例如，`h=i,ss` 搭配 `pri` 會傳回 `i`、`ss` 及 `pri.ss` 欄。

您可以在任何 CAT 操作中指定這些查詢參數，以取得更具體的結果。下列範例使用 CAT aliases 操作。

### 取得詳細輸出

若要查詢別名，並取得回應中包含所有欄標題的詳細輸出，請使用 `v` 查詢參數。

<!-- spec_insert_start
component: example_code
rest: GET /_cat/aliases?v
-->
{% capture step1_rest %}
GET /_cat/aliases?v
{% endcapture %}

{% capture step1_python %}


response = client.cat.aliases(
  params = { "v": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應會提供更多詳細資料，例如回應中每一欄的名稱。

```
alias         index          filter routing.index routing.search is_write_index
.kibana       .kibana_1      -      -             -              -
sample-alias1 sample-index-1 -      -             -              -
sample-alias2 sample-index-2 -      -             -              -
```

若不使用詳細參數 `v`，回應會包含相同的欄，但不含標頭列：

```
.kibana       .kibana_1      - - - -
sample-alias1 sample-index-1 - - - -
sample-alias2 sample-index-2 - - - -
```

### 取得所有可用標頭

若要查看所有可用標頭，請使用 `help` 參數：

```
GET _cat/{operation_name}?help
```

例如，若要查看 CAT aliases 操作的可用標頭，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/aliases?help
-->
{% capture step1_rest %}
GET /_cat/aliases?help
{% endcapture %}

{% capture step1_python %}


response = client.cat.aliases(
  params = { "help": "true" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應包含可用標頭：

```
alias          | a                | alias name
index          | i,idx            | index alias points to
filter         | f,fi             | filter
routing.index  | ri,routingIndex  | index routing
routing.search | rs,routingSearch | search routing
is_write_index | w,isWriteIndex   | write index
```

### 取得部分標頭

若要將輸出限制為部分標頭，請使用 `h` 參數：

```
GET _cat/{operation_name}?h={header_name_1},{header_name_2}
```

例如，若要將別名輸出限制為僅包含別名名稱和索引，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/aliases?h=alias,index
-->
{% capture step1_rest %}
GET /_cat/aliases?h=alias,index
{% endcapture %}

{% capture step1_python %}


response = client.cat.aliases(
  params = { "h": "alias,index" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應包含所請求的資訊：

```
.kibana       .kibana_1
sample-alias1 sample-index-1
sample-alias2 sample-index-2
```

一般而言，對於任何操作，您都可以使用 `help` 參數找出有哪些可用標頭，再使用 `h` 參數將輸出限制為僅包含您關注的標頭。

### 依標頭排序

若要依標頭排序輸出，請使用 `s` 參數：

```
GET _cat/{operation_name}?s={header_name_1},{header_name_2}
```

例如，若要先依索引、再依別名排序別名，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/aliases?s=i,a
-->
{% capture step1_rest %}
GET /_cat/aliases?s=i,a
{% endcapture %}

{% capture step1_python %}


response = client.cat.aliases(
  params = { "s": "i,a" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應包含所請求的資訊：

```
.kibana       .kibana_1      - - - -
sample-alias1 sample-index-1 - - - -
sample-alias2 sample-index-2 - - - -
```

### 限制列數

**於 3.10 版引入**
{: .label .label-purple }

若要限制傳回的列數上限，請使用 `limit` 參數：

```
GET _cat/{operation_name}?limit={number_of_rows}
```

`limit` 的值必須是正整數。若值為 `0`、負數或非數值，請求會失敗並傳回 `400` 錯誤。若省略 `limit`，API 會傳回所有列。

`limit` 參數會在排序（`s`）之後套用，因此同時使用兩者時，會依排序鍵傳回前 N 列。例如，下列請求會傳回最大的五個分片：

```
GET _cat/shards?s=store:desc&limit=5&v
```

下列請求會傳回執行時間最長的 10 個工作：

```
GET _cat/tasks?s=running_time:desc&limit=10&v
```

若未指定 `s`，則會依該操作的預設順序傳回各列，而 `limit` 會傳回其中的前 N 列。

`limit` 參數的行為如下：

- 所有 CAT 操作都會驗證此參數，但只有非分頁的 CAT API 會套用此參數。分頁的 [List API]({{site.url}}{{site.baseurl}}/api-reference/list/index/)（`_list/*`）會忽略 `limit`，改用 `size` 和 `next_token` 參數，因為截斷頁面會略過介於限制與頁面邊界之間的列。
- 此參數只會縮減回應的大小與轉譯工作量。OpenSearch 在套用限制之前，仍會收集所有列的資料，因此 `limit` 不會降低建立表格的成本。若要降低該成本，請將請求限定於特定索引，例如 `GET _cat/shards/my-index-*`。
- `limit` 參數會截斷回應，且不會傳回錯誤。若要拒絕會傳回過多列的請求，請使用[叢集層級的 CAT 回應限制設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/cluster-settings/#cluster-level-cat-response-limit-settings)，超過限制時會傳回 `429` 錯誤。

### 以 JSON 格式擷取資料

CAT API 預設會以 `text/plain` 格式傳回資料。

若要以 JSON 格式擷取資料，請使用 `format=json` 參數：

```
GET _cat/{operation_name}?format=json
```

例如，若要以 JSON 格式擷取別名，請傳送下列請求：

<!-- spec_insert_start
component: example_code
rest: GET /_cat/aliases?format=json
-->
{% capture step1_rest %}
GET /_cat/aliases?format=json
{% endcapture %}

{% capture step1_python %}


response = client.cat.aliases(
  params = { "format": "json" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應會包含 JSON 格式的資料：

```json
[
  {"alias":".kibana","index":".kibana_1","filter":"-","routing.index":"-","routing.search":"-","is_write_index":"-"},
  {"alias":"sample-alias1","index":"sample-index-1","filter":"-","routing.index":"-","routing.search":"-","is_write_index":"-"},
  {"alias":"sample-alias2","index":"sample-index-2","filter":"-","routing.index":"-","routing.search":"-","is_write_index":"-"}
]
```

其他支援的格式包括 [YAML](https://yaml.org/)、[CBOR](https://cbor.io/) 和 [Smile](https://github.com/FasterXML/smile-format-specification)。

## CAT API 操作

可使用下列 CAT API 操作。

### 叢集與節點資訊
- [CAT aliases]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-aliases/)
- [CAT allocation]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-allocation/)
- [CAT cluster manager]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-cluster_manager/)
- [CAT health]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-health/)
- [CAT nodes]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-nodes/)
- [CAT node attributes]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-nodeattrs/)
- [CAT pending tasks]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-pending-tasks/)
- [CAT plugins]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-plugins/)
- [CAT repositories]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-repositories/)
- [CAT tasks]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-tasks/)
- [CAT templates]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-templates/)
- [CAT thread pool]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-thread-pool/)

### 索引與文件資訊
- [CAT count]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-count/)
- [CAT field data]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-field-data/)
- [CAT indices]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-indices/)
- [CAT PIT segments]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-pit-segments/)
- [CAT recovery]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-recovery/)
- [CAT segment replication]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-segment-replication/)
- [CAT segments]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-segments/)
- [CAT shards]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-shards/)

### 快照資訊
- [CAT snapshots]({{site.url}}{{site.baseurl}}/api-reference/cat/cat-snapshots/)

若您使用 Security 外掛程式，請確認您具有適當的權限。
{: .note }
