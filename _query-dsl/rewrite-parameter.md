---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "重寫"
nav_order: 85
---

# 重寫參數

`wildcard`、`prefix`、`regexp` 和 `fuzzy` 等多詞彙查詢會在內部展開為詞彙集合。`rewrite` 參數可讓您控制這些詞彙展開的執行與評分方式。

當多詞彙查詢展開為大量詞彙時（例如 `prefix: "error*"` 比對到數百個詞彙），這些詞彙會在內部轉換為 `term` 查詢。產生的查詢可能會超過 `indices.query.bool.max_clause_count` 限制（預設為 `1024`），而重寫方法會影響相符文件的評分方式，以及查詢所使用的記憶體與時間。

`rewrite` 參數可讓您控制多詞彙查詢的內部行為。

| 模式                        | 分數                                 | 效能 | 注意事項                                         |
| --------------------------- | -------------------------------------- | ----------- | --------------------------------------------- |
| `constant_score_blended`    | 所有相符項目分數相同             | 最佳        | `wildcard`、`prefix` 和 `regexp` 的預設值 |
| `constant_score`            | 所有相符項目分數相同             | 最佳        | 適合篩選                             |
| `scoring_boolean`           | 依相關性                        | 中等    | 完整的相關性評分                        |
| `constant_score_boolean`    | 分數相同，但具有布林結構 | 中等    | 搭配 `must_not` 或 `minimum_should_match` 使用 |
| `top_terms_N`               | 前 N 個詞彙的相關性               | 有效率   | 截斷展開                           |
| `top_terms_boost_N`         | 靜態加權                          | 快速        | 準確度較低                                 |
| `top_terms_blended_freqs_N` | 混合分數                          | 平衡    | `fuzzy` 的預設值，兼顧評分與效率 |


## 可用的重寫方法

下表摘要說明可用的重寫方法。

