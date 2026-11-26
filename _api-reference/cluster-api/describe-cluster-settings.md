---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "描述叢集設定"
nav_order: 52
parent: Cluster APIs
---

# 描述叢集設定 API
**於 3.10 版推出**
{: .label .label-purple }

傳回指定叢集設定的定義。對於每個設定，回應會說明該設定為動態或靜態，以及其預設值、值類型與界限。動態設定可在執行中的叢集上更新。靜態設定則需要重新啟動節點才能變更。如需更多資訊，請參閱[靜態設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/#static-settings)與[動態設定]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/#dynamic-settings)。

此 API 不會傳回已設定的值，因此不會公開來自 `opensearch.yml`、金鑰庫 (keystore) 或叢集狀態的值。

由於回應是根據設定定義產生，且在每個節點上都相同，因此任何節點都能處理此請求。此請求不會轉送至選出的叢集管理員節點。

## 端點

```json
GET /_cluster/settings/_describe
```

## 查詢參數

下表列出可用的查詢參數。

| 參數 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `settings` | 字串 | 以逗號分隔的要描述的設定名稱清單。每個項目可以是確切名稱（例如 `cluster.max_shards_per_node`），或是以 `.*` 結尾的前置詞（例如 `cluster.routing.allocation.*`），後者會描述該前置詞下任何層級的所有已註冊設定。同一個請求中可以混用確切名稱與前置詞。前置詞只會展開為名稱固定的設定，不會展開為安全 (keystore) 設定，也不會展開為名稱中含有可變部分的設定（例如 `cluster.remote.<alias>.seeds`）。若要描述這些設定，請以確切名稱請求，例如 `cluster.remote.alpha.seeds`。必要。 |

## 請求範例

下列請求描述 `cluster.max_shards_per_node`、`cluster.blocks.read_only` 與 `cluster.name` 設定：

```json
GET /_cluster/settings/_describe?settings=cluster.max_shards_per_node,cluster.blocks.read_only,cluster.name
```
{% include copy-curl.html %}

## 回應範例

`cluster.name` 設定為靜態設定，且未宣告可讀取的值類型，因此其回應不包含 `validation` 物件：

```json
{
  "settings": {
    "cluster.blocks.read_only": {
      "dynamic": true,
      "default": "false",
      "validation": {
        "type": "boolean"
      }
    },
    "cluster.max_shards_per_node": {
      "dynamic": true,
      "default": "1000",
      "validation": {
        "type": "integer",
        "min": "1"
      }
    },
    "cluster.name": {
      "dynamic": false,
      "default": "opensearch"
    }
  }
}
```

## 回應本文欄位

下表列出所有回應本文欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `settings` | 物件 | 設定名稱與其定義的對應表。設定名稱會依排序後的順序傳回。 |

回應會省略任何未知或已篩選的請求設定。已篩選的設定（例如認證資訊）會在設定 API 中隱藏。同時包含已知與未知名稱的請求會傳回 `200 OK`，且只描述已知的名稱。

`settings` 中的每個物件都包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `dynamic` | 布林值 | 若為 `true`，則可使用 [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/) 在執行中的叢集上更新此設定。若為 `false`，則此設定為靜態設定，只能在節點啟動前於 `opensearch.yml` 中設定。此欄位僅描述設定定義，並不表示呼叫的使用者是否有權更新此設定。此欄位一律存在。 |
| `default` | 字串 | 設定定義中宣告的預設值，以 Cluster Settings API 接受的字串形式表示，例如 `"30s"`、`"85%"`，或代表空清單的 `"[]"`。安全 (keystore) 設定以及宣告空預設值的設定會省略此欄位。部分預設值由回應請求的節點計算。例如，`node.processors` 的預設值為該節點的處理器數量。 |
| `validation` | 物件 | 宣告的值類型與界限。僅在設定使用下表所列的其中一種類型定義時才會存在。使用自訂剖析的設定（例如字串、清單或列舉設定）沒有 `validation` 物件。 |
| `description` | 字串 | 設定定義中宣告的說明。若定義未包含說明，則會省略此欄位。 |

`validation` 物件包含下列欄位。

| 欄位 | 資料類型 | 說明 |
| :--- | :--- | :--- |
| `type` | 字串 | 值類型。有效值為 `boolean`、`integer`、`long`、`float`、`double`、`time`、`byte_size` 與 `memory_size`。此欄位一律存在於 `validation` 物件中。 |
| `min` | 字串 | 可接受的最小值，字串形式與 `default` 相同。若定義未對值設定下限，則會省略此欄位。 |
| `max` | 字串 | 可接受的最大值，字串形式與 `default` 相同。若定義未對值設定上限，則會省略此欄位。 |

對於 `memory_size` 設定，`min` 與 `max` 描述的是值的百分比形式 (0--100%)。這些設定也接受絕對位元組大小（例如 `10gb`），且不受這些界限限制。

## 必要權限

如果您使用 Security 外掛程式，請確認您具有適當的權限：`cluster:monitor/settings/describe`。

## 相關文件

- [Cluster Settings API]({{site.url}}{{site.baseurl}}/api-reference/cluster-api/cluster-settings/)
- [設定 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/configuring-opensearch/index/)
