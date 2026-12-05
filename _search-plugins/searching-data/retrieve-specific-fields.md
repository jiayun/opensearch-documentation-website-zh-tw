---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
parent: Customizing search results
title: "擷取特定欄位"
nav_order: 50
---

# 擷取特定欄位

根據預設，搜尋回應中的每個命中結果都包含 `_source` 欄位，其中保存編製索引時所提供的原始 JSON 文件。傳回整份文件會增加透過網路傳輸的資料量，進而增加延遲與成本。若只要傳回您需要的欄位，請使用下列搜尋請求選項。

| 選項 | 值的來源 | 用途 |
| :--- | :--- | :--- |
| [`_source`](#using-source-filtering) | `_source` 欄位 | 傳回整份文件、文件的一部分，或完全不傳回來源。 |
| [`fields`](#specifying-the-fields-to-retrieve) | `_source` 欄位，並依索引對應加以解讀 | 以一致的格式傳回值，包括多欄位 (multi-field) 與欄位別名的值。 |
| [`docvalue_fields`](#searching-with-doc-value-fields) | [文件值（doc values）]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/doc-values/) | 不讀取 `_source` 即傳回 `keyword`、數值、`date` 和 `knn_vector` 等欄位的值。 |
| [`stored_fields`](#searching-with-stored-fields) | 以 [`store: true`]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/store/) 對應的欄位 | 傳回與 `_source` 分開儲存的值。 |
| [`script_fields`](#using-scripted-fields) | 指令碼 | 傳回針對每個命中結果計算的值。 |

您可以在一個請求中結合這些選項。由 `fields`、`docvalue_fields`、`stored_fields` 和 `script_fields` 傳回的值會出現在每個命中結果的 `fields` 物件中，且一律以陣列形式傳回。

## 範例資料

本頁的範例使用 `products` 索引。請使用下列對應建立索引。`name` 和 `brand` 欄位與 `_source` 分開儲存，而 `name` 欄位具有 `name.raw` [多欄位]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/fields/)：

```json
PUT /products
{
  "mappings": {
    "properties": {
      "name": {
        "type": "text",
        "store": true,
        "fields": {
          "raw": { "type": "keyword" }
        }
      },
      "brand": { "type": "keyword", "store": true },
      "category": { "type": "keyword" },
      "price": { "type": "double" },
      "discount_percentage": { "type": "integer" },
      "release_date": { "type": "date" },
      "restock_date": { "type": "date" },
      "description": { "type": "text" },
      "reviews": {
        "type": "nested",
        "properties": {
          "user": { "type": "keyword", "store": true },
          "rating": { "type": "integer", "store": true },
          "comment": { "type": "text" },
          "date": { "type": "date" }
        }
      },
      "supplier": {
        "properties": {
          "name": { "type": "keyword" },
          "contact_email": { "type": "keyword" },
          "city": { "type": "keyword" }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將兩項產品編製索引：

```json
POST /_bulk
{ "index": { "_index": "products", "_id": "1" } }
{ "name": "Trail running shoes", "brand": "Northpeak", "category": "Footwear", "price": 129.99, "discount_percentage": 20, "release_date": "2026-03-15", "restock_date": "2026-11-02T08:30:00Z", "description": "Lightweight shoes with a grippy outsole for rocky trails.", "reviews": [ { "user": "hiker42", "rating": 5, "comment": "Comfortable from the first run.", "date": "2026-04-02" }, { "user": "trailmix", "rating": 4, "comment": "Runs half a size small.", "date": "2026-05-10" } ], "supplier": { "name": "Summit Supply", "contact_email": "orders@summitsupply.example.com", "city": "Denver" } }
{ "index": { "_index": "products", "_id": "2" } }
{ "name": "Insulated water bottle", "brand": "Coldline", "category": "Accessories", "price": 34.5, "discount_percentage": 10, "release_date": "2025-09-01", "restock_date": "2026-10-20T14:00:00Z", "description": "Double-walled steel bottle that keeps drinks cold for 24 hours.", "reviews": [ { "user": "commuter7", "rating": 5, "comment": "No leaks in my bag.", "date": "2025-10-12" } ], "supplier": { "name": "Harbor Goods", "contact_email": "sales@harborgoods.example.com", "city": "Portland" } }
```
{% include copy-curl.html %}

<!-- vale off -->
## 停用 _source
<!-- vale on -->

若要從回應中排除 `_source` 欄位，請在搜尋請求中將 `_source` 設為 `false`：

```json
GET /products/_search
{
  "_source": false,
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

由於請求未選取任何欄位，每個命中結果只包含 `_index`、`_id` 和 `_score` 中繼資料欄位：

```json
{
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0
      }
    ]
  }
}
```

您也可以在索引對應中停用 `_source` 欄位，讓 OpenSearch 完全不儲存該欄位。在此情況下，您只能使用 `docvalue_fields` 或 `stored_fields` 擷取欄位值。若在對應中停用 `_source` 欄位，OpenSearch 會拒絕使用 `fields` 參數的請求。如需更多資訊，請參閱 [Source 中繼資料欄位]({{site.url}}{{site.baseurl}}/mappings/metadata-fields/source/)。

## 使用來源篩選

來源篩選 (source filtering) 可控制每個命中結果中要包含 `_source` 欄位的哪些部分。若只要傳回部分欄位，請將 `_source` 設為欄位名稱、萬用字元模式，或由欄位名稱與模式組成的陣列。下列請求只傳回 `name` 和 `price` 欄位：

```json
GET /products/_search
{
  "_source": ["name", "price"],
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

回應包含每項產品經過篩選的來源：

```json
{
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "price": 129.99,
          "name": "Trail running shoes"
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "price": 34.5,
          "name": "Insulated water bottle"
        }
      }
    ]
  }
}
```

指定物件欄位（例如 `supplier`）會傳回該物件及其所有子欄位。`supplier.*` 模式會傳回相同的結果。

您也可以在請求 URL 中使用 `_source`、`_source_includes` 和 `_source_excludes` 查詢參數篩選來源。例如，`GET /products/_search?_source=name,price` 會傳回與前一個請求相同的欄位。如需更多資訊，請參閱 [搜尋 API]({{site.url}}{{site.baseurl}}/api-reference/search-apis/search/)。

### 使用來源篩選排除欄位

若要傳回除了部分欄位以外的整個來源，請指定包含 `excludes` 陣列的物件。下列請求會傳回 `description` 和 `reviews` 以外的所有欄位：

```json
GET /products/_search
{
  "_source": {
    "excludes": ["description", "reviews"]
  },
  "query": {
    "term": {
      "brand": "Coldline"
    }
  }
}
```
{% include copy-curl.html %}

回應包含其餘欄位：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "release_date": "2025-09-01",
          "price": 34.5,
          "supplier": {
            "city": "Portland",
            "name": "Harbor Goods",
            "contact_email": "sales@harborgoods.example.com"
          },
          "name": "Insulated water bottle",
          "discount_percentage": 10,
          "restock_date": "2026-10-20T14:00:00Z",
          "category": "Accessories",
          "brand": "Coldline"
        }
      }
    ]
  }
}
```

### 在同一個搜尋中包含與排除欄位

若要傳回欄位的子集，再從該子集中移除部分欄位，請同時指定 `includes` 和 `excludes` 陣列。如果某個欄位同時符合兩個陣列中的模式，OpenSearch 會排除該欄位。如果同一個項目同時出現在兩個陣列中，OpenSearch 會拒絕該請求。

下列請求會傳回 `name`、`price`、`reviews` 和 `supplier` 欄位，但會移除評論內容與供應商的聯絡電子郵件：

```json
GET /products/_search
{
  "_source": {
    "includes": ["name", "price", "reviews.*", "supplier.*"],
    "excludes": ["reviews.comment", "supplier.contact_email"]
  },
  "query": {
    "term": {
      "category": "Footwear"
    }
  }
}
```
{% include copy-curl.html %}

回應包含所包含的欄位，但不含被排除的子欄位：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "reviews": [
            {
              "date": "2026-04-02",
              "rating": 5,
              "user": "hiker42"
            },
            {
              "date": "2026-05-10",
              "rating": 4,
              "user": "trailmix"
            }
          ],
          "price": 129.99,
          "supplier": {
            "city": "Denver",
            "name": "Summit Supply"
          },
          "name": "Trail running shoes"
        }
      }
    ]
  }
}
```

### 來源篩選的限制

來源篩選會比對原始 JSON 文件中的欄位名稱，因此無法傳回 OpenSearch 在編製索引期間衍生的值。多重欄位 (multi-field)、[欄位別名]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/alias/)，以及由 [`copy_to`]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/copy-to/) 填入的欄位都不屬於來源的一部分。例如，針對 `"_source": ["name.raw"]` 的請求會為每個命中結果傳回空的 `_source` 物件。若要擷取這些值，請使用 [`fields`](#specifying-the-fields-to-retrieve) 參數。

即使請求只要求少數幾個欄位，OpenSearch 仍會載入並剖析整份來源文件，因此來源篩選可減少網路傳輸量，但無法減少磁碟讀取。若要直接從索引讀取個別欄位，請使用 [`docvalue_fields`](#searching-with-doc-value-fields) 或 [`stored_fields`](#searching-with-stored-fields)。

## 指定要擷取的欄位

`fields` 參數會依據索引對應傳回欄位值。OpenSearch 會從 `_source` 欄位讀取這些值，並在每個命中結果的 `fields` 物件中傳回。由於這些值是依據對應來解譯，因此 `fields` 參數可以傳回多重欄位和[欄位別名]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/alias/)的值，而這是來源篩選無法傳回的。

請指定由欄位名稱或萬用字元模式組成的陣列。下列請求會擷取 `brand` 和 `price` 欄位，以及所有符合 `name*` 模式的欄位：

```json
GET /products/_search
{
  "_source": false,
  "fields": ["brand", "name*", "price"],
  "query": {
    "term": {
      "brand": "Northpeak"
    }
  }
}
```
{% include copy-curl.html %}

`name*` 模式同時符合 `name` 欄位及其 `name.raw` 多重欄位：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "fields": {
          "name.raw": [
            "Trail running shoes"
          ],
          "price": [
            129.99
          ],
          "name": [
            "Trail running shoes"
          ],
          "brand": [
            "Northpeak"
          ]
        }
      }
    ]
  }
}
```

