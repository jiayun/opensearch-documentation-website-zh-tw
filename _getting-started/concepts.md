---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "概念"
nav_order: 70
description: "OpenSearch 重要術語與概念的定義，包括文件、索引、叢集、節點和分片，協助您入門。"
---

# OpenSearch 概念

本頁定義與 OpenSearch 相關的重要術語和概念。

## 基本概念

- [***文件（Document）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#document)：OpenSearch 中資訊的基本單位，以 JSON 格式儲存。
- [***索引（Index）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#index)：相關文件的集合。
- [***JSON（JavaScript 物件標記法）***](https://www.json.org/)：OpenSearch 中用來儲存資料的文字格式，以鍵值組表示資訊。
- [***對應（Mapping）***]({{site.url}}{{site.baseurl}}/mappings/)：索引的結構描述定義，指定文件及其欄位應如何儲存與編製索引。

## 叢集架構

- [***節點（Node）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#clusters-and-nodes)：屬於 OpenSearch 叢集一部分的單一伺服器。
- [***叢集（Cluster）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#clusters-and-nodes)：一起運作的 OpenSearch 節點集合。
- [***叢集管理員（Cluster manager）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#clusters-and-nodes)：負責管理整個叢集範圍作業的節點。
- ***協調節點（Coordinating node）***：接收用戶端請求、將請求路由至適當的分片，並在傳回回應前彙總結果的節點。
- [***分片（Shard）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#shards)：索引資料的子集；索引會分割成多個分片，以分散到各節點上。
- [***主要分片（Primary shard）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#primary-and-replica-shards)：包含索引資料的原始分片。
- [***副本分片（Replica shard）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#primary-and-replica-shards)：主要分片的複本，用於提供備援並提升搜尋效能。


## 資料結構與儲存空間

- [***Doc values***]({{site.url}}{{site.baseurl}}/mappings/mapping-parameters/doc-values/)：儲存在磁碟上的資料結構，用於有效率地排序與彙總欄位值。
- [***反向索引（Inverted index）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#inverted-index)：將字詞對應至包含這些字詞之文件的資料結構。
- ***Lucene***：OpenSearch 用來為資料編製索引及搜尋資料的底層搜尋程式庫。
- ***分段（Segment）***：分片內不可變的資料儲存單位。

## 資料作業

- ***匯入（Ingestion）***：將資料新增至 OpenSearch 的程序。
- [***編製索引（Indexing）***]({{site.url}}{{site.baseurl}}/api-reference/document-apis/index-document/)：在 OpenSearch 中儲存並組織資料，使其可供搜尋的程序。
- [***大量編製索引（Bulk indexing）***]({{site.url}}{{site.baseurl}}/api-reference/document-apis/bulk/)：在單一請求中為多份文件編製索引的程序。
- [***Upsert***]({{site.url}}{{site.baseurl}}/api-reference/document-apis/update-document/#upsert)：若文件已存在即更新該文件，若不存在則插入新文件的作業。

## 文字分析

- [***文字分析（Text analysis）***]({{site.url}}{{site.baseurl}}/analyzers/)：將文件中非結構化的自由文字內容分割成一連串詞彙的程序，這些詞彙接著會儲存在反向索引中。 
- [***分析器（Analyzer）***]({{site.url}}{{site.baseurl}}/analyzers/#analyzers)：處理文字以準備供搜尋使用的元件。分析器會將文字轉換為儲存在反向索引中的詞彙。
- [***斷詞器（Tokenizer）***]({{site.url}}{{site.baseurl}}/analyzers/tokenizers/index/)：分析器中將文字分割成個別詞元（通常是單字），並記錄其位置中繼資料的元件。
- [***詞元篩選器（Token filter）***]({{site.url}}{{site.baseurl}}/analyzers/token-filters/index/)：分析器的最後一個元件，會在斷詞後修改、新增或移除詞元。範例包括轉換為小寫、移除停用詞，以及新增同義詞。
- [***詞元（Token）***]({{site.url}}{{site.baseurl}}/analyzers/)：斷詞器在文字分析期間建立的文字單位。詞元可由詞元篩選器修改，並包含文字分析過程中使用的中繼資料。
- [***詞彙（Term）***]({{site.url}}{{site.baseurl}}/analyzers/)：直接儲存在反向索引中，並在搜尋作業期間用於比對的資料值。詞彙僅附帶極少的中繼資料。
- [***字元篩選器（Character filter）***]({{site.url}}{{site.baseurl}}/analyzers/character-filters/index/)：分析器的第一個元件，會在斷詞前透過新增、移除或修改字元來處理原始文字。
- [***正規化器（Normalizer）***]({{site.url}}{{site.baseurl}}/analyzers/normalizers/)：一種不進行斷詞即處理文字的特殊分析器。它只能執行字元層級的作業，無法修改整個詞元。
- [***詞幹提取（Stemming）***]({{site.url}}{{site.baseurl}}/analyzers/stemming/)：將單字還原為其字根或基本形式（稱為 _詞幹_）的程序。 

## 搜尋與查詢概念

- ***查詢（Query）***：向 OpenSearch 提出的請求，描述您要在資料中搜尋的內容。
- ***查詢子句（Query clause）***：查詢中的單一條件，指定比對文件的準則。
- [***篩選器（Filter）***]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/#filter-context)：一種查詢元件，可找出完全相符的結果而不計算分數。
- [***篩選脈絡（Filter context）***]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)：篩選脈絡中的查詢子句會提出 _「文件是否符合此查詢子句？」_ 的問題。
- [***查詢脈絡（Query context）***]({{site.url}}{{site.baseurl}}/query-dsl/query-filter-context/)：查詢脈絡中的查詢子句會提出 _「文件與此查詢子句的符合程度如何？」_ 的問題。
- [***全文搜尋（Full-text search）***]({{site.url}}{{site.baseurl}}/query-dsl/term-vs-full-text/)：會分析並比對文字欄位，並考量字詞形式變化的搜尋。
- [***關鍵字搜尋（Keyword search）***]({{site.url}}{{site.baseurl}}/query-dsl/term-vs-full-text/)：需要文字完全相符的搜尋。
- [***查詢領域特定語言（Query DSL）***]({{site.url}}{{site.baseurl}}/query-dsl/)：OpenSearch 用於建立複雜、可自訂搜尋的主要查詢語言。
- [***查詢字串查詢語言（Query string query language）***]({{site.url}}{{site.baseurl}}/query-dsl/full-text/query-string/)：可用於 URL 參數中的簡化查詢語法。
- [***Dashboards Query Language（DQL）***]({{site.url}}{{site.baseurl}}/dashboards/dql/)：一種簡單的文字型查詢語言，專門用於在 OpenSearch Dashboards 中篩選資料。
- [***Piped Processing Language（PPL）***]({{site.url}}{{site.baseurl}}/search-plugins/sql/ppl/index/)：一種使用管道語法（`|`）串連命令以進行資料處理與分析的查詢語言。主要用於 OpenSearch 中的可觀測性使用案例。
- [***相關性分數（Relevance score）***]({{site.url}}{{site.baseurl}}/getting-started/intro/#relevance)：表示文件與查詢符合程度的數值。
- [***BM25***](https://en.wikipedia.org/wiki/Okapi_BM25)：OpenSearch 中用於計算相關性分數的預設排名函式。BM25 透過依文件長度進行正規化來擴充 TF–IDF。
- [***詞頻-逆文件頻率（TF–IDF）***](https://en.wikipedia.org/wiki/Tf%E2%80%93idf)：反映某個字詞對集合中某份文件有多重要的數值統計量。詞頻衡量字詞在文件中出現的頻率；逆文件頻率則會降低在所有文件中常見之字詞的權重。
- [***模糊度（Fuzziness）***]({{site.url}}{{site.baseurl}}/query-dsl/fuzziness/)：容許近似比對的程度，可涵蓋錯字與輕微的拼寫差異。模糊度以 [Damerau–Levenshtein 距離](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance)衡量，也就是將一個詞彙轉換為另一個詞彙所需的單一字元變更（插入、刪除、替換或換位）次數。
- ***召回率（Recall）***：搜尋所擷取到的相關文件比例。召回率越高，表示遺漏的相關結果越少。
- ***精確率（Precision）***：擷取到的文件中屬於相關文件的比例。精確率越高，表示傳回的不相關結果越少。
- [***彙總（Aggregation）***]({{site.url}}{{site.baseurl}}/aggregations/)：根據搜尋查詢分析與摘要資料的方式。

## OpenSearch Dashboards 概念

請參閱 [OpenSearch Dashboards 概念]({{site.url}}{{site.baseurl}}/dashboards/getting-started/concepts/)。

## 向量搜尋概念

請參閱[向量搜尋概念]({{site.url}}{{site.baseurl}}/vector-search/getting-started/concepts/)。

## 進階概念

下一節說明較進階的 OpenSearch 概念。

### 更新生命週期

更新作業的生命週期包含下列步驟：

1. 主要分片收到更新，並將其寫入分片的交易記錄（[translog](#translog)）。在確認更新之前，translog 會先排清至磁碟（接著執行 fsync）。這可確保持久性。
1. 更新也會傳遞給 Lucene 索引寫入器，由其使用可附加的資料結構（例如雜湊對應）將更新新增至記憶體內緩衝區。
1. 執行[重新整理作業](#refresh)時，Lucene 索引寫入器會將記憶體內的資料結構（依插入順序儲存資料）轉換為已排序、可搜尋的資料結構，並將其以新的 Lucene 分段寫入磁碟。系統會針對產生的分段檔案開啟新的索引讀取器，使更新可供搜尋。這有時稱為「軟提交」（soft commit），因為資料已寫入磁碟，但尚未持久保存。
1. 執行[排清作業](#flush)時，分片會對 Lucene 分段執行 fsync，以確保持久保存。由於分段檔案此時已提供更新的持久表示，不再需要 translog 來確保持久性，因此可以從 translog 中清除這些更新。

### 交易記錄（Translog）

編製索引或大量（bulk）呼叫會在文件已寫入 translog 且 translog 已排清至磁碟時回應，因此更新具有持久性。直到[重新整理作業](#refresh)之後，搜尋請求才能看見這些更新。

### 重新整理（Refresh）

OpenSearch 會定期執行 _重新整理_ 作業，將記憶體內可附加的資料結構轉換為已排序、可搜尋的資料結構，並將其寫入磁碟上的分段檔案。由於未執行 `fsync`，因此無法保證這些檔案的持久性。重新整理會讓文件可供搜尋。這有時稱為「軟提交」（soft commit），因為資料已寫入磁碟，但尚未持久保存。

### 排清（Flush）

_排清_ 作業會使用 `fsync` 將檔案持久保存至磁碟，以確保持久性。排清可確保僅儲存在 translog 中的資料記錄至 Lucene 索引中。OpenSearch 會視需要執行排清，以確保 translog 不會變得過大。

### 合併（Merge）

在 OpenSearch 中，分片就是一個 Lucene 索引，由 _分段_（或分段檔案）組成。分段儲存已編製索引的資料，且不可變。系統會定期將較小的分段合併為較大的分段。合併可減少每個分片上的分段總數、釋放磁碟空間，並提升搜尋效能。最終，分段會達到合併原則中指定的大小上限，之後就不會再合併至更大的分段。合併原則也會指定執行合併的頻率。 