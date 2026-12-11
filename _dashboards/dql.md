---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "Dashboards 查詢語言（DQL）"
nav_order: 50
redirect_from:
  - /dashboards/discover/dql/
---

<!-- vale off -->
# Dashboards 查詢語言（DQL）
<!-- vale on -->

Dashboards 查詢語言（DQL）是一種簡單的文字型語言，用於在 OpenSearch Dashboards 中篩選文件。DQL 可在 Discover 和 Dashboards 應用程式中使用。每個 DQL 查詢都會將欄位值與您指定的值進行比較，並傳回相符的文件。

DQL 和[查詢字串查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)（Lucene）語言是 Discover 和 Dashboards 中搜尋列的兩種語言選項。本頁提供 DQL 語法的參考資料。如需 Lucene 語法，請參閱[查詢字串查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)。如需語法比較，請參閱[命令快速參考](#dql-and-query-string-query-quick-reference)。

DQL 會篩選文件，但不會排序文件。若要在 Discover 中排序結果，請參閱[排序文件]({{site.url}}{{site.baseurl}}/dashboards/discover/index-discover/#sorting-documents)。

OpenSearch Dashboards 預設使用 DQL 語法。若要切換至查詢字串查詢（Lucene），請選取搜尋方塊旁的 **DQL** 按鈕，然後切換 **On** 開關，如下圖所示。

![在 Dashboard 中使用 DQL 工具列的搜尋詞彙]({{site.url}}{{site.baseurl}}/images/dashboards/dql-interface.png)

語法會變更為 **Lucene**。若要切換回 DQL，請選取 **Lucene** 按鈕並切換 **Off** 開關。

## 對已分析文字執行查詢

執行查詢時，了解您的欄位是已分析（[`text`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/text/) 類型）還是未分析（[`keyword`]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/keyword/) 類型）至關重要，因為這會大幅影響搜尋行為。在已分析的欄位中，文字會經過斷詞與篩選處理，而未分析的欄位則會儲存精確值。對於像 `wind` 這樣的簡單欄位查詢，針對已分析欄位的搜尋會比對包含 `wind` 的文件（不區分大小寫），而對 keyword 欄位執行相同查詢則需要與完整字串完全相符。如需已分析欄位的詳細資訊，請參閱[文字分析]({{site.url}}{{site.baseurl}}/analyzers/)。

## 設定

若要在 OpenSearch Dashboards 中跟著本教學操作，請展開下列設定步驟。

<details markdown="block">
<summary>
    設定
</summary>
{: .text-delta}

請使用下列步驟準備要查詢的範例資料。

**步驟 1：設定索引的對應**

在主選單中，選取 **Management** > **Dev Tools** 以開啟 [Dev Tools]({{site.url}}{{site.baseurl}}/dashboards/dev-tools/run-queries/)。傳送下列請求以建立索引對應：

```json
PUT testindex
{
  "mappings" : {
    "properties" :  {
      "date" : {
        "type" : "date",
        "format" : "yyyy-MM-dd"
      }
    }
  }
}
```
{% include copy-curl.html %}

**步驟 2：將文件匯入索引**

在 **Dev Tools** 中，將下列文件匯入索引：

```json
PUT /testindex/_doc/1
{
  "title": "The wind rises",
  "description": "A biographical film",
  "media_type": "film",
  "date": "2013-07-20",
  "page_views": 100
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/2
{
  "title": "Gone with the wind",
  "description": "A well-known 1939 American epic historical film",
  "media_type": "film",
  "date": "1939-09-09",
  "page_views": 200
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/3
{
  "title": "Chicago: the historical windy city",
  "media_type": "article",
  "date": "2023-07-29",
  "page_views": 300,
  "author": "Lena Ruiz-Ortega"
}
```
{% include copy-curl.html %}

```json
PUT /testindex/_doc/4
{
  "article title": "Wind turbines",
  "media_type": "article",
  "format": "2*3",
  "author": ""
}
```
{% include copy-curl.html %}

**步驟 3：建立索引模式**

請依照下列步驟為您的索引建立索引模式：

1. 在主選單中，選取 **Management** > **Dashboards Management**。
1. 選取 **Index patterns**，然後選取 **Create index pattern**。
1. 在 **Index pattern name** 中，輸入 `testindex*`。選取 **Next step**。
1. 在 **Time field** 中，選取 `I don't want to use the time filter`。
1. 選取 **Create index pattern**。

如需索引模式的詳細資訊，請參閱[索引模式]({{site.url}}{{site.baseurl}}/dashboards/management/index-patterns/)。

**步驟 4：前往 Discover 並選取索引模式**

在主選單中，選取 **Discover**。在左上角，從 **Index patterns** 下拉式清單中選取 `testindex*`。主面板會顯示索引中的文件，您現在可以試用本頁所述的 DQL 查詢。

[物件欄位](#object-fields)和[巢狀欄位](#nested-fields)章節提供連結，說明試用這些章節中的查詢所需的額外設定。
{: .note}
</details>

## DQL 與查詢字串查詢快速參考

下表提供兩種查詢語言命令的快速參考。

| 功能 | DQL | 查詢字串查詢（Lucene）|
|:---|:---|:---|
| 基本詞彙搜尋 | `wind` | `wind` |
| 多個詞彙 | `wind gone`（尋找包含 `wind` 或 `gone` 的文件） | `wind gone`（尋找包含 `wind` 或 `gone` 的文件） |
| 精確片語搜尋 | `"wind rises"` | `"wind rises"` |
| 特定欄位搜尋 | `title: wind` | `title:wind` |
| 欄位存在 | `description:*` | `_exists_:description` |
| 欄位缺失 | `not description:*` | `NOT _exists_:description` |
| 空字串 | `author.keyword: ""` | `author.keyword:""` |
| 包含連字號的詞彙 | `author: "Ruiz-Ortega"` | `author:"Ruiz-Ortega"` |
| 欄位中的多個詞彙 | `title: (wind OR rises)` <br><br> | `title:(wind OR rises)` |
| 包含空格的欄位 | `article*title: wind` | `article\ title:wind` |
| 跳脫特殊字元 | `format: 2\*3` | `format:2\*3` |
| 多欄位搜尋 | `title: wind OR description: film` | `title:wind OR description:film` |
| 巢狀欄位搜尋 | 請參閱[巢狀欄位](#nested-fields) | 不支援 |
| 數值範圍 | `page_views >= 100 and page_views <= 300` <br><br> `not page_views: 100`（結果包含不含 `page_views` 欄位的文件） <br><br>   請參閱[範圍](#ranges)| `page_views:[100 TO 300]` <br><br>  `page_views:(>=100 AND <=300)` <br><br>  `page_views:(+>=100 +<=300)` <br><br>  `page_views:[100 TO *]` <br><br>  `page_views:>=100` <br><br>  `NOT page_views:100`（結果包含不含 `page_views` 欄位的文件） <br><br> 請參閱[範圍]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/#ranges)|
| 日期範圍 | `date >= "1939-01-01" and date <= "2013-12-31"` <br><br> `not date: "1939-09-08"` | `date:[1939-01-01 TO 2013-12-31]` <br><br> `NOT date:1939-09-08` <br><br> 支援所有數值範圍語法結構|
| 不含端點的範圍 | 不支援 | `page_views: {100 TO 300}`（傳回 `page_views` 介於 `100` 和 `300` 之間的文件，不包括 `100` 和 `300`） |
| 布林 `AND` | `media_type: film AND page_views: 100` <br><br> `media_type: film and page_views: 100`| `media_type:film AND page_views:100` <br><br> `+media_type:film +page_views:100`|
| 布林 `NOT` | `NOT media_type: article` <br><br> `not media_type: article` | `NOT media_type:article` <br><br> `-media_type:article`  |
| 布林 `OR` | `title: wind OR description: film` <br><br> `title: wind or description: film` | `title: wind OR description: film` |
| 必要／禁止運算子 | 不支援 | 同時支援 `+`（必要運算子）和 `-`（禁止運算子） <br><br> `+title:wind -media_type:article`（傳回 `title` 包含 `wind` 但 `media_type` 不包含 `article` 的文件）  |
| 萬用字元 | `title: wind*`<br><br> `titl*: wind` <br><br> 不支援在片語搜尋（引號內）中使用萬用字元 <br><br> 僅支援 `*`（多個字元）  | `title:wind*` 或 `title:w?nd` <br><br> 不支援在欄位名稱中使用萬用字元 <br><br> 不支援在片語搜尋（引號內）中使用萬用字元 <br><br> 支援 `*`（多個字元）和 `?`（單一字元） |
| 規則運算式 | 不支援 | `title:/w[a-z]nd/` |
| 模糊搜尋 | 不支援 | `title:wind~2` |
| 鄰近搜尋 | 不支援 | `"wind rises"~2` |
| 提升詞彙權重 | 不支援 | `title:wind^2` |
| 保留字元 | `\ ( ) : < > " * { }` | `+ - = && || > < ! ( ) { } [ ] ^ " ~ * ? : \ /` |

## 搜尋詞彙

根據預設，DQL 會在索引上設為預設欄位的欄位中搜尋。若未設定預設欄位，DQL 會搜尋所有欄位。例如，下列查詢會搜尋任何欄位中包含 `rises` 或 `wind` 這兩個字的文件：

```python
rises wind
```
{% include copy.html %}

前述查詢會比對出現任一搜尋詞彙的文件，不論詞彙的順序為何。根據預設，DQL 會以 `or` 結合搜尋詞彙。若要了解如何建立包含搜尋詞彙的布林運算式，請參閱[布林運算子](#boolean-operators)。

若要搜尋片語（依序排列的一組字詞），請以引號括住文字。例如，下列查詢會搜尋完全相符的文字「wind rises」：

```python
"wind rises"
```
{% include copy.html %}

若要搜尋包含連字號的詞彙（例如 `Ruiz-Ortega`），請以引號括住該詞彙：

```python
author: "Ruiz-Ortega"
```
{% include copy.html %}

若未加上引號，查詢會傳回相同的結果，但由於連字號是 Lucene 中的保留字元，OpenSearch Dashboards 會顯示警告，指出該查詢看起來像 Lucene 語法。

## 保留字元

下列為 DQL 中的保留字元：

`\`、`(`、`)`、`:`、`<`、`>`、`"`、`*`、`{`、`}`

請使用反斜線（`\`）逸出保留字元。例如，若要搜尋運算式 `2*3`，請將查詢指定為 `2\*3`：

```plaintext
2\*3
```
{% include copy.html %}

`or`、`and` 和 `not` 這幾個字是布林運算子。若要將其中一個字當作詞彙搜尋，請使用反斜線將其逸出。例如，下列查詢會在 `title` 欄位中搜尋 `and` 這個字：

```plaintext
title: \and
```
{% include copy.html %}

在加上引號的片語中，只有引號（`"`）和反斜線（`\`）需要逸出。其他保留字元會視為一般字元。例如，下列查詢會搜尋片語 `2*3 (approx.)`：

```plaintext
"2*3 (approx.)"
```
{% include copy.html %}

## 在欄位中搜尋

若要在特定欄位中搜尋文字，請在冒號前指定欄位名稱：

```python
title: rises wind
```
{% include copy.html %}

您所搜尋之欄位的分析器會將查詢文字剖析為詞元，並比對出現任一詞元的文件。

DQL 會忽略空白字元，因此 `title:rises wind` 與 `title: rises wind` 相同。
{: .tip}

請使用萬用字元來指稱包含空格的欄位名稱。例如，`article*title` 會比對 `article title` 欄位。
{: .tip}

## 欄位名稱

請在冒號前指定欄位名稱。下表列出使用欄位名稱的查詢範例。

查詢 | 文件相符的條件 | `testindex` 索引中的相符文件
:--- | :--- | :---
`title: wind` | `title` 欄位包含 `wind` 這個字。 | 1, 2
`title: (wind OR windy)` | `title` 欄位包含 `wind` 或 `windy` 這個字。 | 1, 2, 3
`title: "wind rises"` | `title` 欄位包含片語 `wind rises`。 | 1
`title.keyword: The wind rises` | `title.keyword` 欄位與 `The wind rises` 完全相符。 | 1
`title*: wind` | 任何以 `title` 開頭的欄位（例如 `title` 和 `title.keyword`）包含 `wind` 這個字 | 1, 2
`article*title: wind` | 以 `article` 開頭且以 `title` 結尾的欄位包含 `wind` 這個字。會比對 `article title` 欄位。 | 4
`description:*` | 存在 `description` 欄位的文件。 | 1, 2

## 遺漏值與空值

若要尋找缺少某個欄位的文件，請將[欄位存在查詢](#field-names)否定。下列查詢會傳回文件 3 和 4，這兩份文件不包含 `description` 欄位：

```python
not description:*
```
{% include copy.html %}

包含空字串（`""`）的欄位仍然存在，因此前述查詢不會將其傳回。若要尋找某個欄位包含空字串的文件，請在該欄位的 `keyword` 子欄位中搜尋 `""`。`text` 欄位不會為空字串編製任何詞元的索引，因此 `author: ""` 不會比對到任何文件。下列查詢會傳回文件 4：

```python
author.keyword: ""
```
{% include copy.html %}

若要尋找某個欄位存在且不為空的文件，請結合這兩個條件。下列查詢會傳回文件 3：

```python
author:* and not author.keyword: ""
```
{% include copy.html %}

## 萬用字元

DQL 在搜尋詞彙和欄位名稱中都支援萬用字元（僅限 `*`），例如：

```python
t*le: *wind and rise*
```
{% include copy.html %}

## 範圍

DQL 支援使用 `>`、`<`、`>=` 和 `<=` 運算子進行數值不等式比較，例如：

```python
page_views > 100 and page_views <= 300
```
{% include copy.html %}

您可以對日期使用範圍運算子。例如，下列查詢會搜尋包含 2013 至 2023 年（含首尾）範圍內日期的文件：

```python
date >= "2013-01-01" and date < "2024-01-01"
```
{% include copy.html %}

請以欄位對應中定義的格式指定日期。在 `testindex` 中，`date` 欄位使用 `yyyy-MM-dd` 格式，因此 `date >= "1939"` 會傳回搜尋錯誤。您也可以使用[日期運算]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/date/#date-math)指定相對日期。例如，下列查詢會搜尋日期在過去 20 年內的文件：

```python
date > "now-20y"
```
{% include copy.html %}

您可以使用 `not` 加上欄位名稱來查詢「不等於」，例如：

```python
not page_views: 100
```
{% include copy.html %}

請注意，前述查詢會傳回 `page_views` 欄位不包含 `100` 或該欄位不存在的文件。若要篩選出包含 `page_views` 欄位的文件，請使用下列查詢：

```python
page_views:* and not page_views: 100
```
{% include copy.html %}

## 布林運算子

DQL 支援 `and`、`or` 和 `not` 布林運算子。DQL 不區分大小寫，因此 `AND` 和 `and` 相同。例如，下列查詢是兩個布林子句的合取（conjunction）：

```python
title: wind and description: epic
```
{% include copy.html %}

布林運算子依照 `not`、`and`、`or` 的邏輯優先順序，因此在下列範例中，會先評估 `title: wind and description: epic`：

```python
media_type: article or title: wind and description: epic
```
{% include copy.html %}

若要指定評估順序，請以括號將布林子句分組。例如，在下列查詢中，會先評估括號內的運算式：

```python
(media_type: article or title: wind) and description: epic
```
{% include copy.html %}

欄位前置詞只會套用至緊接在冒號之後的詞元。例如，下列查詢會搜尋 `title` 欄位包含 `windy` 的文件，或任何欄位中包含 `historical` 這個字的文件：

```python
title: windy or historical
```
{% include copy.html %}

若要搜尋 `title` 欄位包含 `windy` 或 `historical` 的文件，請以括號將這些詞彙分組：

```python
title: (windy or historical)
```
{% include copy.html %}

前述查詢等同於 `title: windy or title: historical`。

若要否定查詢，請使用 `not` 運算子。例如，下列查詢會搜尋 `title` 欄位中包含 `wind` 這個字、`media_type` 不是 `article`，且 `description` 欄位不包含 `epic` 的文件：

```python
title: wind and not (media_type: article or description: epic)
```
{% include copy.html %}

查詢可以包含多個分組層級，例如：

```python
title: ((wind or windy) and not rises)
```
{% include copy.html %}

## 物件欄位

若要參照物件的內部欄位，請列出該欄位的點路徑。

若要將包含物件的文件編製索引，請依照[物件欄位類型範例]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/object/#example)中的步驟操作。若要搜尋 `patient` 物件的 `name` 欄位，請使用下列語法：

```python
patient.name: john
```
{% include copy.html %}

## 巢狀欄位

若要參照巢狀物件，請列出該欄位的 JSON 路徑。

若要將包含物件的文件編製索引，請依照[巢狀欄位類型範例]({{site.url}}{{site.baseurl}}/mappings/supported-field-types/nested/#mapping-objects-as-nested)中的步驟操作。

若要搜尋 `patients` 物件的 `name` 欄位，請使用下列語法：

```python
patients: {name: john}
```
{% include copy.html %}

若要擷取符合多個欄位的文件，請指定所有欄位。例如，請參考下列文件中額外的 `status` 欄位：

```json
{ 
  "status": "Discharged",
  "patients": [ 
    {"name" : "John Doe", "age" : 56, "smoker" : true},
    {"name" : "Mary Major", "age" : 85, "smoker" : false}
  ] 
}
```

若要搜尋名為 John 的已出院病患，請在查詢中指定 `name` 和 `status`：

```python
patients: {name: john} and status: discharged
```
{% include copy.html %}

您可以結合多個布林值查詢和範圍查詢，以建立更精確的查詢，例如：

```python
patients: {name: john and smoker: true and age < 57} 
```
{% include copy.html %}

## 雙層巢狀欄位

請參考一份包含雙層巢狀欄位的文件。在此文件中，`patients` 和 `names` 欄位的類型皆為 `nested`：

```json
{
  "patients": [
    {
      "names": [
        { "name": "John Doe", "age": 56, "smoker": true },
        { "name": "Mary Major", "age": 85, "smoker": false}
      ]
    }
  ]
}
```

若要搜尋 `patients` 物件的 `name` 欄位，請使用下列語法：

```python
patients: {names: {name: john}}
```
{% include copy.html %}

相較之下，請參考一份 `patients` 欄位類型為 `object`，但 `names` 欄位類型為 `nested` 的文件：

```json
{
  "patients": 
  {
    "names": [
      { "name": "John Doe", "age": 56, "smoker": true },
      { "name": "Mary Major", "age": 85, "smoker": false}
    ]
  }
}
```

若要搜尋 `patients` 物件的 `name` 欄位，請使用下列語法：

```python
patients.names: {name: john}
```
{% include copy.html %}

## 比較兩個欄位

DQL 會將每個欄位與您指定的值進行比較，因此無法比較同一份文件中的兩個欄位。若要在 Discover 中比較欄位，請新增包含[指令碼查詢]({{site.url}}{{site.baseurl}}/query-dsl/specialized/script/)的篩選條件：

1. 在搜尋列下方，選取 **Add filter**。
1. 選取 **Edit as Query DSL**。
1. 輸入指令碼查詢。例如，下列查詢會比對 `likes` 欄位大於 `page_views` 欄位的文件：

    ```json
    {
      "script": {
        "script": {
          "source": "doc['likes'].value > doc['page_views'].value"
        }
      }
    }
    ```
{% include copy.html %}

1. 選取 **Save**。

您也可以使用 PPL 的 [`where`]({{site.url}}{{site.baseurl}}/sql-and-ppl/ppl/commands/where/) 命令來比較欄位，例如 `source=my-index | where likes > page_views`。

## 相關文件

- 若要使用規則運算式、模糊比對、鄰近搜尋或權重提升 (boosting)，請參閱[查詢字串查詢]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)。
- 若要在 Discover 中篩選及探索資料，請參閱[使用 Discover 探索資料]({{site.url}}{{site.baseurl}}/dashboards/discover/index-discover/)。
- 若要將相符的文件分組或彙整，請參閱[建立資料視覺化]({{site.url}}{{site.baseurl}}/dashboards/visualize/index/)或 [PPL]({{site.url}}{{site.baseurl}}/sql-and-ppl/ppl/index/)。
