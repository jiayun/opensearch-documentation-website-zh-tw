---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "摺疊混合查詢結果"
parent: Hybrid search
grand_parent: AI search
has_children: false
nav_order: 35
---

# 摺疊混合查詢結果
**導入於 3.1**
{: .label .label-purple }

`collapse` 參數可讓您依欄位將結果分組，針對每個唯一的欄位值只傳回分數最高的文件。當您想避免搜尋結果出現重複項目時，這項功能很有用。摺疊所依據的欄位必須是 `keyword` 類型或數值類型。傳回的結果數量仍受查詢中 `size` 參數的限制。

`collapse` 參數與其他混合查詢搜尋選項相容，例如 sort、explain 與分頁，並使用這些選項的標準語法。

當混合查詢以 [融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/) 執行時也支援摺疊，摺疊會套用至合併後的結果。在此模式下，若摺疊使用 `inner_hits`，或 OpenSearch 計算候選視窗之外的命中總數，則需要額外處理。OpenSearch 預設會計算命中總數。如需詳細資訊，請參閱 [效能考量]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#performance-considerations)。

在混合查詢中使用 `collapse` 時，請注意下列考量：

- `index.neural_search.hybrid_collapse_docs_per_group_per_subquery` 設定已淘汰且沒有作用。若索引組態中存在此設定，您可以安心移除。搜尋結果完全由搜尋請求中的 `size` 參數控制。
- 預設情況下，當混合查詢包含 `collapse` 參數時，OpenSearch 會對分數最高的前 `size` 份文件去除重複。因此，若多份高分文件屬於同一群組，回應中的群組數可能少於 `size`。若要傳回最多 `size` 個不同群組，請啟用 `index.neural_search.hybrid_collapse_distinct_groups_enabled` 設定。如需詳細資訊，請參閱 [傳回不同的群組](#returning-distinct-groups)。
- 彙總是在摺疊前的結果上執行，而非最終輸出。
- 分頁行為會改變：由於 `collapse` 會減少結果總數，可能影響結果在各頁的分布。若要擷取更多結果，請考慮增加分頁深度。
- 結果可能與 [`collapse` 回應處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/collapse-processor/) 傳回的結果不同，該處理器是在查詢執行後套用摺疊邏輯。

## 範例

下列範例示範如何摺疊混合查詢結果。

建立索引：

```json
PUT /bakery-items
{
  "mappings": {
    "properties": {
      "item": {
        "type": "keyword"
      },
      "category": {
        "type": "keyword"
      },
      "price": {
        "type": "float"
      },
      "baked_date": {
        "type": "date"
      }
    }
  }
}
```
{% include copy-curl.html %}

將文件匯入索引：

```json
POST /bakery-items/_bulk
{ "index": {} }
{ "item": "Chocolate Cake", "category": "cakes", "price": 15, "baked_date": "2023-07-01T00:00:00Z" }
{ "index": {} }
{ "item": "Chocolate Cake", "category": "cakes", "price": 18, "baked_date": "2023-07-04T00:00:00Z" }
{ "index": {} }
{ "item": "Vanilla Cake", "category": "cakes", "price": 12, "baked_date": "2023-07-02T00:00:00Z" }
{ "index": {} }
{ "item": "Vanilla Cake", "category": "cakes", "price": 16, "baked_date": "2023-07-03T00:00:00Z" }
{ "index": {} }
{ "item": "Vanilla Cake", "category": "cakes", "price": 17, "baked_date": "2023-07-09T00:00:00Z" }
```
{% include copy-curl.html %}

建立搜尋管線。此範例使用 `min_max` 正規化技術：

```json
PUT /_search/pipeline/norm-pipeline
{
  "description": "Normalization processor for hybrid search",
  "phase_results_processors": [
    {
      "normalization-processor": {
        "normalization": {
          "technique": "min_max"
        },
        "combination": {
          "technique": "arithmetic_mean"
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

搜尋索引，並依 `item` 欄位將搜尋結果分組：

```json
GET /bakery-items/_search?search_pipeline=norm-pipeline
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
            "must": {
              "match": {
                "category": "cakes"
              }
            }
          }
        }
      ]
    }
  },
  "collapse": {
    "field": "item"
  }
}
```
{% include copy-curl.html %}

回應會傳回折疊後的搜尋結果：

```json
"hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "bakery-items",
        "_id": "wBRPZZcB49c_2-1rYmO7",
        "_score": 1.0,
        "_source": {
          "item": "Chocolate Cake",
          "category": "cakes",
          "price": 15,
          "baked_date": "2023-07-01T00:00:00Z"
        },
        "fields": {
          "item": [
            "Chocolate Cake"
          ]
        }
      },
      {
        "_index": "bakery-items",
        "_id": "whRPZZcB49c_2-1rYmO7",
        "_score": 0.5,
        "_source": {
          "item": "Vanilla Cake",
          "category": "cakes",
          "price": 12,
          "baked_date": "2023-07-02T00:00:00Z"
        },
        "fields": {
          "item": [
            "Vanilla Cake"
          ]
        }
      }
    ]
  }
