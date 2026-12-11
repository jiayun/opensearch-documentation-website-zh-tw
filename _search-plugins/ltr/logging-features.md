---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "記錄特徵分數"
nav_order: 50
parent: Learning to Rank
grand_parent: Optimizing search quality
has_children: false
---

# 記錄特徵分數

若要訓練模型，必須先記錄特徵值。這是 Learning to Rank 外掛程式的關鍵元件：當您搜尋時，系統會記錄特徵集中的特徵值，以便用於訓練。如此便能找出可使用該特徵集有效預測相關性的模型。

<!-- vale off -->
## sltr 查詢
<!-- vale on -->

`sltr` 查詢是執行特徵及評估模型的主要方法。進行記錄時，會使用 `sltr` 查詢來執行每個特徵查詢並擷取特徵分數。下列範例請求顯示適用於 [`hello-ltr`](https://github.com/o19s/hello-ltr) 示範結構描述的特徵集結構：

```json
PUT _ltr/_featureset/more_movie_features
{
    "name": "more_movie_features",
    "features": [
        {
            "name": "body_query",
            "params": [
                "keywords"
                ],
            "template": {
                "match": {
                    "overview": "{% raw %}{{keywords}}{% endraw %}"
                }
            }
        },
        {
            "name": "title_query",
            "params": [
                "keywords"
            ],
            "template": {
                "match": {
                    "title": "{% raw %}{{keywords}}{% endraw %}"
                }
            }
        }
    ]
}
```
{% include copy-curl.html %}

## 常見使用案例

下列各節說明記錄特徵集的常見使用案例。

### 將特徵值與判斷清單合併

如果已有判斷清單，您可以合併每個關鍵字／文件配對的特徵值，以建立完整的訓練集。例如，請參考下列判斷清單：

```
grade,keywords,docId
4,rambo,7555
3,rambo,1370
3,rambo,1369
4,rocky,4241
```
{% include copy-curl.html %}

必須針對每個搜尋詞彙，擷取所有具有判斷的文件的特徵值，一次處理一個搜尋詞彙。例如，從 `rambo` 搜尋開始，可以如下為相關文件建立篩選條件：

```json
{
    "filter": [
        {"terms": {
                "_id": ["7555", "1370", "1369"]
        }}
    ]
}
```
{% include copy-curl.html %}

Learning to Rank 外掛程式必須指向要記錄的特徵。外掛程式所提供的 `sltr` 查詢可用於此目的。`sltr` 查詢具有用來參照它的 `_name`（具名查詢功能），會參照先前建立的特徵集 `more_movie_features`，並傳遞搜尋關鍵字 `rambo` 及任何其他必要參數，如下列範例查詢所示：

```json
{
    "sltr": {
        "_name": "logged_featureset",
        "featureset": "more_movie_features",
        "params": {
            "keywords": "rambo"
        }
    }
}
```
{% include copy-curl.html %}

[使用 LTR 進行搜尋]({{site.url}}{{site.baseurl}}/search-plugins/ltr/searching-with-your-model/)提供用於執行模型的 `sltr` 查詢。此 `sltr` 查詢作為一種機制，用來將 Learning to Rank 外掛程式導向需要記錄的特徵集。
{: .note}

為了避免影響分數，`sltr` 查詢會以篩選條件的形式注入，如下列範例所示：

```json
{
    "query": {
        "bool": {
            "filter": [
                {
                    "terms": {
                        "_id": [
                            "7555",
                            "1370",
                            "1369"
                        ]
                    }
                },
                {
                    "sltr": {
                        "_name": "logged_featureset",
                        "featureset": "more_movie_features",
                        "params": {
                            "keywords": "rambo"
                        }
                    }
                }
            ]
        }
    }
}
```
{% include copy-curl.html %}

執行此查詢會傳回預期的三筆命中結果。下一步是啟用特徵記錄，以參照要記錄的 `sltr` 查詢。

記錄功能會識別 `sltr` 查詢、執行特徵集的查詢、為每份文件評分，並將這些分數作為每份文件的計算欄位傳回，如下列範例記錄結構所示：

```json
"ext": {
    "ltr_log": {
        "log_specs": {
            "name": "log_entry1",
            "named_query": "logged_featureset"
        }
    }
}
```
{% include copy-curl.html %}

記錄擴充功能支援下列引數：

- `name`：要從每份文件擷取的記錄項目名稱。
- `named_query`：對應 `sltr` 查詢的具名查詢。
- `rescore_index`：如果 `sltr` 查詢位於重新評分階段，則此值為該查詢在重新評分清單中的索引。
- `missing_as_zero`：為缺少的特徵（特徵不相符時）產生 `0`。預設為 `false`。
  
若要讓記錄功能在一般查詢階段或重新評分期間找到 `sltr` 查詢，必須設定 `named_query` 或 `rescore_index`。
{: .note}

完整範例請求如下：

```json
POST tmdb/_search
{
    "query": {
        "bool": {
            "filter": [
                {
                    "terms": {
                        "_id": ["7555", "1370", "1369"]
                    }
                },
                {
                    "sltr": {
                        "_name": "logged_featureset",
                        "featureset": "more_movie_features",
                        "params": {
                            "keywords": "rambo"
                        }
                }}
            ]
        }
    },
    "ext": {
        "ltr_log": {
            "log_specs": {
                "name": "log_entry1",
                "named_query": "logged_featureset"
            }
        }
    }
}
```
{% include copy-curl.html %}

現在每份文件都包含一個記錄項目，如下列範例所示：

```json
{
    "_index": "tmdb",
    "_type": "movie",
    "_id": "1370",
    "_score": 20.291,
    "_source": {
        ...
    },
    "fields": {
        "_ltrlog": [
            {
                "log_entry1": [
                    {"name": "title_query"
                     "value": 9.510193},
                    {"name": "body_query
                     "value": 10.7808075}
                ]
            }
        ]
    },
    "matched_queries": [
        "logged_featureset"
    ]
}
```
{% include copy-curl.html %}

判斷清單可以與特徵值合併以產生訓練集。對於關鍵字為 `rambo` 的文件 `1370` 所對應的那一行，可以加入下列內容：

```
> 4 qid:1 1:9.510193 2:10.7808075
```
{% include copy-curl.html %}

請對您的所有查詢重複此程序。

對於大型判斷清單，建議將多個查詢的記錄批次處理。您可以使用[多重搜尋]({{site.url}}{{site.baseurl}}/api-reference/multi-search/)功能達成此目的。
{: .note}

### 記錄線上特徵集的值

如果您在正式環境中於 `sltr` 查詢內執行模型，線上模型可能類似下列範例請求：

```json
POST tmdb/_search
{
    "query": {
        "match": {
            "_all": "rambo"
        }
    },
    "rescore": {
        "query": {
            "rescore_query": {
                "sltr": {
                    "params": {
                        "keywords": "rambo"
                    },
                    "model": "my_model"
                }
            }
        }
    }
}
```
{% include copy-curl.html %}

如需模型執行的相關資訊，請參閱[使用 LTR 進行搜尋]({{site.url}}{{site.baseurl}}/search-plugins/ltr/searching-with-your-model/)。
{: .note}

若要記錄查詢的特徵值，請套用適當的記錄規格來參照 `sltr` 查詢，如下列範例所示：

```json
"ext": {
    "ltr_log": {
        "log_specs": {
            "name": "log_entry1",
            "rescore_index": 0
        }
    }
}
```
{% include copy-curl.html %}

此範例會在回應中記錄特徵，讓您日後能使用相同的特徵集重新訓練模型。

### 修改並記錄現有的特徵集

特徵集可以擴充。例如，如以下範例請求所示，如果需要納入新的特徵（例如 `user_rating`），可以將其新增至現有的特徵集 `more_movie_features`：

```json
POST _ltr/_featureset/more_movie_features/_addfeatures
{
    "features": [
        {
            "name": "user_rating",
            "params": [],
            "template_language": "mustache",
            "template": {
                "function_score": {
                    "functions": [
                        {
                            "field_value_factor": {
                                "field": "vote_average",
                                "missing": 0
                            }
                        }
                    ],
                    "query": {
                        "match_all": {}
                    }
                }
            }
        }
    ]
}
```
{% include copy-curl.html %}

如需詳細資訊，請參閱[使用特徵]({{site.url}}{{site.baseurl}}/search-plugins/ltr/working-with-features/)。
{: .note}

執行記錄時，新的特徵會包含在輸出中，如以下範例所示：

``` json
{
    "log_entry1": [
        {
            "name": "title_query",
            "value": 9.510193
        },
        {
            "name": "body_query",
            "value": 10.7808075
        },
        {
            "name": "user_rating",
            "value": 7.8
        }
    ]
}
```
{% include copy-curl.html %}

### 記錄提議特徵集的值

您可以為實驗目的建立全新的特徵集，例如 `other_movie_features`，如以下範例請求所示：

```json
PUT _ltr/_featureset/other_movie_features
{
    "name": "other_movie_features",
    "features": [
        {
            "name": "cast_query",
            "params": [
                "keywords"
            ],
            "template": {
                "match": {
                    "cast.name": "{% raw %}{{keywords}}{% endraw %}"
                }
            }
        },
        {
            "name": "genre_query",
            "params": [
                "keywords"
            ],
            "template": {
                "match": {
                    "genres.name": "{% raw %}{{keywords}}{% endraw %}"
                }
            }
        }
    ]
}
```
{% include copy-curl.html %}

您可以將特徵集 `other_movie_features` 附加為另一個篩選條件，使其與線上正式環境的特徵集 `more_movie_features` 一併記錄，如以下範例請求所示：

```json
POST tmdb/_search
{
"query": {
    "bool": {
        "filter": [
            { "sltr": {
                "_name": "logged_featureset",
                "featureset": "other_movie_features",
                "params": {
                    "keywords": "rambo"
                }
    }},
            {"match": {
                "_all": "rambo"
            }}
        ]
    }
},
"rescore": {
    "query": {
        "rescore_query": {
            "sltr": {
                "params": {
                    "keywords": "rambo"
                },
                "model": "my_model"
            }
        }
    }
}
}
```
{% include copy-curl.html %}

您可以視記錄需求繼續新增任意數量的特徵集。

## 記錄情境

掌握基礎知識後，您可以考慮一些實際的特徵記錄情境。

首先，記錄可用於從使用者分析資料建立判斷清單，以擷取特徵在互動發生當下的確切值。例如，您可能想知道使用者互動當下的新近度、標題分數及其他值。這有助於您分析在訓練時哪些特徵或因素具有相關性。為此，您可以建立一個完整的特徵集，以供日後實驗使用。

其次，記錄可用於重新訓練您已有信心的模型。由於模型的成效可能會隨時間降低，您可能希望讓模型隨著不斷變化的索引保持最新狀態。您可能已實施 A/B 測試或正在監控業務指標，並注意到模型效能逐漸下降。

第三，記錄可用於模型開發期間。您可能已有判斷清單，但想使用本機的 OpenSearch 副本大量反覆調整。這可讓您針對新特徵進行廣泛的實驗，並視需要在特徵集中新增或移除特徵。雖然此過程可能導致與線上索引略微不同步，但目標是得出一組令人滿意的模型參數。達成此目標後，即可使用正式環境資料訓練模型，以確認效能水準仍可接受。

## 後續步驟

如需進一步了解如何訓練模型，請參閱[上傳已訓練的模型]({{site.url}}{{site.baseurl}}/search-plugins/ltr/training-models/)文件。
