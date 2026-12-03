---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "建立或更新索引對應"
parent: Index settings and mappings
grand_parent: Index APIs
nav_order: 30
redirect_from:
  - /opensearch/rest-api/index-apis/put-mapping/
  - /opensearch/rest-api/index-apis/update-mapping/
  - /opensearch/rest-api/update-mapping/
---

# 建立或更新索引對應 API
**1.0 版引入**
{: .label .label-purple }

使用此 API 可以在現有索引中加入新欄位，或修改現有欄位的搜尋設定。此操作讓您不必從頭重新建立索引，即可逐步調整索引結構描述。

對於已包含已編製索引資料的欄位，您無法使用此操作變更其對應或欄位類型。修改現有欄位的類型，可能會使先前已編製索引的資料與新對應不相容。如果您需要變更現有欄位的類型，請以所需的對應建立新索引，然後使用 [Reindex]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/) 操作從原始索引複製文件。若要避免重新編製索引期間的停機時間，您可以使用[別名]({{site.url}}{{site.baseurl}}/opensearch/index-alias/)。如需詳細資訊，請參閱[變更現有欄位的類型](#example-changing-the-type-of-an-existing-field)。

<!-- spec_insert_start
api: indices.put_mapping
component: endpoints
-->
## 端點
```json
POST /{index}/_mapping
PUT  /{index}/_mapping
```
<!-- spec_insert_end -->

## 路徑參數

下表列出可用的路徑參數。

| 參數 | 必要 | 資料類型 | 說明 |
| :--- | :--- | :--- | :--- |
| `index` | **必要** | 字串 | 要更新的索引名稱。您可以指定單一索引名稱、以逗號分隔的索引名稱清單，或萬用字元運算式。若要更新所有索引的對應，請使用 `_all` 或 `*`。 |

## 查詢參數

下表列出可用的查詢參數。所有查詢參數皆為選用。

| 參數 | 資料類型 | 說明 | 預設 |
| :--- | :--- | :--- | :--- |
| `allow_no_indices` | 布林值 | 指定是否忽略不符合任何索引的萬用字元。如果為 `false`，當萬用字元不符合任何索引時，請求會傳回錯誤。 | `true` |
| `cluster_manager_timeout` | 字串 | 等待連線至叢集管理員節點的時間長度。 | `30s` |
| `expand_wildcards` | 字串 | 指定萬用字元運算式可展開的索引類型。支援以逗號分隔的值。有效值為：<br> - `all`：符合所有索引，包括隱藏索引。<br> - `open`：符合開啟的索引。<br> - `closed`：符合關閉的索引。<br> - `hidden`：符合隱藏索引。必須與 `open`、`closed` 或兩者合併使用。<br> - `none`：不接受萬用字元運算式。 | `open` |
| `ignore_unavailable` | 布林值 | 指定是否忽略遺失或已關閉的索引。如果為 `true`，回應中不會包含遺失或已關閉的索引。 | `false` |
| `timeout` | 字串 | 等待回應的時間長度。如果在逾時之前未收到回應，請求就會失敗並傳回錯誤。 | `30s` |
| `write_index_only` | 布林值 | 如果為 `true`，對應只會套用至目標目前的寫入索引。 | `false` |

## 請求本文欄位

下表列出可用的請求本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `properties` | 物件 | 必要。定義索引對應中的欄位及其類型。每個欄位可包含名稱、[欄位資料類型]({{site.url}}{{site.baseurl}}/field-types/index/)及[對應參數]({{site.url}}{{site.baseurl}}/field-types/mapping-parameters/)。 |
| `dynamic` | 字串 | 控制是否動態加入新欄位。有效值為 `true`（自動加入新欄位）、`false`（忽略新欄位）及 `strict`（拒絕包含未對應欄位的請求）。預設為 `true`。 |

## 範例：將欄位加入索引

Create or Update Mappings API 需要現有的索引。下列範例將 `description` 和 `price` 欄位加入 `products` 索引：

<!-- spec_insert_start
component: example_code
rest: PUT /products/_mapping
body: |
{
  "properties": {
    "description": {
      "type": "text"
    },
    "price": {
      "type": "float"
    }
  }
}
-->
{% capture step1_rest %}
PUT /products/_mapping
{
  "properties": {
    "description": {
      "type": "text"
    },
    "price": {
      "type": "float"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products",
  body =   {
    "properties": {
      "description": {
        "type": "text"
      },
      "price": {
        "type": "float"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

您可以使用 [Get Mappings API]({{site.url}}{{site.baseurl}}/api-reference/index-apis/get-mapping/) 確認對應已套用：

```json
GET /products/_mapping
```

## 範例：更新多個索引

您可以指定以逗號分隔的索引名稱清單，在單一請求中將對應更新套用至多個索引。下列範例將 `currency` 和 `tax_rate` 欄位同時加入美國和歐盟的區域型錄：

<!-- spec_insert_start
component: example_code
rest: PUT /products-us,products-eu/_mapping
body: |
{
  "properties": {
    "currency": {
      "type": "keyword"
    },
    "tax_rate": {
      "type": "float"
    }
  }
}
-->
{% capture step1_rest %}
PUT /products-us,products-eu/_mapping
{
  "properties": {
    "currency": {
      "type": "keyword"
    },
    "tax_rate": {
      "type": "float"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products-us,products-eu",
  body =   {
    "properties": {
      "currency": {
        "type": "keyword"
      },
      "tax_rate": {
        "type": "float"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

## 範例：將屬性加入現有的物件欄位

您可以將新的內部欄位加入現有的[物件]({{site.url}}{{site.baseurl}}/field-types/supported-field-types/object/)欄位。假設 `products` 索引已有一個包含 `name` 欄位的 `manufacturer` 物件。下列範例將 `country` keyword 欄位加入 `manufacturer` 物件：

<!-- spec_insert_start
component: example_code
rest: PUT /products/_mapping
body: |
{
  "properties": {
    "manufacturer": {
      "properties": {
        "country": {
          "type": "keyword"
        }
      }
    }
  }
}
-->
{% capture step1_rest %}
PUT /products/_mapping
{
  "properties": {
    "manufacturer": {
      "properties": {
        "country": {
          "type": "keyword"
        }
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products",
  body =   {
    "properties": {
      "manufacturer": {
        "properties": {
          "country": {
            "type": "keyword"
          }
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

您可以擷取對應以確認巢狀結構：

```json
GET /products/_mapping
```

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "products" : {
    "mappings" : {
      "properties" : {
        "description" : {
          "type" : "text"
        },
        "manufacturer" : {
          "properties" : {
            "country" : {
              "type" : "keyword"
            },
            "name" : {
              "type" : "text"
            }
          }
        },
        "price" : {
          "type" : "float"
        },
        "product_id" : {
          "type" : "keyword"
        },
        "product_name" : {
          "type" : "text"
        },
        "sku" : {
          "type" : "keyword",
          "ignore_above" : 20
        }
      }
    }
  }
}
```
</details>

## 範例：將多重欄位新增至現有欄位

[多重欄位]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/fields/)可讓您以不同方式為同一個欄位編製索引。例如，用於全文搜尋的 `text` 欄位也可以有一個 `keyword` 子欄位，用於排序或彙總。下列範例新增一個 `product_name.keyword` 子欄位，並將 `ignore_above` 設為 `256`，以便對產品名稱進行完全比對篩選與排序：

<!-- spec_insert_start
component: example_code
rest: PUT /products/_mapping
body: |
{
  "properties": {
    "product_name": {
      "type": "text",
      "fields": {
        "keyword": {
          "type": "keyword",
          "ignore_above": 256
        }
      }
    }
  }
}
-->
{% capture step1_rest %}
PUT /products/_mapping
{
  "properties": {
    "product_name": {
      "type": "text",
      "fields": {
        "keyword": {
          "type": "keyword",
          "ignore_above": 256
        }
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products",
  body =   {
    "properties": {
      "product_name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

您可以驗證多重欄位組態：

```json
GET /products/_mapping
```

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

```json
{
  "products" : {
    "mappings" : {
      "properties" : {
        "description" : {
          "type" : "text"
        },
        "manufacturer" : {
          "properties" : {
            "country" : {
              "type" : "keyword"
            },
            "name" : {
              "type" : "text"
            }
          }
        },
        "price" : {
          "type" : "float"
        },
        "product_id" : {
          "type" : "keyword"
        },
        "product_name" : {
          "type" : "text",
          "fields" : {
            "keyword" : {
              "type" : "keyword",
              "ignore_above" : 256
            }
          }
        },
        "sku" : {
          "type" : "keyword",
          "ignore_above" : 20
        }
      }
    }
  }
}
```
</details>

## 範例：變更支援的對應參數

部分[對應參數]({{site.url}}{{site.baseurl}}/field-types/mapping-parameters/)可以使用 Create or Update Mappings API 針對現有欄位進行更新。例如，您可以變更關鍵字欄位的 [`ignore_above`]({{site.url}}{{site.baseurl}}/field-types/mapping-parameters/ignore-above/) 值。下列範例將 `sku` 欄位的 `ignore_above` 從 `20` 增加為 `50`，讓較長的產品代號也能編製索引：

<!-- spec_insert_start
component: example_code
rest: PUT /products/_mapping
body: |
{
  "properties": {
    "sku": {
      "type": "keyword",
      "ignore_above": 50
    }
  }
}
-->
{% capture step1_rest %}
PUT /products/_mapping
{
  "properties": {
    "sku": {
      "type": "keyword",
      "ignore_above": 50
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products",
  body =   {
    "properties": {
      "sku": {
        "type": "keyword",
        "ignore_above": 50
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

您可以確認更新後的參數值：

```json
GET /products/_mapping
```

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

```json
{
  "products" : {
    "mappings" : {
      "properties" : {
        "description" : {
          "type" : "text"
        },
        "manufacturer" : {
          "properties" : {
            "country" : {
              "type" : "keyword"
            },
            "name" : {
              "type" : "text"
            }
          }
        },
        "price" : {
          "type" : "float"
        },
        "product_id" : {
          "type" : "keyword"
        },
        "product_name" : {
          "type" : "text",
          "fields" : {
            "keyword" : {
              "type" : "keyword",
              "ignore_above" : 256
            }
          }
        },
        "sku" : {
          "type" : "keyword",
          "ignore_above" : 50
        }
      }
    }
  }
}
```
</details>

## 範例：使用別名重新命名欄位

由於重新命名欄位會使先前儲存的資料無法透過新名稱存取，因此請使用 [`alias`]({{site.url}}{{site.baseurl}}/field-types/supported-field-types/alias/) 欄位類型，提供參照該欄位的替代方式。下列範例建立一個指向現有 `product_id` 欄位的 `item_id` 別名，讓查詢可以使用任一名稱：

<!-- spec_insert_start
component: example_code
rest: PUT /products/_mapping
body: |
{
  "properties": {
    "item_id": {
      "type": "alias",
      "path": "product_id"
    }
  }
}
-->
{% capture step1_rest %}
PUT /products/_mapping
{
  "properties": {
    "item_id": {
      "type": "alias",
      "path": "product_id"
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.put_mapping(
  index = "products",
  body =   {
    "properties": {
      "item_id": {
        "type": "alias",
        "path": "product_id"
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

您可以驗證別名是否已建立：

```json
GET /products/_mapping
```

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

```json
{
  "products" : {
    "mappings" : {
      "properties" : {
        "description" : {
          "type" : "text"
        },
        "item_id" : {
          "type" : "alias",
          "path" : "product_id"
        },
        "manufacturer" : {
          "properties" : {
            "country" : {
              "type" : "keyword"
            },
            "name" : {
              "type" : "text"
            }
          }
        },
        "price" : {
          "type" : "float"
        },
        "product_id" : {
          "type" : "keyword"
        },
        "product_name" : {
          "type" : "text",
          "fields" : {
            "keyword" : {
              "type" : "keyword",
              "ignore_above" : 256
            }
          }
        },
        "sku" : {
          "type" : "keyword",
          "ignore_above" : 50
        }
      }
    }
  }
}
```
</details>

## 範例：變更現有欄位的類型

若欄位已包含已編製索引的資料，您便無法直接變更該欄位的類型。請改為建立具有正確對應的新索引，並使用 [Reindex]({{site.url}}{{site.baseurl}}/api-reference/document-apis/reindex/) API 從原始索引複製文件。

下列範例將 `weight` 欄位從 `integer` 變更為 `float`，以便準確儲存小數值（例如 `0.75` kg）。

若要跟著操作，請將類型為 `integer` 的 `weight` 欄位新增至 `products` 索引：

```json
PUT /products/_mapping
{
  "properties": {
    "weight": {
      "type": "integer"
    }
  }
}
```
{% include copy-curl.html %}

接著為兩份包含 `weight` 欄位的文件編製索引：

```json
POST /_bulk
{ "index": { "_index": "products", "_id": "1" } }
{ "product_name": "Wireless Mouse", "price": 29.99, "weight": 1 }
{ "index": { "_index": "products", "_id": "2" } }
{ "product_name": "Mechanical Keyboard", "price": 149.99, "weight": 2 }
```
{% include copy-curl.html %}

使用更新後的欄位類型建立新索引：

<!-- spec_insert_start
component: example_code
rest: PUT /products-v2
body: |
{
  "mappings": {
    "properties": {
      "product_name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      },
      "price": {
        "type": "float"
      },
      "weight": {
        "type": "float"
      }
    }
  }
}
-->
{% capture step1_rest %}
PUT /products-v2
{
  "mappings": {
    "properties": {
      "product_name": {
        "type": "text",
        "fields": {
          "keyword": {
            "type": "keyword",
            "ignore_above": 256
          }
        }
      },
      "price": {
        "type": "float"
      },
      "weight": {
        "type": "float"
      }
    }
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.indices.create(
  index = "products-v2",
  body =   {
    "mappings": {
      "properties": {
        "product_name": {
          "type": "text",
          "fields": {
            "keyword": {
              "type": "keyword",
              "ignore_above": 256
            }
          }
        },
        "price": {
          "type": "float"
        },
        "weight": {
          "type": "float"
        }
      }
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

接著將原始索引中的資料重新編製索引至新索引：

<!-- spec_insert_start
component: example_code
rest: POST /_reindex
body: |
{
  "source": {
    "index": "products"
  },
  "dest": {
    "index": "products-v2"
  }
}
-->
{% capture step1_rest %}
POST /_reindex
{
  "source": {
    "index": "products"
  },
  "dest": {
    "index": "products-v2"
  }
}
{% endcapture %}

{% capture step1_python %}


response = client.reindex(
  body =   {
    "source": {
      "index": "products"
    },
    "dest": {
      "index": "products-v2"
    }
  }
)

{% endcapture %}

{% include code-block.html
    rest=step1_rest
    python=step1_python %}
<!-- spec_insert_end -->

<details markdown="block">
  <summary>
    回應
  </summary>
  {: .text-delta}

```json
{
  "took" : 8,
  "timed_out" : false,
  "total" : 2,
  "updated" : 0,
  "created" : 2,
  "deleted" : 0,
  "batches" : 1,
  "version_conflicts" : 0,
  "noops" : 0,
  "retries" : {
    "bulk" : 0,
    "search" : 0
  },
  "throttled_millis" : 0,
  "requests_per_second" : -1.0,
  "throttled_until_millis" : 0,
  "failures" : [ ]
}
```
</details>

## 回應範例

成功更新對應後，會傳回以下回應：

```json
{
  "acknowledged": true
}
```

## 回應本文欄位

下表列出所有回應本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `acknowledged` | 布林值 | 表示叢集中所有相關節點是否已確認該請求。 |

## 必要權限

如果您使用安全性外掛程式，請確認您具備適當的權限：`indices:admin/mapping/put`。
