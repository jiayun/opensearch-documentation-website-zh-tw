---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "詞彙層級查詢"
has_children: true
has_toc: false
nav_order: 40
redirect_from:
  - /opensearch/query-dsl/term/
  - /query-dsl/term/
---

# 詞彙層級查詢

詞彙層級查詢會比對欄位中儲存的確切值。OpenSearch 不會分析詞彙層級查詢中的搜尋詞彙，因此這類查詢適用於 ID、產品代號、價格、日期和標籤等結構化資料。

請對 `keyword`、數值、日期及其他結構化欄位使用詞彙層級查詢。若要搜尋經過分析的 `text` 欄位，請使用[全文查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/index/)。`text` 欄位儲存的是其分析器產生的詞元，因此以原始文字進行詞彙層級查詢通常不會傳回任何結果。如需更多資訊，請參閱[詞彙層級查詢與全文查詢比較]({{site.url}}{{site.baseurl}}/query-dsl/term-vs-full-text/)。

如果 `keyword` 欄位設有[正規化器]({{site.url}}{{site.baseurl}}/analyzers/normalizers/)，OpenSearch 會先將正規化器套用至搜尋詞彙，再進行比對。例如，如果該欄位使用 `lowercase` 正規化器，則針對 `DARK BLUE` 的 `term` 查詢會比對到已編製索引的值 `Dark Blue`。
{: .note}

大多數詞彙層級查詢會為每份相符的文件指派相同的相關性分數，因此結果的順序無法反映各文件的相符程度。

## 詞彙層級查詢類型

下表列出所有詞彙層級查詢類型。

查詢類型 | 說明
:--- | :---
[`term`]({{site.url}}{{site.baseurl}}/query-dsl/term/term/) | 搜尋特定欄位中包含確切詞彙的文件。
[`terms`]({{site.url}}{{site.baseurl}}/query-dsl/term/terms/) | 搜尋特定欄位中包含一或多個詞彙的文件。
[`terms_set`]({{site.url}}{{site.baseurl}}/query-dsl/term/terms-set/) | 搜尋特定欄位中符合最少詞彙數量的文件。
[`ids`]({{site.url}}{{site.baseurl}}/query-dsl/term/ids/) | 依文件 ID 搜尋文件。
[`range`]({{site.url}}{{site.baseurl}}/query-dsl/term/range/) | 搜尋欄位值落在特定範圍內的文件。
[`prefix`]({{site.url}}{{site.baseurl}}/query-dsl/term/prefix/) | 搜尋包含以特定前綴開頭之詞彙的文件。
[`exists`]({{site.url}}{{site.baseurl}}/query-dsl/term/exists/) | 搜尋特定欄位中具有任何已編製索引值的文件。
[`fuzzy`]({{site.url}}{{site.baseurl}}/query-dsl/term/fuzzy/) | 搜尋包含與搜尋詞彙相似之詞彙的文件，相似程度須在允許的最大 [Damerau–Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)內。Damerau–Levenshtein 距離衡量將一個詞彙變更為另一個詞彙所需的單一字元變更次數。
[`wildcard`]({{site.url}}{{site.baseurl}}/query-dsl/term/wildcard/) | 搜尋包含符合萬用字元模式之詞彙的文件。
[`regexp`]({{site.url}}{{site.baseurl}}/query-dsl/term/regexp/) | 搜尋包含符合規則運算式之詞彙的文件。
