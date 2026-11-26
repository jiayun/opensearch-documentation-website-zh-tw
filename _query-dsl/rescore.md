---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "重新計分"
nav_order: 90
---

# 重新計分參數

`rescore` 參數僅會重新排序初始查詢所傳回排名最高的文件，藉此提升搜尋精確度。重新計分不會將高成本的演算法套用至索引中的所有文件，而是將運算資源集中在使用次要計分方法，對較小視窗範圍內的前幾名結果進行重新排名。

當您在搜尋請求中包含 `rescore` 參數時，OpenSearch 會依下列順序處理結果：

1. **初始搜尋**：主要查詢與任何後置篩選器會在所有相關文件上執行。
2. **分片層級重新計分**：每個分片會將重新計分演算法套用至其前幾名結果。
3. **最終協調**：協調節點會合併來自所有分片的重新計分結果。

此方法可在維持可接受效能的同時，提供更佳的相關性。

使用 `rescore` 參數時，請注意下列重要事項：

- 您無法將明確排序（依遞減順序排列的 `_score` 除外）與重新計分搭配使用。如果您嘗試將自訂排序與重新計分查詢結合，OpenSearch 會傳回錯誤。

- 實作分頁時，請在所有頁面之間維持相同的 `window_size`。在頁面之間變更視窗大小，可能會導致使用者瀏覽搜尋結果時出現結果不一致的情況。

- 將重新計分與透過搜尋管線執行的[混合查詢]({{site.url}}{{site.baseurl}}/query-dsl/compound/hybrid/#rescoring-hybrid-queries)搭配使用時，重新計分查詢會在正規化與合併之前，於分片層級獨立套用至每個子查詢的結果。當混合查詢以[融合模式]({{site.url}}{{site.baseurl}}/vector-search/ai-search/hybrid-search/fusion-mode/#rescoring)執行時，重新計分查詢則會在正規化與合併之後，套用至合併後的排名。

## 查詢重新計分

查詢重新計分會套用次要查詢，以微調排名最高文件的分數。您可以使用 `window_size` 參數控制每個分片檢查的文件數量（預設為 `10`）。

### 基本重新計分語法

```json
POST /_search
{
  "query": {
    "match": {
      "content": {
        "query": "OpenSearch query optimization",
        "operator": "or"
      }
    }
  },
  "rescore": {
    "window_size": 100,
    "query": {
      "rescore_query": {
        "match_phrase": {
          "content": {
            "query": "OpenSearch query optimization",
            "slop": 1
          }
        }
      },
      "query_weight": 0.8,
      "rescore_query_weight": 1.3
    }
  }
}
```
{% include copy-curl.html %}

### 重新計分參數

`rescore` 物件支援下列參數。

參數 | 類型 | 說明
--- | --- | ---
`window_size` | 整數 | 每個分片要重新計分的前幾名文件數量。預設為 `10`。
`query_weight` | 浮點數 | 套用至原始查詢分數的權重。預設為 `1.0`。
`rescore_query_weight` | 浮點數 | 套用至重新計分查詢分數的權重。預設為 `1.0`。
`score_mode` | 字串 | 合併原始查詢分數與重新計分查詢分數的方法。預設為 `total`。請參閱[分數合併模式](#score-combination-modes)。

### 分數合併模式

`score_mode` 參數決定 OpenSearch 如何將原始分數與重新計分查詢分數合併。此參數接受下列值。

模式 | 說明 | 使用案例
--- | --- | ---
`total` | 將原始分數 + 重新計分分數相加 | 一般相關性改善（預設）
`multiply` | 將原始分數 × 重新計分分數相乘 | 適用於傳回值介於 0 到 1 之間的函式查詢
`avg` | 計算兩個分數的平均值 | 當兩個分數同等重要時的平衡做法
`max` | 使用兩個分數中較高者 | 確保在任一查詢中獲得高分的文件都能有良好的排名
`min` | 使用兩個分數中較低者 | 需要兩個查詢結果一致的保守做法

## 多重重新計分階段

您可以串連多個重新計分操作，以套用複雜度遞增的排名演算法：

```json
POST /_search
{
  "query": {
    "match": {
      "title": {
        "query": "search engine technology",
        "operator": "or"
      }
    }
  },
  "rescore": [
    {
      "window_size": 200,
      "query": {
        "rescore_query": {
          "match_phrase": {
            "title": {
              "query": "search engine technology",
              "slop": 2
            }
          }
        },
        "query_weight": 0.6,
        "rescore_query_weight": 1.4
      }
    },
    {
      "window_size": 50,
      "query": {
        "score_mode": "multiply",
        "rescore_query": {
          "function_score": {
            "script_score": {
              "script": {
                "source": "Math.log10(doc['popularity'].value + 2)"
              }
            }
          }
        }
      }
    }
  ]
}
```
{% include copy-curl.html %}

在此多階段範例中：
1. **第一個重新計分階段**會在每個分片中檢查 200 份文件，並套用片語比對以提升相關性。
2. **第二個重新計分階段**會取第一階段的前 50 筆結果，並使用對數函式套用依熱門程度計分的方式。

每個階段都會處理來自前一階段的結果，進而建立微調管線，讓運算成本高昂的操作僅針對最具潛力的候選項目執行。
