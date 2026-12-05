---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "醒目提示查詢相符項目"
parent: Customizing search results
nav_order: 70
redirect_from:
  - /opensearch/search/highlight/
---

# 醒目提示查詢相符項目

醒目提示會標示欄位中與搜尋查詢相符的部分，讓您能向使用者顯示查詢在何處相符。當您請求醒目提示時，回應中的每個命中結果都會包含一個 `highlight` 物件，其中列出每個醒目提示欄位的相符片段。

若要醒目提示查詢相符項目，請在請求本文中與 `query` 相同的層級新增 `highlight` 物件，並在其 `fields` 物件中列出要醒目提示的欄位：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": "life"
    }
  },
  "size": 3,
  "highlight": {
    "fields": {
      "text_entry": {}
    }
  }
}
```
{% include copy-curl.html %}

在回應中，每個命中結果都包含一個 `highlight` 物件，其中相符的詞彙會以 `<em>` 標籤括住：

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
      "value": 805,
      "relation": "eq"
    },
    "max_score": 3.3864758,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "33765",
        "_score": 3.3864758,
        "_source": {
          "type": "line",
          "line_id": 33766,
          "play_name": "Hamlet",
          "speech_number": 60,
          "line_number": "2.2.233",
          "speaker": "HAMLET",
          "text_entry": "my life, except my life."
        },
        "highlight": {
          "text_entry": [
            "my <em>life</em>, except my <em>life</em>."
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "51877",
        "_score": 3.1241102,
        "_source": {
          "type": "line",
          "line_id": 51878,
          "play_name": "King Lear",
          "speech_number": 18,
          "line_number": "4.6.52",
          "speaker": "EDGAR",
          "text_entry": "The treasury of life, when life itself"
        },
        "highlight": {
          "text_entry": [
            "The treasury of <em>life</em>, when <em>life</em> itself"
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "39245",
        "_score": 3.0076036,
        "_source": {
          "type": "line",
          "line_id": 39246,
          "play_name": "Henry V",
          "speech_number": 7,
          "line_number": "4.7.31",
          "speaker": "FLUELLEN",
          "text_entry": "mark Alexanders life well, Harry of Monmouths life"
        },
        "highlight": {
          "text_entry": [
            "mark Alexanders <em>life</em> well, Harry of Monmouths <em>life</em>"
          ]
        }
      }
    ]
  }
}
```

醒目提示器會處理原始欄位文字。如果欄位對應將 `store` 設為 `true`，OpenSearch 會從已儲存的欄位載入文字。如果欄位未儲存，OpenSearch 會從 `_source` 欄位載入文字。若要一律從 `_source` 載入文字，請將 `force_source` 參數設為 `true`。

即使搜尋使用同義詞或詞幹提取，醒目提示仍會標示原始詞彙。
{: .note}

## 取得位移的方法

若要醒目提示某個詞彙，醒目提示器需要該詞彙在原始文字中的起始與結束字元位移。醒目提示器可從下列來源取得位移：

- Postings（倒排清單）：文件編製索引時，OpenSearch 會建立倒排索引，將每個經過分析的詞彙對應到包含該詞彙的文件。這些對應稱為 _postings_。如果您在為[文字欄位]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/)定義對應時將 `index_options` 參數設為 `offsets`，OpenSearch 也會在 postings 中儲存每個詞彙的起始與結束字元位移。在醒目提示期間，醒目提示器會直接在 postings 上重新執行原始查詢以找出每個詞彙，因此不需要重新分析文字。儲存位移可讓大型欄位的醒目提示更有效率。位移需要額外的磁碟空間，但比詞彙向量少。

- 詞彙向量（Term vectors）：如果您在為文字欄位定義對應時將 [`term_vector` 參數]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/#term-vector-parameter)設為 `with_positions_offsets`，醒目提示器會使用詞彙向量來醒目提示該欄位。詞彙向量需要最多的磁碟空間。不過，對於大於 1 MB 的欄位，以及 `prefix` 或 `wildcard` 等多詞彙查詢，詞彙向量能讓醒目提示更快，因為詞彙向量可讓您存取每份文件的詞彙字典。

- 文字重新分析：如果既沒有含位移的 postings，也沒有詞彙向量，醒目提示器會重新分析文字。對於每份文件和每個要醒目提示的欄位，醒目提示器會建立一個小型的記憶體內索引，並透過 Lucene 查詢執行規劃器重新執行原始查詢，以存取目前文件的低階比對資訊。重新分析文字在大多數使用案例中都表現良好，但對於大型欄位需要更多記憶體與時間。

## 文字分割與評分

為了建立醒目提示，醒目提示器會將欄位文字分割成片段、依據查詢為片段評分，並傳回分數最高的片段，其中相符的詞彙會以醒目提示標籤括住。各醒目提示器類型在下列方面有所不同：