```

## 傳回不同的群組
**導入於 3.10**
{: .label .label-purple }

預設情況下，當混合查詢包含 `collapse` 參數時，OpenSearch 會保留分數最高的前 `size` 份文件，再依 `collapse` 參數指定的欄位去除重複。分數與未提供 `collapse` 參數時，相同混合查詢所傳回的分數一致。不過，若多份高分文件屬於同一群組，回應中的群組數可能少於 `size`。

例如，搜尋 [前述範例](#example) 中的 `bakery-items` 索引，並要求兩筆結果：

```json
GET /bakery-items/_search?search_pipeline=norm-pipeline
{
  "size": 2,
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
            "must": {
              "match": {
                "category": "cakes"
              }
            }
          }
        }
      ]
    }
  },
  "collapse": {
    "field": "item"
  }
}
```
{% include copy-curl.html %}

即使請求指定 `"size": 2` 且存在兩個群組，回應仍只包含一筆結果。分數最高的前兩份文件都屬於 `Chocolate Cake` 群組，因此去除重複後只剩下單一群組：

```json
"hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "bakery-items",
        "_id": "_w1VyqAB-8qXmeJq0uk4",
        "_score": 1.0,
        "_source": {
          "item": "Chocolate Cake",
          "category": "cakes",
          "price": 15,
          "baked_date": "2023-07-01T00:00:00Z"
        },
        "fields": {
          "item": [
            "Chocolate Cake"
          ]
        }
      }
    ]
  }
```

若要改為傳回分數最高的前 `size` 個不同群組，請在索引上啟用 `index.neural_search.hybrid_collapse_distinct_groups_enabled` 設定：

```json
PUT /bakery-items/_settings
{
  "index.neural_search.hybrid_collapse_distinct_groups_enabled": true
}
```
{% include copy-curl.html %}

現在執行相同搜尋時，分數最高的前兩個不同群組各會傳回一筆結果：

```json
"hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "bakery-items",
        "_id": "_w1VyqAB-8qXmeJq0uk4",
        "_score": 1.0,
        "_source": {
          "item": "Chocolate Cake",
          "category": "cakes",
          "price": 15,
          "baked_date": "2023-07-01T00:00:00Z"
        },
        "fields": {
          "item": [
            "Chocolate Cake"
          ]
        }
      },
      {
        "_index": "bakery-items",
        "_id": "AQ1VyqAB-8qXmeJq0uo4",
        "_score": 0.5,
        "_source": {
          "item": "Vanilla Cake",
          "category": "cakes",
          "price": 12,
          "baked_date": "2023-07-02T00:00:00Z"
        },
        "fields": {
          "item": [
            "Vanilla Cake"
          ]
        }
      }
    ]
  }