| 重寫方法 | 說明 |
|:---|:---|
| [`constant_score_blended`](#constant-score-blended) | （`wildcard`、`prefix` 和 `regexp` 查詢的預設值）為每個相符項目指派相同的分數。依據每個詞彙所比對到的文件數量，結合 `constant_score` 與 `constant_score_boolean` 的做法。 |
| [`constant_score`](#constant-score) | 所有展開的詞彙會作為單一單元一併評估，並為每個相符項目指派相同的分數。相符文件不會個別評分，因此用於篩選時效率非常高。 |
| [`scoring_boolean`](#scoring-boolean) | 將查詢拆解為布林 `should` 子句，每個相符項目各對應一個詞彙查詢。每個結果都會依相關性個別評分。 |
| [`constant_score_boolean`](#constant-score-boolean) | 與 `scoring_boolean` 類似，但無論詞頻為何，所有文件都會獲得固定分數。保留布林結構，但不進行相關性加權。 |
| [`top_terms_N`](#top-terms-n) | 將評分與執行限制在最多 N 個展開的詞彙。可減少資源使用量並避免子句過多。 |
| [`top_terms_boost_N`](#top-terms-boost-n) | 與 `top_terms_N` 類似，但使用靜態加權而非完整評分。透過簡化的相關性提升效能。 |
| [`top_terms_blended_freqs_N`](#top-terms-blended-frequencies-n) | （`fuzzy` 查詢的預設值，其中 N 為 `max_expansions` 值）選擇前 N 個相符詞彙，並將其文件頻率平均後用於評分。在不完全展開詞彙的情況下產生平衡的分數。 |

## 以布林為基礎的重寫限制

所有以布林為基礎的重寫（例如 `scoring_boolean`、`constant_score_boolean` 和 `top_terms_*`）都受下列動態[索引的叢集設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/cluster-settings-for-indexes/#dynamic-settings)限制：

```json
indices.query.bool.max_clause_count
```

此設定控制允許的布林 `should` 子句數量上限（預設為 `1024`）。如果您的查詢展開後的子句數量超過此限制，查詢會遭到拒絕，並以 HTTP 400 Bad Request 回應傳回 `too_many_clauses` 錯誤。同樣地，如果您的查詢 _及其所有子查詢累計_ 展開的子句總數超過此限制，查詢會遭到拒絕，並以 HTTP 400 Bad Request 回應傳回 `too_many_nested_clauses` 錯誤。

例如，「error*」之類的萬用字元可能會展開為數百或數千個相符詞彙，其中可能包括「error」、「errors」、「error_log」、「error404」等。每個詞彙都會轉換為個別的 `term` 查詢。如果詞彙數量超過 `indices.query.bool.max_clause_count` 限制，查詢就會失敗：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "error*",
        "rewrite": "scoring_boolean"
      }
    }
  }
}
```
{% include copy-curl.html %}

查詢會在內部展開如下：

```json
{
  "bool": {
    "should": [
      { "term": { "message": "error" } },
      { "term": { "message": "errors" } },
      { "term": { "message": "error_log" } },
      { "term": { "message": "error404" } },
      ...
    ]
  }
}
```

## 混合常數分數

`constant_score_blended` 重寫方法是 `wildcard`、`prefix` 和 `regexp` 查詢的預設方法。與 `constant_score` 相同，它會將每個相符文件的 `_score` 設為 `1.0`。它會將比對到最多文件的詞彙作為個別的詞彙查詢執行，並將其餘詞彙的相符結果收集到單一位元陣列中。個別搜尋比對到最多文件的詞彙，可讓 OpenSearch 在可能時略過文件並提早停止。

從 OpenSearch 3.0 開始，`constant_score_blended` 是 `wildcard`、`prefix` 和 `regexp` 查詢的預設重寫方法。在較早的版本中，預設值為 `constant_score`。
{: .note}

下列範例使用預設重寫方法執行 `wildcard` 查詢：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 常數分數

`constant_score` 重寫方法會將所有展開的詞彙包裝成單一查詢，並完全略過評分階段。它會將符合任一詞彙的文件收集到單一[位元陣列](https://en.wikipedia.org/wiki/Bit_array)中，每個相符文件的 `_score` 皆為 `1.0`。請使用此方法進行篩選。

下列範例使用 `constant_score` 重寫方法執行 `wildcard` 查詢，以篩選 `message` 欄位中符合 `warning*` 模式的文件：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*",
        "rewrite": "constant_score"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 評分布林

`scoring_boolean` 重寫方法會將展開的詞彙拆解為個別的 `term` 查詢，並組合在布林 `should` 子句下。每個文件都會個別評分，因此其分數取決於它符合哪些詞彙，以及這些詞彙出現的頻率。由於每個詞彙都會成為一個子句，此方法受 `indices.query.bool.max_clause_count` 限制約束。

下列範例使用 `scoring_boolean` 重寫組態：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*",
        "rewrite": "scoring_boolean"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 常數分數布林

`constant_score_boolean` 重寫方法使用與 `scoring_boolean` 相同的布林結構，但停用評分，因此當您需要布林子句邏輯（例如 `must_not` 子句）但不需要相關性排名時相當實用。所有相符文件都會獲得相同的分數。

下列範例查詢使用 `must_not` 布林子句：

```json
GET /logs/_search
{
  "query": {
    "bool": {
      "must_not": {
        "wildcard": {
          "message": {
            "value": "error*",
            "rewrite": "constant_score_boolean"
          }
        }
      }
    }
  }
}
```
{% include copy-curl.html %}

此查詢會在內部展開如下：

```json
{
  "bool": {
    "must_not": {
      "bool": {
        "should": [
          { "term": { "message": "error" } },
          { "term": { "message": "errors" } },
          { "term": { "message": "error_log" } },
          ...
        ]
      }
    }
  }
}
```

## 前 N 個詞彙

`top_terms_N` 方法是數種重寫選項之一，旨在展開多詞彙查詢時平衡評分準確度與效能。它最多選取 N 個展開的詞彙，以與 `scoring_boolean` 相同的方式依這些詞彙為文件評分，並忽略其餘詞彙。對於 `fuzzy` 查詢，所選取的詞彙是與搜尋詞彙最接近的詞彙。當您預期詞彙展開量很大且想要限制負載時，請使用此方法。

下列查詢使用 `top_terms_2` 重寫方法，針對 `message` 欄位中符合 `warning*` 模式的詞彙，最多只對其中兩個進行評分：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*",
        "rewrite": "top_terms_2"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 前 N 個詞彙加權

`top_terms_boost_N` 重寫方法會選取前 N 個相符詞彙，並僅使用文件所符合詞彙的加權值為每個相符文件評分。詞頻與文件頻率不會影響分數，因此查詢速度更快，分數也可預測。

下列範例使用 `top_terms_boost_2` 重寫參數：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*",
        "rewrite": "top_terms_boost_2"
      }
    }
  }
}
```
{% include copy-curl.html %}

## 前 N 個詞彙混合頻率

`top_terms_blended_freqs_N` 重寫方法會選取前 N 個相符詞彙，並混合其文件頻率，以產生更平衡的相關性分數。由於所有選取的詞彙都使用相同的混合文件頻率評分，罕見詞彙（例如 `fuzzy` 查詢比對到的拼字錯誤）的分數不會高於常見詞彙。此方法可平衡評分品質與效能。

下列範例使用 `top_terms_blended_freqs_2` 重寫參數：

```json
GET /logs/_search
{
  "query": {
    "wildcard": {
      "message": {
        "value": "warning*",
        "rewrite": "top_terms_blended_freqs_2"
      }
    }
  }
}
```
{% include copy-curl.html %}
