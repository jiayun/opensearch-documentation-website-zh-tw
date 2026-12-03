---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "取得文件"
parent: Document APIs
nav_order: 5
redirect_from:
 - /opensearch/rest-api/document-apis/get-documents/
---

# Get Document API
**1.0 版引入**
{: .label .label-purple }

Get Document API 會依文件 ID 從索引中擷取 JSON 文件及其中繼資料。您也可以使用 HEAD 請求來確認文件或其來源是否存在，而不必擷取完整內容。

## 端點

若要從索引中擷取文件及其中繼資料，請使用 `GET` 方法：

```json
GET /{index}/_doc/{id}
```

若只要擷取文件來源，請使用下列端點：

```json
GET /{index}/_source/{id}
```

若要確認文件是否存在，請使用 `HEAD` 方法：

```json
HEAD /{index}/_doc/{id}
HEAD /{index}/_source/{id}
```

<!-- spec_insert_start
api: get
component: path_parameters
-->
## 路徑參數

下表列出可用的路徑參數。

| 參數 | 必要 | 資料類型 | 說明 |
| :--- | :--- | :--- | :--- |
| `id` | **必要** | 字串 | 文件的唯一識別碼。 |
| `index` | **必要** | 字串 | 包含該文件的索引名稱。 |

<!-- spec_insert_end -->

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 方法 | 資料類型 | 說明 | 預設值 |
| :--- | :--- | :--- | :--- | :--- |
| `_source` | `GET` | 布林值、清單或字串 | 是否傳回 `_source` 欄位。設為 `true` 表示包含該欄位，設為 `false` 表示排除該欄位，或指定以逗號分隔的欄位名稱清單以傳回這些欄位。請參閱[來源篩選](#source-filtering)。| N/A |
| `_source_excludes` | `GET` | 清單或字串 | 以逗號分隔的來源欄位清單，這些欄位會從回應中排除。請參閱[來源篩選](#source-filtering)。 | N/A |
| `_source_includes` | `GET` | 清單或字串 | 以逗號分隔的來源欄位清單，這些欄位會包含在回應中。請參閱[來源篩選](#source-filtering)。 | N/A |
| `preference` | `GET`, `HEAD` | 字串 | 指定由哪個節點或分片處理此操作的偏好設定。根據預設，OpenSearch 會隨機選取一個分片副本。請參閱[偏好設定](#preference)。 | `random` |
| `realtime` | `GET`, `HEAD` | 布林值 | 請求是否為即時。若為 `true`，請求會擷取文件的最新版本。若為 `false`，請求為近即時，並根據上次重新整理的結果擷取文件。請參閱[即時行為](#real-time-behavior)。 | `true` |
| `refresh` | `GET`, `HEAD` | 布林值 | 是否在操作前重新整理受影響的分片，使最近的變更可見。<br> 有效值為：<br> - `false`：不重新整理受影響的分片。<br> - `true`：立即重新整理受影響的分片。<br> 請參閱[重新整理](#refresh)。 | `false` |
| `routing` | `GET`, `HEAD` | 清單或字串 | 用於指定特定主要分片的路由值。請參閱[路由](#routing)。| N/A |
| `stored_fields` | `GET` | 清單或字串 | 以逗號分隔的儲存欄位清單，指定要傳回的儲存欄位。若未指定任何欄位，回應中將不包含任何儲存欄位。若指定此參數，`_source` 參數的預設值會變為 `false`。 | N/A |
| `version` | `GET`, `HEAD` | 整數 | 用於並行控制的明確版本號碼。指定的版本必須與文件的目前版本相符，請求才會成功。 | N/A |
| `version_type` | `GET`, `HEAD` | 字串 | 用於並行控制的版本類型。有效值為 `internal`、`external` 和 `external_gte`。無論版本類型為何，只有在指定的 `version` 與文件的目前版本相符時，get 請求才會成功。 | `internal` |

## 範例設定

本頁的範例使用 `products` 索引，其中 `category` 和 `manufacturer` 欄位已對應為儲存欄位（`"store": true`）。若要跟著操作，請建立該索引：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "name": { "type": "text" },
      "description": { "type": "text" },
      "price": { "type": "float" },
      "category": { "type": "keyword", "store": true },
      "in_stock": { "type": "boolean" },
      "manufacturer": { "type": "keyword", "store": true },
      "model": { "type": "keyword" },
      "tags": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

將一份文件加入索引：

```json
PUT /products/_doc/1
{
  "name": "Wireless Mouse",
  "description": "Ergonomic wireless mouse with optical sensor",
  "price": 29.99,
  "category": "Electronics",
  "in_stock": true,
  "manufacturer": "TechCorp",
  "model": "WM-2000",
  "tags": ["wireless", "ergonomic", "optical"]
}
```
{% include copy-curl.html %}

使用路由值 `user1` 加入第二份文件：

```json
PUT /products/_doc/2?routing=user1
{
  "name": "Mechanical Keyboard",
  "description": "RGB mechanical gaming keyboard",
  "price": 149.99,
  "category": "Electronics",
  "in_stock": true,
  "manufacturer": "GameGear",
  "model": "MK-500",
  "tags": ["mechanical", "rgb", "gaming"]
}
```
{% include copy-curl.html %}

## 範例請求

下列範例依 ID 擷取文件：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/1
-->
{% capture step1_rest %}
GET /products/_doc/1
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "1",
  index = "products"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例回應

下列範例顯示 `GET` 請求的回應：

```json
{
  "_index": "products",
  "_id": "1",
  "_version": 1,
  "_seq_no": 0,
  "_primary_term": 1,
  "found": true,
  "_source": {
    "name": "Wireless Mouse",
    "description": "Ergonomic wireless mouse with optical sensor",
    "price": 29.99,
    "category": "Electronics",
    "in_stock": true,
    "manufacturer": "TechCorp",
    "model": "WM-2000",
    "tags": [
      "wireless",
      "ergonomic",
      "optical"
    ]
  }
}
```

## 回應本文欄位

`GET` 回應包含下列欄位。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`_index` | 字串 | 包含該文件的索引名稱。
`_id` | 字串 | 文件的唯一識別碼。
`_version` | 整數 | 文件的版本號碼。每次更新文件時都會遞增。
`_seq_no` | 整數 | 編製索引操作時指派給文件的序號。用於確保較舊的版本不會覆寫較新的版本。
`_primary_term` | 整數 | 編製索引操作時指派給文件的主要分片任期。與 `_seq_no` 搭配使用，以進行樂觀並行控制。
`found` | 布林值 | 表示文件是否存在。若找到文件則為 `true`，否則為 `false`。
`_routing` | 字串 | 用於決定由哪個分片儲存該文件的路由值。只有在編製文件索引時指定了路由值，才會包含此欄位。
`_source` | 物件 | 編製索引時的原始 JSON 文件。若 `_source` 參數設為 `false`，或使用了 `stored_fields` 參數，則會排除此欄位。
`fields` | 物件 | 指定 `stored_fields` 參數時，包含儲存欄位的值。只有在設定了 `stored_fields` 且 `found` 為 `true` 時才會傳回。欄位值一律以陣列形式傳回。請參閱[擷取儲存欄位](#retrieving-stored-fields)。

## 來源篩選

根據預設，Get Document API 會傳回 `_source` 欄位的完整內容。您可以控制要傳回來源的哪些部分，或完全排除來源。

### 停用來源擷取

若要從回應中排除 `_source` 欄位，請將 `_source` 參數設為 `false`。下列範例會擷取文件中繼資料，但不包含來源內容：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/1?_source=false
-->
{% capture step1_rest %}
GET /products/_doc/1?_source=false
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "1",
  index = "products",
  params = { "_source": "false" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應中不包含 `_source` 欄位：

```json
{
  "_index": "products",
  "_id": "1",
  "_version": 1,
  "_seq_no": 0,
  "_primary_term": 1,
  "found": true
}
```

### 來源包含與排除

若只要從大型文件中擷取特定欄位，請使用 `_source_includes` 參數包含特定欄位，或使用 `_source_excludes` 參數排除欄位。如此只會傳輸所需的資料，可減少網路負擔。

下列範例只會擷取 `name` 和 `price` 欄位：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/1?_source_includes=name,price
-->
{% capture step1_rest %}
GET /products/_doc/1?_source_includes=name,price
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "1",
  index = "products",
  params = { "_source_includes": "name,price" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應的 `_source` 欄位只包含 `price` 和 `name` 欄位：

```json
{
  "_index": "products",
  "_id": "1",
  "_version": 1,
  "_seq_no": 0,
  "_primary_term": 1,
  "found": true,
  "_source": {
    "price": 29.99,
    "name": "Wireless Mouse"
  }
}
```

### 簡短寫法

如果您只需要包含特定欄位，而不需要排除任何欄位，可以使用簡短寫法，直接在 `_source` 參數中指定欄位。下列範例只會擷取 `name` 和 `price` 欄位：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/1?_source=name,price
-->
{% capture step1_rest %}
GET /products/_doc/1?_source=name,price
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "1",
  index = "products",
  params = { "_source": "name,price" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 僅擷取來源欄位

使用 `_source` 端點，即可只擷取文件來源而不包含中繼資料。下列範例只會擷取來源內容：

<!-- spec_insert_start
component: example_code
rest: GET /products/_source/1
-->
{% capture step1_rest %}
GET /products/_source/1
{% endcapture %}

{% capture step1_python %}


response = client.get_source(
  id = "1",
  index = "products"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應只包含 `_source` 欄位：

```json
{
  "name": "Wireless Mouse",
  "description": "Ergonomic wireless mouse with optical sensor",
  "price": 29.99,
  "category": "Electronics",
  "in_stock": true,
  "manufacturer": "TechCorp",
  "model": "WM-2000",
  "tags": [
    "wireless",
    "ergonomic",
    "optical"
  ]
}
```

您可以將 `_source` 端點與來源篩選參數搭配使用。下列範例只會從來源中擷取特定欄位：

<!-- spec_insert_start
component: example_code
rest: GET /products/_source/1?_source=name,price
-->
{% capture step1_rest %}
GET /products/_source/1?_source=name,price
{% endcapture %}

{% capture step1_python %}


response = client.get_source(
  id = "1",
  index = "products",
  params = { "_source": "name,price" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應只包含 `price` 和 `name` 欄位：

```json
{
  "price": 29.99,
  "name": "Wireless Mouse"
}
```

您可以對 `_source` 端點使用 HEAD，檢查文件來源是否存在：

<!-- spec_insert_start
component: example_code
rest: HEAD /products/_source/1
-->
{% capture step1_rest %}
HEAD /products/_source/1
{% endcapture %}

{% capture step1_python %}


response = client.exists_source(
  id = "1",
  index = "products"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應只包含 `200 - true`。

## 路由

如果文件是以自訂路由值編製索引，擷取文件時就必須提供相同的路由值。路由值決定由哪個分片儲存該文件。

下列範例會擷取以路由值 `user1` 編製索引的文件：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/2?routing=user1
-->
{% capture step1_rest %}
GET /products/_doc/2?routing=user1
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "2",
  index = "products",
  params = { "routing": "user1" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應包含具有指定路由的文件：

```json
{
  "_index": "products",
  "_id": "2",
  "_version": 1,
  "_seq_no": 1,
  "_primary_term": 1,
  "_routing": "user1",
  "found": true,
  "_source": {
    "name": "Mechanical Keyboard",
    "description": "RGB mechanical gaming keyboard",
    "price": 149.99,
    "category": "Electronics",
    "in_stock": true,
    "manufacturer": "GameGear",
    "model": "MK-500",
    "tags": [
      "mechanical",
      "rgb",
      "gaming"
    ]
  }
}
```

如果您未指定正確的路由值，OpenSearch 將找不到該文件，並傳回 `found: false` 回應。

## 擷取已儲存欄位

使用 `stored_fields` 參數，可擷取在編製索引時已儲存於索引中的特定欄位。只會傳回在對應中設有 `store: true` 的欄位，未設定此項的欄位會被忽略。

下列範例只會從文件中擷取 `category` 和 `manufacturer` 已儲存欄位：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/1?stored_fields=category,manufacturer
-->
{% capture step1_rest %}
GET /products/_doc/1?stored_fields=category,manufacturer
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "1",
  index = "products",
  params = { "stored_fields": "category,manufacturer" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

請注意，從已儲存欄位擷取的欄位值一律以陣列形式傳回。即使 `category` 和 `manufacturer` 是單一值欄位，仍會以陣列形式傳回：

```json
{
  "_index": "products",
  "_id": "1",
  "_version": 1,
  "_seq_no": 0,
  "_primary_term": 1,
  "found": true,
  "fields": {
    "category": [
      "Electronics"
    ],
    "manufacturer": [
      "TechCorp"
    ]
  }
}
```

從以路由編製索引的文件中擷取已儲存欄位時，您必須提供路由值。下列範例會從具有路由的文件中擷取已儲存欄位：

<!-- spec_insert_start
component: example_code
rest: GET /products/_doc/2?routing=user1&stored_fields=category,manufacturer
-->
{% capture step1_rest %}
GET /products/_doc/2?routing=user1&stored_fields=category,manufacturer
{% endcapture %}

{% capture step1_python %}


response = client.get(
  id = "2",
  index = "products",
  params = { "routing": "user1", "stored_fields": "category,manufacturer" }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 檢查文件是否存在

您可以使用 HEAD 方法驗證文件是否存在，而不擷取其內容。若文件存在，OpenSearch 會傳回 HTTP 狀態碼 `200`；若文件不存在，則傳回 `404`。

以下範例檢查文件是否存在：

<!-- spec_insert_start
component: example_code
rest: HEAD /products/_doc/1
-->
{% capture step1_rest %}
HEAD /products/_doc/1
{% endcapture %}

{% capture step1_python %}


response = client.exists(
  id = "1",
  index = "products"
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

回應僅包含 `200 - true`。

## 偏好設定

`preference` 參數控制由哪個分片副本處理請求。預設情況下，OpenSearch 會將 get 操作隨機分配到可用的分片副本。

您可以將 `preference` 參數設定為下列其中一個值：

- `_local`：將操作導向本機配置的分片副本，以減少網路負擔。
- 自訂字串值：將具有相同自訂值的請求路由至相同的分片副本。當分片處於不同的重新整理狀態時，這可確保結果一致。常見的自訂值包括工作階段 ID 或使用者名稱。

## 即時行為

預設情況下，Get Document API 以即時方式運作，無論索引的重新整理頻率為何，都會擷取文件的最新版本。這表示您可以在將文件編製索引後立即擷取該文件，即使索引尚未重新整理而使文件可供搜尋也是如此。

當您請求已儲存欄位（使用 `stored_fields` 參數），且文件已更新但尚未重新整理時，OpenSearch 會剖析並分析文件來源，以擷取所請求的已儲存欄位。

若要停用即時行為，並根據索引最後一次重新整理的狀態擷取文件，請將 `realtime` 參數設定為 `false`。

## 重新整理

可以將 `refresh` 參數設定為 `true`，在擷取文件前重新整理相關分片。重新整理可讓最近的變更變得可供搜尋，但可能造成相當大的系統負載並減慢編製索引的速度。啟用此參數前，請審慎評估資料即時性與效能之間的取捨。

## 版本控制

您可以使用 `version` 參數，僅在文件目前版本與指定編號相符時才擷取該文件。這可確保處理具版本的文件時的資料一致性。

在內部，當文件更新時，OpenSearch 會將舊的文件版本標記為已刪除，並建立全新的文件版本。雖然您無法透過 Get Document API 存取舊版本，但 OpenSearch 會在編製索引期間於背景自動清除已刪除的版本。

## 分散式模型

Get Document API 會使用文件 ID 計算雜湊值，以識別儲存該文件的分片。接著，OpenSearch 會將請求路由至該分片群組中的其中一個副本（包括主要分片及其副本），並傳回結果。

擁有更多分片副本可提升 GET 操作的擴充性，因為負載會分散到多個副本，進而提高擷取請求的輸送量。

## 必要權限

若您使用 Security 外掛程式，請確認您具備適當的權限：`indices:data/read/get`。
