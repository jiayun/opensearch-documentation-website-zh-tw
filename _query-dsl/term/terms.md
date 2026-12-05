---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Terms 查詢"
parent: Term-level queries
nav_order: 20
---

# Terms 查詢

使用 `terms` 查詢，可在同一個欄位中搜尋多個詞彙。只要文件的欄位值與陣列中的任一詞彙完全相符，該文件即為相符。

例如，下列查詢會搜尋 ID 為 `61809` 和 `61810` 的台詞：

```json
GET shakespeare/_search
{
  "query": {
    "terms": {
      "line_id": [
        "61809",
        "61810"
      ]
    }
  }
}
```
{% include copy-curl.html %}

回應包含這兩份相符的文件：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 19,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "61808",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 61809,
          "play_name": "Merchant of Venice",
          "speech_number": 33,
          "line_number": "1.3.115",
          "speaker": "SHYLOCK",
          "text_entry": "Go to, then; you come to me, and you say"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "61809",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 61810,
          "play_name": "Merchant of Venice",
          "speech_number": 33,
          "line_number": "1.3.116",
          "speaker": "SHYLOCK",
          "text_entry": "Shylock, we would have moneys: you say so;"
        }
      }
    ]
  }
}
```
</details>

根據預設，`terms` 查詢最多可包含 65,536 個詞彙。若要變更詞彙數量上限，請更新 `index.max_terms_count` 索引設定。如需詳細資訊，請參閱[動態索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/#dynamic-index-settings)。

為了提升查詢效能，請以排序後的順序（依 UTF-8 位元組值遞增排序）傳遞包含詞彙的長陣列。
{: .tip}

系統不保證能對 `terms` 查詢的結果進行[醒目提示]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/highlight/)，這取決於醒目提示器類型以及查詢中的詞彙數量。
{: .note}

## 參數

此查詢接受欄位名稱（`<field>`）作為頂層參數。`<field>` 為必要項目，可接受詞彙陣列或[詞彙查找](#terms-lookup)物件：

```json
GET _search
{
  "query": {
    "terms": {
      "<field>": [ "<term1>", "<term2>", ... ],
      "boost": 1.0
    }
  }
}
```
{% include copy-curl.html %}

此查詢接受下列參數。

參數 | 資料類型 | 說明
:--- | :--- | :---
`<field>` | 陣列或物件 | 必要。要搜尋的欄位，以詞彙陣列或詞彙查找物件指定。只有當文件的欄位值與至少一個詞彙完全相符（包括正確的空格與大小寫）時，該文件才會出現在結果中。`terms` 查詢僅接受一個欄位。
`boost` | 浮點數 | 浮點數值，用於指定此欄位對相關性分數的權重。大於 1.0 的值會提高該欄位的相關性。介於 0.0 與 1.0 之間的值會降低該欄位的相關性。預設值為 1.0。
`_name` | 字串 | 用於查詢標記的查詢名稱。如需詳細資訊，請參閱[具名查詢]({{site.url}}{{site.baseurl}}/query-dsl/named-queries/)。
`value_type` | 字串 | 用於篩選的值的類型。有效值為 `default` 和 `bitmap`。預設值為 `default`。如需詳細資訊，請參閱[點陣圖篩選](#bitmap-filtering)。

## 詞彙查找

詞彙查找（terms lookup）會從另一個索引（或同一個索引）的文件中擷取欄位值，並將這些值作為搜尋詞彙。您可以使用詞彙查找來搜尋大量詞彙，而不必在查詢中逐一列出。您可以依[文件 ID](#example-looking-up-terms-by-document-id) 或依[查詢](#terms-lookup-by-query)選取要從中擷取值的文件。

除非您將 `store` 設為 `true`，否則詞彙查找會從查找文件的 `_source` 讀取欄位值，因此查找索引中必須啟用 `_source` 欄位。`_source` 欄位預設為啟用。

依文件 ID 查找詞彙時，OpenSearch 會嘗試從本機資料節點上的分片擷取文件。若查找索引只有單一主要分片，且在所有適用的資料節點上都有副本，即可減少網路流量。

### 詞彙查找參數

下表列出詞彙查找參數。

參數 | 資料類型 | 說明
:--- | :--- | :---
`index` | 字串 | 必要。要從中擷取欄位值的索引名稱。
`path` | 字串 | 必要。要從中擷取欄位值的欄位名稱。請使用點路徑表示法指定巢狀欄位。
`id` | 字串 | 要從中擷取欄位值的文件 ID。必須指定 `id` 或 `query` 其中之一，但不能同時指定兩者。
`query` | 物件 | 用於選取要從中擷取欄位值之文件的查詢。必須指定 `id` 或 `query` 其中之一，但不能同時指定兩者。如需詳細資訊，請參閱[依查詢進行詞彙查找](#terms-lookup-by-query)。
`routing` | 字串 | 要從中擷取欄位值之文件的自訂路由值。若文件編製索引時提供了自訂路由值，則此參數為必要。僅在您指定 `id` 時適用。
`store` | 布林值 | 若為 `true`，則從儲存欄位而非 `_source` 擷取值。該欄位的對應必須將 `store` 設為 `true`。預設值為 `false`。

### 範例：依文件 ID 查找詞彙

建立一個包含學生資料的索引，並將 `student_id` 對應為 `keyword`：

```json
PUT students
{
  "mappings": {
    "properties": {
      "student_id": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

接著，將三份對應學生的文件編製索引：

```json
PUT students/_doc/1
{
  "name": "Jane Doe",
  "student_id" : "111"
}
```
{% include copy-curl.html %}

```json
PUT students/_doc/2
{
  "name": "Mary Major",
  "student_id" : "222"
}
```
{% include copy-curl.html %}

```json
PUT students/_doc/3
{
  "name": "John Doe",
  "student_id" : "333"
}
```
{% include copy-curl.html %}

建立另一個包含課程資訊的索引，其中包括課程名稱，以及由選修該課程之學生 ID 所組成的陣列：

```json
PUT classes/_doc/101
{
  "name": "CS101",
  "enrolled" : ["111" , "222"]
}
```
{% include copy-curl.html %}

若要搜尋選修 `CS101` 課程的學生，請指定課程文件的索引與 ID，以及包含詞彙的欄位：

```json
GET students/_search
{
  "query": {
    "terms": {
      "student_id": {
        "index": "classes",
        "id": "101",
        "path": "enrolled"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 `students` 索引中的文件，這些文件對應的每位學生，其 ID 都與 `enrolled` 陣列中的某個值相符：

```json
{
  "took": 19,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "students",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Jane Doe",
          "student_id": "111"
        }
      },
      {
        "_index": "students",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Mary Major",
          "student_id": "222"
        }
      }
    ]
  }
}
```

### 範例：在物件欄位中查找詞彙

若要查找儲存在物件內部欄位中的詞彙，請使用點標記法指定該欄位的完整路徑。將下列文件編製索引至 `classes` 索引：

```json
PUT classes/_doc/102
{
  "name": "CS102",
  "enrolled_students" : {
    "id_list" : ["111" , "333"]
  }
}
```
{% include copy-curl.html %}

若要搜尋已註冊 `CS102` 的學生，請在 `path` 參數中指定 `enrolled_students.id_list`：

```json
GET students/_search
{
  "query": {
    "terms": {
      "student_id": {
        "index": "classes",
        "id": "102",
        "path": "enrolled_students.id_list"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含符合的文件：

```json
{
  "took": 8,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "students",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Jane Doe",
          "student_id": "111"
        }
      },
      {
        "_index": "students",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "John Doe",
          "student_id": "333"
        }
      }
    ]
  }
}
```

## 依查詢進行詞彙查找
**3.2 版引入**
{: .label .label-purple}

若要從多份文件收集詞彙，請在詞彙查找物件中提供 `query`，以取代 `id`。OpenSearch 會在查找索引上執行該查詢，從所有符合的文件中收集 `path` 欄位的值，並將這些值作為搜尋詞彙。如需參數清單，請參閱[詞彙查找參數](#terms-lookup-parameters)。

無論欄位包含單一值或陣列，OpenSearch 都會從每份符合的文件中收集該欄位的所有值。這些值會合併為一份清單，並移除重複項目。欄位不存在、為 `null` 或為空陣列的文件不會提供任何值。如果查找查詢沒有符合任何文件，或符合的文件都不包含該欄位，`terms` 查詢將不會符合任何文件。

查找查詢預設最多可符合 1,024 份文件。此限制取三項設定中的最小值：查找索引的 `index.max_terms_count` 與 `index.max_result_window` 設定，以及 `indices.query.bool.max_clause_count` 叢集設定。如果查找查詢符合的文件數超過此限制，請求就會失敗，以避免查詢以不完整的詞彙清單執行。
{: .important}

### 範例：依查詢查找詞彙

首先，建立一個名為 `users` 的索引，其中包含使用者資訊：

```json
PUT /users
{
  "mappings": {
    "properties": {
      "username": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

將使用者資料新增至索引：

```json
PUT users/_doc/u1
{ "username": "alice" }
```
{% include copy-curl.html %}

```json
PUT users/_doc/u2
{ "username": "bob" }
```
{% include copy-curl.html %}

```json
PUT users/_doc/u3
{ "username": "carol" }
```
{% include copy-curl.html %}

```json
PUT users/_doc/u4
{ "username": "dave" }
```
{% include copy-curl.html %}

接著，建立一個包含群組成員資格的索引：

```json
PUT groups
{
  "mappings": {
    "properties": {
      "group": { "type": "keyword" },
      "members": { "type": "keyword" }
    }
  }
}
```
{% include copy-curl.html %}

將群組成員資格資料新增至索引：

```json
PUT groups/_doc/1
{
  "group": "g1",
  "members": ["alice", "bob"]
}
```
{% include copy-curl.html %}

```json
PUT groups/_doc/2
{
  "group": "g1",
  "members": "carol"
}
```
{% include copy-curl.html %}

```json
PUT groups/_doc/3
{
  "group": "g1"
}
```
{% include copy-curl.html %}

```json
PUT groups/_doc/4
{
  "group": "g1",
  "members": []
}
```
{% include copy-curl.html %}

```json
PUT groups/_doc/5
{
  "group": "g1",
  "members": null
}
```
{% include copy-curl.html %}

```json
PUT groups/_doc/6
{
  "group": "g2",
  "members": "carol"
}
```
{% include copy-curl.html %}

若要在 `users` 索引中搜尋屬於 `g1` 群組成員的所有使用者，請使用下列請求：

```json
GET /users/_search
{
  "query": {
    "terms": {
      "username": {
        "index": "groups",
        "path": "members",
        "query": {
          "term": { "group": "g1" }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

查找查詢符合 `groups` 索引中的文件 1--5。文件 1 提供 `alice` 與 `bob`，文件 2 提供 `carol`，而文件 3--5 因其 `members` 欄位不存在、為空或為 `null`，因此不提供任何值。文件 6 屬於 `g2` 群組，因此不會被使用。產生的詞彙為 `alice`、`bob` 與 `carol`，回應包含符合的使用者：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 9,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "users",
        "_id": "u1",
        "_score": 1.0,
        "_source": {
          "username": "alice"
        }
      },
      {
        "_index": "users",
        "_id": "u2",
        "_score": 1.0,
        "_source": {
          "username": "bob"
        }
      },
      {
        "_index": "users",
        "_id": "u3",
        "_score": 1.0,
        "_source": {
          "username": "carol"
        }
      }
    ]
  }
}
```
</details>

## 點陣圖篩選
**2.17 版引入**
{: .label .label-purple }

當 `terms` 查詢包含非常大量的詞彙（約 10,000 個以上）時，傳送與處理這些詞彙所產生的網路與記憶體負擔可能會使查詢效率低落。在此情況下，您可以將詞彙編碼為 [roaring bitmap](https://github.com/RoaringBitmap/RoaringBitmap)，並使用該點陣圖進行篩選。點陣圖篩選適用於 `integer` 與 `long` 欄位。

下列範例假設您有兩個索引：`products` 索引包含某公司販售的所有產品，`customers` 索引則儲存代表擁有特定產品之客戶的篩選條件。

首先，建立 `products` 索引，並將 `product_id` 對應為 `integer`：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "product_id": { "type": "integer" }
    }
  }
}
```
{% include copy-curl.html %}

接著，將四份對應於產品的文件編製索引：

```json
PUT /products/_doc/1
{
  "name": "Product 1",
  "product_id" : 111
}
```
{% include copy-curl.html %}

```json
PUT /products/_doc/2
{
  "name": "Product 2",
  "product_id" : 222
}
```
{% include copy-curl.html %}

```json
PUT /products/_doc/3
{
  "name": "Product 3",
  "product_id" : 333
}
```
{% include copy-curl.html %}

```json
PUT /products/_doc/4
{
  "name": "Product 4",
  "product_id" : 444
}
```
{% include copy-curl.html %}

若要儲存客戶點陣圖篩選條件，您需要在 `customers` 索引中建立 `customer_filter` [二進位欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/binary/)。將 `store` 指定為 `true` 以儲存該欄位：

```json
PUT /customers
{
  "mappings": {
    "properties": {
      "customer_filter": {
        "type": "binary",
        "store": true
      }
    }
  }
}
```
{% include copy-curl.html %}

為每位客戶產生一個點陣圖，代表該客戶擁有之產品的 ID。此點陣圖會編碼該客戶的篩選條件。在此範例中，客戶 `customer123` 擁有產品 `111`、`222` 與 `333`。

下列 Python 指令碼使用 [PyRoaringBitMap](https://github.com/Ezibenroc/PyRoaringBitMap) 程式庫（執行 `pip install pyroaring` 即可安裝）建立點陣圖，將其序列化，並使用 [Base64](https://en.wikipedia.org/wiki/Base64) 進行編碼：

```python
from pyroaring import BitMap
import base64

# Create a bitmap, serialize it into a byte string, and encode into Base64
bm = BitMap([111, 222, 333]) # product ids owned by a customer
encoded = base64.b64encode(BitMap.serialize(bm))

# Convert the Base64-encoded bytes to a string for storage or transmission
encoded_bm_str = encoded.decode('utf-8')

# Print the encoded bitmap
print(f"Encoded Bitmap: {encoded_bm_str}")
```
{% include copy.html %}

此指令碼會輸出下列內容：

```text
Encoded Bitmap: OjAAAAEAAAAAAAIAEAAAAG8A3gBNAQ==
```

對於 `long` 欄位，請以可攜式 64 位元 Roaring 格式序列化點陣圖，例如使用 PyRoaringBitMap 的 `BitMap64` 類別。
{: .note}

接著，將客戶篩選條件編製索引至 `customers` 索引。篩選條件的文件 ID 與對應客戶的 ID 相同（在此範例中為 `customer123`）。`customer_filter` 欄位包含您為此客戶產生的點陣圖：

```json
POST customers/_doc/customer123
{
  "customer_filter": "OjAAAAEAAAAAAAIAEAAAAG8A3gBNAQ=="
}
```
{% include copy-curl.html %}

現在，您可以在 `products` 索引上執行 `terms` 查詢，以在 `customers` 索引中查找特定客戶。由於您查找的是已儲存欄位而非 `_source`，請將 `store` 設為 `true`。將 `value_type` 設為 `bitmap`，以指定查找到的值為點陣圖：

```json
GET /products/_search
{
  "query": {
    "terms": {
      "product_id": {
        "index": "customers",
        "id": "customer123",
        "path": "customer_filter",
        "store": true
      },
      "value_type": "bitmap"
    }
  }
}
```
{% include copy-curl.html %}

回應包含該客戶擁有的三項產品：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 120,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Product 1",
          "product_id": 111
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Product 2",
          "product_id": 222
        }
      },
      {
        "_index": "products",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "Product 3",
          "product_id": 333
        }
      }
    ]
  }
}
```
</details>

您也可以在 `terms` 查詢中，以單一元素陣列的形式直接傳遞點陣圖。例如，下列查詢傳遞 `customer123` 的點陣圖：

```json
GET /products/_search
{
  "query": {
    "terms": {
      "product_id": [
        "OjAAAAEAAAAAAAIAEAAAAG8A3gBNAQ=="
      ],
      "value_type": "bitmap"
    }
  }
}
```
{% include copy-curl.html %}

回應包含相同的三項產品：

<details markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  "took": 3,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 3,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "name": "Product 1",
          "product_id": 111
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "name": "Product 2",
          "product_id": 222
        }
      },
      {
        "_index": "products",
        "_id": "3",
        "_score": 1.0,
        "_source": {
          "name": "Product 3",
          "product_id": 333
        }
      }
    ]
  }
}
```
</details>