`fields` 參數不會傳回中繼資料欄位（例如 `_id`），也不會傳回未對應的欄位。如果某個欄位在文件中沒有值，該欄位就會從該命中結果中省略。

您也可以使用 `fields` 參數擷取衍生欄位的值。如需更多資訊，請參閱[擷取欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/derived/#retrieving-fields)。

### 以自訂格式擷取欄位

若要變更傳回值的格式，請指定一個包含 `field` 名稱和 `format` 的物件。對於 `date` 欄位，格式為[日期格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#formats)。數值欄位在 `fields` 參數中不接受格式設定。若要格式化數值，請使用 [`docvalue_fields`](#using-wildcards-and-custom-formats-with-doc-value-fields)。

下列請求會以 `yyyy-MM-dd` 格式傳回 `restock_date` 欄位：

```json
GET /products/_search
{
  "_source": false,
  "fields": [
    {
      "field": "restock_date",
      "format": "yyyy-MM-dd"
    }
  ],
  "query": {
    "term": {
      "brand": "Northpeak"
    }
  }
}
```
{% include copy-curl.html %}

回應包含格式化後的日期：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "fields": {
          "restock_date": [
            "2026-11-02"
          ]
        }
      }
    ]
  }
}
```

## 使用文件值欄位進行搜尋

`docvalue_fields` 參數會從[文件值 (doc values)]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/doc-values/) 傳回欄位值。文件值是 OpenSearch 用於排序與彙總的單欄式磁碟上結構。讀取文件值不需要載入並剖析 `_source`，因此此參數能有效率地傳回少數具有文件值的欄位，例如 `keyword`、數值和 `date` 欄位。傳回的值會與文件值中儲存的形式相同。例如，即使原始文件只包含日期，`date` 值仍會以完整的日期時間格式傳回。

由於 `text` 欄位沒有文件值，除非該欄位已啟用[欄位資料 (field data)]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/field-data/)，否則 OpenSearch 會拒絕針對 `text` 欄位的 `docvalue_fields` 請求。如果已啟用欄位資料，OpenSearch 會將該欄位的詞彙載入堆積記憶體中的欄位資料快取以便傳回，這會增加記憶體用量。傳回的值是經過分析的詞彙，例如 `["great", "tent"]`。若要傳回 `text` 欄位的原始文字，請使用 `fields` 參數或 `_source`。
{: .warning}

下列請求會從文件值擷取 `brand` 和 `release_date` 欄位：

```json
GET /products/_search
{
  "_source": false,
  "docvalue_fields": ["brand", "release_date"],
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

回應包含每項產品的文件值：

```json
{
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "fields": {
          "release_date": [
            "2026-03-15T00:00:00.000Z"
          ],
          "brand": [
            "Northpeak"
          ]
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "fields": {
          "release_date": [
            "2025-09-01T00:00:00.000Z"
          ],
          "brand": [
            "Coldline"
          ]
        }
      }
    ]
  }
}
```

根據預設，一個請求最多可指定 100 個 `docvalue_fields`。若要變更此限制，請更新 `index.max_docvalue_fields_search` 索引設定。如需更多資訊，請參閱[索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/)。

### 搭配文件值（doc value）欄位使用萬用字元與自訂格式

`docvalue_fields` 參數接受可符合多個欄位的萬用字元模式，例如 `*_date`。若要格式化傳回的值，請指定包含 `field` 與 `format` 的物件。對於 `date` 欄位，格式為[日期格式]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#formats)。對於數值欄位，格式為 [Java `DecimalFormat`](https://docs.oracle.com/javase/8/docs/api/java/text/DecimalFormat.html) 模式，例如 `#.00`。

以下請求會以 `yyyy-MM-dd` 格式傳回兩個日期欄位，並以兩位小數傳回價格：

```json
GET /products/_search
{
  "_source": false,
  "docvalue_fields": [
    {
      "field": "*_date",
      "format": "yyyy-MM-dd"
    },
    {
      "field": "price",
      "format": "#.00"
    }
  ],
  "query": {
    "term": {
      "brand": "Coldline"
    }
  }
}
```
{% include copy-curl.html %}

回應包含格式化後的值。格式化後的數值會以字串形式傳回：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "fields": {
          "release_date": [
            "2025-09-01"
          ],
          "price": [
            "34.50"
          ],
          "restock_date": [
            "2026-10-20"
          ]
        }
      }
    ]
  }
}
```

<!-- vale off -->
### 搭配巢狀物件使用 docvalue_fields
<!-- vale on -->

最上層的 `docvalue_fields` 參數不會傳回 [`nested`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/) 物件內欄位的值。若要擷取巢狀欄位的文件值，請在 `nested` 查詢的 [`inner_hits`]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/inner-hits/) 物件中指定 `docvalue_fields`。請指定每個欄位的完整路徑，例如 `reviews.user`。

以下請求會搜尋使用者 `commuter7` 撰寫的評論，並傳回每則相符評論的 `user` 與 `date`：

```json
GET /products/_search
{
  "_source": false,
  "query": {
    "nested": {
      "path": "reviews",
      "query": {
        "term": {
          "reviews.user": "commuter7"
        }
      },
      "inner_hits": {
        "_source": false,
        "docvalue_fields": ["reviews.user", "reviews.date"]
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會在 `inner_hits` 物件中包含相符評論的文件值：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "inner_hits": {
          "reviews": {
            "hits": {
              "total": {
                "value": 1,
                "relation": "eq"
              },
              "max_score": 1.0,
              "hits": [
                {
                  "_index": "products",
                  "_id": "2",
                  "_nested": {
                    "field": "reviews",
                    "offset": 0
                  },
                  "_score": 1.0,
                  "fields": {
                    "reviews.date": [
                      "2025-10-12T00:00:00.000Z"
                    ],
                    "reviews.user": [
                      "commuter7"
                    ]
                  }
                }
              ]
            }
          }
        }
      }
    ]
  }
}
```

<!-- vale off -->
### 使用 docvalue_fields 擷取向量欄位
<!-- vale on -->
**3.7 版推出**
{: .label .label-purple }

您可以使用 `docvalue_fields` 參數，從文件值擷取 `knn_vector` 欄位。從文件值讀取向量比從 `_source` 讀取更快，因為 OpenSearch 不需要剖析完整的 `_source` 文件。

從文件值擷取 `knn_vector` 欄位支援所有向量資料類型（`float`、`byte` 與 `binary`）、所有壓縮層級，以及所有 k-NN 引擎（Lucene、Faiss 與 NMSLIB）。您可以在現有索引上使用此功能，無需重新編製索引。

如需效能調整指引，請參閱[使用文件值擷取向量]({{site.url}}{{site.baseurl}}/vector-search/performance-tuning-search/#retrieve-vectors-using-doc-values)。

下表列出支援的輸出格式。

| 格式 | 說明 |
| :--- | :--- |
| `binary`（預設） | 以 Base64 編碼的小端序（little-endian）位元組字串傳回向量。在 JSON 傳輸方面，輸送量比 `array` 格式提升約 2 倍，並可將回應酬載大小減少 30--40%。 |
| `array` | 以 JSON 數值陣列傳回向量。 |

若要使用 `docvalue_fields` 擷取向量欄位，請依照下列步驟操作：

1. 建立包含 `knn_vector` 欄位的索引：

    ```json
    PUT /my-vector-index
    {
      "settings": {
        "index.knn": true
      },
      "mappings": {
        "properties": {
          "my_vector": {
            "type": "knn_vector",
            "dimension": 4
          },
          "title": {
            "type": "text"
          }
        }
      }
    }
    ```
    {% include copy-curl.html %}

2. 將文件編製索引：

    ```json
    POST /my-vector-index/_doc/1
    {
      "my_vector": [1.0, 2.0, 3.0, 4.0],
      "title": "Sample document"
    }
    ```
    {% include copy-curl.html %}

3. 以預設的 `binary` 格式擷取向量：

    ```json
    GET /my-vector-index/_search
    {
      "_source": false,
      "docvalue_fields": ["my_vector"],
      "query": {
        "knn": {
          "my_vector": {
            "vector": [1.0, 2.0, 3.0, 4.0],
            "k": 5
          }
        }
      }
    }
    ```
    {% include copy-curl.html %}

    回應會以 Base64 編碼字串的形式包含向量：

    ```json
    {
      "hits": {
        "total": {
          "value": 1,
          "relation": "eq"
        },
        "max_score": 1.0,
        "hits": [
          {
            "_index": "my-vector-index",
            "_id": "1",
            "_score": 1.0,
            "fields": {
              "my_vector": [
                "AACAPwAAAEAAAEBAAACAQA=="
              ]
            }
          }
        ]
      }
    }
    ```

4. 若要以 JSON 數值陣列的形式擷取向量，請指定 `array` 格式：

    ```json
    GET /my-vector-index/_search
    {
      "_source": false,
      "docvalue_fields": [
        {
          "field": "my_vector",
          "format": "array"
        }
      ],
      "query": {
        "knn": {
          "my_vector": {
            "vector": [1.0, 2.0, 3.0, 4.0],
            "k": 5
          }
        }
      }
    }
    ```
    {% include copy-curl.html %}

    回應會以數值陣列的形式包含向量：

    ```json
    {
      "hits": {
        "total": {
          "value": 1,
          "relation": "eq"
        },
        "max_score": 1.0,
        "hits": [
          {
            "_index": "my-vector-index",
            "_id": "1",
            "_score": 1.0,
            "fields": {
              "my_vector": [
                [1.0, 2.0, 3.0, 4.0]
              ]
            }
          }
        ]
      }
    }
    ```

若要在從文件值擷取向量的同時，從 `_source` 擷取其他文件欄位，請將向量欄位從 `_source` 中排除：

```json
GET /my-vector-index/_search
{
  "_source": {
    "excludes": ["my_vector"]
  },
  "docvalue_fields": [
    {
      "field": "my_vector",
      "format": "array"
    }
  ],
  "query": {
    "knn": {
      "my_vector": {
        "vector": [1.0, 2.0, 3.0, 4.0],
        "k": 5
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會在 `_source` 中包含 `title` 欄位，並在 `fields` 物件中包含向量：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "my-vector-index",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "title": "Sample document"
        },
        "fields": {
          "my_vector": [
            [1.0, 2.0, 3.0, 4.0]
          ]
        }
      }
    ]
  }
}
```

## 使用儲存欄位進行搜尋

OpenSearch 會將原始文件儲存在 `_source` 欄位中。您也可以在欄位對應中將 [`store`]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/store/) 設為 `true`，將個別欄位另外儲存。`stored_fields` 參數會傳回這些儲存欄位的值，而不需載入 `_source`。當文件很大，而您經常只需要少數幾個小欄位時，另外儲存欄位會很有用。每個儲存欄位都會佔用額外的磁碟空間，因此在大多數使用案例中，來源篩選就已足夠。

在[範例資料](#example-data)中，`name` 和 `brand` 欄位為儲存欄位。下列請求會擷取這些欄位：

```json
GET /products/_search
{
  "_source": false,
  "stored_fields": ["name", "brand"],
  "query": {
    "match_all": {}
  }
}
```
{% include copy-curl.html %}

回應包含每項產品的儲存值：

```json
{
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "fields": {
          "name": [
            "Trail running shoes"
          ],
          "brand": [
            "Northpeak"
          ]
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "fields": {
          "name": [
            "Insulated water bottle"
          ],
          "brand": [
            "Coldline"
          ]
        }
      }
    ]
  }
}
```

請注意下列關於 `stored_fields` 參數的事項：

- 當請求指定 `stored_fields` 時，除非請求同時指定 `_source` 參數，否則回應不會包含 `_source`。
- 若要傳回所有儲存欄位，請將 `stored_fields` 設為 `"*"`。
- 若只要傳回命中中繼資料（例如 `_index` 和 `_id`），而不傳回 `_source` 或任何儲存欄位，請將 `stored_fields` 設為空陣列（`[]`）。
- 如果您請求未儲存的欄位，OpenSearch 會在回應中省略該欄位，而不會傳回錯誤。
- 儲存欄位的值會以陣列形式傳回。中繼資料欄位（例如 `_routing`）則會在命中層級以單一值傳回。
- 您只能請求葉欄位，例如 `supplier.city`。OpenSearch 會拒絕指定物件欄位（例如 `supplier`）的請求。

若要完全停用儲存欄位，請將 `stored_fields` 設為 `_none_`。如此一來，每個命中都不會包含任何儲存欄位、`_source` 和 `_id`。OpenSearch 會拒絕將 `stored_fields` 設為 `_none_` 且同時請求 `_source` 的請求。
{: .note}

### 搜尋含巢狀物件的儲存欄位

頂層的 `stored_fields` 參數不會傳回 `nested` 物件內欄位的任何值。若要擷取儲存的巢狀欄位，請在 `nested` 查詢的 [`inner_hits`]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/inner-hits/) 物件中指定 `stored_fields`。請指定每個欄位的完整路徑，例如 `reviews.user`。

下列請求會搜尋評分為 `4` 的評論，並傳回每則相符評論的儲存 `user` 和 `rating` 欄位：

```json
GET /products/_search
{
  "_source": false,
  "query": {
    "nested": {
      "path": "reviews",
      "query": {
        "term": {
          "reviews.rating": 4
        }
      },
      "inner_hits": {
        "stored_fields": ["reviews.user", "reviews.rating"]
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會在 `inner_hits` 物件中包含相符評論的儲存欄位：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "inner_hits": {
          "reviews": {
            "hits": {
              "total": {
                "value": 1,
                "relation": "eq"
              },
              "max_score": 1.0,
              "hits": [
                {
                  "_index": "products",
                  "_id": "1",
                  "_nested": {
                    "field": "reviews",
                    "offset": 1
                  },
                  "_score": 1.0,
                  "fields": {
                    "reviews.user": [
                      "trailmix"
                    ],
                    "reviews.rating": [
                      4
                    ]
                  }
                }
              ]
            }
          }
        }
      }
    ]
  }
}
```

## 使用指令碼欄位

`script_fields` 參數會傳回指令碼針對每個命中計算出的值。`script_fields` 中的每個項目都會指定傳回欄位的名稱，以及包含下列欄位的物件。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `script` | 物件 | 必要。計算值的指令碼。使用 `params` 物件將變數傳遞給指令碼。如需詳細資訊，請參閱[指令碼]({{site.url}}{{site.baseurl}}/scripting/)。 |
| `ignore_failure` | 布林值 | 若為 `true`，指令碼執行失敗的命中會在不含指令碼欄位的情況下傳回。若為 `false`，指令碼失敗會導致請求失敗。預設值為 `false`。 |

根據預設，一個請求最多可指定 32 個 `script_fields`。若要變更此限制，請更新 `index.max_script_fields` 索引設定。如需詳細資訊，請參閱[索引設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index-settings/)。

下列請求會傳回兩個指令碼欄位。`discounted_price` 欄位會將產品的折扣套用至其價格。`price_with_tax` 欄位會使用 `tax_rate` 參數計算含稅價格，並四捨五入至小數點後兩位：

```json
GET /products/_search
{
  "_source": ["name", "price", "discount_percentage"],
  "query": {
    "term": {
      "category": "Footwear"
    }
  },
  "script_fields": {
    "discounted_price": {
      "script": {
        "lang": "painless",
        "source": "doc['price'].value * (100 - doc['discount_percentage'].value) / 100"
      }
    },
    "price_with_tax": {
      "script": {
        "lang": "painless",
        "source": "Math.round(doc['price'].value * (1 + params.tax_rate) * 100) / 100.0",
        "params": {
          "tax_rate": 0.08
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會在 `fields` 物件中包含指令碼欄位：

```json
{
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "price": 129.99,
          "name": "Trail running shoes",
          "discount_percentage": 20
        },
        "fields": {
          "price_with_tax": [
            140.39
          ],
          "discounted_price": [
            103.992
          ]
        }
      }
    ]
  }
}
```

指令碼可透過兩種方式存取欄位值：

- `doc['<field>'].value` 會從文件值讀取值。這種方式速度快，但僅適用於具有文件值的欄位，例如 `keyword`、數值和 `date` 欄位，或已啟用欄位資料的 `text` 欄位。
- `params['_source']['<field>']` 會從文件的 `_source` 讀取值。這種方式適用於任何欄位，包括 `text` 欄位，但速度較慢，因為 OpenSearch 必須載入並剖析每份文件的來源。

例如，`name` 欄位對應為 `text`，因此無法使用 `doc['name']`。下列請求會使用 `params['_source']` 計算每個產品名稱的長度：

```json
GET /products/_search
{
  "_source": false,
  "script_fields": {
    "name_length": {
      "script": {
        "source": "params['_source']['name'].length()"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含每個產品名稱的長度：

```json
{
  "hits": {
    "total": {
      "value": 2,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "products",
        "_id": "1",
        "_score": 1.0,
        "fields": {
          "name_length": [
            19
          ]
        }
      },
      {
        "_index": "products",
        "_id": "2",
        "_score": 1.0,
        "fields": {
          "name_length": [
            22
          ]
        }
      }
    ]
  }
}
```
