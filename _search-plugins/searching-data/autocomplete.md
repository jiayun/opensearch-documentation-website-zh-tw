---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "自動完成"
parent: Customizing search results
nav_order: 80
redirect_from:
  - /opensearch/search/autocomplete/
---

# 自動完成

自動完成會在使用者輸入時向其顯示建議。

例如，如果使用者輸入「pop」，OpenSearch 會提供「popcorn」或「popsicles」等建議。這些建議會預測使用者的意圖，引導他們更快找到可能的搜尋詞彙。

OpenSearch 可讓您設計隨每次按鍵更新、提供少量相關建議並能容許拼字錯誤的自動完成功能。

請使用下列其中一種方法實作自動完成：

- [前綴比對](#prefix-matching)
- [Edge n-gram 比對](#edge-n-gram-matching)
- [完成建議器（completion suggester）](#completion-suggester)
- [邊輸入邊搜尋（search as you type）](#search-as-you-type)

前綴比對在查詢時進行。其他三種方法則在編製索引時準備資料。

本頁的範例使用 `shakespeare` 索引，其中包含莎士比亞劇作的台詞。每一行台詞都儲存在 `text_entry` 欄位中。前綴比對範例可搭配此欄位的預設對應使用。其他每種方法都需要不同的對應，因此在將資料編製索引之前，請使用該方法章節中所示的對應建立索引。

## 前綴比對

前綴比對會將查詢字串中的最後一個詞彙視為前綴，尋找與其相符的文件。

例如，假設使用者在搜尋 UI 中輸入「qui」。若要自動完成此詞彙，請使用 `match_phrase_prefix` 查詢，搜尋所有包含以前綴「qui」開頭之單字的 `text_entry` 欄位值：

```json
GET shakespeare/_search
{
  "query": {
    "match_phrase_prefix": {
      "text_entry": {
        "query": "qui"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件。下列回應已縮減為一份文件：

```json
{
  "took": 12,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 532,
      "relation": "eq"
    },
    "max_score": 8.97896,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "36004",
        "_score": 8.97896,
        "_source": {
          "type": "line",
          "line_id": 36005,
          "play_name": "Hamlet",
          "speech_number": 36,
          "line_number": "5.1.99",
          "speaker": "HAMLET",
          "text_entry": "lawyer? Where be his quiddities now, his quillets,"
        }
      }
    ]
  }
}
```

如果查詢包含多個單字，您可以設定 `slop` 參數，允許查詢詞彙之間出現其他單字，或允許詞彙以不同順序出現。如需更多資訊，請參閱[詞距]({{site.url}}{{site.baseurl}}/query-dsl/full-text/match-phrase/#slop)。

前綴比對不需要任何特殊對應，可直接搭配您現有的資料使用。不過，前綴展開會耗用大量資源。`a` 這樣的前綴可能比對到數十萬個詞彙，而其中大多數對您的使用者並無用處。`max_expansions` 參數會設定 OpenSearch 將查詢中最後一個詞彙展開的詞彙數量上限。預設值為 `50`。

下列請求將前綴的展開限制為 10 個詞彙：

```json
GET shakespeare/_search
{
  "query": {
    "match_phrase_prefix": {
      "text_entry": {
        "query": "qui",
        "max_expansions": 10
      }
    }
  }
}
```
{% include copy-curl.html %}

由於前綴展開的詞彙較少，相符的文件也較少。下列回應已縮減為一份文件：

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
      "value": 236,
      "relation": "eq"
    },
    "max_score": 5.9494324,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "38572",
        "_score": 5.9494324,
        "_source": {
          "type": "line",
          "line_id": 38573,
          "play_name": "Henry V",
          "speech_number": 9,
          "line_number": "4.1.36",
          "speaker": "PISTOL",
          "text_entry": "Qui va la?"
        }
      }
    ]
  }
}
```

查詢時自動完成雖然容易實作，但代價是犧牲效能。在大規模實作此功能時，我們建議採用索引時解決方案。採用索引時解決方案時，編製索引的速度可能較慢，但您只需在編製索引時付出一次這項成本。Edge n-gram、完成建議器以及邊輸入邊搜尋方法都屬於索引時解決方案。

## Edge n-gram 比對

