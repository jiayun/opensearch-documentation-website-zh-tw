---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "進階功能"
nav_order: 80
parent: Learning to Rank
grand_parent: Optimizing search quality
has_children: false
---

# 進階 LTR 功能

OpenSearch Learning to Rank (LTR) 提供其他功能。建議您先對 OpenSearch LTR 有基本了解，再使用這些功能。

## 可重複使用的特徵

[建立特徵]({{site.url}}{{site.baseurl}}/search-plugins/ltr/working-with-features/)需要上傳特徵清單。為避免在多個特徵集中重複定義常用特徵，您可以維護一個可重複使用的特徵程式庫。
	
例如，如果您的特徵集中經常使用標題欄位查詢，您可以使用特徵 API 建立可重複使用的標題查詢：

```json
    POST _ltr/_feature/titleSearch
    {
        "feature":
        {
            "params": [
            "keywords"
            ],
            "template": {
            "match": {
                "title": "{{keywords}}"
            }
            }
        }
    }
```
{% include copy-curl.html %}

一般的 CRUD 操作同樣適用，因此您可以使用下列操作刪除特徵： 

```json
DELETE _ltr/_feature/titleSearch
```
{% include copy-curl.html %}


若要擷取單一特徵，您可以使用下列請求：

```json
GET _ltr/_feature/titleSearch
```
{% include copy-curl.html %}

若要檢視依名稱前綴篩選的所有特徵清單，您可以使用下列請求：

```json
GET /_ltr/_feature?prefix=t
```
{% include copy-curl.html %}

若要建立或更新特徵集，您可以使用下列請求參照 `titleSearch` 特徵：

```json
POST /_ltr/_featureset/my_featureset/_addfeatures/titleSearch
```
{% include copy-curl.html %}

這會將 `titleSearch` 特徵加入 `my_featureset` 特徵集中的下一個序數位置。

預設情況下，如果新增的特徵與特徵集中現有特徵的名稱相同，操作會失敗。若要取代現有特徵，請將 `merge` 查詢參數設為 `true`。OpenSearch 會取代名稱相符的特徵並保留其序數位置，並將名稱為新的特徵附加到特徵集的結尾：

```json
POST /_ltr/_featureset/my_featureset/_addfeatures/titleSearch?merge=true
```
{% include copy-curl.html %}

## 衍生特徵