- 將文字分割成片段：`plain` 醒目提示器純粹依長度分割文字：每當文字超過 `fragment_size` 的下一個倍數時，就會開始新的片段。因此，片段可能會在句子中間開始或結束，或以標點符號開始或結束。`unified` 和 `fvh` 醒目提示器會使用句子邊界，因此在 `fragment_size` 允許的情況下，片段會包含完整的句子。
- 為片段評分：`plain` 醒目提示器會依片段所包含的不重複查詢詞彙數量為其評分，其中每個詞彙會貢獻其提升值（boost，預設為 1）。`fvh` 醒目提示器會計算查詢詞彙的每一次出現。`unified` 醒目提示器使用 BM25 演算法為片段評分。使用 `number_of_fragments` 參數指定要傳回多少個最佳片段。
- 醒目提示詞彙：醒目提示器會從查詢中擷取個別的詞彙、片語和前綴，並在選取的片段中將其醒目提示。醒目提示器不會評估查詢的布林邏輯。如需詳細資訊，請參閱[查詢限制](#query-limitations)。

例如，為產品評論建立索引：

```json
PUT /product-reviews
{
  "mappings": {
    "properties": {
      "product": {
        "type": "text",
        "analyzer": "english"
      },
      "review": {
        "type": "text",
        "analyzer": "english"
      }
    }
  }
}
```
{% include copy-curl.html %}

將一則評論新增至索引：

```json
PUT /product-reviews/_doc/1?refresh=true
{
  "product": "Ridgeline two-person tent",
  "review": "The tent kept us dry during two nights of heavy rain. Setting it up took ten minutes. The only problem was the zipper on the tent door, which jammed twice. Overall, a great tent for the price."
}
```
{% include copy-curl.html %}

下列請求使用 `plain` 醒目提示器醒目提示 `tent`，並將 `fragment_size` 設為 40 個字元：

```json
GET /product-reviews/_search
{
  "query": {
    "match": {
      "review": "tent"
    }
  },
  "highlight": {
    "number_of_fragments": 3,
    "fields": {
      "review": {
        "type": "plain",
        "fragment_size": 40
      }
    }
  }
}
```
{% include copy-curl.html %}

`plain` 醒目提示器依長度分割文字，因此第三個片段會以前一個句子結尾的句點開頭：

```json
"highlight": {
  "review": [
    "The <em>tent</em> kept us dry during two nights",
    " on the <em>tent</em> door, which jammed twice",
    ". Overall, a great <em>tent</em> for the price."
  ]
}
```

如果您使用 `unified` 醒目提示器執行相同的請求，每個片段都會從句子的開頭開始：

```json
"highlight": {
  "review": [
    "The <em>tent</em> kept us dry during two nights of",
    "The only problem was the zipper on the <em>tent</em>",
    "Overall, a great <em>tent</em> for the price."
  ]
}
```

## 醒目提示器類型

OpenSearch 支援四種醒目提示器類型：`unified`、`fvh`（fast vector highlighter）、`plain` 和 `semantic`。

下表列出各醒目提示器類型取得位移（offset）的方法。

醒目提示器 | 取得位移的方法
:--- | :---
[`unified`](#the-unified-highlighter) | 若 `term_vector` 設為 `with_positions_offsets`，則使用詞彙向量（term vector）；<br>若 `index_options` 設為 `offsets`，則使用 postings；<br>若兩者皆未設定，則重新分析文字。
[`fvh`](#the-fvh-highlighter) | 詞彙向量。
[`plain`](#the-plain-highlighter) | 重新分析文字。
[`semantic`](#the-semantic-highlighter) | 模型推論。

### 設定醒目提示器類型

若要設定醒目提示器類型，請在 `type` 欄位中指定：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": "life"
    }
  },
  "highlight": {
    "fields": {
      "text_entry": { "type": "plain" }
    }
  }
}
```
{% include copy-curl.html %}

### `unified` 醒目提示器

`unified` 醒目提示器以 Lucene Unified Highlighter 為基礎，是 OpenSearch 的預設醒目提示器。它會將文字分割成句子，並將這些句子視為個別文件，使用 BM25 演算法依相似度為句子評分。`unified` 醒目提示器支援精確片語與多詞彙醒目提示，包括模糊（fuzzy）、前綴（prefix）與規則運算式（regex）。若您使用複雜查詢在多份文件中醒目提示多個欄位，建議在以 postings 位移或詞彙向量編製索引的欄位上使用 `unified` 醒目提示器。

### `fvh` 醒目提示器

`fvh` 醒目提示器以 Lucene Fast Vector Highlighter 為基礎。若要使用此醒目提示器，請將要醒目提示之欄位的 `term_vector` 對應參數設為 `with_positions_offsets`，這會增加索引大小。`fvh` 醒目提示器可將多個欄位中相符的詞彙合併為一個結果。它也能依相符項目的位置指派權重，因此當您醒目提示的查詢對片語相符項目的提升權重高於詞彙相符項目時，可以將片語相符項目排在詞彙相符項目之前。此外，您可以使用 `boundary_scanner` 參數設定所傳回文字片段的邊界，並使用不同的標籤醒目提示不同的詞彙。

### `plain` 醒目提示器

`plain` 醒目提示器以標準 Lucene highlighter 為基礎。它要求要醒目提示的欄位必須個別儲存，或儲存在 `_source` 欄位中。`plain` 醒目提示器會反映查詢比對邏輯，特別是詞語重要性及片語查詢中的位置。它適用於大多數使用案例，但對於大型欄位可能較慢，因為它必須重新分析要醒目提示的文字。

### `semantic` 醒目提示器
**3.0 版推出**
{: .label .label-purple }

`semantic` 醒目提示器使用機器學習（ML）模型，找出並醒目提示文字欄位中與查詢在語意上最相關的句子。醒目提示器會將欄位內容傳送至已部署的 ML 模型進行推論，因此即使句子不包含查詢詞彙，也能醒目提示在脈絡上相關的句子。`semantic` 醒目提示器會醒目提示完整句子。

`semantic` 醒目提示器支援兩種處理模式：

- 單次推論模式（預設）：針對每份文件向模型傳送一個推論請求。同時支援本機與外部託管的模型。
- [批次推論模式](#batch-inference-mode)：在單一推論請求中將所有文件的內容傳送至模型，當回應包含許多文件時可降低延遲。需要使用外部託管的模型。

在生產環境中，建議使用外部託管的模型並啟用批次推論模式。
{: .tip}

如需範例，請參閱[使用語意醒目提示](#using-semantic-highlighting)。

## 醒目提示參數

大多數醒目提示參數都可以在全域層級的 `highlight` 物件中指定，或在欄位層級 `fields` 內的欄位物件中指定。欄位層級設定會覆寫全域設定。如需範例，請參閱[覆寫全域設定](#overriding-global-settings)。

下表說明醒目提示參數。

參數 | 說明
:--- | :---
`type` | 要使用的醒目提示器。有效值為 `unified`、`fvh`、`plain` 和 `semantic`。預設為 `unified`。
`fields` | 要醒目提示的欄位。只能在全域層級指定。欄位名稱支援萬用字元運算式。例如，將 `fields` 設為 `my_field*`，即可醒目提示名稱以 `my_field` 開頭的所有欄位。使用萬用字元運算式時，只會醒目提示 `text`、`match_only_text` 和 `keyword` 欄位。若要醒目提示其他類型的欄位，請明確指定欄位名稱。
`force_source` | 若為 `true`，即使欄位是個別儲存，醒目提示器仍會從 `_source` 欄位載入欄位文字。預設為 `false`。
`require_field_match` | 若為 `true`，只會醒目提示包含查詢相符項目的欄位。若要醒目提示 `fields` 中列出的所有欄位，請將此參數設為 `false`。預設為 `true`。
`pre_tags` | 要插入在每個醒目提示詞彙之前的標籤，以字串陣列指定。預設為 `["<em>"]`。只有 `fvh` 醒目提示器會使用多個標籤，其他醒目提示器則使用陣列中的第一個標籤。
`post_tags` | 要插入在每個醒目提示詞彙之後的標籤，以字串陣列指定。預設為 `["</em>"]`。只有 `fvh` 醒目提示器會使用多個標籤，其他醒目提示器則使用陣列中的第一個標籤。
`tags_schema` | 將此參數設為 `styled`，即可使用內建的標籤結構描述。只能在全域層級指定。在 `styled` 結構描述中，`pre_tags` 為 `<em class="hlt1">`、`<em class="hlt2">`、`<em class="hlt3">`、`<em class="hlt4">`、`<em class="hlt5">`、`<em class="hlt6">`、`<em class="hlt7">`、`<em class="hlt8">`、`<em class="hlt9">` 和 `<em class="hlt10">`，而 `post_tags` 為 `</em>`。
`boundary_chars` | 包含所有邊界字元的字串，在 `boundary_scanner` 設為 `chars` 時使用。預設為 `".,!? \t\n"`。
`boundary_scanner` | 指定如何分割醒目提示片段。僅適用於 `unified` 和 `fvh` 醒目提示器。有效值如下：<br>- `sentence`：依 [BreakIterator](https://docs.oracle.com/javase/8/docs/api/java/text/BreakIterator.html) 所定義的句子邊界分割醒目提示片段。您可以在 `boundary_scanner_locale` 參數中指定 BreakIterator 的地區設定。此為 `unified` 醒目提示器的預設值。<br>- `word`：依 [BreakIterator](https://docs.oracle.com/javase/8/docs/api/java/text/BreakIterator.html) 所定義的字詞邊界分割醒目提示片段。您可以在 `boundary_scanner_locale` 參數中指定 BreakIterator 的地區設定。<br>- `chars`：在 `boundary_chars` 中列出的任一字元處分割醒目提示片段。僅適用於 `fvh` 醒目提示器。此為 `fvh` 醒目提示器的預設值。
`boundary_scanner_locale` | `boundary_scanner` 用來尋找句子與字詞邊界的[地區設定](https://docs.oracle.com/javase/8/docs/api/java/util/Locale.html)。有效值為語言標籤（例如 `"en-US"`）。預設為 [Locale.ROOT](https://docs.oracle.com/javase/8/docs/api/java/util/Locale.html#ROOT)。
`boundary_max_scan` | 當 `boundary_scanner` 設為 `chars` 時，掃描邊界字元的範圍。僅適用於 `fvh` 醒目提示器。預設為 `20`。
`encoder` | 指定是否在傳回醒目提示片段之前進行 HTML 編碼。只能在全域層級指定。有效值為 `default`（不編碼）或 `html`（先逸出文字中的 HTML，再插入醒目提示標籤）。例如，若欄位文字為 `<h3>Great tent</h3>` 且 `encoder` 設為 `html`，則醒目提示後的文字為 `"&lt;h3&gt;Great <em>tent</em>&lt;&#x2F;h3&gt;"`。預設為 `default`。
`fragmenter` | 指定如何將文字分割成醒目提示片段。僅適用於 `plain` 醒目提示器。有效值如下：<br>- `span`（預設）：將文字分割成大小相同的片段，但會盡量避免在醒目提示的詞彙之間分割文字。<br>- `simple`：將文字分割成大小相同的片段。
`fragment_offset` | 開始醒目提示的字元位移。只能在欄位層級指定。僅適用於 `fvh` 醒目提示器。
`fragment_size` | 醒目提示片段的大小，以字元數指定。若 `number_of_fragments` 設為 `0`，則會忽略 `fragment_size`。預設為 `100`。
`number_of_fragments` | 要傳回的片段數量上限。若 `number_of_fragments` 設為 `0`，OpenSearch 會傳回完整的欄位內容，並醒目提示其中的相符項目。預設為 `5`。
`order` | 醒目提示片段的排序順序。有效值為 `none`（依片段在欄位中出現的順序傳回）和 `score`（依相關性排序片段）。每種醒目提示器使用不同的演算法計算相關性分數。預設為 `none`。
`highlight_query` | 一個查詢，其相符項目會取代搜尋查詢的相符項目而被醒目提示。如需詳細資訊，請參閱[指定醒目提示查詢](#specifying-a-highlight-query)。
`matched_fields` | 合併多個欄位的相符項目，以醒目提示單一欄位。只能在欄位層級指定。僅適用於 `unified` 和 `fvh` 醒目提示器。如需詳細資訊，請參閱[合併不同欄位的相符項目以醒目提示單一欄位](#combining-matches-from-different-fields-to-highlight-one-field)。
`no_match_size` | 若欄位不包含可醒目提示的相符片段，從欄位開頭起要傳回的字元數。預設為 `0`。
`phrase_limit` | 文件中要分析的相符片語數量上限。可限制 `fvh` 醒目提示器耗用的記憶體。若您使用 `matched_fields`，`phrase_limit` 會分別套用至每個相符欄位。較高的 `phrase_limit` 會增加查詢時間與記憶體耗用量。僅適用於 `fvh` 醒目提示器。預設為 `256`。
`max_analyzer_offset` | 要為醒目提示而分析的字元數上限。醒目提示器只會醒目提示欄位前 `max_analyzer_offset` 個字元內的相符項目。不得超過 `index.highlight.max_analyzed_offset` 索引設定的值（預設為 `1000000`）。如需詳細資訊，請參閱[醒目提示長欄位](#highlighting-long-fields)。
`options` | 包含醒目提示器專屬選項的物件。由 `semantic` 醒目提示器使用。如需詳細資訊，請參閱[語意醒目提示器選項](#semantic-highlighter-options)。

`unified` 醒目提示器的句子掃描器會將長度超過 `fragment_size` 的句子，在達到 `fragment_size` 後的第一個字詞邊界處分割。若要傳回完整句子而不加以分割，請將 `fragment_size` 設為 `0`。
{: .note}

### 醒目提示長欄位

當醒目提示器需要重新分析欄位的文字時，OpenSearch 會將其分析的字元數限制為 `index.highlight.max_analyzed_offset` 索引設定的值（預設為 `1000000`）。如果必須重新分析的欄位長度超過此限制，整個搜尋請求就會失敗。`plain` 醒目提示器一律會重新分析文字。`unified` 醒目提示器只會針對編製索引時未包含位移或詞彙向量的欄位重新分析文字，而 `fvh` 醒目提示器則從不重新分析文字。

若要醒目提示長欄位而不使請求失敗，請將 `max_analyzer_offset` 設定為低於 `index.highlight.max_analyzed_offset` 的值。醒目提示器接著只會分析欄位的前 `max_analyzer_offset` 個字元，並醒目提示其中的相符項目。

### 語意醒目提示器選項

`semantic` 醒目提示器支援 `options` 物件中的下列欄位。您可以在全域或欄位層級指定 `options` 物件。

欄位 | 資料類型 | 說明
:--- | :--- | :---
`model_id` | 字串 | 用於醒目提示的已部署 ML 模型 ID。必要。在批次推論模式中，模型必須是外部託管的模型。如需詳細資訊，請參閱[連線至外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/)。
`max_inference_batch_size` | 整數 | 在批次推論模式中，每個推論請求所包含的文件數上限。如果要醒目提示的文件數超過此值，OpenSearch 會以此大小分批傳送文件。預設為 `100`。
`encoder` | 字串 | 指定是否在傳回醒目提示片段之前先對其進行 HTML 編碼。`semantic` 醒目提示器不使用 `encoder` 醒目提示參數，因此請在 `options` 物件中指定此欄位。有效值為 `default`（不編碼）和 `html`。預設為 `default`。
`no_match_size` | 整數 | 如果模型在欄位中找不到相關的句子，從欄位開頭起算要傳回的字元數。`semantic` 醒目提示器不使用 `no_match_size` 醒目提示參數，因此請在 `options` 物件中指定此欄位。預設為 `0`。

## 變更醒目提示標籤

請設計您的應用程式程式碼，以剖析 `highlight` 物件中的結果，並對搜尋詞彙執行動作，例如變更其顏色或套用粗體或斜體格式。

若要變更預設的 `em` 標籤，請在 `pre_tags` 和 `post_tags` 參數中指定新標籤：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "play_name": "Henry IV"
    }
  },
  "size": 3,
  "highlight": {
    "pre_tags": [
      "<strong>"
    ],
    "post_tags": [
      "</strong>"
    ],
    "fields": {
      "play_name": {}
    }
  }
}
```
{% include copy-curl.html %}

在回應中，劇作名稱會以新標籤括住：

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
      "value": 3205,
      "relation": "eq"
    },
    "max_score": 1.0,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "0",
        "_score": 1.0,
        "_source": {
          "type": "act",
          "line_id": 1,
          "play_name": "Henry IV",
          "speech_number": "",
          "line_number": "",
          "speaker": "",
          "text_entry": "ACT I"
        },
        "highlight": {
          "play_name": [
            "<strong>Henry IV</strong>"
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "1",
        "_score": 1.0,
        "_source": {
          "type": "scene",
          "line_id": 2,
          "play_name": "Henry IV",
          "speech_number": "",
          "line_number": "",
          "speaker": "",
          "text_entry": "SCENE I. London. The palace."
        },
        "highlight": {
          "play_name": [
            "<strong>Henry IV</strong>"
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "2",
        "_score": 1.0,
        "_source": {
          "type": "line",
          "line_id": 3,
          "play_name": "Henry IV",
          "speech_number": "",
          "line_number": "",
          "speaker": "",
          "text_entry": "Enter KING HENRY, LORD JOHN OF LANCASTER, the EARL of WESTMORELAND, SIR WALTER BLUNT, and others"
        },
        "highlight": {
          "play_name": [
            "<strong>Henry IV</strong>"
          ]
        }
      }
    ]
  }
}
```

## 覆寫全域設定

您可以全域指定醒目提示參數，並針對個別欄位加以覆寫。下列請求會全域設定 `number_of_fragments` 和 `fragment_size`。對於 `product` 欄位，它會將 `number_of_fragments` 設定為 `0`，以傳回整個欄位內容。對於 `review` 欄位，它會依相關性排序片段，並使用 `<strong>` 標籤：

```json
GET /product-reviews/_search
{
  "_source": false,
  "query": {
    "multi_match": {
      "query": "tent",
      "fields": ["product", "review"]
    }
  },
  "highlight": {
    "number_of_fragments": 2,
    "fragment_size": 60,
    "fields": {
      "product": {
        "number_of_fragments": 0
      },
      "review": {
        "order": "score",
        "pre_tags": ["<strong>"],
        "post_tags": ["</strong>"]
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含整個 `product` 欄位，以及 `review` 欄位中分數最高的兩個片段：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.2054872,
    "hits": [
      {
        "_index": "product-reviews",
        "_id": "1",
        "_score": 0.2054872,
        "highlight": {
          "product": [
            "Ridgeline two-person <em>tent</em>"
          ],
          "review": [
            "Overall, a great <strong>tent</strong> for the price.",
            "The <strong>tent</strong> kept us dry during two nights of heavy rain."
          ]
        }
      }
    ]
  }
}
```

## 控制醒目提示片段

若要傳回整個欄位內容並醒目提示相符項目，請將 `number_of_fragments` 設定為 `0`。這對於標題等簡短欄位很實用。若要傳回不含相符項目之欄位的開頭部分，請將 `no_match_size` 設定為要傳回的字元數。

下列請求會搜尋 `review` 欄位，並傳回已醒目提示相符項目的完整評論。它還會傳回不含相符項目之 `product` 欄位的前 20 個字元：

```json
GET /product-reviews/_search
{
  "_source": false,
  "query": {
    "match": {
      "review": "zipper"
    }
  },
  "highlight": {
    "fields": {
      "review": {
        "number_of_fragments": 0
      },
      "product": {
        "no_match_size": 20
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含整個 `review` 欄位以及 `product` 欄位的開頭部分：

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
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.13076457,
    "hits": [
      {
        "_index": "product-reviews",
        "_id": "1",
        "_score": 0.13076457,
        "highlight": {
          "product": [
            "Ridgeline two-person"
          ],
          "review": [
            "The tent kept us dry during two nights of heavy rain. Setting it up took ten minutes. The only problem was the <em>zipper</em> on the tent door, which jammed twice. Overall, a great tent for the price."
          ]
        }
      }
    ]
  }
}
```

## 指定醒目提示查詢

根據預設，OpenSearch 只會醒目提示搜尋查詢的相符項目。如果您使用快速查詢取得相符的文件，再使用較慢的查詢（例如 `rescore_query`）精簡結果，則可以指定 `highlight_query` 來醒目提示精簡後查詢的相符項目。OpenSearch 只會醒目提示 `highlight_query` 的相符項目，不會檢查 `highlight_query` 是否與搜尋查詢相符。如果 `highlight_query` 未包含搜尋查詢，與文件相符的詞彙可能不會被醒目提示，而未相符的詞彙反而可能被醒目提示。因此，請在 `highlight_query` 中包含搜尋查詢，如下列範例所示：

```json
GET shakespeare/_search
{
  "query": {
    "match": {
      "text_entry": {
        "query": "thats my name"
      }
    }
  },
  "rescore": {
    "window_size": 20,
    "query": {
      "rescore_query": {
        "match_phrase": {
          "text_entry": {
            "query": "thats my name",
            "slop": 1
          }
        }
      },
      "rescore_query_weight": 5
    }
  },
  "_source": false,
  "size": 3,
  "highlight": {
    "order": "score",
    "fields": {
      "text_entry": {
        "highlight_query": {
          "bool": {
            "must": {
              "match": {
                "text_entry": {
                  "query": "thats my name"
                }
              }
            },
            "should": {
              "match_phrase": {
                "text_entry": {
                  "query": "that is my name",
                  "slop": 1,
                  "boost": 10.0
                }
              }
            },
            "minimum_should_match": 0
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

回應包含 `highlight_query` 醒目提示的相符項目：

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
      "value": 10000,
      "relation": "gte"
    },
    "max_score": 44.01722,
    "hits": [
      {
        "_index": "shakespeare",
        "_id": "23454",
        "_score": 44.01722,
        "highlight": {
          "text_entry": [
            "Ay, <em>thats</em> <em>my</em> <em>name</em>."
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "9221",
        "_score": 41.201828,
        "highlight": {
          "text_entry": [
            "Alexander Iden, <em>thats</em> <em>my</em> <em>name</em>;"
          ]
        }
      },
      {
        "_index": "shakespeare",
        "_id": "23329",
        "_score": 4.7640457,
        "highlight": {
          "text_entry": [
            "<em>Thats</em> <em>my</em> sister."
          ]
        }
      }
    ]
  }
}
```

## 合併不同欄位的相符項目以醒目提示單一欄位

使用 `unified` 或 `fvh` 醒目提示器時，您可以合併不同欄位的相符項目，以醒目提示單一欄位。此功能最常見的使用案例，是醒目提示以不同方式分析並保存在多欄位 (multi-fields) 中的文字。如果您使用 `fvh` 醒目提示器，`matched_fields` 清單中的所有欄位都必須將 `term_vector` 對應參數設為 `with_positions_offsets`。只有合併相符項目的欄位會被載入，因此只有該欄位能受益於將其 `store` 對應參數設為 `true`。

### 範例

建立一個索引，其中 `text_entry` 欄位使用 `standard` 分析器進行分析，並具有一個使用 `english` 分析器進行分析的 `english` 子欄位：

```json
PUT shakespeare-multifield
{
  "mappings": {
    "properties": {
      "text_entry": {
        "type": "text",
        "term_vector": "with_positions_offsets",
        "fields": {
          "english": {
            "type": "text",
            "analyzer": "english",
            "term_vector": "with_positions_offsets"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

將 `shakespeare` 索引中的文件複製到新索引：

```json
POST _reindex
{
  "source": {
    "index": "shakespeare"
  },
  "dest": {
    "index": "shakespeare-multifield"
  }
}
```
{% include copy-curl.html %}

`standard` 分析器會將 `text_entry` 欄位拆分為個別單字。您可以使用 Analyze API 確認這一點：

```json
GET shakespeare-multifield/_analyze
{
  "text": "bragging of thine",
  "field": "text_entry"
}
```
{% include copy-curl.html %}

回應包含依空白字元拆分的原始字串：

```json
{
  "tokens": [
    {
      "token": "bragging",
      "start_offset": 0,
      "end_offset": 8,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "of",
      "start_offset": 9,
      "end_offset": 11,
      "type": "<ALPHANUM>",
      "position": 1
    },
    {
      "token": "thine",
      "start_offset": 12,
      "end_offset": 17,
      "type": "<ALPHANUM>",
      "position": 2
    }
  ]
}
```

`english` 分析器不僅會將字串拆分為單字，還會對詞元進行詞幹還原並移除停用詞。您可以對 `text_entry.english` 欄位使用 Analyze API 確認這一點：

```json
GET shakespeare-multifield/_analyze
{
  "text": "bragging of thine",
  "field": "text_entry.english"
}
```
{% include copy-curl.html %}

回應包含經過詞幹還原的單字：

```json
{
  "tokens": [
    {
      "token": "brag",
      "start_offset": 0,
      "end_offset": 8,
      "type": "<ALPHANUM>",
      "position": 0
    },
    {
      "token": "thine",
      "start_offset": 12,
      "end_offset": 17,
      "type": "<ALPHANUM>",
      "position": 2
    }
  ]
}
```

若要搜尋單字 `bragging` 的所有形式，請使用下列查詢：

```json
GET shakespeare-multifield/_search
{
  "_source": false,
  "query": {
    "query_string": {
      "query": "text_entry.english:bragging",
      "fields": [
        "text_entry"
      ]
    }
  },
  "highlight": {
    "order": "score",
    "fields": {
      "text_entry": {
        "matched_fields": [
          "text_entry",
          "text_entry.english"
        ],
        "type": "fvh"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會醒目提示 `text_entry` 欄位中單字「bragging」的所有形式：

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
      "value": 26,
      "relation": "eq"
    },
    "max_score": 4.615305,
    "hits": [
      {
        "_index": "shakespeare-multifield",
        "_id": "56666",
        "_score": 4.615305,
        "highlight": {
          "text_entry": [
            "Is left this vault to <em>brag</em> of."
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "71445",
        "_score": 4.2202396,
        "highlight": {
          "text_entry": [
            "As under privilege of age to <em>brag</em>"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "86782",
        "_score": 4.2202396,
        "highlight": {
          "text_entry": [
            "<em>Brags</em> of his substance, not of ornament:"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "44531",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "A ramping fool, to <em>brag</em> and stamp and swear"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "63208",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "A thousand raw tricks of these <em>bragging</em> Jacks,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "73026",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "but for <em>bragging</em> and telling her fantastical lies:"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "85974",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "And, to say truth, Verona <em>brags</em> of him"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "96800",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "Agree these deeds with that proud <em>brag</em> of thine,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "18189",
        "_score": 3.603354,
        "highlight": {
          "text_entry": [
            "and Caesars thrasonical <em>brag</em> of I came, saw, and"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "32054",
        "_score": 3.603354,
        "highlight": {
          "text_entry": [
            "And then a mind put int, either our <em>brags</em>"
          ]
        }
      }
    ]
  }
}
```

若要讓單字「bragging」的原始形式獲得較高的分數，您可以提高 `text_entry` 欄位的權重：

```json
GET shakespeare-multifield/_search
{
  "_source": false,
  "query": {
    "query_string": {
      "query": "bragging",
      "fields": [
        "text_entry^5",
        "text_entry.english"
      ]
    }
  },
  "highlight": {
    "order": "score",
    "fields": {
      "text_entry": {
        "matched_fields": [
          "text_entry",
          "text_entry.english"
        ],
        "type": "fvh"
      }
    }
  }
}
```
{% include copy-curl.html %}

回應會優先列出包含單字「bragging」的文件：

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
      "value": 26,
      "relation": "eq"
    },
    "max_score": 22.612207,
    "hits": [
      {
        "_index": "shakespeare-multifield",
        "_id": "45739",
        "_score": 22.612207,
        "highlight": {
          "text_entry": [
            "Of <em>bragging</em> horror: so shall inferior eyes,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "63208",
        "_score": 21.398748,
        "highlight": {
          "text_entry": [
            "A thousand raw tricks of these <em>bragging</em> Jacks,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "68474",
        "_score": 21.398748,
        "highlight": {
          "text_entry": [
            "Thou coward, art thou <em>bragging</em> to the stars,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "73026",
        "_score": 21.398748,
        "highlight": {
          "text_entry": [
            "but for <em>bragging</em> and telling her fantastical lies:"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "39816",
        "_score": 20.308895,
        "highlight": {
          "text_entry": [
            "armour on my back, under the correction of <em>bragging</em>"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "63200",
        "_score": 20.308895,
        "highlight": {
          "text_entry": [
            "Like a fine <em>bragging</em> youth, and tell quaint lies,"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "56666",
        "_score": 4.615305,
        "highlight": {
          "text_entry": [
            "Is left this vault to <em>brag</em> of."
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "71445",
        "_score": 4.2202396,
        "highlight": {
          "text_entry": [
            "As under privilege of age to <em>brag</em>"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "86782",
        "_score": 4.2202396,
        "highlight": {
          "text_entry": [
            "<em>Brags</em> of his substance, not of ornament:"
          ]
        }
      },
      {
        "_index": "shakespeare-multifield",
        "_id": "44531",
        "_score": 3.8874764,
        "highlight": {
          "text_entry": [
            "A ramping fool, to <em>brag</em> and stamp and swear"
          ]
        }
      }
    ]
  }
}
```

## 使用語意醒目提示

使用 `semantic` 醒目提示器之前，您必須設定並部署句子醒目提示模型。如需在 OpenSearch 中使用機器學習模型的詳細資訊，請參閱[整合機器學習模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/integrating-ml-models/)。如需 OpenSearch 提供的句子醒目提示模型相關資訊，請參閱[語意句子醒目提示模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/pretrained-models/#semantic-sentence-highlighting-models)。如需逐步指南，請參閱[使用語意醒目提示]({{site.url}}{{site.baseurl}}/tutorials/vector-search/semantic-highlighting-tutorial/)。

### 單一推論模式

若要使用 `semantic` 醒目提示器，請將該欄位的 `type` 設為 `semantic`，並在 `options` 物件的 `model_id` 欄位中提供已部署之句子醒目提示模型的 ID。下列請求使用 `neural` 查詢來尋找與 `treatments for neurodegenerative diseases` 相關的文件，並醒目提示每份文件中最相關的句子：

```json
GET /neural-search-index/_search
{
  "_source": {
    "excludes": ["text_embedding"]
  },
  "query": {
    "neural": {
      "text_embedding": {
        "query_text": "treatments for neurodegenerative diseases",
        "model_id": "<text-embedding-model-id>",
        "k": 5
      }
    }
  },
  "highlight": {
    "fields": {
      "text": {
        "type": "semantic"
      }
    },
    "options": {
      "model_id": "<sentence-highlighting-model-id>"
    }
  }
}
```
{% include copy-curl.html %}

在回應中，每份相符的文件都包含一個 `highlight` 物件，其中語意上最相關的句子會以 `<em>` 標籤括住。模型在第三份文件中找不到相關的句子，因此該命中結果不包含 `highlight` 物件：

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
    "max_score": 0.5271682,
    "hits": [
      {
        "_index": "neural-search-index",
        "_id": "1",
        "_score": 0.5271682,
        "_source": {
          "text": "Alzheimer's disease is a progressive neurodegenerative disorder characterized by accumulation of amyloid-beta plaques and neurofibrillary tangles in the brain. ..."
        },
        "highlight": {
          "text": [
            "Alzheimer's disease is a progressive neurodegenerative disorder characterized by accumulation of amyloid-beta plaques and neurofibrillary tangles in the brain. Early symptoms include short-term memory impairment, followed by language difficulties, disorientation, and behavioral changes. While traditional treatments such as cholinesterase inhibitors and memantine provide modest symptomatic relief, they do not alter disease progression. <em>Recent clinical trials investigating monoclonal antibodies targeting amyloid-beta, including aducanumab, lecanemab, and donanemab, have shown promise in reducing plaque burden and slowing cognitive decline.</em> Early diagnosis using biomarkers such as cerebrospinal fluid analysis and PET imaging may facilitate timely intervention and improved outcomes."
          ]
        }
      },
      {
        "_index": "neural-search-index",
        "_id": "2",
        "_score": 0.4364841,
        "_source": {
          "text": "Major depressive disorder is characterized by persistent feelings of sadness, anhedonia, and neurovegetative symptoms affecting sleep, appetite, and energy levels. ..."
        },
        "highlight": {
          "text": [
            "Major depressive disorder is characterized by persistent feelings of sadness, anhedonia, and neurovegetative symptoms affecting sleep, appetite, and energy levels. First-line pharmacological treatments include selective serotonin reuptake inhibitors (SSRIs) and serotonin-norepinephrine reuptake inhibitors (SNRIs), with response rates of approximately 60-70%. <em>Cognitive-behavioral therapy demonstrates comparable efficacy to medication for mild to moderate depression and may provide more durable benefits.</em> Treatment-resistant depression may respond to augmentation strategies including atypical antipsychotics, lithium, or thyroid hormone. Electroconvulsive therapy remains the most effective intervention for severe or treatment-resistant depression, while newer modalities such as transcranial magnetic stimulation and ketamine infusion offer promising alternatives with fewer side effects."
          ]
        }
      },
      {
        "_index": "neural-search-index",
        "_id": "3",
        "_score": 0.39144462,
        "_source": {
          "text": "Cardiovascular disease remains the leading cause of mortality worldwide, accounting for approximately one-third of all deaths. ..."
        }
      }
    ]
  }
}
```

### 批次推論模式
**於 3.3 版引入**
{: .label .label-purple }

批次推論模式會在單一推論請求中，將所有相符文件的內容傳送至模型。與單一推論模式相比，這可降低延遲並提高輸送量。批次推論模式需要支援批次推論的外部託管模型。如需詳細資訊，請參閱[連線至外部託管模型]({{site.url}}{{site.baseurl}}/ml-commons-plugin/remote-models/)。

批次推論模式在[系統產生的搜尋處理器]({{site.url}}{{site.baseurl}}/search-plugins/search-pipelines/system-generated-search-processors/)中執行。若要啟用此處理器，請將 `semantic-highlighter` 工廠新增至 `cluster.search.enabled_system_generated_factories` 叢集設定：

```json
PUT _cluster/settings
{
  "persistent": {
    "cluster.search.enabled_system_generated_factories": ["semantic-highlighter"]
  }
}
```
{% include copy-curl.html %}

若要在搜尋請求中使用批次推論模式，請在 `ext` 物件中將 `semantic_highlighting_batch` 設定為 `true`。這會為請求中所有反白顯示工具 `type` 為 `semantic` 的欄位啟用批次推論。

以下請求使用批次推論模式來反白顯示頂層欄位：

```json
GET /neural-search-index/_search
{
  "_source": {
    "excludes": ["text_embedding"]
  },
  "query": {
    "neural": {
      "text_embedding": {
        "query_text": "treatments for neurodegenerative diseases",
        "model_id": "<text-embedding-model-id>",
        "k": 5
      }
    }
  },
  "highlight": {
    "fields": {
      "text": {
        "type": "semantic"
      }
    },
    "options": {
      "model_id": "<remote-sentence-highlighting-model-id>"
    }
  },
  "ext": {
    "semantic_highlighting_batch": true
  }
}
```
{% include copy-curl.html %}

以下請求使用批次推論模式來反白顯示 `inner_hits` 中的欄位：

```json
GET /neural-search-index/_search
{
  "query": {
    "nested": {
      "path": "chunks",
      "query": {
        "match": { "chunks.text": "treatments for neurodegenerative diseases" }
      },
      "inner_hits": {
        "size": 5,
        "highlight": {
          "fields": {
            "chunks.text": { "type": "semantic" }
          },
          "options": {
            "model_id": "<remote-sentence-highlighting-model-id>"
          }
        }
      }
    }
  },
  "ext": {
    "semantic_highlighting_batch": true
  }
}
```
{% include copy-curl.html %}

批次推論模式傳回的回應格式與單一推論模式相同。

## 查詢限制

請注意以下限制：

- 擷取要反白顯示的詞彙時，反白顯示工具不會反映查詢的布林邏輯。因此，對於某些複雜的布林查詢，例如巢狀布林查詢和使用 `minimum_should_match` 的查詢，OpenSearch 可能會反白顯示與查詢相符項目不對應的詞彙。
- `fvh` 反白顯示工具不支援 span 查詢。
- `semantic` 反白顯示工具需要在 `options` 物件的 `model_id` 欄位中指定已部署的 ML 模型。它不使用倒排清單（postings）或詞彙向量（term vectors），而是完全依賴模型推論。批次推論模式需要外部託管模型。
