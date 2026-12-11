---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "文字"
nav_order: 15
has_children: false
parent: String field types
grand_parent: Supported field types
redirect_from:
  - /opensearch/supported-field-types/text/
  - /field-types/supported-field-types/text/
  - /field-types/text/
---

# 文字欄位類型
**於 1.0 版推出**
{: .label .label-purple }

`text` 欄位類型包含經過分析的字串。由於它允許部分比對，因此用於全文搜尋。搜尋多個詞彙時，可能只比對到其中部分詞彙，而非全部。視分析器而定，結果可以不區分大小寫、經過詞幹提取、移除停用詞、套用同義詞等。


若您需要將欄位用於精確值搜尋，請改為將其對應為 [`keyword`]({{site.url}}{{site.baseurl}}/opensearch/supported-field-types/keyword/)。
{: .note }

[`match_only_text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/match-only-text/) 欄位是 `text` 欄位的空間最佳化版本。若您不需要查詢片語或使用位置查詢，請將欄位對應為 `match_only_text`，而非 `text`。位置查詢是指詞彙在片語中的位置很重要的查詢，例如 interval 或 span 查詢。 
{: .note}

## 範例

建立含有文字欄位的對應：

```json
PUT movies
{
  "mappings" : {
    "properties" : {
      "title" : {
        "type" :  "text"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 參數

下表列出文字欄位類型可接受的參數。所有參數皆為選用。

參數 | 說明 
:--- | :---
`analyzer` | 此欄位所使用的分析器。預設會在編製索引時與搜尋時使用。若要在搜尋時覆寫，請設定 `search_analyzer` 參數。預設為 `standard` 分析器，該分析器採用以文法為基礎的斷詞方式，並以 [Unicode 文字分段](https://unicode.org/reports/tr29/)演算法為基礎。如需更多資訊，請參閱[分析器]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/analyzer/)。
`boost` | 浮點數值，指定此欄位對相關性分數的權重。大於 1.0 的值會提高欄位的相關性。介於 0.0 與 1.0 之間的值會降低欄位的相關性。預設為 1.0。可動態更新。如需更多資訊，請參閱[權重提升]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/boost/)。
`eager_global_ordinals` | 指定是否應在重新整理時預先載入全域序數。若欄位經常用於彙總，應將此參數設為 `true`。預設為 `false`。可動態更新。如需更多資訊，請參閱[預先載入全域序數]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/eager_global_ordinals/)。
`fielddata` | 布林值，指定是否存取此欄位經過分析的詞元，以用於排序、彙總及指令碼。預設為 `false`。可動態更新。如需更多資訊，請參閱[欄位資料]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/field-data/)。
`fielddata_frequency_filter` | JSON 物件，指定只將文件頻率介於 `min` 與 `max` 值之間（以絕對數值或百分比提供）的已分析詞元載入記憶體。頻率是依分段計算。參數：`min`、`max`、`min_segment_size`。預設為載入所有已分析詞元。可動態更新。
`fields` | 若要以多種方式為同一字串編製索引（例如同時作為 keyword 與 text），請提供 fields 參數。您可以指定欄位的某個版本用於搜尋，另一個版本用於排序與彙總。如需更多資訊，請參閱[多重欄位]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/fields/)。
`index` | 布林值，指定欄位是否應可供搜尋。預設為 `true`。如需更多資訊，請參閱[索引]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/index-parameter/)。
`index_options` | 指定要儲存在索引中，用於搜尋與醒目提示的資訊。有效值：`docs`（僅文件編號）、`freqs`（文件編號與詞彙頻率）、`positions`（文件編號、詞彙頻率與詞彙位置）、`offsets`（文件編號、詞彙頻率、詞彙位置，以及起始與結束字元位移）。預設為 `positions`。如需更多資訊，請參閱[索引選項]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/index-options/)。
`index_phrases` | 布林值，指定是否另外為 2-gram 編製索引。2-gram 是此欄位字串中兩個連續單字的組合。可加快不含詞距 (slop) 的精確片語查詢，但索引會變大。在未移除停用詞時效果最佳。預設為 `false`。如需更多資訊，請參閱[索引片語]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/index-phrases/)。
`index_prefixes` | JSON 物件，指定另外為詞彙前綴編製索引。前綴的字元數介於 `min_chars` 與 `max_chars` 之間（含）。可加快前綴搜尋，但索引會變大。選用參數：`min_chars`、`max_chars`。預設 `min_chars` 為 2，`max_chars` 為 5。如需更多資訊，請參閱[索引前綴]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/index-prefixes/)。
`meta` | 接受此欄位的中繼資料。如需更多資訊，請參閱[中繼資料]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/meta/)。
`norms` | 布林值，指定計算相關性分數時是否應使用欄位長度。預設為 `true`。如需更多資訊，請參閱[正規化因子]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/norms/)。
`position_increment_gap` | 分析文字欄位時，會為其指派位置。若欄位包含字串陣列，且這些位置是連續的，可能導致跨不同陣列元素進行比對。為避免此情況，會在連續的陣列元素之間插入人為間隔。您可以指定整數 `position_increment_gap` 來變更此間隔。注意：若 `slop` 大於 `position_element_gap`，可能會發生跨不同陣列元素的比對。預設為 100。可動態更新。如需更多資訊，請參閱[位置遞增間隔]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/position-increment-gap/)。
`similarity` | 用於計算相關性分數的排名演算法。預設為 `BM25`。如需更多資訊，請參閱[相似度]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/similarity/)。
[`term_vector`](#term-vector-parameter) | 布林值，指定是否應儲存此欄位的詞彙向量。預設為 `no`。

## 詞彙向量參數

詞彙向量 (term vector) 會在分析期間產生。其中包含：
- 詞彙清單。
- 每個詞彙的序數位置。
- 搜尋字串在欄位中的起始與結束字元位移。
- 酬載（若有）。每個詞彙都可以有與該詞彙位置相關聯的自訂二進位資料。

`term_vector` 欄位包含一個 JSON 物件，可接受下列參數。

參數 | 儲存的值
:--- | :---
`no` | 無。此為預設值。
`yes` | 欄位中的詞彙。
`with_offsets` | 詞彙與字元位移。
`with_positions_offsets` | 詞彙、位置與字元位移。
`with_positions_offsets_payloads` | 詞彙、位置、字元位移與酬載。
`with_positions` | 詞彙與位置。
`with_positions_payloads` | 詞彙、位置與酬載。

儲存位置對鄰近查詢很有用。儲存字元位移對醒目提示很有用。
{: .tip }

### 詞彙向量參數範例

建立含有文字欄位的對應，並在詞彙向量中儲存字元位移：

```json
PUT testindex
{
  "mappings" : {
    "properties" : {
      "dob" : {
        "type" :  "text",
        "term_vector": "with_positions_offsets"
      }
    }
  }
}
```
{% include copy-curl.html %}

為含有文字欄位的文件編製索引：

```json
PUT testindex/_doc/1
{
    "dob" : "The patient's date of birth."
}
```
{% include copy-curl.html %}

查詢「date of birth」，並在原始欄位中醒目提示：

```json
GET testindex/_search
{
  "query": {
    "match": {
      "dob": "date of birth"
    }
  },
  "highlight": {
    "fields": {
      "dob": {} 
    }
  }
}
```
{% include copy-curl.html %}

回應中會醒目提示「date of birth」這幾個字：

```json
{
  "took" : 854,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 1,
      "relation" : "eq"
    },
    "max_score" : 0.8630463,
    "hits" : [
      {
        "_index" : "testindex",
        "_type" : "_doc",
        "_id" : "1",
        "_score" : 0.8630463,
        "_source" : {
          "text" : "The patient's date of birth."
        },
        "highlight" : {
          "text" : [
            "The patient's <em>date</em> <em>of</em> <em>birth</em>."
          ]
        }
      }
    ]
  }
}
```