```

啟用 `index.neural_search.hybrid_collapse_distinct_groups_enabled` 設定後，每份傳回的文件都代表其所屬群組。針對每個子查詢，OpenSearch 會將該群組中所有文件的最佳分數指派給傳回的文件。不同子查詢的最佳分數可能來自同一群組中的不同文件。依分數遞減排序（預設）時，最佳分數是最高分；依分數遞增排序時，最佳分數是最低分。

正規化會在代表文件上執行。因此，分數可能與未提供 `collapse` 參數時，相同混合查詢所傳回的分數不同。

`index.neural_search.hybrid_collapse_distinct_groups_enabled` 設定是動態的，且每次請求都會讀取，因此在分頁搜尋的各頁之間變更此設定會產生不一致的頁面。請勿在同一請求中搜尋此設定值不同的索引。
{: .note}

## 摺疊並排序結果

若要摺疊並排序混合查詢結果，請在查詢中提供 `collapse` 與 `sort` 參數：

```json
GET /bakery-items/_search?search_pipeline=norm-pipeline
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
                "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
                "must": {
                    "match": {
                        "category": "cakes"
                    }
                }
          }
        }
      ]
    }
  },
  "collapse": {
    "field": "item"
  },
  "sort": "price"
}
```
{% include copy-curl.html %}

如需混合查詢中排序的詳細資訊，請參閱[搭配混合查詢使用排序]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/sorting/)。

在回應中，文件會依最低價格排序：

```json
"hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": null,
    "hits": [
      {
        "_index": "bakery-items",
        "_id": "whRPZZcB49c_2-1rYmO7",
        "_score": null,
        "_source": {
          "item": "Vanilla Cake",
          "category": "cakes",
          "price": 12,
          "baked_date": "2023-07-02T00:00:00Z"
        },
        "fields": {
          "item": [
            "Vanilla Cake"
          ]
        },
        "sort": [
          12.0
        ]
      },
      {
        "_index": "bakery-items",
        "_id": "wBRPZZcB49c_2-1rYmO7",
        "_score": null,
        "_source": {
          "item": "Chocolate Cake",
          "category": "cakes",
          "price": 15,
          "baked_date": "2023-07-01T00:00:00Z"
        },
        "fields": {
          "item": [
            "Chocolate Cake"
          ]
        },
        "sort": [
          15.0
        ]
      }
    ]
  }
```

## 摺疊與說明

摺疊搜尋結果時，您可以提供 `explain` 查詢參數：

```json
GET /bakery-items/_search?search_pipeline=norm-pipeline&explain=true
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
                "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
                "must": {
                    "match": {
                        "category": "cakes"
                    }
                }
          }
        }
      ]
    }
  },
  "collapse": {
    "field": "item"
  }
}
```
{% include copy-curl.html %}

回應包含每個搜尋結果評分程序的詳細資訊：

```json
"hits": {
        "total": {
            "value": 5,
            "relation": "eq"
        },
        "max_score": 1.0,
        "hits": [
            {
                "_shard": "[bakery-items][0]",
                "_node": "Jlu8P9EaQCy3C1BxaFMa_g",
                "_index": "bakery-items",
                "_id": "3ZILepcBheX09_dPt8TD",
                "_score": 1.0,
                "_source": {
                    "item": "Chocolate Cake",
                    "category": "cakes",
                    "price": 15,
                    "baked_date": "2023-07-01T00:00:00Z"
                },
                "fields": {
                    "item": [
                        "Chocolate Cake"
                    ]
                },
                "_explanation": {
                    "value": 1.0,
                    "description": "combined score of:",
                    "details": [
                        {
                            "value": 1.0,
                            "description": "ConstantScore(item:Chocolate Cake)",
                            "details": []
                        },
                        {
                            "value": 1.0,
                            "description": "ConstantScore(category:cakes)",
                            "details": []
                        }
                    ]
                }
            },
            {
                "_shard": "[bakery-items][0]",
                "_node": "Jlu8P9EaQCy3C1BxaFMa_g",
                "_index": "bakery-items",
                "_id": "35ILepcBheX09_dPt8TD",
                "_score": 0.5,
                "_source": {
                    "item": "Vanilla Cake",
                    "category": "cakes",
                    "price": 12,
                    "baked_date": "2023-07-02T00:00:00Z"
                },
                "fields": {
                    "item": [
                        "Vanilla Cake"
                    ]
                },
                "_explanation": {
                    "value": 1.0,
                    "description": "combined score of:",
                    "details": [
                        {
                            "value": 0.0,
                            "description": "ConstantScore(item:Chocolate Cake) doesn't match id 2",
                            "details": []
                        },
                        {
                            "value": 1.0,
                            "description": "ConstantScore(category:cakes)",
                            "details": []
                        }
                    ]
                }
            }
        ]
    }