衍生特徵是以其他特徵為基礎建構的特徵。這類特徵可以用 [Lucene 運算式](http://lucene.apache.org/core/{{site.lucene_version}}/expressions/index.html?org/apache/lucene/expressions/js/package-summary.html)表示，並以 `"template_language": "derived_expression"` 識別。 

此外，衍生特徵可以接受類型為 [`Number`](https://docs.oracle.com/javase/8/docs/api/java/lang/Number.html) 的查詢時間變數，如[建立特徵集]({{site.url}}{{site.baseurl}}/search-plugins/ltr/working-with-features#creating-feature-sets)中所述。

### 指令碼特徵

指令碼特徵是一種[衍生特徵](#derived-features)。這些特徵可以存取 `feature_vector`，但它們是以原生或 Painless OpenSearch 指令碼實作，而不是以 [Lucene
運算式](http://lucene.apache.org/core/{{site.lucene_version}}/expressions/index.html?org/apache/lucene/expressions/js/package-summary.html)實作。 

若要識別這些特徵，請設定 `"template_language": "script_feature""`。自訂指令碼可以透過 [Java Map](https://docs.oracle.com/javase/8/docs/api/java/util/Map.html) 存取 `feature_vector`，如[建立特徵集]({{site.url}}{{site.baseurl}}/search-plugins/ltr/working-with-features#creating-feature-sets)中所述。

以指令碼為基礎的特徵可能會影響 OpenSearch 叢集的效能，因此如果您需要高效能的查詢，最好避免使用這類特徵。
{: .warning}

### 指令碼特徵參數

指令碼特徵是 LTR 語境中的原生或 Painless 指令碼。如需詳細資訊，請參閱 [Painless 指令碼語言]({{site.url}}{{site.baseurl}}/scripting/painless/)。這些指令碼特徵可以接受參數，如 [OpenSearch 指令碼文件]({{site.url}}{{site.baseurl}}/api-reference/script-apis/index/)中所述。使用 LTR 指令碼時，您可以覆寫參數值與參數名稱。參數化的優先順序由低至高如下：

- 參數名稱與值直接傳遞給來源指令碼，但不包含在 LTR 指令碼參數中。這些參數無法在查詢時設定。 
- 參數名稱同時傳遞給 `sltr` 查詢與來源指令碼，讓指令碼參數值可以在查詢時被覆寫。
- 透過將 LTR 指令碼參數名稱間接對應到原生指令碼參數名稱，您可以在 LTR 特徵定義中使用與底層原生指令碼不同的參數名稱。這讓您在 LTR 語境中定義與使用指令碼時更具彈性。

例如，若要設定一種可自訂的方式，同時考量標題比對與其他可調整因素，為搜尋結果中的電影排名，您可以使用下列請求：

```json
POST _ltr/_featureset/more_movie_features
{
  "featureset": {
    "features": [
      {
        "name": "title_query",
        "params": [
          "keywords"
        ],
        "template_language": "mustache",
        "template": {
          "match": {
            "title": "{{keywords}}"
          }
        }
      },
      {
        "name": "custom_title_query_boost",
        "params": [
          "some_multiplier",
          "ltr_param_foo"
        ],
        "template_language": "script_feature",
        "template": {
          "lang": "painless",
          "source": "(long)params.default_param * params.feature_vector.get('title_query') * (long)params.some_multiplier * (long) params.param_foo",
          "params": {
            "default_param": 10,
            "some_multiplier": "some_multiplier",
            "extra_script_params": {
              "ltr_param_foo": "param_foo"
            }
          }
        }
      }
    ]
  }
}
```
{% include copy-curl.html %}

## 多個特徵存放區

特徵存放區對應一個獨立的 LTR 系統，包含以單一索引與快取為後端的特徵、特徵集與模型。特徵存放區通常代表單一搜尋問題或應用程式，例如 Wikipedia 或 Wiktionary。若要在 OpenSearch 叢集中使用多個特徵存放區，您可以使用所提供的 API 建立與管理它們。

例如，先建立 `wikipedia` 特徵存放區：

```json
PUT _ltr/wikipedia
```
{% include copy-curl.html %}

接著在該存放區中建立特徵集：

```json
POST _ltr/wikipedia/_featureset/attempt_1
{
  "featureset": {
    "features": [
      {
        "name": "title_query",
        "params": [
          "keywords"
        ],
        "template_language": "mustache",
        "template": {
          "match": {
            "title": "{{keywords}}"
          }
        }
      }
    ]
  }
}
```
{% include copy-curl.html %}

記錄特徵時，您可以在查詢的 `sltr` 區段中使用 `store` 參數指定特徵存放區，如下列範例結構所示。如果您未提供 `store` 參數，系統會使用預設存放區查詢特徵集。

```json
{
  "sltr": {
    "_name": "logged_featureset",
    "featureset": "attempt_1",
    "store": "wikipedia",
    "params": {
      "keywords": "star"
    }
  }
}
```
{% include copy-curl.html %}

若要刪除特徵集，您可以使用下列操作：

```json
DELETE _ltr/wikipedia/_featureset/attempt_1
```
{% include copy-curl.html %}

## 模型快取

OpenSearch 會針對 Learning to Rank 特徵、特徵集與已編譯的模型使用內部快取。若要強制 OpenSearch 重新編譯模型，請清除特徵儲存區（feature store）的快取。下列請求會清除預設特徵儲存區的快取：

```json
POST /_ltr/_clearcache
```
{% include copy-curl.html %}

若要清除具名特徵儲存區的快取，請在路徑中指定儲存區名稱：

```json
POST /_ltr/wikipedia/_clearcache
```
{% include copy-curl.html %}

若要擷取整個叢集的快取統計資料，請傳送下列請求：

```json
GET /_ltr/_cachestats
```
{% include copy-curl.html %}

您可以使用下列設定來設定內部快取。

設定 | 動態 | 說明
:--- | :--- | :---
`ltr.caches.max_mem` | 是 | 每個快取可使用的記憶體上限。此限制分別套用至特徵、特徵集與模型快取，因此節點上快取使用的記憶體總量可達此值的三倍。預設為 JVM 堆積的 1%，但至少為 10 MB，至多為堆積的 10%。
`ltr.caches.expire_after_write` | 否 | 快取項目在插入後經過多久會被移出。設為 `0` 可停用到期機制。預設為 `1h`。
`ltr.caches.expire_after_read` | 否 | 快取項目在最後一次存取後經過多久會被移出。設為 `0` 可停用到期機制。預設為 `1h`。

若要設定靜態設定，請將其加入每個節點上的 `opensearch.yml`，如下列範例所示：

```yaml
ltr.caches.expire_after_write: 10m
ltr.caches.expire_after_read: 10m
```
{% include copy.html %}

由於 `ltr.caches.max_mem` 是動態設定，您也可以使用 Cluster Settings API 更新此設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "ltr.caches.max_mem": "50mb"
  }
}
```
{% include copy-curl.html %}

## 額外記錄

如[記錄特徵]({{site.url}}{{site.baseurl}}/search-plugins/ltr/logging-features/)所述，您可以使用記錄擴充功能，隨每份文件傳回特徵值。對於原生指令碼，您也可以隨記錄的特徵一併傳回其他任意資訊。

對於原生指令碼，`extra_logging` 參數會注入至指令碼參數中。此參數為 [`Supplier<Map<String,Object>>`](https://docs.oracle.com/javase/8/docs/api/java/util/function/Supplier.html)，僅在記錄的擷取（fetch）階段提供非 null 的 `Map<String,Object>`。您加入此 map 的任何值，都會與記錄的特徵一併傳回：

```java
{
    @Override
    public double runAsDouble() {
    ...
        Map<String,Object> extraLoggingMap = ((Supplier<Map<String,Object>>) getParams().get("extra_logging")).get();
        if (extraLoggingMap != null) {
            extraLoggingMap.put("extra_float", 10.0f);
            extraLoggingMap.put("extra_string", "additional_info");
        }
    ...
    }
}
```
{% include copy-curl.html %}

若存取了額外記錄 map，它會以額外項目的形式隨記錄的特徵一併傳回。記錄特徵的格式（包括額外記錄資訊）將類似下列範例：

```json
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
        },
        {
            "name": "extra_logging",
            "value": {
                "extra_float": 10.0,
                "extra_string": "additional_info"
            }
        }
    ]
}
```
{% include copy-curl.html %}

## 特徵分數快取

根據預設，Feature Score Caching 外掛程式會同時為模型推論與特徵分數記錄計算特徵分數。例如，若您撰寫查詢來對前 100 份文件重新評分，並傳回前 10 份文件及其特徵分數，則外掛程式會先為模型推論計算前 100 份文件的特徵分數，接著再計算並記錄前 10 份文件的分數。

下列查詢展示了此行為：

```json
POST tmdb/_search
{
    "size": 10,
    "query": {
        "match": {
            "_all": "rambo"
        }
    },
    "rescore": {
        "window_size" : 100,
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
    },
    "ext": {
        "ltr_log": {
            "log_specs": {
                "name": "log_entry1",
                "rescore_index": 0
            }
        }
    }
}
```
{% include copy-curl.html %}

在某些環境中，快取模型推論所用的特徵分數並重複用於記錄，速度可能會更快。若要啟用特徵分數快取，請將 `cache: "true"`
旗標加入作為特徵分數記錄目標的 `sltr` 查詢，如下列範例所示：

```json
{
   "sltr":{
      "cache":true,
      "params":{
         "keywords":"rambo"
      },
      "model":"my_model"
   }
}
```
{% include copy-curl.html %}

## 統計資料

您可以使用 Stats API 擷取外掛程式的整體狀態與統計資料。為此，請傳送下列請求：

```json
GET /_plugins/_ltr/stats
```
{% include copy-curl.html %}

回應包含叢集、已設定的儲存區、各外掛程式元件的快取統計資料，以及請求計數等資訊：

```json
{
   "_nodes":{
      "total":1,
      "successful":1,
      "failed":0
   },
   "cluster_name":"es-cluster",
   "stores":{
      "_default_":{
         "model_count":10,
         "featureset_count":1,
         "feature_count":0,
         "status":"green"
      }
   },
   "status":"green",
   "nodes":{
      "2QtMvxMvRoOTymAsoQbxhw":{
         "cache":{
            "feature":{
               "eviction_count":0,
               "miss_count":0,
               "hit_count":0,
               "entry_count":0,
               "memory_usage_in_bytes":0
            },
            "featureset":{
               "eviction_count":0,
               "miss_count":0,
               "hit_count":0,
               "entry_count":0,
               "memory_usage_in_bytes":0
            },
            "model":{
               "eviction_count":0,
               "miss_count":0,
               "hit_count":0,
               "entry_count":0,
               "memory_usage_in_bytes":0
            }
         },
         "request_total_count": 0,
         "request_error_count": 0
      }
   }
}
```
{% include copy-curl.html %}

您可以使用篩選條件，傳送下列請求來擷取單一統計資料：

```json
GET /_plugins/_ltr/stats/{stat}
```
{% include copy-curl.html %}

下表列出可用的 `stat` 值。

統計資料 | 說明
:--- | :---
`stores` | 已設定特徵儲存區的相關資訊。
`status` | 外掛程式的整體狀態。
`cache` | 各外掛程式元件（特徵、特徵集與模型）的每個節點快取統計資料。
`request_total_count` | 每個節點已執行之 LTR 查詢數量的計數器。
`request_error_count` | 每個節點失敗之 LTR 查詢數量的計數器。

您可以傳送下列請求，將資訊限制為叢集中的單一節點：

```json
GET /_plugins/_ltr/{nodeId}/stats
GET /_plugins/_ltr/{nodeId}/stats/{stat}
```

## TermStat 查詢
實驗性
{: .label .label-red }

`TermStatQuery` 目前處於實驗階段，其領域特定語言（DSL）可能會隨著程式碼的發展而變更。如需以穩定的方式存取詞彙統計資料，請參閱 [`ExplorerQuery`]({{site.url}}{{site.baseurl}}/search-plugins/ltr/feature-engineering/#getting-raw-term-statistics)。

`TermStatQuery` 是舊版 `ExplorerQuery` 的重新設計版本。它提供更清楚的方式來指定詞彙，並為實驗提供更大的彈性。此查詢傳回的資料與 `ExplorerQuery` 相同，但可讓您指定自訂的 Lucene 運算式來擷取所需的資料，如下列範例所示：

```json
POST tmdb/_search
{
    "query": {
        "term_stat": {
            "expr": "df",
            "aggr": "max",
            "terms": ["rambo", "rocky"],
            "fields": ["title"]
        }
    }
}
```
{% include copy-curl.html %}

`expr` 參數用於指定 Lucene 運算式。此運算式會針對每個詞彙個別執行。運算式可以是簡單的統計類型，也可以是包含多種統計類型的自訂公式，例如 `(tf * idf) / 2`。下表列出 Lucene 運算式脈絡中可用的統計類型。

類型 | 說明
:---| :---
`df` | 詞彙的直接文件頻率。例如，若 `rambo` 出現在多份文件中的三個電影標題中，則值為 `3`。
`idf` | 使用公式 `log((NUM_DOCS+1)/(raw_df+1)) + 1` 計算的逆文件頻率（IDF）。
`tf` | 文件的詞彙頻率。例如，若 `rambo` 在同一份文件的電影簡介中出現三次，則值為 `3`。
`tp` | 文件的詞彙位置。單一詞彙可能傳回多個位置，因此您應檢視 `pos_aggr` 參數的行為。
`ttf` | 詞彙在整個索引中的總詞彙頻率。例如，若 `rambo` 在所有文件的 `overview` 欄位中總共出現 100 次，則值為 `100`。

`aggr` 參數指定要套用至從 `expr` 收集之統計資料的彙總類型。例如，若您指定詞彙 `rambo` 和 `rocky`，查詢便會收集這兩個詞彙的統計資料。由於只能傳回單一值，您必須決定要使用哪一種統計計算方式。可用的彙總類型有 `min`、`max`、`avg`、`sum` 和 `stddev`。此查詢也提供下列計數：`matches`（目前文件中相符的詞彙數量）和 `unique`（查詢中傳入的不重複詞彙數量）。

`terms` 參數指定要收集統計資料的詞彙陣列。僅支援單一詞彙，不支援片語或 span 查詢。若您的欄位經過斷詞，可以在陣列中的一個字串內傳入多個詞彙。

`fields` 參數指定要檢查所指定 `terms` 的欄位。若未指定 `analyzer`，則會使用每個欄位已設定的 `search_analyzer`。

下表列出選用參數。

類型 | 說明
:---| :---
`analyzer` | 若有指定，則會使用此分析器，而非每個欄位已設定的 `search_analyzer`。
`pos_aggr` | 由於每個詞彙可能有多個位置，您可以使用此參數指定要套用至詞彙位置的彙總。此參數支援的值與 `aggr` 參數相同，預設為 `avg`。

### 指令碼注入

指令碼注入可讓您將詞彙統計資料注入指令碼脈絡中。使用 `ScriptFeatures` 時，您可以傳入包含 `terms`、`fields` 和 `analyzer` 參數的 `term_stat` 物件。接著，名為 `termStats` 的注入變數可讓您在自訂指令碼中存取原始值。這讓您能存取所有底層資料，以進行進階的特徵工程。

若要存取相符詞元的計數，請使用 `params.matchCount.get`。若要存取不重複詞元的計數，請使用 `params.uniqueTerms`。

您可以在指令碼定義中將 `term_stat` 參數寫死，也可以傳入參數並在查詢時設定。例如，下列範例查詢定義了一個特徵集，其中的指令碼特徵使用寫死的 `term_stat` 參數：

```json
POST _ltr/_featureset/test
{
   "featureset": {
     "features": [
       {
         "name": "injection",
         "template_language": "script_feature",
         "template": {
           "lang": "painless",
           "source": "params.termStats['df'].size()",
           "params": {
             "term_stat": {
                "analyzer": "!standard",
                "terms": ["rambo rocky"],
                "fields": ["overview"]
             }
           }
         }
       }
     ]
   }
}
```
{% include copy-curl.html %}

在本機指定分析器名稱時，必須在名稱前加上驚嘆號 (!)。否則，名稱會被視為參數查閱值。
{: .note}

若要設定參數查閱，您可以傳入要從中取得值的參數名稱，如下列範例請求所示：

```json
POST _ltr/_featureset/test
{
   "featureset": {
     "features": [
       {
         "name": "injection",
         "template_language": "script_feature",
         "template": {
           "lang": "painless",
           "source": "params.termStats['df'].size()",
           "params": {
             "term_stat": {
                "analyzer": "analyzerParam",
                "terms": "termsParam",
                "fields": "fieldsParam"
             }
           }
         }
       }
     ]
   }
}
```
{% include copy-curl.html %}

或者，您也可以將 `term_stat` 參數作為查詢時期參數傳入，如下列請求所示：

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
                        "featureset": "test",
                        "params": {
                          "analyzerParam": "standard",
                          "termsParam": ["troutman"],
                          "fieldsParam": ["overview"]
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