在編製索引期間，edge n-gram 會將單字分割為由 n 個字元組成的序列，以支援更快速地查詢部分搜尋詞彙。

如果將單字「quiet」分割為 n-gram，結果取決於 n 的值。

n 的值 | 類型 | N-gram
:--- | :--- | :---
1 | 一元語法（unigram） | [ `q`, `u`, `i`, `e`, `t` ]
2 | 二元語法（bigram） | [ `qu`, `ui`, `ie`, `et` ]
3 | 三元語法（trigram） | [ `qui`, `uie`, `iet` ]
4 | 四元語法（four-gram） | [ `quie`, `uiet` ]
5 | 五元語法（five-gram） | [ `quiet` ]

自動完成只需要單字開頭的 n-gram，因此 OpenSearch 使用一種稱為 *edge n-gram* 的特殊 n-gram 類型。

將單字「quiet」分割為 edge n-gram 會產生下列詞元：

- `q`
- `qu`
- `qui`
- `quie`
- `quiet`

這與使用者輸入的順序相同。

若要設定欄位使用 edge n-gram，請建立一個索引，其中包含使用 [`edge_ngram` 詞元篩選器]({{site.url}}{{site.baseurl}}/analyzers/token-filters/edge-ngram/)的 `autocomplete` 分析器：