```

如需在混合查詢中使用 `explain` 的詳細資訊，請參閱[混合搜尋說明]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/explain/)。

## 摺疊與分頁

您可以提供 `from` 與 `size` 參數，對摺疊後的結果進行分頁。如需混合查詢中分頁的詳細資訊，請參閱[混合查詢結果分頁]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/pagination/)。如需 `from` 與 `size` 的詳細資訊，請參閱[`from` 與 `size` 參數]({{site.url}}{{site.baseurl}}/search-plugins/searching-data/paginate/#the-from-and-size-parameters)。

在此範例中，請建立下列索引：

```json
PUT /bakery-items-pagination
{
    "settings": {
         "index.number_of_shards": 3
    },
  "mappings": {
    "properties": {
      "item": {
        "type": "keyword"
      },
      "category": {
        "type": "keyword"
      },
      "price": {
        "type": "float"
      },
      "baked_date": {
        "type": "date"
      }
    }
  }
}
```
{% include copy-curl.html %}

將下列文件匯入索引：

```json
POST /bakery-items-pagination/_bulk
{ "index": {} }
{ "item": "Chocolate Cake", "category": "cakes", "price": 15, "baked_date": "2023-07-01T00:00:00Z" }
{ "index": {} }
{ "item": "Chocolate Cake", "category": "cakes", "price": 18, "baked_date": "2023-07-02T00:00:00Z" }
{ "index": {} }
{ "item": "Vanilla Cake", "category": "cakes", "price": 12, "baked_date": "2023-07-02T00:00:00Z" }
{ "index": {} }
{ "item": "Vanilla Cake", "category": "cakes", "price": 11, "baked_date": "2023-07-04T00:00:00Z" }
{ "index": {} }
{ "item": "Ice Cream Cake", "category": "cakes", "price": 23, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Ice Cream Cake", "category": "cakes", "price": 22, "baked_date": "2023-07-10T00:00:00Z" }
{ "index": {} }
{ "item": "Carrot Cake", "category": "cakes", "price": 24, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Carrot Cake", "category": "cakes", "price": 26, "baked_date": "2023-07-21T00:00:00Z" }
{ "index": {} }
{ "item": "Red Velvet Cake", "category": "cakes", "price": 25, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Red Velvet Cake", "category": "cakes", "price": 29, "baked_date": "2023-07-30T00:00:00Z" }
{ "index": {} }
{ "item": "Cheesecake", "category": "cakes", "price": 27, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Cheesecake", "category": "cakes", "price": 34, "baked_date": "2023-07-21T00:00:00Z" }
{ "index": {} }
{ "item": "Coffee Cake", "category": "cakes", "price": 42, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Coffee Cake", "category": "cakes", "price": 41, "baked_date": "2023-07-05T00:00:00Z" }
{ "index": {} }
{ "item": "Cocunut Cake", "category": "cakes", "price": 23, "baked_date": "2023-07-09T00:00:00Z" }
{ "index": {} }
{ "item": "Cocunut Cake", "category": "cakes", "price": 32, "baked_date": "2023-07-12T00:00:00Z" }
```
{% include copy-curl.html %}

執行 `hybrid` 查詢，並指定 `from` 與 `size` 參數以對結果分頁。在下列範例中，查詢會從第六個位置（`from: 5, size: 2`）開始要求兩個結果。分頁深度設定為將每個分片限制為最多傳回 10 份文件。擷取結果後，會套用 `collapse` 參數，以便依 `item` 欄位將結果分組：

```json
GET /bakery-items-pagination/_search?search_pipeline=norm-pipeline
{
  "query": {
    "hybrid": {
      "pagination_depth": 10,
      "queries": [
        {
          "match": {
                "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
                "must": {
                    "match": {
                        "category": "cakes"
                    }
                }
          }
        }
      ]
    }
  },
  "from": 5,
  "size": 2,
  "collapse": {
    "field": "item"
  }
}
```
{% include copy-curl.html %}

回應包含摺疊結果的第六與第七個群組：

```json
"hits": {
        "total": {
            "value": 16,
            "relation": "eq"
        },
        "max_score": 1.0,
        "hits": [
            {
                "_index": "bakery-items-pagination",
                "_id": "gDayepcBIkxlgFKYda0p",
                "_score": 0.5,
                "_source": {
                    "item": "Carrot Cake",
                    "category": "cakes",
                    "price": 26,
                    "baked_date": "2023-07-21T00:00:00Z"
                },
                "fields": {
                    "item": [
                        "Carrot Cake"
                    ]
                }
            },
            {
                "_index": "bakery-items-pagination",
                "_id": "aTayepcBIkxlgFKYca15",
                "_score": 0.5,
                "_source": {
                    "item": "Cheesecake",
                    "category": "cakes",
                    "price": 27,
                    "baked_date": "2023-07-09T00:00:00Z"
                },
                "fields": {
                    "item": [
                        "Cheesecake"
                    ]
                }
            }
        ]
    }
```

## 擷取摺疊混合查詢結果的內部命中
**3.2 版導入**
{: .label .label-purple }

您可以使用 `collapse` 參數內的 `inner_hits` 參數，從每個摺疊群組擷取其他文件。

以下範例使用先前建立的 `bakery-items` 索引。此範例會搜尋蛋糕品項，依 `item` 欄位摺疊（分組）結果，並針對每個摺疊值傳回最便宜的兩個品項：

```json
GET /bakery-items/_search?search_pipeline=norm-pipeline
{
  "query": {
    "hybrid": {
      "queries": [
        {
          "match": {
            "item": "Chocolate Cake"
          }
        },
        {
          "bool": {
            "must": {
              "match": {
                "category": "cakes"
              }
            }
          }
        }
      ]
    }
  },
  "collapse": {
    "field": "item",
    "inner_hits": [
      {
        "name": "cheapest_items",
        "size": 2,
        "sort": ["price"]
      }
    ]
  }
}
```
{% include copy-curl.html %}

在回應中，主要的 `hits` 包含每個摺疊群組中分數最高的文件。`inner_hits` 包含每個群組中最便宜的兩個品項：

<details open markdown="block">
<summary>
    回應
</summary>
{: .text-delta}

```json
{
  ...
  "hits": {
    "total": {
      "value": 5,
      "relation": "eq"
    },
    "max_score": 1,
    "hits": [
      {
        "_index": "bakery-items",
        "_id": "bIe6e5gBAB5HT6ixTd4F",
        "_score": 1,
        "_source": {
          "item": "Chocolate Cake",
          "category": "cakes",
          "price": 15,
          "baked_date": "2023-07-01T00:00:00Z"
        },
        "fields": {
          "item": [
            "Chocolate Cake"
          ]
        },
        "inner_hits": {
          "cheapest_items": {
            "hits": {
              "total": {
                "value": 2,
                "relation": "eq"
              },
              "max_score": null,
              "hits": [
                {
                  "_index": "bakery-items",
                  "_id": "bIe6e5gBAB5HT6ixTd4F",
                  "_score": null,
                  "_source": {
                    "item": "Chocolate Cake",
                    "category": "cakes",
                    "price": 15,
                    "baked_date": "2023-07-01T00:00:00Z"
                  },
                  "sort": [
                    15.0
                  ]
                },
                {
                  "_index": "bakery-items",
                  "_id": "bYe6e5gBAB5HT6ixTd4F",
                  "_score": null,
                  "_source": {
                    "item": "Chocolate Cake",
                    "category": "cakes",
                    "price": 18,
                    "baked_date": "2023-07-04T00:00:00Z"
                  },
                  "sort": [
                    18.0
                  ]
                }
              ]
            }
          }
        }
      },
      {
        "_index": "bakery-items",
        "_id": "boe6e5gBAB5HT6ixTd4F",
        "_score": 0.5,
        "_source": {
          "item": "Vanilla Cake",
          "category": "cakes",
          "price": 12,
          "baked_date": "2023-07-02T00:00:00Z"
        },
        "fields": {
          "item": [
            "Vanilla Cake"
          ]
        },
        "inner_hits": {
          "cheapest_items": {
            "hits": {
              "total": {
                "value": 3,
                "relation": "eq"
              },
              "max_score": null,
              "hits": [
                {
                  "_index": "bakery-items",
                  "_id": "boe6e5gBAB5HT6ixTd4F",
                  "_score": null,
                  "_source": {
                    "item": "Vanilla Cake",
                    "category": "cakes",
                    "price": 12,
                    "baked_date": "2023-07-02T00:00:00Z"
                  },
                  "sort": [
                    12.0
                  ]
                },
                {
                  "_index": "bakery-items",
                  "_id": "b4e6e5gBAB5HT6ixTd4F",
                  "_score": null,
                  "_source": {
                    "item": "Vanilla Cake",
                    "category": "cakes",
                    "price": 16,
                    "baked_date": "2023-07-03T00:00:00Z"
                  },
                  "sort": [
                    16.0
                  ]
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

</details>