```json
PUT shakespeare
{
  "mappings": {
    "properties": {
      "text_entry": {
        "type": "text",
        "analyzer": "autocomplete"
      }
    }
  },
  "settings": {
    "analysis": {
      "filter": {
        "edge_ngram_filter": {
          "type": "edge_ngram",
          "min_gram": 1,
          "max_gram": 20
        }
      },
      "analyzer": {
        "autocomplete": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": [
            "lowercase",
            "edge_ngram_filter"
          ]
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

`edge_ngram_filter` 會產生最小長度為 1（單一字母）、最大長度為 20 的 edge n-gram，因此可為最多 20 個字母的單字提供建議。

`autocomplete` 分析器會將字串分割為個別詞彙，將詞彙轉換為小寫，然後使用 `edge_ngram_filter` 為每個詞彙產生 edge n-gram。

請使用 `analyze` 操作來測試此分析器：

```json
POST shakespeare/_analyze
{
  "analyzer": "autocomplete",
  "text": "quiet"
}
```
{% include copy-curl.html %}

回應會以詞元形式包含 edge n-gram：

```json
{
  "tokens": [
    {
      "token": "q",
      "start_offset": 0,
      "end_offset": 5,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "qu",
      "start_offset": 0,
      "end_offset": 5,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "qui",
      "start_offset": 0,
      "end_offset": 5,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "quie",
      "start_offset": 0,
      "end_offset": 5,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "quiet",
      "start_offset": 0,
      "end_offset": 5,
      "type": "<ALPHANUM>",
      "position": 0
    }
  ]
}
```

在搜尋時，請使用 `standard` 分析器。如果您在搜尋時使用 `autocomplete` 分析器，OpenSearch 也會將查詢分割為 edge n-gram（`q`、`qu` 和 `qui`），且結果會包含所有含有以 `q` 開頭之單字的文件。這是少數需要在編製索引時與搜尋時使用不同分析器的情況之一：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": {
        "query": "qui",
        "analyzer": "standard"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含相符的文件。下列回應已縮減為兩份文件：

```json
{
  "took": 4,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 533,
      "relation": "eq"
    },
    "max_score": 4.414875,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "22006",
        "_score": 4.414875,
        "_source": {
          "type": "line",
          "line_id": 22007,
          "play_name": "Antony and Cleopatra",
          "speech_number": 12,
          "line_number": "5.2.44",
          "speaker": "CLEOPATRA",
          "text_entry": "Quick, quick, good hands."
        }
      },
      {
        "_index": "shakespeare",
        "_id": "54665",
        "_score": 4.414875,
        "_source": {
          "type": "line",
          "line_id": 54666,
          "play_name": "Loves Labours Lost",
          "speech_number": 21,
          "line_number": "5.1.52",
          "speaker": "HOLOFERNES",
          "text_entry": "Quis, quis, thou consonant?"
        }
      }
    ]
  }
}
```

或者，您也可以為欄位設定 `search_analyzer` 對應參數，這樣就不需要在每個查詢中指定分析器：

```json
"mappings": {
  "properties": {
    "text_entry": {
      "type": "text",
      "analyzer": "autocomplete",
      "search_analyzer": "standard"
    }
  }
}
```

如需更多資訊，請參閱[搜尋分析器]({{site.url}}{{site.baseurl}}/analyzers/search-analyzers/)。

## 自動完成建議器

自動完成建議器（completion suggester）會接受一份建議清單，並將其建構為有限狀態轉換器（finite-state transducer，FST）。FST 是一種經過最佳化的資料結構，本質上是一種圖形。此資料結構儲存在記憶體中，並針對快速的前綴查詢進行最佳化。若要深入了解 FST，請參閱[維基百科](https://en.wikipedia.org/wiki/Finite-state_transducer)。

在使用者輸入的同時，自動完成建議器會沿著相符的路徑，在 FST 圖形中一次移動一個字元。使用者的輸入用盡後，它會檢查其餘的結尾，以產生建議清單。

自動完成建議器針對速度進行了最佳化，並可讓您明確控制其建議內容。

自動完成建議器需要一種名為 [`completion`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/completion/) 的專用欄位類型，此類型會將 FST 資料結構儲存在索引中。建立一個索引，並將其中的 `text_entry` 欄位對應為 `completion`：

```json
PUT shakespeare
{
  "mappings": {
    "properties": {
      "text_entry": {
        "type": "completion"
      }
    }
  }
}
```
{% include copy-curl.html %}

若要取得建議，請使用 `_search` 端點搭配 `suggest` 參數：

```json
GET shakespeare/_search
{
  "suggest": {
    "autocomplete": {
      "prefix": "To be",
      "completion": {
        "field": "text_entry"
      }
    }
  }
}
```
{% include copy-curl.html %}

自動完成建議器會將片語「To be」作為前綴，與 `text_entry` 欄位的 FST 進行比對。根據預設，它會傳回五個建議：

```json
{
  "took": 12,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "suggest": {
    "autocomplete": [
      {
        "text": "To be",
        "offset": 0,
        "length": 5,
        "options": [
          {
            "text": "To be a comrade with the wolf and owl,--",
            "_index": "shakespeare",
            "_id": "50652",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 50653,
              "play_name": "King Lear",
              "speech_number": 68,
              "line_number": "2.4.230",
              "speaker": "KING LEAR",
              "text_entry": "To be a comrade with the wolf and owl,--"
            }
          },
          {
            "text": "To be a make-peace shall become my age:",
            "_index": "shakespeare",
            "_id": "78566",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 78567,
              "play_name": "Richard II",
              "speech_number": 20,
              "line_number": "1.1.160",
              "speaker": "JOHN OF GAUNT",
              "text_entry": "To be a make-peace shall become my age:"
            }
          },
          {
            "text": "To be a party in this injury.",
            "_index": "shakespeare",
            "_id": "75259",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 75260,
              "play_name": "Othello",
              "speech_number": 57,
              "line_number": "5.1.93",
              "speaker": "IAGO",
              "text_entry": "To be a party in this injury."
            }
          },
          {
            "text": "To be a preparation gainst the Polack;",
            "_index": "shakespeare",
            "_id": "33591",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 33592,
              "play_name": "Hamlet",
              "speech_number": 17,
              "line_number": "2.2.67",
              "speaker": "VOLTIMAND",
              "text_entry": "To be a preparation gainst the Polack;"
            }
          },
          {
            "text": "To be a public spectacle to all:",
            "_index": "shakespeare",
            "_id": "3709",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 3710,
              "play_name": "Henry VI Part 1",
              "speech_number": 6,
              "line_number": "1.4.41",
              "speaker": "TALBOT",
              "text_entry": "To be a public spectacle to all:"
            }
          }
        ]
      }
    ]
  }
}
```

若要指定想要傳回的建議數量，請使用 `size` 參數：

```json
GET shakespeare/_search
{
  "suggest": {
    "autocomplete": {
      "prefix": "To n",
      "completion": {
        "field": "text_entry",
        "size": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

回應最多包含三個建議：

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
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "suggest": {
    "autocomplete": [
      {
        "text": "To n",
        "offset": 0,
        "length": 4,
        "options": [
          {
            "text": "To NESTOR",
            "_index": "shakespeare",
            "_id": "99707",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 99708,
              "play_name": "Troilus and Cressida",
              "speech_number": 3,
              "line_number": "",
              "speaker": "ULYSSES",
              "text_entry": "To NESTOR"
            }
          },
          {
            "text": "To North",
            "_index": "shakespeare",
            "_id": "349",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 350,
              "play_name": "Henry IV",
              "speech_number": 4,
              "line_number": "",
              "speaker": "KING HENRY IV",
              "text_entry": "To North"
            }
          },
          {
            "text": "To Northumberland",
            "_index": "shakespeare",
            "_id": "604",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 605,
              "play_name": "Henry IV",
              "speech_number": 42,
              "line_number": "",
              "speaker": "EARL OF WORCESTER",
              "text_entry": "To Northumberland"
            }
          }
        ]
      }
    ]
  }
}
```

自動完成建議器只會比對每個輸入的開頭。例如，輸入「that is the」的使用者不會收到「To be, or not to be: that is the question:」這一行作為建議。若要針對其他前綴傳回特定文件，您可以使用多個輸入將該文件編製索引。若要讓您精選的建議排名高於其他建議，請為其指派權重。

將一份包含兩個輸入且權重為 `10` 的文件編製索引：

```json
PUT shakespeare/_doc/hamlet-soliloquy?refresh=true
{
  "text_entry": {
    "input": [
      "To be, or not to be: that is the question:",
      "That is the question"
    ],
    "weight": 10
  }
}
```
{% include copy-curl.html %}

接著搜尋前綴「that is the」：

```json
GET shakespeare/_search
{
  "suggest": {
    "autocomplete": {
      "prefix": "that is the",
      "completion": {
        "field": "text_entry",
        "size": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

由於權重的關係，該精選文件成為第一個建議。每個建議的 `text` 欄位都包含與前綴相符的輸入：

```json
{
  "took": 1,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "suggest": {
    "autocomplete": [
      {
        "text": "that is the",
        "offset": 0,
        "length": 11,
        "options": [
          {
            "text": "That is the question",
            "_index": "shakespeare",
            "_id": "hamlet-soliloquy",
            "_score": 10.0,
            "_source": {
              "text_entry": {
                "input": [
                  "To be, or not to be: that is the question:",
                  "That is the question"
                ],
                "weight": 10
              }
            }
          },
          {
            "text": "That is the best news: that the Earl of Richmond",
            "_index": "shakespeare",
            "_id": "84713",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 84714,
              "play_name": "Richard III",
              "speech_number": 176,
              "line_number": "4.4.554",
              "speaker": "CATESBY",
              "text_entry": "That is the best news: that the Earl of Richmond"
            }
          },
          {
            "text": "That is the butt-end of a mothers blessing:",
            "_index": "shakespeare",
            "_id": "82726",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 82727,
              "play_name": "Richard III",
              "speech_number": 33,
              "line_number": "2.2.110",
              "speaker": "GLOUCESTER",
              "text_entry": "That is the butt-end of a mothers blessing:"
            }
          }
        ]
      }
    ]
  }
}
```

若要允許查詢中出現拼寫錯誤，請指定 `fuzzy` 參數：

```json
GET shakespeare/_search
{
  "suggest": {
    "autocomplete": {
      "prefix": "rosenkrantz",
      "completion": {
        "field": "text_entry",
        "size": 3,
        "fuzzy": {
          "fuzziness": "AUTO"
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含拼寫正確的名稱：

```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "suggest": {
    "autocomplete": [
      {
        "text": "rosenkrantz",
        "offset": 0,
        "length": 11,
        "options": [
          {
            "text": "ROSENCRANTZ:",
            "_index": "shakespeare",
            "_id": "35196",
            "_score": 5.0,
            "_source": {
              "type": "line",
              "line_id": 35197,
              "play_name": "Hamlet",
              "speech_number": 2,
              "line_number": "4.2.1",
              "speaker": "HAMLET",
              "text_entry": "ROSENCRANTZ:"
            }
          }
        ]
      }
    ]
  }
}
```

若要依據規則運算式比對建議，請指定 `regex` 參數來取代 `prefix` 參數。規則運算式必須符合輸入的開頭。下列請求會傳回以「rosencrantz」或「guildenstern」開頭的建議：

```json
GET shakespeare/_search
{
  "suggest": {
    "autocomplete": {
      "regex": "(rosencrantz|guildenstern).*",
      "completion": {
        "field": "text_entry",
        "size": 3
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含符合規則運算式的建議。根據預設，OpenSearch 最多只會為每個輸入的 50 個字元編製索引，因此較長建議的 `text` 會遭到截斷：

```json
{
  "took": 1,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  },
  "suggest": {
    "autocomplete": [
      {
        "text": "(rosencrantz|guildenstern).*",
        "offset": 0,
        "length": 28,
        "options": [
          {
            "text": "GUILDENSTERN:",
            "_index": "shakespeare",
            "_id": "35197",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 35198,
              "play_name": "Hamlet",
              "speech_number": 3,
              "line_number": "4.2.1",
              "speaker": "HAMLET",
              "text_entry": "GUILDENSTERN:"
            }
          },
          {
            "text": "Guildenstern? Ah, Rosencrantz! Good lads, how do y",
            "_index": "shakespeare",
            "_id": "33775",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 33776,
              "play_name": "Hamlet",
              "speech_number": 67,
              "line_number": "2.2.241",
              "speaker": "HAMLET",
              "text_entry": "Guildenstern? Ah, Rosencrantz! Good lads, how do ye both?"
            }
          },
          {
            "text": "ROSENCRANTZ:",
            "_index": "shakespeare",
            "_id": "35196",
            "_score": 1.0,
            "_source": {
              "type": "line",
              "line_id": 35197,
              "play_name": "Hamlet",
              "speech_number": 2,
              "line_number": "4.2.1",
              "speaker": "HAMLET",
              "text_entry": "ROSENCRANTZ:"
            }
          }
        ]
      }
    ]
  }
}
```

如需詳細資訊，請參閱[完成欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/completion/)。

## 邊輸入邊搜尋

[`search_as_you_type`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/search-as-you-type/) 欄位類型會同時使用前綴與中綴補全來比對詞彙。`search_as_you_type` 欄位不需要您事先設定自訂分析器或為建議編製索引。

首先，建立一個索引，並將其中的 `text_entry` 欄位對應為 `search_as_you_type`：

```json
PUT shakespeare
{
  "mappings": {
    "properties": {
      "text_entry": {
        "type": "search_as_you_type"
      }
    }
  }
}
```
{% include copy-curl.html %}

當您將文件編製索引時，OpenSearch 會自動建立欄位值的 n-gram 與 edge n-gram，並將其儲存在子欄位中。例如，以字串 `that is the question` 為例。首先，系統會使用標準分析器將其拆分為詞彙，並將這些詞彙儲存在 `text_entry` 欄位中：

```json
[
  "that",
  "is",
  "the",
  "question"
]
```

除了儲存這些詞彙之外，OpenSearch 還會在 `text_entry._2gram` 欄位中儲存下列 2-gram：

```json
[
  "that is",
  "is the",
  "the question"
]
```

OpenSearch 會在 `text_entry._3gram` 欄位中儲存下列 3-gram：

```json
[
  "that is the",
  "is the question"
]
```

最後，OpenSearch 會對 3-gram 套用 edge n-gram 詞元篩選器，並將產生的詞彙儲存在 `text_entry._index_prefix` 欄位中：

```json
[
  "t",
  "th",
  "tha",
  "that",
  "that ",
  "that i",
  "that is",
  ...
]
```

接著，您可以使用 `multi_match` 查詢的 `bool_prefix` 類型，以任意順序比對詞彙：

```json
GET shakespeare/_search
{
  "query": {
    "multi_match": {
      "query": "uncle what",
      "type": "bool_prefix",
      "fields": [
        "text_entry",
        "text_entry._2gram",
        "text_entry._3gram"
      ]
    }
  },
  "size": 3
}
```
{% include copy-curl.html %}

字詞出現順序與查詢中順序相同的文件，在結果中的排名會較高：

```json
{
  "took": 10,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 4759,
      "relation": "eq"
    },
    "max_score": 5.8353033,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "2817",
        "_score": 5.8353033,
        "_source": {
          "type": "line",
          "line_id": 2818,
          "play_name": "Henry IV",
          "speech_number": 5,
          "line_number": "5.2.31",
          "speaker": "HOTSPUR",
          "text_entry": "Uncle, what news?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "79274",
        "_score": 5.3446827,
        "_source": {
          "type": "line",
          "line_id": 79275,
          "play_name": "Richard II",
          "speech_number": 29,
          "line_number": "2.1.187",
          "speaker": "KING RICHARD II",
          "text_entry": "Why, uncle, whats the matter?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "101583",
        "_score": 4.965349,
        "_source": {
          "type": "line",
          "line_id": 101584,
          "play_name": "Troilus and Cressida",
          "speech_number": 39,
          "line_number": "4.2.87",
          "speaker": "CRESSIDA",
          "text_entry": "Tell me, sweet uncle, whats the matter?"
        }
      }
    ]
  }
}
```

若要依順序比對詞彙，請使用 `match_phrase_prefix` 查詢：

```json
GET shakespeare/_search
{
  "query": {
    "match_phrase_prefix": {
      "text_entry": "uncle wha"
    }
  },
  "size": 3
}
```
{% include copy-curl.html %}

回應中包含符合該前綴的文件：

```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 6,
      "relation": "eq"
    },
    "max_score": 7.443927,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "2817",
        "_score": 7.443927,
        "_source": {
          "type": "line",
          "line_id": 2818,
          "play_name": "Henry IV",
          "speech_number": 5,
          "line_number": "5.2.31",
          "speaker": "HOTSPUR",
          "text_entry": "Uncle, what news?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "6789",
        "_score": 7.443927,
        "_source": {
          "type": "line",
          "line_id": 6790,
          "play_name": "Henry VI Part 2",
          "speech_number": 60,
          "line_number": "1.3.202",
          "speaker": "KING HENRY VI",
          "text_entry": "Uncle, what shall we say to this in law?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "7877",
        "_score": 7.443927,
        "_source": {
          "type": "line",
          "line_id": 7878,
          "play_name": "Henry VI Part 2",
          "speech_number": 13,
          "line_number": "3.2.28",
          "speaker": "KING HENRY VI",
          "text_entry": "Where is our uncle? whats the matter, Suffolk?"
        }
      }
    ]
  }
}
```

若要將最後一個詞彙視為完整單字進行比對，請使用 `match_phrase` 查詢：

```json
GET shakespeare/_search
{
  "query": {
    "match_phrase": {
      "text_entry": "uncle what"
    }
  },
  "size": 5
}
```
{% include copy-curl.html %}

回應中包含完全相符的結果：

```json
{
  "took": 1,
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
    "max_score": 6.5624785,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "2817",
        "_score": 6.5624785,
        "_source": {
          "type": "line",
          "line_id": 2818,
          "play_name": "Henry IV",
          "speech_number": 5,
          "line_number": "5.2.31",
          "speaker": "HOTSPUR",
          "text_entry": "Uncle, what news?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "6789",
        "_score": 4.3008714,
        "_source": {
          "type": "line",
          "line_id": 6790,
          "play_name": "Henry VI Part 2",
          "speech_number": 60,
          "line_number": "1.3.202",
          "speaker": "KING HENRY VI",
          "text_entry": "Uncle, what shall we say to this in law?"
        }
      },
      {
        "_index": "shakespeare",
        "_id": "100955",
        "_score": 4.067258,
        "_source": {
          "type": "line",
          "line_id": 100956,
          "play_name": "Troilus and Cressida",
          "speech_number": 28,
          "line_number": "3.2.98",
          "speaker": "CRESSIDA",
          "text_entry": "Well, uncle, what folly I commit, I dedicate to you."
        }
      }
    ]
  }
}
```

如果您從先前的 `match_phrase` 查詢中移除查詢的最後一個字母，則先前回應中的文件都不會傳回：

```json
GET shakespeare/_search
{
  "query": {
    "match_phrase": {
      "text_entry": "uncle wha"
    }
  }
}
```
{% include copy-curl.html %}

回應中不包含任何文件：

```json
{
  "took": 1,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 0,
      "relation": "eq"
    },
    "max_score": null,
    "hits": []
  }
}
```

如需詳細資訊，請參閱[邊輸入邊搜尋欄位類型]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/search-as-you-type/)。
